# Set up a fresh Arduino house

This manual takes a wiped Arduino UNO Q (4 GB) to a working house: Home Assistant, Sunrise, Console, the
devices Sunrise finds by itself, and (optionally) the hub that links it to Console's site. It is written
to be followed by a person and a new Claude Code session together. Follow it in order. Don't skip a step.

**Nothing in it is about one particular home.** It names no address, device, room or brand of yours. The
agent learns the house with Sunrise's own tools, and `manual/tools/check_neutral.sh` fails if a
house-specific detail is written back in.

Written 2026-12-01. Rewritten 2026-12-02 after a full run from a blank board.

---

## 0. Read this first

### 0.1 How to start

1. Plug the Arduino into the Mac with a **USB-C data cable** (a charge-only cable won't work).
2. Open the **Terminal** app on the Mac and run these two lines:

```bash
cd ~/projects/housekeeper
```

```bash
claude
```

3. Paste this as your first message. Change nothing unless you want to allow less.

> Follow `manual/MANUAL.md` from the top, in order, to set up my Arduino. You may run its commands,
> download the versions it names, install them on the Arduino, and add the lights and speakers Sunrise
> finds that need nothing but a yes, without asking me. Never switch, dim or play anything. Change
> nothing on any other Home Assistant on my network. Where this folder's CLAUDE.md says something
> different, follow the manual. Stop only at the steps marked [YOU].

This message is where the permission comes from. The manual by itself gives Claude none.

### 0.2 Who does what

| Mark | Meaning |
|---|---|
| **[YOU]** | Only a person can do this: passwords, tokens, sign-ins. |
| **[CLAUDE]** | Claude runs it and checks the result before going on. |

### 0.3 Rules for Claude

1. **No device changes.** Don't call Sunrise's `act`, `routine`, `fix_device` or `registry_edit`, any
   `light`, `switch`, `scene`, `script` or `media_player` service, or an automation trigger. Use
   `manual/tools/ha.sh`: it has no command that switches a device.
2. **Check the bulbs** with `manual/tools/bulb_states.py` before and after every step that touches
   devices (steps 11 and 12). Compare with the earlier reading. If a bulb changed, stop and say which.
   Another Home Assistant on the same network may control the same bulbs and run its own routines, and
   people use their lights, so also check whether one of those explains it.
3. **Never type, print, read or store a password or token.** The person types them into the Terminal
   app or the web page.
4. **Any other Home Assistant on the network is not yours to change.** Don't sign in to it, don't add
   its services to this house, and don't copy its names, rooms, routines or device lists into this one.
5. **No house-specific instructions.** Don't work from a list of addresses, device names, rooms or
   brands written down beforehand, here or anywhere else. Find what is there with Sunrise's `discovered`
   tool and its skills, and leave names and rooms to Sunrise's welcome with the owner (step 14).
6. One step, then its check. If a step fails twice, try a different route. After 5 failed tries, stop
   and report what each try did.
7. **Placeholders.** `BOARD-SERIAL` is the board's USB serial and `BOARD-ADDRESS` its address on the
   network. Both are printed by `./setup-chip.sh` (step 2 and step 3). Replace them with this board's
   values in every command before you run it or hand it to the person. `SUNRISE-COMMIT` is chosen in
   step 10.

### 0.4 What has been tested

| Steps | Status on 2026-12-02 |
|---|---|
| 1, 2 (Mac, board) | Run on a UNO Q more than once. |
| 3 (Wi-Fi) | **Run from a wiped board on 2026-12-02: it joined.** The script then printed `STOP: The board still isn't online` although the join had worked (it checks too soon); `./setup-chip.sh` showed the board online a moment later. |
| 4 (storage) | Moved once, on 2026-11-29. Two wipes since did not undo it. |
| 5 (SSH) | Turning SSH on ran once. **`ssh-off` has never run on a real board.** |
| 6 (base) | Run from a blank board on 2026-12-02. |
| 7 (account screens) | Walked through on a throwaway copy of Home Assistant 2026.11.3 on the Mac; the screenshots come from that copy. On 2026-12-02 the account was made the test way instead (0.7). |
| 8 (token in Keychain) | The helper's piping was tested with a deliberately wrong token. **Never with an owner's real stored token.** On 2026-12-02 the test way was used (0.7). |
| 9 (network settings) | Run on the Arduino both ways: confirmed inside the first 5 minutes with `http-confirm` alone and no restart (2026-12-02), and sent again with a restart (2026-12-01). The old block was removed on the board. |
| 10, 13 (Sunrise, Console) | Run on the Arduino on 2026-12-02: both copied in, one restart for both, all three entries loaded. |
| 11, 12 (discovery) | Run on the Arduino on 2026-12-02, agent-led: Sunrise's skills read, two or three searches, one `accept_many`, every bulb reading the same before and after. Nothing was switched. The one-line listing in 11.4 and the address test in 11.5 were written afterwards and haven't been run as written. |
| 14 (welcome) | **Not run.** It needs the owner's answers and Claude connected to the house. |
| 15 (hub) | Built on the board from source and connected to Console's site, unclaimed, on 2026-12-02. **The command lines in step 15 were written from that run afterwards and haven't been replayed as written. The claim has never run from this manual.** |
| 16 (add-ons) | **Never run on the Arduino.** Only checked that builds for its chip exist. |
| 18 (wipe) | Run on 2026-12-01, with `--yes` after the owner asked for the wipe. 18.2 now reads the image's name from the container instead of naming a version; that form hasn't been run. |

Still untested anywhere: the Home Assistant app on a phone, a real `ssh-off`, and reading the owner's
own token from the Keychain.

### 0.5 What this sets up, and what it leaves alone

The Arduino has 3.6 GB of memory, and its own system uses part of it.

| Thing | On the Arduino after this manual | Where |
|---|---|---|
| Home Assistant | The version in `versions.env` (2026.11.3 when this was written) | Step 6 |
| Sunrise | The commit that has the working device search (chosen in step 10) | Step 10 |
| Model Context Protocol Server | Added | Step 10 |
| Console | v0.19.0 | Steps 10 and 13 |
| Lights, speakers and other devices | Whatever Sunrise's search finds that needs only a yes | Steps 11 and 12 |
| Names, rooms, routines | **Not set here.** Sunrise's welcome does them with the owner. | Step 14 |
| Console hub | Optional, built on the board | Step 15 |
| Speech and music add-ons | Optional, and they may not fit in memory | Step 16 |
| HTTPS on the board's own address | **Not set up.** | none |
| Your own sign-ins (cloud accounts, music services, phone apps, calendars) | **Yours to add later.** | none |
| Anything from another house (its layout, history, passwords, tokens, backups) | **Never copied.** | none |

### 0.6 Your password sheet

**Write these down on paper or in your password manager as you create them.** Claude never sees them
and can't recover them.

| What | What it opens | Made in |
|---|---|---|
| Wi-Fi password | Your home network | You already have it |
| Board password | `sudo` on the Arduino itself. Not the same as any other password here. | Step 4 or 5, if asked |
| Home Assistant username and password | The house's web page and app | Step 7 |
| Token `claude-setup` | Full admin access to this house for scripts. Stored in the Mac's Keychain. | Step 8 |
| Token `console-hub` | Full admin access for the hub. Stored on the Arduino in `~/console-hub.env`. | Step 15 |
| Your Google account | Signing in to Console's site, where the house is claimed | Step 15 |

### 0.7 Test boards only (optional)

Everything above is the real path: the owner makes their own account (step 7) and token (step 8).

On a board used only for testing, and only when its owner has said so in that conversation, Claude may
instead:

1. Make one test owner through Home Assistant's own first-setup (onboarding) API, from inside the
   container at `127.0.0.1`, with a made-up name and location and a generated password.
2. Save the username and password in a file only the Mac's user can read (mode 600), beside the board's
   record, saying what each value is. Never print them.
3. Make a 30-day token for that user and keep it only on the board, at `/config/.test-token` inside the
   Home Assistant container (root, mode 600).
4. Use `manual/tools/ha-test.sh` wherever this manual says `manual/tools/ha.sh`. It takes the same
   commands and reads the token on the board, so nothing is needed from the Keychain. Steps 7 and 8 are
   then skipped, and the hub's token in step 15 can be made the same way.

Never do this on a house someone lives with. A wipe (step 18) removes all of it.

---

## 1. Prepare the Mac — [CLAUDE]

```bash
./setup-chip.sh mac
```

It installs `adb` (the tool that talks to the board over USB) and the Claude Code plugins, if missing.

**Check:** every line says "already here" or "already added/installed", or it ends with `done.`
If it **installed a plugin**, **[YOU]** quit Claude Code, start it again and say "carry on".

## 2. Check the board is seen — [CLAUDE]

```bash
./setup-chip.sh
```

This changes nothing. It prints what is done and what is next. Believe it over this manual if they differ.

**Check:** a heading `The board (…)` appears, with the board's serial in the brackets. That serial is
`BOARD-SERIAL` from here on. If it says "not found over USB": **[YOU]** use a
different cable or Mac port, wait a minute, and run it again. The cable may be the board's only power,
so unplugging it cuts the power.

## 3. Join Wi-Fi

**[CLAUDE]** List the networks the board can see:

```bash
./setup-chip.sh wifi
```

It ends with `STOP: Run this yourself…`. That is expected.

**[YOU]** In the **Terminal app** (not Claude's panel), run this with your own network's name between
the quotes, exactly as the list shows it:

```bash
cd ~/projects/housekeeper && ./setup-chip.sh wifi "YOUR NETWORK NAME"
```

Type the **Wi-Fi password** when the board asks. Nothing shows while you type. Don't type anything before
the `Password` prompt appears: keys pressed early are shown on screen.

**Check:** the board prints `successfully activated`. The script may still end with
`STOP: The board still isn't online`: it checks a moment too soon. **[CLAUDE]** runs `./setup-chip.sh`
and reads the board's address there. That address is `BOARD-ADDRESS` from here on. Only if
`./setup-chip.sh` also says the board is offline does the person run the Wi-Fi command again.

## 4. Docker's storage (4 GB UNO Q only)

**[CLAUDE]** Run `./setup-chip.sh` and find the line `Docker: yes, storage at …`.

- If it says `/home/arduino/.docker-data`, **this step is done. Go to step 5.** A wipe does not undo it.
- If it says `/var/lib/docker` (a board that has been fully reflashed):
  1. **[YOU]** In the Terminal app: `cd ~/projects/housekeeper && ./setup-chip.sh storage`. Type the
     **board password**. A new board makes you set a new one first. It takes a few minutes. Don't unplug.
  2. **[YOU]** Restart the board: `adb -s BOARD-SERIAL shell -t "sudo systemctl reboot"`
  3. **[CLAUDE]** After about two minutes, run `./setup-chip.sh` and check the storage path again.

## 5. SSH over Wi-Fi (optional: skip it unless USB keeps dropping)

Everything in this manual works over USB. If you skip this, go to step 6.

After a wipe made by this manual's step 18, SSH is still **switched on** but **no key is accepted**.
Turning it on again therefore takes two commands, both **[YOU]** in the Terminal app, both asking for
the board password:

```bash
cd ~/projects/housekeeper && ./setup-chip.sh ssh-off
```

```bash
cd ~/projects/housekeeper && ./setup-chip.sh ssh
```

`ssh-off` has never been run on a real board. If it fails, stop, keep using USB, and report the error.

## 6. Install Home Assistant — [CLAUDE]

```bash
./setup-chip.sh base
```

The first download is large and takes several minutes. Run it in the background.

**Check:** it ends with `Home Assistant is up: http://BOARD-ADDRESS:8123`.

> **You may see one restart.** About 5 minutes after its first start, Home Assistant restarts itself
> and the web page says **Connection lost. Reconnecting…**. Wait a minute and reload the page. Step 9
> explains why and fixes it. If you reach step 9 inside those 5 minutes, the restart never happens.
>
> ![Connection lost during first setup](images/07-connection-lost.jpg)

## 7. Create your account — [YOU]

In a browser, open **http://BOARD-ADDRESS:8123** (the address from step 6).

**7.1** Press **Create my smart home**.

![Welcome screen](images/01-welcome.jpg)

**7.2** Type your **Name**, **Username** and **Password** twice. **Write the username and password on
your password sheet now.** Press **Create account**.

![Create user](images/02-create-user.jpg)

**7.3** Search your address or drag the house marker. Press **Next** (scroll down to see it).

![Home location](images/03-home-location.jpg)

**7.4** Choose your **Country**. Press **Next**.

![Country](images/04-country.jpg)

**7.5** Leave all four switches off unless you want to share data. Press **Next**.

![Analytics](images/05-analytics.jpg)

**7.6** If a page listing found devices appears, **don't add any**. Press **Finish**.

![All set](images/06-all-set.jpg)

**7.7** Tell Claude "done". **[CLAUDE]** runs `./setup-chip.sh` and checks for `an account exists: yes`.
Don't search for or add any device before this check passes: until setup is finished, Home Assistant
can add some devices without asking.

If you see the sign-in page later, use the account from 7.2:

![Sign in](images/11-sign-in.jpg)

## 8. Give the setup a token

A **long-lived access token** is a key that lets scripts act as you. You make it, and you paste it into
the Mac's Keychain. Claude never sees it.

**8.1 [YOU]** In Home Assistant, click your **name** (bottom left), then the **Security** tab. Scroll to
the bottom, to **Long-lived access tokens**, and press **Create token**.

![Long-lived access tokens](images/08-long-lived-tokens.jpg)

**8.2 [YOU]** Name it `claude-setup`, press **Create token**, and **copy** the long string. It is shown
only once.

![Token name](images/09-token-name.jpg)

**8.3 [YOU]** In the **Terminal app**, run:

```bash
"$(ls -d ~/.claude/plugins/cache/sunrise/connect-to-box/*/skills/connect-to-box/scripts/box-secret | tail -1)" set ha-token-home
```

At the prompt, paste the token and press Return. Nothing shows. It must end with `stored ha-token-home`.
**Don't paste the token into the Claude chat.** The name is `ha-token-home` on purpose: `ha-token` may
belong to another house.

**8.4 [CLAUDE]** Check it:

```bash
manual/tools/ha.sh check
```

**Check:** `"version"` is the one step 6 installed and `"state": "RUNNING"`. If it says
`Home Assistant refused the token`, don't retry: **[YOU]** make a new token and repeat 8.3.

## 9. Fix the network settings — [CLAUDE]

**Why:** the starting configuration holds settings the hub needs. Home Assistant 2026.11 tries them,
waits 5 minutes for someone to confirm, then throws them out and restarts. Nobody can confirm before an
account and token exist.

**9.1** Look:

```bash
manual/tools/ha.sh http-status
```

Then take exactly one of these three routes:

- **Already done:** `stable.trusted_proxies` lists `127.0.0.1/32` and `::1/128`. Skip to 9.4.
- **Inside the first 5 minutes:** `active` is `pending` and `pending.error` is `null`. The settings are
  being tried right now and only need a yes. Skip 9.2. Run 9.3 at once. **No restart is needed.**
- **Too late:** anything else (for example `pending.error` is `not_promoted`). Do 9.2, then 9.3.

**9.2** (Only on the "too late" route.) Send the settings again. **Home Assistant restarts.**

```bash
manual/tools/ha.sh http-apply
```

Wait until `manual/tools/ha.sh check` says `RUNNING` again (about a minute). **You then have 5 minutes**
for 9.3.

**9.3** Confirm:

```bash
manual/tools/ha.sh http-confirm
```

**Check:** it prints `confirmed`, `"active": "stable"`, `trusted_proxies` with both addresses, and
`"pending": null`. If it was too late, do 9.2 and 9.3 again.

**9.4** Remove the old block, which Home Assistant now ignores and warns about. This keeps a copy first,
then checks the configuration. Do this only after 9.3 passed.

```bash
adb -s BOARD-SERIAL push manual/tools/remove_http_block.py /tmp/remove_http_block.py
```

```bash
adb -s BOARD-SERIAL shell 'docker cp /tmp/remove_http_block.py homeassistant:/tmp/ && docker exec homeassistant python3 /tmp/remove_http_block.py && docker exec homeassistant python3 -m homeassistant --script check_config -c /config'
```

**Check:** `removed the http: block` and no errors from the configuration check.

## 10. Install Sunrise, and copy Console in — [CLAUDE]

Both are copied onto the board here and share **one restart**. Console is only switched on in step 13.

**Why not the Marketplace (Home Assistant's add-on store)?** It installs Sunrise's newest *release*, and
it needs the owner's own clicks and GitHub sign-in. This installs one exact commit instead. The
trade-off: the Marketplace won't update a copy installed this way.

**10.1** Choose the Sunrise commit. Discovery in step 11 needs the commit whose device search hears
every reply. When this was written that fix was pull request 36, **not merged**, and its head was
`c2162dd019864e16481a20825f11c8a236a7fa94`. Look at where things stand now:

```bash
gh pr view 36 --repo quantumquadtrees8523/sunrise --json state,headRefOid,mergeCommit
```

```bash
gh release list --repo quantumquadtrees8523/sunrise --limit 3
```

- `state` is `MERGED`: `SUNRISE-COMMIT` is `mergeCommit.oid`. If a release newer than 0.7.1 is also
  listed, tell the person the Marketplace could install it instead and let them choose.
- `state` is `OPEN`: `SUNRISE-COMMIT` is `headRefOid`. Tell the person it is unmerged code.
- `state` is `CLOSED`: stop and ask the person which commit to use.

Use the full 40-character value. Never merge the pull request yourself.

**10.2** Download Sunrise into a new, empty folder:

```bash
rm -rf /tmp/sunrise-dl && mkdir /tmp/sunrise-dl && curl -sSfL https://github.com/quantumquadtrees8523/sunrise/archive/SUNRISE-COMMIT.tar.gz -o /tmp/sunrise-dl/sunrise.tar.gz && tar -xzf /tmp/sunrise-dl/sunrise.tar.gz -C /tmp/sunrise-dl --strip-components=1 && ls /tmp/sunrise-dl/custom_components/sunrise/manifest.json
```

**10.3** Copy it to the Arduino:

```bash
adb -s BOARD-SERIAL shell 'rm -rf /tmp/sunrise' && adb -s BOARD-SERIAL push /tmp/sunrise-dl/custom_components/sunrise /tmp/sunrise
```

```bash
adb -s BOARD-SERIAL shell 'docker exec homeassistant sh -c "mkdir -p /config/custom_components && test ! -e /config/custom_components/sunrise" && docker cp /tmp/sunrise homeassistant:/config/custom_components/sunrise && rm -rf /tmp/sunrise && docker exec homeassistant ls /config/custom_components/sunrise/manifest.json'
```

**Check:** it prints the path to `manifest.json`.

**10.4** Download Console v0.19.0 and copy it in the same way. Copying the files changes nothing yet:

```bash
rm -rf /tmp/console-dl && mkdir /tmp/console-dl && curl -sSfL https://github.com/quantumquadtrees8523/console-integration/archive/refs/tags/v0.19.0.tar.gz -o /tmp/console-dl/console.tar.gz && tar -xzf /tmp/console-dl/console.tar.gz -C /tmp/console-dl --strip-components=1 && ls /tmp/console-dl/custom_components/console/manifest.json
```

```bash
adb -s BOARD-SERIAL shell 'rm -rf /tmp/console' && adb -s BOARD-SERIAL push /tmp/console-dl/custom_components/console /tmp/console
```

```bash
adb -s BOARD-SERIAL shell 'docker exec homeassistant test ! -e /config/custom_components/console && docker cp /tmp/console homeassistant:/config/custom_components/console && rm -rf /tmp/console && docker exec homeassistant ls /config/custom_components/console/manifest.json'
```

**Check:** it prints the path to Console's `manifest.json`.

**10.5** Restart once, then wait until `check` says `RUNNING`:

```bash
manual/tools/ha.sh restart
```

```bash
manual/tools/ha.sh check
```

**10.6** Add Sunrise, then the MCP Server (how an AI agent talks to Home Assistant):

```bash
manual/tools/ha.sh add sunrise
```

```bash
manual/tools/ha.sh add mcp_server
```

**Check:** each prints `"state": "loaded"`. Then:

```bash
manual/tools/ha.sh entries
```

```bash
manual/tools/ha.sh tool list_skills
```

In the web page, **Settings → Devices & services** now shows **Sunrise** and **Model Context Protocol**:

![Integrations](images/10-integrations.jpg)

## 11. Learn what is in the house — [CLAUDE]

The agent finds the devices itself. Nothing here says what your home has.

**11.1** Read how Sunrise wants a new house learned. Read both, and follow them wherever they don't
conflict with the rules in 0.3 (this helper can't rename, move or switch anything, on purpose):

```bash
manual/tools/ha.sh tool get_skill '{"name":"welcome"}'
```

```bash
manual/tools/ha.sh tool get_skill '{"name":"learn-the-house"}'
```

If `list_skills` in 10.6 showed another skill for finding devices, read that one too.

**11.2** Read every bulb directly, **before** anything. Keep this output.

```bash
python3 manual/tools/bulb_states.py "$(adb -s BOARD-SERIAL shell 'ip -4 -o addr show wlan0' </dev/null | awk '{print $4}' | cut -d. -f1-3)"
```

The part in `$( )` is the first three numbers of the board's own address, so the reading covers the
network the board is on. It only reads. This tool knows one maker's local protocol; bulbs of other
makes don't answer it, and for those `manual/tools/ha.sh lights` (after step 12) is the reading. Some
bulbs may be on because someone is using them. That's fine: the rule is that **nothing changes**.

**11.3** Search:

```bash
manual/tools/ha.sh tool discovered '{"op":"search"}'
```

Repeat it until **two searches in a row** return an empty `"new"` list, with at most 10 searches. With
the right Sunrise commit, two or three searches find everything that answers. If every search keeps
finding just one more device, the copy of Sunrise lacks the search fix: go back to 10.1.

Home Assistant also searches by itself every few minutes, so a device can appear later.

**11.4** List what is waiting, one line each:

```bash
manual/tools/ha.sh tool discovered '{"op":"list"}' | python3 -c 'import json,sys; [print(r["flow_id"], "|", r["integration_name"], "|", r["device"], "| found by", r["source"], "| needs", r["needs"]["kind"]) for r in json.load(sys.stdin)["discovered"]]'
```

If that line fails to read the answer, run the first half alone (up to the `|`) and read the list as
it is printed.

**11.5** Sort every line into **add** or **leave**, by these rules and nothing else:

- **Add** a line when it `needs confirm` (just a yes) **and** it is something a person at home would
  expect to control: a light, a plug, a speaker.
- **Leave** anything that `needs` `sign_in`, `fields`, `choice` or a code. Those are the owner's, in
  step 14.
- **Leave** anything that belongs to another Home Assistant on the network: its own services (a bridge
  it offers to other systems, a music or voice server running beside it). To tell: if the line shows an
  address that isn't this board's, ask that address whether it is a Home Assistant, with
  `curl -s -o /dev/null -m 3 -w '%{http_code}' http://THAT-ADDRESS:8123/manifest.json`. If it prints
  `200`, leave everything at that address.
- **Leave** the board's own radios and the router. They aren't lights or speakers; the owner decides.
- **When unsure, leave it** and say why.

Show the person both lists, with the reason for each line left.

## 12. Add them — [CLAUDE]

The start message in 0.1 allows adding the "add" list from 11.5. Without that message, ask first.

Run one add command, with the `flow_id` of every line on the "add" list:

```bash
manual/tools/ha.sh tool discovered '{"op":"accept_many","flow_ids":["FIRST-FLOW-ID","SECOND-FLOW-ID"],"confirmed":true}'
```

**Check all four:**

```bash
manual/tools/ha.sh entries
```

```bash
manual/tools/ha.sh lights
```

```bash
manual/tools/ha.sh tool changes
```

```bash
python3 manual/tools/bulb_states.py "$(adb -s BOARD-SERIAL shell 'ip -4 -o addr show wlan0' </dev/null | awk '{print $4}' | cut -d. -f1-3)"
```

Every new entry says `loaded`, `changes` lists one change per device added (each can be undone later),
and the bulb reading matches 11.2 exactly.

If the person expected a device that didn't appear, report it. Don't power-cycle anything or press any
switch to find it.

## 13. Switch Console on — [CLAUDE]

Console's files were copied in step 10. Adding it switches it on.

**Tell the person first:** adding Console makes its dashboard the default page, and its **updates switch
starts on**, which lets Console's operator update the house once it is claimed.

```bash
manual/tools/ha.sh add console
```

**Check:** `"state": "loaded"`, and `manual/tools/ha.sh entries` lists `sunrise`, `mcp_server` and
`console` as `loaded`.

## 14. Names, rooms and routines: Sunrise's welcome — with the owner

**Nothing is named, placed or automated by this manual.** The setup helper can't rename a device, move
it to a room or save a routine, on purpose. Those are what the agent learns from the person who lives in
the house. Never fill them in from another house, a list, or a guess.

**14.1 [CLAUDE]** Read what the house looks like now and report it. This changes nothing:

```bash
manual/tools/ha.sh tool house_map
```

```bash
manual/tools/ha.sh tool audit
```

Report, in plain words: which devices were added, which have no room, which still carry the maker's
name, and which rooms arrived by themselves because a device reported its own. Leave them as they are.

**14.2 [YOU]**, later, when you have time to answer questions: connect Claude to this house (after
step 15, with `/console:connect`), then say **get started**. Sunrise's welcome walks the house with you:
it asks what each thing is called and where it is, adds what was left waiting in 11.5, and offers one
routine. Every change it makes can be undone.

This step has not been run from this manual (0.4).

**This is where the tested part ends, apart from the hub.** At this point the house has Home Assistant,
Sunrise, Console and the devices that were found.

## 15. The hub and the claim (optional)

The **hub** links the house to Console's site so you can reach it away from home.

**Read before you start:**

- The hub runs with **full root control of the Arduino**.
- Its published image is **private**. This manual doesn't download it: it **builds the hub on the board
  from its source**, so no GitHub token ever goes on the board.
- **A hub built this way can't update itself.** The hub's own update script starts by downloading the
  private image, which fails here. "Updates from Console's site" will not update this hub; to update it,
  repeat 15.3 to 15.5.

**15.1 [CLAUDE]** Ask: "Install the hub, with root-level control of the board?" Continue only on a yes.

**15.2 [YOU]** In Home Assistant, make a second long-lived token (like step 8) named `console-hub`.
**[CLAUDE]** Put the saving script on the board:

```bash
adb -s BOARD-SERIAL push lib/board-hub-token.sh /home/arduino/housekeeper/hub-token.sh && adb -s BOARD-SERIAL shell 'chmod 700 ~/housekeeper/hub-token.sh'
```

**[YOU]** In the Terminal app, run this and paste the `console-hub` token:

```bash
adb -s BOARD-SERIAL shell -t "bash ~/housekeeper/hub-token.sh"
```

It must end with `Saved. Home Assistant accepted the token.`

**15.3 [CLAUDE]** Get the hub's source on the Mac, into a new, empty folder. It lives in the
`console-relay` repository, in `hub/console`. If the Mac has no copy of that repository yet, make one
first with `gh repo clone quantumquadtrees8523/console-relay ~/projects/console-relay`.

```bash
rm -rf /tmp/console-hub-src && mkdir /tmp/console-hub-src && git -C ~/projects/console-relay fetch -q origin && git -C ~/projects/console-relay archive origin/main hub/console | tar -x -C /tmp/console-hub-src && git -C ~/projects/console-relay rev-parse --short origin/main
```

It prints the commit the hub is built from. Write it in the report. Then **read** the hub's own install
script before going on, and find its `docker run` line:

```bash
cat /tmp/console-hub-src/hub/console/update.sh
```

**15.4 [CLAUDE]** Copy the source to the board and build it there. The build takes a few minutes; run it
in the background.

```bash
adb -s BOARD-SERIAL shell 'rm -rf /tmp/console-hub-src' && adb -s BOARD-SERIAL push /tmp/console-hub-src/hub/console /tmp/console-hub-src
```

```bash
adb -s BOARD-SERIAL shell 'docker build -t console-hub:latest /tmp/console-hub-src && rm -rf /tmp/console-hub-src && docker images console-hub:latest'
```

**Check:** the last line lists `console-hub` with the tag `latest`.

**15.5 [CLAUDE]** Start it with the `docker run` line from the script you read in 15.3, and nothing
else from that script (no `docker pull`). When this was written that line was:

```bash
adb -s BOARD-SERIAL shell 'docker rm -f console-hub >/dev/null 2>&1; docker run -d --name console-hub --restart unless-stopped --network host --pid host --privileged --env-file "$HOME/console-hub.env" -v console-hub:/data -e CONSOLE_DATA=/data console-hub:latest'
```

If the line in the script differs, use the script's.

**Check, hiding the claim code** (a code in a log lets anyone claim the house):

```bash
adb -s BOARD-SERIAL shell "docker logs --tail 15 console-hub 2>&1 | sed -E 's/[A-Z0-9]{4}-?[A-Z0-9]{4}/[code hidden]/g'"
```

It must say `started` with a version, `signs owners and admins into Home Assistant: yes`,
`connected to wss://` and `not claimed yet`. Don't install `~/console-hub-update.sh`: it can't work here.

**15.6 [YOU]** Claim the house. Only you can: it needs your Google sign-in.

1. In Home Assistant, open the notifications (the bell). **Link this house to Console** shows the hub's
   code and a link that fills it in.
2. Follow that link, or open https://console-home.fly.dev, and press **Sign in with Google**.
3. In the claim box, leave the choice on **It's a new house**. An account that already has a house on
   Console gets this choice: a claimed box becomes a new, separate house unless you choose otherwise
   (Console's site, version 0.18.0 and later). So the same Google account is fine for several houses.
   Check the code, and press **Claim hub**.
4. To move between your houses later, open https://console-home.fly.dev/_console/switch.

**[CLAUDE]** After the person says it's claimed, run the log check from 15.5 again: the `not claimed`
line is gone.

## 16. Add-ons (optional, never run on the Arduino)

These run next to Home Assistant on bigger machines. All three have builds for the Arduino's chip.
**The Arduino may not have the memory.** Add one at a time. After each, run:

```bash
adb -s BOARD-SERIAL shell 'free -m; docker stats --no-stream --format "{{.Name}} {{.MemUsage}}"'
```

If less than about 400 MB is "available", remove the last one added.

Piper and Whisper take no password, so their ports are published on the board itself only (`127.0.0.1`),
where Home Assistant reaches them, and not to the rest of the network. That form (`-p 127.0.0.1:...`) was
written on 2027-01-01 and hasn't been run. Music Assistant has to be on the house's network to find
speakers, so it stays there.

**16.1 Piper (speech output).** About 75 MB while idle, measured on a PC.

```bash
adb -s BOARD-SERIAL shell 'docker run -d --name piper --restart unless-stopped -p 127.0.0.1:10200:10200 -v piper_data:/data rhasspy/wyoming-piper:2.5.0 --voice en_US-lessac-medium'
```

**[YOU]** Settings → Devices & services → Add integration → **Wyoming Protocol** → Host `127.0.0.1`,
Port `10200`.

**16.2 Whisper (speech input).** The `small.en` model uses about 1.2 GB on a PC. That is unlikely to
fit. A smaller model hears less well, so ask before using one.

```bash
adb -s BOARD-SERIAL shell 'docker run -d --name whisper --restart unless-stopped -p 127.0.0.1:10300:10300 -v whisper_data:/data rhasspy/wyoming-whisper:2.5.0 --model small.en --language en'
```

Add **Wyoming Protocol** again with Port `10300`.

**16.3 Music Assistant.** About 1.1 GB on a PC. If another Music Assistant already runs on the same
network, two of them can compete for the same speakers. Ask before adding it.

```bash
adb -s BOARD-SERIAL shell 'docker run -d --name music-assistant-server --restart unless-stopped --network host -v music_assistant_data:/data ghcr.io/music-assistant/server:2.10.14'
```

**To remove an add-on** (for example Piper): `adb -s BOARD-SERIAL shell 'docker rm -f piper && docker volume rm piper_data'`.
The wipe script doesn't know about Piper or Whisper, or Music Assistant's data, so remove them this way
before wiping.

## 17. Final check — [CLAUDE]

```bash
./setup-chip.sh
```

```bash
manual/tools/ha.sh entries
```

```bash
manual/tools/ha.sh lights
```

```bash
python3 manual/tools/bulb_states.py "$(adb -s BOARD-SERIAL shell 'ip -4 -o addr show wlan0' </dev/null | awk '{print $4}' | cut -d. -f1-3)"
```

Home Assistant's log is a file in its folder on the board. Count its error lines, show the last few, and
read the board's memory:

```bash
adb -s BOARD-SERIAL shell 'f=~/housekeeper/homeassistant/home-assistant.log; grep -c " ERROR " "$f"; grep " ERROR " "$f" | tail -5; free -m | sed -n 2p'
```

Report, in plain words:

- [ ] Home Assistant is running at the version step 6 installed, and the account exists.
- [ ] Network settings are confirmed (`manual/tools/ha.sh http-status`: `active` is `stable`).
- [ ] Sunrise (which commit), MCP Server and Console are `loaded`.
- [ ] What discovery found: what was added, and what was left and why (11.5).
- [ ] No bulb changed. Nothing was switched, renamed or moved.
- [ ] How many error lines the log has, and what each kind is.
- [ ] If step 15 was done: the hub's version and the commit it was built from, that it is connected,
      whether it is claimed, and that it can't update itself.
- [ ] Every secret created, **by name only**, and where each is stored.

**When you're done with setup:** **[YOU]** delete the `claude-setup` token (your name → Security →
Long-lived access tokens), and remove the Keychain copy:

```bash
"$(ls -d ~/.claude/plugins/cache/sunrise/connect-to-box/*/skills/connect-to-box/scripts/box-secret | tail -1)" rm ha-token-home
```

**To let Claude use the house day to day**, it connects through Console's site: after the claim in
step 15, run `/console:connect`. This manual doesn't set up HTTPS on the Arduino's own address. If this
Mac already has a `sunrise` or `console` connection for another house, don't change it: give this
house's connection a different name.

---

## 18. Wipe the Arduino again

**This erases the house and can't be undone.** Remove any add-ons first (end of step 16).

**18.1** This manual never signs the board in to GitHub. If someone did that another way, sign it out,
and they delete that token on GitHub. It is harmless if there was no sign-in:

```bash
adb -s BOARD-SERIAL shell 'docker logout ghcr.io'
```

**18.2** Home Assistant's files belong to the system's admin user, so the wipe script can't delete them
by itself. Stop the containers and hand the files back to the board's user:

```bash
adb -s BOARD-SERIAL shell 'img=$(docker inspect --format "{{.Config.Image}}" homeassistant); docker stop console-hub homeassistant 2>/dev/null; docker run --rm --network none --entrypoint chown -v /home/arduino/housekeeper:/t "$img" -R 1000:1000 /t'
```

**18.3** See what will be removed, then wipe. This also forgets the Wi-Fi.

```bash
DRY_RUN=1 ./reset-chip.sh
```

**[YOU]** In the Terminal app, and type the serial when asked:

```bash
cd ~/projects/housekeeper && ./reset-chip.sh
```

Claude may add `--yes` only after you've said yes, in that conversation, to the list.

**18.4** Remove the leftovers the script misses:

```bash
adb -s BOARD-SERIAL shell 'docker rmi console-hub:latest console-hub:previous 2>/dev/null; rm -rf /tmp/hub-update.log /tmp/console-hub-src; true'
```

**18.5** Take this Mac's SSH key off the board (harmless if SSH was never turned on):

```bash
adb -s BOARD-SERIAL shell 'f=$HOME/.ssh/authorized_keys; [ ! -f $f ] || { umask 077; grep -vE "^ssh-ed25519 [A-Za-z0-9+/=]+ housekeeper$" $f > $f.new; cat $f.new > $f; rm -f $f.new; }'
```

**What a wipe leaves behind:** Docker, its moved storage and an old copy in `/var/lib/docker`; the board
password; the SSH settings; Arduino's own images; and any unnamed Docker volumes that were there before
Home Assistant was first installed. Removing the SSH settings or the old copy needs the board password,
or Arduino's full reflash (`./reset-chip.sh --factory` prints how) replaces everything. Deleting files
isn't a secure erase.

---

## 19. When something goes wrong

| What you see | Why | What to do |
|---|---|---|
| Wi-Fi step ends with `STOP: The board still isn't online` right after `successfully activated` | The script checked too soon | Run `./setup-chip.sh`. If it shows an address, carry on. |
| Web page: **Connection lost** about 5 minutes after first start | Unconfirmed network settings | Wait, reload. Then step 9. |
| `finish Home Assistant's own first setup before searching` | Account setup isn't finished | Finish step 7. |
| `Home Assistant refused the token` | Wrong or deleted token | Don't retry. Redo step 8. Repeated failures are logged. |
| Every search finds just one more device | The copy of Sunrise lacks the search fix | Go back to 10.1 and install the right commit. |
| A tool call says it `isn't on the list of tools that can't switch a device` | The helper refuses tools that change devices | That is the point. Leave that work for step 14. |
| Marketplace says `warning_not_accepted` or `github_connected: false` | It needs your own clicks and GitHub sign-in | Not needed: this manual doesn't use it. |
| `adb` shows the board `offline` while the web page works | USB link dropped (seen twice) | `adb reconnect offline`, then `adb kill-server` and `adb start-server`. Then try another Mac port or cable. |
| `Docker is missing` or needs a password in step 6 | A reflashed board | The message prints the exact command to run. |
| Wipe stops after removing containers | Files owned by the admin user | Do 18.2, then run the wipe again. |
| Hub download says `unauthorized` | The published image is private | Don't download it. Build it on the board (15.3 to 15.5). |
| Console's site shows **Sign in with Google** although the house itself opens | That browser has the site's session but not Google's sign-in | The owner signs in with Google there, then claims (15.6). |

---

## Appendix: what was learned in the sessions behind this manual

- **No house-specific instructions (the owner, 2026-12-02).** An earlier version of this manual copied
  another house's rooms, names and routines onto the board, named the brands to add and listed
  addresses. That step is retired: the agent learns each house itself. The retired step's export file,
  its export script and the matching helper command are still in `manual/` for reference. Nothing in
  this manual uses them, and `manual/tools/ha-test.sh` refuses that command.
- **Keeping it that way:** run `manual/tools/check_neutral.sh` after any edit. It fails if this file
  contains a home network address, a bulb's hardware id, or the retired step's keywords.
- **Setup app:** a packaged Claude desktop app for giving boards away is **on hold**. For now,
  onboarding just tells people to write their passwords down (0.6).
- **Device search:** Sunrise's hand-written search for one maker's bulbs heard only about one reply per
  search until pull request 36. Home Assistant already searches for those bulbs with its own code;
  replacing Sunrise's search with a call to that was **suggested, not done**.
- **Before giving a board to someone else:** the hub image isn't public (so the hub is built on the
  board and can't update itself), Console's site has no way to release a claimed hub,
  `console-integration` has no license file on GitHub, and `housekeeper` (this folder) isn't saved in
  Git, so **this manual exists only on this Mac**.
