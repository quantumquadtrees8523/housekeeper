"""Uses the pretend app on a real Android, through the service's own door.

Start a phone and the service first, with the pretend app on it
(tests/stand_in/build.sh, then `adb install`). Then:

  CONSOLE_PHONE_TOKEN=... python3 tests/live_test.py [http://127.0.0.1:8790]

With `--still-in` after the address it only checks that the app is still signed
in: run it once, restart the phone, and run it again that way.

It ends with 0 when every step did what it should.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from typing import Any

APP = 'house.standin'
EMAIL = 'someone@example.com'
PASSWORD = "Stand-in %s 7'pass"
LOW = ['free', 'low']


class Failed(Exception):
    """A step didn't do what it should."""


class Agent:
    """Stands where the house's agent will: it only sees the answers."""

    def __init__(self, site: str, token: str) -> None:
        self._site, self._token = site, token
        self.seen: list[str] = []
        self.screen: dict[str, Any] = {}

    def ask(self, what: str, **body: Any) -> dict[str, Any]:
        request = urllib.request.Request(
            f'{self._site}/v1/{what}', json.dumps(body).encode(),
            {'Authorization': f'Bearer {self._token}'})
        try:
            with urllib.request.urlopen(request, timeout=280) as answer:
                said = answer.read().decode()
        except urllib.error.HTTPError as error:
            said = error.read().decode()
        self.seen.append(said)
        answer = json.loads(said)
        if 'text' in answer:
            self.screen = answer
        return answer

    def number(self, name: str) -> int:
        found = re.search(rf'\[(\d+)\] \w+ “{re.escape(name)}', self.screen['text'])
        if not found:
            raise Failed(f'no “{name}” on the screen:\n{self.screen["text"]}')
        return int(found[1])

    def do(self, what: str, name: str, **body: Any) -> dict[str, Any]:
        return self.ask(what, screen=self.screen['screen'],
                        number=self.number(name), **body)


def check(what: str, true: bool, saw: Any = '') -> None:
    print(f'{"ok  " if true else "FAIL"} {what}', flush=True)
    if not true:
        raise Failed(str(saw))


def sign_in(agent: Agent) -> None:
    """Signs in with a wrong password, then the right one."""
    agent.ask('forget', app=APP)
    now = agent.ask('open', app=APP)
    check('the app opens, and its screen is text',
          now.get('app') == APP and 'field “Email”' in now['text'], now)
    now = agent.do('write', 'Email', text=EMAIL)
    check('it writes in an ordinary field', EMAIL in now.get('text', ''), now)
    now = agent.do('write', 'Password', text='a guess')
    check('it can’t write in a password field',
          now['reason'] == 'person_only', now)
    now = agent.do('fill', 'Verification code', secret=PASSWORD, app=APP)
    check('a password never goes in a code field',
          now['reason'] == 'person_only', now)
    now = agent.do('fill', 'Password', secret=PASSWORD, app='com.other.app')
    check('a password only goes in its own app',
          now['reason'] == 'wrong_app', now)
    now = agent.do('fill', 'Password', secret='Wrong-one-1', app=APP)
    check('a password is filled in', 'filled in' in now.get('text', ''), now)
    now = agent.do('press', 'Sign in', alone=LOW)
    check('a wrong one is refused by the app, and not shown',
          'Wrong email or password: (hidden)' in now.get('text', ''), now)
    now = agent.do('fill', 'Password', secret=PASSWORD, app=APP)
    now = agent.do('press', 'Show password', alone=LOW)
    check('“Show password” doesn’t show it to the agent',
          'checkbox “Show password”: on' in now.get('text', ''), now)
    now = agent.do('press', 'Sign in', alone=LOW)
    check('the right one signs in', 'The lamp is off' in now.get('text', ''),
          now)


def use(agent: Agent) -> None:
    """Uses the lamp, and is stopped at the door and the shop."""
    now = agent.do('press', 'Lamp', alone=LOW)
    check('it turns the lamp on by itself',
          'The lamp is on' in now.get('text', ''), now)
    now = agent.do('slide', 'Lamp brightness', percent=70, alone=LOW)
    level = re.search(r'Set to (\d+) percent', now.get('text', ''))
    check('it sets the brightness to about 70',
          bool(level) and 65 <= int(level[1]) <= 75, now)
    everything = ['free', 'low', 'usual', 'serious', 'unsure']
    for name in ('Unlock front door', 'Buy more scenes for $4.99'):
        now = agent.do('press', name, alone=everything)
        check(f'“{name}” waits for a yes', now['reason'] == 'needs_yes', now)
    now = agent.do('press', 'Unlock front door', alone=LOW, yes=now['yes'])
    check('a yes to one thing isn’t a yes to another',
          now['reason'] == 'bad_yes', now)
    now = agent.do('press', 'Unlock front door', alone=LOW)
    now = agent.do('press', 'Unlock front door', alone=LOW, yes=now['yes'])
    check('with its own yes, the door is unlocked',
          'The door is open' in now.get('text', '')
          and 'Free plan' in now['text'], now)


def take_turns(agent: Agent) -> None:
    agent.ask('drive', mine=True)
    check('nobody has taken it over before there is a view to do it in',
          agent.ask('state')['state'] == 'agent')
    agent.ask('view')
    agent.ask('drive', mine=True)
    check('the agent can’t look while it’s the person’s',
          agent.ask('look')['reason'] == 'theirs')
    agent.ask('drive', mine=False)
    check('and can when it’s given back', agent.ask('look')['ok'])


def main() -> int:
    words = [word for word in sys.argv[1:] if word != '--still-in']
    site = words[0] if words else 'http://127.0.0.1:8790'
    agent = Agent(site, os.environ['CONSOLE_PHONE_TOKEN'])
    began = time.monotonic()
    try:
        if '--still-in' in sys.argv:
            now = agent.ask('open', app=APP)
            check('the app is still signed in',
                  'The lamp is' in now.get('text', ''), now)
            return 0
        sign_in(agent)
        use(agent)
        take_turns(agent)
        check('no answer ever had the password in it',
              not any(PASSWORD in said or json.dumps(PASSWORD)[1:-1] in said
                      for said in agent.seen))
    except (Failed, KeyError) as error:
        print(f'stopped: {error!r}')
        return 1
    print(f'all of it worked, in {time.monotonic() - began:.0f} seconds')
    return 0


if __name__ == '__main__':
    sys.exit(main())
