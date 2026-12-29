"""Xiaomi Mi Unlock v2/v3 API client (nonce, userinfo, device/clear, ahaUnlock)."""

from __future__ import annotations

import base64
import json
import secrets
import string
import sys
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from .auth import XiaomiAuthClient, XiaomiSession
from .constants import (
    ACCOUNT_SECURITY_URL,
    CLIENT_ID,
    CLIENT_VERSION,
    DEFAULT_REGION,
    ENDPOINT_AHA_UNLOCK,
    ENDPOINT_DEVICE_CLEAR,
    ENDPOINT_NONCE,
    ENDPOINT_USERINFO,
    REGION_HOSTS,
    UNLOCK_ERROR_CODES,
    UNLOCK_SID,
    USER_AGENT,
)
from .crypto import cloud_service_decrypt, prepare_signed_request
from .http_client import XiaomiHttpClient, parse_xiaomi_json
from .security import (
    redact_sensitive,
    validate_device_token,
    validate_hex_token,
    validate_product,
)


class UnlockError(RuntimeError):
    """Raised when a Mi Unlock API call fails unexpectedly."""


@dataclass(frozen=True)
class UnlockCheckResult:
    """Result of an account eligibility or device-clear check."""

    allowed: bool
    code: int
    message: str
    raw_safe: Dict[str, Any]


@dataclass(frozen=True)
class UnlockTokenResult:
    """Result of requesting the signed bootloader unlock token (`ahaUnlock`)."""

    unlock_token_hex: Optional[str] = field(repr=False)
    wait_hours: Optional[int]
    code: int
    message: str


def _parse_code(resp: Dict[str, Any]) -> int:
    """Safely parse integer Xiaomi API status code, returning -1 if missing or non-numeric."""
    raw = resp.get("code")
    if raw is None or isinstance(raw, bool):
        return -1
    try:
        return int(raw)
    except (TypeError, ValueError):
        return -1


def format_wait_time(wait_hours: int) -> str:
    """Format Xiaomi's waitHour value into a human-readable days + hours string."""
    hours_int = max(0, int(wait_hours))
    days, rem_hours = divmod(hours_int, 24)
    if days > 0:
        return f"{days} días y {rem_hours} horas ({hours_int} horas restantes)"
    return f"{rem_hours} horas restantes"


def _sanitize_response_dict(data: Dict[str, Any]) -> Dict[str, Any]:
    """Return a copy of a Xiaomi API response dictionary with sensitive fields redacted."""
    sensitive_keys = {
        "passToken",
        "serviceToken",
        "ssecurity",
        "psecurity",
        "encryptData",
        "cookie",
        "unlockApi_ph",
        "unlockApi_slh",
    }
    safe: Dict[str, Any] = {}
    for key, value in data.items():
        if key in sensitive_keys:
            safe[key] = "[REDACTED]"
        elif isinstance(value, dict):
            safe[key] = _sanitize_response_dict(value)
        elif isinstance(value, str):
            safe[key] = redact_sensitive(value)
        else:
            safe[key] = value
    return safe


def _b64_json(payload: Dict[str, Any]) -> str:
    """Encode a JSON payload as compact UTF-8 Base64 string."""
    raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return base64.b64encode(raw).decode("ascii")


def _map_error_message(code: int, resp: Dict[str, Any]) -> str:
    """Resolve a human-readable error message from `UNLOCK_ERROR_CODES` and server fields."""
    if code == 20041:
        return (
            "Tu cuenta Xiaomi NO tiene un número de teléfono asociado o verificado (20041). "
            f"Asocia y verifica tu número internacional en: {ACCOUNT_SECURITY_URL}"
        )
    if code in UNLOCK_ERROR_CODES:
        return UNLOCK_ERROR_CODES[code]

    desc = resp.get("descEN") or resp.get("description") or resp.get("desc")
    if desc:
        return f"Error de Xiaomi ({code}): {redact_sensitive(str(desc))}"
    return f"Error desconocido de la API de Xiaomi (código {code})."


