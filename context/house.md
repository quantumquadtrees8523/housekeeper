# The software on the board

Last checked: 2026-12-24, from this repository's files and notes. The other repositories weren't opened. The hub
image's line: 2026-12-30, by asking the registry.

- **Home Assistant** runs the devices, as a container with host networking and broad access to the board.
  Its configuration is a folder on the board, and belongs to the household once it's there.
- **Sunrise** gives agents tools, skills and memory for the house. It's a Home Assistant integration plus
  Claude Code plugins, reached over Home Assistant's MCP server.
- **Console** is the part people see: the chat agent, the Home screens and settings. It's another
  integration, with its own plugin.
- **The hub** is a second container that dials out from the board to Console's site, so nothing needs to
  reach in from the internet. A house is linked to a person by claiming its hub on the site.

Sunrise and Console live in their own repositories, so a fix to how they behave probably belongs there.
This one is about getting them onto a board and off again. Makaan, the first house, is a separate private
repository and isn't part of an install.

Things that have shifted, or seem likely to:

- **How the integrations get installed.** The skills, `CLAUDE.md` and the manual don't all agree
  (Marketplace, HACS or copying files in), and it depends on the Home Assistant version.
- **Whether the hub's image is public.** It is now: on 2026-12-30 the registry served it with no sign-in, from
  a cloud session, not a board. It needed one before that, so the manual still builds the hub on the board.
- **Home Assistant's network settings.** Recent versions keep these in their own storage rather than in
  `configuration.yaml`, and the hub depends on the proxy part of them.
- **Claiming a hub and the welcome that follows** hadn't been run end to end on a board.

In the wiki: [Home Assistant](../wiki/home-assistant.md), [Sunrise](../wiki/sunrise.md),
[Console](../wiki/console.md), [the hub](../wiki/the-hub.md), [claiming a house](../wiki/claiming-a-house.md),
[network settings](../wiki/network-settings.md).
