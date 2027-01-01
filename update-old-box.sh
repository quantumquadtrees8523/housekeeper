#!/usr/bin/env bash
# Updates the hub on an older Console box, so that from then on it can be updated from afar. For a Mac.
#
# Plug the box into this Mac with a USB-C data cable, open the Terminal app, and run:
#
#   bash ~/Downloads/update-old-box.sh
#
# What it does:
#   1. Gets adb, Google's tool for talking to the box over the cable, if this Mac doesn't have it. It's put in a
#      temporary folder and deleted at the end.
#   2. Puts the box on your Wi-Fi, if it isn't online yet. You type the password, and it goes only to the box.
#   3. Replaces the hub, the part of the box that connects to Console. If the new one can't connect, the old one
#      is put back.
#
# It doesn't touch your house's settings, devices or accounts. It can be run again at any time: a hub that is
# already new enough is left alone.
set -euo pipefail

HUB=console-hub
IMAGE=ghcr.io/quantumquadtrees8523/console-hub:latest
NEW_ENOUGH=0.14.0 # the first hub that Console's Mac app can find; 0.12.0 is the first that updates from afar
SITE=https://console-home.fly.dev/health
ADB_ZIP=https://dl.google.com/android/repository/platform-tools-latest-darwin.zip
PAUSE=${PAUSE:-5} # seconds between looks

ADB=""
MADE="" # the temporary folder, if there is one
SERIAL=""
SUDO="" # what docker needs in front of it on this box, if anything

say()  { printf '\n==> %s\n' "$*"; }
note() { printf '    %s\n' "$*"; }
die()  { printf '\nSTOP: %s\n' "$*" >&2; exit 1; }

clean_up() {
  case "$MADE" in
    */console-update.*) "$ADB" kill-server >/dev/null 2>&1 || true; rm -rf "$MADE" ;;
  esac
}
trap clean_up EXIT

# Run one command line on the box and give back what it said.
box() { "$ADB" -s "$SERIAL" shell "$1" </dev/null 2>/dev/null | tr -d '\r'; }
box_says_ok() { [ "$(box "$1 >/dev/null 2>&1 && echo ok" || true)" = ok ]; }

# Whether version $1 is $2 or newer. macOS can't sort versions by itself.
at_least() {
  awk -v a="$1" -v b="$2" 'BEGIN {
    split(a, x, "."); split(b, y, ".")
    for (i = 1; i <= 3; i++) if (x[i] + 0 != y[i] + 0) exit !(x[i] + 0 > y[i] + 0)
    exit 0 }'
}

get_adb() {
  ADB="$(command -v adb || true)"
  [ -z "$ADB" ] || return 0
  [ "$(uname -s)" = Darwin ] || die "This is made for a Mac. Anywhere else, install adb first and run it again."
  say "Getting adb from Google"
  MADE="$(mktemp -d "${TMPDIR:-/tmp}/console-update.XXXXXX")"
  ADB="$MADE/platform-tools/adb"
  curl -fsSL -o "$MADE/adb.zip" "$ADB_ZIP" || die "Couldn't download it. Check this Mac's internet and run this again."
  unzip -q "$MADE/adb.zip" -d "$MADE" || die "The download was broken. Run this again."
  [ -x "$ADB" ] || die "The download didn't have adb in it."
}

# What docker needs in front of it on the box in $SERIAL: nothing, or sudo. Fails if it can't be used.
docker_here() {
  SUDO=""
  if box_says_ok 'docker ps'; then return 0; fi
  if box_says_ok 'sudo -n docker ps'; then SUDO='sudo -n env HOME="$HOME" '; return 0; fi
  return 1
}

