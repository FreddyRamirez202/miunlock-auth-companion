"""Region-agnostic international phone number (ITU-T E.164) validation and formatting."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, Optional

from .constants import ACCOUNT_REGISTER_URL, ACCOUNT_SECURITY_URL, DEFAULT_REGION

# Representative country calling codes mapped to suggested Xiaomi unlock server region.
# Note: Any valid ITU-T E.164 country code (+1 to +998) is accepted regardless of whether
# it appears in this hint table; unlisted codes default cleanly to "global".
DIAL_CODE_REGION_HINTS: Dict[str, str] = {
    # China
    "86": "china",
    # India
    "91": "india",
    # Russia
    "7": "russia",
    # Europe (EEA / UK / etc.)
    "30": "europe",
    "31": "europe",
    "32": "europe",
    "33": "europe",
    "34": "europe",
    "36": "europe",
    "39": "europe",
    "40": "europe",
    "41": "europe",
    "43": "europe",
    "44": "europe",
    "45": "europe",
    "46": "europe",
    "47": "europe",
    "48": "europe",
    "49": "europe",
    "351": "europe",
    "353": "europe",
    "358": "europe",
    "420": "europe",
    "421": "europe",
    # Americas, LATAM, APAC, MENA, Africa -> global
    "1": "global",
    "51": "global",
    "52": "global",
    "53": "global",
    "54": "global",
    "55": "global",
    "56": "global",
    "57": "global",
    "58": "global",
    "502": "global",
    "503": "global",
    "504": "global",
    "505": "global",
    "506": "global",
    "507": "global",
    "591": "global",
    "593": "global",
    "595": "global",
    "598": "global",
    "60": "global",
    "61": "global",
    "62": "global",
    "63": "global",
    "65": "global",
    "66": "global",
    "81": "global",
    "82": "global",
    "84": "global",
    "90": "global",
    "92": "global",
    "234": "global",
    "254": "global",
    "27": "global",
    "966": "global",
    "971": "global",
}

_STRIP_CHARS_RE = re.compile(r"[\s\-().]+")
_E164_RE = re.compile(r"^\+[1-9]\d{6,14}$")


@dataclass(frozen=True)
class InternationalPhone:
    """Validated international phone number in E.164 format."""

    e164: str
    country_code: str
    national_number: str
    suggested_region: str

    @property
    def masked(self) -> str:
        """Return privacy-safe masked representation (e.g. +57******89)."""
        if len(self.national_number) <= 2:
            return f"+{self.country_code}***"
        return f"+{self.country_code}{'*' * (len(self.national_number) - 2)}{self.national_number[-2:]}"


# Complete ITU-T E.164 set of 1-digit and 2-digit country calling codes.
# Any other valid E.164 prefix is a 3-digit country calling code.
_ONE_DIGIT_CODES = frozenset({"1", "7"})
_TWO_DIGIT_CODES = frozenset(
    {
        "20", "27",
        "30", "31", "32", "33", "34", "36", "39",
        "40", "41", "43", "44", "45", "46", "47", "48", "49",
        "51", "52", "53", "54", "55", "56", "57", "58",
        "60", "61", "62", "63", "64", "65", "66",
        "81", "82", "84", "86",
        "90", "91", "92", "93", "94", "95", "98",
    }
)


def _extract_country_code(digits: str) -> str:
    """Extract the exact ITU-T E.164 country calling code (1, 2, or 3 digits)."""
    if digits[:1] in _ONE_DIGIT_CODES:
        return digits[:1]
    if digits[:2] in _TWO_DIGIT_CODES:
        return digits[:2]
    return digits[:3]


def normalize_e164_phone(raw_phone: str, country_code: Optional[str] = None) -> InternationalPhone:
    """Validate and normalize any international phone number into ITU-T E.164 format.

    Accepts numbers with spaces, dashes, parentheses, or leading '00' international prefix.
    Works for any country or region worldwide.
    """
    if not isinstance(raw_phone, str) or not raw_phone.strip():
        raise ValueError("El número telefónico no puede estar vacío.")

    cleaned = _STRIP_CHARS_RE.sub("", raw_phone.strip())

    if cleaned.startswith("00"):
        cleaned = "+" + cleaned[2:]

    explicit_cc: Optional[str] = None
    if not cleaned.startswith("+"):
        if country_code:
            cc = re.sub(r"[^\d]", "", country_code)
            if not cc or cc.startswith("0") or len(cc) > 3:
                raise ValueError(f"Código de país inválido: {country_code!r}")
            explicit_cc = cc
            cleaned = f"+{cc}{cleaned.lstrip('0')}"
        else:
            raise ValueError(
                "Incluye el código internacional con '+' (formato E.164, ej: +573001234567, +34600123456, +14155550199) "
                "o pasa --country-code."
            )

    if not _E164_RE.match(cleaned):
        raise ValueError(
            "Formato telefónico inválido. Debe cumplir ITU-T E.164: '+' seguido de 7 a 15 dígitos "
            "(sin ceros iniciales en el código de país)."
        )

    digits = cleaned[1:]
    cc = explicit_cc if explicit_cc is not None else _extract_country_code(digits)
    national = digits[len(cc):]
    suggested = DIAL_CODE_REGION_HINTS.get(cc, DEFAULT_REGION)

    return InternationalPhone(
        e164=cleaned,
        country_code=cc,
        national_number=national,
        suggested_region=suggested,
    )


def format_phone_registration_guide(phone: InternationalPhone) -> str:
    """Return clear instructions for registering/linking an international phone on Xiaomi Account."""
    return (
        f"Número validado (E.164): {phone.e164}\n"
        f"Código de país detectado: +{phone.country_code}\n"
        f"Región de servidor sugerida: {phone.suggested_region}\n\n"
        "Pasos oficiales para registrar o vincular tu número celular (cualquier país/región):\n"
        f"  1. Crear cuenta nueva con teléfono internacional: {ACCOUNT_REGISTER_URL}\n"
        f"  2. Vincular/verificar teléfono en cuenta existente: {ACCOUNT_SECURITY_URL}\n"
        "  3. Selecciona tu país/prefijo (+{cc}) y completa el código SMS oficial de Xiaomi.\n"
        "  4. En el teléfono Xiaomi destino: Ajustes > Opciones de desarrollador > Estado de Mi Unlock\n"
        "     y vincula tu cuenta usando datos móviles (sin Wi-Fi).\n"
    ).format(cc=phone.country_code)
