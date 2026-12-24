#!/usr/bin/env bash
# Put Console's house on an Arduino UNO Q, from a Mac, over the USB cable.
#
#   ./setup-chip.sh            what's done and what's next (changes nothing)
#   ./setup-chip.sh mac        this Mac: adb, and the Claude Code plugins
#   ./setup-chip.sh wifi NAME  join the board to a Wi-Fi network (you type the password, on the board's prompt)
#   ./setup-chip.sh storage    4 GB UNO Q only: move Docker's storage to the big partition (you type the board's password)
#   ./setup-chip.sh ssh        optional: a second way in over Wi-Fi, with a key only (you type the board's password)
#   ./setup-chip.sh ssh-off    turns that off again (you type the board's password)
#   ./setup-chip.sh base       the board: Docker if it's missing, then Home Assistant from box/ (compose.yml and its starting config)
#
# Every stage can be run again; one that is already done says so and changes nothing.
# The rest (your Home Assistant account, Sunrise, Console, the hub, the claim, the welcome) is a
# conversation in Claude Code: see CLAUDE.md. reset-chip.sh undoes all of it.
set -euo pipefail
. "$(dirname "$0")/lib/common.sh"

stage_mac() {
  say "This Mac"
  if have adb; then note "adb: already here"
  else
    have brew || die "Homebrew isn't installed (https://brew.sh). Install it, then run this again."
    note "installing adb (android-platform-tools)"; brew install android-platform-tools
  fi
  have claude || die "Claude Code isn't installed (https://claude.com/claude-code). Install it, then run this again."
  local known; known="$(claude plugin marketplace list 2>/dev/null || true)"
  for repo in "$SUNRISE_REPO" "$CONSOLE_REPO"; do
    if printf '%s' "$known" | grep -q "$repo"; then note "plugin source $repo: already added"
    else note "adding plugin source $repo"; claude plugin marketplace add "$repo"; fi
  done
  local installed; installed="$(claude plugin list 2>/dev/null || true)"
  for plugin in $PLUGINS; do
    if printf '%s' "$installed" | grep -qF "$plugin"; then note "plugin $plugin: already installed"
    else note "installing plugin $plugin"; claude plugin install "$plugin"; fi
  done
  note "done. Restart Claude Code if it was open, so it sees the plugins."
}

stage_wifi() {
  local name="${1:-}"
  pick_board
  say "Wi-Fi (board $SERIAL)"
  if board_online; then note "the board is already online at $(board_ip)"; return 0; fi
  if [ -z "$name" ]; then
    note "networks the board can see:"
    board "nmcli -t -f SSID,SIGNAL,SECURITY device wifi list 2>/dev/null | awk -F: '\$1!=\"\"' | sort -t: -k2 -nr | head -15" | sed 's/^/      /'
    die "Run this yourself, in your own terminal, with your network's name:  ./setup-chip.sh wifi \"NAME\""
  fi
  # Check the name before anything prompts, so a typo (or the word NAME) never reaches a password prompt.
  local seen; seen="$(board "nmcli -t --escape no -f SSID device wifi list --rescan yes 2>/dev/null || nmcli -t --escape no -f SSID device wifi list")"
  grep -Fxq -- "$name" <<<"$seen" || die "The board can't see a network called \"$name\". Nothing was changed. For the names it can see:  ./setup-chip.sh wifi"
  [ -t 0 ] || die "This stage asks for the Wi-Fi password, so a person has to run it in their own terminal:  ./setup-chip.sh wifi \"$name\""
  # sudo only when the board's user isn't allowed to join networks. Never as a retry: a wrong Wi-Fi
  # password would lead to sudo's prompts, and on a new board sudo asks for a NEW board password.
  local sudo="" quoted
  if [ "$(board "nmcli -t -f PERMISSION,VALUE general permissions | grep -x 'org.freedesktop.NetworkManager.network-control:yes' >/dev/null && echo ok")" != "ok" ]; then
    sudo="sudo "
    note "this board needs its own login password (not the Wi-Fi one) to join a network. A prompt from sudo, or for a \"New password\", means the board's."
  fi
  note "the board will ask for the Wi-Fi password. It goes to the board only; this script never sees it."
  quoted="'$(printf '%s' "$name" | sed "s/'/'\\\\''/g")'"
  # --ask makes nmcli prompt on the board's own terminal.
  adb -s "$SERIAL" shell -t "${sudo}nmcli --ask device wifi connect $quoted" || true
  board_online && note "online at $(board_ip)" || die "The board still isn't online. Check the name and password and run this again."
}

