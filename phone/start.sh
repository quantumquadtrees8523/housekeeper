#!/usr/bin/env bash
# Starts the phone, waits until it's up, then starts its service. Runs inside the container.
# The phone's apps and sign-ins are in /data, and stay there between starts.
set -euo pipefail
SDK="${ANDROID_SDK_ROOT:-/opt/android}"; DATA="${PHONE_DATA:-/data}"
HERE="$(cd "$(dirname "$0")" && pwd)"
KIND="$(cat "$SDK/housekeeper-kind")"
export HOME="$DATA" ANDROID_AVD_HOME="$DATA/avd" ANDROID_EMULATOR_HOME="$DATA/emulator"
SPEED=(-accel on)
if [ "${PHONE_SLOW:-}" = yes ]; then   # for trying it out where there's no KVM: minutes to start, seconds a tap
  export ANDROID_I_WANT_MY_TCG=yes; SPEED=(-accel off)
elif [ ! -w /dev/kvm ]; then
  echo "This computer doesn't offer /dev/kvm to the phone, or not to this user. See README.md." >&2; exit 1
fi

mkdir -p "$ANDROID_AVD_HOME/phone.avd" "$ANDROID_EMULATOR_HOME"
printf 'path=%s\ntarget=android-30\n' "$ANDROID_AVD_HOME/phone.avd" > "$ANDROID_AVD_HOME/phone.ini"
cat > "$ANDROID_AVD_HOME/phone.avd/config.ini" <<I
abi.type=x86_64
hw.cpu.arch=x86_64
hw.cpu.ncore=${PHONE_CORES:-4}
hw.ramSize=${PHONE_MEMORY_MB:-3072}
hw.lcd.width=720
hw.lcd.height=1280
hw.lcd.density=320
hw.keyboard=yes
disk.dataPartition.size=${PHONE_STORAGE:-6G}
image.sysdir.1=system-images/android-30/$KIND/x86_64/
tag.id=$KIND
target=android-30
I
[ "$KIND" = google_apis_playstore ] && echo "PlayStore.enabled=true" >> "$ANDROID_AVD_HOME/phone.avd/config.ini"
rm -f "$ANDROID_AVD_HOME"/phone.avd/*.lock   # left by a power cut; only one phone ever uses this folder

adb start-server >/dev/null 2>&1
# Of what the emulator prints, only its first few errors are shown. The rest isn't kept: it can name what apps do.
emulator -avd phone "${SPEED[@]}" -no-window -no-audio -no-boot-anim -no-snapshot -no-metrics \
  -gpu swiftshader_indirect > >(grep --line-buffered -m 10 -E '^(ERROR|FATAL|PANIC)' >&2; cat >/dev/null) 2>&1 &
PHONE=$!
# Android shuts itself down, the way a phone does, so that what apps just saved is written. The emulator's own
# "kill" is like pulling out the battery, so it's only for when that takes too long.
shut_down() {
  timeout 20 adb -s emulator-5554 shell reboot -p >/dev/null 2>&1 || true
  for _ in $(seq 90); do kill -0 "$PHONE" 2>/dev/null || return 0; sleep 1; done
  echo "Android didn't shut down in time, so it was stopped." >&2
  timeout 20 adb -s emulator-5554 emu kill >/dev/null 2>&1 || true
}
trap 'shut_down; exit 0' TERM INT

until [ "$(timeout 20 adb -s emulator-5554 shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = 1 ]; do
  kill -0 "$PHONE" 2>/dev/null || { echo "The phone stopped while it was starting." >&2; exit 1; }
  sleep 2
done
echo "Android is up."
cd "$HERE"
python3 -m console_phone &
# Whichever of the two ends first ends the container, and Docker starts it again.
wait -n || true
shut_down
exit 1
