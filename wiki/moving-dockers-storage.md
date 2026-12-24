# Moving Docker's storage

On the 4 GB [board](the-board.md), [Docker](https://www.docker.com) keeps its downloads on a partition too small
for the job. This step moves them to the large one before [Home Assistant](home-assistant.md) is downloaded.

## Why it comes first

1. The board's storage is split. The system partition has about 3 GB free, and the one at `/home/arduino` has
   about 17 GB.
2. Docker starts out in `/var/lib/docker`, on the small one.
3. Home Assistant is a 660 MB download that unpacks to 2.38 GB. That leaves almost nothing for the system,
   updates or [the hub](the-hub.md).
4. Deleting Arduino's own images would make room, but they aren't housekeeper's to delete.
5. So the storage moves, and it moves before the big download, while there is little to copy.

## How it works

The Mac copies one script to a private folder on the board, and the person starts it by typing the board's
password. The folder is private because this script runs as root, and files sent by `adb` can be changed by any
user on the board.

1. **Check everything first.** It stops if containers are running, if the layout isn't the expected one, or if
   less than 4 GB would be left afterwards.
2. **Stop Docker**, and Arduino's own service that can start containers.
3. **Copy, never move.** The original stays where it is. Special file attributes have to survive, because
   Docker's [layered storage](https://docs.docker.com/engine/storage/drivers/overlayfs-driver/) keeps records in
   them.
4. **Point Docker at the copy**, keeping its other settings.
5. **Make Docker wait for the partition at startup.** Otherwise it could start first and create an empty store
   underneath.
6. **Prove it.** The images have to match, and a container has to be creatable from each.

If any step fails, or the cable comes out, it [puts the old settings back](changing-things-safely.md) and
restarts Docker on the original.

## Afterwards

The board needs a restart, and then another check, because step 5 only shows its worth at startup. The old copy
stays until someone decides to delete it. [The wipe](the-wipe.md) doesn't undo the move.

## In the code

- [`stage_storage` in `setup-chip.sh`](../setup-chip.sh#L72): the Mac's side.
- [`SPARE_KB` in `lib/board-move-docker.sh`](../lib/board-move-docker.sh#L18): the space that has to be left.
- [`finish()`](../lib/board-move-docker.sh#L40): putting things back.
- [`cp -dR`](../lib/board-move-docker.sh#L72): the copy.
- [`RequiresMountsFor`](../lib/board-move-docker.sh#L96): waiting for the partition.

## How sure this is

The notes report one move on a real board, on 2026-11-29, checked after a restart. Putting things back was only
tested with stand-ins.

One mismatch: `CLAUDE.md` and the manual say a new board asks for a *new* password at first use, and that the
person should set it. The script's own message says to press Ctrl+C if that happens.

## See also

- [Versions and names](versions-and-names.md): the new location is written in two files
- [What has been tried](what-has-been-tried.md)
