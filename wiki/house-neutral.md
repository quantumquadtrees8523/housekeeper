# Nothing about one house

This repository is public and meant for any home, so it holds nothing about a particular one: no addresses,
serials, device names or rooms. The rule protects people's privacy, and it also keeps the install honest.

## Why it matters

1. housekeeper was worked out in one real house, so that home's details were easy to leave in.
2. In public, they would describe where someone lives and what they own.
3. In another home, they would be wrong. An agent following them would look for rooms that aren't there.
4. So the details stay out, and the agent [learns each house](learning-the-house.md) for itself.

The [starting configuration](starting-configuration.md) came from the first house too, cut down until nothing in
it names one. That house has its own private repository and isn't part of [the install](the-install.md).

## The retired step

An earlier manual copied another house's rooms, names and routines to the new board. The owner retired it on
2026-12-02. Its export script and a matching command in the [setup helper](setup-helper.md) are still in
`manual/`. The exported data isn't: Git is told to ignore it, because it lists a real home's devices.

## How it is checked

`check_neutral.sh` reads one file and fails if it finds:

- a home-network address
- a word from the retired step
- something shaped like a bulb's hardware id
- the name of one particular house
- something shaped like a board's serial

It checks the manual unless given another file. [The wiki](the-wiki.md)'s checker runs it on every page here. It
only matches patterns, so it wouldn't notice a room or a person's name. Writers still have to.

The manual uses placeholders such as `BOARD-ADDRESS`, and the agent fills them in from the
[status report](status-report.md).

## In the code

- [`checks` in `manual/tools/check_neutral.sh`](../manual/tools/check_neutral.sh#L14): the patterns.
- [`never publish` in `.gitignore`](../.gitignore#L1): the ignored export.
- [`No house-specific instructions` in the manual](../manual/MANUAL.md#L60): the rule for agents.

## How sure this is

Read in the code. Nothing runs the check on the manual automatically: the manual asks whoever edits it to.

## See also

- [Secrets](secrets.md)
