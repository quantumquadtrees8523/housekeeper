"""A pretend phone, for tests that run in a moment."""

from __future__ import annotations

from xml.sax import saxutils

from console_phone import adb as adb_lib


def node(kind: str, bounds: str, *inside: str, **said: str) -> str:
    """One part of a screen, the way Android describes it."""
    given = {
        'text': '', 'resource-id': '', 'class': f'android.widget.{kind}',
        'package': 'com.example.lights', 'content-desc': '',
        'checkable': 'false', 'checked': 'false', 'clickable': 'false',
        'enabled': 'true', 'password': 'false', 'bounds': bounds,
    }
    given |= {name.rstrip('_').replace('_', '-'): value
              for name, value in said.items()}
    words = ' '.join(f'{name}={saxutils.quoteattr(value)}'
                     for name, value in given.items())
    return f'<node {words}>{"".join(inside)}</node>'


def screen(*parts: str, **said: str) -> str:
    whole = node('FrameLayout', '[0,0][720,1280]', *parts, **said)
    return ("<?xml version='1.0' encoding='UTF-8' standalone='yes' ?>"
            f'<hierarchy rotation="0">{whole}</hierarchy>')


class FakeAdb(adb_lib.Adb):
    """Shows one screen, and writes down what was done to it."""

    def __init__(self, xml: str) -> None:
        super().__init__('fake')
        self.xml = xml
        self.done: list[tuple] = []
        self.scripts: list[str] = []
        self.names = ''

    def dump(self, timeout: float = 45) -> str:
        return self.xml

    def shell(self, script: str, timeout: float = 30) -> str:
        self.scripts.append(script)
        if 'AppNames' in script:
            return self.names
        if script.startswith('pm list'):
            return 'package:com.example.lights\n'
        if script.startswith('am start'):
            return 'Error: Activity not started, unable to resolve Intent'
        return 'Success'

    def picture(self) -> bytes:
        return b'\x89PNG picture'

    def tap(self, x: int, y: int) -> None:
        self.done.append(('tap', x, y))

    def swipe(self, x: int, y: int, to_x: int, to_y: int, ms: int = 400) -> None:
        self.done.append(('swipe', x, y, to_x, to_y))

    def key(self, code: int) -> None:
        self.done.append(('key', code))

    def clear_field(self, length: int) -> None:
        self.done.append(('clear', length))

    def type(self, text: str) -> None:
        self.done.append(('type', text))
