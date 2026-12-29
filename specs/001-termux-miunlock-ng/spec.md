# Specification: Termux MiUnlock NG (001)

## 1. Objective
Migrate and modernize `RohitVerma882/termux-miunlock` into a secure, auditable, pure-Python 3 client (`termux-miunlock-ng`) that works on both **Termux (Android + OTG)** and **Desktop (Linux/macOS/Windows)** while:
- Removing all obsolete/opaque binaries (`account.apk`, `get_token.jar`) and Java/OpenJDK/Perl dependencies.
- Fixing all security vulnerabilities (command injection, CLI credential exposure, unverified GPG/wget installs, persistent `token.bin` in `~/.cache`).
- Keeping the core strengths of the original repo (automatic `termux-fastboot`/`fastboot` detection, Qualcomm + MediaTek multi-line token extraction, regional Mi Unlock API protocol, clear wait-time and error reporting).
- Making **region-agnostic international phone number registration, login, and verification** a first-class workflow so users in any country/region can register or sign into a Xiaomi account and unlock their device in strict compliance with Xiaomi's official rules.

## 2. Tech Stack
- **Language**: Python 3.9+ (standard library `urllib`, `ssl`, `subprocess`, `getpass`, `tempfile`, `hashlib`, `hmac`, `json`)
- **Single Runtime Dependency**: `cryptography>=41.0.0` (available as prebuilt `python-cryptography` in Termux)
- **Testing**: `pytest>=7.4.0`
- **Setup**: Hardened Bash (`setup.sh` with `set -euo pipefail`)

## 3. Commands
- Install (Termux/Linux): `./setup.sh` or `pip install -e .`
- Validate international phone & region guide: `miunlock-ng phone-check --phone "+573001234567"`
- Login / verify account & phone binding: `miunlock-ng login --region auto`
- Inspect connected Fastboot device: `miunlock-ng device-info`
- Unlock bootloader (dry-run or live): `miunlock-ng unlock --region auto [--dry-run] [--debug]`
- Run tests: `python3 -m pytest -v`

## 4. Project Structure
- `.specify/` & `specs/001-termux-miunlock-ng/` — Spec Kit constitution, spec, plan, tasks
- `termux_miunlock/` — Core Python package (`constants.py`, `security.py`, `phone.py`, `crypto.py`, `http_client.py`, `auth.py`, `unlock.py`, `fastboot.py`, `cli.py`)
- `tests/` — Comprehensive security & functional unit tests
- `setup.sh` — Hardened Termux/Linux installer
- `LICENSE`, `NOTICE`, `SECURITY.md`, `README.md` — Licensing, attribution, security policy, and user guide

## 5. Boundaries
- **Always**: Enforce HTTPS host allowlist, redact secrets in logs, validate all fastboot & hex inputs, securely wipe `token.bin`, run `pytest` and subagent reviews.
- **Ask first**: Adding external runtime dependencies beyond `cryptography`, or publishing to GitHub/PyPI.
- **Never**: Commit binaries (`.apk`/`.jar`), pass secrets in CLI args, bypass Xiaomi wait timers/quotas/CAPTCHAs, or contact non-Xiaomi servers.

## 6. Success Criteria
1. Zero `.apk`/`.jar` binaries remain; entire codebase is readable Python + Bash.
2. `validate_url()` blocks HTTP and all non-Xiaomi/non-MIUI hosts (including on redirects).
3. International E.164 phone validation works for any country/region (`+1` to `+998`), masks phone numbers in logs, and guides users to official `account.xiaomi.com` registration/binding URLs.
4. Unlock protocol (`nonce` -> `userinfo` -> `device/clear` -> `ahaUnlock`) matches Xiaomi's official AES-128-CBC + HMAC-SHA1 + SHA-1 signing spec and surfaces error `20041` (missing phone), `20045` (region mismatch), and `20036` (wait hours/days) clearly.
5. `fastboot.py` safely extracts Qualcomm and multi-line MediaTek tokens with `shell=False` and wipes `token.bin` after staging.
6. All `pytest` unit & security tests pass, and both `security-auditor` and `code-reviewer` subagents approve with zero critical/high findings.
