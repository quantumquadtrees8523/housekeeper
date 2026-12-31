"""The phone over HTTP: one door for the house's agent, one for a person.

The agent's door is `POST /v1/<what>` with the service's token, or with a pass
made from it that runs out (`make_pass`): whoever hands the phone to a house
keeps the token, and gives the house a pass at a time. The person's door is a
page, `/view`, whose own short-lived token is after the `#`, where
browsers keep it to themselves. Nothing that comes in or goes out is logged.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import http.server
import importlib.resources
import json
import logging
import time
from typing import Any, Callable

from console_phone import adb as adb_lib
from console_phone import phone as phone_lib

BODY_MAX = 8192
TOKEN_MIN = 32
PASS_KIND = 'p1'  # a pass's first part; Console's site makes the same ones
_LOG = logging.getLogger('console_phone')
STATUS = {
    'bad_token': 401,
    'schema': 400,
    'too_big': 413,
    'needs_yes': 403,
    'bad_yes': 403,
    'phone': 502,
    'unreadable': 502,
}  # every other refusal is 409
_PAGE_HEADERS = {
    'Content-Security-Policy':
        "default-src 'none'; img-src blob:; style-src 'unsafe-inline';"
        " script-src 'self'; connect-src 'self'; frame-ancestors 'self'",
    'Referrer-Policy': 'no-referrer',
}


def make_pass(token: str, until: float) -> str:
    """A pass for the agent's door that is good until then (Unix time)."""
    body = f'{PASS_KIND}.{int(until)}'
    signed = hmac.new(token.encode(), body.encode(), hashlib.sha256).digest()
    return f'{body}.{base64.urlsafe_b64encode(signed).decode().rstrip("=")}'


def _actions(
    phone: phone_lib.Phone,
) -> dict[str, tuple[Callable[..., dict[str, Any]], set[str], set[str]]]:
    """What the agent's door does: the call, its fields, and optional ones."""
    return {
        'look': (phone.look, set(), set()),
        'press': (phone.press, {'screen', 'number', 'alone'}, {'yes'}),
        'slide': (phone.slide, {'screen', 'number', 'percent', 'alone'},
                  {'yes'}),
        'write': (phone.write, {'screen', 'number', 'text'}, set()),
        'fill': (phone.fill, {'screen', 'number', 'secret', 'app'}, set()),
        'scroll': (phone.scroll, {'way'}, set()),
        'back': (phone.back, set(), set()),
        'apps': (phone.apps, set(), set()),
        'open': (phone.open, {'app'}, set()),
        'store': (phone.store, {'app'}, set()),
        'find': (phone.find, {'words'}, set()),
        'forget': (phone.forget, {'app'}, set()),
        'view': (phone.view, set(), set()),
        'state': (phone.state, set(), set()),
        'drive': (phone.drive, {'mine'}, set()),
    }


class _Handler(http.server.BaseHTTPRequestHandler):
    """One request."""

    server: 'Server'
    protocol_version = 'HTTP/1.1'
    timeout = 60

    def log_message(self, *_: Any) -> None:
        """Nothing about a request is logged."""

    def _send(self, status: int, body: bytes, kind: str,
              headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def _answer(self, act: Callable[[], dict[str, Any]]) -> None:
        try:
            status, answer = 200, act()
        except phone_lib.Refused as refused:
            status = STATUS.get(refused.reason, 409)
            answer = {'ok': False, 'reason': refused.reason, **refused.more}
        except adb_lib.AdbError as error:
            _LOG.warning('phone: %s', error)  # never what was typed
            status, answer = 502, {'ok': False, 'reason': 'phone'}
        body = json.dumps(answer, ensure_ascii=False).encode()
        self._send(status, body, 'application/json')

    def _bearer(self) -> str:
        said = self.headers.get('Authorization') or ''
        return said.removeprefix('Bearer ') if said.startswith('Bearer ') else ''

    def _body(self) -> dict[str, Any]:
        try:
            size = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            size = -1
        if not 0 <= size <= BODY_MAX:
            self.close_connection = True
            raise phone_lib.Refused('too_big' if size > 0 else 'schema')
        try:
            body = json.loads(self.rfile.read(size) or b'{}')
        except ValueError:  # its own words would quote the body
            raise phone_lib.Refused('schema') from None
        if not isinstance(body, dict):
            raise phone_lib.Refused('schema')
        return body

    def _person(self) -> phone_lib.Phone:
        if not self.server.phone.viewer(self._bearer()):
            raise phone_lib.Refused('bad_token')
        return self.server.phone

    def _agent(self, what: str, body: dict[str, Any]) -> dict[str, Any]:
        if not self.server.knows(self._bearer()):
            raise phone_lib.Refused('bad_token')
        call, needed, optional = self.server.actions[what]
        if not needed <= set(body) <= needed | optional:
            raise phone_lib.Refused('schema')
        return call(**body)

    def do_GET(self) -> None:  # pylint: disable=invalid-name
        if self.path == '/health':
            self._answer(lambda: {'ok': True})
        elif self.path in ('/view', '/view.js'):
            name = 'view.html' if self.path == '/view' else 'view.js'
            page = importlib.resources.files('console_phone') / name
            kind = 'text/html' if self.path == '/view' else 'text/javascript'
            self._send(200, page.read_bytes(), f'{kind}; charset=utf-8',
                       _PAGE_HEADERS)
        elif self.path == '/view/picture':
            try:
                picture = self._person().picture()
            except (phone_lib.Refused, adb_lib.AdbError) as error:
                refused = isinstance(error, phone_lib.Refused)
                self._send(401 if refused else 502, b'', 'text/plain')
                return
            self._send(200, picture, 'image/png')
        else:
            self._send(404, b'', 'text/plain')

    def do_POST(self) -> None:  # pylint: disable=invalid-name
        def act() -> dict[str, Any]:
            body = self._body()  # read first, so the connection can be reused
            if self.path == '/view/touch':
                return self._person().touch(body)
            if self.path == '/view/drive' and set(body) == {'mine'}:
                return self._person().drive(body['mine'])
            if self.path == '/view/state':
                return self._person().state()
            what = self.path.removeprefix('/v1/')
            if not self.path.startswith('/v1/') \
                    or what not in self.server.actions:
                raise phone_lib.Refused('schema')
            return self._agent(what, body)
        self._answer(act)


class Server(http.server.ThreadingHTTPServer):
    """Serves one phone."""

    daemon_threads = True

    def __init__(
        self, address: tuple[str, int], phone: phone_lib.Phone, token: str
    ) -> None:
        if len(token) < TOKEN_MIN:
            raise ValueError(f'the token needs {TOKEN_MIN} characters or more')
        self.phone = phone
        self.actions = _actions(phone)
        self._token = token
        super().__init__(address, _Handler)

    def knows(self, token: str) -> bool:
        """Whether this is the service's token, or a pass that's still good."""
        said = token.encode()
        if hmac.compare_digest(said, self._token.encode()):
            return True
        kind, _, rest = token.partition('.')
        until = rest.partition('.')[0]
        # Only the digits a pass is made with, and few enough to be a time.
        if kind != PASS_KIND or not until.isascii() or not until.isdigit() \
                or len(until) > 12:
            return False
        good = make_pass(self._token, int(until)).encode()
        return hmac.compare_digest(said, good) and time.time() < int(until)
