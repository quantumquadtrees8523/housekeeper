"""What a model gets to read of a screen."""

import pytest

from console_phone import screen as screen_lib
from tests import fakes

FIELD = '[40,200][680,280]'


def _one(xml, **more):
    read = screen_lib.read(xml, **more)
    assert len(read.elements) == 1, read.text
    return read.elements[0], read.text


def test_a_button_is_named_by_the_words_inside_it():
    element, text = _one(fakes.screen(fakes.node(
        'LinearLayout', '[0,0][720,100]',
        fakes.node('TextView', '[0,0][300,50]', text='Kitchen'),
        fakes.node('TextView', '[0,50][300,100]', text='2 lights'),
        clickable='true')))
    assert element.name == 'Kitchen 2 lights'
    assert text.count('Kitchen') == 1


def test_a_page_that_is_one_big_button_still_shows_all_its_words():
    lines = [fakes.node('TextView', f'[0,{n}0][700,{n}9]', text=f'Line number {n}')
             for n in range(20, 40)]
    _, text = _one(fakes.screen(
        fakes.node('ListView', '[0,0][720,1280]', *lines, clickable='true')))
    assert 'Line number 39' in text


def test_a_password_is_only_said_to_be_there():
    element, text = _one(fakes.screen(
        fakes.node('EditText', FIELD, text='•••••••', password='true',
                   content_desc='Password')))
    assert element.secret and element.fillable and element.length == 7
    assert '(filled in;' in text and '•' not in text


def test_an_empty_password_field_is_known_by_its_hint():
    element, text = _one(fakes.screen(
        fakes.node('EditText', FIELD, text='Your password', password='true')))
    assert element.fillable and element.length == 0
    assert '“Your password” (empty;' in text


@pytest.mark.parametrize('said', [
    {'resource_id': 'com.example:id/password_input'},
    {'content_desc': 'Password'},
    {'hint': 'One-time code'},
    {'resource_id': 'com.example:id/otpField'},
    {'content_desc': 'Card number'},
])
def test_a_shown_password_or_a_code_is_never_read_out(said):
    element, text = _one(fakes.screen(
        fakes.node('EditText', FIELD, text='hunter2-31415', **said)))
    assert element.secret and not element.fillable
    assert 'hunter2' not in text


def test_a_code_field_that_shows_dots_cant_be_filled_from_the_vault():
    element, _ = _one(fakes.screen(
        fakes.node('EditText', FIELD, text='', password='true',
                   content_desc='Verification code')))
    assert element.secret and not element.fillable


def test_a_hint_is_enough_to_make_a_field_private():
    element, text = _one(fakes.screen(
        fakes.node('EditText', FIELD, text='Verification code')))
    assert element.secret and not element.fillable
    assert '“Verification code” (empty; only the person' in text


def test_a_screens_title_isnt_a_fields_name():
    read = screen_lib.read(fakes.screen(
        fakes.node('ViewGroup', '[0,100][720,190]', fakes.node(
            'TextView', '[40,110][300,180]', text='Example Lights'),
            resource_id='android:id/action_bar'),
        fakes.node('EditText', FIELD, text='Email')))
    assert read.elements[0].name == 'Email'


def test_a_label_above_a_field_names_it():
    read = screen_lib.read(fakes.screen(
        fakes.node('TextView', '[40,150][300,190]', text='Password'),
        fakes.node('EditText', FIELD, text='hunter2-31415')))
    assert read.elements[0].name == 'Password'
    assert 'hunter2' not in read.text


def test_what_the_house_filled_in_is_hidden_wherever_it_shows():
    read = screen_lib.read(fakes.screen(
        fakes.node('TextView', '[0,0][700,50]', text='You typed blue horse 9'),
        fakes.node('Button', '[0,60][700,99]', text='Retry blue horse 9')),
        secrets=['blue horse 9'])
    assert 'blue horse' not in read.text
    assert 'blue horse' not in str(read.elements)


def test_what_looks_like_a_key_is_hidden():
    key = 'a1b2c3d4e5f6a7b8c9d0e1f2a3b4'
    read = screen_lib.read(fakes.screen(
        fakes.node('TextView', '[0,0][700,50]', text=f'Token {key}')))
    assert key not in read.text and '(hidden)' in read.text


def test_a_tap_on_a_row_misses_the_switch_inside_it():
    read = screen_lib.read(fakes.screen(fakes.node(
        'LinearLayout', '[0,0][720,100]',
        fakes.node('Switch', '[300,0][420,100]', checkable='true'),
        text='Kitchen', clickable='true')))
    row, switch = read.elements
    assert not 300 <= row.point[0] < 420
    assert 300 <= switch.point[0] < 420


def test_a_compose_button_is_one_button_and_can_be_pressed():
    element, _ = _one(fakes.screen(fakes.node(
        'View', '[553,194][696,290]',
        fakes.node('TextView', '[585,222][664,262]', text='Install'),
        fakes.node('Button', '[553,202][696,282]'), clickable='true')))
    assert element.name == 'Install' and element.point == (624, 242)


def test_a_button_with_words_inside_another_still_counts():
    read = screen_lib.read(fakes.screen(fakes.node(
        'View', '[0,0][720,200]',
        fakes.node('Button', '[500,50][700,150]', text='Unlock'),
        clickable='true')))
    assert [element.name for element in read.elements][1:] == ['Unlock']


def test_what_is_wholly_covered_has_nowhere_to_tap():
    read = screen_lib.read(fakes.screen(
        fakes.node('Button', '[100,100][200,200]', text='Under'),
        fakes.node('Button', '[0,0][720,1280]', text='Over')))
    assert read.elements[0].point is None


def test_a_button_knows_what_it_belongs_to():
    read = screen_lib.read(fakes.screen(
        fakes.node('TextView', '[0,300][700,340]', text='Garage door'),
        fakes.node('Button', '[0,350][350,400]', text='Go'),
        fakes.node('TextView', '[0,900][700,940]', text='Hallway light'),
        fakes.node('Button', '[0,950][350,990]', text='On')))
    assert [element.risk for element in read.elements] == ['always', 'low']


def test_a_screen_without_words_says_so():
    assert 'nothing on this screen' in screen_lib.read(fakes.screen()).text


@pytest.mark.parametrize('xml', [
    '', '<hierarchy', '<!DOCTYPE a [<!ENTITY b "c">]><hierarchy>&b;</hierarchy>'])
def test_anything_else_is_refused(xml):
    with pytest.raises(screen_lib.ScreenError):
        screen_lib.read(xml)
