"""The rules an agent can't talk its way round."""

import time

import pytest

from console_phone import adb as adb_lib
from console_phone import phone as phone_lib
from tests import fakes

APP = 'com.example.lights'
DOOR = fakes.node('Button', '[0,400][720,500]', text='Unlock door')
LAMP = fakes.node('Switch', '[0,200][720,300]', text='Lamp', checkable='true')
SECRET = fakes.node('EditText', '[0,600][720,700]', text='', password='true',
                    content_desc='Password')
EMAIL = fakes.node('EditText', '[0,700][720,800]', text='old', hint='Email')
SIGN_IN = fakes.node('Button', '[0,800][720,900]', text='Sign in')
EVERY = list(phone_lib.ALONE)


@pytest.fixture(name='adb')
def _adb():
    return fakes.FakeAdb(
        fakes.screen(LAMP, DOOR, SECRET, EMAIL, SIGN_IN))


@pytest.fixture(name='phone')
def _phone(adb):
    return phone_lib.Phone(adb, settle_seconds=0)


def _refused(reason, call, *args, **more):
    with pytest.raises(phone_lib.Refused) as refused:
        call(*args, **more)
    assert refused.value.reason == reason
    return refused.value.more


def test_a_lamp_goes_without_a_yes(adb, phone):
    phone.press(phone.look()['screen'], 1, ['free', 'low'])
    assert adb.done == [('tap', 360, 250)]


def test_a_lock_waits_at_every_level_and_nobody_can_let_it_through(adb, phone):
    seen = phone.look()['screen']
    _refused('needs_yes', phone.press, seen, 2, EVERY)
    for odd in (['always'], [{}], 'free', None):
        _refused('schema', phone.press, seen, 2, odd)
    _refused('bad_yes', phone.press, seen, 2, EVERY, yes='made up')
    assert not adb.done


def test_a_yes_works_once_and_for_that_button_only(adb, phone):
    seen = phone.look()['screen']
    yes = _refused('needs_yes', phone.press, seen, 2, [])['yes']
    _refused('bad_yes', phone.press, seen, 1, [], yes=yes)
    _refused('bad_yes', phone.press, seen, 2, [], yes=yes)  # used up
    yes = _refused('needs_yes', phone.press, seen, 2, [])['yes']
    seen = phone.press(seen, 2, [], yes=yes)['screen']
    _refused('bad_yes', phone.press, seen, 2, [], yes=yes)
    assert len(adb.done) == 1


def test_a_yes_for_one_door_doesnt_open_another(adb, phone):
    def door(name):
        return fakes.screen(
            fakes.node('TextView', '[0,300][700,340]', text=name),
            fakes.node('Button', '[0,350][350,400]', text='Open'))
    adb.xml = door('Garage door')
    asked = _refused('needs_yes', phone.press, phone.look()['screen'], 1, [])
    assert 'Garage door' in asked['near']
    seen = phone.look()['screen']
    adb.xml = door('Front gate')
    _refused('changed', phone.press, seen, 1, [], yes=asked['yes'])
    _refused('bad_yes', phone.press, phone.look()['screen'], 1, [],
             yes=asked['yes'])
    assert not adb.done


def test_nothing_is_pressed_when_the_screen_changed(adb, phone):
    seen = phone.look()['screen']
    adb.xml = fakes.screen(LAMP.replace('Lamp', 'Door lock'))
    _refused('changed', phone.press, seen, 1, EVERY)
    _refused('old_screen', phone.press, 'another', 1, EVERY)
    assert not adb.done


def test_a_switch_that_was_flipped_meanwhile_isnt_flipped_back(adb, phone):
    seen = phone.look()['screen']
    adb.xml = adb.xml.replace('checked="false"', 'checked="true"')
    _refused('changed', phone.press, seen, 1, EVERY)


def test_a_password_goes_only_where_it_belongs(adb, phone):
    seen = phone.look()['screen']
    _refused('wrong_app', phone.fill, seen, 3, 'blue horse 9', 'com.other.app')
    _refused('person_only', phone.fill, seen, 4, 'blue horse 9', APP)
    _refused('person_only', phone.write, seen, 3, 'a guess')
    _refused('too_short', phone.fill, seen, 3, '1234', APP)
    _refused('cant_type', phone.fill, seen, 3, 'pässword', APP)
    assert not adb.done


def test_a_filled_password_never_comes_back(adb, phone):
    phone.fill(phone.look()['screen'], 3, 'blue horse 9', APP)
    assert ('type', 'blue horse 9') in adb.done
    adb.xml = fakes.screen(
        fakes.node('TextView', '[0,0][700,50]', text='Bad: blue horse 9'))
    assert 'blue' not in str(phone.look())


