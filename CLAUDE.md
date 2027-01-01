# housekeeper: for Claude

Someone cloned this folder and opened you in it. They have an Arduino UNO Q, a USB-C data cable and a
Mac. Your job is the whole install, start to finish, with them: by the end their house runs, and you can
reach it. Or the reverse: the board blank again.

`README.md` says what the pieces are. This file is how you do it.

## Build context

The files in `context/` are loaded here: the general shape of the repository, the board and the software.
Look at them before exploring, and build in the form they imply. The person steers builds by editing them.
Verify what you rely on. If a file and the code disagree, that may be a change the person wants built, so
ask before "correcting" the file. Keep them up to date as your work changes things. The instructions in
this file come first.

@context/README.md

## Start here, every time

Run `./setup-chip.sh` (no arguments). It changes nothing and says what is done and what is next. Believe
it over anything said earlier in the conversation: the person may be resuming.

## The order

Do one step, check it, say what changed in a sentence or two, then the next. Explain as you go, at a
builder's depth. Answer any question, then pick up where you were.

1. **This Mac.** `./setup-chip.sh mac`. If it installed plugins, the person restarts Claude Code and says
   "carry on" (you can't see new skills until then).
2. **The board is plugged in.** `./setup-chip.sh` shows it. If not: a data cable, and a minute to boot.
3. **Wi-Fi.** `./setup-chip.sh wifi` lists the networks. **You do not run the join.** Give the person
   this to run in their own terminal, with their network's name: `./setup-chip.sh wifi "NAME"`. The board
   asks them for the password. Then check with `./setup-chip.sh`.
   **4 GB Arduino UNO Q only: move Docker's storage now, before `base`.** See "The 4 GB UNO Q" below.
4. **The base.** `./setup-chip.sh base`: Docker if it's missing, then `box/` (the compose file and the
   starting configuration) is copied to the board and Home Assistant started from it. A file already on
   the board is never overwritten. The first pull takes a few minutes; say so.
5. **Their account.** They open the address `base` printed and create their Home Assistant account, with
   their location and time zone. This is theirs to do. Wait for "done".
   **Then clear the `http:` warning.** At its first start, Home Assistant 2026.11 copies the `http:` block in
   `configuration.yaml` into its own settings, and later ignores the block and warns about it. Check that
   `/config/.storage/http` has `yaml_migration_done` true and, under `stable`, `use_x_forwarded_for` true
   and 127.0.0.1 and ::1 in `trusted_proxies` (the hub needs them). Only then: ask, back up the file,
   remove only that block, run `check_config`, restart Home Assistant, and check those settings again.
   Keep the block in `box/`: it's what a new board copies from. `.storage/repairs.issue_registry` can keep
   old entries, so it doesn't show what's open.
6. **A shell for the skills.** Run the `connect-to-box` skill. The way in is the USB cable:
   `adb -s <serial> shell`. Install type: Container. Container: `homeassistant`. Config:
   `~/housekeeper/homeassistant` on the board (the compose file is `~/housekeeper/compose.yml`).
7. **Sunrise.** `/sunrise:install`. This board runs Home Assistant 2026.11 or newer, so it is the
   **Marketplace** path in that skill, not HACS.
