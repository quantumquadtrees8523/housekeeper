"""What waits for a yes. Run with `python3 -m pytest` in phone/."""

import pytest

from console_phone import risk


def _of(name, kind='button', near='', about='Example Lights', screen=''):
    return risk.of(kind, name, f'{name} {near}'.strip(), about, screen)


@pytest.mark.parametrize('name, near', [
    ('Unlock', 'Front door'), ('Open', 'Garage door'), ('Off', 'House alarm'),
    ('Buy now', ''), ('Upgrade', ''), ('Try premium', ''), ('Get', '$4.99'),
    ('Create account', ''), ('I agree', ''), ('Accept terms', ''),
    ('Sign up', ''), ('On', 'Heater'),
])
def test_always_waits(name, near):
    assert _of(name, near=near) == 'always'


@pytest.mark.parametrize('kind', ['checkbox', 'slider', 'choice', 'button'])
def test_heat_and_locks_always_wait_however_they_are_set(kind):
    assert _of('Living room', kind, 'Thermostat 20 degrees') == 'always'


def test_an_app_for_locks_is_careful_with_every_button():
    assert _of('Go', about='Smart lock') == 'always'
    assert _of('Next', about='Smart lock') == 'free'


def test_a_total_makes_everything_wait_but_the_harmless():
    screen = 'Your basket Order total $12.00'
    assert _of('Continue', screen=screen) == 'always'
    assert _of('Back', screen=screen) == 'free'


def test_a_lock_elsewhere_on_the_screen():
    screen = 'Front door lock Hallway light'
    assert _of('Press and hold', screen=screen) == 'always'
    assert _of('Open', screen=screen) == 'always'
    assert _of('On', near='Hallway light', screen=screen) == 'low'
    assert _of('Lamp', 'checkbox', screen=screen) == 'low'


@pytest.mark.parametrize('name, kind, near, expected', [
    ('Lamp', 'checkbox', '', 'low'),
    ('Kitchen', 'checkbox', 'Ceiling light', 'low'),
    ('Brightness', 'slider', '', 'low'),
    ('Sign in', 'button', '', 'usual'),
    ('Remove light', 'button', '', 'serious'),
    ('Install', 'button', '', 'serious'),
    ('Allow', 'button', '', 'serious'),
    ('Sign out', 'button', '', 'serious'),
    ('Aceptar', 'button', '', 'unsure'),
    ('no name', 'button', '', 'unsure'),
    ('Not now', 'button', '', 'free'),
    ("Don't allow", 'button', '', 'free'),
])
def test_the_rest(name, kind, near, expected):
    about = 'Example' if name in ('Aceptar', 'no name') else 'Example Lights'
    assert _of(name, kind, near, about) == expected
