"""An app's screen as text, with a number for everything that can be used.

This is where a model's view of the phone is made, so the rules about what it
may read are here: what is in a password or code field is never in the text,
and neither is anything that looks like a key, nor a secret that the house
filled in and an app then shows.
"""

from __future__ import annotations

import dataclasses
import re
import types
from typing import Iterable, Mapping
from xml.etree import ElementTree

from console_phone import risk

TEXT_MAX = 9000
NAME_MAX = 120
NEAR_MAX = 160
HINT_MAX = 40
ELEMENTS_MAX = 200
# A shorter secret is part of too many ordinary words to take out of a text.
SECRET_MIN = 6
_BOUNDS = re.compile(r'\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]')
_CONTROL = re.compile(
    '[\u0000-\u001f\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]+')
_KEY = re.compile(
    r'eyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{4,}|[A-Za-z0-9_\-+=~]{20,}')
_KEY_STARTS = re.compile(
    r'(sk|pk|rk)[-_]|gh[pousr]_|github_pat_|glpat-|xox[abprs]-|hf_|AKIA|AIza'
    r'|eyJ')
_DOTS = re.compile(r'[•●∙*·\s]+')
_CHECKS = ('CheckBox', 'Switch', 'SwitchCompat', 'ToggleButton',
           'SwitchMaterial', 'CheckedTextView')


# A field's place: its app, its maker's name for it, and where it is.
Spot = tuple[str, str, tuple[int, int, int, int]]


class ScreenError(Exception):
    """What Android said about the screen can't be understood."""


@dataclasses.dataclass(frozen=True)
class Element:
    """Something on the screen that can be used."""

    number: int
    kind: str  # button, checkbox, choice, slider or field
    name: str
    app: str  # the package it belongs to, as com.example.lights
    where: tuple[int, int, int, int]  # left, top, right, bottom
    point: tuple[int, int] | None  # where a tap reaches it, if anywhere
    risk: str
    near: str  # its own words and those right around it
    identity: tuple[str, ...]  # the same as long as it is the same thing
    on: bool = False
    enabled: bool = True
    secret: bool = False  # what is in it is never read out
    fillable: bool = False  # a password the house keeps may go in
    length: int = 0  # characters in a field now
    focused: bool = False  # what is typed goes here
    said: str = ''  # what is in an ordinary field

    @property
    def spot(self) -> Spot:
        return self.app, self.identity[4], self.where


@dataclasses.dataclass(frozen=True)
class Screen:
    """The screen at one moment."""

    app: str
    text: str
    elements: tuple[Element, ...]
    size: tuple[int, int]

    def find(self, number: int) -> Element | None:
        if 1 <= number <= len(self.elements):
            return self.elements[number - 1]
        return None

    def same(self, element: Element) -> Element | None:
        """Finds an element of an earlier screen, if it is still as it was."""
        found = [e for e in self.elements if e.identity == element.identity]
        return found[0] if len(found) == 1 else None

    @property
    def fillable(self) -> bool:
        return any(element.fillable for element in self.elements)


def _clean(text: str | None) -> str:
    return ' '.join(_CONTROL.sub(' ', text or '').split())


def _looks_like_key(word: str) -> bool:
    if _KEY_STARTS.match(word):
        return True
    bare = re.sub(r'[^A-Za-z0-9]', '', word)
    turns = sum(a.isdigit() != b.isdigit() for a, b in zip(bare, bare[1:]))
    return len(bare) >= 24 and turns >= 4


def veil(text: str, secrets: Iterable[str] = ()) -> str:
    """Takes keys, tokens and the given secrets out of a text."""
    for secret in secrets:
        if len(secret) >= SECRET_MIN:
            text = text.replace(secret, '(hidden)')
            text = text.replace(_clean(secret), '(hidden)')
    return _KEY.sub(
        lambda found: '(hidden)' if _looks_like_key(found[0]) else found[0],
        text)


