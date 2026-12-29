"""Xiaomi Account authentication and STS serviceToken exchange."""

from __future__ import annotations

import hashlib
import sys
import urllib.parse
import uuid
from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple, Union

from .constants import (
    ACCOUNT_LOGIN_AUTH2_URL,
    ACCOUNT_LOGIN_URL,
    DEFAULT_REGION,
    REGION_HOSTS,
    SERVICE_ID,
)
from .crypto import compute_client_sign
from .http_client import XiaomiHttpClient, parse_xiaomi_json
from .phone import normalize_e164_phone
from .security import redact_sensitive, validate_url


class AuthError(RuntimeError):
    """Raised when Xiaomi authentication or STS token exchange fails."""


@dataclass(frozen=True)
class XiaomiSession:
    """Authenticated Xiaomi Unlock API session."""

    user_id: str
    pass_token: str = field(repr=False)
    device_id: str
    ssecurity: str = field(repr=False)
    service_token: str = field(repr=False)
    cookies: Dict[str, str] = field(repr=False)
    region: str


@dataclass(frozen=True)
class AuthChallenge:
    """Official Xiaomi interactive verification challenge (2FA SMS/Email or CAPTCHA)."""

    notification_url: str
    message: str


def _detect_region_from_url(url: str) -> Optional[str]:
    """Infer the Xiaomi unlock region from a redirect/location URL, or None if indeterminate."""
    hostname = (urllib.parse.urlparse(url).hostname or "").lower()
    for region, base_url in REGION_HOSTS.items():
        if hostname == (urllib.parse.urlparse(base_url).hostname or "").lower():
            return region
    if hostname.startswith("eu-"):
        return "europe"
    if hostname.startswith("in-"):
        return "india"
    if hostname.startswith("ru-"):
        return "russia"
    if hostname.endswith(".update.miui.com") and ".intl." not in hostname:
        return "china"
    return None


def _looks_like_phone(identifier: str, country_code: Optional[str]) -> bool:
    """Return True if the login identifier appears to be a phone number."""
    stripped = identifier.strip()
    if "@" in stripped:
        return False
    if stripped.startswith("+") or stripped.startswith("00"):
        return True
    if country_code is not None and any(ch.isdigit() for ch in stripped):
        return True
    return False


