# Where sessions run, and what can be tested there

Last checked: 2026-12-24, from inside one cloud session. The Mac side comes from this repository's notes.

**On the Mac**, with a board plugged in, is what the install is written for. The scripts expect macOS tools
(Homebrew, the Keychain, the Terminal app), so commands there have to suit macOS's older Bash and BSD tools.

**In a cloud session** there's a Linux container with a fresh clone: no board, no `adb`, no Keychain, and
probably not the Sunrise and Console plugins. `setup-chip.sh` can report on little there. It suits editing,
reading and reasoning, but not proving that something works on a board. Network access is
limited to an allowed list, so a refused download may be the session's settings and not the site.

What can be checked without a board is modest: script syntax with `bash -n` (`shellcheck` wasn't installed
in the cloud session), and `manual/tools/check_neutral.sh`, which looks for house-specific details in the
manual or in a file you name. The board scripts have also been tried against stand-ins. `DRY_RUN=1` avoids
changing the board, but still needs one plugged in, because it reads from it.

So "written" and "run on a real board" are different claims, and the docs here keep them apart.

In the wiki: [Claude and the person](../wiki/claude-and-the-person.md),
[what has been tried](../wiki/what-has-been-tried.md).
