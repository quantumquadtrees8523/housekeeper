# Secrets

Setting up a house involves several passwords and tokens (long keys that let a program act as someone). The rule
is that the person types each one, straight to the thing that needs it. Claude never asks for, sees or stores one.

## What there is

| Secret | Opens | Kept |
|---|---|---|
| Wi-Fi password | the home network | on the board, saved when [joining](joining-wifi.md) |
| Board password | administrator commands on [the board](the-board.md) | with the person |
| Home Assistant login | the house's page and app | with the person |
| Setup token | the whole house, for the [setup helper](setup-helper.md) | in the Mac's Keychain, until setup ends |
| Hub token | the whole house, for [the hub](the-hub.md) | on the board, in `~/console-hub.env` |
| Claim code | [claiming the house](claiming-a-house.md) | shown in Home Assistant until used |
| SSH key | the board, [over Wi-Fi](ssh-over-wifi.md) | on the Mac, with a passphrase |

## How they stay out of sight

A secret can leak in more places than the screen, and each has its own answer:

1. **The conversation.** Whatever Claude runs, Claude can read. So stages that ask for a password refuse to run
   unless a person is at a real terminal.
2. **The script.** The question comes from the board, not the script, so the script only passes it through.
3. **The list of running programs.** Other programs can read a command's arguments. So tokens travel as input,
   never as part of a command.
4. **Files.** The hub's token file can be read only by its owner. It is written to a temporary file and then
   renamed, so a half-written one is never used.
5. **Logs.** The hub logs its claim code, so the manual's log check hides it.

The hub's token is also tried on [Home Assistant](home-assistant.md) before it is saved. A wrong paste fails
straight away, and any older token stays.

## An exception, for test boards

On a board used only for testing, whose owner has agreed, the manual lets Claude create an account and a token.
The password goes in a private file on the Mac, and the token stays on the board. This is never for a house
someone lives in.

## In the code

- [`read -rs` in `lib/board-hub-token.sh`](../lib/board-hub-token.sh#L17): asks without showing.
- [`printf` piped to `curl`](../lib/board-hub-token.sh#L24): tests the token without putting it in a command.
- [`-t 0` in `setup-chip.sh`](../setup-chip.sh#L52): insists on a person.
- [`Your password sheet` in the manual](../manual/MANUAL.md#L110)

## How sure this is

The handling was read in the code, and the hub's script has saved a real token on a board. The Keychain route
hasn't been used with an owner's real token.

The hub may also need a GitHub token to download its image. [Docker](https://www.docker.com) keeps that one
unencrypted, and [the wipe](the-wipe.md) leaves it behind.

## See also

- [Claude and the person](claude-and-the-person.md)
- [Nothing about one house](house-neutral.md): private details that aren't secrets