class _Reader:
    """Reads one description of a screen."""

    def __init__(
        self, root: ElementTree.Element, app_name: str,
        secrets: Iterable[str], spots: Mapping[Spot, str]
    ) -> None:
        self._root = root
        self._spots = spots
        self._secrets = tuple(secrets)
        self._parents = {kid: node for node in root.iter() for kid in node}
        self._nodes = [node for node in root.iter('node')]
        self._order = {node: at for at, node in enumerate(self._nodes)}
        self._boxes = {node: _box(node) for node in self._nodes}
        self._usable = {node: self._kind(node) for node in self._nodes}
        whole = [box for box in self._boxes.values() if box]
        self.size = (max((box[2] for box in whole), default=0),
                     max((box[3] for box in whole), default=0))
        self._about = f'{app_name} {self._title()}'
        self._said = self._words(root)
        self.elements: list[Element] = []
        self.lines: list[str] = []

    def _words(self, node: ElementTree.Element) -> str:
        """All the words in a part of the screen, but none from its fields."""
        said: list[str] = []
        for inner in node.iter('node'):
            if self._usable.get(inner) == 'field':
                continue
            for word in (_clean(inner.get('text')),
                         _clean(inner.get('content-desc'))):
                if word and word not in said:
                    said.append(word)
        return ' '.join(said)

    def _title(self) -> str:
        top = self.size[1] * 0.15
        said = [
            _clean(node.get('text') or node.get('content-desc'))
            for node in self._nodes
            if self._boxes[node] and self._boxes[node][3] <= top
            and self._usable[node] != 'field'
        ]
        return ' '.join(word for word in said if word)[:NEAR_MAX]

    def _kind(self, node: ElementTree.Element) -> str | None:
        if not _box(node):
            return None
        sort = (node.get('class') or '').rsplit('.', 1)[-1]
        if sort.endswith('EditText') or sort == 'AutoCompleteTextView' \
                or node.get('password') == 'true':
            return 'field'
        if sort.endswith('SeekBar') or sort == 'Slider':
            return 'slider'
        if sort.endswith('RadioButton'):
            return 'choice'
        if sort in _CHECKS or node.get('checkable') == 'true':
            return 'checkbox'
        if node.get('clickable') == 'true':
            return 'button'
        if sort.endswith('Button') and not self._marks_parent(node):
            return 'button'
        return None

    def _marks_parent(self, node: ElementTree.Element) -> bool:
        """Whether this only says that what it's in is a button.

        Jetpack Compose, which many apps are made with, draws one button as
        two things: what is pressed, and a "Button" without words inside it.
        Taken for a second button, it would seem to cover the first.
        """
        parent = self._parents.get(node)
        return (parent is not None and parent.get('clickable') == 'true'
                and not _clean(node.get('text'))
                and not _clean(node.get('content-desc'))
                and len(node) == 0)

    def _id(self, node: ElementTree.Element) -> str:
        """The app maker's own name for it, in words."""
        bare = (node.get('resource-id') or '').rsplit('/', 1)[-1]
        bare = re.sub(r'(?<=[a-z0-9])(?=[A-Z])', ' ', bare)
        return re.sub(r'[_\W]+', ' ', bare).strip()

    def _in_title_bar(self, node: ElementTree.Element) -> bool:
        at = node
        while at is not None:
            if re.search(r'action.?bar|tool.?bar', at.get('resource-id') or '',
                         re.IGNORECASE):
                return True
            at = self._parents.get(at)
        return False

    def _label_before(self, node: ElementTree.Element) -> str:
        """The nearest words above a field that has no name of its own."""
        box = self._boxes[node]
        best, distance = '', 0.08 * self.size[1]
        for other in self._nodes[:self._order[node]]:
            at, said = self._boxes[other], _clean(other.get('text'))
            if not at or not said or self._usable[other] \
                    or self._in_title_bar(other):
                continue
            gap = box[1] - at[3]
            if -10 <= gap < distance and at[0] < box[2] and at[2] > box[0]:
                best, distance = said, gap
        return best

    def _name(self, node: ElementTree.Element, kind: str) -> str:
        if kind == 'field':
            said = (_clean(node.get('hint')) or _clean(node.get('content-desc'))
                    or self._label_before(node))
            # With no name at all, its text is the best there is: an empty
            # field gives its hint there.
            return said or self._id(node) or _clean(node.get('text'))
        return self._words(node) or self._id(node)

    def _near(self, node: ElementTree.Element, name: str) -> str:
        """Its own words and those around it, as "Garage door" by "Open"."""
        near, at = name, self._parents.get(node)
        while at is not None and self._boxes.get(at):
            box, said = self._boxes[at], self._words(at)
            if len(said) > NEAR_MAX or box[3] - box[1] > 0.35 * self.size[1]:
                break
            near = f'{name} {said}'
            at = self._parents.get(at)
        return f'{near} {self._label_before(node)}'

    def _point(self, node: ElementTree.Element) -> tuple[int, int] | None:
        """Where a tap reaches this, and not something inside or over it."""
        left, top, right, bottom = self._boxes[node]
        others = [
            self._boxes[other]
            for other in self._nodes[self._order[node] + 1:]
            if self._usable[other]
        ]
        for down in (0.5, 0.25, 0.75):
            for along in (0.5, 0.15, 0.85, 0.3, 0.7):
                x = int(left + (right - left) * along)
                y = int(top + (bottom - top) * down)
                if not any(o[0] <= x < o[2] and o[1] <= y < o[3]
                           for o in others):
                    return x, y
        return None

    def _add(self, node: ElementTree.Element, kind: str) -> None:
        raw, name = node.get('text') or '', self._name(node, kind)
        names = f'{name} {self._id(node)}'
        dots = bool(raw) and bool(_DOTS.fullmatch(raw))
        length = 0
        if kind == 'field':
            password = node.get('password') == 'true'
            hint = not dots and len(raw) <= HINT_MAX
            if hint:  # an empty field gives its hint as its text
                names = f'{names} {_clean(raw)}'
            if password and not dots:  # then it can only be the hint
                name = _clean(raw) if name in ('', self._id(node)) else name
            else:
                length = len(raw)
            spot = (node.get('package') or '', node.get('resource-id') or '',
                    self._boxes[node])
            secret = (password or spot in self._spots
                      or bool(risk.SECRET.search(names)
                              or risk.ONCE.search(names)))
            if spot in self._spots:
                name = self._spots[spot]
            elif secret and not password and name == _clean(raw) \
                    and re.search(r'\d', name):
                name = 'private'  # what somebody typed, not a hint
            if secret and _clean(raw) == name:
                length = 0
        else:
            secret = False
        name = veil(name, self._secrets)[:NAME_MAX] or 'no name'
        near = veil(self._near(node, name), self._secrets)
        element = Element(
            number=len(self.elements) + 1,
            kind=kind,
            name=name,
            app=node.get('package') or '',
            where=self._boxes[node],
            point=self._point(node),
            risk=risk.of(kind, name, near, self._about, self._said),
            near=near[:NEAR_MAX * 2],
            identity=(kind, name, node.get('package') or '',
                      node.get('class') or '', node.get('resource-id') or '',
                      node.get('bounds') or '', node.get('checked') or ''),
            on=node.get('checked') == 'true',
            enabled=node.get('enabled') != 'false',
            secret=secret,
            fillable=(kind == 'field' and node.get('password') == 'true'
                      and not risk.ONCE.search(names)),
            length=length,
            focused=node.get('focused') == 'true',
            said='' if secret or kind != 'field' else _clean(raw),
        )
        self.elements.append(element)
        self.lines.append(self._describe(element, raw, dots))

    def _describe(self, element: Element, raw: str, dots: bool) -> str:
        line = f'[{element.number}] {element.kind} “{element.name}”'
        if not element.enabled:
            line += ", can't be used yet"
        if element.kind in ('checkbox', 'choice'):
            return f'{line}: {"on" if element.on else "off"}'
        if element.kind != 'field':
            return line
        if element.secret:
            state = 'filled in' if dots or element.length else 'empty'
            who = ('fill puts a password the house keeps here, or the person '
                   'types it' if element.fillable
                   else 'only the person types here')
            return f'{line} ({state}; {who})'
        said = veil(_clean(raw), self._secrets)[:NAME_MAX]
        return f'{line}: “{said}”' if said else f'{line} (empty)'

    def read(self) -> None:
        self._walk(self._root)

    def _walk(self, node: ElementTree.Element) -> None:
        kind = self._usable.get(node)
        if kind and len(self.elements) < ELEMENTS_MAX:
            self._add(node, kind)
        elif node.tag == 'node' and not self._inside_usable(node):
            said = _clean(node.get('text')) or _clean(node.get('content-desc'))
            if said:
                self.lines.append(veil(said, self._secrets))
        for kid in node:
            self._walk(kid)

    def _inside_usable(self, node: ElementTree.Element) -> bool:
        """Whether a button already gave these words as its name."""
        at = self._parents.get(node)
        while at is not None:
            if self._usable.get(at) and len(self._words(at)) <= NAME_MAX:
                return True
            at = self._parents.get(at)
        return False


