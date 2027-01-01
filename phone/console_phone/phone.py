"""One phone, and the rules for using it.

An agent uses the phone by number: it looks, gets a screen as text, and names
the number of what to press. The rules it can't talk its way round are here:

- Something risky waits for a person's yes. The refusal carries a code that is
  good for that one thing on that one screen, once.
- A password goes only into a password field of the app it is kept for, and
  never comes back out.
- The screen is read again right before every tap. If what the agent chose has
  moved or changed, nothing is pressed.
- While the person has the phone, the agent can neither read nor touch it.
"""

from __future__ import annotations

import dataclasses
import functools
import re
import secrets as random
import threading
import time
import urllib.parse
from collections import deque
from typing import Any

from console_phone import adb as adb_lib
from console_phone import risk
from console_phone import screen as screen_lib

ALONE = ('free', 'low', 'usual', 'serious', 'unsure')  # never 'always'
WRITE_MAX = 500
FIND_MAX = 100
SECRETS_KEPT = 16  # filled-in values still being taken out of screens
SPOTS_KEPT = 64  # private fields remembered
YES_SECONDS = 600
VIEW_SECONDS = 600
READ_TRIES = 3
SETUP_SECONDS = 600
APP_SECONDS = 120  # for Android to take in that an app should open
OPEN_SECONDS = 30  # and then for the app to show
STORE = 'com.android.vending'
KEYS = {'back': 4, 'home': 3, 'enter': 66, 'delete': 67, 'recent': 187}
_ACCOUNT = re.compile(r'e-?mail|user|log-?in|account|phone|member',
                      re.IGNORECASE)
_NETWORK = re.compile(r'\bwi-?fi|\bwlan\b|\bssid\b|router|network',
                      re.IGNORECASE)
_PACKAGE = re.compile(r'[A-Za-z]\w*(\.[A-Za-z]\w*)+')
# The last line fails until apps can be opened: their storage unlocks late.
_SETUP = """
settings put global hide_error_dialogs 1
settings put global window_animation_scale 0
settings put global transition_animation_scale 0
settings put global animator_duration_scale 0
settings put secure show_ime_with_hard_keyboard 0
settings put system screen_off_timeout 2147483647
svc power stayon true
input keyevent 224
wm dismiss-keyguard
[ "$(getprop sys.user.0.ce_available)" = true ]
"""


class Refused(Exception):
    """The phone won't. `reason` is one of the codes in README.md."""

    def __init__(self, reason: str, **more: Any) -> None:
        super().__init__(reason)
        self.reason = reason
        self.more = more


@dataclasses.dataclass
class _Yes:
    """What a person was asked, and can say yes to once."""

    code: str
    identity: tuple[str, ...]
    near: str
    until: float


def package(name: Any) -> str:
    """Checks that something is an app's id, like com.example.lights."""
    if not isinstance(name, str) or len(name) > 200 \
            or not _PACKAGE.fullmatch(name):
        raise Refused('schema')
    return name


