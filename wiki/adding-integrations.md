# Adding the integrations

[Sunrise](sunrise.md) and [Console](console.md) are integrations: extensions that
[Home Assistant](home-assistant.md) loads. There is more than one way to put them on a board, and the
instructions in this repository don't all choose the same one.

## The ways in

| Way | What it is | Used by |
|---|---|---|
| Marketplace | Home Assistant's built-in store, from 2026.11 | `CLAUDE.md` |
| [HACS](https://hacs.xyz) | a community store for older versions | the Console skill, as the notes describe it |
| Copying files | one exact version put into `custom_components` | the manual |

**Why the manual copies files.** The Marketplace installs the newest *release* and needs the owner's clicks and a
[GitHub](https://github.com) sign-in. When the manual was written, finding devices worked well only with a
version of Sunrise that hadn't been released. Copying allows that exact version. The cost is that the Marketplace
won't update it later.

## Installed is not the same as switched on

1. The files have to be in Home Assistant's `custom_components` folder.
2. Home Assistant has to restart to notice them.
3. The integration has to be *added*, which creates an entry that then reads `loaded`.

The [status report](status-report.md) looks only at the first of these. An integration it calls "installed" may
not be running. The [setup helper](setup-helper.md) lists entries and shows whether each one loaded.

The manual copies both integrations before a single restart, adds Sunrise and Home Assistant's
[MCP Server](https://www.home-assistant.io/integrations/mcp_server/) straight away, and adds Console last,
because that changes what people see.

## In the code

- [`Install Sunrise, and copy Console in` in the manual](../manual/MANUAL.md#L360)
- [`Marketplace` in `CLAUDE.md`](../CLAUDE.md#L52)
- [`custom_components` in the status report](../setup-chip.sh#L243)
- [`mcp_server` in `manual/tools/ha.py`](../manual/tools/ha.py#L199): the only three it will add.

## How sure this is

The manual reports copying both in and seeing all three entries load on a real board. `CLAUDE.md` also reports
Sunrise and Console added on one. The Console skill's steps weren't read, because they are in another repository.
Which way is best now depends on whether Sunrise's fix has been released, and that wasn't checked.

## See also

- [Learning the house](learning-the-house.md), which needs the right version of Sunrise
- [Versions and names](versions-and-names.md)
