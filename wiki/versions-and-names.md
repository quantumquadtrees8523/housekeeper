# Versions and names

`versions.env` is the one file meant to hold what gets installed and what it is called: versions, container
names, folders and plugin sources. The scripts that install and [wipe](the-wipe.md) both read it, so they agree.

## How it works

`setup-chip.sh` and `reset-chip.sh` both load `lib/common.sh`, which loads `versions.env`. A wipe can then look for exactly the
container names an install used. Changing the [Home Assistant](home-assistant.md) version there affects new
boards only: a house that is already running is left alone.

## Where a value is repeated

Some values can't be read from that file where they are used, or simply weren't. Change these together:

| Value | Also written in |
|---|---|
| [Docker's new location](moving-dockers-storage.md) | `lib/board-move-docker.sh`, which runs on the board without `versions.env` |
| How the Home Assistant container runs | `box/compose.yml`, and the longer form in `setup-chip.sh` |
| Port 8123 | `box/compose.yml`, the hub's token script and the [setup helper](setup-helper.md) |
| The container name `homeassistant` | the setup helper, and commands in the manual |

Others have come apart, or were never there:

- [Music Assistant](add-ons.md) is `latest` here and a numbered version in the manual, so the wipe wouldn't remove
  the image the manual installs.
- [The hub](the-hub.md) is named here as a downloaded image. The manual builds one with a different name.
- The versions of [Sunrise and Console](adding-integrations.md) are in the manual only.
- The address of [Console](console.md)'s site is here, but no script in this repository reads it.

## In the code

- [`HA_VERSION` in `versions.env`](../versions.env#L4)
- [`versions.env` loaded in `lib/common.sh`](../lib/common.sh#L6)
- [`NEW` in `lib/board-move-docker.sh`](../lib/board-move-docker.sh#L11)
- [`HA_VERSION` in `box/compose.yml`](../box/compose.yml#L6): given to the board when it starts.

## How sure this is

Found by reading and comparing the files. The effects on a wipe follow from the names and weren't tried.

## See also

- [The starting configuration](starting-configuration.md)
