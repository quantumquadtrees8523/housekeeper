"""The manual's one helper. Runs INSIDE the new house's Home Assistant container.

The Home Assistant token arrives as the FIRST LINE of standard input. It is never an argument,
never printed and never written to a file.

There is no command here that switches a device. The Sunrise tool command only allows tools that
read or add devices, and routines copied by `parity` arrive turned off.

  check                      version, state, location
  entries                    every integration and whether it loaded
  lights                     every light entity and its state
  add <domain>               add an integration that asks no questions (sunrise, mcp_server, console)
  restart                    restart Home Assistant
  tool <name> '<json>'       one allowed Sunrise tool
  http-status                the saved network settings
  http-apply                 stage the proxy settings the hub needs (Home Assistant restarts)
  http-confirm               confirm them (within 5 minutes of that restart)
  parity <house.json>        show what would change to match the reference house
  parity <house.json> apply  make those changes
"""

import asyncio
import json
import os
import sys

import aiohttp

BASE = "http://127.0.0.1:8123"
SAFE_TOOLS = {"discovered", "house_map", "changes", "audit", "list_skills", "get_skill",
              "memory_list", "memory_read", "network_check", "diagnose_device", "usage"}
SAFE_DISCOVERED = {"list", "search", "accept", "accept_many"}
PROXIES = ["127.0.0.1", "::1"]
# Cards that only exist with software the new house doesn't get (the old panel, hand-copied card files).
MISSING_CARDS = ("custom:console-", "custom:fl-", "custom:bubble-card", "custom:mushroom-")


def out(value):
    print(json.dumps(value, indent=1, default=str))


class HA:
    def __init__(self, session, token):
        self.s, self.token, self.sock, self.n = session, token, None, 0
        self.head = {"Authorization": f"Bearer {token}"}

    async def rest(self, method, path, body=None, extra=None):
        async with self.s.request(method, BASE + path, json=body, headers=self.head | (extra or {})) as r:
            text = await r.text()
            if r.status == 401:
                sys.exit("STOP: Home Assistant refused the token. Nothing was changed. Do not retry in a loop.")
            if r.status >= 400:
                raise RuntimeError(f"{method} {path} -> {r.status}: {text[:300]}")
            try:
                return json.loads(text)
            except ValueError:
                return text

    async def ws(self, **msg):
        if self.sock is None:
            self.sock = await self.s.ws_connect(BASE + "/api/websocket", max_msg_size=0)
            await self.sock.receive_json()
            await self.sock.send_json({"type": "auth", "access_token": self.token})
            if (await self.sock.receive_json())["type"] != "auth_ok":
                sys.exit("STOP: Home Assistant refused the token. Nothing was changed.")
        self.n += 1
        await self.sock.send_json({"id": self.n, **msg})
        while True:
            reply = await self.sock.receive_json()
            if reply.get("id") == self.n and reply.get("type") == "result":
                if not reply["success"]:
                    raise RuntimeError(f"{msg['type']}: {reply['error']}")
                return reply["result"]


