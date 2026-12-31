# The board

The board is an [Arduino](https://www.arduino.cc) UNO Q, a small arm64 computer that runs
[Debian](https://www.debian.org) Linux. It stays in the house, switched on, and everything housekeeper installs
runs on it.

## How it fits in

A Mac [reaches the board](reaching-the-board.md) over a USB cable during [the install](the-install.md).
Afterwards the board works alone on the home's Wi-Fi. [Home Assistant](home-assistant.md) and
[the hub](the-hub.md) run on it as containers: packaged programs started by [Docker](https://www.docker.com).

## The limits that shape the work

**Storage.** There are two models, 2 GB and 4 GB, and the number is memory, not storage. The 4 GB model has
32 GB of storage, split into a small system partition (9.8 GB, about 3 GB free as shipped) and a larger one at
`/home/arduino` (about 17 GB free). Docker starts on the small one, and Home Assistant alone unpacks to 2.38 GB.
That is why [Docker's storage is moved](moving-dockers-storage.md) first. The 2 GB model is laid out
differently and hasn't been tried. The storage also wears with every write, so
[logs and history are kept small](keeping-things-small.md).

**Memory.** The 4 GB board has 3.6 GB to use, less what its own system takes. Home Assistant fits. The larger
[add-ons](add-ons.md) may not. Whether [the phone](the-phone.md) could is an open question.

**Power.** The USB cable may be the board's only power. Pulling it to fix a dropped connection can therefore be
a power cut to a running house, so Claude has to say so and get a yes first.

**Its own password.** Administrator commands (`sudo`) need the board's login password. On a new board it starts
out expired, so the first use asks for a new one. That prompt is easily mistaken for the Wi-Fi password.

## How the 4 GB model is recognised

One check has three parts, and all have to hold:

1. The board's model name contains "Imola", so it is a UNO Q.
2. It has more than about 3 GB of memory, so it isn't the 2 GB model.
3. `/home/arduino` is its own partition, so there is somewhere bigger to move to.

## In the code

- [`is_uno_q_4gb` in `setup-chip.sh`](../setup-chip.sh#L68): the check above.
- [`docker_cmd` in `lib/common.sh`](../lib/common.sh#L44): finds out whether Docker works without a password.
- [`The 4 GB UNO Q` in `CLAUDE.md`](../CLAUDE.md#L76): the storage figures.

## How sure this is

The figures come from the repository's notes about one 4 GB board. The check was read in the code. Nobody has
reported running a house on the board for days, or with many devices: see
[what has been tried](what-has-been-tried.md).

## See also

- [The wipe](the-wipe.md), which isn't a factory reset
- [SSH over Wi-Fi](ssh-over-wifi.md), for when USB drops
