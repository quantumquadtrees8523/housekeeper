# The housekeeper wiki

housekeeper turns a blank [Arduino](https://www.arduino.cc) UNO Q, a small computer, into the machine that runs
a house, and can turn it blank again. This wiki explains how, one concept to a page.

## The whole system in a short read

A person clones this repository on a Mac, plugs [the board](the-board.md) in by USB, opens
[Claude Code](https://claude.com/claude-code) in the folder and says "set up my box". From there
[the install](the-install.md) is a conversation. Scripts do the parts that should go the same way every time,
Claude does the rest, and [the person types every password](secrets.md).

Four pieces of software end up on the board, each resting on the one before:

1. [Home Assistant](home-assistant.md) runs the devices.
2. [Sunrise](sunrise.md) gives AI agents tools, skills and memory for the house.
3. [Console](console.md) is what people see: the chat, the screens, the settings.
4. [The hub](the-hub.md) connects out from the board to Console's site, so the house can be reached from away.

A new hub belongs to nobody until someone [claims the house](claiming-a-house.md). [The wipe](the-wipe.md)
takes all of it off again.

Two ideas explain most of the code's shape. The first is that a real house can't be restored from a mistake, so
scripts [check before they change anything](changing-things-safely.md). The second is that much of this can only
be proved on real hardware, so the repository keeps
[what is written apart from what has been tried](what-has-been-tried.md).

## The big ideas

- [The install](the-install.md): the order things go on, and the two written routes through it.
- [The board](the-board.md): the computer it all runs on, and the limits that shape the work.
- [Claude and the person](claude-and-the-person.md): who does which part, and why.
- [The wipe](the-wipe.md): taking a house off the board, and what stays behind.

## The software on the board

- [Home Assistant](home-assistant.md): the container everything else plugs into.
- [Sunrise](sunrise.md): the tools, skills and memory agents use.
- [Console](console.md): the part people see, and its site.
- [The hub](the-hub.md): the link from the board to Console's site.
- [Claiming a house](claiming-a-house.md): tying a hub to a person.
- [Add-ons](add-ons.md): optional speech and music, which may not fit.

## Things that only have an app

Not part of the install, and nothing uses it yet.

- [The phone](the-phone.md): an Android phone in software, for the agent to use makers' apps on.
- [Android without an emulator](android-without-an-emulator.md): the light way to run it, and what that takes.

## Getting the board ready

- [Reaching the board](reaching-the-board.md): commands over USB, and how the right board is picked.
- [Joining Wi-Fi](joining-wifi.md): getting online without the script seeing the password.
- [Moving Docker's storage](moving-dockers-storage.md): why the 4 GB board needs it, and how it's undone if it fails.
- [SSH over Wi-Fi](ssh-over-wifi.md): the optional second way in.

## Setting up the house

- [The starting configuration](starting-configuration.md): what is copied to a new board, and what is never overwritten.
- [Network settings](network-settings.md): the proxy settings the hub needs, and the five-minute limit on them.
- [Adding the integrations](adding-integrations.md): the ways to install Sunrise and Console.
- [The setup helper](setup-helper.md): a tool for Home Assistant that can't switch a device.
- [Learning the house](learning-the-house.md): finding devices, then naming them with the owner.

## How it stays safe and honest

- [Secrets](secrets.md): how passwords and tokens stay out of sight.
- [Changing things safely](changing-things-safely.md): checks, dry runs, repeat runs and undoing.
- [Keeping things small](keeping-things-small.md): limits on logs and history, so the board doesn't fill up.
- [The status report](status-report.md): what is done and what is next.
- [Nothing about one house](house-neutral.md): keeping homes out of a public repository.
- [What has been tried](what-has-been-tried.md): what has run on a real board and what hasn't.

## Working on the repository

- [Versions and names](versions-and-names.md): where they live, and where they're repeated.
- [Build context](build-context.md): the notes that steer each new build.
- [The wiki](the-wiki.md): how these pages are written, checked and published.
