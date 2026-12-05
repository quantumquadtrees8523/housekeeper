#!/usr/bin/env bash
# Runs ON THE BOARD, as root. ./setup-chip.sh storage copies it there and starts it; don't run it on a Mac.
#
# Moves Docker's storage from the small system partition to the big one (the 4 GB Arduino UNO Q).
# The old storage is copied, never deleted. If any step fails, or the cable comes out, Docker goes back
# to the old storage and the old settings.
set -euo pipefail

OLD=/var/lib/docker
MOUNT=/home/arduino
NEW=$MOUNT/.docker-data
PARTIAL=$NEW.partial
CONF=/etc/docker/daemon.json
BACKUP=$CONF.before-housekeeper
DROPIN=/etc/systemd/system/docker.service.d/housekeeper-storage.conf
MOUNTS=/proc/mounts
APP=arduino-app-cli.service    # Arduino's own service; it can start containers, so it's paused for the move
SPARE_KB=$((4 * 1024 * 1024))  # must still be free on the big partition after the copy

note() { printf '    %s\n' "$*"; }
stop() { printf '\nSTOP: %s\n' "$*" >&2; exit 1; }

# Checks. Nothing has changed until these have all passed.
[ "$(id -u)" = "0" ] || stop "This has to run as root."
mountpoint -q "$MOUNT" || stop "$MOUNT isn't its own partition on this board."
[ "$(docker info --format '{{.DockerRootDir}}')" = "$OLD" ] || stop "Docker's storage isn't at $OLD, so it isn't the setup this was written for."
[ "$(docker info --format '{{.Driver}}')" = "overlay2" ] || stop "Docker isn't using overlay2, so it isn't the setup this was written for."
[ -z "$(docker ps -q)" ] || stop "Containers are running. Stop them first: docker ps"
[ ! -e "$NEW" ] || stop "$NEW already exists. Look at it before going on."
[ ! -e "$DROPIN" ] || stop "$DROPIN already exists. Look at it before going on."
[ ! -f "$CONF" ] || python3 -I -c 'import json,sys; sys.exit("data-root" in json.load(open(sys.argv[1])))' "$CONF" \
  || stop "$CONF can't be read, or already sets data-root."
need="$(du -skx "$OLD" | awk '{print $1}')"
free="$(df -Pk "$MOUNT" | awk 'NR==2{print $4}')"
[ "$free" -gt $((need + SPARE_KB)) ] || stop "Not enough room on $MOUNT."
images="$(docker images -aq --no-trunc | sort)"
app_was="$(systemctl is-active "$APP" || true)"

changing=""; conf_changed=""; had_conf=""; moved=""; finished=""
finish() {
  local code=$?
  trap - EXIT; trap '' HUP INT TERM; set +e
  if [ -n "$changing" ] && [ -z "$finished" ]; then
    note "that didn't work: putting Docker back the way it was"
    systemctl stop docker.socket docker.service
    if [ -n "$conf_changed" ]; then
      if [ -n "$had_conf" ]; then cp -p "$BACKUP" "$CONF"; else rm -f "$CONF"; fi
    fi
    rm -f "$DROPIN"; systemctl daemon-reload
    [ -z "$moved" ] || mv "$NEW" "$PARTIAL"
    systemctl start docker.socket docker.service
    if [ "$(docker info --format '{{.DockerRootDir}}')" = "$OLD" ]; then note "Docker is back on $OLD. An unused copy may be left at $PARTIAL."
    else note "Docker did NOT come back on $OLD. Look at: journalctl -u docker -n 50"; fi
    [ "$code" != "0" ] || code=1
  fi
  if [ -n "$changing" ] && [ "$app_was" = "active" ]; then systemctl start "$APP"; fi
  exit "$code"
}
trap finish EXIT
trap 'exit 130' HUP INT TERM

changing=1
note "stopping Docker"
[ "$app_was" != "active" ] || systemctl stop "$APP"
systemctl stop docker.socket docker.service
! grep -q " $OLD/" "$MOUNTS" || stop "Something under $OLD is still mounted."

note "copying $((need / 1024)) MB to $NEW. This can take several minutes; leave the cable in."
rm -rf "$PARTIAL"   # only ever this script's own unfinished copy
mkdir -m 710 "$PARTIAL"
# xattr is named so that losing one is an error: overlay2 keeps its own records in them.
cp -dR --preserve=mode,ownership,timestamps,links,xattr "$OLD/." "$PARTIAL/"
sync
[ "$(find "$OLD" -xdev | wc -l)" = "$(find "$PARTIAL" -xdev | wc -l)" ] || stop "The copy doesn't have the same number of files."
mv "$PARTIAL" "$NEW"; moved=1

note "pointing Docker at it (its other settings stay)"
if [ -f "$CONF" ]; then cp -p "$CONF" "$BACKUP"; had_conf=1; fi
conf_changed=1
python3 -I - "$CONF" "$NEW" <<'PY'
import json, os, shutil, sys
conf, new = sys.argv[1:]
there = os.path.exists(conf)
settings = json.load(open(conf)) if there else {}
settings["data-root"] = new
tmp = conf + ".tmp"
with open(tmp, "w") as f:
    json.dump(settings, f, indent="\t")
    f.write("\n")
if there:
    shutil.copymode(conf, tmp)
os.replace(tmp, conf)
PY
# Without this, Docker could start before the partition is there and make an empty store under it.
mkdir -p "$(dirname "$DROPIN")"
printf '[Unit]\nRequiresMountsFor=%s\n' "$NEW" > "$DROPIN"
systemctl daemon-reload

note "starting Docker and checking it"
systemctl start docker.socket docker.service
[ "$(docker info --format '{{.DockerRootDir}}')" = "$NEW" ] || stop "Docker isn't using $NEW."
[ "$(docker images -aq --no-trunc | sort)" = "$images" ] || stop "The images aren't the same as before."
for image in $(docker images -q --no-trunc | sort -u); do
  # Making a container (never started) is what shows the copied layers can be put together.
  id="$(docker create --network none "$image" true)" || stop "Couldn't make a container from $image."
  docker rm "$id" >/dev/null
done
finished=1
note "Docker's storage is now at $NEW, with the same images."
note "The old copy is still at $OLD. Keep it until Docker has been checked after a restart."
