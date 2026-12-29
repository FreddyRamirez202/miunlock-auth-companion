"""Command-line interface (`miunlock-ng`) for Termux MiUnlock NG."""

from __future__ import annotations

import argparse
import getpass
import re
import sys
from typing import List, Optional

from . import __version__
from .auth import AuthChallenge, AuthError, XiaomiAuthClient, XiaomiSession
from .constants import ACCOUNT_LOGIN_URL, REGION_HOSTS
from .fastboot import FastbootError, detect_device, flash_unlock_token
from .http_client import HttpError, XiaomiHttpClient
from .phone import format_phone_registration_guide, normalize_e164_phone
from .security import (
    SecurityError,
    redact_sensitive,
    validate_device_token,
    validate_product,
)
from .unlock import UnlockError, XiaomiUnlockClient

REGION_CHOICES = ["auto", *sorted(REGION_HOSTS.keys())]


def _mask_token(token: str) -> str:
    """Return a shortened representation of a device token for display."""
    if len(token) <= 12:
        return token
    return f"{token[:6]}...{token[-6:]} ({len(token)} chars)"


def _authenticate_interactive(
    http_client: XiaomiHttpClient,
    method: str,
    region: str,
    debug: bool,
) -> Optional[XiaomiSession]:
    """Authenticate interactively without ever accepting secrets via CLI flags."""
    auth_client = XiaomiAuthClient(http_client, debug=debug)
    preferred_region = None if region == "auto" else region

    if method == "browser":
        print("1. Abre la siguiente URL oficial de Xiaomi en tu navegador e inicia sesión:")
        print(f"   {ACCOUNT_LOGIN_URL}")
        print(
            "2. Copia el texto JSON completo de la respuesta (puede empezar con &&&START&&&) "
            "y pégalo a continuación (entrada oculta):"
        )
        raw_payload = getpass.getpass("JSON de sesión Xiaomi: ")
        if not raw_payload.strip():
            raise AuthError("No se proporcionó ningún JSON de sesión.")
        user_id, pass_token, device_id, detected_region = auth_client.parse_session_payload(raw_payload)
        target_region = preferred_region or detected_region or "auto"
        return auth_client.exchange_service_token(
            user_id=user_id,
            pass_token=pass_token,
            device_id=device_id,
            preferred_region=target_region,
        )

    # Credentials flow (international phone, email, or Mi ID)
    print("Ingresa tu teléfono internacional (formato E.164, ej. +573001234567), correo o Mi ID.")
    identifier = input("Usuario Xiaomi: ").strip()
    country_code: Optional[str] = None
    if (
        identifier
        and "@" not in identifier
        and not identifier.startswith(("+", "00"))
        and re.fullmatch(r"[\d\s\-().]+", identifier)
        and any(ch.isdigit() for ch in identifier)
    ):
        cc_input = input("Código de país (opcional, ej. +57, Enter si es Mi ID): ").strip()
        if cc_input:
            country_code = cc_input
    password = getpass.getpass("Contraseña Xiaomi (oculta): ")

    result = auth_client.login_with_credentials(
        identifier=identifier,
        password=password,
        country_code=country_code,
        preferred_region=preferred_region,
    )
    if isinstance(result, AuthChallenge):
        print("\n[VERIFICACIÓN REQUERIDA POR XIAOMI]", file=sys.stderr)
        print(result.message, file=sys.stderr)
        print(f"URL oficial: {result.notification_url}", file=sys.stderr)
        print(
            "Después de completar la verificación, puedes volver a ejecutar el comando con "
            "'--method browser' para pegar el JSON de sesión.",
            file=sys.stderr,
        )
        return None
    return result


def _cmd_phone_check(args: argparse.Namespace) -> int:
    raw_phone = input("Número celular internacional (E.164, ej. +573001234567): ").strip()
    phone = normalize_e164_phone(raw_phone, country_code=args.country_code)
    print(format_phone_registration_guide(phone))
    return 0


