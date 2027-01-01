# What's in the repository

Last checked: 2026-12-31, by reading the files.

Mostly Bash, with a little Python and a lot of careful prose. Outside `phone/` there's no build step or test
suite, and nowhere is there CI. The product is a conversation: scripts do the parts that should go the same
way every time, and Claude does the rest with the person.

- `setup-chip.sh` and `reset-chip.sh` run on the Mac and are roughly each other's inverse. With no arguments,
  setup only reports; reset lists what it would remove and asks first.
- `update-old-box.sh` stands alone, to send to someone with an older box: it brings the hub up over USB, after which
  Console's site can update the rest. Tried with real hubs from source, not yet on a Mac or a board.
- `lib/common.sh` holds the shared helpers (picking the board, running things on it, dry runs). The
  `lib/board-*.sh` scripts run on the board itself, some of them as root.
- `versions.env` is where versions and names mostly live. A few are repeated elsewhere, with a comment
  where they need to stay in step.
- `box/` is what gets copied to a new board: a compose file and a small starting configuration.
- `manual/MANUAL.md` is a longer route through the same install, for a person and Claude together, with its
  own helpers in `manual/tools/`. Section 0.4 is a table of what has been tested.
- `phone/` is separate from the install: an Android phone in a container that Console's agent is meant to use
  for apps, with its own README. It's in Python, has tests (`python3 -m pytest` in the folder), and runs on a
  computer with KVM, not on the board. `phone/container/` is a lighter way with no emulator (redroid, plus a binder
  module built for the running kernel), which has run on a Fly machine. Where the phone will live isn't settled. Console's
  side is in `console-integration`, and what tells a house about its phone is in `console-home`; no house is connected yet.
- `context/` steers builds, and `wiki/` explains the system concept by concept. `.claude/` has the skill that
  writes the wiki and the hook that runs it.

`CLAUDE.md` and the manual overlap and differ in places, such as how Sunrise, Console and the hub get
installed. The manual is the later of the two and says it wins when the person starts from its opening
message. Both record what has and hasn't been tried on a real board, and that is part of their value.

The scripts tend to check before changing anything, be safe to run again, stop with a plain-English message,
and leave anything secret for the person to type. The parts of `manual/` with "parity" in the name are left
over from a retired approach.

In the wiki: [the install](../wiki/the-install.md), [changing things safely](../wiki/changing-things-safely.md),
[versions and names](../wiki/versions-and-names.md), [the wipe](../wiki/the-wipe.md).
