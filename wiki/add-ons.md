# Add-ons

Add-ons are optional extra containers that give the house speech and music. They run beside
[Home Assistant](home-assistant.md), and [the board](the-board.md) may not have the memory for them.

## What there is

| Add-on | What it does | Memory, measured on a PC |
|---|---|---|
| [Piper](https://github.com/rhasspy/piper) | turns text into speech | about 75 MB idle |
| [Whisper](https://github.com/openai/whisper) | turns speech into text | about 1.2 GB for the model named |
| [Music Assistant](https://www.music-assistant.io) | plays music on the home's speakers | about 1.1 GB |

Piper and Whisper connect to Home Assistant through its
[Wyoming Protocol integration](https://www.home-assistant.io/integrations/wyoming/). The person adds that in the
browser.

## How they are added

1. The board has 3.6 GB of memory, shared with its own system and Home Assistant.
2. The two larger add-ons would each take about a third of it.
3. So the manual adds one at a time and reads the free memory after each. If less than about 400 MB is
   available, the last one comes off again.

Two Music Assistants on one network can compete for the same speakers, so Claude asks before adding one.

## Who can reach them

1. Piper and Whisper take no password, so anyone who can reach their ports (the numbered doors a program
   listens on) can use them.
2. Home Assistant [shares the board's network](home-assistant.md), so it can reach them at `127.0.0.1`, the
   board's address for itself.
3. So the manual opens their ports at that address only, and the rest of the home network can't connect to them.
4. Music Assistant has to find speakers on the home network, so it shares the board's network and isn't closed
   off this way.

## Taking them off

[The wipe](the-wipe.md) knows only part of this. It removes the Music Assistant container, but not its data, and
it knows nothing about Piper or Whisper. It also looks for Music Assistant's image under the `latest` tag, while
the manual installs a numbered version, so that image would stay behind. The manual says to remove add-ons by
hand before wiping.

## In the code

- [`Add-ons` in the manual](../manual/MANUAL.md#L687): the commands.
- [`127.0.0.1:10200` in the manual](../manual/MANUAL.md#L706): Piper's port, open to the board only.
- [`MUSIC_CONTAINER` in `versions.env`](../versions.env#L27): the names the wipe uses. See
  [Versions and names](versions-and-names.md).

## How sure this is

None of these has ever run on the board. The manual says only that builds for its chip exist. Keeping the Piper
and Whisper ports to the board was written on 2027-01-01 and hasn't been run either. The mismatched image tag was found by reading the two files.

## See also

- [What has been tried](what-has-been-tried.md)
- [Keeping things small](keeping-things-small.md): the manual starts these without a limit on their logs
