# Claiming a house

Claiming ties a house to a person's account on [Console's site](https://console-home.fly.dev). Before it,
[the hub](the-hub.md) is connected but belongs to nobody. After it, that person can reach the house from away.

## How it works

1. A new hub connects to the site and gets a code. [Home Assistant](home-assistant.md) shows it in its
   notifications, with a link that fills it in.
2. The person opens the site and signs in with [Google](https://www.google.com). Only they can do this.
3. They enter the code and choose whether this is a new house. One account can hold several.
4. The site records that this hub's identity belongs to them.

**The code is a secret while it lasts.** Whoever has it can claim the house, and the hub writes it to its log. So
the manual's log check hides anything that looks like a code before showing it. See [Secrets](secrets.md).

## When not to claim

If the board is being prepared for someone else, [the install](the-install.md) stops before this step and leaves
the hub unclaimed. The notes from 2026-12-02 say the site has no way to release a claimed hub, so a claim made by
the wrong person is hard to put right.

## After a wipe

[The wipe](the-wipe.md) deletes the hub's identity from the board. It tells the site nothing, so the old house
may stay listed there. The same board set up again appears as a new, unclaimed hub.

## In the code

The claim happens on [Console](console.md)'s side, so there is little of it here:

- [`Claim the house` in the manual](../manual/MANUAL.md#L673): the steps for the person.
- [`code hidden` in the log check](../manual/MANUAL.md#L667): how the code is kept out of sight.
- [`The claim` in `CLAUDE.md`](../CLAUDE.md#L69): the decision to claim or stop.
- [`HUB_VOLUME` in `reset-chip.sh`](../reset-chip.sh#L63): the identity being removed.

## How sure this is

Nobody has reported a claim on a board from start to finish. The steps come from the manual, which says the same
of itself. The site's behaviour may have changed since.

## See also

- [Learning the house](learning-the-house.md), which comes next
- [What has been tried](what-has-been-tried.md)
