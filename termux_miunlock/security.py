"""Security primitives: strict URL allowlisting, log redaction, input validation, secure temp files."""

from __future__ import annotations

import os
import re
import shutil
import tempfile
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

from .constants import ALLOWED_EXACT_HOSTS, ALLOWED_SUFFIX_DOMAINS


class SecurityError(ValueError):
    """Raised when a security invariant (URL allowlist, input validation, etc.) is violated."""


_HEX_RE = re.compile(r"^[0-9a-fA-F]+$")
_PRODUCT_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}$")
_DEVICE_TOKEN_RE = re.compile(r"^[a-zA-Z0-9+/=._-]{8,512}$")

_SENSITIVE_KV_PATTERNS = [
    re.compile(
        r'("?(?:passToken|serviceToken|ssecurity|psecurity|encryptData|password|hash|pwd|cookie|'
        r'unlock_ph|unlock_slh|unlockApi_ph|unlockApi_slh|location|clientSign|nonce|'
        r'JSESSIONID|identity_session)"?\s*[:=]\s*"?)([^"&,\s}]+)',
        re.IGNORECASE,
    ),
    re.compile(
        r"(passToken|serviceToken|ssecurity|psecurity|clientSign|JSESSIONID|identity_session)=([^;\s&]+)",
        re.IGNORECASE,
    ),
    re.compile(r"(\+\d{1,3})\d{4,10}(\d{2})"),
]


def validate_url(url: str) -> str:
    """Ensure URL uses HTTPS (port 443, no userinfo/control chars) and targets only allowlisted Xiaomi/MIUI hosts."""
    if not isinstance(url, str) or not url.strip():
        raise SecurityError("URL must be a non-empty string.")

    cleaned = url.strip()
    if any(ch in cleaned for ch in ("\r", "\n", "\x00")):
        raise SecurityError("URL contains illegal control characters.")

    parsed = urlparse(cleaned)
    if parsed.scheme.lower() != "https":
        raise SecurityError(f"Blocked non-HTTPS URL scheme: {parsed.scheme!r}")

    if parsed.username is not None or parsed.password is not None:
        raise SecurityError("Blocked URL with embedded user credentials.")

    if parsed.port not in (None, 443):
        raise SecurityError(f"Blocked non-standard HTTPS port: {parsed.port!r}")

    hostname = (parsed.hostname or "").lower()
    if not hostname or hostname.startswith(".") or ".." in hostname:
        raise SecurityError("URL has an invalid or missing hostname.")

    if hostname in ALLOWED_EXACT_HOSTS:
        return cleaned

    if any(hostname.endswith(suffix) and len(hostname) > len(suffix) for suffix in ALLOWED_SUFFIX_DOMAINS):
        return cleaned

    raise SecurityError(
        f"Blocked request to non-allowlisted host: {hostname!r}. "
        "Only official Xiaomi/MIUI hosts are permitted."
    )


def redact_sensitive(text: str) -> str:
    """Redact credentials, tokens, cookies, and phone numbers from log strings."""
    if not text:
        return text
    redacted = text
    for idx, pattern in enumerate(_SENSITIVE_KV_PATTERNS):
        if idx == 2:
            redacted = pattern.sub(r"\1******\2", redacted)
        else:
            redacted = pattern.sub(r"\1[REDACTED]", redacted)
    return redacted


def validate_hex_token(hex_token: str) -> bytes:
    """Validate and decode an unlock token hex string safely without shell/perl execution."""
    cleaned = hex_token.strip()
    if not cleaned or len(cleaned) % 2 != 0 or not _HEX_RE.match(cleaned):
        raise SecurityError("Invalid unlock token format: expected non-empty even-length hex string.")
    return bytes.fromhex(cleaned)


def validate_product(product: str) -> str:
    """Validate a fastboot product codename."""
    cleaned = product.strip()
    if not _PRODUCT_RE.match(cleaned):
        raise SecurityError(f"Invalid fastboot product name: {cleaned!r}")
    return cleaned


def validate_device_token(token: str) -> str:
    """Validate a fastboot device token."""
    cleaned = token.strip()
    if not _DEVICE_TOKEN_RE.match(cleaned):
        raise SecurityError("Invalid fastboot device token format.")
    return cleaned


class SecureTempTokenFile:
    """Context manager that writes a binary unlock token with 0600 permissions and securely wipes it."""

    def __init__(self, token_bytes: bytes, filename: str = "token.bin") -> None:
        self._token_bytes = token_bytes
        self._filename = filename
        self._dir: Optional[Path] = None
        self.path: Optional[Path] = None

    def __enter__(self) -> Path:
        self._dir = Path(tempfile.mkdtemp(prefix="miunlock_"))
        os.chmod(self._dir, 0o700)
        self.path = self._dir / self._filename

        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as fh:
            fh.write(self._token_bytes)
            fh.flush()
            os.fsync(fh.fileno())
        return self.path

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if self.path and self.path.exists():
            try:
                size = self.path.stat().st_size
                with open(self.path, "r+b") as fh:
                    fh.write(b"\x00" * size)
                    fh.flush()
                    os.fsync(fh.fileno())
            except OSError:
                pass
            try:
                self.path.unlink()
            except OSError:
                pass
        if self._dir and self._dir.exists():
            shutil.rmtree(self._dir, ignore_errors=True)
