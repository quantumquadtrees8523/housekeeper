#!/usr/bin/env bash
# Builds reader.jar: ReadScreen describes a screen that never stops moving, and AppNames lists the apps by
# name. Needs Java and two folders of Android's SDK.
#   build.sh <build-tools folder> <android.jar> <output.jar>
set -euo pipefail
TOOLS="$1"; JAR="$2"; OUT="$(realpath -m "$3")"
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
mkdir "$WORK/classes" "$WORK/dex"
javac -nowarn --release 8 -cp "$JAR" -sourcepath "$HERE/stubs" -d "$WORK/classes" "$HERE"/*.java 2>&1 \
  | grep -v '^warning\|^[0-9]* warning' || true
"$TOOLS/d8" --min-api 26 --lib "$JAR" --classpath "$WORK/classes" --output "$WORK/dex" "$WORK"/classes/*.class
rm -f "$OUT"
(cd "$WORK/dex" && zip -q "$OUT" classes.dex)