# The 4 GB UNO Q only (its board name is "Imola"; the 2 GB one has less storage, laid out differently).
is_uno_q_4gb() {
  [ "$(board 'tr -d "\0" </proc/device-tree/model 2>/dev/null | grep -q Imola && awk "/MemTotal/ {exit !(\$2 > 3000000)}" /proc/meminfo && mountpoint -q /home/arduino && echo ok')" = "ok" ]
}

stage_storage() {
  pick_board
  say "Docker's storage (board $SERIAL)"
  is_uno_q_4gb || die "This is only for the 4 GB Arduino UNO Q, and this board doesn't look like one. Nothing was changed."
  local d root; d="$(docker_cmd)"; [ -n "$d" ] || die "Docker isn't usable on the board yet."
  root="$(board "$d info --format '{{.DockerRootDir}}'")"
  if [ "$root" = "$DOCKER_BIG_DIR" ]; then note "already on the big partition ($root)"; return 0; fi
  if [ -n "$DRY_RUN" ]; then note "[dry run] on the board, as root: lib/board-move-docker.sh ($root -> $DOCKER_BIG_DIR)"; return 0; fi
  [ -t 0 ] || die "This stage asks for the board's password, so a person has to run it in their own terminal:  ./setup-chip.sh storage"
  # A private folder (mktemp makes it 700): adb push leaves files writable by anyone, and this one runs as root.
  local tmp script; tmp="$(board 'mktemp -d /tmp/housekeeper.XXXXXX')"
  case "$tmp" in /tmp/housekeeper.*) ;; *) die "Couldn't make a temporary folder on the board. Nothing was changed." ;; esac
  script="$tmp/board-move-docker.sh"
  adb -s "$SERIAL" push "$HK_ROOT/lib/board-move-docker.sh" "$script" >/dev/null
  note "the board will ask for its own login password (not the Wi-Fi one). This script never sees it."
  note "if it asks for a NEW password instead, press Ctrl+C."
  adb -s "$SERIAL" shell -t "sudo bash $script" || true
  board "rm -f $script; rmdir $tmp"
  root="$(board "$d info --format '{{.DockerRootDir}}'")"
  [ "$root" = "$DOCKER_BIG_DIR" ] || die "Docker's storage didn't move (it's at ${root:-an unknown place}). What went wrong is above."
  note "moved. Next: restart the board and check Docker again, before ./setup-chip.sh base"
}

# Copy lib/board-ssh.sh to a private folder on the board and run it as root. The person types the board's password.
# It returns its failures instead of stopping, so stage_ssh can take its key back.
run_board_ssh() {
  local tmp code=0; tmp="$(board 'mktemp -d /tmp/housekeeper.XXXXXX')" || tmp=""
  case "$tmp" in /tmp/housekeeper.*) ;; *) note "couldn't make a temporary folder on the board" >&2; return 1 ;; esac
  adb -s "$SERIAL" push "$HK_ROOT/lib/board-ssh.sh" "$tmp/board-ssh.sh" >/dev/null
  note "the board will ask for its own login password (not the Wi-Fi one). This script never sees it."
  note "if it asks for a NEW password instead, press Ctrl+C."
  adb -s "$SERIAL" shell -t "sudo bash $tmp/board-ssh.sh $1" || code=$?
  board "rm -f $tmp/board-ssh.sh; rmdir $tmp"
  return "$code"
}

# The Mac's public key, checked: one ed25519 line. Sets KEY_BLOB.
read_public_key() {
  [ -f "$SSH_KEY.pub" ] || die "There's no key for this board yet. Make one, with a passphrase:  ssh-keygen -t ed25519 -f $SSH_KEY -C housekeeper-uno-q"
  [ "$(grep -c . "$SSH_KEY.pub")" = "1" ] || die "$SSH_KEY.pub should have exactly one line."
  local type rest; read -r type KEY_BLOB rest < "$SSH_KEY.pub" || true
  [ "$type" = "ssh-ed25519" ] && [[ "$KEY_BLOB" =~ ^[A-Za-z0-9+/=]+$ ]] || die "$SSH_KEY.pub isn't an ed25519 public key."
}

# Takes only the key(s) ./setup-chip.sh ssh added (they end in "housekeeper") off the board, and leaves any
# others. It doesn't need the key on this Mac: ssh-off has to work even if that key is lost.
remove_board_key() {
  board "f=\$HOME/.ssh/authorized_keys; [ ! -f \$f ] || { umask 077; grep -vE '^ssh-ed25519 [A-Za-z0-9+/=]+ housekeeper\$' \$f > \$f.new; cat \$f.new > \$f; rm -f \$f.new; }"
}

