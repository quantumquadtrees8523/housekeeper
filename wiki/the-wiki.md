# The wiki

The wiki is this set of pages: the system split into concepts, each with an article that leads down to the code.
Claude writes it, a script checks it, and updates merge without a person reading them first.

## How it fits in

It describes what the code does now. [Build context](build-context.md) says where things should be going. A skill,
which is a written procedure for [Claude](claude-and-the-person.md), says how to write the articles. The script
`wiki.py` does the checking and publishing.

## How it stays up to date

An update starts in one of two ways: a scheduled task once a day, or a hook, which is a command
[Claude Code](https://claude.com/claude-code) runs by itself, here whenever it finishes a turn. The hook works
like this:

1. It stops at once unless the main branch has changed since the wiki was last checked. The commit it was checked
   against is saved in `wiki/.checked`.
2. It stops unless the [GitHub](https://github.com) account signed in can push here, so other people's copies
   never start a run.
3. It makes a temporary copy of main, leaving the person's own folder alone.
4. A separate Claude writes the pages there. It can read and edit files, but has no shell.
5. The script checks the result. If there are problems, Claude gets one more try.
6. The script opens a pull request with only `wiki/` in it, and merges it if GitHub reports a clean state.

A failure is remembered for that state of main, so it isn't repeated after every turn. The session shows a message
with the reason, which is also written to `wiki-update.log` in the repository's `.git` folder. If GitHub wouldn't
merge the pull request, it is left open.

## What the check catches

- Links to files that don't exist, here or in the build context's notes, which lead into these pages.
- Links to a line of code that no longer has the name in the link. When code moves, the script finds the name and
  corrects the number.
- Articles missing from the main page, or cut off from the others.
- [Details of one particular house](house-neutral.md).

It can't tell whether a sentence is *true*. That rests on the writer having read the code, which is why each
article ends by saying how sure it is.

## In the code

- [`SKILL.md`](../.claude/skills/wiki/SKILL.md): how articles are written.
- [`hook` in `wiki.py`](../.claude/skills/wiki/scripts/wiki.py#L442): the background run.
- [`write_pages`](../.claude/skills/wiki/scripts/wiki.py#L361): what the writer may use.
- [`check`](../.claude/skills/wiki/scripts/wiki.py#L180) and
  [`publish`](../.claude/skills/wiki/scripts/wiki.py#L299)
- [`Stop` in `.claude/settings.json`](../.claude/settings.json#L3): starts the hook.

## How sure this is

Read in the code. The scheduled task is set up outside this repository, so only its mention in the skill and the
README was seen.

## See also

- [What has been tried](what-has-been-tried.md)
