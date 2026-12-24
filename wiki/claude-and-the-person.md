# Claude and the person

housekeeper is installed by two parties: [Claude Code](https://claude.com/claude-code), an AI agent that runs
commands on the Mac, and the person whose house it is. The work is split so that Claude does the labour while
the person keeps the secrets and the decisions.

## How the work is split

| Who | Does | Why |
|---|---|---|
| Scripts | what should go the same way each time | no judgement needed, and easy to read beforehand |
| Claude | runs scripts, checks results, explains, handles surprises | needs judgement, but no secrets |
| The person | passwords, tokens, sign-ins, and yes or no to risky steps | only they should hold or decide these |

The scripts enforce part of this. A stage that will ask for a password first checks that a person is at the
keyboard (a real terminal). If Claude runs it, it stops and prints the command for the person to run. The full
reasoning is in [Secrets](secrets.md).

Some steps need a clear yes in the conversation: giving [the hub](the-hub.md) root control of the board, turning
on [SSH](ssh-over-wifi.md), unplugging a cable that may be the board's power, and above all
[the wipe](the-wipe.md).

## How Claude knows what to do

1. Claude Code loads `CLAUDE.md` when it opens in the folder. That file holds the order of
   [the install](the-install.md) and its rules.
2. `CLAUDE.md` pulls in the [build context](build-context.md), so the general shape of things is loaded too.
3. Skills, which are written procedures for Claude, come from plugins. The `mac` stage installs three:
   `connect-to-box` and `sunrise`, from the [Sunrise](sunrise.md) repository, and `console`, from
   [Console](console.md)'s.
4. Claude Code sees new skills only after a restart, so the person has to restart it and say "carry on".

## Where a session runs matters

The install needs a Mac with the board plugged in. A cloud session has only a Linux copy of the repository: it
can edit and reason, but it can't show that something works on a board. This is one reason the repository
separates "written" from ["tried"](what-has-been-tried.md).

## In the code

- [`stage_mac` in `setup-chip.sh`](../setup-chip.sh#L18): installs the plugins.
- [`PLUGINS` in `versions.env`](../versions.env#L33): which ones.
- [`-t 0` in the Wi-Fi stage](../setup-chip.sh#L52): the check that a person is at the keyboard.
- [`Rules` in `CLAUDE.md`](../CLAUDE.md#L137) and
  [`Rules for Claude` in the manual](../manual/MANUAL.md#L47).

## How sure this is

Read from the scripts and instructions. The plugins live in other repositories, which weren't opened, so what
their skills do is taken from the notes here.

## See also

- [Learning the house](learning-the-house.md), where the owner's answers matter most
- [Changing things safely](changing-things-safely.md)
