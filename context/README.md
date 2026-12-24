# Build context

Background for whoever is building in this repository, loaded into every new Claude Code session: `CLAUDE.md`
imports this file, and this file imports the ones listed at the end. It exists to save rediscovering the
same things each time.

**How to read it.** These files describe the general shape of things, and new work should take the form they
imply. They leave the details open: they're a direction, not a spec. The person changes the shape of the
build by editing them, and the next build follows the new shape.

They can also be out of date, so check before relying on something for a step that matters. When a file and
reality disagree:

- **A fact about the outside world** (how the board behaves, whether an image is public): if you checked and
  the answer is clear, fix the file and say so.
- **How this repository is or should be built:** it may be a change the person wants made. `git log` on the
  file can show whether it was edited on purpose. Unless they've already said, ask before changing either side.

**How to keep it.** When your work changes the shape of something here, or turns up something the next session
would otherwise have to work out again, update the file along with that work.

- Describe the general shape. Leave exact values, commands and steps where they live, and point there.
- Say how sure you are when it matters: seen, read in the docs, or guessed.
- Rewrite and trim rather than append. Every session pays for every line, so this isn't a log.
- No secrets, and nothing about one particular house: addresses, serials, device names, rooms.
- Update a file's "Last checked" line only for what you really checked, and how.

To add a context, write a file in this folder and add its line below. A file with no line isn't loaded.

- What's in the repository: @repo.md
- Code style: @code-style.md
- The board: @board.md
- The software on the board: @house.md
- How anything kept on the board stays small: @small-box.md
- Where sessions run, and what can be tested there: @workspaces.md

**Going deeper.** These files are the general entry points to the [wiki](../wiki/README.md), which works like
Wikipedia: the system split into concepts, each with an article, linked to each other and down to the code. Use
it as the map, both to find your way around and to explain the system to the person. It isn't loaded, so open
the main page, or follow a link from one of these files, and read only what the work touches. That's usually
quicker than searching the code cold. The wiki describes what the code does, so when it and these files differ,
the difference may be a build that hasn't happened yet. The `wiki` skill keeps it up to date on its own.
