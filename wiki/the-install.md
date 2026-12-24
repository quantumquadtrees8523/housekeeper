# The install

The install takes a blank [board](the-board.md) to a working house. It is a conversation between a person and
[Claude Code](https://claude.com/claude-code): scripts handle the repeatable parts, and
[Claude and the person](claude-and-the-person.md) share the rest.

## The order, and why it is that way

Each step needs something from an earlier one.

1. **The Mac.** `setup-chip.sh mac` installs [`adb`](https://developer.android.com/tools/adb), the tool that
   talks to the board over USB, and the Claude Code plugins. Without `adb` there is no way to
   [reach the board](reaching-the-board.md).
2. **[Wi-Fi](joining-wifi.md).** Everything after this is downloaded by the board itself.
3. **[Docker's storage](moving-dockers-storage.md)**, on the 4 GB board only. The download that comes next is
   too tight a fit where [Docker](https://www.docker.com) starts out.
4. **The base.** `setup-chip.sh base` copies the [starting configuration](starting-configuration.md) over and
   starts [Home Assistant](home-assistant.md).
5. **The account.** The person creates it in a browser. The token Home Assistant's other pieces need can't
   exist before it.
6. **[Network settings](network-settings.md).** They have to be in Home Assistant's own storage before the old
   block is removed, and the hub depends on them.
7. **[Sunrise and Console](adding-integrations.md)**, which are added to a running Home Assistant.
8. **[The hub](the-hub.md)**, which needs a token from the account.
9. **[The claim](claiming-a-house.md)**, only if the board is staying with this person. A board being prepared
   for someone else stops here, unclaimed.
10. **The welcome**, where Sunrise [learns the house](learning-the-house.md) with its owner.

[SSH](ssh-over-wifi.md) can be added once the board is online. It is optional.

A session can stop anywhere and resume later. The [status report](status-report.md) works out from the board
what is done, so nobody has to remember.

## Two written routes

The same install is written down twice, and the two differ in places.

| | `CLAUDE.md` | `manual/MANUAL.md` |
|---|---|---|
| Starts when | the person says "set up my box" | the person pastes the manual's opening message |
| Sunrise and Console | mainly Home Assistant's Marketplace | copied in as files, one exact version |
| Network settings | checks the stored settings | confirms them through the [setup helper](setup-helper.md) |
| The hub | downloads its image | builds it on the board |
| Devices | left to the welcome | finds and adds the simple ones first |

The manual is the later one. Its opening message says to follow the manual where the two differ, and that
message is also where Claude's permission comes from: the manual says it gives none by itself.

## In the code

- [`stage_mac` in `setup-chip.sh`](../setup-chip.sh#L18), then
  [`stage_base`](../setup-chip.sh#L152): the first and largest stages.
- [`case` at the end of `setup-chip.sh`](../setup-chip.sh#L248): the full list of stages.
- [`The order` in `CLAUDE.md`](../CLAUDE.md#L24): the first route.
- [`How to start` in the manual](../manual/MANUAL.md#L17): the second route and its opening message.

## How sure this is

The order and the differences were read from the files. Most steps have run on one real board, but not all as
one unbroken run: the welcome and the claim haven't been. See [what has been tried](what-has-been-tried.md).

## See also

- [The wipe](the-wipe.md), roughly the install in reverse.
- [Versions and names](versions-and-names.md)
