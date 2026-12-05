#!/usr/bin/env bash
# Fails if MANUAL.md says anything about one particular house or board (the owner, 2026-12-02: "no house
# specific instructions. the agent needs to learn the house and do it all itself").
#   manual/tools/check_neutral.sh [file]      exit 0 = clean, exit 1 = each offending line is printed
# It looks for: a home-network address or prefix (192.168.N, 10.N.N.N; 127.0.0.1 is fine), the retired
# copy-another-house step's keywords, a bulb's hardware id (six hex characters with a digit and a letter,
# standing alone or after an underscore), the name of the first house, and a bare ten-digit USB serial.
# Placeholders the manual uses instead: BOARD-ADDRESS, BOARD-SERIAL, THAT-ADDRESS, YOUR NETWORK NAME.
set -euo pipefail
FILE="${1:-$(cd "$(dirname "$0")/.." && pwd)/MANUAL.md}"
python3 - "$FILE" <<'PY'
import re, sys
path = sys.argv[1]
checks = [
    ("a home-network address", re.compile(r"(?<![\d.])(192\.168\.\d|10\.\d+\.\d+\.\d+)")),
    ("the retired copy step", re.compile(r"parity|house\.json", re.I)),
    ("a bulb's hardware id", re.compile(r"(?<![0-9A-Za-z])(?=[0-9A-Fa-f]*\d)(?=[0-9A-Fa-f]*[A-Fa-f])[0-9A-Fa-f]{6}(?![0-9A-Za-z])")),
    ("the name of one house", re.compile(r"Console Home")),
    ("a board's serial", re.compile(r"(?<![\d.])\d{10}(?![\d.])")),
]
bad = 0
for n, line in enumerate(open(path, encoding="utf-8"), 1):
    for what, rx in checks:
        m = rx.search(line)
        if m:
            bad += 1
            print(f"{path}:{n}: {what}: {m.group(0)!r}")
if bad:
    print(f"NOT NEUTRAL: {bad} line(s). Use a placeholder, or let the agent find it out.")
    sys.exit(1)
print("neutral: nothing house-specific found")
PY
