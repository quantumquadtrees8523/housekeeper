# Network settings

[Home Assistant](home-assistant.md) has to be told to trust [the hub](the-hub.md) when it says who is asking.
This takes two settings, and recent versions drop them unless someone confirms them within five minutes.

## Why they are needed

1. The hub passes requests from [Console](console.md)'s site to Home Assistant, from the same board.
2. So every request appears to come from the board itself.
3. The hub adds the real sender's address to each one. Anybody could add a false address, so Home Assistant
   ignores this by default.
4. `use_x_forwarded_for` tells it to read that address, and `trusted_proxies` says whose word to take. Only the
   board's addresses for itself, `127.0.0.1` and `::1`, are listed.

These belong to Home Assistant's [HTTP integration](https://www.home-assistant.io/integrations/http/).

## The five-minute limit

The [starting configuration](starting-configuration.md) carries the settings in an `http:` block. According to the
manual, version 2026.11 treats that block with care, because a bad network setting can lock everyone out:

1. At first start it copies the block into its own storage as *pending* and tries it.
2. It waits five minutes for someone to confirm.
3. On a new board nobody can, because confirming needs an account and a token.
4. So it drops the settings and restarts. The browser shows "Connection lost".

The fix depends on timing. Inside the five minutes, confirming is enough. Later, the settings are sent again,
Home Assistant restarts, and then they are confirmed.

Once they are *stable*, the old block does nothing except cause a warning, so it is removed from the board's copy.
It stays in `box/`, because a new board copies from there.

## Two descriptions of the same step

`CLAUDE.md` says to look in Home Assistant's stored settings for the *stable* values before removing the block. It
doesn't mention the five minutes or how to confirm. The manual explains both, and its
[setup helper](setup-helper.md) has a command for each. Neither removes the block before the stable settings are
seen.

## In the code

- [`http:` in `configuration.yaml`](../box/homeassistant/configuration.yaml#L14): the block.
- [`http-apply` in `manual/tools/ha.py`](../manual/tools/ha.py#L235): sends the settings again.
- [`http/config/promote`](../manual/tools/ha.py#L231): confirms them.
- [`shutil.copy2` in `remove_http_block.py`](../manual/tools/remove_http_block.py#L8): keeps a copy, then removes
  the block.
- [`Fix the network settings` in the manual](../manual/MANUAL.md#L310)

## How sure this is

Both routes ran on a real board, according to the manual: confirming in time, and sending again. How Home
Assistant behaves inside is the manual's account, not something read in its code. A later version may differ.

## See also

- [The install](the-install.md)
