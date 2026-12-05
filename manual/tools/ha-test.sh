#!/usr/bin/env bash
# TEST HOUSES ONLY. Like ha.sh, but the token is the test owner's, kept on the board in the Home
# Assistant container (/config/.test-token, root, 600), so nothing is needed from the Mac's Keychain.
#   manual/tools/ha-test.sh <command> [...]    (commands: see ha.py; parity is not offered here)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SERIAL="${BOARD_SERIAL:-$(adb devices | awk 'NR>1 && $2=="device" {print $1}')}"
[ "$(printf '%s\n' "$SERIAL" | grep -c .)" = "1" ] || { echo "STOP: need exactly one board over USB (or set BOARD_SERIAL)" >&2; exit 1; }
[ "${1:-}" != "parity" ] || { echo "STOP: a test house learns its own layout; parity isn't run from here" >&2; exit 1; }
adb -s "$SERIAL" push "$HERE/ha.py" /tmp/ha.py >/dev/null
adb -s "$SERIAL" shell "docker exec homeassistant mkdir -p /tmp/manual && docker cp /tmp/ha.py homeassistant:/tmp/manual/ha.py && rm -f /tmp/ha.py" </dev/null
args=""; for a in "$@"; do args+=" $(printf '%q' "$a")"; done
adb -s "$SERIAL" shell -T "docker exec -e HA_TOKEN_FILE=/config/.test-token homeassistant python3 /tmp/manual/ha.py$args" </dev/null
