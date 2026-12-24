# The wipe

The wipe takes a house off [the board](the-board.md): the containers, every setting and memory, and the saved
Wi-Fi. `reset-chip.sh` does it. It can't be undone, and it isn't a factory reset.

## How it fits in

It is roughly [the install](the-install.md) in reverse, for starting again or passing the board on. Setting the
board up afterwards gives it a new, unclaimed [hub](the-hub.md). Console's site may still list the old house,
because [the claim](claiming-a-house.md) is recorded there and not only on the board.

## How it works

1. **Pick the board.** With two plugged in and none named, it [refuses to guess](reaching-the-board.md).
2. **Check the folder's name.** The path to delete has to end in the expected folder name, so an empty or odd
   value can't point it at something else.
3. **List what would go.** This part only reads.
4. **Ask.** A person has to type the board's serial, which shows they mean this board. `--yes` skips the
   question, and is only for when they have already agreed to that exact list.
5. **Remove**, newest first: the hub, Music Assistant and [Home Assistant](home-assistant.md) containers, the
   hub's stored identity, the images, Home Assistant's folder and the hub's files.
6. **Remove Docker**, only if housekeeper installed it. The install leaves a marker file when it does.
7. **Forget Wi-Fi**, last, because the board goes offline here. `--keep-wifi` skips it.

`--mac` also takes the plugins off the Mac. `--factory` runs nothing: it points to
[Arduino's flasher](https://github.com/arduino/arduino-flasher-cli), which replaces the whole system.

With `DRY_RUN=1` it prints the commands instead of running them. Its closing lines still say things "are gone",
although nothing was removed.

## Where it can stop halfway

1. Home Assistant writes its files as root, the administrator user.
2. So the board's ordinary user may not be able to delete them, and the script can't type a password.
3. By then the containers and images are already gone, because they are removed first.
4. The script stops and prints a `sudo` command for the person to run.

The manual avoids this by handing the files back to the ordinary user first, in step 18.2. That step uses the
Home Assistant container to find an image to work with. The manual's troubleshooting table also suggests 18.2
*after* the wipe has stopped, but from reading the code, the container and image it needs would be gone by then.
The script's own `sudo` command doesn't depend on them.

## What stays behind

- [Docker's moved storage](moving-dockers-storage.md) and the old copy of it.
- The [SSH](ssh-over-wifi.md) settings and key. Run `ssh-off` first.
- A GitHub sign-in, if the board was given one for the hub's image.
- A hub image built on the board, which has a different name from the downloaded one the script removes.
- Piper, Whisper and Music Assistant's data, from the [add-ons](add-ons.md).
- The board's own password, and Arduino's images.

Deleting files isn't a secure erase either.

## In the code

- [`would remove` in `reset-chip.sh`](../reset-chip.sh#L41): the list.
- [`typed`](../reset-chip.sh#L57): the confirmation.
- [`HUB_CONTAINER`](../reset-chip.sh#L62): where removing starts.
- [`.housekeeper-installed-docker`](../reset-chip.sh#L74): the marker check.
- [`Wipe the Arduino again` in the manual](../manual/MANUAL.md#L778): the extra steps around the script.

## How sure this is

The steps were read in the code. The notes report a wipe on 2026-12-01, run with `--yes` after the owner asked
for it. The problem with 18.2 after a stopped wipe comes from reading only, and hasn't been tried.

## See also

- [Changing things safely](changing-things-safely.md)