# What housekeeper has set up on the board, read without a password:
#   off     its settings aren't there
#   on      they are, and SSH is running and starts with the board
#   partly  they are, but SSH isn't running, or won't start with the board
# Nothing if the board didn't answer. The file is SETTINGS in lib/board-ssh.sh: keep them in step.
ssh_state() {
  board "if [ ! -e /etc/ssh/sshd_config.d/00-housekeeper.conf ]; then echo off; elif systemctl is-active --quiet ssh.service && systemctl is-enabled --quiet ssh.service; then echo on; else echo partly; fi" || true
}

# The board's identity, read over the cable, so the Mac never has to trust whatever answers on Wi-Fi.
# Saves it if this Mac doesn't have it yet, then says how to connect.
ssh_ready() {
  local id; id="$(board 'cut -d" " -f1,2 /etc/ssh/ssh_host_ed25519_key.pub')" || id=""
  case "$id" in "ssh-ed25519 "*) ;; *) die "SSH is on, but the board's identity couldn't be read over USB, so don't connect yet. To try again: ./setup-chip.sh ssh   To turn it off: ./setup-chip.sh ssh-off" ;; esac
  id="housekeeper-$SERIAL $id"
  if [ "$(cat "$SSH_KNOWN_HOSTS" 2>/dev/null || true)" != "$id" ]; then
    (umask 077; printf '%s\n' "$id" > "$SSH_KNOWN_HOSTS")
    note "saved the board's identity on this Mac, in $SSH_KNOWN_HOSTS"
  fi
  note "ready. To connect:"
  note "  ssh -i $SSH_KEY -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=$SSH_KNOWN_HOSTS -o HostKeyAlias=housekeeper-$SERIAL arduino@$(board_ip)"
}

stage_ssh() {
  pick_board
  say "SSH over Wi-Fi (board $SERIAL)"
  board_online || die "The board isn't online yet."
  read_public_key
  local others; others="$(board "cat \$HOME/.ssh/authorized_keys 2>/dev/null | grep -vE '^[[:space:]]*(#|\$)' | grep -vcF '$KEY_BLOB'" || true)"
  [ "${others:-0}" = "0" ] || die "The board already has $others other SSH key(s), and SSH lets them in whenever it's on. Look at them first. Nothing was changed."
  case "$(ssh_state)" in
    off) ;;
    on)
      [ "$(board "grep -qs '^[^#]*$KEY_BLOB' \$HOME/.ssh/authorized_keys && echo ok")" = "ok" ] || die "SSH is already on, but this Mac's key wasn't found on the board. Nothing was changed. To set it up again:  ./setup-chip.sh ssh-off   and then:  ./setup-chip.sh ssh"
      note "already on, and this Mac's key is in place. Nothing was changed on the board."
      [ -n "$DRY_RUN" ] || ssh_ready
      return 0 ;;
    partly) die "housekeeper's SSH settings are on the board, but SSH isn't running or won't start with the board. Nothing was changed. To set it up again:  ./setup-chip.sh ssh-off   and then:  ./setup-chip.sh ssh" ;;
    *) die "Couldn't tell whether SSH is already on. Nothing was changed. Check the cable, then run this again." ;;
  esac
  if [ -n "$DRY_RUN" ]; then note "[dry run] add $SSH_KEY.pub to the board, then, as root: lib/board-ssh.sh on"; return 0; fi
  [ -t 0 ] || die "This stage asks for the board's password, so a person has to run it in their own terminal:  ./setup-chip.sh ssh"
  # As the board's own user, not root. It does nothing until SSH is on. The board says "added" only if the
  # key wasn't there, because a failure takes back only what this run added.
  local added; added="$(board "umask 077; mkdir -p \$HOME/.ssh; f=\$HOME/.ssh/authorized_keys; grep -qs '^[^#]*$KEY_BLOB' \$f || { echo 'ssh-ed25519 $KEY_BLOB housekeeper' >> \$f && echo added; }; chmod 700 \$HOME/.ssh; chmod 600 \$f")" \
    || die "Couldn't check or add this Mac's key on the board. SSH wasn't turned on. Check the cable, then run this again."
  if ! run_board_ssh on; then
    # A failure here doesn't prove SSH is off: the cable can drop just after it came on. Then the key is the way in.
    [ "$(ssh_state)" = "off" ] || die "That reported a problem, but SSH may be on, so this Mac's key was left on the board. What went wrong is above. To check:  ./setup-chip.sh ssh"
    [ "$added" = "added" ] || die "SSH wasn't turned on. This Mac's key was on the board before this run, so it was left there. What went wrong is above."
    remove_board_key || die "SSH wasn't turned on, but this Mac's key couldn't be taken off the board again. What went wrong is above."
    die "SSH wasn't turned on, and this Mac's key is off the board again. What went wrong is above."
  fi
  ssh_ready
}

