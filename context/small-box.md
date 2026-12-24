# The box is small

Last checked: 2026-12-24, by reading the starting files and Sunrise's and Console's code. Not on a board.

The strategy for keeping anything on the board, in every repository, is "The box is small" in
[PRINCIPLES.md](https://github.com/quantumquadtrees8523/console-integration/blob/main/PRINCIPLES.md) of
`console-integration`. That file has the rules. In short:

- **A cap on everything**, in memory and on disk, set when it's built.
- **Circular buffers** for what never stops arriving: a fixed size, the newest pushing out the oldest.
- **Keep what was learned, not what was heard**, and write it seldom. The board's storage is soldered on and wears.
- **What doesn't fit goes to the cloud**, if the household said yes. That end isn't built, so today it's just gone.
  Where people walk in the house is never sent: it stays on the box.

What that means for what gets installed here:

- A container gets a size limit on its log. Docker sets none by itself. `box/compose.yml` has one, and so does the
  long form in `setup-chip.sh`; the hub's own start command, in its image, wasn't checked.
- Home Assistant's history is capped by days, not size, so sensors that change several times a second (a movement
  score) are left out of it in the starting configuration. A board set up earlier keeps its own configuration,
  and needs those lines added by hand.
- Something new for the board says how big it can get before it's added.

In the wiki: [the board](../wiki/the-board.md), [starting configuration](../wiki/starting-configuration.md).