def _box(node: ElementTree.Element) -> tuple[int, int, int, int] | None:
    found = _BOUNDS.fullmatch(node.get('bounds') or '')
    if not found:
        return None
    left, top, right, bottom = (int(edge) for edge in found.groups())
    return (left, top, right, bottom) if right > left and bottom > top else None


def read(
    xml: str, app_name: str = '', secrets: Iterable[str] = (),
    spots: Mapping[Spot, str] = types.MappingProxyType({})
) -> Screen:
    """Makes a screen out of Android's description of it.

    Args:
      xml: What `uiautomator dump` wrote.
      app_name: The app's own name, if it's known. It helps tell a lock's app
        from a light's.
      secrets: What the house filled in, to be left out wherever it shows.
      spots: Fields that were private before, and the names they had. They
        still are, whatever an app has done to them since ("Show password").

    Returns:
      The screen.

    Raises:
      ScreenError: If it isn't a description of a screen.
    """
    if '<!DOCTYPE' in xml or '<!ENTITY' in xml:
        raise ScreenError('unexpected markup')
    try:
        root = ElementTree.fromstring(xml.encode())
    except ElementTree.ParseError:
        raise ScreenError('not a screen') from None
    first = root.find('.//node')
    app = (first.get('package') or '') if first is not None else ''
    reader = _Reader(root, f'{app_name} {app.replace(".", " ")}', secrets,
                     spots)
    reader.read()
    text = '\n'.join(reader.lines)[:TEXT_MAX]
    return Screen(app, text or '(nothing on this screen can be read)',
                  tuple(reader.elements), reader.size)
