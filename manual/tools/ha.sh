#!/usr/bin/env bash
# Run on the Mac:  manual/tools/ha.sh <command> [...]    (commands: see ha.py)
# Pipes the token the owner stored in the Mac's Keychain straight to the board. It is never shown.
#   BOARD_SERIAL   the board's USB serial (from `adb devices`)
#   SECRET_NAME    the Keychain name (default: ha-token-home)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SECRET_NAME="${SECRET_NAME:-ha-token-home}"
BOX_SECRET="${BOX_SECRET:-$(ls -d "$HOME"/.claude/plugins/cache/sunrise/connect-to-box/*/skills/connect-to-box/scripts/box-secret 2>/dev/null | tail -1)}"
[ -x "$BOX_SECRET" ] || { echo "STOP: box-secret not found. Run ./setup-chip.sh mac" >&2; exit 1; }
"$BOX_SECRET" check "$SECRET_NAME" || { echo "STOP: no token stored as $SECRET_NAME. The owner runs: $BOX_SECRET set $SECRET_NAME" >&2; exit 1; }
SERIAL="${BOARD_SERIAL:-$(adb devices | awk 'NR>1 && $2=="device" {print $1}')}"
[ "$(printf '%s\n' "$SERIAL" | grep -c .)" = "1" ] || { echo "STOP: need exactly one board over USB (or set BOARD_SERIAL)" >&2; exit 1; }

# Copy the helper (and the reference layout, for parity) into the container. Neither holds a secret.
copy() { adb -s "$SERIAL" push "$1" "/tmp/$2" >/dev/null; adb -s "$SERIAL" shell "docker exec homeassistant mkdir -p /tmp/manual && docker cp /tmp/$2 homeassistant:/tmp/manual/$2 && rm -f /tmp/$2" </dev/null; }
copy "$HERE/ha.py" ha.py
if [ "${1:-}" = "parity" ]; then copy "$HERE/../parity-213/house.json" house.json; set -- parity /tmp/manual/house.json "${@:2}"; fi

args=""; for a in "$@"; do args+=" $(printf '%q' "$a")"; done
{ "$BOX_SECRET" get "$SECRET_NAME"; echo; } | adb -s "$SERIAL" shell -T "docker exec -i homeassistant python3 /tmp/manual/ha.py$args"
