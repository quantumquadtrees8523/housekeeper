# The board

Last checked: 2026-12-24, from this repository's own notes, not on a board. Those notes come from real runs
up to 2026-12-02, mostly on one 4 GB board.

An Arduino UNO Q: a small arm64 computer running Debian, reached from the Mac with `adb` over USB. The board
in the notes is the 4 GB model; there's also a 2 GB one with a different storage layout, not tried here.

- **Storage is the tight spot.** On the 4 GB model it's split into a small system partition and a larger one
  at the user's home. Docker starts out on the small one, so its storage gets moved before Home Assistant.
  Everything kept here has a cap: [the box is small](small-box.md).
- **Memory is limited too.** Home Assistant fits. Speech and music add-ons may not, and long runs with many
  devices haven't been tried.
- **Docker came with it** on the boards seen so far, and the board's user could use it, and join Wi-Fi,
  without `sudo`. `sudo` needs the board's own password, which on a new board has to be set at first use.
- **USB can drop** while the house keeps running. The cable may also be the board's only power, so
  replugging it can be a power cut. SSH over Wi-Fi is the optional second way in.
- **The Wi-Fi step can report failure too early.** It has said the board was offline just after a join that
  worked. The status report a moment later was right.
- **Android in a container needs our own kernel.** Arduino's three packaged kernels (7.0.0, 7.0.14, 7.2.11) have
  binder switched off, and it can't be added as a module. `kernel/` builds their 7.2.11 with it on. In a virtual Arm
  machine, not on a board, redroid 12 started on that kernel and drew its screen, also when held to 1.2 GB of memory.
- **Going back from a bad kernel depends on the board's firmware.** systemd-boot's boot counting went back to
  Arduino's kernel after three crashes, in the same kind of machine with standard firmware. It counts by renaming a
  file, which U-Boot 2025.10 can do and 2025.04 can't, read in its source. The board's version isn't known yet.
  `kexec` is the other idea: nothing permanent changes, but it hasn't been tried. A freeze needs a power cycle either way.
- **A wipe isn't a factory reset.** Some things stay behind; the manual's wipe section lists them.

In the wiki: [the board](../wiki/the-board.md), [reaching it](../wiki/reaching-the-board.md),
[moving Docker's storage](../wiki/moving-dockers-storage.md), [SSH over Wi-Fi](../wiki/ssh-over-wifi.md).
