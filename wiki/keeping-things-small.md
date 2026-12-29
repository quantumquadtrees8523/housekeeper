# Keeping things small

Anything that keeps arriving, such as a log or a sensor's readings, will fill a small computer if nobody stops it.
So what housekeeper puts on [the board](the-board.md) is meant to have a limit on how much it keeps, set before it
is installed.

## Why it matters here

1. The board stays switched on for good, and a house never stops producing readings and log lines.
2. Its storage is small. Something without a limit fills it sooner or later, however slowly it grows.
3. According to the notes, the storage is also soldered on and wears a little with every write. It can't be swapped
   when it is worn.
4. So there are two things to hold down: how much is kept, and how often it is written.

## What has a limit

**Home Assistant's log.** [Docker](https://www.docker.com) saves what a container prints, and
[its usual way of doing so](https://docs.docker.com/engine/logging/drivers/json-file/) has no size limit unless one
is set. [Home Assistant](home-assistant.md)'s container is told to keep three files of 10 MB. When they are full,
the oldest is dropped, so the log stays at about 30 MB.

**The house's history.** Home Assistant's [recorder](https://www.home-assistant.io/integrations/recorder/) saves
what each device did in a database. The [starting configuration](starting-configuration.md) sets three things:

| Setting | Effect |
|---|---|
| `purge_keep_days: 10` | details older than ten days are deleted |
| `commit_interval: 30` | changes are saved together every 30 seconds, so there are fewer writes |
| `exclude` | sensors whose name ends in `_movement_score` aren't saved at all |

The last one is for Wi-Fi motion sensors, whose score changes several times a second. According to the file's own
comment, [Sunrise](sunrise.md) reads the score as it arrives, so nothing needs the old values.

## What doesn't

- **The history has no size limit.** Ten days of a busy house take more room than ten days of a quiet one.
- **[The hub](the-hub.md) and the [add-ons](add-ons.md)** are started by the manual without a log limit. The
  script inside the hub's own image wasn't read.
- **A house that was already set up.** Its `configuration.yaml` is never overwritten, so the history settings have
  to be added by hand. The log limit belongs to the container and is fixed when that is created. Running `base`
  again copies the new compose file but leaves a running container alone, so the limit doesn't apply until the
  container is made again.

## In the code

- [`logging:` in `box/compose.yml`](../box/compose.yml#L14): the log limit.
- [`--log-opt` in `setup-chip.sh`](../setup-chip.sh#L227): the same limit, for a board without Docker Compose.
- [`recorder:` in `configuration.yaml`](../box/homeassistant/configuration.yaml#L10): the history settings.
- [`context/small-box.md`](../context/small-box.md): the rule for new work, and where the full version is kept.

## How sure this is

The limits were read in the files. The repository has no note of them running on a board, or of how large the
history gets in ten days. What happens to a house that was already set up follows from reading `base`.

The [build context](build-context.md) goes further than the code here. It also says that what doesn't fit goes to
the cloud if the household agreed, and that this isn't built.

## See also

- [Moving Docker's storage](moving-dockers-storage.md): the other answer to a small disk
- [Versions and names](versions-and-names.md): why the log limit is written twice
