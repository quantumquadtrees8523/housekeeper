#!/usr/bin/env bash
# Brings a phone up on a machine that starts empty each time and keeps only
# /data, such as a Fly machine: everything it needs, then Android, then the
# service. It stays running, and is safe to run again. Needs root and Ubuntu
# 24.04.
#
#   ./boot.sh
#
# The phone's token is PHONE_TOKEN (32 characters or more). Without one, the
# machine makes its own the first time and keeps it in /data/keep/phone-token.
#
# The first start makes the image with Google Play and takes some minutes.
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
data=${PHONE_DATA:-/data}
export DEBIAN_FRONTEND=noninteractive

apt-get update -qq
apt-get install -y -qq docker.io adb python3 curl unzip iproute2 kmod \
  >/dev/null
mkdir -p "$data/docker" "$data/keep" "$data/android" "$data/room"
if [ -z "${PHONE_TOKEN:-}" ]; then
  made=$data/keep/phone-token
  if [ ! -s "$made" ]; then
    (umask 077; head -c 32 /dev/urandom | od -An -vtx1 | tr -d ' \n' > "$made.new")
    mv "$made.new" "$made"
  fi
  PHONE_TOKEN=$(cat "$made")
fi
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