class Phone:
    """A phone that an agent and a person take turns with.

    A yes, a person's turn and their way in run out by the time of day. The
    machine may sleep between requests, and its other clocks stop meanwhile.
    """

    def __init__(
        self, adb: adb_lib.Adb, settle_seconds: float = 0.8,
        open_seconds: float = OPEN_SECONDS
    ) -> None:
        self._open_seconds = open_seconds
        self._adb = adb
        self._settle = settle_seconds
        self._lock = threading.RLock()
        self._screen: screen_lib.Screen | None = None
        self._screen_id = ''
        self._fresh: screen_lib.Screen | None = None  # as it was at a tap
        self._filled: deque[str] = deque(maxlen=SECRETS_KEPT)
        self._spots: dict[screen_lib.Spot, str] = {}
        self._signing: screen_lib.Spot | None = None  # where a password was put
        self._yes: _Yes | None = None
        self._view: tuple[str, float] | None = None
        self._driving_until = 0.0

    def prepare(self) -> None:
        """Turns off what gets in the way: animations, sleep, the keyboard.

        A phone says it has started before all of it has, so this keeps trying
        for a while. Setting something twice does no harm.
        """
        until = time.monotonic() + SETUP_SECONDS
        steps = [functools.partial(self._adb.shell, line, timeout=90)
                 for line in _SETUP.strip().splitlines()]
        for step in [*steps, self._adb.add_reader]:
            while True:
                try:
                    step()
                    break
                except adb_lib.AdbError:
                    if time.monotonic() > until:
                        raise
                    time.sleep(self._settle * 5)

    # --- reading ----------------------------------------------------------

    def _read(self) -> screen_lib.Screen:
        """Reads the screen, past any "This app isn't responding".

        Android puts that message over everything. "Wait" only closes it.
        """
        for _ in range(READ_TRIES):
            screen = self._read_once()
            wait = [element for element in screen.elements
                    if element.app == 'android' and element.point
                    and element.identity[4] == 'android:id/aerr_wait']
            if not wait:
                break
            self._adb.tap(*wait[0].point)
            time.sleep(self._settle)
        return screen

    def _read_once(self) -> screen_lib.Screen:
        for attempt in range(READ_TRIES):
            try:
                screen = screen_lib.read(
                    self._adb.dump(), secrets=self._filled, spots=self._spots)
            except (adb_lib.AdbError, screen_lib.ScreenError):
                if attempt == READ_TRIES - 1:
                    raise Refused('unreadable') from None
                time.sleep(self._settle)
                continue
            for element in screen.elements:
                if element.secret and element.spot not in self._spots:
                    if len(self._spots) >= SPOTS_KEPT:
                        self._spots.pop(next(iter(self._spots)))  # the oldest
                    self._spots[element.spot] = element.name
            return screen
        raise AssertionError('unreachable')

    def _mine(self) -> None:
        if time.time() < self._driving_until:
            raise Refused('theirs')

    def look(self) -> dict[str, Any]:
        """Reads the screen. The numbers in it are good until the next one."""
        with self._lock:
            self._mine()
            self._screen = self._read()
            self._screen_id = random.token_hex(8)
            return {
                'ok': True,
                'screen': self._screen_id,
                'app': self._screen.app,
                'text': self._screen.text,
                'fillable': self._screen.fillable,
            }

    def _after(self) -> dict[str, Any]:
        self._screen = None
        time.sleep(self._settle)
        return self.look()

    def _now(self, screen: Any, number: Any) -> screen_lib.Element:
        """Finds what the agent chose, on the screen as it is this moment."""
        self._mine()
        if not isinstance(number, int) or isinstance(number, bool):
            raise Refused('schema')
        if self._screen is None or screen != self._screen_id:
            raise Refused('old_screen')
        chosen = self._screen.find(number)
        if chosen is None:
            raise Refused('no_such_number')
        self._fresh = self._read()
        found = self._fresh.same(chosen)
        # "Open" is another button when what it belongs to is another door.
        if found is None or found.risk != chosen.risk or (
                found.risk == 'always' and found.near != chosen.near):
            raise Refused('changed')
        if not found.enabled:
            raise Refused('off')
        if found.point is None:
            raise Refused('covered')
        return found

    # --- acting -----------------------------------------------------------

    def _agreed(
        self, element: screen_lib.Element, alone: Any, yes: Any
    ) -> None:
        """Raises unless this may be pressed: by itself, or with a yes."""
        if not isinstance(alone, list) \
                or any(kind not in ALONE for kind in alone):
            raise Refused('schema')
        asked, self._yes = self._yes, None
        if yes is not None:
            if asked and isinstance(yes, str) \
                    and random.compare_digest(yes.encode(), asked.code.encode()) \
                    and asked.identity == element.identity \
                    and asked.near == element.near \
                    and time.time() < asked.until:
                return
            raise Refused('bad_yes')
        kind = element.risk
        if kind in ('free', *alone):
            return
        # Sending the sign-in form is what the house keeps the password for.
        if kind == 'usual' and risk.signs(element.name) \
                and self._ready_to_sign(element.app):
            return
        self._yes = _Yes(random.token_hex(16), element.identity,
                         element.near, time.time() + YES_SECONDS)
        raise Refused('needs_yes', yes=self._yes.code, name=element.name,
                      near=element.near, risk=kind, app=element.app)

    def _ready_to_sign(self, app: str) -> bool:
        """Whether the password just filled in is still there, in this app."""
        return any(
            field.spot == self._signing and field.app == app and field.length
            for field in self._fresh.elements)

    def press(
        self, screen: Any, number: Any, alone: Any, yes: Any = None
    ) -> dict[str, Any]:
        """Presses a button, a checkbox or a choice, once.

        Args:
          screen: The screen the number is from.
          number: What to press.
          alone: The kinds (risk.py) this house lets the agent press unasked.
          yes: The code from a `needs_yes` refusal, after the person agreed.
        """
        with self._lock:
            element = self._now(screen, number)
            if element.kind == 'field':
                raise Refused('wrong_kind')
            self._agreed(element, alone, yes)
            if element.risk != 'free':  # "Show password" is free
                self._signing = None
            self._adb.tap(*element.point)
            return self._after()

    def slide(
        self, screen: Any, number: Any, percent: Any, alone: Any,
        yes: Any = None
    ) -> dict[str, Any]:
        """Sets a slider, from 0 (its left end) to 100."""
        with self._lock:
            if not isinstance(percent, int) or not 0 <= percent <= 100:
                raise Refused('schema')
            element = self._now(screen, number)
            if element.kind != 'slider':
                raise Refused('wrong_kind')
            self._agreed(element, alone, yes)
            left, top, right, bottom = element.where
            inset = min((right - left) // 20, bottom - top)
            x = left + inset + (right - left - 2 * inset) * percent // 100
            self._adb.tap(x, (top + bottom) // 2)
            return self._after()

    def _put(self, element: screen_lib.Element, text: str) -> None:
        if not adb_lib.can_type(text):  # before what was there is deleted
            raise Refused('cant_type')
        self._adb.tap(*element.point)
        time.sleep(self._settle / 2)
        if element.length:
            self._adb.clear_field(min(element.length, WRITE_MAX))
        if text:
            self._adb.type(text)

    def write(self, screen: Any, number: Any, text: Any) -> dict[str, Any]:
        """Writes in an ordinary field, over what was there."""
        with self._lock:
            if not isinstance(text, str) or len(text) > WRITE_MAX:
                raise Refused('schema')
            element = self._now(screen, number)
            if element.kind != 'field':
                raise Refused('wrong_kind')
            if element.secret or element.risk == 'always':
                raise Refused('person_only')
            self._put(element, text)
            return self._after()

    def fill(
        self, screen: Any, number: Any, secret: Any, app: Any
    ) -> dict[str, Any]:
        """Puts a password the house keeps in the app it is kept for.

        Args:
          screen: The screen the number is from.
          number: A password field.
          secret: The password. It isn't kept past this program's life.
          app: The app's id that the house keeps it for.
        """
        with self._lock:
            app = package(app)
            if not isinstance(secret, str) or len(secret) > WRITE_MAX:
                raise Refused('schema')
            if len(secret) < screen_lib.SECRET_MIN:
                raise Refused('too_short')
            element = self._now(screen, number)
            if element.app != app:
                raise Refused('wrong_app')
            if not element.fillable:
                raise Refused('person_only')
            self._filled.append(secret)  # before it's typed: apps can echo it
            self._put(element, secret)
            self._signing = element.spot
            return self._after()

    def scroll(self, way: Any) -> dict[str, Any]:
        """Shows more of the screen: down, up, left or right."""
        with self._lock:
            self._mine()
            width, height = (self._screen or self._read()).size
            across, down = width // 2, height // 2
            ways = {
                'down': (across, height * 3 // 4, across, height // 4),
                'up': (across, height // 4, across, height * 3 // 4),
                'right': (width * 4 // 5, down, width // 5, down),
                'left': (width // 5, down, width * 4 // 5, down),
            }
            if way not in ways:
                raise Refused('schema')
            self._adb.swipe(*ways[way])
            return self._after()

    def back(self) -> dict[str, Any]:
        with self._lock:
            self._mine()
            self._adb.key(KEYS['back'])
            return self._after()

    # --- apps -------------------------------------------------------------

    def apps(self) -> dict[str, Any]:
        """Lists the apps that were added to the phone."""
        with self._lock:
            return {'ok': True, 'apps': [
                {'id': app, 'name': name}
                for app, name in self._adb.apps().items()]}

    def _installed(self, app: Any) -> str:
        app = package(app)
        if app not in self._adb.apps():
            raise Refused('not_installed')
        return app

    def _once_open(self, app: str, before: str) -> dict[str, Any]:
        """Waits for an app to come up. What comes up may be a question first."""
        until = time.monotonic() + self._open_seconds
        while True:
            answer = self._after()
            if answer['app'] == app or answer['app'] != before:
                return answer
            if time.monotonic() > until:
                raise Refused('not_opened')

    def open(self, app: Any) -> dict[str, Any]:
        with self._lock:
            self._mine()
            app = self._installed(app)
            before = self._read().app
            # Without --pct-syskeys 0, monkey refuses to run on an Android that
            # has no physical keys, such as one in a container.
            self._adb.shell(
                f'monkey -p {app} -c android.intent.category.LAUNCHER'
                ' --pct-syskeys 0 1 >/dev/null 2>&1', timeout=APP_SECONDS)
            return self._once_open(app, before)

    def store(self, app: Any) -> dict[str, Any]:
        """Opens an app's own page in the phone's store.

        Nothing is installed by this. "Install" there is a button like any
        other, and waits for a yes.
        """
        with self._lock:
            self._mine()
            return self._store(f'details?id={package(app)}')

    def find(self, words: Any) -> dict[str, Any]:
        """Searches the phone's store for an app, by its name or maker."""
        with self._lock:
            self._mine()
            if not isinstance(words, str) or not 0 < len(words) <= FIND_MAX:
                raise Refused('schema')
            # Quoted, it has no character that means something to a shell.
            return self._store(
                f'search?c=apps&q={urllib.parse.quote(words, safe="")}')

    def _store(self, page: str) -> dict[str, Any]:
        before = self._read().app
        said = self._adb.shell(
            'am start -a android.intent.action.VIEW'
            f" -d 'market://{page}' {STORE} 2>&1", timeout=APP_SECONDS)
        if 'Error' in said:
            raise Refused('no_store')
        return self._once_open(STORE, before)

    def forget(self, app: Any) -> dict[str, Any]:
        """Erases what an app has saved on the phone, its sign-in included."""
        with self._lock:
            app = self._installed(app)
            if 'Success' not in self._adb.shell(f'pm clear {app}'):
                raise Refused('phone')
            self._screen = None
            return {'ok': True}

    # --- the person's turn ------------------------------------------------

    def view(self) -> dict[str, Any]:
        """Makes a way in for the person: one at a time, for ten minutes."""
        with self._lock:
            token = random.token_urlsafe(32)
            until = time.time() + VIEW_SECONDS
            self._view = (token, until)
            if time.time() < self._driving_until:  # still theirs
                self._driving_until = until
            return {'ok': True, 'path': f'/view#{token}',
                    'seconds': VIEW_SECONDS}

    def viewer(self, token: str) -> bool:
        view = self._view
        return bool(view and time.time() < view[1]
                    and random.compare_digest(token.encode(), view[0].encode()))

    def state(self) -> dict[str, Any]:
        """Whose turn it is."""
        theirs = time.time() < self._driving_until
        return {'ok': True, 'state': 'theirs' if theirs else 'agent'}

    def drive(self, mine: Any) -> dict[str, Any]:
        """The person takes the phone, or gives it back."""
        if not isinstance(mine, bool):
            raise Refused('schema')
        with self._lock:  # what the agent is doing this moment ends first
            self._screen = self._yes = self._signing = None
            self._driving_until = self._view[1] if mine and self._view else 0.0
            return self.state()

    def picture(self) -> bytes:
        """The screen as the person sees it. Never for a model."""
        return self._adb.picture()

    def touch(self, body: dict[str, Any]) -> dict[str, Any]:
        """Does what the person did on their picture of the phone.

        For something typed, the answer also says what kind of field it went
        in (`typed`), so the house can keep a password its person typed. It
        never repeats what was typed.
        """
        with self._lock:
            if time.time() >= self._driving_until:
                raise Refused('not_theirs')
            what = set(body)
            if what == {'x', 'y'}:
                self._adb.tap(_dot(body['x']), _dot(body['y']))
            elif what == {'x', 'y', 'to_x', 'to_y'}:
                self._adb.swipe(*(_dot(body[n])
                                  for n in ('x', 'y', 'to_x', 'to_y')))
            elif what == {'key'} and body['key'] in KEYS:
                self._adb.key(KEYS[body['key']])
            elif what == {'text'} and isinstance(body['text'], str) \
                    and 0 < len(body['text']) <= WRITE_MAX:
                if not adb_lib.can_type(body['text']):
                    raise Refused('cant_type')
                field = self._typed(body['text'])
                self._adb.type(body['text'])
                return {'ok': True} | ({'typed': field} if field else {})
            else:
                raise Refused('schema')
            return {'ok': True}

    def _typed(self, text: str) -> dict[str, Any] | None:
        """Which field the person is typing in, or None if that isn't clear.

        What goes in a private one is hidden from then on wherever an app
        shows it, as what the house fills in is.
        """
        try:
            screen = self._read()
        except Refused:  # it's still typed: it's their phone
            return None
        fields = [e for e in screen.elements if e.kind == 'field' and e.focused]
        if len(fields) != 1:
            return None
        field, = fields
        if field.secret and len(text) >= screen_lib.SECRET_MIN:
            self._filled.append(text)
        accounts = [
            e.said for e in screen.elements
            if e.kind == 'field' and not e.secret and e.app == field.app
            and e.said and e.said != e.name
            and _ACCOUNT.search(f'{e.name} {e.identity[4]}')]
        return {'app': field.app, 'before': field.length,
                'password': field.fillable,
                # Adding a device often asks for the Wi-Fi's password, which
                # is no way in to the app.
                'network': bool(field.fillable
                                and _NETWORK.search(screen.text)),
                'account': bool(not field.secret and _ACCOUNT.search(
                    f'{field.name} {field.identity[4]}')),
                'username': accounts[0] if field.fillable and accounts else ''}


def _dot(value: Any) -> int:
    if not isinstance(value, int) or not 0 <= value <= 10_000:
        raise Refused('schema')
    return value

