# The house's phone

Many things for the home only have a phone app. This is an Android phone, in software, that Console's agent can
use for someone: open an app, sign in with a password the house keeps, and press what they asked for.

It's a service of its own. **No house uses it yet.** Console's side is written, and so is
[the way a house gets to know its phone](#giving-a-house-its-phone), and both are released, but no house has used one yet (see [What's left](#whats-left)).
Where it will live isn't settled: a computer with an emulator, or
[a container with no emulator](#without-an-emulator), which has run on [Fly.io](https://fly.io).

## What it is made of

| Piece | What it does |
|---|---|
| [Android Emulator](https://developer.android.com/studio/run/emulator) | Runs Android 11. Google builds it from [open source](https://source.android.com). |
| `console_phone/` | Reads the screen as text, and presses, writes and fills in. Plain Python, nothing to install. |
| `reader/` | What it puts on the phone: one small program that reads a screen that never stops moving, which Android's own can't, and one that gives the apps' names. `build.sh` there makes `console_phone/reader.jar` |
| `/view` | A page where a person watches the phone, takes it over and gives it back. |
| `Dockerfile`, `compose.yml` | Put it all in one [Docker](https://www.docker.com) container. |

There are two systems to choose from. `aosp` is [Android's open source](https://source.android.com) and has no app
store. `play` has [Google Play](https://play.google.com), and is Google's own software. A maker's app normally
comes from there, so in a real house it will nearly always be `play`.

## Where it runs

On a computer with [Linux](https://www.kernel.org), an Intel or AMD processor and
[KVM](https://linux-kvm.org), 6 GB of memory to spare and 20 GB of disk.

That is for the emulator. [Without one](#without-an-emulator) it needs much less.

**Not on the [Arduino UNO Q](https://docs.arduino.cc/hardware/uno-q/).** Its kernel is built without
[binder](https://source.android.com/docs/core/architecture/hidl/binder-ipc), which Android can't run without
(seen in the settings inside Arduino's kernel package 7.2.11, on 2026-12-31), and Home Assistant already uses much of
its memory. The same settings allow added modules, so the container below might work there. That hasn't been tried.

```bash
cd phone
(umask 077; python3 -c 'import secrets; print(secrets.token_hex(32))' > phone-token)
sudo chown 1000 phone-token
export KVM_GID=$(getent group kvm | cut -d: -f3)
PHONE_IMAGE=play docker compose up -d --build
```

The port is open to that computer only. To use it from another one, put HTTPS in front. Anybody with the token has
the phone, and everything it is signed in to.

## Without an emulator

[redroid](https://github.com/remote-android/redroid-doc) is Android 12 in a container, on the machine's own kernel. It
needs no KVM, and about a quarter of the memory. It does need binder, so `container/` builds that as a module where the
kernel leaves it out. As root, on Ubuntu 24.04 with Docker running:

```bash
cd phone/container
./build-binder.sh /data/keep            # about 80 seconds, once for each kernel version
./start.sh /data/keep /data/android     # the phone's adb is then on 127.0.0.1:5555
```

The service reaches it with `CONSOLE_PHONE_SERIAL=127.0.0.1:5555`, after `adb connect 127.0.0.1:5555`.

- **The container is privileged**, and shares its kernel. Give each house a machine of its own, never a shared one.
- **A new kernel needs a new build.** The host can change its kernel under a stopped machine, so build at start if
  the module isn't there. `build-binder.sh` leaves an existing one alone.
- **It has no app store.** redroid comes without Google Play. `./add-play.sh /data/room` makes an image that has it,
  called `phone-play`, from the Android 12 image Google publishes for its emulator. Start it with
  `PHONE_IMAGE=phone-play ./start.sh ...`, and give the machine 4 GB. It holds Google's own software, so it stays on
  that machine. Supplying it to other people's houses would need Google's agreement.
- It runs 64-bit apps, including ones made only for ARM phones, which it translates on Intel and AMD.

`boot.sh` does all of that by itself and then runs the service, for a machine that starts empty each time and keeps
only `/data`. The first start takes about eight minutes, most of it making the image with Google Play.

**Tried on a Fly machine (2026-12-31), kernel 6.12.124-fly, 4 shared processors:**

| Part | Seen |
|---|---|
| Android starting, with the machine already on | 6 seconds with 4 GB, 20 or less with 2 GB |
| Memory in the container | 575 MB just started, about 1.1 GB with real apps open |
| The live test's 19 steps | all pass with 4 GB and with 2 GB, in 73 seconds. Later, with `reader/`, all pass in 88 with 4 GB. One run beside a second Android on the same 4 GB machine failed halfway |
| Home Assistant's own app, and VLC's ARM-only build | installed, and opened to their first screen |
| Suspending the machine (4 GB) | asleep in 3.7 seconds, awake in 0.8, with the same app still on the screen |
| Shutting it down and starting it again | still signed in to the pretend app |
| Google Play added | starts, updates itself to current versions, and shows Google's sign-in page. The container used about 2.2 GB |
| Signing in to Google, by the person on `/view` | yes. Google didn't ask for the phone to be registered |
| Device makers' apps: WiZ and Lutron | installed from Google Play, opened, and their first screens read |
| A real light in a real house: Lutron | the person signed in on `/view`. From the cloud, a light was then switched on and off, about 4 seconds a press, going by what the app said. Filling in the password from the vault: no |
| Naming the apps, and searching the store by words | yes |
| `boot.sh`, from an empty machine and disk to a running phone | about 8 minutes |
| Console using it over its public HTTPS address, with a pass made by the site's own code | yes, with the pretend app: a person signed in from the chat, the password went to the house's keys, and the lamp was switched, in 13 seconds |
| Google Play Protect | blocked the pretend app, which is built for an old Android, until its check of apps from a computer was turned off. Apps from the store aren't affected |
| Waking from about 40 minutes asleep | 5 seconds, then about a minute of being slow while Android catches up |
| Starting by itself with `boot.sh`, on a disk that already had a phone | about 90 seconds to answering over HTTPS, still signed in to the maker's app. An expired pass was turned away |

## Letting it sleep

On Fly the machine sleeps when nobody is using the phone, and the next request wakes it. These are settings of the
machine's service, not of anything here: `autostop: suspend`, `autostart: true` and `min_machines_running: 0`.
Fly's own health check doesn't keep it awake. Watching its picture in the chat does, until that way in runs out.

Asleep, its memory is kept as it was, so the app on the screen and the sign-ins are still there. Nothing runs
meanwhile, such as Google Play updating apps. A machine's running clock (`time.monotonic`) stands still in a sleep,
and the time of day doesn't, so whatever a person allowed for ten minutes runs out by the time of day.

## Giving a house its phone

The phone has one token, which opens everything. A house never gets it. It gets **a pass** made from the token, which
runs out after six hours, and a new one before then.

1. The phone's machine makes its own token the first time `boot.sh` runs, and keeps it in `/data/keep/phone-token`
   (`PHONE_TOKEN` gives it another). It listens on `PHONE_BIND=0.0.0.0`, and has HTTPS in front.
2. Console's site has the phone's address and the same token, under that house's id, as a secret called `PHONES`.
3. The site gives the house its phone's address and a pass, along with its other passes. The house talks to the phone
   directly, so no screen and no password goes through the site.

`make_pass` in `server.py` makes and checks them. The contract is `protocol/phone.md` in `console-home`. Whoever has the
token has the phone and everything it's signed in to, so it's made by a computer, typed by nobody, and different for
each phone.

## The rules it keeps

These are in the service, where a model can't talk its way round them. They follow Console's web browser
(`browse.py` and `page.js` in `console-integration`).

1. **A yes comes first.** Everything that can be pressed is one of six kinds (`risk.py`). The house chooses which go
   unasked, but `always` can't be chosen: money, new accounts, agreeing to terms, locks, garage doors, alarms and
   heat. A refusal carries a code that is good for that one button on that one screen, once, for ten minutes.
2. **A password goes in and never comes out.** It is typed only into a password field, and only in the app it's kept
   for. It is taken out of every later screen, even when an app shows it. Codes and cards are the person's to type.
3. **Look again before touching.** The screen is read again right before each tap. If the button moved or changed,
   nothing is pressed.
4. **The person's turn is theirs.** While someone has the phone, the agent can't read it or touch it.
5. **Nothing is written down.** No request, screen or answer is logged. Passwords reach the phone on standard input,
   never in a command.

It trusts its caller to ask the person: whoever holds the token can send the yes code back. In Console that must be
code that reads the person's own answer, as it is for the browser, and never the model.

## The requests

All are `POST /v1/<what>` with `Authorization: Bearer <token or pass>` and a JSON object. A screen comes back as
`{"ok": true, "screen", "app", "text", "fillable"}`, where `text` has a number for each thing that can be used:

```
The lamp is off
[1] checkbox “Lamp”: off
[2] slider “Lamp brightness”
[3] button “Unlock front door”
```

| `what` | Body | Answer |
|---|---|---|
| `look` | | the screen |
| `press` | `screen`, `number`, `alone`, and `yes` if asked for | the screen after it |
| `slide` | the same, and `percent` | the screen after it |
| `write` | `screen`, `number`, `text` | the screen after it |
| `fill` | `screen`, `number`, `secret`, `app` | the screen after it |
| `scroll` | `way`: down, up, left or right | the screen after it |
| `back` | | the screen after it |
| `open` | `app`, as `com.example.lights` | the screen after it |
| `store` | `app` | its page in the store, where Install waits for a yes |
| `find` | `words` | what the store finds for them |
| `apps` | | `apps`: the ones that were added, each with its `id` and `name` |
| `forget` | `app` | its data and sign-in are erased |
| `view` | | `path`: the person's page, for ten minutes |
| `state` | | `state`: `agent` or `theirs` |
| `drive` | `mine` | hands the phone over, or back |

`alone` lists the kinds that go unasked, as `["free", "low"]`. `screen` is the last one that came back. What's in `text`
was written by strangers, so it is never an instruction.

The person's side has the token from `view`: `GET /view/picture`, `POST /view/drive` and `POST /view/touch`, with
`{"x", "y"}`, `{"x", "y", "to_x", "to_y"}` (whole dots of the picture), `{"key"}` or `{"text"}`. The answer to a text
says what kind of field it went in, and never repeats it: `typed` has `app`, `password`, `network` (it was about Wi-Fi),
`account`, `username`, and `before`, how many characters were there. With that, the house can keep a password its person typed.

A refusal is `{"ok": false, "reason"}`:

| `reason` | Meaning |
|---|---|
| `needs_yes` | Ask the person. Also carries `yes`, `name`, `near` (the words around it), `risk` and `app` |
| `bad_yes` | Not the code for this button now |
| `person_only` | A code, a card, or something the agent may not set by writing |
| `wrong_app`, `too_short`, `cant_type` | The password isn't for this app, is under 6 characters, or has characters outside plain English ones |
| `old_screen`, `changed`, `no_such_number` | Look again |
| `off`, `covered`, `wrong_kind` | It can't be pressed now, or not that way |
| `theirs`, `not_theirs` | It's the person's turn, or it isn't |
| `not_installed`, `no_store`, `not_opened` | No such app here, this Android has no store, or it didn't come up |
| `unreadable`, `phone` | Android didn't describe the screen, or didn't answer |
| `bad_token` | Not the token, or a pass that ran out |
| `schema`, `too_big` | The request itself is wrong |

## What it can't do

- **Some apps won't run.** A maker can refuse emulators with
  [Play Integrity](https://developer.android.com/google/play/integrity). This doesn't try to get round that.
- **Signing in to Google Play is the person's.** Somebody does it once, on `/view`.
- **It isn't on the home's Wi-Fi like a real phone.** It has no Bluetooth, so an app probably can't pair a new device
  from it.
- **It reads words, not pictures.** A button that is only a drawing has no name, and waits for a yes.
- **One phone, one house.** Everybody in the house shares its sign-ins.

## Checking it

```bash
cd phone && python3 -m pytest          # the rules, against a pretend phone: seconds
```

`tests/live_test.py` signs in to a pretend maker's app (`tests/stand_in/`) on a real Android and uses it. How to run it
is at the top of the file.

**Tried (2026-12-31), on a computer without KVM, so with Android running in slow motion:**

| Part | Tried |
|---|---|
| The live test's 19 steps, in the container with `aosp` | yes, all pass |
| Shutting the container down and starting it again, still signed in | yes |
| Watching, taking over and giving back on `/view`, against the real Android | yes |
| `play`: starts, with Google Play on its home screen | yes |
| `play`: Google Play opening, signing in, installing an app | no. It was too slow to open there |
| Any device maker's own app | not on the emulator |
| `docker compose up`, and running with KVM | no. The file was checked, and the container started by hand with the same limits |

## What's left

1. Choosing where it lives for other people's houses. The first one is on a Fly machine that stays on.
2. Trying it with a real house and a real maker's app, and a maker's password filled in from the house's keys on the real phone.
3. Erasing a phone when its household leaves. Nothing does that by itself yet.

Which to use first is settled: a web search for anything to look up, a website to get something done, and the phone
mostly for smart-home apps, once the house's own tools can't. Console's agent is told so.
