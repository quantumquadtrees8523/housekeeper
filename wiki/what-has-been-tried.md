# What has been tried

A script that reads well may still fail on real hardware. This repository therefore records which parts have run
on a real [board](the-board.md), and treats "written" and "tried" as different claims.

## Why it is kept by hand

There is no automated test suite for the install. Most of the work happens on a physical board, on a home network, with a person
typing passwords, and a test server has none of those. What can be checked without a board is modest: that the
scripts are valid Bash, that the manual is [free of house details](house-neutral.md), and that
[the wiki](the-wiki.md)'s links hold.

## Where things stand

From the repository's notes, which run up to 2026-12-02 and mostly concern one 4 GB board:

| Part | Tried on a board |
|---|---|
| [Wi-Fi](joining-wifi.md) | yes, though it reported failure too early |
| [Moving Docker's storage](moving-dockers-storage.md) | once, and checked after a restart |
| Undoing that move after a failure | with stand-ins only |
| [Home Assistant](home-assistant.md) from blank | yes |
| [Limits on the log and history](keeping-things-small.md) | no run noted |
| [Network settings](network-settings.md) | yes, both routes |
| [Sunrise and Console](adding-integrations.md) | yes, by more than one way |
| [Finding devices](learning-the-house.md) | yes, once |
| The welcome | no |
| [The hub](the-hub.md), connected | yes, downloaded and built |
| [The claim](claiming-a-house.md) | no |
| [SSH](ssh-over-wifi.md) on | once |
| Running `ssh` again, or after a failure | with a stand-in only |
| SSH off | no |
| [Add-ons](add-ons.md) | no |
| [The wipe](the-wipe.md) | yes |
| Days of running, or many devices | no |

[The phone](the-phone.md) isn't part of the install and has never run on a board. It has run on other machines, and
its README keeps [a table of its own](../phone/README.md#checking-it).

## Where the record is

It is in three places, updated at different times:

- [`What has been tested` in the manual](../manual/MANUAL.md#L70): the fullest, step by step.
- [`Tried on a real board` in the README](../README.md#L83): a shorter list, with what hasn't been.
- [`On a real board` in `CLAUDE.md`](../CLAUDE.md#L159): what Claude may count on.

They don't match exactly. The README and `CLAUDE.md` describe the runs up to the end of November, and the manual
adds December's. The manual's appendix also says this folder isn't saved in Git, which is no longer true.

## How sure this is

This page repeats the notes. Nothing was run on a board to write it. Anything about a site, an image or another
repository may have changed since.

## See also

- [Changing things safely](changing-things-safely.md)
- [Build context](build-context.md), which asks for the same honesty
