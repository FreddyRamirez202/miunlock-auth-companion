🌐 **भाषाएँ:** [English](../README.md) · [中文 (简体)](README.zh-CN.md) · **हिन्दी** · [Español](README.es.md) · [Français](README.fr.md)

# MiUnlock Auth Companion

[![CI](https://github.com/FreddyRamirez202/miunlock-auth-companion/actions/workflows/ci.yml/badge.svg)](https://github.com/FreddyRamirez202/miunlock-auth-companion/actions/workflows/ci.yml)

**एक स्वतंत्र, निःशुल्क और ओपन-सोर्स (Apache 2.0) यूटिलिटी, जिसे कड़ी सुरक्षा को प्राथमिकता देते हुए बनाया गया है ताकि Xiaomi, Redmi और POCO डिवाइस के वैध मालिक अंतरराष्ट्रीय मोबाइल नंबर सत्यापन पूरा कर सकें और Termux (`miunlock-ng`) के लिए अपना आधिकारिक Mi Unlock सेशन प्राप्त कर सकें।**

> [!TIP]
> ### APK डाउनलोड और त्वरित शुरुआत (3 आसान चरण)
>
> **सीधा APK डाउनलोड:** **[`miunlock-auth-companion.apk` (v2.0.0) डाउनलोड करें](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/download/v2.0.0/miunlock-auth-companion.apk)** · **[सभी Releases और `SHA256SUMS.txt` चेकसम](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/latest)**
>
> 1. **डाउनलोड और इंस्टॉल करें**: Releases से `miunlock-auth-companion.apk` डाउनलोड करें और अपने Android फ़ोन पर इंस्टॉल करें।
> 2. **लॉग इन और नंबर सत्यापित करें**: ऐप खोलें, अपने **Xiaomi खाते** या **Google** से साइन इन करें, और आधिकारिक SMS के माध्यम से अपना मोबाइल नंबर दर्ज व सत्यापित करें (`checkSafePhone=true`, किसी भी देश या क्षेत्र के लिए)।
> 3. **हो गया!** यदि आपको केवल अपने Xiaomi खाते से फ़ोन नंबर लिंक करना था, तो **सेशन बंद करें** (`Cerrar sesión`) पर टैप करें। यदि आप Termux से अनलॉक कर रहे हैं, तो **Termux के लिए सेशन कॉपी करें** (`Copiar sesión para Termux`) पर टैप करें।

---

## एकमात्र और स्पष्ट उद्देश्य

`miunlock-auth-companion` का **एकमात्र उद्देश्य** Xiaomi डिवाइस के वैध मालिकों की सहायता करना है ताकि वे:

1. **अपने Xiaomi खाते में एक सत्यापित मोबाइल नंबर पंजीकृत, जोड़ या लिंक कर सकें** — किसी भी देश या क्षेत्र से (अंतरराष्ट्रीय ITU-T E.164 मानक) — Xiaomi के आधिकारिक सत्यापन प्रवाह (`checkSafePhone=true`) के माध्यम से, जिसमें **Xiaomi खाता क्रेडेंशियल** और **Google Sign-In** दोनों का समर्थन शामिल है।
2. **अपना आधिकारिक Mi Unlock सेशन सुरक्षित रूप से प्राप्त कर सकें** (`userId`, `passToken`, `deviceId` और पहचाना गया क्षेत्र), ताकि इसे Termux (`miunlock-ng`) या डेस्कटॉप पर उपयोग किया जा सके और वैध बूटलोडर अनलॉकिंग के लिए Xiaomi द्वारा निर्धारित सभी शर्तों का सख्ती से पालन किया जा सके।

---

## गैर-लाभकारी उपभोक्ता योगदान, कड़ा अनुपालन और अस्वीकरण

- **गैर-लाभकारी और निःशुल्क**: यह प्रोजेक्ट **100% निःशुल्क और ओपन-सोर्स** है, जिसे केवल उपभोक्ताओं के लिए एक योगदान के रूप में बनाया गया है ताकि वे अपने स्वयं के डिवाइस को कानूनी रूप से अनलॉक करने के लिए Xiaomi द्वारा निर्धारित आधिकारिक आवश्यकताओं को पूरा कर सकें। इसका कोई व्यावसायिक उद्देश्य नहीं है और यह Xiaomi से लाभ कमाने या उसकी सेवाओं का दुरुपयोग करने का प्रयास नहीं करता।
- **कड़ा अनुपालन**: `miunlock-auth-companion` और `miunlock-ng` केवल आधिकारिक Xiaomi सर्वरों के साथ संचार करते हैं और **अनिवार्य प्रतीक्षा अवधि (7, 14 या 30 दिन), कोटा, डिवाइस-खाता बाइंडिंग, CAPTCHA या 2FA/SMS सत्यापन को कभी बायपास नहीं करते और न ही करेंगे**।
- **अस्वीकरण (*Disclaimer*)**: यह सॉफ़्टवेयर [Apache License, Version 2.0](../LICENSE) के अंतर्गत **"जैसा है" (*AS IS*)** आधार पर बिना किसी व्यक्त या निहित वारंटी के प्रदान किया जाता है। दुरुपयोग, डेटा हानि (बूटलोडर अनलॉक करने से डिवाइस फ़ैक्टरी रीसेट हो जाता है), वारंटी समाप्त होने या Xiaomi की नीतियों अथवा API में बदलाव के लिए लेखक और योगदानकर्ता उत्तरदायी नहीं हैं।
- **गैर-संबद्धता**: Xiaomi, Mi, MIUI, HyperOS, Redmi और POCO, Xiaomi Inc. के पंजीकृत ट्रेडमार्क हैं। यह एक स्वतंत्र प्रोजेक्ट है और **Xiaomi Inc. से संबद्ध, समर्थित, प्रायोजित या आधिकारिक रूप से जुड़ा हुआ नहीं है।**

---

## सुरक्षा गारंटी

इस प्रोजेक्ट की संरचना न्यूनतम विश्वास और पूर्ण ऑडिटेबिलिटी के सिद्धांत पर बनाई गई है:

- **`FLAG_SECURE`**: जब साइन-इन सेशन सक्रिय होता है, तो Android ऐप स्क्रीनशॉट, स्क्रीन रिकॉर्डिंग और रीसेंट ऐप्स स्विचर में प्रीव्यू थंबनेल को ब्लॉक कर देता है।
- **सख्त HTTPS अनुमति-सूची (Allowlist)**: एम्बेडेड WebView केवल सत्यापित आधिकारिक Xiaomi डोमेन (`account.xiaomi.com`, `account.mi.com`, `id.xiaomi.com`, `*.miui.com` अनलॉक एंडपॉइंट) और Google Sign-In व reCAPTCHA के लिए आवश्यक आधिकारिक प्रदाताओं से HTTPS (पोर्ट 443) कनेक्शन की अनुमति देता है। यह HTTP डाउनग्रेड, `javascript:`/`file:`/`intent:` स्कीम और थर्ड-पार्टी डोमेन या ट्रैकर्स को ब्लॉक करता है।
- **क्लिपबोर्ड सुरक्षा (`EXTRA_IS_SENSITIVE`)**: Termux के लिए सेशन JSON कॉपी करते समय डेटा को `ClipDescription.EXTRA_IS_SENSITIVE` (Android 13+) के रूप में चिह्नित किया जाता है ताकि यह सिस्टम क्लिपबोर्ड प्रीव्यू में न दिखे, और बाहर निकलने पर मेमोरी से सेशन व कुकीज़ साफ़ कर दी जाती हैं।
- **शून्य टेलीमेट्री और न्यूनतम अनुमतियाँ**: ऐप केवल `android.permission.INTERNET` की अनुमति मांगता है, जिसमें `usesCleartextTraffic="false"` और `allowBackup="false"` सेट हैं। यह कोई मेट्रिक्स, एनालिटिक्स या व्यक्तिगत डेटा एकत्र नहीं करता।
- **Git में कोई अपारदर्शी बाइनरी नहीं**: इस रिपॉजिटरी में केवल पूरी तरह ऑडिट करने योग्य सोर्स कोड (Java/XML और Python/Bash) है। Git में कोई `.apk`, `.jar` या साइनिंग कीस्टोर (`.keystore`/`.jks`) शामिल नहीं है।
- **सत्यापन योग्य Releases वितरण**: इंस्टॉल करने के लिए तैयार `miunlock-auth-companion.apk` बिल्ड **केवल GitHub Releases के माध्यम से** उनकी `SHA256SUMS.txt` चेकसम फ़ाइल के साथ प्रकाशित किए जाते हैं, और इन्हें सोर्स कोड से पूरी तरह पुनः निर्मित किया जा सकता है।

पूर्ण सुरक्षा विवरण और संवेदनशीलता (vulnerability) रिपोर्टिंग के लिए [SECURITY.md](../SECURITY.md) देखें।

---

## `miunlock-auth-companion.apk` का उपयोग कैसे करें (चरण-दर-चरण)

1. **आधिकारिक APK डाउनलोड करें**: [नवीनतम Release](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/latest) से `miunlock-auth-companion.apk` और `SHA256SUMS.txt` डाउनलोड करें और `sha256sum` की तुलना `SHA256SUMS.txt` से करके उसकी अखंडता सत्यापित करें। *(आप नीचे दिए गए अनुभाग का पालन करके इसे सोर्स कोड से स्वयं भी बिल्ड कर सकते हैं।)*
2. **`miunlock-auth-companion.apk` इंस्टॉल करें**: इसे अपने Android फ़ोन पर इंस्टॉल करें (यदि Android पूछे, तो चुने गए स्रोत से इंस्टॉलेशन की अनुमति दें)।
3. **MiUnlock Auth Companion खोलें**: ऐप सीधे `checkSafePhone=true` के साथ Xiaomi का आधिकारिक HTTPS साइन-इन पोर्टल खोलेगा।
4. **साइन इन करें और अपना मोबाइल नंबर सत्यापित करें**:
   - अपने **Xiaomi खाते** या **Google Sign-In** से लॉग इन करें।
   - यदि आपके खाते में अभी तक कोई सत्यापित फ़ोन नंबर नहीं है, तो Xiaomi आपको SMS कोड के माध्यम से **अपना मोबाइल नंबर पंजीकृत, जोड़ने या लिंक करने** (किसी भी देश/क्षेत्र के अंतरराष्ट्रीय `+<देश_कोड>` प्रारूप में) के आधिकारिक प्रवाह में मार्गदर्शन करेगा।
   - Xiaomi द्वारा मांगा गया कोई भी 2FA या CAPTCHA सत्यापन पूरा करें।
5. **अपना सेशन सुरक्षित रूप से कॉपी करें**: आधिकारिक प्रमाणीकरण पूरा होते ही ऐप अनलॉक सेशन को पहचान लेगा और सुरक्षित सेशन JSON (`EXTRA_IS_SENSITIVE`) को क्लिपबोर्ड पर कॉपी करने का बटन सक्रिय कर देगा।
6. **Termux (`miunlock-ng`) में सेशन पेस्ट करें**: Termux में `miunlock-ng login` या `miunlock-ng unlock` चलाएँ और इंटरैक्टिव प्रॉम्प्ट आने पर JSON पेस्ट करें।
7. **सेशन साफ़ करें**: काम पूरा होने पर, WebView कुकीज़ और अस्थायी डेटा हटाने के लिए ऐप के भीतर से सेशन साफ़/बंद कर दें।

---

## सोर्स कोड से `miunlock-auth-companion.apk` कैसे बिल्ड करें

इसके लिए Gradle या Android Studio की आवश्यकता नहीं है; बिल्ड स्क्रिप्ट सीधे आधिकारिक Android SDK टूल (`aapt2`, `javac`, `d8`, `zipalign` और `apksigner`) का उपयोग करती है।

### पूर्वापेक्षाएँ
- **JDK 17** (`JAVA_HOME` आपके JDK 17 इंस्टॉलेशन की ओर संकेत करता हो)
- **Android SDK** (`ANDROID_HOME` में `platforms;android-34` और `build-tools;34.0.0` स्थापित हों)

### बिल्ड और सत्यापन
```bash
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion

# 1. सुरक्षा नीति और सेशन एक्सट्रैक्टर के यूनिट टेस्ट चलाएँ:
mkdir -p android-companion/build/test-classes
javac --release 11 -encoding UTF-8 -d android-companion/build/test-classes \
  android-companion/src/com/miunlockng/companion/SecurityPolicy.java \
  android-companion/src/com/miunlockng/companion/SessionExtractor.java \
  android-companion/tests/CompanionUnitTest.java
java -cp android-companion/build/test-classes CompanionUnitTest

# 2. APK को कम्पाइल, अलाइन, साइन और सत्यापित करें:
./android-companion/build-apk.sh
```

`apksigner verify --verbose` से सत्यापित APK यहाँ तैयार होगी:
`android-companion/build/miunlock-auth-companion.apk` (`.gitignore` द्वारा अनदेखा किया गया पथ), और उसका **SHA-256** डाइजेस्ट कंसोल में प्रिंट होगा।

---

## Termux और डेस्कटॉप के लिए Python क्लाइंट (`miunlock-ng`)

इस रिपॉजिटरी में 100% शुद्ध Python क्लाइंट `miunlock-ng` भी शामिल है, जिससे आप Termux (Android + USB OTG) या डेस्कटॉप (Linux, macOS और Windows) से Fastboot मोड में जुड़े डिवाइस के साथ कार्य कर सकते हैं।

### Termux पर इंस्टॉलेशन (Android + USB OTG)

1. [F-Droid](https://f-droid.org/) से **Termux** और **Termux:API** इंस्टॉल करें।
2. रिपॉजिटरी क्लोन करें और सेटअप स्क्रिप्ट चलाएँ:

```bash
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion
chmod +x setup.sh

# इंटरैक्टिव इंस्टॉलेशन (termux-adb/termux-fastboot के लिए स्पष्ट पुष्टि मांगेगा):
./setup.sh

# या USB OTG के लिए termux-adb की सीधी पुष्टि के साथ:
./setup.sh --install-termux-adb
```

### डेस्कटॉप पर इंस्टॉलेशन (Linux, macOS और Windows)

पूर्वापेक्षाएँ: **Python >= 3.9** और **`fastboot`** (`android-tools-fastboot` / `android-platform-tools`)।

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

### `miunlock-ng` के मुख्य कमांड

> **चेतावनी**: बूटलोडर अनलॉक करने से **डिवाइस का सारा डेटा मिट जाता है** (फ़ैक्टरी रीसेट)। आगे बढ़ने से पहले पूरा बैकअप ले लें।

```bash
# 1. अपना अंतरराष्ट्रीय मोबाइल नंबर जांचें (ITU-T E.164, इंटरैक्टिव इनपुट):
miunlock-ng phone-check

# 2. Fastboot मोड (वॉल्यूम डाउन + पावर) में जुड़े डिवाइस की जांच करें:
miunlock-ng device-info

# 3. लॉग इन करें (अनुशंसित: MiUnlock Auth Companion के सेशन के साथ --method browser):
miunlock-ng login --region auto --method browser

# 4. अनलॉक से पहले सुरक्षित ड्राई-रन (बूटलोडर बदले बिना पात्रता जांचता है):
miunlock-ng unlock --region auto --dry-run

# 5. आधिकारिक बूटलोडर अनलॉक निष्पादित करें:
miunlock-ng unlock --region auto
```

उपयोगी विकल्प:
- `--method {browser,credentials}`: प्रमाणीकरण विधि (डिफ़ॉल्ट रूप से `browser`; `getpass` इंटरैक्टिव इनपुट के लिए `credentials`)।
- `--region {auto,global,europe,india,russia,china}`: Xiaomi का आधिकारिक क्षेत्रीय सर्वर।
- `--dry-run`: `fastboot stage` और `fastboot oem unlock` को छोड़कर `/api/v3/ahaUnlock` पर पात्रता की जांच करता है।
- `--debug`: विस्तृत लॉग आउटपुट, जिसमें पासवर्ड, टोकन और फ़ोन नंबर स्वतः छिपा (redact) दिए जाते हैं।

### सामान्य Xiaomi त्रुटि कोड
- **त्रुटि `20041` (कोई सत्यापित फ़ोन नंबर नहीं)**: SMS के माध्यम से अपना मोबाइल नंबर लिंक और सत्यापित करने के लिए `miunlock-auth-companion.apk` खोलें या `https://account.xiaomi.com/pass/auth/security/home` पर जाएँ।
- **त्रुटि `20045` (क्षेत्र मेल नहीं खाता)**: `--region` (`global`, `europe`, `india`, `russia`, `china`) के साथ अपने खाते का सही क्षेत्र निर्दिष्ट करें।

---

## स्वचालित परीक्षण (Automated Tests)

```bash
pip install -e ".[dev]"
pytest -v
```

---

## लाइसेंस और श्रेय

- **Apache License, Version 2.0** के अंतर्गत वितरित। पूर्ण कानूनी सूचनाओं और श्रेय के लिए [LICENSE](../LICENSE) और [NOTICE](../NOTICE) देखें।
