# Technical Plan: Android Companion APK (002)

## Architecture
1. **`SecurityPolicy.java`** (pure Java, testable on JVM without Android runtime):
   - Strict HTTPS-only URL validator (`isAllowedNavigationUrl`, `isAllowedResourceUrl`) permitting only official Xiaomi/MIUI/captcha HTTPS hosts (`account.xiaomi.com`, `*.xiaomi.com`, `*.miui.com`, plus Xiaomi's official static CDN/captcha hosts needed to render `account.xiaomi.com` login/SMS verification pages cleanly).
   - Blocks `http://`, `file://`, `javascript:`, `intent://`, embedded userinfo, non-443 ports, and non-allowlisted domains.
2. **`SessionExtractor.java`** (pure Java, testable on JVM):
   - Parses `CookieManager` cookie strings for `account.xiaomi.com` to extract `userId`, `passToken`, and optional `deviceId`.
   - Builds the clean JSON payload (`{"userId":"...","passToken":"...","deviceId":"...","region":"auto"}`) compatible with `termux_miunlock.auth.XiaomiAuthClient.parse_session_payload()`.
   - Safely escapes JSON strings without external JSON libraries (or using minimal RFC 8259 escaping).
3. **`MainActivity.java`**:
   - Enforces `FLAG_SECURE`, hardened `WebView` settings, custom `WebViewClient` delegating URL checks to `SecurityPolicy` and polling `CookieManager` on `onPageFinished()` to detect successful login (`userId` + `passToken`).
   - Top bar with 3 clear buttons: `Iniciar sesión`, `Registrar celular`, `Vincular celular`, plus `Copiar sesión` (enabled once logged in, with API 33+ `EXTRA_IS_SENSITIVE`) and `Limpiar` (wipes WebView cookies, cache, storage, and in-memory session).
   - `onDestroy()` wipes in-memory session and clears WebView session cookies/cache.
4. **`build-apk.sh`**:
   - Reproducible script using `$ANDROID_HOME` (defaulting to `~/.local/android-toolchain/android-sdk`) and `$JAVA_HOME` (defaulting to `~/.local/android-toolchain/jdk-17`).
   - Compiles resources (`aapt2 compile` + `aapt2 link`), compiles Java (`javac --release 11` against `android.jar`), converts bytecode (`d8`), aligns (`zipalign`), signs with a local debug keystore (`apksigner sign`), and verifies (`apksigner verify`).

## Multi-Agent Gates
- **Android Implementer (`self`)**: Writes `android-companion/` source, resources, manifest, `build-apk.sh`, and JVM unit tests.
- **Security Auditor (`security-auditor`)**: Audits `AndroidManifest.xml`, `network_security_config.xml`, `SecurityPolicy.java`, `SessionExtractor.java`, `MainActivity.java`, and `build-apk.sh`.
- **Code Reviewer (`code-reviewer`)**: Reviews correctness, UX, and compatibility with `miunlock-ng`.
