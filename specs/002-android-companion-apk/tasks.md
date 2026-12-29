# Tasks: Android Companion APK (002)

- [x] **T1: Spec Kit 002 Specification, Plan & Tasks**
  - Files: `specs/002-android-companion-apk/{spec,plan,tasks}.md`

- [x] **T2: Install Portable OpenJDK 17 + Android SDK (`platforms;android-34`, `build-tools;34.0.0`)**
  - Location: `~/.local/android-toolchain/`
  - Verify: `javac -version`, `aapt2 version`, `apksigner version`

- [x] **T3: Implement `android-companion/` (Delegated to subagent)**
  - Files: `android-companion/AndroidManifest.xml`, `res/**`, `src/com/miunlockng/companion/{SecurityPolicy,SessionExtractor,MainActivity}.java`, `build-apk.sh`, `tests/` (JVM unit tests)

- [x] **T4: Security Audit & Code Review (Delegated to `security-auditor` & `code-reviewer`)**
  - Acceptance: Zero Critical/High findings; strict WebView hardening, zero credential leaks, `FLAG_SECURE`, `EXTRA_IS_SENSITIVE`.

- [x] **T5: Compile, Sign, Verify APK & Run JVM Unit Tests**
  - Verify: `./android-companion/build-apk.sh` succeeds, `apksigner verify --verbose` passes, JVM tests pass, and `pytest -v` still passes 100%.
