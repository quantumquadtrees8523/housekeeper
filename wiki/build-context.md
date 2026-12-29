# Build context

Build context is a set of short notes in `context/` that every new [Claude Code](https://claude.com/claude-code)
session loads. They describe the general shape of the repository, and the person steers future work by editing
them.

## How it works

1. Claude Code reads `CLAUDE.md` when a session starts.
2. `CLAUDE.md` imports `context/README.md`, which imports the others. A note that isn't listed there isn't loaded.
3. So [Claude](claude-and-the-person.md) begins knowing the general shape, and builds new work in the form the
   notes imply.
4. If the person changes a note, the next build follows the new shape.

There are notes on the repository, code style, [the board](the-board.md), the software on it,
[keeping what it stores small](keeping-things-small.md), and where sessions run. New [Python](https://www.python.org) follows the
[Google Python Style Guide](https://google.github.io/styleguide/pyguide.html). The older Python and the Bash
don't have to.

## When a note and the code disagree

It depends on what the note is about:

- **A fact about the world**, such as how the board behaves. If it has been checked, the note is corrected.
- **How the repository should be built.** The person may have changed the note on purpose, ahead of the work. So
  Claude asks before changing either.

## How it differs from the wiki

| | Build context | [The wiki](the-wiki.md) |
|---|---|---|
| Says | the direction things should take | what the code does now |
| Loaded | always, so it is kept short | only when opened |
| Changed by | the person, and build work | the wiki's own updates |

A difference between them may be a build that hasn't happened yet.

The two are joined by links. Most notes end with the articles that go deeper, so a session starts from the short
version and opens only the pages its work touches.

## In the code

- [`@context/README.md` in `CLAUDE.md`](../CLAUDE.md#L17): the import.
- [`context/README.md`](../context/README.md): how to read the notes and keep them.
- [`context/code-style.md`](../context/code-style.md), [`context/repo.md`](../context/repo.md) and
  [`context/workspaces.md`](../context/workspaces.md)

## How sure this is

Read from the files. The notes carry a "last checked" date, and say when something came from a real run or from
reading: see [what has been tried](what-has-been-tried.md).
