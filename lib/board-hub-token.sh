#!/usr/bin/env bash
# Runs ON THE BOARD, as arduino. The PERSON starts it, in the Mac's Terminal app, and types the token:
#   adb -s <serial> shell -t "bash ~/housekeeper/hub-token.sh"
# It asks for the hub's Home Assistant token (nothing shows while it's typed), checks that Home Assistant
# accepts it, and only then saves it in ~/console-hub.env (mode 600). Other lines in that file stay.
# The token is never printed and never part of a command.
set -euo pipefail
umask 077

ENV_FILE="$HOME/console-hub.env"
URL="${HUB_HA_URL:-http://127.0.0.1:8123}"

stop() { printf '\nSTOP: %s\n' "$*" >&2; exit 1; }
command -v curl >/dev/null || stop "curl isn't on this board."

printf 'Paste the Home Assistant token, then press Return (nothing will show): '
IFS= read -rs token || stop "Nothing was entered. Nothing was saved."
printf '\n'
token="${token//[[:space:]]/}"
[[ "$token" =~ ^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$ ]] \
  || stop "That doesn't look like a Home Assistant token. Nothing was saved. Copy the whole token and try again."

# printf is built into bash, so the token isn't in any process's arguments.
code="$(printf 'Authorization: Bearer %s\n' "$token" | curl -s -o /dev/null -m 15 -w '%{http_code}' -H @- "$URL/api/")" || true
[ "$code" = "200" ] || stop "Home Assistant didn't accept it (answer: ${code:-none}). Nothing was saved."

new="$(mktemp "$ENV_FILE.XXXXXX")"
trap 'rm -f "$new"' EXIT
if [ -f "$ENV_FILE" ]; then grep -vE '^(HA_URL|HA_TOKEN)=' "$ENV_FILE" > "$new" || true; fi
printf 'HA_URL=%s\nHA_TOKEN=%s\n' "$URL" "$token" >> "$new"
chmod 600 "$new"
mv "$new" "$ENV_FILE"
trap - EXIT
echo "Saved. Home Assistant accepted the token."