def test_a_private_field_stays_private_when_an_app_shows_it(adb, phone):
    bare = {'class': 'android.widget.EditText'}
    adb.xml = fakes.screen(fakes.node(
        'EditText', '[0,600][720,700]', text='•••••', password='true', **bare))
    phone.look()
    adb.xml = fakes.screen(fakes.node(
        'EditText', '[0,600][720,700]', text='what they typed', **bare))
    assert 'typed' not in str(phone.look())


def test_a_code_somebody_typed_isnt_taken_for_a_name(adb, phone):
    for said in ('Verification code', '314159'):
        adb.xml = fakes.screen(fakes.node(
            'EditText', '[0,600][720,700]', text=said))
        text = phone.look()['text']
    assert '314159' not in text and '“Verification code” (filled in' in text


def test_signing_in_needs_no_yes_only_with_the_filled_password(adb, phone):
    empty, seen = adb.xml, phone.look()['screen']
    _refused('needs_yes', phone.press, seen, 5, [])
    bare = 'text="" resource-id="" class="android.widget.EditText"'
    full = empty.replace(bare, bare.replace('text=""', 'text="••••"'))
    adb.type = lambda text: setattr(adb, 'xml', full)
    seen = phone.fill(seen, 3, 'blue horse 9', APP)['screen']
    seen = phone.press(seen, 5, [])['screen']
    _refused('needs_yes', phone.press, seen, 5, [])  # once
    seen = phone.fill(seen, 3, 'blue horse 9', APP)['screen']
    adb.xml = empty  # it's gone: another screen, or a refusal
    _refused('needs_yes', phone.press, phone.look()['screen'], 5, [])


def test_writing_replaces_what_was_there(adb, phone):
    phone.write(phone.look()['screen'], 4, 'someone@example.com')
    assert adb.done[1:] == [('clear', 3), ('type', 'someone@example.com')]


def test_the_agent_has_no_part_in_the_persons_turn(adb, phone):
    seen = phone.look()['screen']
    phone.view()
    phone.drive(True)
    for call, args in ((phone.look, ()), (phone.press, (seen, 1, EVERY)),
                       (phone.back, ()), (phone.open, (APP,)),
                       (phone.scroll, ('down',))):
        _refused('theirs', call, *args)
    phone.touch({'x': 5, 'y': 6})
    phone.view()  # a new way in doesn't take it from them
    _refused('theirs', phone.look)
    phone.drive(False)
    _refused('not_theirs', phone.touch, {'x': 5, 'y': 6})
    _refused('old_screen', phone.press, seen, 1, EVERY)
    assert adb.done == [('tap', 5, 6)]


def test_what_was_allowed_runs_out_while_the_machine_sleeps(
        adb, phone, monkeypatch):
    seen = phone.look()['screen']
    yes = _refused('needs_yes', phone.press, seen, 2, [])['yes']
    way_in = phone.view()['path'].split('#')[1]
    phone.drive(True)
    assert phone.viewer(way_in) and phone.state()['state'] == 'theirs'
    later = time.time() + 3600  # only the time of day moves on in a sleep
    monkeypatch.setattr(time, 'time', lambda: later)
    assert not phone.viewer(way_in)
    assert phone.state()['state'] == 'agent'
    _refused('not_theirs', phone.touch, {'x': 5, 'y': 6})
    phone.drive(False)
    seen = phone.look()['screen']
    asked = _refused('needs_yes', phone.press, seen, 2, [])['yes']
    monkeypatch.setattr(time, 'time', lambda: later + 3600)
    _refused('bad_yes', phone.press, seen, 2, [], yes=asked)
    assert yes != asked and not adb.done


@pytest.mark.parametrize('app', [
    'x; rm -rf /', "a.b'", 'nodots', None, 'a.b\nc', 'a.' + 'b' * 300])
def test_an_app_is_an_id_and_nothing_else(adb, phone, app):
    for call in (phone.open, phone.store, phone.forget):
        _refused('schema', call, app)
    assert not adb.scripts


def test_an_app_that_doesnt_come_up_isnt_said_to_be_open(adb):
    phone = phone_lib.Phone(adb, settle_seconds=0, open_seconds=0)
    assert phone.open(APP)['ok']
    adb.xml = adb.xml.replace(APP, 'com.example.home')
    _refused('not_opened', phone.open, APP)


def test_apps_that_arent_there(phone):
    _refused('not_installed', phone.open, 'com.other.app')
    _refused('no_store', phone.store, 'com.other.app')


def test_a_slow_start_is_waited_out(adb, phone):
    answers = iter([adb_lib.AdbError('slow')] * 3)
    shell = adb.shell

    def slow(script, timeout=30):
        for error in answers:
            raise error
        return shell(script, timeout)

    adb.shell = slow
    phone.prepare()
    assert any('wm dismiss-keyguard' in script for script in adb.scripts)


