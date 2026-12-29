# The hub

The hub is a small program on [the board](the-board.md) that links the house to [Console](console.md)'s site. It
is there so that someone can use their house from away without opening the home network to the internet.

## How it works

1. A home network normally blocks connections coming in from the internet.
2. Opening a way in would expose the house to everyone.
3. Connections going *out* are normally allowed. So the hub dials out to Console's site and keeps the line open.
4. Requests from the site come back down that line, and the hub passes them to
   [Home Assistant](home-assistant.md) at `127.0.0.1`, the board's address for itself.
5. Home Assistant then sees every request coming from the board. To know who is really asking, it has to trust
   the hub's word, and that takes the right [network settings](network-settings.md).

The hub needs two more things:

- **A token**, a long key that lets it act in Home Assistant. The person makes it, and a
  [script on the board](secrets.md) checks and saves it without showing it.
- **An identity**, kept in a Docker volume (storage that outlives the container). This is what
  [a claim](claiming-a-house.md) is tied to, so deleting the volume makes the board a new, unclaimed hub.

## What it is trusted with

It runs privileged and can see the board's processes, which amounts to root control of the board. Claude has to
say so and get a yes before installing it.

## Two ways to get it

| | Download the image | Build it on the board |
|---|---|---|
| Written in | `CLAUDE.md` | the manual, step 15 |
| Needs | a [GitHub](https://github.com) sign-in on the board, when last tried | the hub's source, copied from the Mac |
| Main drawback | [Docker](https://www.docker.com) keeps that GitHub token unencrypted | the hub can't update itself |

The published image was private when last tried. Making it public would remove the choice, but
[GitHub](https://github.com) can't undo that, and the image would have to be checked for secrets first. So it is
the owner's decision. A GitHub token must never be left on a board meant for someone else.

## In the code

The hub's own source is in another repository, `console-relay`. Here:

- [`HUB_IMAGE` in `versions.env`](../versions.env#L22): the image, container and volume names.
- [`ENV_FILE` in `lib/board-hub-token.sh`](../lib/board-hub-token.sh#L10): where the token goes.
- [`The hub and the claim` in the manual](../manual/MANUAL.md#L597): building and starting it.
- [`HUB_CONTAINER` in the status report](../setup-chip.sh#L282): reports whether it runs, not whether it is
  claimed.

## How sure this is

Both ways have connected to Console's site from a real board, unclaimed, according to the notes. The manual's
command lines were written afterwards and not replayed. Whether the image is still private wasn't checked for
this page.

## See also

- [The wipe](the-wipe.md), which misses a hub image built on the board
- [Keeping things small](keeping-things-small.md): the manual starts the hub without a limit on its log
