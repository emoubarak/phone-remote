#!/usr/bin/env bash
# Builds and signs the APK without Gradle: aapt2 + javac + d8 + zipalign + apksigner.
# Signing key in ../instance/watchdog-secrets/ (created on the first run, ignored by git; WATCHDOG_KEYS moves it).
set -euo pipefail
cd "$(dirname "$0")"
SDK="${ANDROID_HOME:-$HOME/Android/Sdk}"
BT="$(ls -d "$SDK"/build-tools/* | sort -V | tail -1)"
AJ="$(ls -d "$SDK"/platforms/android-* | sort -V | tail -1)/android.jar"
SEC="${WATCHDOG_KEYS:-../instance/watchdog-secrets}"
rm -rf build && mkdir -p build/classes build/dex
if [ ! -f "$SEC"/release.jks ]; then
  mkdir -p "$SEC" && chmod 700 "$SEC"
  head -c 24 /dev/urandom | base64 | tr -d '/+=' > "$SEC"/ks.pass && chmod 600 "$SEC"/ks.pass
  keytool -genkeypair -keystore "$SEC"/release.jks -alias watchdog -keyalg RSA -keysize 2048 -validity 36500 \
    -storepass:file "$SEC"/ks.pass -keypass:file "$SEC"/ks.pass -dname "CN=adb-watchdog"
fi
"$BT/aapt2" link -o build/app.unsigned.apk -I "$AJ" --manifest AndroidManifest.xml \
  --min-sdk-version 29 --target-sdk-version 35 --version-code 2 --version-name 1.1
javac --release 11 -Xlint:-options -cp "$AJ" -d build/classes $(find src -name '*.java')
"$BT/d8" --release --min-api 29 --lib "$AJ" --output build/dex $(find build/classes -name '*.class')
(cd build/dex && zip -q -j ../app.unsigned.apk classes.dex)
"$BT/zipalign" -f 4 build/app.unsigned.apk build/app.aligned.apk
"$BT/apksigner" sign --ks "$SEC"/release.jks --ks-pass file:"$SEC/ks.pass" \
  --out build/adb-watchdog.apk build/app.aligned.apk 2> >(grep -v "^WARNING" >&2)
"$BT/apksigner" verify build/adb-watchdog.apk 2> >(grep -v "^WARNING" >&2) && echo "OK : $(du -h build/adb-watchdog.apk | cut -f1) build/adb-watchdog.apk"