async def parity(ha, path, apply):
    with open(path) as f:
        ref = json.load(f)
    report = {"mode": "APPLY" if apply else "dry run: nothing changed", "areas_created": [], "devices_updated": [],
              "devices_missing": [], "entities_updated": [], "entities_failed": [], "automations_copied_off": [],
              "automations_failed": [],
              "scenes_copied": [], "dashboards_copied": [], "dashboards_skipped": []}

    areas = {a["name"]: a["area_id"] for a in await ha.ws(type="config/area_registry/list")}
    for name in ref["areas"]:
        if name not in areas:
            report["areas_created"].append(name)
            areas[name] = (await ha.ws(type="config/area_registry/create", name=name))["area_id"] if apply else None

    def keys(d):
        return {tuple(x) for x in d.get("identifiers", [])} | {tuple(x) for x in d.get("connections", [])}

    mine = await ha.ws(type="config/device_registry/list")
    for want in ref["devices"]:
        label = want["name_by_user"] or want["name"]
        have = next((d for d in mine if keys(d) & keys(want)), None)
        if not have:
            report["devices_missing"].append(label)
            continue
        change = {}
        if want["area"] and (areas.get(want["area"]) is None or have.get("area_id") != areas[want["area"]]):
            change["area_id"] = areas.get(want["area"])
        if want["name_by_user"] and have.get("name_by_user") != want["name_by_user"]:
            change["name_by_user"] = want["name_by_user"]
        if change:
            report["devices_updated"].append(f"{label} -> {want['area']}")
            if apply:
                await ha.ws(type="config/device_registry/update", device_id=have["id"], **change)

    registry = {(e["platform"], e.get("unique_id")): e for e in
                [await ha.ws(type="config/entity_registry/get", entity_id=x["entity_id"])
                 for x in await ha.ws(type="config/entity_registry/list")]}
    for want in ref["entities"]:
        have = registry.get((want["platform"], want["unique_id"]))
        if not have:
            continue
        change = {}
        if have["entity_id"] != want["entity_id"]:
            change["new_entity_id"] = want["entity_id"]
        if want["name"] and have.get("name") != want["name"]:
            change["name"] = want["name"]
        if want["area"] and have.get("area_id") != areas.get(want["area"]):
            change["area_id"] = areas.get(want["area"])
        if change:
            if apply:
                try:
                    await ha.ws(type="config/entity_registry/update", entity_id=have["entity_id"], **change)
                except RuntimeError as err:
                    report["entities_failed"].append(f"{have['entity_id']}: {err}")
                    continue
            report["entities_updated"].append(f"{have['entity_id']} -> {want['entity_id']}")

    for auto in ref["automations"]:
        if apply:
            # initial_state false: it arrives off and stays off after every restart, until a person decides.
            body = {k: v for k, v in auto.items() if k != "id"} | {"initial_state": False}
            try:
                await ha.rest("POST", f"/api/config/automation/config/{auto['id']}", body)
            except RuntimeError as err:  # one broken routine doesn't stop the rest
                report["automations_failed"].append(f"{auto.get('alias')}: {str(err).split(': ', 1)[-1]}")
                continue
        report["automations_copied_off"].append(auto.get("alias"))

    for scene in ref["scenes"]:
        report["scenes_copied"].append(scene.get("name"))
        if apply:  # saving a scene doesn't run it
            await ha.rest("POST", f"/api/config/scene/config/{scene['id']}", {k: v for k, v in scene.items() if k != "id"})

    existing = {d["url_path"] for d in await ha.ws(type="lovelace/dashboards/list")}
    for dash in ref["dashboards"]:
        text = json.dumps(dash["config"])
        if any(card in text for card in MISSING_CARDS):
            report["dashboards_skipped"].append(f"{dash['title']} (needs custom cards the new house doesn't have)")
            continue
        if "-" not in dash["url_path"]:
            report["dashboards_skipped"].append(f"{dash['title']} (built in)")
            continue
        report["dashboards_copied"].append(dash["title"])
        if apply:
            if dash["url_path"] not in existing:
                fields = {k: dash[k] for k in ("url_path", "title", "show_in_sidebar", "require_admin")}
                if dash.get("icon"):
                    fields["icon"] = dash["icon"]
                await ha.ws(type="lovelace/dashboards/create", **fields)
            await ha.ws(type="lovelace/config/save", url_path=dash["url_path"], config=dash["config"])

    if apply:
        await asyncio.sleep(5)
        states = await ha.rest("GET", "/api/states")
        report["automations_ON_right_now"] = [s["entity_id"] for s in states
                                              if s["entity_id"].startswith("automation.") and s["state"] == "on"]
    report["lights_not_off"] = [f"{s['entity_id']}={s['state']}" for s in await ha.rest("GET", "/api/states")
                                if s["entity_id"].startswith("light.") and s["state"] != "off"]
    out(report)


