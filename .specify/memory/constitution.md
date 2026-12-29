# Project Constitution: Termux MiUnlock NG

## Core Principles

1. **Zero Opaque Binaries (Auditability First)**
   - No `.apk`, `.jar`, or precompiled binaries may ever be committed to this repository.
   - All functionality is implemented in clean, auditable Python 3 (`>=3.9`) and hardened POSIX/Bash shell scripts.

2. **Strict Compliance with Official Xiaomi Unlock Policies**
   - This client interacts exclusively with official Xiaomi authentication and bootloader unlock endpoints.
   - It MUST respect all Xiaomi requirements: account binding, international phone number registration/verification, regional server selection, and mandatory waiting periods (7/14/30 days).
   - It MUST NOT include CAPTCHA solvers, quota-bypass/burst scripts, or security-control circumventions.

3. **Zero Vulnerabilities, Zero Backdoors, Zero Data Exposure**
   - **Strict HTTPS Host Allowlist**: Every outbound request and redirect MUST target only allowlisted official `*.xiaomi.com` / `*.miui.com` HTTPS domains with TLS certificate verification enabled.
   - **No Credential Leaks**: Passwords, `passToken`, `serviceToken`, `ssecurity`, and phone numbers MUST NEVER be accepted via CLI arguments or written unredacted to logs.
   - **No Shell Injection**: All `fastboot`/`termux-fastboot` commands MUST use `subprocess.run(..., shell=False)` with validated argument lists. No `perl -e` or `eval`.
   - **Ephemeral Token Handling**: `token.bin` MUST be written inside a `0700` temp directory with `0600` permissions, overwritten with zeros, and deleted immediately after `fastboot stage`.

4. **Region-Agnostic International Phone Support**
   - Users in any country or region MUST be able to validate, format (ITU-T E.164), register, and sign in with their international mobile phone number without being locked to a single default region.
   - Missing phone-number association (Xiaomi error `20041`) and region mismatches (`20045`) MUST be surfaced with clear, actionable guidance to official `account.xiaomi.com` portals.

5. **Open-Source Licensing & Legal Hygiene**
   - Licensed under Apache License 2.0 (`LICENSE`), preserving upstream attribution to `RohitVerma882/termux-miunlock` in `NOTICE`.
   - Explicit Trademark & Non-Affiliation notice clarifying independence from Xiaomi Inc.

6. **Spec-Driven & Multi-Agent Quality Gates**
   - Every architectural change is tracked in `.specify/` and `specs/`.
   - Code MUST pass independent review by `security-auditor`, `code-reviewer`, and automated `test-engineer` pytest verification before completion.
