# Learning the house

A new house starts with no devices, names or rooms. Learning it means finding what is there, adding what is
clearly wanted, and asking the owner about the rest. Nothing is filled in from a list or a guess.

## Why nothing is written down beforehand

An earlier version of the manual copied another house's rooms, names and routines. That was retired: each home is
different, and a list prepared elsewhere is either wrong or private. So the agent finds out for itself, and the
repository [holds nothing about any one house](house-neutral.md).

## How it works

**1. Finding.** [Sunrise](sunrise.md)'s `discovered` tool searches the network. It is repeated until two searches
in a row find nothing new, because a device can miss one search. [Home Assistant](home-assistant.md) also searches
by itself, so something may turn up later.

**2. Sorting.** Each find is either added or left:

| Add | Leave |
|---|---|
| needs only a yes, **and** is something people expect to control: a light, plug or speaker | needs a sign-in, a code or a choice |
| | belongs to another Home Assistant on the network |
| | is the router or one of the board's own radios |
| | anything uncertain |

**3. Adding.** The chosen ones are added together. The person's opening message gives permission for this. Without
it, Claude asks.

**4. The welcome.** Names, rooms and routines wait for the owner. Sunrise's welcome walks through the home with
them and offers one routine.

## Proving that nothing was switched

Finding devices must not turn anything on. Two things guard this:

- The [setup helper](setup-helper.md) has no command that switches a device.
- A separate reader asks every [WiZ](https://www.wizconnected.com) bulb on the network for its state, before and
  after. It doesn't go through Home Assistant, so it is independent evidence.

The reader understands only that one maker's bulbs. A difference also isn't proof of a fault: someone may have
used a light, or another system may control it.

## In the code

- [`Learn what is in the house` in the manual](../manual/MANUAL.md#L455): searching and sorting.
- [`Names, rooms and routines` in the manual](../manual/MANUAL.md#L568): what is left for the owner.
- [`SAFE_DISCOVERED` in `manual/tools/ha.py`](../manual/tools/ha.py#L32): what the search may do.
- [`getPilot` in `manual/tools/bulb_states.py`](../manual/tools/bulb_states.py#L32): the question sent to bulbs.

## How sure this is

Finding and adding ran on a real board on 2026-12-02, according to the manual, and every bulb read the same
afterwards. The commands for listing finds, and for spotting another Home Assistant, were written later and
haven't been run as written. The welcome hasn't been run.

## See also

- [Adding the integrations](adding-integrations.md): the search needs a recent enough Sunrise
- [Claude and the person](claude-and-the-person.md)
- [Claiming a house](claiming-a-house.md)
