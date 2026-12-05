#!/usr/bin/env bash
# Put the Arduino UNO Q back to blank: the inverse of setup-chip.sh and of the install that follows it.
#
#   ./reset-chip.sh              show what would be removed, ask, then remove it
#   ./reset-chip.sh --keep-wifi  the same, but the board stays on its Wi-Fi
#   ./reset-chip.sh --mac        also take the plugins off this Mac
#   ./reset-chip.sh --factory    how to reflash the board's whole system (Arduino's own tool; nothing is run)
#
# It removes, in the reverse order they went on: the hub and its identity, Music Assistant, Home
# Assistant and its whole config (devices, people, routines, history, Sunrise's memory, Console's
# chats), their images, the hub's token file, Docker if housekeeper installed it, and the saved Wi-Fi.
# THIS CANNOT BE UNDONE. It touches nothing it didn't put there.
set -euo pipefail
. "$(dirname "$0")/lib/common.sh"

KEEP_WIFI=""; MAC=""; YES=""
for arg in "$@"; do
  case "$arg" in
    --keep-wifi) KEEP_WIFI=1 ;;
    --mac) MAC=1 ;;
    --yes) YES=1 ;;
    --factory)
      cat <<TXT

A full reflash replaces the board's whole system, not only what housekeeper put there.
It is Arduino's own procedure and tool, and it needs the board in its flashing mode:
  https://github.com/arduino/arduino-flasher-cli   (then: arduino-flasher-cli flash latest)
Follow Arduino's guide for putting the board in that mode. Nothing was changed.
TXT
      exit 0 ;;
    *) sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
  esac
done

pick_board
d="$(docker_cmd)"
home="$(board_home)"; [ -n "$home" ] || die "Couldn't read the board's home folder."
dir="$home/$HK_DIR_NAME"
case "$dir" in */"$HK_DIR_NAME") ;; *) die "Refusing: the folder to remove looks wrong ($dir)." ;; esac

say "On board $SERIAL this would remove"
if [ -n "$d" ]; then
  for c in "$HUB_CONTAINER" "$MUSIC_CONTAINER" "$HA_CONTAINER"; do
    [ "$(board "$d ps -a --format '{{.Names}}' | grep -x '$c'")" = "$c" ] && note "container  $c" || true
  done
  [ "$(board "$d volume ls -q | grep -x '$HUB_VOLUME'")" = "$HUB_VOLUME" ] && note "volume     $HUB_VOLUME (the hub's identity: the house's link to Console)" || true
else note "(Docker isn't usable on the board, so there are no containers to remove)"; fi
[ "$(board "ls -d '$dir' 2>/dev/null")" = "$dir" ] && note "folder     $dir (all of Home Assistant: devices, people, routines, history, memory, chats)" || true
for f in console-hub.env console-hub-update.sh; do [ "$(board "ls '$home/$f' 2>/dev/null")" = "$home/$f" ] && note "file       $home/$f" || true; done
[ "$(board "ls '$home/.housekeeper-installed-docker' 2>/dev/null")" != "" ] && note "Docker itself (housekeeper installed it)" || true
[ -z "$KEEP_WIFI" ] && note "saved Wi-Fi networks: $(board "nmcli -t -f NAME,TYPE connection show 2>/dev/null | awk -F: '\$2 ~ /wireless/ {print \$1}' | paste -sd, -")" || note "(keeping Wi-Fi)"
[ -n "$MAC" ] && note "on this Mac: the plugins $PLUGINS" || true

if [ -z "$YES" ] && [ -z "$DRY_RUN" ]; then
  [ -t 0 ] || die "This erases a house, so a person has to confirm it in their own terminal (or pass --yes after they've said yes to exactly this)."
  printf '\nThis cannot be undone. Type the board'"'"'s serial (%s) to go ahead: ' "$SERIAL"
  read -r typed; [ "$typed" = "$SERIAL" ] || die "Not confirmed. Nothing was changed."
fi

say "Removing"
if [ -n "$d" ]; then
  for c in "$HUB_CONTAINER" "$MUSIC_CONTAINER" "$HA_CONTAINER"; do board_do "$d rm -f $c >/dev/null 2>&1 || true"; done
  board_do "$d volume rm $HUB_VOLUME >/dev/null 2>&1 || true"
  for image in "$HUB_IMAGE" "$MUSIC_IMAGE" "$HA_IMAGE"; do board_do "$d rmi $image >/dev/null 2>&1 || true"; done
  note "containers, the hub's volume and the images are gone"
fi
# Home Assistant writes its config as root, so this may need sudo. If that needs a password, say so.
board_do "rm -rf '$dir' 2>/dev/null || sudo -n rm -rf '$dir'"
board_do "rm -f '$home/console-hub.env' '$home/console-hub-update.sh'"
if [ -z "$DRY_RUN" ] && [ "$(board "ls -d '$dir' 2>/dev/null")" = "$dir" ]; then
  die "Couldn't remove $dir (it needs the board's password). On the board (adb shell): sudo rm -rf '$dir'  then run this again."
fi
note "Home Assistant's folder and the hub's files are gone"
if [ "$(board "ls '$home/.housekeeper-installed-docker' 2>/dev/null")" != "" ]; then
  board_do "sudo -n apt-get purge -y -qq docker.io && rm -f '$home/.housekeeper-installed-docker'" && note "Docker is gone" || note "Docker is still there (removing it needs the board's password)"
fi
if [ -z "$KEEP_WIFI" ]; then
  # Last, because the board goes offline here. The USB cable still works.
  board_do "nmcli -t -f UUID,TYPE connection show | awk -F: '\$2 ~ /wireless/ {print \$1}' | while read -r id; do nmcli connection delete uuid \"\$id\" >/dev/null 2>&1 || sudo -n nmcli connection delete uuid \"\$id\" >/dev/null; done"
  note "saved Wi-Fi networks are forgotten"
fi
if [ -n "$MAC" ] && have claude; then
  for plugin in $PLUGINS; do claude plugin uninstall "$plugin" >/dev/null 2>&1 || true; done
  for market in $MARKETPLACES; do claude plugin marketplace remove "$market" >/dev/null 2>&1 || true; done
  claude mcp remove console >/dev/null 2>&1 || true
  note "the plugins and the house's connection are off this Mac"
fi

say "Done"
note "The board is blank of everything housekeeper and the install put on it."
note "Console's site may still list the old house under your account: a board set up again comes back as a new, unclaimed hub."
note "To set it up again: ./setup-chip.sh"
