# Technical Plan: Termux MiUnlock NG (001)

## Architecture Overview
1. **Security Layer (`security.py`, `http_client.py`)**
   - Hard-coded allowlist of official Xiaomi HTTPS domains (`account.xiaomi.com`, regional `*.miui.com` hosts).
   - Custom `urllib` `SafeRedirectHandler` that validates every redirect target against `validate_url()`.
   - TLS 1.2+ context (`ssl.create_default_context()`).
   - Log redactor (`redact_sensitive()`) masking tokens, cookies, passwords, and phone numbers.
   - `SecureTempTokenFile` (`0700` dir, `0600` file, zero-overwrite + unlink on exit).

2. **Region-Agnostic Phone & Auth Layer (`phone.py`, `auth.py`)**
   - ITU-T E.164 parser/validator supporting any country dial code worldwide.
   - Suggested region inference from country dial code + session region auto-detection + explicit `--region` override (`auto`, `global`, `europe`, `india`, `russia`, `china`).
   - Two authentication paths (zero CLI secret args):
     - Official browser/session JSON import via hidden `stdin` prompt.
     - Direct `serviceLoginAuth2` (E.164 phone / email / Mi ID + `getpass` password) that defers any 2FA/SMS/CAPTCHA `notificationUrl` directly to the user on `account.xiaomi.com` (never bypassing).
   - Automatic `ssecurity` + `serviceToken` + STS cookie exchange.

3. **Protocol & Fastboot Layer (`crypto.py`, `unlock.py`, `fastboot.py`)**
   - `AES-128-CBC` (PKCS7) + `HMAC-SHA1` + `SHA-1` signing via `cryptography` and `hashlib`.
   - Full unlock flow: `/api/v2/nonce` -> `/api/v3/unlock/userinfo` -> `/api/v2/unlock/device/clear` -> `/api/v3/ahaUnlock`.
   - Safe `fastboot`/`termux-fastboot` wrapper (`shell=False`) supporting Qualcomm `getvar token` and multi-line MediaTek `oem get_token`.

4. **CLI, Setup & Compliance (`cli.py`, `setup.sh`, `LICENSE`, `NOTICE`, `SECURITY.md`, `README.md`)**
   - Interactive & scriptable `miunlock-ng` CLI (`phone-check`, `login`, `device-info`, `unlock`).
   - Hardened `setup.sh` with `set -euo pipefail`, no unverified binaries, minimal dependencies.
   - Complete Apache 2.0 licensing + upstream `NOTICE` + legal/non-affiliation guidance.

## Multi-Agent Execution & Verification Gates
- **Implementer subagent (`self`)**: Implements `http_client.py`, `auth.py`, `unlock.py`, `fastboot.py`, `cli.py`, `setup.sh`, `README.md`.
- **Test Engineer subagent (`test-engineer`)**: Designs and writes comprehensive `pytest` suite covering security invariants, E.164 international phone handling, crypto vectors, mocked HTTP/STS/unlock flows, and fastboot parsing.
- **Security Auditor subagent (`security-auditor`)**: Audits all modules for vulnerabilities, backdoors, credential leaks, SSRF, injection, and compliance.
- **Code Reviewer subagent (`code-reviewer`)**: Final quality, readability, and architecture review before sign-off.
