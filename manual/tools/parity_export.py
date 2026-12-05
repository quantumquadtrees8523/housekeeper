"""Runs INSIDE the reference house's HA container. Read-only: prints its layout as JSON.
Rooms, device names and rooms, entity ids, routines, scenes, dashboards. No accounts, tokens or config-entry data."""
import json, os
import yaml

def store(name):
    with open(f"/config/.storage/{name}") as f:
        return json.load(f)["data"]

class Loader(yaml.SafeLoader):
    pass

def load_yaml(name):
    try:
        with open(f"/config/{name}") as f:
            return yaml.load(f, Loader=Loader) or []
    except FileNotFoundError:
        return []

areas = store("core.area_registry")["areas"]
area_name = {a["id"]: a["name"] for a in areas}
devices = store("core.device_registry")["devices"]
entities = store("core.entity_registry")["entities"]
# Only devices the new house can find by itself on the same network.
LOCAL = {"wiz", "sonos"}
out = {"ha_version": open("/config/.HA_VERSION").read().strip(), "areas": [a["name"] for a in areas],
       "devices": [], "entities": []}
for d in devices:
    if any(e["platform"] in LOCAL and e.get("device_id") == d["id"] for e in entities):
        # A WiZ bulb is matched by its MAC (a "connection"); a Sonos player by its identifier.
        out["devices"].append({"identifiers": [list(i) for i in d["identifiers"]],
                               "connections": [list(c) for c in d.get("connections", [])],
                               "name": d.get("name"), "name_by_user": d.get("name_by_user"),
                               "area": area_name.get(d.get("area_id"))})
for e in entities:
    if e["platform"] in LOCAL:
        out["entities"].append({"platform": e["platform"], "unique_id": e["unique_id"], "entity_id": e["entity_id"],
                                "name": e.get("name"), "area": area_name.get(e.get("area_id"))})
out["automations"] = load_yaml("automations.yaml")
out["scenes"] = load_yaml("scenes.yaml")
out["dashboards"] = []
try:
    for item in store("lovelace_dashboards")["items"]:
        try:
            cfg = store(f"lovelace.{item['id']}")["config"]
        except FileNotFoundError:
            continue
        out["dashboards"].append({"url_path": item["url_path"], "title": item["title"], "icon": item.get("icon"),
                                  "show_in_sidebar": item.get("show_in_sidebar", True),
                                  "require_admin": item.get("require_admin", False), "config": cfg})
except FileNotFoundError:
    pass
print(json.dumps(out, indent=1, default=str))
