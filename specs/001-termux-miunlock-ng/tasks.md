# Tasks: Termux MiUnlock NG (001)

- [x] **T1: Project Scaffolding, Licenses & Spec Kit**
  - Acceptance: `LICENSE` (Apache 2.0), `NOTICE`, `SECURITY.md`, `pyproject.toml`, `.gitignore`, `.specify/memory/constitution.md`, `specs/001-termux-miunlock-ng/{spec,plan,tasks}.md` created.
  - Files: `LICENSE`, `NOTICE`, `SECURITY.md`, `pyproject.toml`, `.gitignore`, `.specify/`, `specs/`

- [x] **T2: Core Constants, Security, Phone & Crypto Modules**
  - Acceptance: `constants.py`, `security.py`, `phone.py`, `crypto.py` implemented with strict allowlist, E.164 international phone support, log redaction, and AES-128-CBC + HMAC-SHA1/SHA-1.
  - Files: `termux_miunlock/{__init__,constants,security,phone,crypto}.py`

- [x] **T3: HTTP Client, Auth, Unlock Protocol, Fastboot & CLI (Delegated to subagent)**
  - Acceptance: `http_client.py`, `auth.py`, `unlock.py`, `fastboot.py`, `cli.py` implemented with zero CLI secrets, SafeRedirectHandler, 2FA URL handoff, multi-line MTK token parsing, and secure temp file cleanup.
  - Files: `termux_miunlock/{http_client,auth,unlock,fastboot,cli}.py`

- [x] **T4: Hardened `setup.sh` and Comprehensive `README.md` (Delegated to subagent)**
  - Acceptance: `setup.sh` uses `set -euo pipefail`, no Java/Perl/APKs; `README.md` documents Termux + Desktop usage, international phone registration/login, security guarantees, and legal/compliance notice.
  - Files: `setup.sh`, `README.md`

- [x] **T5: Automated Test Suite (Delegated to `test-engineer`)**
  - Acceptance: `tests/` covers security allowlist, redirect blocking, redaction, E.164 phone parsing across regions, crypto round-trips, mocked auth & unlock flows (including errors 20031, 20036, 20041, 20045), and fastboot Qualcomm/MTK parsing. `pytest -v` passes 100%.
  - Verify: `cd /home/alex/.gemini/antigravity/scratch/termux-miunlock-ng && python3 -m pytest -v`

- [x] **T6: Independent Security Audit & Code Review (Delegated to `security-auditor` & `code-reviewer`)**
  - Acceptance: Zero Critical/High vulnerabilities, zero backdoors, zero credential exposure, clean code review sign-off.