class XiaomiAuthClient:
    """Handles official Xiaomi login, browser session import, and STS token exchange."""

    def __init__(self, http_client: XiaomiHttpClient, debug: bool = False) -> None:
        self.http_client = http_client
        self.debug = debug

    def _debug_log(self, message: str) -> None:
        if self.debug:
            print(f"[DEBUG][auth] {redact_sensitive(message)}", file=sys.stderr)

    @staticmethod
    def generate_device_id() -> str:
        """Generate a compliant Xiaomi web-style deviceId."""
        return f"wb_{uuid.uuid4()}"

    @staticmethod
    def compute_pc_id(device_id: str) -> str:
        """Compute Xiaomi pcId as lowercase MD5 hex digest of device_id."""
        return hashlib.md5(device_id.encode("utf-8")).hexdigest()

    @staticmethod
    def parse_session_payload(
        raw_input: str,
    ) -> Tuple[str, str, Optional[str], Optional[str]]:
        """Parse pasted JSON from Xiaomi's serviceLogin endpoint.

        Supports payloads with or without the leading `&&&START&&&` prefix.
        Returns `(user_id, pass_token, device_id, region)`.
        """
        try:
            data = parse_xiaomi_json(raw_input)
        except ValueError as exc:
            raise AuthError(
                "No se pudo interpretar el JSON de sesión pegado. "
                "Asegúrate de copiar la respuesta completa de account.xiaomi.com."
            ) from exc

        user_id_raw = data.get("userId")
        pass_token_raw = data.get("passToken")
        if not user_id_raw or not pass_token_raw:
            raise AuthError(
                "El JSON de sesión no contiene 'userId' y 'passToken'. "
                "Inicia sesión primero en la URL oficial de Xiaomi."
            )

        user_id = str(user_id_raw).strip()
        pass_token = str(pass_token_raw).strip()
        if not user_id or not pass_token:
            raise AuthError("Los campos 'userId' o 'passToken' están vacíos.")

        device_id_raw = data.get("deviceId")
        device_id = str(device_id_raw).strip() if device_id_raw else None

        region: Optional[str] = None
        region_raw = data.get("region")
        if isinstance(region_raw, str) and region_raw.strip().lower() in REGION_HOSTS:
            region = region_raw.strip().lower()
        elif isinstance(data.get("location"), str) and data["location"].strip():
            region = _detect_region_from_url(data["location"].strip())

        return user_id, pass_token, device_id, region

    def login_with_credentials(
        self,
        identifier: str,
        password: str,
        country_code: Optional[str] = None,
        preferred_region: Optional[str] = None,
    ) -> Union[XiaomiSession, AuthChallenge]:
        """Authenticate against official Xiaomi `serviceLoginAuth2`.

        Supports international phone numbers (E.164 or national + country_code),
        email addresses, or Mi Account IDs. Never bypasses 2FA or CAPTCHA challenges.
        """
        if not identifier or not identifier.strip():
            raise AuthError("El identificador de cuenta (teléfono, correo o Mi ID) está vacío.")
        if not password:
            raise AuthError("La contraseña no puede estar vacía.")

        fallback_region: Optional[str] = None
        if _looks_like_phone(identifier, country_code):
            phone = normalize_e164_phone(identifier, country_code=country_code)
            user_value = phone.e164
            fallback_region = phone.suggested_region
            self._debug_log(f"Iniciando sesión con teléfono internacional {phone.masked}")
        else:
            user_value = identifier.strip()
            self._debug_log("Iniciando sesión con correo o Mi ID.")

        # Xiaomi's serviceLoginAuth2 protocol requires uppercase MD5 of the password.
        password_hash = hashlib.md5(password.encode("utf-8")).hexdigest().upper()
        device_id = self.generate_device_id()

        form_data = {
            "sid": SERVICE_ID,
            "_json": "true",
            "user": user_value,
            "hash": password_hash,
            "callback": "https://unlock.update.intl.miui.com/sts",
            "qs": "%3Fsid%3DunlockApi",
            "_sign": "",
        }
        resp = self.http_client.post_form(
            ACCOUNT_LOGIN_AUTH2_URL,
            data=form_data,
            cookies={"deviceId": device_id},
        )

        try:
            payload = parse_xiaomi_json(resp.body)
        except ValueError as exc:
            self._debug_log(f"Respuesta serviceLoginAuth2 status={resp.status_code} (JSON inválido)")
            raise AuthError(
                f"Respuesta inesperada de Xiaomi (HTTP {resp.status_code})."
            ) from exc

        self._debug_log(
            f"Respuesta serviceLoginAuth2 status={resp.status_code} "
            f"code={payload.get('code')!r} desc={payload.get('desc')!r} "
            f"has_ssecurity={bool(payload.get('ssecurity'))} "
            f"has_location={bool(payload.get('location'))} "
            f"has_notification_url={bool(payload.get('notificationUrl'))}"
        )

        notification_url = payload.get("notificationUrl")
        if isinstance(notification_url, str) and notification_url.strip():
            validated_url = validate_url(notification_url.strip())
            return AuthChallenge(
                notification_url=validated_url,
                message=(
                    "Xiaomi requiere verificación adicional oficial (2FA SMS/correo o CAPTCHA). "
                    "Abre la URL en tu navegador para completar la verificación."
                ),
            )

        code = payload.get("code")
        pass_token = payload.get("passToken")
        user_id = payload.get("userId")
        if code == 0 and pass_token and user_id:
            return self.exchange_service_token(
                user_id=str(user_id),
                pass_token=str(pass_token),
                device_id=device_id,
                preferred_region=preferred_region,
                fallback_region=fallback_region,
            )

        desc = payload.get("desc") or payload.get("description") or "Credenciales inválidas o rechazadas."
        raise AuthError(
            f"Inicio de sesión rechazado por Xiaomi (código {code}): {redact_sensitive(str(desc))}"
        )

    def exchange_service_token(
        self,
        user_id: str,
        pass_token: str,
        device_id: Optional[str] = None,
        preferred_region: Optional[str] = None,
        fallback_region: Optional[str] = None,
    ) -> XiaomiSession:
        """Exchange `userId` + `passToken` for `ssecurity` and STS `serviceToken` cookies."""
        clean_uid = str(user_id).strip()
        clean_pass_token = str(pass_token).strip()
        if not clean_uid or not clean_pass_token:
            raise AuthError("Se requieren 'userId' y 'passToken' válidos.")

        clean_device_id = device_id.strip() if device_id and device_id.strip() else self.generate_device_id()

        resp = self.http_client.get(
            ACCOUNT_LOGIN_URL,
            cookies={
                "userId": clean_uid,
                "passToken": clean_pass_token,
                "deviceId": clean_device_id,
            },
        )

        try:
            payload = parse_xiaomi_json(resp.body)
        except ValueError as exc:
            self._debug_log(f"Respuesta serviceLogin status={resp.status_code} (JSON inválido)")
            raise AuthError(
                f"No se pudo leer la respuesta de serviceLogin (HTTP {resp.status_code})."
            ) from exc

        self._debug_log(
            f"Respuesta serviceLogin status={resp.status_code} "
            f"code={payload.get('code')!r} desc={payload.get('desc')!r} "
            f"has_ssecurity={bool(payload.get('ssecurity'))} "
            f"has_location={bool(payload.get('location'))} "
            f"has_notification_url={bool(payload.get('notificationUrl'))}"
        )

        ssecurity = payload.get("ssecurity")
        nonce = payload.get("nonce")
        location = payload.get("location")

        if not ssecurity or nonce is None or not location:
            notification_url = payload.get("notificationUrl")
            if isinstance(notification_url, str) and notification_url.strip():
                validated_notif = validate_url(notification_url.strip())
                raise AuthError(
                    f"Xiaomi requiere verificación adicional en el navegador: {validated_notif}"
                )
            desc = payload.get("desc") or payload.get("description") or "Sesión expirada o inválida."
            raise AuthError(
                f"No se obtuvieron parámetros STS (ssecurity/nonce/location): {redact_sensitive(str(desc))}"
            )

        validated_location = validate_url(str(location).strip())
        if preferred_region and preferred_region != "auto":
            if preferred_region not in REGION_HOSTS:
                raise ValueError(
                    f"Región inválida: {preferred_region!r}. "
                    f"Regiones válidas: {', '.join(sorted(REGION_HOSTS))}"
                )
            region = preferred_region
        else:
            detected = _detect_region_from_url(validated_location)
            if detected:
                region = detected
            elif fallback_region and fallback_region in REGION_HOSTS:
                region = fallback_region
            else:
                region = DEFAULT_REGION

        client_sign = compute_client_sign(str(nonce), str(ssecurity))
        separator = "&" if "?" in validated_location else "?"
        sts_url = f"{validated_location}{separator}clientSign={urllib.parse.quote(client_sign, safe='')}"

        sts_resp = self.http_client.get(sts_url)
        self._debug_log(
            f"Respuesta STS status={sts_resp.status_code} "
            f"cookie_keys={sorted(sts_resp.cookies.keys())}"
        )

        service_token = sts_resp.cookies.get("serviceToken")
        if not service_token:
            raise AuthError(
                "No se recibió la cookie 'serviceToken' desde el servidor STS de Xiaomi. "
                "Vuelve a iniciar sesión."
            )

        session_cookies: Dict[str, str] = {
            "userId": clean_uid,
            "serviceToken": service_token,
        }
        for optional_key in ("unlockApi_slh", "unlockApi_ph"):
            if optional_key in sts_resp.cookies:
                session_cookies[optional_key] = sts_resp.cookies[optional_key]

        return XiaomiSession(
            user_id=clean_uid,
            pass_token=clean_pass_token,
            device_id=clean_device_id,
            ssecurity=str(ssecurity),
            service_token=service_token,
            cookies=session_cookies,
            region=region,
        )
