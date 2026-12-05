#!/usr/bin/env bash
# Runs ON THE BOARD, as root: "on" or "off". ./setup-chip.sh ssh (or ssh-off) copies it there and starts
# it; don't run it on a Mac.
#
# on:  SSH with a key only, as the user "arduino" only, IPv4 only, and only from private (home) network
#      addresses. The settings are checked before SSH starts, and taken back out if anything fails.
# off: stops SSH, keeps it from starting with the board, and removes those settings. It leaves the
#      board's own identity keys (/etc/ssh/ssh_host_*) in place.
set -euo pipefail

CONFIG=/etc/ssh/sshd_config
SETTINGS=/etc/ssh/sshd_config.d/00-housekeeper.conf   # 00: sshd uses the first value it reads
KEYS=/home/arduino/.ssh/authorized_keys
RUNDIR=/run/sshd
SSHD=/usr/sbin/sshd

note() { printf '    %s\n' "$*"; }
stop() { printf '\nSTOP: %s\n' "$*" >&2; exit 1; }
[ "$(id -u)" = "0" ] || stop "This has to run as root."

turn_off() {
  systemctl disable --now ssh.service
  rm -f "$SETTINGS"
}

if [ "${1:-}" = "off" ]; then
  [ -f "$SETTINGS" ] || stop "housekeeper didn't turn SSH on here ($SETTINGS is missing). Nothing was changed."
  turn_off
  ! systemctl is-active --quiet ssh.service || stop "SSH is still running. Look at: systemctl status ssh"
  note "SSH is off and won't start with the board."
  exit 0
fi
[ "${1:-}" = "on" ] || stop "Say on or off."

# Checks. Nothing has changed until these have all passed.
[ -x "$SSHD" ] || stop "SSH isn't installed on this board."
[ ! -e "$SETTINGS" ] || stop "$SETTINGS already exists. Look at it, or run ssh-off first."
for unit in ssh.service ssh.socket; do
  ! systemctl is-active --quiet "$unit" || stop "$unit is already running, so someone else set SSH up. Look at it first."
  ! systemctl is-enabled --quiet "$unit" || stop "$unit is already set to start, so someone else set SSH up. Look at it first."
done
grep -qE '^[[:space:]]*Include[[:space:]]+/etc/ssh/sshd_config\.d/\*\.conf' "$CONFIG" || stop "$CONFIG doesn't read the settings folder."
[ -s "$KEYS" ] || stop "There's no key at $KEYS, so nobody could sign in."

started=""; finished=""
finish() {
  local code=$?
  trap - EXIT; trap '' HUP INT TERM; set +e
  if [ -n "$started" ] && [ -z "$finished" ]; then
    note "that didn't work: turning SSH back off"
    turn_off
    if systemctl is-active --quiet ssh.service; then note "SSH is STILL RUNNING. Look at: systemctl status ssh"; else note "SSH is off."; fi
    [ "$code" != "0" ] || code=1
  fi
  exit "$code"
}
trap finish EXIT
trap 'exit 130' HUP INT TERM
started=1

note "writing the settings"
cat > "$SETTINGS" <<'CONF'
# Put here by housekeeper. ./setup-chip.sh ssh-off removes it.
AddressFamily inet
PubkeyAuthentication yes
AuthenticationMethods publickey
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
AuthorizedKeysFile .ssh/authorized_keys
AllowUsers arduino@10.0.0.0/8 arduino@172.16.0.0/12 arduino@192.168.0.0/16
AllowTcpForwarding no
AllowStreamLocalForwarding no
AllowAgentForwarding no
PermitTunnel no
X11Forwarding no
CONF
chmod 644 "$SETTINGS"

note "checking them before SSH starts"
ssh-keygen -A >/dev/null     # the board's identity keys, if they're missing
mkdir -p -m 755 "$RUNDIR"
"$SSHD" -t || stop "SSH doesn't accept its settings."
# What sshd would really use for this user, with every file read. Nothing else may have overridden ours.
used="$("$SSHD" -T -C user=arduino,host=home,addr=192.168.1.2)" || stop "Couldn't read the settings SSH would use."
for want in "addressfamily inet" "pubkeyauthentication yes" "authenticationmethods publickey" "passwordauthentication no" \
  "kbdinteractiveauthentication no" "permitrootlogin no" "authorizedkeysfile .ssh/authorized_keys" \
  "allowtcpforwarding no" "allowstreamlocalforwarding no" "allowagentforwarding no" "permittunnel no" "x11forwarding no"; do
  grep -qix -- "$want" <<<"$used" || stop "SSH wouldn't use this setting: $want"
done
allowed="$(awk 'tolower($1)=="allowusers" {for (i=2;i<=NF;i++) print $i}' <<<"$used" | sort | paste -sd' ' -)"
[ "$allowed" = "arduino@10.0.0.0/8 arduino@172.16.0.0/12 arduino@192.168.0.0/16" ] || stop "SSH would let in someone else: $allowed"

note "turning SSH on"
systemctl enable --now ssh.service
systemctl is-active --quiet ssh.service || stop "SSH didn't start."
finished=1
note "SSH is on: key only, user arduino only, home network only. It will start with the board."
