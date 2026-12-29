# Specification: Android Companion APK — MiUnlock Auth Companion (002)

## 1. Objective
Provide a clean-room, 100% open-source, auditable Android companion application (`android-companion/`) that replaces the obsolete and opaque `account.apk` from `RohitVerma882/termux-miunlock`.

Its sole purpose is to let users on Android:
1. **Register a new Xiaomi account or sign into an existing one using a mobile phone number from any country/region** (supporting official Xiaomi SMS/2FA/CAPTCHA verification directly on `account.xiaomi.com`).
2. **Verify or link a phone number** on an existing Xiaomi account (`https://account.xiaomi.com/pass/auth/security/home`).
3. **Capture the official `serviceLogin?sid=unlockApi` session response** (`userId`, `passToken`, `deviceId`, `region`) strictly in memory and copy it safely to the clipboard for pasting into `miunlock-ng` in Termux.

## 2. Tech Stack & Build
- **Language**: Java 17 (pure Android Framework APIs — zero third-party Maven/Gradle dependencies, zero telemetry, zero Play Services)
- **Android API**: `minSdk 24` (Android 7.0), `targetSdk 34` (Android 14), `compileSdk 34`
- **Build Toolchain**: Portable OpenJDK 17 + official Android SDK (`platforms;android-34`, `build-tools;34.0.0`: `aapt2`, `javac`, `d8`, `zipalign`, `apksigner`)
- **Output Artifact**: Local signed APK (`android-companion/build/miunlock-auth-companion-debug.apk`, gitignored — never committed as an opaque binary)

## 3. Project Structure
```
android-companion/
├── AndroidManifest.xml
├── build-apk.sh
├── res/
│   ├── layout/activity_main.xml
│   ├── values/strings.xml
│   ├── values/styles.xml
│   └── xml/network_security_config.xml
└── src/com/miunlockng/companion/
    ├── MainActivity.java
    ├── SecurityPolicy.java
    └── SessionExtractor.java
```

## 4. Security Requirements (Mandatory)
1. **Strict HTTPS Host Allowlist (`SecurityPolicy.java`)**:
   - `WebViewClient.shouldOverrideUrlLoading()` MUST block all non-HTTPS schemes (`http://`, `file://`, `javascript:`, `content://`, `intent://`) and any host outside official Xiaomi authentication/captcha domains (`account.xiaomi.com`, `*.account.xiaomi.com`, `*.xiaomi.com` auth/captcha assets, `*.miui.com` STS endpoints).
   - `network_security_config.xml` MUST enforce `cleartextTrafficPermitted="false"`.
2. **Zero Persistent Storage & Screen Protection**:
   - `android:allowBackup="false"` and `android:usesCleartextTraffic="false"` in `AndroidManifest.xml`.
   - `WindowManager.LayoutParams.FLAG_SECURE` enabled on `MainActivity` to prevent screenshots/screen-recording of passwords and tokens.
   - `WebView` settings hardened: `setAllowFileAccess(false)`, `setAllowContentAccess(false)`, `setSavePassword(false)`, `setSaveFormData(false)`, `setDomStorageEnabled(true)` (required by `account.xiaomi.com` login UI), `setMixedContentMode(MIXED_CONTENT_NEVER_ALLOW)`.
   - Clear WebView cookies, cache, and form data automatically via a "Limpiar sesión" button AND on `onDestroy()`.
3. **Sensitive Clipboard Protection**:
   - On Android 13+ (API 33+), mark copied session JSON with `ClipDescription.EXTRA_IS_SENSITIVE = true` so the OS hides it from clipboard previews.
   - Display only masked/summary fields (`userId` + detected `region`) on screen; never render `passToken` in plaintext in the UI or logcat (`Log.*` must never log tokens/cookies/passwords).
4. **Minimal Permissions**:
   - ONLY `android.permission.INTERNET` in `AndroidManifest.xml`. No storage, SMS, contacts, location, or camera permissions.

## 5. Success Criteria
1. APK compiles cleanly with `aapt2`, `javac`, `d8`, `zipalign`, and passes `apksigner verify --verbose`.
2. Zero third-party binaries or dependencies bundled; APK size < 500 KB.
3. **Clean Full-Screen UI (Zero Clutter)**:
   - No bulky top bar and no permanent bottom bar obstructing Xiaomi's login/registration UI.
   - WebView occupies 100% of the screen cleanly (with only a subtle 2dp top progress bar while loading).
4. **Seamless `checkSafePhone=true` Phone Binding & `/sts` Interception**:
   - The login entry URL MUST include `checkSafePhone=true` (`https://account.xiaomi.com/pass/serviceLogin?sid=unlockApi&json=false&passive=true&hidden=false&checkSafePhone=true`), matching Xiaomi's official unlock-tool login flow so Xiaomi automatically prompts users (even on existing accounts, regardless of country/region) to link and verify their mobile phone number when required.
   - As soon as Xiaomi finishes phone verification and redirects to `*.unlock.update*.miui.com/sts` (an API-only endpoint that otherwise triggers `net::ERR_HTTP_RESPONSE_CODE_FAILURE`), the app intercepts the redirect, captures `userId` + `passToken` + detected `region` in memory, and displays a sleek, full-screen dark completion card with:
     - Masked account ID & region
     - **Copiar sesión para Termux** (with API 33+ `EXTRA_IS_SENSITIVE = true`)
     - **Registrar / Vincular número celular** (opens `account.xiaomi.com/pass/auth/security/home` cleanly for any country/region)
     - **Cerrar sesión** (wipes cookies, cache, storage, and clipboard)
5. **Official Google OAuth Sign-In Support**:
   - `SecurityPolicy` allows official HTTPS Google OAuth hosts (`accounts.google.com`, `ssl.gstatic.com`, `apis.google.com`, `oauth2.googleapis.com`) so tapping "Iniciar sesión con Google" on Xiaomi's login page works safely without false "URL bloqueada" errors.
6. Passes `security-auditor` review with zero Critical/High findings, plus automated JVM unit tests for `SecurityPolicy` and `SessionExtractor`.
