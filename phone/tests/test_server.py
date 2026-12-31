"""Who gets in, and what is written down."""

import http.client
import json
import threading
import time

import pytest

from console_phone import phone as phone_lib
from console_phone import server as server_lib
from tests import fakes

TOKEN = 't' * 40


@pytest.fixture(name='ask')
def _ask():
    phone = phone_lib.Phone(fakes.FakeAdb(fakes.screen(
        fakes.node('EditText', '[0,0][720,99]', text='', password='true',
                   content_desc='Password'))), settle_seconds=0)
    server = server_lib.Server(('127.0.0.1', 0), phone, TOKEN)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def ask(path, body=None, token=TOKEN, method='POST'):
        link = http.client.HTTPConnection(*server.server_address, timeout=5)
        said = body if isinstance(body, bytes) else json.dumps(body or {})
        link.request(method, path, said if method == 'POST' else None,
                     {'Authorization': f'Bearer {token}'})
        answer = link.getresponse()
        got = answer.read()
        link.close()
        is_json = answer.headers['Content-Type'] == 'application/json'
        return answer.status, json.loads(got) if is_json else got

    yield ask
    server.shutdown()
    server.server_close()


def test_every_action_needs_the_token(ask):
    for what in ('look', 'press', 'fill', 'view', 'drive', 'forget'):
        assert ask(f'/v1/{what}', token='wrong')[0] == 401
        assert ask(f'/v1/{what}', token='')[0] == 401
    assert ask('/v1/look')[0] == 200


def test_the_persons_token_opens_only_the_persons_door(ask):
    token = ask('/v1/view')[1]['path'].partition('#')[2]
    assert ask('/view/picture', token=token, method='GET')[0] == 200
    assert ask('/v1/look', token=token)[0] == 401
    assert ask('/view/picture', token=TOKEN, method='GET')[0] == 401
    ask('/v1/view')
    assert ask('/view/picture', token=token, method='GET')[0] == 401


def test_only_the_expected_body_is_taken(ask):
    assert ask('/v1/look', {'more': 1})[1]['reason'] == 'schema'
    assert ask('/v1/press', {'screen': 'a'})[1]['reason'] == 'schema'
    assert ask('/v1/_put', {})[1]['reason'] == 'schema'
    assert ask('/v1/look', b'not json')[1]['reason'] == 'schema'
    assert ask('/v1/look', b' ' * 9000)[0] == 413


def test_nothing_of_a_request_is_logged(ask, capfd, caplog):
    seen = ask('/v1/look')[1]['screen']
    status, _ = ask('/v1/fill', {
        'screen': seen, 'number': 1, 'secret': 'blue horse 9',
        'app': 'com.example.lights'})
    assert status == 200
    ask('/v1/look', b'{"blue horse 9"')
    out = capfd.readouterr()
    assert 'horse' not in out.out + out.err + caplog.text


def test_a_short_token_is_refused():
    with pytest.raises(ValueError):
        server_lib.Server(('127.0.0.1', 0), None, 'short')


def test_a_pass_opens_the_agents_door_until_it_runs_out(ask):
    good = server_lib.make_pass(TOKEN, time.time() + 60)
    assert ask('/v1/look', token=good)[0] == 200
    late = server_lib.make_pass(TOKEN, time.time() - 1)
    assert ask('/v1/look', token=late)[0] == 401
    assert ask('/view/picture', token=good, method='GET')[0] == 401


def test_a_pass_cant_be_made_or_stretched_without_the_token(ask):
    until = int(time.time()) + 60
    kind, _, signed = server_lib.make_pass(TOKEN, until).split('.')
    for wrong in (server_lib.make_pass('x' * 40, until),
                  f'{kind}.{until + 9}.{signed}', f'{kind}.{until}.',
                  f'{kind}.{until}', f'{kind}.+{until}.{signed}',
                  f'{kind}.0{until}.{signed}', f'p2.{until}.{signed}',
                  f'{kind}.\u00b2.{signed}', f'{kind}.{"9" * 5000}.{signed}'):
        assert ask('/v1/look', token=wrong)[0] == 401, wrong[:40]


def test_a_pass_is_the_one_consoles_site_makes():
    """Its contract, protocol/phone.md in console-home, has the same words."""
    assert server_lib.make_pass(TOKEN, 1800000000.9) == (
        'p1.1800000000.'
        'PoXnUigOJG6bcFXPz-YlSfZL7iogZU40vUWy5vrfKjI')
