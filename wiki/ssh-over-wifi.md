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
3. It checks whether housekeeper has already turned SSH on. If so, it goes no further, as described
   [below](#running-ssh-twice).
4. The Mac adds its public key, if the board doesn't have it. This does nothing yet, because SSH is off.
5. The person types the board's password, and a script on the board takes over. It stops if SSH is already set up.
6. The script writes the settings, then asks SSH what it would *really* use. Another file could override them, so
   every setting that matters is compared with that answer before SSH starts.
7. The Mac reads the board's identity over the cable and saves it. Later connections are checked against it, so
   the Mac never has to trust whatever answers on Wi-Fi.

## If turning it on fails

The script on the board turns SSH back off. The Mac then has to decide whether to take its key off again:

1. A reported failure doesn't prove SSH is off: the cable can drop just after SSH came on.
2. If SSH did come on, that key is the only way in. So the Mac asks the board, and unless the answer is a clear
   "off", it leaves the key.
3. The key may also have been there before this run. So the Mac removes it only if this run added it.

## Turning it off

`ssh-off` stops SSH, removes the settings and takes off only the keys housekeeper added. It works even if the
Mac's key is lost. [The wipe](the-wipe.md) doesn't do this, so `ssh-off` comes first. The manual's wipe removes
the key but leaves SSH running, so a later setup has to run `ssh-off` and then `ssh`.

## Running `ssh` twice

Before it adds a key, `ssh` reads the state of SSH from the board, which needs no password. What it does next
depends on the answer:

| On the board | What `ssh` does |
|---|---|
| housekeeper's settings aren't there | turns SSH on, as above |
| SSH is on, and this Mac's key is there | leaves the board alone and prints how to connect |
| SSH is on, but the key is missing | stops, and says to run `ssh-off` and then `ssh` |
| The settings are there, but SSH isn't running or won't start with the board | stops, with the same advice |
| No clear answer | stops, and says to check the cable |

In the second case it also saves the board's identity on the Mac, if the Mac's copy is missing or different. No
password is involved, so Claude can run it, which makes it a way to look up the connection command.

## In the code

- [`stage_ssh` in `setup-chip.sh`](../setup-chip.sh#L145) and
  [`stage_ssh_off`](../setup-chip.sh#L178)
- [`ssh_state`](../setup-chip.sh#L127): off, on or partly. It repeats the settings file's path from
  `lib/board-ssh.sh`, so the two have to be kept in step.
- [`ssh_ready`](../setup-chip.sh#L133): saves the identity and prints how to connect.
- [`remove_board_key`](../setup-chip.sh#L118): takes off only housekeeper's keys.
- [`SETTINGS` in `lib/board-ssh.sh`](../lib/board-ssh.sh#L12): the settings file, read before others.
- [`used`](../lib/board-ssh.sh#L85): asking SSH what it would really do.

## How sure this is

Turning it on ran once on a real board, and its sign-in and refusals were checked over Wi-Fi. `ssh-off`, and SSH
after a restart, are untested. Running `ssh` again, and what the Mac does after a failure, were tested only with a
stand-in for [`adb`](https://developer.android.com/tools/adb), according to the README, and not on a board.

## See also

- [Secrets](secrets.md)
- [Changing things safely](changing-things-safely.md)
