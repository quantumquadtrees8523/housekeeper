# Home Assistant

[Home Assistant](https://www.home-assistant.io) is the open-source program that runs the house's devices: lights,
speakers, sensors and routines. Everything else housekeeper installs plugs into it or talks to it.

## How it fits in

It runs on [the board](the-board.md) as a [Docker](https://www.docker.com) container.
[Sunrise](sunrise.md) and [Console](console.md) are integrations, meaning extensions loaded inside it.
[The hub](the-hub.md) is a separate container that calls it from the same board.

Its settings live in a folder on the board, `~/housekeeper/homeassistant`, which the container sees as `/config`.
housekeeper fills that folder once with a [starting configuration](starting-configuration.md). From then on it
belongs to the household.

## How it works

**Why it has so much access.** The container uses the board's own network and runs privileged, with broad access
to the hardware.

1. Home Assistant finds many devices by listening on the home network.
2. A container normally gets a private network of its own, where it wouldn't hear them.
3. So it shares the board's network. This also lets the hub reach it at `127.0.0.1`, the board's address for
   itself.
4. The cost is that whoever controls this container has great power over the board. That is why the scripts stop
   other users on the board from changing its files.

**How it is started.** The `base` stage uses [Docker Compose](https://docs.docker.com/compose/), which starts
containers from a description file, if the board has it. If not, it runs the same service as one long
`docker run` command. The two have to be kept in step by hand, and the long form has no health check.

Both forms [limit the container's log](keeping-things-small.md) to three files of 10 MB.

**How the script knows it is up.** It asks for a small public page, `manifest.json`, every five seconds, up to
60 times. If a container with the right name is already running, the stage leaves it alone. A new
[version number](versions-and-names.md) therefore doesn't reach a running house through `base`.

**The account.** The person creates it in a browser. The [status report](status-report.md) checks for one by
asking Home Assistant's own first-setup address, because its account file exists before anyone has signed up.
The manual waits for this before searching for devices: until setup is finished, Home Assistant can add some
devices without asking.

## In the code

- [`homeassistant` in `box/compose.yml`](../box/compose.yml#L5): the service.
- [`stage_base` in `setup-chip.sh`](../setup-chip.sh#L189): copying, starting and waiting.
- [`run -d` in the same stage](../setup-chip.sh#L227): the form without Compose.
- [`account_exists`](../setup-chip.sh#L243): the account check.

## How sure this is

Version 2026.11.3 was downloaded, started and answered on a real board, according to the notes. Running for days
or with many devices is untested.

One open question, from reading only: when Docker needs `sudo`, `base` puts the version in front of the `sudo`
command as an environment setting. `sudo` commonly drops those, and Compose refuses to start without the
version. Boards seen so far didn't need `sudo` for Docker.

## See also

- [Network settings](network-settings.md), including the restart about five minutes after first start
- [The setup helper](setup-helper.md)
- [Learning the house](learning-the-house.md)
