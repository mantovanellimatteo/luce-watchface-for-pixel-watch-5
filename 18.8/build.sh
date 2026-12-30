#!/bin/bash
# Compila e firma l'APK di prova: build/luce.apk
set -euo pipefail
cd "$(dirname "$0")"
SDK="${ANDROID_HOME:-/opt/homebrew/share/android-commandlinetools}"; BT="$SDK/build-tools/36.0.0"
mkdir -p build; rm -f build/*.apk build/res.zip
"$BT/aapt2" compile --dir res -o build/res.zip
"$BT/aapt2" link -I "$SDK/platforms/android-36/android.jar" --manifest AndroidManifest.xml -o build/raw.apk build/res.zip
"$BT/zipalign" -p 4 build/raw.apk build/aligned.apk
[ -f build/debug.keystore ] || keytool -genkeypair -keystore build/debug.keystore -storepass android -keypass android -alias debug -keyalg RSA -validity 10000 -dname "CN=Debug" 2>/dev/null
"$BT/apksigner" sign --ks build/debug.keystore --ks-pass pass:android --out build/luce.apk build/aligned.apk
rm -f build/raw.apk build/aligned.apk build/res.zip
"$BT/apksigner" verify build/luce.apk && ls -lh build/luce.apk