stage_ssh_off() {
  pick_board
  say "Turning SSH off (board $SERIAL)"
  if [ -n "$DRY_RUN" ]; then note "[dry run] on the board, as root: lib/board-ssh.sh off, then remove the key housekeeper added"; return 0; fi
  [ -t 0 ] || die "This stage asks for the board's password, so a person has to run it in their own terminal:  ./setup-chip.sh ssh-off"
  run_board_ssh off || die "SSH may still be on. What went wrong is above."
  remove_board_key
  rm -f "$SSH_KNOWN_HOSTS"
  note "the key housekeeper added is off the board. If this Mac has its copy, it is still at $SSH_KEY"
}

stage_base() {
  pick_board
  say "The board's base (board $SERIAL)"
  board_online || die "The board isn't online yet. Run:  ./setup-chip.sh wifi \"NAME\""
  local d; d="$(docker_cmd)"
  if [ -z "$d" ]; then
    if [ "$(board 'command -v docker >/dev/null 2>&1 && echo ok')" = "ok" ]; then
      die "Docker is on the board but needs a password to use. On the board (adb shell): sudo usermod -aG docker \$USER, then unplug and plug the board back in."
    fi
    [ "$(board 'sudo -n true 2>/dev/null && echo ok')" = "ok" ] || die "Docker is missing and installing it needs the board's password. On the board (adb shell): sudo apt-get update && sudo apt-get install -y docker.io && sudo usermod -aG docker \$USER && touch ~/.housekeeper-installed-docker"
    note "installing Docker"
    board_do 'sudo -n apt-get update -qq && sudo -n apt-get install -y -qq docker.io && sudo -n usermod -aG docker "$USER" && touch "$HOME/.housekeeper-installed-docker"'
    d="sudo -n docker"
  else note "Docker: already here ($d)"; fi

  local home dir; home="$(board_home)"; [ -n "$home" ] || die "Couldn't read the board's home folder."
  dir="$home/$HK_DIR_NAME"

  # box/ (the compose file and the starting configuration) goes to the board. A file Home Assistant or
  # the household already has there is never overwritten: only what's missing is added.
  note "copying box/ to the board ($dir)"
  if [ -z "$DRY_RUN" ]; then
    board "umask 022; mkdir -p '$dir/homeassistant' '$dir/.incoming' && chmod 700 '$dir/.incoming' && rm -rf '$dir/.incoming'/*" >/dev/null
    adb -s "$SERIAL" push "$HK_ROOT/box/." "$dir/.incoming/" >/dev/null
    board "umask 022; cp '$dir/.incoming/compose.yml' '$dir/compose.yml' && for f in '$dir'/.incoming/homeassistant/*; do [ -e '$dir/homeassistant/'\"\$(basename \"\$f\")\" ] || cp \"\$f\" '$dir/homeassistant/'; done; rm -rf '$dir/.incoming'" >/dev/null
    # adb makes files anyone on the board can change, and these decide what a privileged container runs.
    board "find '$dir' -user \"\$(id -un)\" ! -type l -perm /022 -exec chmod go-w {} + 2>/dev/null; true" >/dev/null
  else note "[dry run] adb push box/ and add the files that are missing"; fi

  local env="HA_VERSION=$HA_VERSION HA_CONTAINER=$HA_CONTAINER"
  if [ "$(board "$d ps --format '{{.Names}}' | grep -x '$HA_CONTAINER'")" = "$HA_CONTAINER" ]; then
    note "Home Assistant: already running"
  elif [ "$(board "$d compose version >/dev/null 2>&1 && echo ok")" = "ok" ]; then
    note "starting Home Assistant $HA_VERSION. The first pull takes a few minutes."
    board_do "cd '$dir' && $env $d compose up -d"
  else
    # No compose on the board: the same service, said the long way. Keep it in step with box/compose.yml.
    note "starting Home Assistant $HA_VERSION (this board has no docker compose; using docker run). The first pull takes a few minutes."
    board_do "$d rm -f $HA_CONTAINER >/dev/null 2>&1; $d run -d --name $HA_CONTAINER --restart unless-stopped --privileged --network host --stop-timeout 60 --log-driver json-file --log-opt max-size=10m --log-opt max-file=3 -v '$dir/homeassistant':/config -v /etc/localtime:/etc/localtime:ro -v /run/dbus:/run/dbus:ro $HA_IMAGE"
  fi
  [ -n "$DRY_RUN" ] && return 0
  note "waiting for Home Assistant to answer"
  local i code=""
  for i in $(seq 1 60); do
    code="$(board "python3 -c \"import urllib.request as u;print(u.urlopen('http://127.0.0.1:$HA_PORT/manifest.json',timeout=3).status)\" 2>/dev/null")" || true  # no answer yet: with set -e, this would end the script
    [ "$code" = "200" ] && break; sleep 5
  done
  [ "$code" = "200" ] || die "Home Assistant didn't answer in 5 minutes. Look at: adb shell $d logs --tail 50 $HA_CONTAINER"
  note "Home Assistant is up: http://$(board_ip):$HA_PORT"
  note "next, in a browser: create your account there. Then, in Claude Code in this folder: \"carry on setting up my box\"."
}

