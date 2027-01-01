# The phone

The phone is an [Android](https://www.android.com) phone made of software. It exists because many things for the
home can only be reached through their maker's app, and an app needs a phone to run on. The idea is that someone asks
the house for something, and [Console](console.md)'s agent opens the app and does it.

No house has used it yet. The phone, Console's side and the way a house is told about its phone are all released.

## How it fits in

Console's agent can already use a website for someone, in a browser rented by the minute. The phone is the same idea
for apps, and keeps the same rules. It has two halves:

- **The phone itself**: a running Android. There are two ways to have one: Google's
  [Android Emulator](https://developer.android.com/studio/run/emulator), or
  [Android without an emulator](android-without-an-emulator.md), which is much lighter.
- **A service in front of it**, in [Python](https://www.python.org). It is the only door. It reads the screen to the
  agent as numbered lines of text, and presses, writes and scrolls when asked. It works the same with either Android,
  because it talks to both through [adb](https://developer.android.com/tools/adb).

## The rules it keeps

A model can be talked into things, so the rules are in the service, where talk doesn't reach.

1. Everything that can be pressed is sorted into one of six kinds, from harmless to "always ask".
2. The house may let some kinds go unasked. It can't do that for the last kind: money, new accounts, agreeing to
   terms, locks, garage doors, alarms and heat.
3. A refusal carries a code for that one button. Once the person says yes, the code works once.
4. The screen may have changed in the meantime. So it is read again just before each press, and nothing is pressed
   if the button moved.

**Passwords go in and never come out.** One is typed only into a password field, only in the app it is kept for, and
is taken out of every later screen, even if the app shows it. This is the same promise as
[elsewhere in the system](secrets.md).

**It reads what Android can't.** Android's own tool for describing a screen waits for it to hold still, and gives up
if something always moves, as on many apps' first screens. The service brings a small reader of its own that waits a
few seconds and then reads anyway.

**A person can take over.** A page shows the phone's screen, and while someone has it the agent can neither look nor
press. That is how a person signs in to something themselves, such as [Google Play](https://play.google.com).

**It says what kind of field was typed in.** Console is meant to keep a password that a person types, so nobody has to
type it twice. The reasoning behind how that works:

1. Only the person's own screen and the house ever have the words. The agent isn't looking.
2. The house can't tell a password from an email by the words alone. The phone can see which field has the cursor.
3. So the phone answers with the kind of field and the app, and never with the text.
4. A password that didn't work isn't worth keeping. So Console waits until the phone is given back and the app has
   stopped asking, and only then puts it with the house's other keys.
5. Some are left out: a Wi-Fi password, one typed in pieces, and one typed in a web browser, where the app in front says
   nothing about which website it was for.

## How a house gets its phone

1. A phone has one token, and whoever has it has everything the phone is signed in to. So the house shouldn't hold it.
2. Console's site already gives each house passes that run out, for other things. It can hold the token and do the same
   for the phone.
3. The phone knows its own token, so it can check a pass by itself, without asking the site.
4. So the site only makes the introduction: an address, and a pass good for six hours. From then on the house and the
   phone talk directly, and no screen or password goes through the site.

## Where it could live

This isn't decided for other people's houses. The first phone is on a rented machine that
[sleeps when nobody is using it](../phone/README.md#letting-it-sleep), and the next request wakes it. What is known about each place:

| Place | For | Against |
|---|---|---|
| [The board](the-board.md) | Costs nothing, sign-ins stay at home, on the home's Wi-Fi, and an ARM chip like a phone's | Its kernel lacks [a piece Android needs](android-without-an-emulator.md), and 4 GB of memory is shared with [Home Assistant](home-assistant.md). Not tried |
| Another computer at home | On the home's Wi-Fi | One more thing to buy for every house |
| A rented machine for each house, such as [Fly.io](https://fly.io)'s | Tried, and works. Asleep it costs only its storage, and it wakes in about a second | The house's sign-ins are kept away from home |
| Phones rented by the minute | Nothing to look after | Another company holds the sign-ins |

A phone that isn't at home can only reach devices through their maker's own cloud. It probably can't add a new device,
which usually needs the same Wi-Fi or [Bluetooth](https://www.bluetooth.com).

## Getting makers' apps

Apps come from Google Play, which is Google's own software and isn't part of open source Android. It can be added,
and then a person signs in to it once. Two limits remain, and nothing here tries to get round them:

- **An app may refuse to run.** Its maker can ask Google, through
  [Play Integrity](https://developer.android.com/google/play/integrity), whether the phone is a certified one. This
  one isn't. The first two tried, [WiZ](https://www.wizconnected.com)'s and [Lutron](https://www.lutron.com)'s,
  opened all the same.
- **Google decides who may ship Google Play.** Trying it on one's own machine and supplying it to other people's
  houses are different things. The second needs an answer from Google before it is built on.

There are other stores that fetch the same apps without a personal account. They weren't used, because by their own
account they go against Google's terms.

## In the code

- [`def make_pass` in `server.py`](../phone/console_phone/server.py#L46): what a house is given instead of the token.
- [`boot.sh`](../phone/container/boot.sh#L7): everything from an empty machine to a running phone.
- [`def of` in `risk.py`](../phone/console_phone/risk.py#L90): sorts a button into one of the six kinds.
- [`class Phone` in `phone.py`](../phone/console_phone/phone.py#L91): what the agent and the person can do.
- [`def fill`](../phone/console_phone/phone.py#L314): where a password goes in, and what is checked first.
- [`def _typed`](../phone/console_phone/phone.py#L504): which kind of field a person typed in.
- [`class ReadScreen`](../phone/reader/ReadScreen.java#L19): the reader for screens that move.
- [`def veil` in `screen.py`](../phone/console_phone/screen.py#L109): takes secrets out of what is read.
- [`The requests` in the README](../phone/README.md#L139): every request and every refusal.
- [`live_test.py`](../phone/tests/live_test.py#L6): nineteen checks on a real Android, with a pretend maker's app.

## How sure this is

The rules were read in the code, and the nineteen checks passed on a real Android both ways of running it. Two makers'
apps were installed from Google Play and opened, and their first screens were read. A person signed in to
Lutron's, and a light in a real house was then switched on and off from the cloud, going by what the app said. It
needed no way into the home's network. Console's side was tried against the service with a pretend Android under it:
signing in, keeping the password, and signing in again with it. Then it was tried over the internet with a real Android on
a rented machine: a person's sign-in to the pretend app, the password kept, and its lamp switched. On that one a kept
password hasn't been filled in again from the vault yet. The claims about where it could live come from trials
on 2026-12-31 where the table says tried, and from reading otherwise.

## See also

- [What has been tried](what-has-been-tried.md)
- [Keeping things small](keeping-things-small.md), if it ever moves to the board
