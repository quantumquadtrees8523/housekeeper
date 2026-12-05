# Shared by setup-chip.sh and reset-chip.sh. Sourced, never run.
# shellcheck shell=bash

HK_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=../versions.env
. "$HK_ROOT/versions.env"

say()  { printf '\n==> %s\n' "$*"; }
note() { printf '    %s\n' "$*"; }
die()  { printf '\nSTOP: %s\n' "$*" >&2; exit 1; }
have() { command -v "$1" >/dev/null 2>&1; }

# DRY_RUN=1 prints what would run on the board instead of running it. Reads still run.
DRY_RUN="${DRY_RUN:-}"

# Exactly one board, or the one named in ANDROID_SERIAL. Never guess between two.
pick_board() {
  have adb || die "adb isn't installed. Run: ./setup-chip.sh mac"
  local list count
  list="$(adb devices | awk 'NR>1 && $2=="device" {print $1}')"
  count="$(printf '%s\n' "$list" | grep -c . || true)"
  if [ -n "${ANDROID_SERIAL:-}" ]; then
    printf '%s\n' "$list" | grep -qx "$ANDROID_SERIAL" || die "No board with serial $ANDROID_SERIAL is plugged in."
    SERIAL="$ANDROID_SERIAL"
  elif [ "$count" = "1" ]; then
    SERIAL="$list"
  elif [ "$count" = "0" ]; then
    die "No board found over USB. Use a USB-C data cable (not charge-only), wait a minute after plugging in, then: adb devices"
  else
    die "More than one device is plugged in. Unplug the others, or set ANDROID_SERIAL to the board's serial: $(printf '%s ' $list)"
  fi
}

# Run one command line on the board and return its output. A read: runs even in a dry run.
board() { adb -s "$SERIAL" shell "$1" </dev/null | tr -d '\r'; }

# Run something that changes the board.
board_do() {
  if [ -n "$DRY_RUN" ]; then printf '    [dry run] on the board: %s\n' "$1"; return 0; fi
  adb -s "$SERIAL" shell "$1" </dev/null | tr -d '\r'
}

# "docker" or "sudo -n docker", whichever works without a password. Empty if neither.
docker_cmd() {
  if [ "$(board 'docker ps >/dev/null 2>&1 && echo ok')" = "ok" ]; then echo "docker"
  elif [ "$(board 'sudo -n docker ps >/dev/null 2>&1 && echo ok')" = "ok" ]; then echo "sudo -n docker"
  else echo ""; fi
}

board_home() { board 'printf %s "$HOME"'; }
board_online() { [ "$(board 'ping -c1 -W3 1.1.1.1 >/dev/null 2>&1 && echo ok')" = "ok" ]; }
# The address on the network the board reaches the internet through. Not the first one listed: that can be docker0.
board_ip() { board "ip -4 route get 1.1.1.1 2>/dev/null" | sed -n 's/.* src \([0-9.]*\).*/\1/p' | head -1; }
