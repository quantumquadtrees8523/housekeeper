# Console

[Console](https://github.com/quantumquadtrees8523/console-integration) is the part of the system people see: the
agent they chat with, the screens for the house, and the settings. It has a part in the house and a
[site](https://console-home.fly.dev) on the internet.

## How it fits in

| Part | Where it runs | What it does |
|---|---|---|
| The integration | inside [Home Assistant](home-assistant.md) | chat, screens and settings |
| [The hub](the-hub.md) | on [the board](the-board.md), in its own container | connects the house to the site |
| The site, or relay | on the internet | where people sign in and reach their house |
| The plugin | in [Claude Code](https://claude.com/claude-code), on the Mac | skills that install, connect and welcome |

[Sunrise](sunrise.md) provides the tools and memory, and Console is the way people use them. The integration
works at home without the hub. The hub and [a claim](claiming-a-house.md) are what make the house reachable from
away.

Some devices can only be reached through their maker's app. [The phone](the-phone.md) lets Console's agent
use those too. Console's side of it is released (0.44.0), but no house has used a phone yet. It comes last: the agent looks things up with a
web search, gets things done on a website in a rented browser, and keeps the phone mostly for smart-home apps.

## What changes when it is added

Adding Console has two effects a person should hear about first:

- Its dashboard becomes Home Assistant's default page.
- Its updates switch starts **on**. Once the house is claimed, this lets Console's operator update the house.

So the manual keeps copying and switching on apart: Console's files go in with Sunrise's to share one restart, and
Console is added later, after the person has been told. [Adding the integrations](adding-integrations.md) covers the ways in.

## In the code

Console's code is in other repositories. What refers to it here:

- [`CONSOLE_REPO` in `versions.env`](../versions.env#L32) and
  [`RELAY_URL`](../versions.env#L37): its plugin source and its site.
- [`Switch Console on` in the manual](../manual/MANUAL.md#L554): the warning and the step.
- [`claude mcp remove console` in `reset-chip.sh`](../reset-chip.sh#L85): `--mac` removes the Mac's connection to
  the house.

## How sure this is

Taken from this repository's notes: version 0.19.0 was added on a real board and loaded. Using a house through
the site hasn't been tried. The notes also say that version renamed one of its switches, so names may have moved
since.

## See also

- [The wipe](the-wipe.md)
- [Versions and names](versions-and-names.md)
