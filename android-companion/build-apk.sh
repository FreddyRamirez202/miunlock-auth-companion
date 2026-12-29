#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

export JAVA_HOME="${JAVA_HOME:-$HOME/.local/android-toolchain/jdk-17}"
export ANDROID_HOME="${ANDROID_HOME:-$HOME/.local/android-toolchain/android-sdk}"

if [[ ! -x "$JAVA_HOME/bin/javac" ]]; then
    echo "ERROR: javac not found at $JAVA_HOME/bin/javac" >&2
    exit 1
fi

ANDROID_JAR="$ANDROID_HOME/platforms/android-34/android.jar"
if [[ ! -f "$ANDROID_JAR" ]]; then
    echo "ERROR: android.jar not found at $ANDROID_JAR" >&2
    exit 1
fi

BUILD_TOOLS_DIR="$ANDROID_HOME/build-tools/34.0.0"
if [[ ! -d "$BUILD_TOOLS_DIR" ]]; then
    BUILD_TOOLS_DIR="$(find "$ANDROID_HOME/build-tools" -mindepth 1 -maxdepth 1 -type d | sort -V | tail -n 1 || true)"
fi
if [[ -z "$BUILD_TOOLS_DIR" || ! -x "$BUILD_TOOLS_DIR/aapt2" ]]; then
    echo "ERROR: Android build-tools (aapt2/d8/zipalign/apksigner) not found under $ANDROID_HOME/build-tools" >&2
    exit 1
fi

AAPT2="$BUILD_TOOLS_DIR/aapt2"
D8="$BUILD_TOOLS_DIR/d8"
ZIPALIGN="$BUILD_TOOLS_DIR/zipalign"
APKSIGNER="$BUILD_TOOLS_DIR/apksigner"
JAVAC="$JAVA_HOME/bin/javac"
KEYTOOL="$JAVA_HOME/bin/keytool"

BUILD_DIR="$SCRIPT_DIR/build"
GEN_DIR="$BUILD_DIR/gen"
OBJ_DIR="$BUILD_DIR/obj"
RES_OUT_DIR="$BUILD_DIR/res"
DEX_DIR="$BUILD_DIR/dex"
KEYSTORE="$BUILD_DIR/debug.keystore"
UNALIGNED_APK="$BUILD_DIR/unaligned.apk"
ALIGNED_APK="$BUILD_DIR/aligned.apk"
FINAL_APK="$BUILD_DIR/miunlock-auth-companion.apk"

rm -rf "$GEN_DIR" "$OBJ_DIR" "$RES_OUT_DIR" "$DEX_DIR" "$UNALIGNED_APK" "$ALIGNED_APK" "$FINAL_APK"
mkdir -p "$GEN_DIR" "$OBJ_DIR" "$RES_OUT_DIR" "$DEX_DIR"

echo "[1/6] Compiling Android resources with aapt2..."
"$AAPT2" compile --dir res -o "$RES_OUT_DIR/resources.zip"

echo "[2/6] Linking resources and generating R.java..."
"$AAPT2" link \
    -o "$UNALIGNED_APK" \
    -I "$ANDROID_JAR" \
    --manifest AndroidManifest.xml \
    --java "$GEN_DIR" \
    --min-sdk-version 24 \
    --target-sdk-version 34 \
    --auto-add-overlay \
    "$RES_OUT_DIR/resources.zip"

echo "[3/6] Compiling Java sources (--release 11)..."
mapfile -t JAVA_SOURCES < <(find src "$GEN_DIR" -type f -name '*.java' | sort)
"$JAVAC" \
    --release 11 \
    -encoding UTF-8 \
    -classpath "$ANDROID_JAR" \
    -d "$OBJ_DIR" \
    "${JAVA_SOURCES[@]}"

echo "[4/6] Converting bytecode to DEX with d8..."
mapfile -t CLASS_FILES < <(find "$OBJ_DIR" -type f -name '*.class' | sort)
"$D8" \
    --min-api 24 \
    --lib "$ANDROID_JAR" \
    --output "$DEX_DIR" \
    "${CLASS_FILES[@]}"

echo "[5/6] Packaging classes.dex and aligning APK..."
if command -v zip >/dev/null 2>&1; then
    zip -q -j -u "$UNALIGNED_APK" "$DEX_DIR/classes.dex"
else
    python3 -c '
import sys, zipfile
apk_path, dex_path = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(apk_path, "a", compression=zipfile.ZIP_DEFLATED) as zf:
    zf.write(dex_path, "classes.dex")
' "$UNALIGNED_APK" "$DEX_DIR/classes.dex"
fi

"$ZIPALIGN" -f -p 4 "$UNALIGNED_APK" "$ALIGNED_APK"

echo "[6/6] Signing and verifying APK..."
if [[ ! -f "$KEYSTORE" ]]; then
    "$KEYTOOL" -genkeypair \
        -keystore "$KEYSTORE" \
        -storepass android \
        -keypass android \
        -alias androiddebugkey \
        -keyalg RSA \
        -keysize 2048 \
        -validity 10000 \
        -dname "CN=MiUnlock Auth Companion Debug,O=Termux MiUnlock NG,C=US"
    chmod 600 "$KEYSTORE"
fi

"$APKSIGNER" sign \
    --ks "$KEYSTORE" \
    --ks-key-alias androiddebugkey \
    --ks-pass pass:android \
    --key-pass pass:android \
    --out "$FINAL_APK" \
    "$ALIGNED_APK"

"$APKSIGNER" verify --verbose "$FINAL_APK"

echo ""
echo "Build successful: $FINAL_APK"
ls -lh "$FINAL_APK"
sha256sum "$FINAL_APK"