8. **Console.** `/console:install`. Its step 2 is written for HACS. On 2026.11 those commands don't
   exist: add `quantumquadtrees8523/console-integration` under Settings → Marketplace → Add from link
   (the person clicks, or you do it the way `sunrise:install` does), then carry on from the restart.
   Step 5 installs the hub; the long-lived token goes into `~/console-hub.env` by the person's hand.
   Copy `lib/board-hub-token.sh` to `~/housekeeper/hub-token.sh` on the board (mode 700). The person makes
   the token, then runs `adb -s <serial> shell -t "bash ~/housekeeper/hub-token.sh"` in the Mac's Terminal
   app: it hides the token and saves it only if Home Assistant accepts it. Before installing, say that the
   hub's script runs it with `--privileged --pid host` (root-level control of the board), and get a yes.
   **Check the hub's image first** (`docker manifest inspect ghcr.io/quantumquadtrees8523/console-hub:latest`
   on the board). On 2026-11-29 it needed a GitHub sign-in, although the skill says it doesn't. If it says
   `unauthorized`, stop and ask its owner to choose: sign the board in (they type a classic GitHub token with
   only `read:packages`, in the Terminal app; worked 2026-11-30; Docker keeps it unencrypted in
   `~/.docker/config.json`), or make the package public, which GitHub can't undo. Never leave a token on a
   board meant for someone else. Before asking anyone to make it public, say the image has to be
   checked for secrets. Console 0.19 calls `switch.console_cloud_agent` `switch.console_cloud_access`.
   `switch.console_updates` starts on and lets Console's operator update the house: tell the person.
9. **The claim.** If the board is theirs: `/console:onboard` takes them through signing in at Console's
   site and entering the code. If they are preparing it for someone else: stop here and leave it
   unclaimed.
10. **The welcome.** `/console:onboard` carries on into Sunrise's welcome and the phone.

Finish by running `./setup-chip.sh` once more and reading its report back.

## The 4 GB UNO Q

Only for this board (model "Imola", more than 3 GB of memory, `/home/arduino` on its own partition). Not
the 2 GB UNO Q or any other board: `storage` refuses those, and so should you.

Why: 4 GB is its memory. Its 32 GB of storage is split into a 9.8 GB system partition (about 3 GB free as
shipped) and an 18 GB one at `/home/arduino` (17 GB free). Docker downloads to the small one, which is too
tight for Home Assistant (a 660 MB download, 2.38 GB unpacked). Don't delete
Arduino's images to make room.

1. `./setup-chip.sh` shows where Docker's storage is. If it's `/home/arduino/.docker-data`, the move is
   done. Otherwise say what will change and get a yes. `lib/board-move-docker.sh` is the whole move: it
   copies Docker's storage (never deletes the old copy), keeps Docker's other settings, makes Docker wait
   for the big partition at startup, and puts everything back if a step fails.
2. **You do not run the move.** The person runs `./setup-chip.sh storage` in the Mac's Terminal app, and
   types the board's password. It takes a few minutes; the cable and power stay in. Don't edit
   `setup-chip.sh` or use Docker on the board while it runs.
3. Check it: `docker info --format '{{.DockerRootDir}}'` says `/home/arduino/.docker-data`, and the images
   are the same as before.
4. Restart, also theirs to run, because it needs the board's password:
   `adb -s <serial> shell -t "sudo systemctl reboot"`. Never by pulling the power. Note
   `/proc/sys/kernel/random/boot_id` first: a new one proves the board restarted.
5. Check step 3 again, that the board is online, and that `home-arduino.mount` became active before Docker
   started. Only then run `base`.

The old copy stays in `/var/lib/docker`. Deleting it can't be undone: only after step 5, and only if the
person says yes to exactly that. `reset-chip.sh` doesn't undo this move.

## A second way in: SSH (optional)

USB can drop (see Rules), and replugging can cut the board's power, so offer SSH over Wi-Fi. It's a
security change: explain it, let the person read `lib/board-ssh.sh`, and get a yes first. It's key only, for
the user `arduino` only, and it accepts only private IPv4 addresses. `./setup-chip.sh ssh` refuses if someone
else set SSH up or the board has someone else's key. If housekeeper already turned it on, it says so, leaves
the board alone and prints how to connect (no password, so you can run it; tested only with a stand-in for `adb`).

1. The person makes a key **only for this board, with a passphrase**, in the Mac's Terminal app:
   `ssh-keygen -t ed25519 -f ~/.ssh/housekeeper_uno_q -C housekeeper-uno-q`, then
   `ssh-add --apple-use-keychain ~/.ssh/housekeeper_uno_q`. Say that Claude can then use it. Never reuse
   another house's key. Check that it got a passphrase, without reading the key out: if
   `ssh-keygen -y -P '' -f ~/.ssh/housekeeper_uno_q >/dev/null 2>&1` succeeds, it has none.