def test_a_message_that_an_app_is_slow_is_waited_away(adb, phone):
    behind = adb.xml
    adb.xml = fakes.screen(fakes.node(
        'Button', '[0,0][720,99]', text='Wait', package='android',
        resource_id='android:id/aerr_wait'))
    adb.tap = lambda x, y: setattr(adb, 'xml', behind)
    assert phone.look()['app'] == APP


@pytest.mark.parametrize('ours_works', [True, False])
def test_a_moving_screen_is_read_by_our_own_reader_first(monkeypatch, ours_works):
    ran = []

    def run(command, **_):
        ran.append(command[-1] if 'ReadScreen' in command[-1] else command[4:])
        ours = 'ReadScreen' in command[-1]
        said = b'' if ours and not ours_works else fakes.screen().encode()
        return type('Done', (), {'returncode': 0, 'stdout': said})

    monkeypatch.setattr(adb_lib.subprocess, 'run', run)
    one = adb_lib.Adb('one')
    one.add_reader()
    ran.clear()
    assert '<hierarchy' in one.dump()
    assert 'ReadScreen' in ran[0] and len(ran) == (1 if ours_works else 2)


def _typing(phone, adb, *fields):
    adb.xml = fakes.screen(*fields)
    phone.view()
    phone.drive(True)


def test_the_house_hears_which_field_a_person_typed_in(adb, phone):
    email = fakes.node('EditText', '[0,100][720,200]', text='a@b.example',
                       hint='Email')
    secret = fakes.node('EditText', '[0,300][720,400]', text='••',
                        password='true', hint='Password', focused='true')
    _typing(phone, adb, email, secret)
    answer = phone.touch({'text': 'hunter-seven'})
    assert answer['typed'] == {
        'app': APP, 'before': 2, 'password': True, 'network': False,
        'account': False,
        'username': 'a@b.example'}
    assert 'hunter' not in str(answer) and adb.done == [('type', 'hunter-seven')]
    # An app that shows it afterwards doesn't show it to the agent.
    adb.xml = fakes.screen(
        fakes.node('TextView', '[0,0][720,99]', text='hunter-seven it is'))
    phone.drive(False)
    assert 'hunter' not in phone.look()['text']


def test_a_code_isnt_a_password_to_keep_and_an_email_is_an_account(adb, phone):
    code = fakes.node('EditText', '[0,300][720,400]', password='true',
                      hint='Verification code', focused='true')
    _typing(phone, adb, code)
    assert phone.touch({'text': '123456'})['typed']['password'] is False
    _typing(phone, adb, fakes.node(
        'EditText', '[0,500][720,600]', hint='Email', focused='true'))
    typed = phone.touch({'text': 'a@b.example'})['typed']
    assert typed['account'] is True and typed['password'] is False


def test_the_wifis_password_isnt_taken_for_the_apps(adb, phone):
    said = fakes.node('TextView', '[0,0][720,99]', text='Connect to Wi-Fi')
    _typing(phone, adb, said, fakes.node(
        'EditText', '[0,300][720,400]', password='true', hint='Password',
        focused='true'))
    assert phone.touch({'text': 'hunter-seven'})['typed']['network'] is True


def test_typing_still_works_when_the_field_isnt_clear(adb, phone):
    _typing(phone, adb, SECRET, EMAIL)  # neither has the cursor
    assert phone.touch({'text': 'hello'}) == {'ok': True}
    adb.xml = 'not a screen'
    assert phone.touch({'text': 'there'}) == {'ok': True}
    assert adb.done == [('type', 'hello'), ('type', 'there')]


def test_apps_go_by_the_names_people_know(adb):
    adb.names = f'{APP}\tMy  lights\nother.app\tNot listed\n'
    adb._reads_moving = True
    assert adb.apps() == {APP: 'My  lights'}
    adb.names = ''
    assert adb.apps() == {APP: APP}


def test_a_search_of_the_store_is_only_ever_words(adb, phone):
    _refused('no_store', phone.find, "x'; rm -rf / #")
    said = [script for script in adb.scripts if 'market' in script][-1]
    assert "q=x%27%3B%20rm%20-rf%20%2F%20%23'" in said
    for odd in ('', 'a' * 101, None):
        _refused('schema', phone.find, odd)


def test_typing_travels_on_standard_input(monkeypatch):
    ran = []

    def run(command, **more):
        ran.append((command, more['input']))
        return type('Done', (), {'returncode': 0, 'stdout': b''})

    monkeypatch.setattr(adb_lib.subprocess, 'run', run)
    adb_lib.Adb('one').type("a %s b'c")
    (command, script), = ran
    assert not any('b' in word and "'" in word for word in command)
    assert script.decode().splitlines() == [
        "input text a%s%", "input text 's%sb'\"'\"'c'"]
    with pytest.raises(adb_lib.AdbError):
        adb_lib.Adb('one').type('line\nbreak')
    assert len(ran) == 1