# The one plugged-in thing that has Console's hub on it. An Android phone on the same Mac is passed over.
find_box() {
  say "Looking for the box"
  local tries=0 all one found count docker_seen=""
  while [ "$tries" -lt 36 ]; do
    all="$("$ADB" devices 2>/dev/null | tr -d '\r' | awk 'NR > 1 && $2 == "device" {print $1}' || true)"
    found="" count=0
    for one in $all; do
      SERIAL="$one"
      if docker_here; then
        docker_seen=yes
        if box_says_ok "${SUDO}docker container inspect $HUB"; then found="$one"; count=$((count + 1)); fi
      fi
    done
    if [ "$count" = 1 ]; then
      SERIAL="$found"
      docker_here
      note "found it"
      return 0
    fi
    [ "$count" = 0 ] || die "More than one Console box is plugged in. Leave only the one to update."
    if [ "$tries" = 0 ]; then note "not yet. It can take a few minutes to start after it's plugged in..."; fi
    tries=$((tries + 1))
    sleep "$PAUSE"
  done
  [ -z "$docker_seen" ] || die "A box is plugged in, but it has no Console hub on it. Nothing was changed."
  die "No Console box found. Use a cable that carries data (some only charge), try another port on the Mac, and run this again."
}

online() { box_says_ok "ping -c1 -W3 1.1.1.1 || curl -fsS -m 5 $SITE"; }

join_wifi() {
  if online; then return 0; fi
  say "The box isn't online, so it needs your Wi-Fi"
  [ -t 0 ] || die "This part asks you things, so run it in the Terminal app."
  local names count pick name quoted sudo=""
  names="$(box 'nmcli -t --escape no -f SSID device wifi list --rescan yes || nmcli -t --escape no -f SSID device wifi list' | awk 'NF && !seen[$0]++' | head -20)"
  [ -n "$names" ] || die "The box can't see any Wi-Fi. Move it closer to your router and run this again."
  printf '%s\n' "$names" | awk '{printf "    %2d. %s\n", NR, $0}'
  count="$(printf '%s\n' "$names" | wc -l | tr -d ' ')"
  while true; do
    printf '\nWhich one is yours? Type its number: '
    read -r pick || die "Nothing was chosen."
    case "$pick" in '' | *[!0-9]*) continue ;; esac
    if [ "$pick" -ge 1 ] && [ "$pick" -le "$count" ]; then break; fi
  done
  name="$(printf '%s\n' "$names" | sed -n "${pick}p")"
  quoted="'$(printf '%s' "$name" | sed "s/'/'\\\\''/g")'"
  if ! box_says_ok "nmcli -t -f PERMISSION,VALUE general permissions | grep -x 'org.freedesktop.NetworkManager.network-control:yes'"; then
    sudo="sudo "
    note "The box may first ask for its own password, which isn't the Wi-Fi one."
  fi
  note "Now the Wi-Fi password. Nothing shows while you type it."
  "$ADB" -s "$SERIAL" shell -t "${sudo}nmcli --ask device wifi connect $quoted" || true
  local tries=0
  while [ "$tries" -lt 8 ]; do
    if online; then note "the box is online"; return 0; fi
    tries=$((tries + 1))
    sleep "$PAUSE"
  done
  die "The box still isn't online. Check the password and run this again."
}

# The version the hub is running, from its image or else from its own log. Empty when neither says.
hub_version() {
  local found
  found="$(box "${SUDO}docker container inspect --format '{{index .Config.Labels \"org.opencontainers.image.version\"}}' $HUB" | grep -Eo '^[0-9]+\.[0-9]+\.[0-9]+$' || true)"
  [ -n "$found" ] || found="$(box "${SUDO}docker logs $HUB 2>&1" | grep -Eo 'started [0-9]+\.[0-9]+\.[0-9]+' | tail -1 | sed 's/^started //' || true)"
  printf '%s' "$found"
}

# Only a yes or no comes out of the hub's log: it can hold a code that links the house to someone.
connected() { box_says_ok "${SUDO}docker logs $HUB 2>&1 | grep -q 'connected to ws'"; }

running() { [ "$(box "${SUDO}docker container inspect --format '{{.State.Running}}' $HUB" || true)" = true ]; }

wait_until_connected() {
  local tries=0
  while [ "$tries" -lt 24 ]; do
    if running && connected; then return 0; fi
    tries=$((tries + 1))
    sleep "$PAUSE"
  done
  return 1
}