async def main():
    # HA_TOKEN_FILE (a test house only): read the token from a file inside the container instead of stdin.
    token_file = os.environ.get("HA_TOKEN_FILE")
    token = (open(token_file).readline() if token_file else sys.stdin.readline()).strip()
    if not token or len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=180)) as session:
        ha = HA(session, token)
        if cmd == "check":
            c = await ha.rest("GET", "/api/config")
            out({k: c[k] for k in ("version", "state", "location_name", "time_zone")})
        elif cmd == "entries":
            for e in await ha.rest("GET", "/api/config/config_entries/entry"):
                print(f"{e['domain']:18} {e['state']:12} {e['title']}")
        elif cmd == "lights":
            lights = [s for s in await ha.rest("GET", "/api/states") if s["entity_id"].startswith("light.")]
            for s in lights:
                print(f"{s['state']:12} {s['entity_id']}")
            print(f"{len(lights)} lights, {sum(s['state'] == 'on' for s in lights)} on")
        elif cmd == "add":
            domain = args[0]
            if domain not in ("sunrise", "mcp_server", "console"):
                sys.exit("STOP: add only handles sunrise, mcp_server and console")
            if any(e["domain"] == domain for e in await ha.rest("GET", "/api/config/config_entries/entry")):
                print(f"{domain}: already added")
                return
            flow = await ha.rest("POST", "/api/config/config_entries/flow", {"handler": domain})
            if flow.get("type") == "form":
                flow = await ha.rest("POST", f"/api/config/config_entries/flow/{flow['flow_id']}", {})
            result = flow.get("result") or {}
            out({"type": flow.get("type"), "title": flow.get("title"),
                 "state": result.get("state") if isinstance(result, dict) else result, "errors": flow.get("errors")})
        elif cmd == "restart":
            await ha.rest("POST", "/api/services/homeassistant/restart", {})
            print("restart asked for")
        elif cmd == "tool":
            name, params = args[0], json.loads(args[1]) if len(args) > 1 else {}
            if name not in SAFE_TOOLS or (name == "discovered" and params.get("op", "list") not in SAFE_DISCOVERED):
                sys.exit(f"STOP: {name} isn't on the list of tools that can't switch a device. Nothing was called.")
            reply = await ha.rest("POST", "/api/mcp/sunrise",
                                  {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                   "params": {"name": name, "arguments": params}},
                                  {"Accept": "application/json, text/event-stream"})
            if isinstance(reply, str):  # an event stream: the JSON is on the data: line
                reply = json.loads(next(x[5:] for x in reply.splitlines() if x.startswith("data:")))
            if "error" in reply:
                out(reply["error"])
                sys.exit(1)
            for part in reply["result"]["content"]:
                print(part.get("text", part))
            sys.exit(1 if reply["result"].get("isError") else 0)
        elif cmd in ("http-status", "http-apply", "http-confirm"):
            if cmd == "http-confirm":
                await ha.ws(type="http/config/promote")
                print("confirmed")
            state = await ha.ws(type="http/config")
            keep = ("use_x_forwarded_for", "trusted_proxies", "server_port", "error")
            if cmd == "http-apply":
                if state["stable"].get("trusted_proxies"):
                    print("The proxy settings are already confirmed. Nothing to do.")
                    return
                meta = ("created_at", "error", "error_message")
                config = {k: v for k, v in state["stable"].items() if k not in meta and v is not None}
                config |= {"use_x_forwarded_for": True, "trusted_proxies": PROXIES}
                out(await ha.ws(type="http/config/configure", config=config))
                print("Home Assistant is restarting. Run http-confirm within 5 minutes of it answering again.")
                return
            out({"active": state["active_config_type"], "revert_at": state["revert_at"],
                 **{slot: None if state[slot] is None else {k: state[slot].get(k) for k in keep}
                    for slot in ("stable", "pending")}})
        elif cmd == "parity":
            await parity(ha, args[0], args[1:] == ["apply"])
        else:
            sys.exit(__doc__)
        if ha.sock is not None:
            await ha.sock.close()


asyncio.run(main())
