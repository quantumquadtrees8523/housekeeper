# Reaching the board

The scripts on the Mac work by sending commands to [the board](the-board.md) over a USB cable. The tool is
[`adb`](https://developer.android.com/tools/adb), made for Android phones, which the board also answers to. A few
shared helpers wrap it, so that commands go to the right board and dry runs change nothing.

## Picking the right board

[The wipe](the-wipe.md) erases a house, so sending a command to the wrong board could be a disaster. The rule is
to never guess:

1. If the person named a serial in `ANDROID_SERIAL`, that board has to be plugged in.
2. Otherwise, exactly one device has to be plugged in.
3. With none or several, the script stops and says what to do.

## Reading and changing are separate

There are two helpers for running a command. `board` is for reading and always runs. `board_do` is for changes,
and in a dry run it prints the command instead. That split is what lets `DRY_RUN=1` describe the real board
without touching it, as [Changing things safely](changing-things-safely.md) explains. It is a convention: `board`
would run a change if it were given one, and the stages that use it that way check for a dry run themselves.

## Is it online, and where?

- **Online** means the board gets a reply when it pings a public address. A network that blocks ping would look
  offline. It is also checked only once, which matters just after [joining Wi-Fi](joining-wifi.md).
- **The address** is the one the board uses to reach the internet. The first address listed could belong to
  [Docker](https://www.docker.com)'s internal network, where nobody could open the page.

## When USB drops

`adb` sometimes reports the board as offline while the house runs on normally. The notes describe two cases.
Restarting `adb` fixed neither. Replugging the cable fixed one briefly, and moving to another port on the Mac
helped in the other. The cable may be the board's only power, so replugging needs a yes first.
[SSH over Wi-Fi](ssh-over-wifi.md) exists as a second way in.

## In the code

- [`pick_board` in `lib/common.sh`](../lib/common.sh#L17)
- [`board()`](../lib/common.sh#L35) and [`board_do()`](../lib/common.sh#L38)
- [`board_online()`](../lib/common.sh#L51) and [`board_ip()`](../lib/common.sh#L53)

The manual's [setup helper](setup-helper.md) picks the board with its own copy of the rule and reads
`BOARD_SERIAL` instead of `ANDROID_SERIAL`.

## How sure this is

The helpers were read in the code, and the notes report them in use on a real board. The cause of the USB drops
isn't known.

## See also

- [The status report](status-report.md)
