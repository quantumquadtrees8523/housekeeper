"""Starts the phone's service.

  python3 -m console_phone

It reads its settings from the environment:

  CONSOLE_PHONE_TOKEN_FILE  a file with the token (32 characters or more)
  CONSOLE_PHONE_TOKEN       the token itself, when there is no file
  CONSOLE_PHONE_SERIAL      the phone's adb serial (default emulator-5554)
  CONSOLE_PHONE_ADB         the adb program (default adb)
  CONSOLE_PHONE_BIND        the address to listen on (default 127.0.0.1)
  CONSOLE_PHONE_PORT        the port (default 8790)
"""

from __future__ import annotations

import logging
import os
import pathlib
import sys

from console_phone import adb as adb_lib
from console_phone import phone as phone_lib
from console_phone import server as server_lib


def _token() -> str:
    path = os.environ.get('CONSOLE_PHONE_TOKEN_FILE')
    if path:
        return pathlib.Path(path).read_text(encoding='utf-8').strip()
    return os.environ.get('CONSOLE_PHONE_TOKEN', '')


def main() -> int:
    """Runs until it's stopped."""
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    env = os.environ
    phone = phone_lib.Phone(adb_lib.Adb(
        env.get('CONSOLE_PHONE_SERIAL', 'emulator-5554'),
        env.get('CONSOLE_PHONE_ADB', 'adb')))
    address = (env.get('CONSOLE_PHONE_BIND', '127.0.0.1'),
               int(env.get('CONSOLE_PHONE_PORT', '8790')))
    try:
        server = server_lib.Server(address, phone, _token())
    except (OSError, ValueError) as error:
        print(f'The phone service did not start: {error}.', file=sys.stderr)
        return 1
    try:
        phone.prepare()
    except adb_lib.AdbError as error:
        print(f'The phone is not ready: {error}.', file=sys.stderr)
        return 1
    print(f'The phone is ready on {address[0]}:{address[1]}.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == '__main__':
    sys.exit(main())
