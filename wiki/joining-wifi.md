# Joining Wi-Fi

[The board](the-board.md) has to be online before it can download anything, so joining Wi-Fi comes early in
[the install](the-install.md). The stage is built so that the password goes from the person straight to the board.

## How it works

The board uses [NetworkManager](https://networkmanager.dev), through its command `nmcli`.

1. If the board is already online, the stage says so and stops.
2. With no network name, it lists the networks the board can see and stops with the command to run.
3. With a name, it checks that the board can see that network. This comes before any prompt, so a typing mistake
   never leads to a password. From reading the code, a hidden network would be refused here too.
4. It checks that [a person is at the keyboard](claude-and-the-person.md), and stops if not.
5. It asks the board whether its user may join networks. Only if not does it use `sudo`.
6. The board itself asks for the Wi-Fi password. The script never sees it: see [Secrets](secrets.md).

**Why `sudo` isn't a fallback.** If it were tried after any failure, a mistyped Wi-Fi password would lead to a
second prompt, for the board's own password. On a new board that prompt asks for a *new* password. Someone could
easily type their Wi-Fi password there.

## It can report failure too early

The stage checks for the internet once, straight after joining. The connection may need a moment more, so it can
say the board isn't online when the join worked. If the board printed `successfully activated`, run the
[status report](status-report.md) before trying again.

## In the code

- [`stage_wifi` in `setup-chip.sh`](../setup-chip.sh#L39)
- [`seen`](../setup-chip.sh#L50): the check on the name.
- [`network-control`](../setup-chip.sh#L56): whether `sudo` is needed.
- [`nmcli --ask`](../setup-chip.sh#L63): the join, with the prompt on the board.
- [`nmcli connection delete` in `reset-chip.sh`](../reset-chip.sh#L79): [the wipe](the-wipe.md) forgetting saved
  networks.

## How sure this is

It joined from a wiped board on 2026-12-02, according to the manual, and the early failure message was seen in
that run. On that board `sudo` wasn't needed, so that path is untested as far as the notes say.

## See also

- [Reaching the board](reaching-the-board.md), for what "online" means here