# yes, no, or nothing if Home Assistant isn't answering. Asks Home Assistant itself: .storage/auth is there
# before anyone has an account. Once its setup is finished, this address can be gone (404), which is a yes.
account_exists() {
  board "python3 -I - <<'PY' 2>/dev/null
import json, urllib.error, urllib.request
try:
    steps = json.load(urllib.request.urlopen('http://127.0.0.1:$HA_PORT/api/onboarding', timeout=3))
    print('no' if any(s['step'] == 'user' and not s['done'] for s in steps) else 'yes')
except urllib.error.HTTPError as e:
    print('yes' if e.code == 404 else '')
PY" || true
}

stage_status() {
  say "This Mac"
  have adb && note "adb: yes" || note "adb: no            -> ./setup-chip.sh mac"
  if have claude; then
    local installed; installed="$(claude plugin list 2>/dev/null || true)"
    for plugin in $PLUGINS; do printf '%s' "$installed" | grep -qF "$plugin" && note "plugin $plugin: yes" || note "plugin $plugin: no   -> ./setup-chip.sh mac"; done
  else note "Claude Code: no    -> https://claude.com/claude-code"; fi
  have adb || return 0
  local list; list="$(adb devices | awk 'NR>1 && $2=="device" {print $1}')"
  [ -n "$list" ] || { say "The board"; note "not found over USB (data cable? give it a minute after plugging in)"; return 0; }
  pick_board
  say "The board ($SERIAL)"
  note "system: $(board '. /etc/os-release 2>/dev/null; echo "$PRETTY_NAME"'), $(board "df -h / | awk 'NR==2{print \$4\" free\"}'")"
  if board_online; then note "online: yes, at $(board_ip)"; else note "online: no         -> ./setup-chip.sh wifi \"NAME\"   (a person runs this)"; fi
  local d; d="$(docker_cmd)"
  [ -n "$d" ] || { note "Docker: no (or needs a password) -> ./setup-chip.sh base"; return 0; }
  note "Docker: yes, storage at $(board "$d info --format '{{.DockerRootDir}}'")"
  local names; names="$(board "$d ps --format '{{.Names}}'")"
  if printf '%s\n' "$names" | grep -qx "$HA_CONTAINER"; then
    note "Home Assistant: running, http://$(board_ip):$HA_PORT"
    local cfg; cfg="$(board_home)/$HK_DIR_NAME/homeassistant"
case "$(account_exists)" in
      yes) note "  an account exists: yes" ;;
      no) note "  an account exists: no  -> open the address above and create yours" ;;
      *) note "  an account exists: can't tell yet (Home Assistant isn't answering)" ;;
    esac
    for part in sunrise console; do [ "$(board "ls '$cfg/custom_components/$part/manifest.json' >/dev/null 2>&1 && echo ok")" = "ok" ] && note "  $part: installed" || note "  $part: no          -> in Claude Code: /$part:install"; done
  else note "Home Assistant: no  -> ./setup-chip.sh base"; fi
  printf '%s\n' "$names" | grep -qx "$HUB_CONTAINER" && note "hub: running          (claimed? see: adb shell $d logs --tail 5 $HUB_CONTAINER)" || note "hub: no              -> part of /console:install"
}

case "${1:-status}" in
  mac) stage_mac ;;
  wifi) shift; stage_wifi "${1:-}" ;;
  storage) stage_storage ;;
  ssh) stage_ssh ;;
  ssh-off) stage_ssh_off ;;
  base) stage_base ;;
  status) stage_status ;;
  *) sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
