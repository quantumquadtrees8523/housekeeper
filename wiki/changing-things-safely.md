# Changing things safely

The scripts change a computer that may be running somebody's home. They share a set of habits, so that a mistake,
a repeat run or a pulled cable does as little harm as possible.

## The habits

**Check first, then change.** A script makes all its checks before its first change, so a stop at that point
leaves the board untouched. Its message says "Nothing was changed".

**Refuse what it doesn't recognise.** [Moving Docker's storage](moving-dockers-storage.md) runs only on the exact
layout it was written for. [SSH](ssh-over-wifi.md) stops if someone else has set it up. No script
[guesses between two boards](reaching-the-board.md).

**Safe to run again.** Most stages look at what is there and do only what is missing. This is also how an
interrupted [install](the-install.md) resumes. There are two exceptions, both found by reading: `ssh` run twice
[locks its own key out](ssh-over-wifi.md), and `base` replaces the board's
[compose file](starting-configuration.md) each time.

**Undo on failure.** The two scripts that run as root on the board set a trap: code that runs however the script
ends. If it didn't finish, the trap puts the old state back. Losing the cable counts as an ending, so it is
covered too.

**Copy, don't move.** Docker's old storage stays, and configuration files are copied before they are edited.
Deleting is a separate decision for the person.

**Remember what was ours.** A marker file records that housekeeper installed
[Docker](https://www.docker.com). [The wipe](the-wipe.md) removes Docker only if it is there.

## Dry runs

`DRY_RUN=1` prints commands that would change the board instead of running them. Reading still happens, so the
board has to be plugged in. Not every stage takes part: `mac` changes the Mac anyway, and `wifi` still joins,
because its join command doesn't go through the helper that checks.

## When it stops

Every stop prints one line beginning `STOP:` in plain words, usually with the command to run next. The scripts
also stop at the first command that fails, so an unexpected error doesn't lead to more changes.

## In the code

- [`die()` in `lib/common.sh`](../lib/common.sh#L10): how a script stops.
- [`DRY_RUN`](../lib/common.sh#L14) and [`board_do()`](../lib/common.sh#L38): the dry run.
- [`trap finish EXIT` in `lib/board-move-docker.sh`](../lib/board-move-docker.sh#L59) and
  [the same `trap` in `lib/board-ssh.sh`](../lib/board-ssh.sh#L57): undoing.
- [`.housekeeper-installed-docker` in `setup-chip.sh`](../setup-chip.sh#L163): the marker.

## How sure this is

Read in the code. The undo steps for Docker's storage were tested only with stand-ins, never on real data. See
[what has been tried](what-has-been-tried.md).

## See also

- [The status report](status-report.md)
- [Claude and the person](claude-and-the-person.md)
