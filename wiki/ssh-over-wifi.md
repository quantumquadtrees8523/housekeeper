# SSH over Wi-Fi

SSH ([OpenSSH](https://www.openssh.com)) is a way to run commands on another computer over a network. Here it is
an optional second way into [the board](the-board.md), for when [the USB connection](reaching-the-board.md)
drops.

## How it is kept narrow

It opens a door on the home network, so the settings allow as little as possible:

- **A key only.** Passwords are refused.
- **One user**, `arduino`, and never root.
- **Private IPv4 addresses only**, which are the ranges home networks use.
- **No forwarding**, so it can't be used as a tunnel to other machines.

## How turning it on works

1. The person makes a key used for this board alone, with a passphrase.
2. The Mac checks that the board holds no one else's key, since turning SSH on would let that key in too.
3. The Mac adds its public key. This does nothing yet, because SSH is off.
4. The person types the board's password, and a script on the board takes over. It stops if SSH is already set up.
5. The script writes the settings, then asks SSH what it would *really* use. Another file could override them, so
   every setting that matters is compared with that answer before SSH starts.
6. The Mac reads the board's identity over the cable and saves it. Later connections are checked against it, so
   the Mac never has to trust whatever answers on Wi-Fi.

If the script fails, it turns SSH back off and the Mac takes its key off the board.

## Turning it off

`ssh-off` stops SSH, removes the settings and takes off only the keys housekeeper added. It works even if the
Mac's key is lost. [The wipe](the-wipe.md) doesn't do this, so `ssh-off` comes first. The manual's wipe removes
the key but leaves SSH running, so a later setup has to run `ssh-off` and then `ssh`.

## Running `ssh` twice

From reading the code, running `ssh` when it is already on would lock the key out:

1. The Mac's stage doesn't check whether SSH is already on.
2. The board's script finds its own settings file and stops with an error.
3. The Mac treats any error as "SSH wasn't turned on" and removes its key.
4. SSH is still running, but now accepts no key.

`ssh-off` and then `ssh` should repair it. This differs from the README, which says every stage can be run again.

## In the code

- [`stage_ssh` in `setup-chip.sh`](../setup-chip.sh#L121) and
  [`stage_ssh_off`](../setup-chip.sh#L141)
- [`remove_board_key`](../setup-chip.sh#L117): takes off only housekeeper's keys.
- [`SETTINGS` in `lib/board-ssh.sh`](../lib/board-ssh.sh#L12): the settings file, read before others.
- [`used`](../lib/board-ssh.sh#L85): asking SSH what it would really do.

## How sure this is

Turning it on ran once on a real board, and its sign-in and refusals were checked over Wi-Fi. `ssh-off`, and SSH
after a restart, are untested. The lock-out above was reasoned from the code, not seen.

## See also

- [Secrets](secrets.md)
- [Changing things safely](changing-things-safely.md)
