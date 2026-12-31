"""Commands to one Android phone, through adb.

Everything typed on the phone travels on standard input. A command's
arguments can be read by other programs on the computer, and what is typed may
be a password.
"""

from __future__ import annotations

import base64
import importlib.resources
import shlex
import subprocess

DUMP_MAX_BYTES = 5_000_000
_READER = '/data/local/tmp/console-reader.jar'  # built from reader/
_READ = ('exec-out',
         f'CLASSPATH=/system/framework/uiautomator.jar:{_READER}'
         ' app_process / ReadScreen /dev/stdout')
_NAMES = f'CLASSPATH={_READER} app_process / AppNames'
_DELETE = '67'
_MOVE_END = '123'


class AdbError(Exception):
    """The phone didn't answer, or couldn't do it. Holds no typed text."""


def can_type(text: str) -> bool:
    """Whether Android's typing command can send all of a text."""
    return all(' ' <= character <= '~' for character in text)


class Adb:
    """One phone, by its adb serial."""

    def __init__(self, serial: str, binary: str = 'adb') -> None:
        self._command = [binary, '-s', serial]
        self._reads_moving = False

    def _run(
        self, *words: str, stdin: str | None = None, timeout: float = 30
    ) -> bytes:
        try:
            done = subprocess.run(
                [*self._command, *words],
                input=None if stdin is None else stdin.encode(),
                stdin=subprocess.DEVNULL if stdin is None else None,
                capture_output=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            raise AdbError('the phone took too long') from None
        except OSError:
            raise AdbError('adb could not be started') from None
        if done.returncode:
            raise AdbError(f'adb ended with {done.returncode}')
        return done.stdout

    def shell(self, script: str, timeout: float = 30) -> str:
        """Runs a script on the phone.

        Args:
          script: Shell commands. They go in on standard input.
          timeout: Seconds to wait.

        Returns:
          What it printed.

        Raises:
          AdbError: If it failed or took too long.
        """
        out = self._run('shell', '-T', 'sh', stdin=script + '\n', timeout=timeout)
        return out.decode(errors='replace')

    def add_reader(self) -> None:
        """Puts our own screen reader on the phone.

        Android's gives up on a screen where something never stops moving.

        Raises:
          AdbError: If the phone didn't take it.
        """
        jar = importlib.resources.files('console_phone') / 'reader.jar'
        self.shell(f'echo {base64.b64encode(jar.read_bytes()).decode()}'
                   f' | base64 -d > {_READER}')
        self._reads_moving = True

    def apps(self) -> dict[str, str]:
        """Returns the apps added to the phone: each one's id, and its name.

        Raises:
          AdbError: If the phone didn't answer.
        """
        said = self.shell('pm list packages -3')
        found = {line.removeprefix('package:').strip(): ''
                 for line in said.splitlines() if line.startswith('package:')}
        if found and self._reads_moving:
            try:
                named = self.shell(_NAMES)
            except AdbError:
                named = ''  # an app without a name goes by its id
            for line in named.splitlines():
                app, _, name = line.partition('\t')
                if app in found:
                    found[app] = name.strip()
        return {app: name or app for app, name in sorted(found.items())}

    def dump(self, timeout: float = 45) -> str:
        """Returns the screen as Android's own XML description of it.

        Raises:
          AdbError: If the screen can't be described.
        """
        if self._reads_moving:
            try:
                return self._described(*_READ, timeout=timeout)
            except AdbError:
                pass  # Android's own may still manage
        return self._described('exec-out', 'uiautomator', 'dump', '/dev/tty',
                               timeout=timeout)

    def _described(self, *words: str, timeout: float) -> str:
        out = self._run(*words, timeout=timeout)
        start, end = out.find(b'<?xml'), out.rfind(b'</hierarchy>')
        if start < 0 or end < 0 or len(out) > DUMP_MAX_BYTES:
            raise AdbError('the screen could not be read')
        return out[start:end + len(b'</hierarchy>')].decode(errors='replace')

    def picture(self) -> bytes:
        """Returns the screen as a PNG."""
        out = self._run('exec-out', 'screencap', '-p')
        if not out.startswith(b'\x89PNG'):
            raise AdbError('the screen could not be pictured')
        return out

    def tap(self, x: int, y: int) -> None:
        self.shell(f'input tap {int(x)} {int(y)}')

    def swipe(self, x: int, y: int, to_x: int, to_y: int, ms: int = 400) -> None:
        self.shell(
            f'input swipe {int(x)} {int(y)} {int(to_x)} {int(to_y)} {int(ms)}')

    def key(self, code: int) -> None:
        self.shell(f'input keyevent {int(code)}')

    def clear_field(self, length: int) -> None:
        """Deletes up to `length` characters from the field being typed in."""
        presses = ' '.join([_MOVE_END] + [_DELETE] * max(0, length))
        self.shell(f'input keyevent {presses}', timeout=60)

    def type(self, text: str) -> None:
        """Types into the field that has the cursor. See `can_type`."""
        if not can_type(text):
            raise AdbError('only plain keyboard characters can be typed')
        # `input text` turns "%s" into a space, so a real "%s" goes in two parts.
        parts = text.replace('%s', '%\0s').split('\0')
        lines = [
            f'input text {shlex.quote(part.replace(" ", "%s"))}'
            for part in parts if part
        ]
        self.shell('\n'.join(lines), timeout=60)
