"""Safe Fastboot / Termux-Fastboot wrapper with Qualcomm + MediaTek token parsing."""

from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

from .security import (
    SecureTempTokenFile,
    validate_device_token,
    validate_hex_token,
    validate_product,
)

_PRODUCT_LINE_RE = re.compile(r"^\s*(?:\(bootloader\)\s*)?product\s*:\s*(\S+)", re.IGNORECASE)
_TOKEN_LINE_RE = re.compile(r"^\s*(?:\(bootloader\)\s*)?token\s*:\s*(\S+)", re.IGNORECASE)


class FastbootError(RuntimeError):
    """Raised when fastboot binary lookup, device detection, or flashing fails."""


@dataclass(frozen=True)
class FastbootDeviceInfo:
    """Detected fastboot device metadata."""

    product: str
    token: str
    method: str


def find_fastboot_binary() -> str:
    """Locate `termux-fastboot` (preferred on Termux) or `fastboot` on PATH."""
    for candidate in ("termux-fastboot", "fastboot"):
        resolved = shutil.which(candidate)
        if resolved:
            return resolved
    raise FastbootError(
        "No se encontró 'termux-fastboot' ni 'fastboot' en el PATH. "
        "En Termux instala 'termux-adb' / 'android-tools'; en Linux instala 'android-tools-fastboot'."
    )


def parse_product_output(output: str) -> Optional[str]:
    """Extract the `product` codename from `fastboot getvar product` output."""
    if not output:
        return None
    for line in output.splitlines():
        match = _PRODUCT_LINE_RE.match(line)
        if match:
            value = match.group(1).strip()
            if value:
                return value
    return None


def parse_token_output(output: str) -> Optional[str]:
    """Extract device token from Qualcomm (single-line) or MediaTek (multi-line) fastboot output."""
    if not output:
        return None
    fragments = []
    for line in output.splitlines():
        match = _TOKEN_LINE_RE.match(line)
        if match:
            fragment = match.group(1).strip()
            if fragment:
                fragments.append(fragment)
    if not fragments:
        return None
    return "".join(fragments)


def _run_fastboot(
    binary: str,
    args: Sequence[str],
    timeout: int = 60,
) -> subprocess.CompletedProcess:
    """Execute a fastboot command safely with `shell=False`."""
    cmd = [binary, *args]
    try:
        return subprocess.run(
            cmd,
            shell=False,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise FastbootError(
            f"El comando fastboot ({' '.join(args)}) superó el tiempo límite de {timeout}s. "
            "Verifica la conexión USB/OTG y que el teléfono esté en modo Fastboot."
        ) from exc
    except OSError as exc:
        raise FastbootError(f"Error al ejecutar {binary!r}: {exc}") from exc


def _combined_output(proc: subprocess.CompletedProcess) -> str:
    """Combine stdout and stderr (fastboot prints most variable output on stderr)."""
    parts = [p for p in (proc.stdout, proc.stderr) if p]
    return "\n".join(parts).strip()


def detect_device(binary: Optional[str] = None, timeout: int = 60) -> FastbootDeviceInfo:
    """Detect connected Xiaomi device product and token via fastboot (`shell=False`)."""
    fb = binary or find_fastboot_binary()

    prod_proc = _run_fastboot(fb, ["getvar", "product"], timeout=timeout)
    prod_output = _combined_output(prod_proc)
    raw_product = parse_product_output(prod_output)
    if not raw_product:
        raise FastbootError(
            "No se pudo detectar 'product' desde fastboot. "
            "Asegúrate de que el dispositivo esté conectado en modo Fastboot."
        )
    product = validate_product(raw_product)

    # 1. Try standard Qualcomm/modern `getvar token`
    token_proc = _run_fastboot(fb, ["getvar", "token"], timeout=timeout)
    raw_token = parse_token_output(_combined_output(token_proc))
    method = "getvar token"

    # 2. Fallback to MediaTek / legacy `oem get_token`
    if not raw_token:
        oem_proc = _run_fastboot(fb, ["oem", "get_token"], timeout=timeout)
        raw_token = parse_token_output(_combined_output(oem_proc))
        method = "oem get_token"

    if not raw_token:
        raise FastbootError(
            "No se pudo obtener el token del dispositivo mediante 'getvar token' ni 'oem get_token'."
        )

    token = validate_device_token(raw_token)
    return FastbootDeviceInfo(product=product, token=token, method=method)


def flash_unlock_token(
    unlock_token_hex: str,
    binary: Optional[str] = None,
    timeout: int = 60,
) -> Tuple[str, str]:
    """Write unlock token to a 0600 temp file, run `stage` + `oem unlock`, and securely wipe it."""
    token_bytes = validate_hex_token(unlock_token_hex)
    fb = binary or find_fastboot_binary()

    with SecureTempTokenFile(token_bytes) as token_path:
        stage_proc = _run_fastboot(fb, ["stage", str(token_path.resolve())], timeout=timeout)
        stage_out = _combined_output(stage_proc)
        if stage_proc.returncode != 0:
            raise FastbootError(
                f"Falló 'fastboot stage' (código {stage_proc.returncode}): {stage_out}"
            )

    # token.bin has been securely overwritten and removed before running `oem unlock`.
    unlock_proc = _run_fastboot(fb, ["oem", "unlock"], timeout=timeout)
    unlock_out = _combined_output(unlock_proc)
    if unlock_proc.returncode != 0:
        raise FastbootError(
            f"Falló 'fastboot oem unlock' (código {unlock_proc.returncode}): {unlock_out}"
        )

    return stage_out, unlock_out
