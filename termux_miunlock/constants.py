"""Official Xiaomi Mi Unlock protocol constants, endpoints, and error mappings."""

from __future__ import annotations

from typing import Dict, FrozenSet

# Official Xiaomi regional unlock API hosts
REGION_HOSTS: Dict[str, str] = {
    "global": "https://unlock.update.intl.miui.com",
    "europe": "https://eu-unlock.update.intl.miui.com",
    "india": "https://in-unlock.update.intl.miui.com",
    "russia": "https://ru-unlock.update.intl.miui.com",
    "china": "https://unlock.update.miui.com",
}

DEFAULT_REGION = "global"

# Official Xiaomi Account URLs (HTTPS only)
ACCOUNT_LOGIN_URL = (
    "https://account.xiaomi.com/pass/serviceLogin"
    "?sid=unlockApi&_json=true&passive=true&hidden=false"
)
ACCOUNT_INTERACTIVE_LOGIN_URL = (
    "https://account.xiaomi.com/pass/serviceLogin"
    "?sid=unlockApi&json=false&passive=true&hidden=false&checkSafePhone=true"
)
ACCOUNT_LOGIN_AUTH2_URL = "https://account.xiaomi.com/pass/serviceLoginAuth2"
ACCOUNT_REGISTER_URL = "https://account.xiaomi.com/pass/register"
ACCOUNT_SECURITY_URL = "https://account.xiaomi.com/pass/auth/security/home"

# Strict HTTPS host allowlist — no other host may ever be contacted.
ALLOWED_EXACT_HOSTS: FrozenSet[str] = frozenset(
    {
        "account.xiaomi.com",
        "sts.api.unlock.update.miui.com",
        "sts.api.unlock.update.intl.miui.com",
        "unlock.update.intl.miui.com",
        "eu-unlock.update.intl.miui.com",
        "in-unlock.update.intl.miui.com",
        "ru-unlock.update.intl.miui.com",
        "unlock.update.miui.com",
    }
)

# Official Xiaomi STS redirect subdomains allowed strictly under these parent domains
ALLOWED_SUFFIX_DOMAINS: FrozenSet[str] = frozenset(
    {
        ".account.xiaomi.com",
        ".unlock.update.miui.com",
        ".unlock.update.intl.miui.com",
    }
)

# Mi Unlock API protocol constants (public protocol specification)
SERVICE_ID = "unlockApi"
UNLOCK_SID = "miui_unlocktool_client"
CLIENT_ID = "1"
CLIENT_VERSION = "7.6.727.43"
USER_AGENT = "XiaomiPCSuite"

# Public AES-128-CBC IV & HMAC key used by the Xiaomi Mi Unlock protocol
DEFAULT_AES_IV = b"0102030405060708"
UNLOCK_HMAC_KEY_HEX = (
    "327442656f45794a54756e6d57554771376251483241626e306b324e68687572"
    "4f61714266797843754c56676e3441566a3773776361776535337544556e6f"
)
UNLOCK_HMAC_KEY = bytes.fromhex(UNLOCK_HMAC_KEY_HEX)

# API paths
ENDPOINT_NONCE = "/api/v2/nonce"
ENDPOINT_USERINFO = "/api/v3/unlock/userinfo"
ENDPOINT_DEVICE_CLEAR = "/api/v2/unlock/device/clear"
ENDPOINT_AHA_UNLOCK = "/api/v3/ahaUnlock"

# Human-readable Xiaomi unlock API error codes
UNLOCK_ERROR_CODES: Dict[int, str] = {
    10000: "Error de parámetros (10000): token o product inválido.",
    10001: "Error de firma (10001): verificación de firma fallida.",
    10002: "Demasiados intentos desde la misma IP (10002). Espera e intenta más tarde.",
    10003: "Error interno del servidor de Xiaomi (10003).",
    10004: "La solicitud ha expirado (10004). Verifica la hora del dispositivo.",
    10005: "Nonce inválido (10005). Intenta nuevamente.",
    10006: "Versión de cliente demasiado antigua (10006).",
    20030: (
        "Ya desbloqueaste un dispositivo recientemente (20030). "
        "Debes esperar al menos 30 días desde el último desbloqueo."
    ),
    20031: (
        "El dispositivo no está vinculado a tu cuenta Xiaomi (20031). "
        "En el teléfono destino ve a: Ajustes > Opciones de desarrollador > Estado de Mi Unlock "
        "y vincula tu cuenta con datos móviles activos."
    ),
    20032: "Error al generar la firma de desbloqueo en el servidor (20032).",
    20033: "Puntuación de seguridad de la cuenta demasiado baja (20033).",
    20034: "La cuenta actual no tiene permiso para desbloquear este dispositivo (20034).",
    20035: "Versión del cliente desactualizada según el servidor (20035).",
    20036: (
        "Periodo de espera obligatorio de Xiaomi aún activo (20036). "
        "Respeta el tiempo restante antes de volver a intentar."
    ),
    20037: "Se alcanzó el límite máximo de desbloqueos para esta cuenta (20037).",
    20041: (
        "Tu cuenta Xiaomi NO tiene un número de teléfono asociado o verificado (20041). "
        f"Registra y verifica tu número internacional en: {ACCOUNT_SECURITY_URL}"
    ),
    20045: (
        "Región incorrecta o desajuste regional de cuenta (20045). "
        "Prueba especificar la región correspondiente con --region (global, europe, india, russia, china)."
    ),
}
