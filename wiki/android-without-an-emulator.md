# Android without an emulator

[The phone](the-phone.md) doesn't need a whole pretend phone. Android can run as a container, sharing the kernel of
the machine it's on, and then it starts in seconds and takes a fraction of the memory. The price is that the kernel
must have one unusual piece, called binder.

## How it fits in

An emulator imitates a phone's hardware and runs a complete Android, kernel included, on top. To do that at a usable
speed it needs [KVM](https://linux-kvm.org), the part of [Linux](https://www.kernel.org) that lets a machine run
another machine inside it. Many rented machines are themselves such guests, and don't offer it.

[redroid](https://github.com/remote-android/redroid-doc) leaves the hardware and the kernel out. It is the rest of
Android in a [Docker](https://www.docker.com) container.

## Why binder has to be built

1. Android's parts are separate programs that constantly call each other. They do it through
   [binder](https://source.android.com/docs/core/architecture/ipc/binder-overview), which lives in the kernel.
2. A container uses its host's kernel. So the host has to have binder, or Android stops in its first second.
3. Ordinary Linux doesn't need it, so many kernels leave it out. Both [Fly.io](https://fly.io)'s and
   [the board](the-board.md)'s do.
4. A kernel can take in extra pieces, called modules, while it runs, if it was built to allow that. Both of these are.
5. Binder's source is part of Linux. It can therefore be built as a module for exactly the kernel that's running,
   from the same version's source and with the settings the kernel reports about itself.

One obstacle is left. Binder expects to be part of the kernel, and uses ten functions that modules aren't given. A
small adapter finds them by name as the module loads, and refuses to load if one is missing.

## What follows from that

- **A new kernel needs a new build**, about 80 seconds of work. A host can change its kernel while a machine is off,
  so this has to happen by itself at start if it's to be relied on. A much newer kernel may need the adapter changed.
- **One house, one machine.** The container runs with full rights over a kernel it shares. An app that broke out of
  Android would have the machine, so no two houses should be on the same one.
- **One phone, one machine, for speed too.** With two of these on a 4 GB machine, the nineteen checks once failed
  halfway. Alone on it, they passed.
- **Its adb has no password**, so it listens only inside the machine.

## What it was like

Seen on a Fly.io machine on 2026-12-31:

| | Seen |
|---|---|
| Starting Android | 6 seconds with 4 GB of memory, 20 or less with 2 GB |
| Memory | 575 MB just started, about 1.1 GB with real apps open |
| The same nineteen checks as the emulator | all pass, in 73 seconds instead of about 255 |
| Suspending the whole machine | asleep in under 4 seconds, awake in under 1, with the app still on the screen |
| Shutting it down | an app stays signed in |
| An app made only for ARM phones | opens, translated for the machine's Intel or AMD chip |

The emulator was measured without KVM, so its time says little about a machine that has it.

Two surprises are worth remembering. Android's services run as ordinary users, so binder's files must be open to them,
or everything restarts for ever. And Android's tool for opening an app refuses to run where there are no physical
buttons, until it's told not to press any.

## Google Play

redroid comes without [Google Play](https://play.google.com). A script takes the store, and the two Google services it
stands on, out of the Android 12 image that Google publishes for its own emulator, and adds them to redroid's. On the
trial machine they then updated themselves to current versions within a minute, a person signed in, and a device
maker's app installed and opened. With them, 2 GB of memory is no longer enough: the container alone used about 2.2 GB.

Google Play also brings its own guard, [Play Protect](https://developers.google.com/android/play-protect). It blocked
the pretend app the live test uses, for being built the old way. So that test belongs on a phone without Google Play.

The image made this way holds Google's software, so it stays on the machine that made it. What it means for
[getting makers' apps](the-phone.md) is a separate question.

## In the code

- [`build-binder.sh`](../phone/container/build-binder.sh#L6): fetches the matching source and builds the module.
- [`binder_deps_init` in `deps.c`](../phone/container/deps.c#L62): the adapter, which finds what binder needs.
- [`start.sh`](../phone/container/start.sh#L5): loads binder, opens it up, and starts Android.
- [`add-play.sh`](../phone/container/add-play.sh#L6): makes the image with Google Play.
- [`super.py`](../phone/container/super.py#L7): takes Google's image apart.

## How sure this is

Everything in the table was seen, on one machine and one kernel version, over one evening. Days of running weren't
tried. That it could work on the board is reasoning from its kernel's settings, not a trial: the module was only built
for Intel and AMD, and memory there is tight.

## See also

- [Moving Docker's storage](moving-dockers-storage.md), for how little room the board has
- [What has been tried](what-has-been-tried.md)