class XiaomiUnlockClient:
    """Client for official Xiaomi Mi Unlock v2/v3 endpoints."""

    def __init__(
        self,
        http_client: XiaomiHttpClient,
        session: XiaomiSession,
        region: str = DEFAULT_REGION,
        debug: bool = False,
    ) -> None:
        if region not in REGION_HOSTS:
            raise ValueError(
                f"Región inválida: {region!r}. Regiones permitidas: {', '.join(sorted(REGION_HOSTS))}"
            )
        self.http_client = http_client
        self.session = session
        self.region = region
        self.base_url = REGION_HOSTS[region]
        self.pc_id = XiaomiAuthClient.compute_pc_id(session.device_id)
        self.debug = debug

    def _debug_log(self, message: str) -> None:
        if self.debug:
            print(f"[DEBUG][unlock] {redact_sensitive(message)}", file=sys.stderr)

    def _signed_post(
        self,
        path: str,
        params: Dict[str, str],
        encrypt: bool = True,
    ) -> Dict[str, Any]:
        """Sign, encrypt, POST, and decrypt a Xiaomi Mi Unlock API request."""
        signed_params, _ = prepare_signed_request(
            "POST",
            path,
            params,
            self.session.ssecurity,
            encrypt=encrypt,
        )
        url = f"{self.base_url}{path}"
        resp = self.http_client.post_form(
            url,
            data=signed_params,
            headers={"User-Agent": USER_AGENT},
            cookies=self.session.cookies,
        )
        self._debug_log(f"POST {path} -> HTTP {resp.status_code}")

        body = resp.body.strip()
        if not body:
            raise UnlockError(f"Respuesta vacía del servidor Xiaomi en {path} (HTTP {resp.status_code}).")

        if encrypt and not body.startswith("{") and not body.startswith("&&&START&&&"):
            try:
                decrypted = cloud_service_decrypt(body, self.session.ssecurity)
            except Exception as exc:
                raise UnlockError(
                    f"No se pudo descifrar la respuesta de Xiaomi en {path} (HTTP {resp.status_code})."
                ) from exc
            try:
                parsed = parse_xiaomi_json(decrypted)
            except ValueError as exc:
                raise UnlockError(
                    f"Respuesta JSON inválida tras descifrar {path} (HTTP {resp.status_code})."
                ) from exc
        else:
            try:
                parsed = parse_xiaomi_json(body)
            except ValueError as exc:
                raise UnlockError(
                    f"Respuesta JSON inválida del servidor Xiaomi en {path} (HTTP {resp.status_code})."
                ) from exc

        self._debug_log(f"Respuesta {path}: {json.dumps(_sanitize_response_dict(parsed))}")
        return parsed

    def request_nonce(self) -> str:
        """Request a fresh single-use nonce from `/api/v2/nonce`."""
        random_r = "".join(secrets.choice(string.ascii_lowercase) for _ in range(16))
        data = self._signed_post(
            ENDPOINT_NONCE,
            {"r": random_r, "sid": UNLOCK_SID},
            encrypt=True,
        )
        nonce = data.get("nonce")
        if not nonce:
            code = _parse_code(data)
            raise UnlockError(f"No se pudo obtener nonce de Xiaomi: {_map_error_message(code, data)}")
        return str(nonce)

    def check_user_info(self) -> UnlockCheckResult:
        """Verify account unlock eligibility and phone-number binding (`/api/v3/unlock/userinfo`)."""
        nonce = self.request_nonce()
        payload = {
            "clientId": CLIENT_ID,
            "clientVersion": CLIENT_VERSION,
            "language": "en",
            "pcId": self.pc_id,
            "region": "",
            "uid": self.session.user_id,
        }
        resp = self._signed_post(
            ENDPOINT_USERINFO,
            {
                "data": _b64_json(payload),
                "nonce": nonce,
                "sid": UNLOCK_SID,
            },
            encrypt=True,
        )
        code = _parse_code(resp)
        allowed = code == 0
        if allowed:
            message = "Cuenta verificada y habilitada para solicitar desbloqueo (teléfono vinculado)."
        else:
            message = _map_error_message(code, resp)
        return UnlockCheckResult(
            allowed=allowed,
            code=code,
            message=message,
            raw_safe=_sanitize_response_dict(resp),
        )

    def check_device_clear(self, product: str) -> UnlockCheckResult:
        """Check whether the target device can be unlocked (`/api/v2/unlock/device/clear`)."""
        clean_product = validate_product(product)
        nonce = self.request_nonce()
        payload = {
            "clientId": CLIENT_ID,
            "clientVersion": CLIENT_VERSION,
            "language": "en",
            "pcId": self.pc_id,
            "product": clean_product,
        }
        resp = self._signed_post(
            ENDPOINT_DEVICE_CLEAR,
            {
                "appId": "1",
                "data": _b64_json(payload),
                "nonce": nonce,
                "sid": UNLOCK_SID,
            },
            encrypt=True,
        )
        code = _parse_code(resp)
        allowed = code == 0
        if allowed:
            clean_flag = resp.get("cleanOrLock")
            if clean_flag == 1:
                message = "Dispositivo verificado. Nota: el desbloqueo borrará todos los datos del usuario."
            else:
                message = "Dispositivo verificado correctamente por Xiaomi."
        else:
            message = _map_error_message(code, resp)
        return UnlockCheckResult(
            allowed=allowed,
            code=code,
            message=message,
            raw_safe=_sanitize_response_dict(resp),
        )

    def request_unlock_token(self, product: str, device_token: str) -> UnlockTokenResult:
        """Request the official signed bootloader unlock token (`/api/v3/ahaUnlock`)."""
        clean_product = validate_product(product)
        clean_token = validate_device_token(device_token)
        nonce = self.request_nonce()
        payload = {
            "clientId": "2",
            "clientVersion": CLIENT_VERSION,
            "deviceInfo": {
                "boardVersion": "",
                "deviceName": "",
                "product": clean_product,
                "socId": "",
            },
            "deviceToken": clean_token,
            "language": "en",
            "operate": "unlock",
            "pcId": self.pc_id,
            "region": "",
            "uid": self.session.user_id,
        }
        resp = self._signed_post(
            ENDPOINT_AHA_UNLOCK,
            {
                "appId": "1",
                "data": _b64_json(payload),
                "nonce": nonce,
                "sid": UNLOCK_SID,
            },
            encrypt=True,
        )
        code = _parse_code(resp)

        if code == 0 and resp.get("encryptData"):
            encrypt_data = str(resp["encryptData"]).strip()
            # Validate hex integrity before returning
            validate_hex_token(encrypt_data)
            return UnlockTokenResult(
                unlock_token_hex=encrypt_data,
                wait_hours=None,
                code=0,
                message="Token oficial de desbloqueo obtenido y validado correctamente.",
            )

        if code == 20036:
            wait_raw: Any = None
            if isinstance(resp.get("data"), dict):
                wait_raw = resp["data"].get("waitHour")
            if wait_raw is None:
                wait_raw = resp.get("waitHour")

            wait_hours: Optional[int] = None
            if wait_raw is not None:
                try:
                    wait_hours = int(wait_raw)
                except (TypeError, ValueError):
                    wait_hours = None

            base_msg = UNLOCK_ERROR_CODES[20036]
            if wait_hours is not None:
                msg = f"{base_msg} Tiempo estimado: {format_wait_time(wait_hours)}."
            else:
                msg = base_msg
            return UnlockTokenResult(
                unlock_token_hex=None,
                wait_hours=wait_hours,
                code=20036,
                message=msg,
            )

        return UnlockTokenResult(
            unlock_token_hex=None,
            wait_hours=None,
            code=code,
            message=_map_error_message(code, resp),
        )
