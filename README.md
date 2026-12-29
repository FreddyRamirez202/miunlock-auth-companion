🌐 **Languages:** **English** · [中文 (简体)](docs/README.zh-CN.md) · [हिन्दी](docs/README.hi.md) · [Español](docs/README.es.md) · [Français](docs/README.fr.md)

# MiUnlock Auth Companion

[![CI](https://github.com/FreddyRamirez202/miunlock-auth-companion/actions/workflows/ci.yml/badge.svg)](https://github.com/FreddyRamirez202/miunlock-auth-companion/actions/workflows/ci.yml)

**An independent, free, and open-source (Apache 2.0) utility built with a security-first architecture to help legal owners of Xiaomi, Redmi, and POCO devices complete international mobile phone verification and obtain their official Mi Unlock session for Termux (`miunlock-ng`).**

> [!TIP]
> ### Download APK & Quick Start (3 Steps)
>
> **Direct APK Download:** **[Download `miunlock-auth-companion.apk` (v2.0.0)](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/download/v2.0.0/miunlock-auth-companion.apk)** · **[All Releases & `SHA256SUMS.txt`](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/latest)**
>
> 1. **Download & install** `miunlock-auth-companion.apk` from Releases on your Android phone.
> 2. **Open the app**, sign in with your **Xiaomi account** or **Google**, and enter/verify your mobile phone number via official SMS (`checkSafePhone=true`, any country or region).
> 3. **Done!** If you only needed to link your phone number to your Xiaomi account, tap **Close session** (`Cerrar sesión`). If you are unlocking with Termux, tap **Copy session for Termux** (`Copiar sesión para Termux`).

---

## Sole and Clear Purpose

The **sole purpose** of `miunlock-auth-companion` is to assist legal owners of Xiaomi devices to:

1. **Register, add, or link a verified mobile phone number** to their Xiaomi account — from any country or region (international ITU-T E.164 standard) — through Xiaomi's official verification flow (`checkSafePhone=true`), supporting both **Xiaomi account credentials** and **Google Sign-In**.
2. **Cleanly obtain their official Mi Unlock session** (`userId`, `passToken`, `deviceId`, and detected region) for use in Termux (`miunlock-ng`) or desktop environments, strictly complying with all requirements established by Xiaomi for legal bootloader unlocking.

---

## Non-Profit Consumer Contribution, Strict Compliance & Disclaimer

- **Non-Profit & Free**: This project is **100% free and open source**, created solely as a consumer contribution to help users meet the official requirements Xiaomi sets for legally unlocking devices they own. It has no commercial purpose and does not seek to profit from Xiaomi or exploit its services.
- **Strict Compliance**: `miunlock-auth-companion` and `miunlock-ng` communicate exclusively with official Xiaomi servers and **do not and will not bypass** mandatory waiting periods (7, 14, or 30 days), quotas, device-to-account binding, CAPTCHAs, or 2FA/SMS verifications.
- **Disclaimer**: This software is provided **"AS IS"**, without warranty of any kind, express or implied, under the [Apache License, Version 2.0](LICENSE). The authors and contributors are not responsible for misuse, data loss (unlocking the bootloader performs a factory reset), warranty voiding, or changes in Xiaomi's policies or APIs.
- **Non-Affiliation**: Xiaomi, Mi, MIUI, HyperOS, Redmi, and POCO are registered trademarks of Xiaomi Inc. This is an independent project and is **not affiliated with, endorsed by, sponsored by, or officially connected to Xiaomi Inc.**

---

## Security Guarantees

The project architecture is designed around minimal trust and full auditability:

- **`FLAG_SECURE`**: The Android app blocks screenshots, screen recordings, and preview thumbnails in the recent apps switcher while the sign-in session is active.
- **Strict HTTPS Allowlist**: The embedded WebView permits only HTTPS (port 443) connections to verified official Xiaomi domains (`account.xiaomi.com`, `account.mi.com`, `id.xiaomi.com`, `*.miui.com` unlock endpoints) and official providers required for Google Sign-In and reCAPTCHA. It blocks HTTP downgrades, `javascript:`/`file:`/`intent:` schemes, and third-party domains or trackers.
- **Clipboard Protection (`EXTRA_IS_SENSITIVE`)**: When copying the session JSON for Termux, the clipboard entry is flagged with `ClipDescription.EXTRA_IS_SENSITIVE` (Android 13+) to hide it from the system clipboard preview, and session data/cookies are cleared from memory on exit.
- **Zero Telemetry & Minimal Permissions**: The app requests only `android.permission.INTERNET`, with `usesCleartextTraffic="false"` and `allowBackup="false"`. It collects no metrics, analytics, or personal data.
- **Zero Opaque Binaries in Git**: This repository contains exclusively auditable source code (Java/XML and Python/Bash). No `.apk`, `.jar`, or signing keystores (`.keystore`/`.jks`) are committed to Git.
- **Verifiable Releases**: Ready-to-install builds of `miunlock-auth-companion.apk` are distributed **exclusively via GitHub Releases** alongside their `SHA256SUMS.txt` checksums, and can be reproducibly built from source.

For full security details and vulnerability reporting, see [SECURITY.md](SECURITY.md).

---

## How to Use `miunlock-auth-companion.apk` (Step by Step)

1. **Download the official APK** from the [Latest Release](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/latest) (`miunlock-auth-companion.apk` + `SHA256SUMS.txt`) and verify its integrity by comparing `sha256sum` against `SHA256SUMS.txt`. *(You can also build it yourself from source using the section below.)*
2. **Install `miunlock-auth-companion.apk`** on your Android phone (enable installation from the chosen source if Android prompts you).
3. **Open MiUnlock Auth Companion**: The app opens Xiaomi's official HTTPS sign-in portal directly with `checkSafePhone=true`.
4. **Sign in and verify your mobile number**:
   - Sign in with your **Xiaomi account** or **Google Sign-In**.
   - If your account does not yet have a verified phone number, Xiaomi will guide you through the official flow to **register, add, or link your mobile number** (any country/region in international `+<country_code>` format) via SMS code.
   - Complete any 2FA or CAPTCHA verification requested by Xiaomi.
5. **Copy your session securely**: Once official authentication completes, the app detects the unlock session and enables the button to copy the protected session JSON (`EXTRA_IS_SENSITIVE`) to your clipboard.
6. **Paste the session into Termux (`miunlock-ng`)**: Run `miunlock-ng login` or `miunlock-ng unlock` in Termux and paste the JSON when prompted interactively.
7. **Clear the session**: When finished, clear/close the session from inside the app to purge WebView cookies and temporary data.

---

## How to Build `miunlock-auth-companion.apk` from Source

Neither Gradle nor Android Studio is required; the build script uses the official Android SDK tools directly (`aapt2`, `javac`, `d8`, `zipalign`, and `apksigner`).

### Prerequisites
- **JDK 17** (`JAVA_HOME` pointing to your JDK 17 installation)
- **Android SDK** (`ANDROID_HOME` with `platforms;android-34` and `build-tools;34.0.0`)

### Build and Verify
```bash
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion

# 1. Run unit tests for the security policy and session extractor:
mkdir -p android-companion/build/test-classes
javac --release 11 -encoding UTF-8 -d android-companion/build/test-classes \
  android-companion/src/com/miunlockng/companion/SecurityPolicy.java \
  android-companion/src/com/miunlockng/companion/SessionExtractor.java \
  android-companion/tests/CompanionUnitTest.java
java -cp android-companion/build/test-classes CompanionUnitTest

# 2. Compile, align, sign, and verify the APK:
./android-companion/build-apk.sh
```

The built APK, verified with `apksigner verify --verbose`, is placed at:
`android-companion/build/miunlock-auth-companion.apk` (ignored by `.gitignore`), with its **SHA-256** digest printed to the console.

---

## Python Client for Termux & Desktop (`miunlock-ng`)

This repository also includes the 100% pure-Python `miunlock-ng` client to interact with your device in Fastboot mode from Termux (Android + USB OTG) or desktop (Linux, macOS, and Windows).

### Installation on Termux (Android + USB OTG)

1. Install **Termux** and **Termux:API** from [F-Droid](https://f-droid.org/).
2. Clone the repository and run the setup script:

```bash
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion
chmod +x setup.sh

# Interactive setup (will ask for explicit confirmation for termux-adb/termux-fastboot):
./setup.sh

# Or directly confirm installing termux-adb for USB OTG:
./setup.sh --install-termux-adb
```

### Installation on Desktop (Linux, macOS & Windows)

Prerequisites: **Python >= 3.9** and **`fastboot`** (`android-tools-fastboot` / `android-platform-tools`).

```bash
# Linux / macOS
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion
chmod +x setup.sh
./setup.sh
source .venv/bin/activate
```

```powershell
# Windows (PowerShell)
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

### Main `miunlock-ng` Commands

> **Warning**: Unlocking the bootloader **erases all data on the device** (factory reset). Make a complete backup before continuing.

```bash
# 1. Validate your international mobile number (ITU-T E.164, interactive prompt):
miunlock-ng phone-check

# 2. Check the connected device in Fastboot mode (Volume Down + Power):
miunlock-ng device-info

# 3. Sign in (recommended: --method browser using the session from MiUnlock Auth Companion):
miunlock-ng login --region auto --method browser

# 4. Safe dry run before unlocking (checks eligibility without modifying the bootloader):
miunlock-ng unlock --region auto --dry-run

# 5. Execute the official bootloader unlock:
miunlock-ng unlock --region auto
```

Useful options:
- `--method {browser,credentials}`: Authentication method (`browser` by default; `credentials` for interactive `getpass` input).
- `--region {auto,global,europe,india,russia,china}`: Official Xiaomi regional server.
- `--dry-run`: Verifies eligibility against `/api/v3/ahaUnlock` while skipping `fastboot stage` and `fastboot oem unlock`.
- `--debug`: Verbose output with automatic redaction of passwords, tokens, and phone numbers.

### Common Xiaomi Error Codes
- **Error `20041` (no verified phone number)**: Open `miunlock-auth-companion.apk` or visit `https://account.xiaomi.com/pass/auth/security/home` to link and verify your mobile number via SMS.
- **Error `20045` (region mismatch)**: Specify your account's correct region with `--region` (`global`, `europe`, `india`, `russia`, `china`).

---

## Automated Tests

```bash
pip install -e ".[dev]"
pytest -v
```

---

## License and Attribution

- Distributed under the **Apache License, Version 2.0**. See [LICENSE](LICENSE) and [NOTICE](NOTICE) for full legal notices and attribution.
