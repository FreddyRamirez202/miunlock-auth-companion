# Security Policy

## Security Architecture

This project is designed with a **zero-trust, zero-binary, zero-exposure** philosophy:

1. **No Opaque Binaries**: Unlike legacy Termux unlock tools, this repository contains **no `.apk`, `.jar`, or precompiled binaries**. Every line of code is readable Python 3 or POSIX/Bash shell.
2. **Strict HTTPS Host Allowlist**: All network requests are validated against a hard-coded allowlist of official Xiaomi HTTPS domains (`account.xiaomi.com` and official `*.miui.com` regional unlock hosts). Redirects to non-allowlisted hosts are rejected. TLS certificate verification is strictly enforced.
3. **No Credential Exposure**:
   - Credentials (`passToken`, `ssecurity`, `serviceToken`, passwords, phone numbers) are **never** accepted as command-line arguments (preventing leaks via `ps` or shell history).
   - Debug logging automatically redacts tokens, session cookies, phone numbers, and unlock payloads.
   - Binary unlock tokens (`token.bin`) are written inside an ephemeral `0700` directory with `0600` file permissions, overwritten with zeros, and deleted immediately after `fastboot stage`.
4. **No Shell Injection**: All `fastboot` / `termux-fastboot` invocations use `subprocess.run` with explicit argument lists (`shell=False`) and strict input validation.
5. **No Telemetry or Backdoors**: Zero analytics, zero third-party servers, zero persistent background services.

## Reporting a Vulnerability

If you discover a security vulnerability, please **do not** open a public issue with exploit details. Instead, report it privately via GitHub Security Advisories on your fork/repository.

We aim to acknowledge reports within 48 hours and release a fix as quickly as possible.
