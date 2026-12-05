"""Run on the Mac:  python3 manual/tools/bulb_states.py 192.168.1
Read-only. Asks every address on the home network for a WiZ bulb's current state (getPilot).
It sends no command that changes a bulb. This is the independent proof that no light was switched on."""
import json
import socket
import sys
import time

net = sys.argv[1] if len(sys.argv) > 1 else "192.168.1"
seen = {}
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:

    def hear(wait):
        end = time.monotonic() + wait
        while True:
            s.settimeout(max(0.001, min(0.2, end - time.monotonic())))
            try:
                data, addr = s.recvfrom(4096)
                r = json.loads(data).get("result") or {}
                if "state" in r:
                    seen[addr[0]] = (r.get("mac", "")[-6:].upper(), "on" if r["state"] else "off")
            except (TimeoutError, ValueError):
                pass
            except OSError:
                pass
            if time.monotonic() >= end:
                return

    for _ in range(3):
        for i in range(1, 255):
            try:
                s.sendto(b'{"method":"getPilot","params":{}}', (f"{net}.{i}", 38899))
            except OSError:
                pass
            if i % 16 == 0:
                hear(0.02)
        hear(2)

for ip in sorted(seen, key=lambda a: int(a.rsplit(".", 1)[1])):
    print(f"{ip:16} {seen[ip][0]}  {seen[ip][1]}")
print(f"{len(seen)} bulbs answered, {sum(v[1] == 'on' for v in seen.values())} on")
