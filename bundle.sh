#!/bin/bash
# Crea il pacchetto per il Play Store: ../play-store/luce.aab. La chiave resta fuori dal repository.
set -euo pipefail
cd "$(dirname "$0")"
SDK="${ANDROID_HOME:-/opt/homebrew/share/android-commandlinetools}"; BT="$SDK/build-tools/36.0.0"
OUT="${LUCE_PLAY:-../play-store}"; KEY="$OUT/chiave/luce-upload.jks"; PASS="$OUT/chiave/password.txt"
G="$HOME/.gradle/caches/modules-2/files-2.1"
bundletool() {
  if [ -n "${BUNDLETOOL:-}" ]; then java -jar "$BUNDLETOOL" "$@"; return; fi      # bundletool-all.jar; altrimenti la copia nella cache di Gradle
  local cp="" j
  for j in bundletool-1.18.3 aapt2-proto-8.7.3-12006047 protobuf-java-3.22.3 protobuf-java-util-3.22.3 guava-32.0.1-jre failureaccess-1.0.1 dagger-2.28.3 \
           gson-2.10.1 jose4j-0.9.5 slf4j-api-1.7.30 auto-value-annotations-1.6.2 javax.inject-1; do cp="$cp:$(find "$G" -name "$j.jar" | head -1)"; done
  java -cp "$cp" com.android.tools.build.bundletool.BundleToolMain "$@"; }
W=build/aab; rm -rf "$W"; mkdir -p "$W/base/manifest"; rm -f "$OUT/luce.aab"
"$BT/aapt2" compile --dir res -o "$W/res.zip"
"$BT/aapt2" link --proto-format -I "$SDK/platforms/android-36/android.jar" --manifest AndroidManifest.xml -o "$W/raw.apk" "$W/res.zip"
(cd "$W/base" && unzip -q ../raw.apk && mv AndroidManifest.xml manifest/ && zip -qr ../base.zip .)
bundletool build-bundle --modules="$W/base.zip" --output="$OUT/luce.aab"
jarsigner -keystore "$KEY" -storepass:file "$PASS" -sigalg SHA256withRSA -digestalg SHA-256 "$OUT/luce.aab" upload >/dev/null
bundletool validate --bundle="$OUT/luce.aab" >/dev/null && echo "pacchetto valido"
if [ "${1:-}" = apk ]; then   # APK universale per la prova sull'orologio
  bundletool build-apks --bundle="$OUT/luce.aab" --output="$W/luce.apks" --mode=universal --ks="$KEY" --ks-key-alias=upload --ks-pass=file:"$PASS" --aapt2="$BT/aapt2"
  unzip -qo "$W/luce.apks" universal.apk -d build; fi
ls -lh "$OUT/luce.aab"
