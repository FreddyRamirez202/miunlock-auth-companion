🌐 **语言:** [English](../README.md) · **中文 (简体)** · [हिन्दी](README.hi.md) · [Español](README.es.md) · [Français](README.fr.md)

# MiUnlock Auth Companion

[![CI](https://github.com/FreddyRamirez202/miunlock-auth-companion/actions/workflows/ci.yml/badge.svg)](https://github.com/FreddyRamirez202/miunlock-auth-companion/actions/workflows/ci.yml)

**一款独立、免费且开源（Apache 2.0）的安全优先实用工具，旨在帮助小米（Xiaomi）、红米（Redmi）及 POCO 设备的合法所有者完成国际手机号验证，并获取适用于 Termux（`miunlock-ng`）的官方小米解锁（Mi Unlock）会话。**

> [!TIP]
> ### 下载 APK 与快速开始（仅需 3 步）
>
> **APK 直接下载：** **[立即下载 `miunlock-auth-companion.apk` (v2.0.0)](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/download/v2.0.0/miunlock-auth-companion.apk)** · **[Releases 页面与 `SHA256SUMS.txt` 校验](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/latest)**
>
> 1. **下载并安装**：从 Releases 下载 `miunlock-auth-companion.apk` 并安装到你的 Android 手机上。
> 2. **登录并验证手机号**：打开应用，使用**小米账号**或 **Google 账号**登录，并通过官方短信输入并验证你的手机号码（`checkSafePhone=true`，支持任意国家/地区）。
> 3. **完成！** 如果你只是为了给小米账号绑定手机号，点击**关闭会话**（`Cerrar sesión`）即可；如果你正在使用 Termux 解锁，请点击**复制会话到 Termux**（`Copiar sesión para Termux`）。

---

## 唯一且明确的目的

`miunlock-auth-companion` 的**唯一目的**是协助小米设备的合法所有者：

1. **在小米账号中注册、添加或绑定已验证的手机号码**——不限国家或地区（国际 ITU-T E.164 标准）——通过小米官方验证流程（`checkSafePhone=true`），支持**小米账号密码登录**及 **Google 账号登录（Google Sign-In）**。
2. **安全、清晰地获取官方小米解锁会话**（`userId`、`passToken`、`deviceId` 及检测到的区域），以便在 Termux（`miunlock-ng`）或桌面环境中使用，严格遵守小米针对合法解锁 Bootloader 所制定的全部要求。

---

## 非营利消费者贡献、严格合规与免责声明

- **非营利且免费**：本项目 **100% 免费开源**，纯粹作为面向消费者的贡献而创建，用于帮助用户满足小米官方针对合法解锁自有设备所设定的要求。本项目无任何商业目的，不谋求从小米获利，也不滥用其服务。
- **严格合规**：`miunlock-auth-companion` 与 `miunlock-ng` 仅与小米官方服务器通信，**不会且绝不会绕过**强制等待期（7、14 或 30 天）、配额限制、设备与账号绑定、验证码（CAPTCHA）或双因素认证/短信验证（2FA/SMS）。
- **免责声明（Disclaimer）**：本软件依据 [Apache License, Version 2.0](../LICENSE) 按**“现状”（"AS IS"）**提供，不附带任何明示或暗示的担保。作者及贡献者不对误用、数据丢失（解锁 Bootloader 会恢复出厂设置）、保修失效或小米政策及 API 变更承担任何责任。
- **非关联声明**：Xiaomi、Mi、MIUI、HyperOS、Redmi 和 POCO 均为小米科技有限责任公司（Xiaomi Inc.）的注册商标。本项目为独立项目，**与小米公司（Xiaomi Inc.）无任何关联、未获其认可、赞助或官方合作**。

---

## 安全保障

本项目架构基于最小信任原则与完全可审计性设计：

- **`FLAG_SECURE`**：登录会话处于活动状态时，Android 应用会禁止截屏、录屏以及在最近任务切换器中显示界面预览。
- **严格的 HTTPS 白名单**：内置 WebView 仅允许通过 HTTPS（443 端口）连接至经过验证的小米官方域名（`account.xiaomi.com`、`account.mi.com`、`id.xiaomi.com`、`*.miui.com` 解锁接口）以及 Google Sign-In 和 reCAPTCHA 所需的官方服务商，阻止 HTTP 降级、`javascript:`/`file:`/`intent:` 协议以及任何第三方域名或追踪器。
- **剪贴板保护（`EXTRA_IS_SENSITIVE`）**：将 JSON 会话复制到 Termux 时，内容会标记为 `ClipDescription.EXTRA_IS_SENSITIVE`（Android 13+），避免在系统剪贴板预览中明文显示；退出应用时会自动清除内存中的会话与 Cookies。
- **零遥测与最小权限**：应用仅申请 `android.permission.INTERNET` 权限，并启用 `usesCleartextTraffic="false"` 与 `allowBackup="false"`。不收集任何指标、分析数据或个人隐私。
- **Git 仓库零不透明二进制文件**：本仓库仅包含完全可审计的源代码（Java/XML 与 Python/Bash），不提交任何 `.apk`、`.jar` 或签名密钥库（`.keystore`/`.jks`）。
- **可验证的 Releases 分发**：可直接安装的 `miunlock-auth-companion.apk` **仅通过 GitHub Releases 发布**，并附带 `SHA256SUMS.txt` 校验文件，也可直接从源代码完全复现构建。

有关完整安全策略及漏洞报告方式，请参阅 [SECURITY.md](../SECURITY.md)。

---

## 如何使用 `miunlock-auth-companion.apk`（分步指南）

1. **下载官方 APK**：前往 [最新 Release 页面](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/latest) 下载 `miunlock-auth-companion.apk` 和 `SHA256SUMS.txt`，并使用 `sha256sum` 校验文件完整性。*（你也可以按照下一节的步骤从源代码自行构建。）*
2. **安装 `miunlock-auth-companion.apk`**：在 Android 手机上安装该应用（如系统提示，请允许安装来自所选来源的应用）。
3. **打开 MiUnlock Auth Companion**：应用会直接打开带有 `checkSafePhone=true` 参数的小米官方 HTTPS 登录页面。
4. **登录并验证手机号**：
   - 使用你的**小米账号**或 **Google 账号（Google Sign-In）**登录。
   - 如果你的账号尚未绑定已验证手机号，小米会引导你进入官方流程，通过短信验证码**注册、添加或绑定你的手机号码**（支持任意国家/地区的国际格式 `+<国家代码>`）。
   - 按小米要求完成双因素认证（2FA）或验证码（CAPTCHA）校验。
5. **安全复制会话**：完成官方认证后，应用会自动识别解锁会话并启用复制按钮，将受保护的会话 JSON（`EXTRA_IS_SENSITIVE`）复制到剪贴板。
6. **在 Termux（`miunlock-ng`）中粘贴会话**：在 Termux 中运行 `miunlock-ng login` 或 `miunlock-ng unlock`，在交互提示处粘贴 JSON 即可。
7. **清除会话**：操作完成后，在应用内清除/关闭会话，以彻底清理 WebView 的 Cookies 和临时数据。

---

## 如何从源代码构建 `miunlock-auth-companion.apk`

无需 Gradle 或 Android Studio；构建脚本直接调用官方 Android SDK 工具（`aapt2`、`javac`、`d8`、`zipalign` 和 `apksigner`）。

### 前置要求
- **JDK 17**（将 `JAVA_HOME` 指向你的 JDK 17 安装目录）
- **Android SDK**（`ANDROID_HOME` 需包含 `platforms;android-34` 与 `build-tools;34.0.0`）

### 编译与验证
```bash
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion

# 1. 运行安全策略与会话提取单元测试：
mkdir -p android-companion/build/test-classes
javac --release 11 -encoding UTF-8 -d android-companion/build/test-classes \
  android-companion/src/com/miunlockng/companion/SecurityPolicy.java \
  android-companion/src/com/miunlockng/companion/SessionExtractor.java \
  android-companion/tests/CompanionUnitTest.java
java -cp android-companion/build/test-classes CompanionUnitTest

# 2. 编译、对齐、签名并验证 APK：
./android-companion/build-apk.sh
```

通过 `apksigner verify --verbose` 验证后的 APK 将生成于：
`android-companion/build/miunlock-auth-companion.apk`（已被 `.gitignore` 忽略），同时控制台会输出其 **SHA-256** 校验值。

---

## 适用于 Termux 与桌面端的 Python 客户端（`miunlock-ng`）

本仓库同时包含 100% 纯 Python 实现的 `miunlock-ng` 客户端，可通过 Termux（Android + USB OTG）或桌面端（Linux、macOS 和 Windows）与处于 Fastboot 模式的设备进行交互。

### 在 Termux 上安装（Android + USB OTG）

1. 从 [F-Droid](https://f-droid.org/) 安装 **Termux** 和 **Termux:API**。
2. 克隆仓库并运行安装脚本：

```bash
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion
chmod +x setup.sh

# 交互式安装（会明确询问是否安装 termux-adb/termux-fastboot）：
./setup.sh

# 或直接确认安装用于 USB OTG 的 termux-adb：
./setup.sh --install-termux-adb
```

### 在桌面端安装（Linux、macOS 和 Windows）

前置要求：**Python >= 3.9** 与 **`fastboot`**（`android-tools-fastboot` / `android-platform-tools`）。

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

### `miunlock-ng` 常用命令

> **警告**：解锁 Bootloader 会**清除设备上的所有数据**（恢复出厂设置）。请在继续之前完整备份重要数据。

```bash
# 1. 验证国际手机号码格式（ITU-T E.164，交互式输入）：
miunlock-ng phone-check

# 2. 检查已连接的 Fastboot 模式设备（音量下键 + 电源键）：
miunlock-ng device-info

# 3. 登录（推荐：使用 MiUnlock Auth Companion 获取的会话配合 --method browser）：
miunlock-ng login --region auto --method browser

# 4. 解锁前的安全模拟测试（查询解锁资格，不会修改 Bootloader）：
miunlock-ng unlock --region auto --dry-run

# 5. 执行官方 Bootloader 解锁：
miunlock-ng unlock --region auto
```

常用参数：
- `--method {browser,credentials}`：认证方式（默认为 `browser`；`credentials` 使用 `getpass` 进行交互式输入）。
- `--region {auto,global,europe,india,russia,china}`：小米官方区域服务器。
- `--dry-run`：向 `/api/v3/ahaUnlock` 验证解锁资格，跳过 `fastboot stage` 与 `fastboot oem unlock`。
- `--debug`：输出详细调试日志，并自动脱敏密码、令牌及手机号码。

### 常见小米错误码处理
- **错误 `20041`（未绑定已验证手机号）**：打开 `miunlock-auth-companion.apk` 或访问 `https://account.xiaomi.com/pass/auth/security/home`，通过短信验证绑定手机号码。
- **错误 `20045`（区域不匹配）**：通过 `--region` 指定账号所属的正确区域（`global`、`europe`、`india`、`russia`、`china`）。

---

## 自动化测试

```bash
pip install -e ".[dev]"
pytest -v
```

---

## 许可证与归属

- 本项目基于 **Apache License, Version 2.0** 发布。完整法律声明与归属信息请参阅 [LICENSE](../LICENSE) 和 [NOTICE](../NOTICE)。