2. They run `./setup-chip.sh ssh` there too, and type the board's password. It saves the board's identity,
   read over USB, in `~/.ssh/housekeeper_known_hosts`. Give commands that change SSH as plain text, not
   with a Run button.
3. Check, with that identity file and the printed options: the key signs in over Wi-Fi; with no key, only
   `publickey` is offered and it's refused; root is refused; a wrong identity is refused.

`./setup-chip.sh ssh-off` undoes it, even without the key. `reset-chip.sh` doesn't turn SSH off: run
`ssh-off` first.

## The household plugin

`claude-plugins/console-home` lets someone use a finished house from any Claude app. It isn't part of the
install. Keep it bare, because everyone who installs it gets its files: the relay's address and one short
skill. How the house works belongs in Sunrise's skills on the box. After a change, raise `version` in its
`plugin.json` and run `claude plugin validate .` and `claude plugin validate claude-plugins/console-home`.

## Taking it off

`./reset-chip.sh` is the inverse of all of the above. It erases a house and cannot be undone.

- Run `DRY_RUN=1 ./reset-chip.sh` first and show the person the list.
- `reset-chip.sh` leaves the board's GitHub sign-in. If `~/.docker/config.json` on the board lists `ghcr.io`,
  run `docker logout ghcr.io` there first, check it's gone, and have the person delete the token on GitHub.
- The real run asks them to type the board's serial, in their own terminal. Prefer that.
- Only pass `--yes` yourself after they have said yes, in this conversation, to that exact list.
- Never run it against a board you haven't just listed, and never when more than one is plugged in.

## Rules

- The app's Run button runs a command exactly as written, in a panel you can read. Never put a placeholder
  like `NAME` in a command you give; use the real value. Send anything that asks for a password to the
  Mac's Terminal app. If it ran in the panel anyway, check the board, not the panel.
- A new UNO Q's board password starts out expired, so the first `sudo` asks for a **new** one. It's the
  board's login, not the Wi-Fi password. Warn the person before their first `sudo`.
- If adb says the board is `offline` while Home Assistant still answers, try `adb reconnect offline`, then
  `adb kill-server` and `adb start-server`, once each. Neither worked either time this happened; replugging
  the cable at the Mac fixed the first one, but it came back within about 15 minutes. Moving
  it to a different Mac port worked after the second (it stayed up for the minute it was watched), so try
  another port early, and another data cable if there is one. That cable can be the board's only power, so replugging it is a power cut: say
  so, and get a yes first. The board's id in `ioreg -p IOUSB` also changes when adb reconnects, so a new id
  doesn't prove a replug; a new `boot_id` proves the board restarted. Then
  check the storage, Docker, the database and any backup before going on.
- Never ask for, type, print or store a password, token or key. Wi-Fi password, Home Assistant password,
  the hub's token, Google sign-in: all typed by the person, outside this session.
- One change, then check it. If a step fails twice, say what you tried and what you saw, and stop.
- Don't upgrade Home Assistant or change `versions.env` unless asked.
- Locks, alarms and garage doors are never test devices.
- Makaan is the first house, not part of an install. Its Home Assistant setup already lives in `box/`
  here. Don't clone it, run it on the board, or change it.
- On a real board (a 4 GB UNO Q), these have been run: Wi-Fi, the storage move and the restart after it,
  `base` (Home Assistant 2026.11.3), the person's account, the `http:` cleanup, turning SSH on, and adding
  Sunrise 0.7.1, MCP Server, Console 0.19.0 and the hub 0.10.0 (connected to the relay, not claimed; Claude
  not connected). The rest hasn't. When something here is wrong, say so plainly, fix the script or
  this file, and tell the person what you changed.
