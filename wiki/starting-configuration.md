# The starting configuration

The starting configuration is the small set of files a new board begins with. It lives in `box/` and is copied to
[the board](the-board.md) by the `base` stage of [the install](the-install.md).

## What is in it

- **A compose file**, which describes the [Home Assistant](home-assistant.md) container for
  [Docker Compose](https://docs.docker.com/compose/), with a limit on the size of its log.
- **`configuration.yaml`**, which turns on Home Assistant's defaults, [limits the history](keeping-things-small.md)
  it keeps, and holds the [network settings](network-settings.md) the hub needs.
- **Empty files** for automations, scripts and scenes, so there is somewhere to save them.

It was moved here from the first house and cut down until [nothing in it names a house](house-neutral.md).
Location, time zone and units aren't in it: Home Assistant asks for them when the person makes their account.

## Who owns it afterwards

1. Once Home Assistant is running, it and the household write to these files.
2. Copying the originals over again would erase their changes.
3. So a file in the `homeassistant` folder is copied only if the board doesn't have one of that name.
4. It follows that a later improvement to `configuration.yaml` here reaches new boards only. On a board that is
   already set up, someone has to add it by hand.

**The compose file is different.** `base` replaces it on every run. `CLAUDE.md` says a file already on the board
is never overwritten, so the two disagree here. A household that edited `compose.yml` on the board would lose the
edit the next time `base` ran.

## How the copy is made

The files first go into a private folder on the board, and are then sorted into place. Files sent by `adb` can be
changed by any user on the board, and these decide what a privileged container runs. So the last step takes that
permission away.

## In the code

- [`services` in `box/compose.yml`](../box/compose.yml#L4)
- [`default_config` in `configuration.yaml`](../box/homeassistant/configuration.yaml#L5), then
  [`recorder:`](../box/homeassistant/configuration.yaml#L10) and
  [`http:`](../box/homeassistant/configuration.yaml#L24)
- [`.incoming` in `setup-chip.sh`](../setup-chip.sh#L213): replaces the compose file, adds only missing others.
- [`chmod go-w`](../setup-chip.sh#L215): takes the permission away.

## How sure this is

Read in the code. `base` has run on a real board from blank, according to the manual. That was before
the log and history limits were added, and nothing says those have run on one. The effect on an edited compose file
follows from reading the copy command.

## See also

- [Versions and names](versions-and-names.md): the compose file gets its version from there
- [Changing things safely](changing-things-safely.md)
