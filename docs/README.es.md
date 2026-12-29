🌐 **Idiomas:** [English](../README.md) · [中文 (简体)](README.zh-CN.md) · [हिन्दी](README.hi.md) · **Español** · [Français](README.fr.md)

# MiUnlock Auth Companion

[![CI](https://github.com/FreddyRamirez202/miunlock-auth-companion/actions/workflows/ci.yml/badge.svg)](https://github.com/FreddyRamirez202/miunlock-auth-companion/actions/workflows/ci.yml)

**Utilidad independiente, gratuita y de código abierto (Apache 2.0) diseñada con un enfoque estricto de seguridad para ayudar a propietarios legítimos de dispositivos Xiaomi, Redmi y POCO a completar la verificación de número telefónico internacional y obtener su sesión oficial de Mi Unlock para Termux (`miunlock-ng`).**

> [!TIP]
> ### Descargar APK e Inicio Rápido (3 pasos)
>
> **Descarga directa de la APK:** **[Descargar `miunlock-auth-companion.apk` (v2.0.0)](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/download/v2.0.0/miunlock-auth-companion.apk)** · **[Releases y verificación `SHA256SUMS.txt`](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/latest)**
>
> 1. **Descarga e instala** `miunlock-auth-companion.apk` desde Releases en tu teléfono Android.
> 2. **Abre la app**, inicia sesión con tu **cuenta Xiaomi** o con **Google**, e ingresa y verifica tu número de teléfono móvil por SMS oficial (`checkSafePhone=true`, cualquier país o región).
> 3. **¡Listo!** Si solo necesitabas vincular tu número telefónico a tu cuenta Xiaomi, toca **Cerrar sesión**. Si vas a desbloquear con Termux, toca **Copiar sesión para Termux**.

---

## Propósito único y claro

El **único propósito** de `miunlock-auth-companion` es asistir a los propietarios legítimos de dispositivos Xiaomi para:

1. **Registrar, agregar o vincular un número de teléfono móvil verificado** en su cuenta Xiaomi —sin importar el país o la región (estándar internacional ITU-T E.164)— mediante el flujo oficial de Xiaomi (`checkSafePhone=true`), tanto iniciando sesión con **credenciales de Xiaomi** como con **Google Sign-In**.
2. **Obtener limpiamente su sesión oficial de Mi Unlock** (`userId`, `passToken`, `deviceId` y región detectada) para utilizarla en Termux (`miunlock-ng`) o escritorio, cumpliendo estrictamente todos los requisitos establecidos por Xiaomi para el desbloqueo legal del bootloader.

---

## Aporte gratuito al consumidor, sin fines de lucro y descargo de responsabilidad

- **Sin fines de lucro**: este proyecto es **100% gratuito y de código abierto**, creado únicamente como un aporte a los consumidores para cumplir los requisitos oficiales que Xiaomi solicita para el desbloqueo legal de dispositivos propios. No tiene fines comerciales ni busca lucrarse de Xiaomi ni explotar sus servicios.
- **Cumplimiento estricto**: `miunlock-auth-companion` y `miunlock-ng` interactúan exclusivamente con los servidores oficiales de Xiaomi y **no evaden ni evadirán** tiempos de espera obligatorios (7, 14 o 30 días), cuotas, vinculación de cuenta en el dispositivo, CAPTCHAs ni verificaciones 2FA/SMS.
- **Descargo de responsabilidad (*Disclaimer*)**: este software se entrega **"TAL CUAL" (*AS IS*)**, sin garantías expresas ni implícitas, bajo la [Apache License, Version 2.0](../LICENSE). Los autores y colaboradores no se hacen responsables por uso indebido, pérdida de datos (desbloquear el bootloader restablece el dispositivo de fábrica), anulación de garantía ni cambios en las políticas o APIs de Xiaomi.
- **No afiliación**: Xiaomi, Mi, MIUI, HyperOS, Redmi y POCO son marcas registradas de Xiaomi Inc. Este proyecto es independiente y **no está afiliado, respaldado, patrocinado ni conectado oficialmente con Xiaomi Inc.**

---

## Garantías de seguridad

La arquitectura del proyecto ha sido diseñada bajo un principio de confianza mínima y auditabilidad total:

- **`FLAG_SECURE`**: la aplicación Android bloquea capturas de pantalla, grabaciones de pantalla y vistas previas en el selector de aplicaciones recientes mientras la sesión de inicio está activa.
- **Lista blanca HTTPS estricta**: el WebView integrado permite únicamente conexiones HTTPS (puerto 443) hacia dominios oficiales verificados de Xiaomi (`account.xiaomi.com`, `account.mi.com`, `id.xiaomi.com`, `*.miui.com` de desbloqueo) y proveedores oficiales requeridos para Google Sign-In y reCAPTCHA. Bloquea downgrades HTTP, esquemas `javascript:`/`file:`/`intent:` y dominios de terceros o rastreadores.
- **Protección del portapapeles (`EXTRA_IS_SENSITIVE`)**: al copiar la sesión JSON hacia Termux, el dato se marca con `ClipDescription.EXTRA_IS_SENSITIVE` (Android 13+) para evitar que se muestre en la vista previa del portapapeles del sistema, y la sesión se limpia de memoria y cookies al salir.
- **Cero telemetría y cero permisos innecesarios**: la app solicita únicamente `android.permission.INTERNET`, con `usesCleartextTraffic="false"` y `allowBackup="false"`. No recolecta métricas, analíticas ni datos personales.
- **Cero binarios opacos en Git**: este repositorio contiene exclusivamente código fuente auditable (Java/XML y Python/Bash). No se versionan archivos `.apk`, `.jar` ni almacenes de llaves (`.keystore`/`.jks`).
- **Distribución verificable en Releases**: las compilaciones listas para instalar de `miunlock-auth-companion.apk` se publican **únicamente en GitHub Releases** acompañadas de su archivo de verificación `SHA256SUMS.txt`, y pueden reproducirse íntegramente desde el código fuente.

Para detalles completos de seguridad y reporte de vulnerabilidades, consulta [SECURITY.md](../SECURITY.md).

---

## Cómo usar `miunlock-auth-companion.apk` (paso a paso)

1. **Descarga la APK oficial** desde la [última versión en Releases](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/latest) (`miunlock-auth-companion.apk` + `SHA256SUMS.txt`) y verifica su integridad comparando `sha256sum` con `SHA256SUMS.txt`. *(También puedes compilarla tú mismo desde cero siguiendo la sección siguiente.)*
2. **Instala `miunlock-auth-companion.apk`** en tu teléfono Android (habilita la instalación desde la fuente elegida si Android lo solicita).
3. **Abre MiUnlock Auth Companion**: la app abrirá directamente el portal oficial HTTPS de Xiaomi con `checkSafePhone=true`.
4. **Inicia sesión y verifica tu número móvil**:
   - Inicia sesión con tu **cuenta Xiaomi** o con **Google Sign-In**.
   - Si tu cuenta aún no tiene un teléfono verificado, Xiaomi te guiará en el flujo oficial para **registrar, agregar o vincular tu número celular** (cualquier país/región en formato internacional `+<código_país>`) mediante código SMS.
   - Completa cualquier verificación 2FA o CAPTCHA que solicite Xiaomi.
5. **Copia tu sesión de forma segura**: una vez completada la autenticación oficial, la app detectará la sesión de desbloqueo y habilitará el botón para copiar el JSON de sesión protegido (`EXTRA_IS_SENSITIVE`) al portapapeles.
6. **Pega la sesión en Termux (`miunlock-ng`)**: ejecuta `miunlock-ng login` o `miunlock-ng unlock` en Termux y pega el JSON cuando se te solicite de forma interactiva.
7. **Limpia la sesión**: al finalizar, cierra la sesión desde la propia app para purgar cookies y datos temporales del WebView.

---

## Cómo compilar `miunlock-auth-companion.apk` desde cero

No es necesario Gradle ni Android Studio; el compilador usa directamente las herramientas oficiales del Android SDK (`aapt2`, `javac`, `d8`, `zipalign` y `apksigner`).

### Requisitos previos
- **JDK 17** (`JAVA_HOME` apuntando a tu instalación de JDK 17)
- **Android SDK** (`ANDROID_HOME` con `platforms;android-34` y `build-tools;34.0.0`)

### Compilar y verificar
```bash
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion

# 1. Ejecutar las pruebas unitarias de la política de seguridad y extracción de sesión:
mkdir -p android-companion/build/test-classes
javac --release 11 -encoding UTF-8 -d android-companion/build/test-classes \
  android-companion/src/com/miunlockng/companion/SecurityPolicy.java \
  android-companion/src/com/miunlockng/companion/SessionExtractor.java \
  android-companion/tests/CompanionUnitTest.java
java -cp android-companion/build/test-classes CompanionUnitTest

# 2. Compilar, alinear, firmar y verificar la APK:
./android-companion/build-apk.sh
```

La APK generada y verificada con `apksigner verify --verbose` quedará en:
`android-companion/build/miunlock-auth-companion.apk` (ruta ignorada por `.gitignore`), junto con su huella **SHA-256** impresa en consola.

---

## Cliente Python para Termux y escritorio (`miunlock-ng`)

El repositorio incluye también el cliente 100% Python puro `miunlock-ng` para interactuar con el dispositivo en modo Fastboot desde Termux (Android + USB OTG) o desde escritorio (Linux, macOS y Windows).

### Instalación en Termux (Android + USB OTG)

1. Instala **Termux** y **Termux:API** desde [F-Droid](https://f-droid.org/).
2. Clona el repositorio y ejecuta el instalador:

```bash
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion
chmod +x setup.sh

# Instalación interactiva (pedirá confirmación explícita para termux-adb/termux-fastboot):
./setup.sh

# O confirmando directamente la instalación de termux-adb para USB OTG:
./setup.sh --install-termux-adb
```

### Instalación en escritorio (Linux, macOS y Windows)

Requisitos: **Python >= 3.9** y **`fastboot`** (`android-tools-fastboot` / `android-platform-tools`).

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

### Comandos principales de `miunlock-ng`

> **Advertencia**: desbloquear el bootloader **borra todos los datos del dispositivo** (restablecimiento de fábrica). Haz una copia de seguridad completa antes de continuar.

```bash
# 1. Validar tu número celular internacional (ITU-T E.164, entrada interactiva):
miunlock-ng phone-check

# 2. Comprobar el dispositivo conectado en modo Fastboot (Volumen Abajo + Encendido):
miunlock-ng device-info

# 3. Iniciar sesión (recomendado: --method browser usando la sesión de MiUnlock Auth Companion):
miunlock-ng login --region auto --method browser

# 4. Simulación segura antes de desbloquear (consulta elegibilidad sin modificar el bootloader):
miunlock-ng unlock --region auto --dry-run

# 5. Ejecutar el desbloqueo oficial del bootloader:
miunlock-ng unlock --region auto
```

Opciones útiles:
- `--method {browser,credentials}`: método de autenticación (`browser` por defecto; `credentials` para entrada interactiva con `getpass`).
- `--region {auto,global,europe,india,russia,china}`: servidor regional oficial de Xiaomi.
- `--dry-run`: verifica la elegibilidad en `/api/v3/ahaUnlock` omitiendo `fastboot stage` y `fastboot oem unlock`.
- `--debug`: salida detallada con redacción automática de contraseñas, tokens y números telefónicos.

### Manejo de errores comunes de Xiaomi
- **Error `20041` (sin número telefónico verificado)**: abre `miunlock-auth-companion.apk` o accede a `https://account.xiaomi.com/pass/auth/security/home` para vincular y verificar tu número móvil por SMS.
- **Error `20045` (desajuste regional)**: especifica la región correcta de tu cuenta mediante `--region` (`global`, `europe`, `india`, `russia`, `china`).

---

## Pruebas automatizadas

```bash
pip install -e ".[dev]"
pytest -v
```

---

## Licencia y atribución

- Distribuido bajo la **Apache License, Version 2.0**. Consulta [LICENSE](../LICENSE) y [NOTICE](../NOTICE) para los avisos legales y de atribución completos.