def _cmd_login(args: argparse.Namespace) -> int:
    http_client = XiaomiHttpClient()
    session = _authenticate_interactive(
        http_client=http_client,
        method=args.method,
        region=args.region,
        debug=args.debug,
    )
    if session is None:
        return 2

    print(f"\nSesión iniciada correctamente (Mi ID: {session.user_id}, región: {session.region}).")
    unlock_client = XiaomiUnlockClient(
        http_client=http_client,
        session=session,
        region=session.region,
        debug=args.debug,
    )
    user_check = unlock_client.check_user_info()
    if user_check.allowed:
        print(f"[OK] {user_check.message}")
        return 0

    print(f"[ATENCIÓN] {user_check.message}", file=sys.stderr)
    return 1


def _cmd_device_info(args: argparse.Namespace) -> int:
    info = detect_device()
    print(f"Producto (codename): {info.product}")
    print(f"Método de lectura  : {info.method}")
    if args.show_full_token:
        print(f"Token de dispositivo: {info.token}")
    else:
        print(f"Token de dispositivo: {_mask_token(info.token)}")
    return 0


def _cmd_unlock(args: argparse.Namespace) -> int:
    http_client = XiaomiHttpClient()
    session = _authenticate_interactive(
        http_client=http_client,
        method=args.method,
        region=args.region,
        debug=args.debug,
    )
    if session is None:
        return 2

    print(f"\nSesión autenticada (Mi ID: {session.user_id}, región: {session.region}).")
    unlock_client = XiaomiUnlockClient(
        http_client=http_client,
        session=session,
        region=session.region,
        debug=args.debug,
    )

    print("1/4 Verificando cuenta y vinculación de teléfono en Xiaomi...")
    user_check = unlock_client.check_user_info()
    if not user_check.allowed:
        print(f"[ERROR] {user_check.message}", file=sys.stderr)
        return 1
    print(f"[OK] {user_check.message}")

    print("2/4 Obteniendo información del dispositivo Fastboot...")
    if args.product and args.token:
        product = validate_product(args.product)
        device_token = validate_device_token(args.token)
        print(f"[OK] Usando parámetros validados manualmente: product={product}")
    else:
        info = detect_device()
        product = validate_product(args.product) if args.product else info.product
        device_token = validate_device_token(args.token) if args.token else info.token
        print(
            f"[OK] Dispositivo detectado: product={product}, "
            f"método={info.method}, token={_mask_token(device_token)}"
        )

    print("3/4 Consultando estado del dispositivo en el servidor Xiaomi...")
    device_check = unlock_client.check_device_clear(product)
    if not device_check.allowed:
        print(f"[ERROR] {device_check.message}", file=sys.stderr)
        return 1
    print(f"[OK] {device_check.message}")

    print("4/4 Solicitando token oficial de desbloqueo...")
    token_result = unlock_client.request_unlock_token(product, device_token)
    if not token_result.unlock_token_hex:
        print(f"[NO DESBLOQUEADO] {token_result.message}", file=sys.stderr)
        return 1

    print(f"[OK] {token_result.message}")
    if args.dry_run:
        print(
            "\n[--dry-run] Simulación completada con éxito. "
            "No se ejecutó 'fastboot stage' ni 'fastboot oem unlock'."
        )
        return 0

    print("\n" + "=" * 68)
    print("ADVERTENCIA CRÍTICA: DESBLOQUEAR EL BOOTLOADER BORRARÁ TODOS LOS")
    print("DATOS DEL USUARIO (RESTABLECIMIENTO DE FÁBRICA) EN EL TELÉFONO.")
    print("=" * 68)
    confirmation = input("Escribe 'DESBLOQUEAR' para continuar (cualquier otra cosa cancela): ").strip()
    if confirmation != "DESBLOQUEAR":
        print("Operación cancelada por el usuario. No se modificó el dispositivo.")
        return 0

    stage_out, unlock_out = flash_unlock_token(token_result.unlock_token_hex)
    if stage_out:
        print(f"[fastboot stage]\n{stage_out}")
    if unlock_out:
        print(f"[fastboot oem unlock]\n{unlock_out}")
    print("\n¡Proceso de desbloqueo completado! El archivo temporal del token fue borrado de forma segura.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the `miunlock-ng` argument parser."""
    parser = argparse.ArgumentParser(
        prog="miunlock-ng",
        description=(
            "Termux MiUnlock NG — Cliente Python seguro y auditable para el desbloqueo "
            "oficial de bootloader Xiaomi con soporte internacional de teléfonos."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # phone-check
    p_phone = subparsers.add_parser(
        "phone-check",
        help="Valida un número internacional (ITU-T E.164) de forma interactiva y muestra la guía oficial de registro Xiaomi.",
    )
    p_phone.add_argument(
        "--country-code",
        default=None,
        help="Código de país opcional (ej: +57, 34, 1) si ingresas un número sin '+'.",
    )
    p_phone.set_defaults(func=_cmd_phone_check)

    # login
    p_login = subparsers.add_parser(
        "login",
        help="Inicia sesión de forma interactiva y verifica si tu cuenta tiene teléfono vinculado.",
    )
    p_login.add_argument(
        "--region",
        choices=REGION_CHOICES,
        default="auto",
        help="Región del servidor Xiaomi Unlock (por defecto: auto).",
    )
    p_login.add_argument(
        "--method",
        choices=["browser", "credentials"],
        default="browser",
        help="Método de inicio de sesión: 'browser' (pegar JSON oficial) o 'credentials'.",
    )
    p_login.add_argument(
        "--debug",
        action="store_true",
        help="Muestra trazas de depuración con secretos redactados.",
    )
    p_login.set_defaults(func=_cmd_login)

    # device-info
    p_dev = subparsers.add_parser(
        "device-info",
        help="Detecta el dispositivo Xiaomi conectado en modo Fastboot y muestra product y token.",
    )
    p_dev.add_argument(
        "--show-full-token",
        action="store_true",
        help="Muestra el token completo del dispositivo en lugar de la versión abreviada.",
    )
    p_dev.set_defaults(func=_cmd_device_info)

    # unlock
    p_unlock = subparsers.add_parser(
        "unlock",
        help="Ejecuta el flujo completo y guiado de desbloqueo oficial de bootloader.",
    )
    p_unlock.add_argument(
        "--region",
        choices=REGION_CHOICES,
        default="auto",
        help="Región del servidor Xiaomi Unlock (por defecto: auto).",
    )
    p_unlock.add_argument(
        "--method",
        choices=["browser", "credentials"],
        default="browser",
        help="Método de autenticación interactiva ('browser' o 'credentials').",
    )
    p_unlock.add_argument(
        "--product",
        default=None,
        help="Sobrescribe el codename 'product' del dispositivo (opcional).",
    )
    p_unlock.add_argument(
        "--token",
        default=None,
        help="Sobrescribe el token de hardware Fastboot del dispositivo (opcional).",
    )
    p_unlock.add_argument(
        "--dry-run",
        action="store_true",
        help="Ejecuta todas las verificaciones y obtiene el token sin flashear el dispositivo.",
    )
    p_unlock.add_argument(
        "--debug",
        action="store_true",
        help="Muestra trazas de depuración con secretos redactados.",
    )
    p_unlock.set_defaults(func=_cmd_unlock)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Main CLI entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except KeyboardInterrupt:
        print("\nInterrumpido por el usuario.", file=sys.stderr)
        return 130
    except (ValueError, SecurityError, HttpError, AuthError, UnlockError, FastbootError) as exc:
        print(f"Error: {redact_sensitive(str(exc))}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
