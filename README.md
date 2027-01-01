# housekeeper

Puts a Console house on an [Arduino UNO Q](https://www.arduino.cc), from a Mac, over the USB cable. And
takes it off again.

You clone this folder, open [Claude Code](https://claude.com/claude-code) in it, and say **"set up my
box"**. Claude reads `CLAUDE.md` and does the install with you. The two scripts are the parts that should
happen the same way every time; Claude runs them and does the rest in conversation.

```
git clone <this repository> housekeeper
cd housekeeper
claude
> set up my box
```

## What goes on the board

| Piece | What it is | Where it comes from |
|---|---|---|
| Home Assistant | Runs the devices. A container, started from `box/compose.yml` with the starting config in `box/homeassistant/`. | [home-assistant.io](https://www.home-assistant.io) |
| **Sunrise** | The skillset: tools, skills and memory for any agent, all at home. | [quantumquadtrees8523/sunrise](https://github.com/quantumquadtrees8523/sunrise) |
| **Console** | The harness: the agent in the chat, the Home screens, settings, and the hub that links the house to Console's site. | [quantumquadtrees8523/console-integration](https://github.com/quantumquadtrees8523/console-integration) |

**Makaan** ([quantumquadtrees8523/Makaan](https://github.com/quantumquadtrees8523/Makaan), private) is the
first house: Surya's own, and where all of this was worked out. It stays as it is. The Home Assistant
setup a new board needs was moved from there into `box/` here, cut down so nothing in it names a house.
Nothing from Makaan is cloned or installed on a board.

The versions and names are in `versions.env`.

## Using the house from Claude

`claude-plugins/console-home` is a small Claude plugin for a house that's already set up and claimed. It
holds the address of Console's relay and one short page of instructions, and nothing else: the skills and
the memory stay on the box. This repository is its marketplace (`.claude-plugin/marketplace.json`).

Its [README](claude-plugins/console-home/README.md) says how to add it. It's separate from the builder's
plugins that `./setup-chip.sh mac` installs, and it can't set up a board.

## The two scripts

They are each other's inverse, except for `storage` and `ssh`.

| | `setup-chip.sh` | `reset-chip.sh` |
|---|---|---|
| With no arguments | Says what's done and what's next. Changes nothing. | Lists what it would remove, asks, removes it. |
| This Mac | `mac`: adb, and the Claude Code plugins | `--mac`: takes the plugins off |
| Wi-Fi | `wifi "NAME"`: joins the board to your network | forgets the saved networks (`--keep-wifi` to keep them) |
| Storage (4 GB UNO Q only) | `storage`: moves Docker's storage to the big partition, before `base` | doesn't undo this |
| SSH (optional) | `ssh`: turns on key-only SSH over Wi-Fi; `ssh-off`: turns it off | doesn't undo this: run `ssh-off` first |
| The board | `base`: Docker if it's missing, then `box/` copied over and Home Assistant started from it | removes the containers, the hub's identity, Home Assistant's whole folder, the images, and Docker if housekeeper installed it |

- Every setup stage can be run again; one that's done says so.
- `wifi` asks for the password on the board's own prompt. A person runs it in their own terminal; the
  script never sees the password, and neither does Claude.
- `ssh`, when it's already on, leaves the board alone and prints how to connect. If it fails, it takes this
  Mac's key off the board only if that run added it and SSH didn't come on.
- `storage` asks for the board's own password in the same way. It copies Docker's storage and leaves the old
  copy in `/var/lib/docker`. It refuses any board but the 4 GB UNO Q. The steps are in `CLAUDE.md`.
- `reset-chip.sh` erases a house and **cannot be undone**. It asks you to type the board's serial first.
- `DRY_RUN=1` in front of either prints what would run on the board without running it.
- `reset-chip.sh --factory` tells you how to reflash the board's whole system with Arduino's own tool.
  That goes further than housekeeper: it replaces everything on the board.

After `base`, the rest is Claude's, with skills from the two plugins: your Home Assistant account (you
make it), Sunrise, Console, the hub and its claim on [Console's site](https://console-home.fly.dev), and
the welcome.

## Build context

`context/` holds short notes on how things look: the repository, its code style, the board, the software on
it, and where sessions run. Every new Claude Code session in this folder loads them through `CLAUDE.md` and
builds in the form they imply, so editing them changes the shape of the next build. Build work keeps them up
to date. `context/README.md` says how.

## The wiki

[`wiki/`](wiki/README.md) is a small Wikipedia of the system, for people and agents alike: one article for each
concept, linked to each other and down to the code. The `wiki` skill (`.claude/skills/wiki/`) writes it.

It's kept up to date once a day by a scheduled Claude task, and by a hook in `.claude/settings.json`. The hook
runs in the background when a Claude Code session finishes a turn and the main branch has changed since the wiki
was last checked. Updates merge themselves, and only touch `wiki/`. The hook needs a GitHub account that can push
here, so it does nothing in anyone else's clone.

## Tried on a real board

On one 4 GB UNO Q (Debian 13): adb from a Mac, Docker without a password (it was already there), and the
storage move, checked again after a restart. Then Home Assistant 2026.11.3 downloaded (2.38 GB unpacked),
started, and answered. The board's user is allowed to join Wi-Fi without `sudo`.

The hub (0.10.0, arm64) was installed from its image and connected to Console's relay, unclaimed. On
2026-11-30 the download needed a GitHub sign-in on the board (a classic token with only `read:packages`).
`lib/board-hub-token.sh` saved its Home Assistant token.

## Not tried on a real board yet

- `ssh-off` on a real board, SSH after a restart, and SSH from outside a home network. (`ssh` was run
  once; its key sign-in and refusals were checked over Wi-Fi.) Running `ssh` again, and what it does when it
  fails, were tested only with a stand-in for `adb`, not on a board.
- Moving Docker's storage back, or on any other board.
- The move's undo steps, on real Docker data (they were tested with stand-ins on the board).
- Home Assistant running for days, or with a house's devices, on 4 GB of memory.
- Claiming the hub, and using the house through Console's site.
