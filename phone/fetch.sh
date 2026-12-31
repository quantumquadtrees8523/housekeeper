#!/usr/bin/env bash
# Downloads Android's emulator, adb and one Android system, and checks each against a known sum.
#   fetch.sh aosp|play <folder>
set -euo pipefail
IMAGE="$1"; TO="$2"
FROM_URL="https://dl.google.com/android/repository"
case "$IMAGE" in
  aosp) KIND=default; FILE=sys-img/android/x86_64-30_r11.zip
        SUM=8d591034a4244a920d7a3ec274bb1734dd6474a3d8c11d0fce902010db3a13aa ;;
  play) KIND=google_apis_playstore; FILE=sys-img/google_apis_playstore/x86_64-30_r10-linux.zip
        SUM=361305a1af81937c82af3d0bf22bbc7da0bebd46e5c004debd5cdcf36550ffdd ;;
  *) echo "Say aosp or play." >&2; exit 1 ;;
esac
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT

# get <file on Google's site> <sha256> <folder to unpack into>
get() {
  curl -fsSL --retry 4 -o "$WORK/one.zip" "$FROM_URL/$1"
  echo "$2  $WORK/one.zip" | sha256sum -c --quiet
  mkdir -p "$3"; unzip -q "$WORK/one.zip" -d "$3"; rm "$WORK/one.zip"
}
get emulator-linux_x64-16970787.zip a4405349d8a9c52136ab7861e5331dc40e85574bd91cb8889a298a2ff4c52e26 "$TO"
get platform-tools_r37.0.3-linux.zip 214548146cadb2ca3508143d8a1d4be4c59de5bb837253e3ede89ed74cf450d1 "$TO"
get "$FILE" "$SUM" "$TO/system-images/android-30/$KIND"
chmod -R a+rX "$TO"   # some come packed for root only, and the phone doesn't run as root
echo "$KIND" > "$TO/housekeeper-kind"
