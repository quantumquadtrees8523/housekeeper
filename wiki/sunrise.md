# Sunrise

[Sunrise](https://github.com/quantumquadtrees8523/sunrise) gives AI agents what they need to look after a house:
tools to act with, skills that say how, and a memory of the home. It runs at home, inside
[Home Assistant](home-assistant.md).

## How it fits in

Sunrise has two halves, which are installed separately:

- **An integration in Home Assistant** holds the tools, skills and memory. There are several ways of
  [adding it](adding-integrations.md).
- **Plugins for [Claude Code](https://claude.com/claude-code)** on the Mac tell
  [Claude](claude-and-the-person.md) how to install and use it. One of them, `connect-to-box`, sets up Claude's
  way into the board.

Agents reach it through the [Model Context Protocol](https://modelcontextprotocol.io) (MCP), a common way for AI
agents to call tools. Home Assistant's own
[MCP Server integration](https://www.home-assistant.io/integrations/mcp_server/) provides that, which is why it
is always added alongside Sunrise. [Console](console.md) is the chat and screens people use on top.

## What housekeeper uses it for

- **Finding devices.** Its `discovered` tool searches the home and adds what the person approves.
- **Knowing the house.** `house_map` and `audit` describe what is there and what lacks a name or a room.
- **The welcome.** This skill walks through the home with its owner. It is the last step of
  [learning the house](learning-the-house.md).
- **A record of changes.** `changes` lists what was done, and the notes say each can be undone.

Sunrise also has tools that switch and rename things. During setup the
[setup helper](setup-helper.md) allows only a list of tools that can't.

## In the code

Sunrise's own code is in its repository. Here there is only what installs and calls it:

- [`SUNRISE_REPO` in `versions.env`](../versions.env#L31): where the plugins come from.
- [`SAFE_TOOLS` in `manual/tools/ha.py`](../manual/tools/ha.py#L30): the tools setup may call.
- [`Install Sunrise` in the manual](../manual/MANUAL.md#L360): copying in one exact version.

## How sure this is

This page rests on this repository's notes and scripts. Sunrise's repository wasn't opened. The notes report
version 0.7.1 added on a real board, and later an unmerged version with a better device search. Whether that fix
has been merged since wasn't checked. The welcome hasn't been run on a board.

## See also

- [Console](console.md)
- [What has been tried](what-has-been-tried.md)
