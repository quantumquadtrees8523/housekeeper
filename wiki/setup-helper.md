# The setup helper

The setup helper is a small command-line tool that lets Claude work with a new
[Home Assistant](home-assistant.md) without being able to switch a device. The manual's route through
[the install](the-install.md) uses it for almost everything after the account is made.

## Why it exists

1. Setting up a house takes a token with full control of it.
2. With that token, one wrong call could turn on lights or start music in somebody's home.
3. An instruction not to do so can be forgotten. A tool that lacks the command can't be misused by accident.
4. So the helper offers a short list of commands, and for [Sunrise](sunrise.md) a list of permitted tools. Any
   other is refused before it is called.

It can still change things: it adds integrations and devices, restarts Home Assistant and confirms the
[network settings](network-settings.md). It also still contains the command from the
[retired copy-another-house step](house-neutral.md), which can rename and move devices. Nothing in the manual uses
that, and the data it needs isn't in the repository.

## How the token stays hidden

1. The person stores it in the Mac's
   [Keychain](https://support.apple.com/guide/keychain-access/welcome/mac), the Mac's password store.
2. `ha.sh` on the Mac sends it to the board as the first line of input.
3. `ha.py` reads that line inside the Home Assistant container and keeps it in memory.

It never appears in a command, where other programs could see it. [Secrets](secrets.md) covers the wider rule. If
Home Assistant refuses the token, the helper stops and says not to retry in a loop.

## For test boards

`ha-test.sh` offers the same commands with a token kept on the board, so nobody has to be at the Mac. It is only
for a board nobody lives with, and it refuses the retired command.

## In the code

- [`SAFE_TOOLS` in `manual/tools/ha.py`](../manual/tools/ha.py#L30): the permitted tools.
- [`isn't on the list` in `ha.py`](../manual/tools/ha.py#L216): the refusal.
- [`main()`](../manual/tools/ha.py#L177): each command in turn.
- [`BOX_SECRET` in `ha.sh`](../manual/tools/ha.sh#L21): the token passing through.
- [`HA_TOKEN_FILE` in `ha-test.sh`](../manual/tools/ha-test.sh#L13): the test version.

## How sure this is

Read in the code. The manual says the test version was used on a real board, while reading an owner's own token
from the Keychain was only tried with a wrong one.

## See also

- [Learning the house](learning-the-house.md), its main use
- [Adding the integrations](adding-integrations.md)
