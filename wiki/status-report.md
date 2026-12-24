# The status report

Running `./setup-chip.sh` with no arguments prints what is done and what comes next. It changes nothing. Every
session starts and ends with it.

## Why it exists

1. [The install](the-install.md) takes a while, and the person may stop and return days later.
2. Neither Claude nor the person can be relied on to remember exactly where they were.
3. The board itself shows what has been done.
4. So the report asks the board each time and saves no progress of its own. The instructions say to believe it
   over anything said earlier.

## What it looks at

| Line | How it is decided |
|---|---|
| `adb` and the plugins | whether the Mac has them |
| Online | one ping from the board, as in [Reaching the board](reaching-the-board.md) |
| [Docker](https://www.docker.com) and its storage | whether it works without a password, and [where it keeps its files](moving-dockers-storage.md) |
| [Home Assistant](home-assistant.md) | whether a container of that name is running |
| An account | Home Assistant's own first-setup address |
| Sunrise and Console | whether their files are there |
| [The hub](the-hub.md) | whether its container is running |

Each "no" comes with the command that would fix it.

## What it can't tell

- That [Sunrise or Console](adding-integrations.md) is *loaded*. It sees only files.
- That the house is [claimed](claiming-a-house.md). It prints the command for the hub's log instead. That log can
  contain the claim code, which the manual's version of the command hides.
- Whether [SSH](ssh-over-wifi.md) is on, or the [network settings](network-settings.md) are confirmed.

## In the code

- [`stage_status` in `setup-chip.sh`](../setup-chip.sh#L217)
- [`account_exists`](../setup-chip.sh#L206): answers yes, no or nothing.
- [`Start here, every time` in `CLAUDE.md`](../CLAUDE.md#L19)

## How sure this is

Read in the code. The notes describe it giving the right answer on a real board just after the
[Wi-Fi stage](joining-wifi.md) had wrongly reported a failure.

## See also

- [Changing things safely](changing-things-safely.md)
