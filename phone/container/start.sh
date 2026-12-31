#!/usr/bin/env bash
# Starts Android in a container, with no emulator. Needs root, Docker running,
# and binder: the kernel's own, or the one build-binder.sh made.
#
#   ./start.sh /where/binder/is /where/the/phone/keeps/its/things
#
# The phone's adb is on 127.0.0.1:5555. It has no password, so keep it there.
set -euo pipefail

keep=${1:?say which folder binder is in}
things=${2:?say which folder the phone keeps its things in}
image=${PHONE_IMAGE:-redroid/redroid:12.0.0_64only-240527}
pipes=/dev/binderfs

grep -qw binder /proc/filesystems || insmod "$keep/binder-$(uname -r).ko"
mkdir -p "$pipes" "$things"
mountpoint -q "$pipes" || mount -t binder binder "$pipes"
# Android's services run as ordinary users, and have to be able to open these.
chmod 666 "$pipes"/{binder,hwbinder,vndbinder}

docker rm -f phone >/dev/null 2>&1 || true
docker run -d --name phone --privileged \
  --log-opt max-size=5m --log-opt max-file=2 \
  -v "$things:/data" \
  -v "$pipes/binder:/dev/binder" \
  -v "$pipes/hwbinder:/dev/hwbinder" \
  -v "$pipes/vndbinder:/dev/vndbinder" \
  -p 127.0.0.1:5555:5555 "$image" \
  androidboot.redroid_width=720 androidboot.redroid_height=1280 \
  androidboot.redroid_dpi=320 androidboot.redroid_gpu_mode=guest \
  androidboot.use_memfd=1 >/dev/null

for _ in $(seq 90); do
  if [ "$(docker exec phone getprop sys.boot_completed 2>/dev/null)" = 1 ]; then
    echo "The phone is up."
    exit 0
  fi
  sleep 1
done
echo "Android didn't start in 90 seconds. See: docker logs phone, dmesg" >&2
exit 1
