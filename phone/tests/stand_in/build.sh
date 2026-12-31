#!/usr/bin/env bash
# Builds the pretend app that the live test uses. Needs Java and two folders of Android's SDK.
#   build.sh <build-tools folder> <android.jar> <output.apk>
set -euo pipefail
TOOLS="$1"; JAR="$2"; OUT="$3"
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
mkdir "$WORK/classes"
"$TOOLS/aapt2" link --manifest "$HERE/AndroidManifest.xml" -I "$JAR" -o "$WORK/app.apk"
javac -nowarn --release 8 -cp "$JAR" -d "$WORK/classes" "$HERE/src/house/standin/Main.java"
"$TOOLS/d8" --min-api 26 --lib "$JAR" --output "$WORK" $(find "$WORK/classes" -name '*.class')
(cd "$WORK" && zip -q app.apk classes.dex)
"$TOOLS/zipalign" -f 4 "$WORK/app.apk" "$WORK/aligned.apk"
# A throwaway key, made for this build: the app is only for tests.
keytool -genkeypair -keystore "$WORK/key.jks" -storepass throwaway -keyalg RSA -dname CN=test -alias test 2>/dev/null
"$TOOLS/apksigner" sign --ks "$WORK/key.jks" --ks-pass pass:throwaway --out "$OUT" "$WORK/aligned.apk"
