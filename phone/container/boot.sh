#!/usr/bin/env bash
# Brings a phone up on a machine that starts empty each time and keeps only
# /data, such as a Fly machine: everything it needs, then Android, then the
# service. It stays running, and is safe to run again. Needs root, Ubuntu 24.04
# and PHONE_TOKEN (32 characters or more), which never leaves the machine.
#
#   PHONE_TOKEN=... ./boot.sh
#
# The first start makes the image with Google Play and takes some minutes.
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
data=${PHONE_DATA:-/data}
: "${PHONE_TOKEN:?needs the phone\'s token}"
export DEBIAN_FRONTEND=noninteractive

apt-get update -qq
apt-get install -y -qq docker.io adb python3 curl unzip iproute2 >/dev/null
mkdir -p "$data/docker" "$data/keep" "$data/android" "$data/room"
"$here/build-binder.sh" "$data/keep"

if ! docker info >/dev/null 2>&1; then
  rm -f /var/run/docker.pid
  dockerd --data-root "$data/docker" --storage-driver overlay2 \
    >/var/log/dockerd.log 2>&1 &
  for _ in $(seq 60); do
    docker info >/dev/null 2>&1 && break
    sleep 1
  done
fi

image=${PHONE_IMAGE:-phone-play}
if [ "$image" = phone-play ] && ! docker image inspect phone-play >/dev/null 2>&1; then
  "$here/add-play.sh" "$data/room"
fi
PHONE_IMAGE=$image "$here/start.sh" "$data/keep" "$data/android"

export CONSOLE_PHONE_TOKEN=$PHONE_TOKEN CONSOLE_PHONE_SERIAL=127.0.0.1:5555
export CONSOLE_PHONE_BIND=${PHONE_BIND:-127.0.0.1}
unset PHONE_TOKEN
cd "$here/.."
# Android restarts by itself, and the service doesn't wait for it: try again.
while true; do
  adb connect 127.0.0.1:5555 >/dev/null || true
  python3 -m console_phone || true
  sleep 3
done