# The same place for the hub's key and settings as the new one will use, or nothing is touched: the key is what
# keeps the house linked to its people.
check_hub() {
  box_says_ok 'test -s ~/console-hub.env' || die "This box keeps the hub's settings somewhere else. Nothing was changed. Tell the person who sent you this."
  box_says_ok "${SUDO}docker container inspect --format '{{range .Mounts}}{{.Name}}={{.Destination}} {{end}}' $HUB | grep -qw '$HUB=/data'" \
    || die "This box keeps the hub's key somewhere else. Nothing was changed. Tell the person who sent you this."
}

# The update runs by itself on the box, so a loose cable doesn't stop it halfway. Everything is downloaded before
# the old hub is touched. An empty Docker sign-in is used: the download is public, and an old sign-in can spoil it.
start_update() {
  local work="set -e
export DOCKER_CONFIG=\$(mktemp -d)
docker pull -q $IMAGE
docker run --rm --entrypoint cat $IMAGE /app/update.sh > \$HOME/console-hub-update.sh.new
test -s \$HOME/console-hub-update.sh.new
docker tag \$(docker container inspect --format {{.Image}} $HUB) $HUB:before-update
mv \$HOME/console-hub-update.sh.new \$HOME/console-hub-update.sh
sh \$HOME/console-hub-update.sh"
  box "rm -f /tmp/console-update.log; nohup ${SUDO}sh -c '($work); echo finished \$?' >/tmp/console-update.log 2>&1 </dev/null &" >/dev/null
}

wait_for_update() {
  local tries=0 said
  while [ "$tries" -lt 240 ]; do
    said="$(box 'grep "^finished " /tmp/console-update.log' || true)"
    case "$said" in
      "finished 0") return 0 ;;
      finished*) return 1 ;;
    esac
    tries=$((tries + 1))
    sleep "$PAUSE"
  done
  return 1
}

put_back() {
  note "putting the old one back..."
  box "${SUDO}sh -c 'docker tag $HUB:before-update $HUB:latest && HUB_IMAGE=$HUB:latest sh \$HOME/console-hub-update.sh'" >/dev/null || true
  if wait_until_connected; then die "The new hub didn't work, so the old one is back and the box is as it was. Tell the person who sent you this."; fi
  die "The new hub didn't work, and the old one hasn't connected yet. Leave the box plugged in and tell the person who sent you this."
}

main() {
  get_adb
  "$ADB" version >/dev/null 2>&1 || die "This Mac won't run adb ($ADB). Nothing was changed. Tell the person who sent you this."
  find_box
  local before after
  before="$(hub_version)"
  if [ -n "$before" ] && at_least "$before" "$NEW_ENOUGH"; then
    join_wifi
    say "Nothing to update: the hub is already $before"
    note "Tell the person who sent you this. They can do the rest from where they are."
    return 0
  fi
  check_hub
  join_wifi

  say "Ready to update the hub (now ${before:-an older version})"
  note "It takes a few minutes. Leave the cable in until it says it's done."
  if [ -t 0 ]; then
    printf '\nPress Return to start, or Control-C to stop here: '
    read -r _ || die "Nothing was changed."
  fi
  start_update
  note "downloading and installing..."
  if ! wait_for_update; then
    if running && [ "$(hub_version)" = "$before" ]; then
      note "what the box said: $(box 'grep -v "^finished " /tmp/console-update.log | tail -3' || true)"
      die "The update didn't go in. The old hub is still running, and nothing was changed. Run this again, or tell the person who sent you this."
    fi
    put_back
  fi
  note "checking that it connects to Console..."
  wait_until_connected || put_back
  after="$(hub_version)"
  box sync >/dev/null || true # in case the cable is pulled next

  say "Done. The hub is now ${after:-updated}, and it's connected to Console"
  note "1. Leave the box on. It can stay on this Mac, or move to a charger near by, on the same Wi-Fi."
  note "2. Open the Console app and sign in with Google."
  note "3. Tell the person who sent you this. They can do the rest from where they are."
}

main
