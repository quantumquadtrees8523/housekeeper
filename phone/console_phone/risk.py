"""What pressing something in an app could do.

The same six kinds as Console's web browser (page.js in console-integration):

  free     known to be harmless: a menu, a search, "next"
  low      a light, a plug or a scene
  usual    sends, saves, books or signs in
  serious  deletes, signs out, installs, allows
  unsure   nobody has thought of it, or it is in another language
  always   money, a new account, agreeing to terms, and anything that opens,
           locks, arms or heats: a person says yes each time

The lists are copies of page.js's, cut to what apps have. Keep them alike.
"""

from __future__ import annotations

import re


def _any(words: str) -> re.Pattern[str]:
    return re.compile(words, re.IGNORECASE)


SECRET = _any(
    r'pass(word|code|phrase|wd)|\bpwd\b|\bpin\b|\botp\b|one.?time|2fa'
    r'|verification.?code|security.?(code|answer)|\bcv[vc]\b'
    r'|card.?(number|no)\b|iban|routing|account.?number|\bssn\b'
    r'|social.?security|passport|licen[cs]e.?number')
# What was sent to the person just now, or is on a card or an ID. Never filled.
ONCE = _any(
    r'\bpin\b|\botp\b|one.?time|2fa|two.?(factor|step)|verif'
    r'|security.?(code|answer|question)|\bcode\b|\bcv[vc]\b|card|iban|routing'
    r'|account.?number|\bssn\b|social.?security|passport|licen[cs]e|captcha'
    r'|recovery|backup')

_JOINS = _any(
    r'\b(sign ?up|register|join|create (an? |my |your |new |free )*account'
    r'|open (an? |my |your |new )*account|get started|enrol?l)\b')
_TERMS = _any(r'\b(agree|accept|consent)\b|\bterms\b|\bconditions\b')
_MONEY = _any(
    r'\b(pay|payment|buy|purchase|order now|place (the |your |my |an )?order'
    r'|check ?out|donate|transfer|tip|one.?click|top ?up|upgrade'
    r'|start (my |your |a )?(free )?trial|subscribe|premium)\b')
_PRICE = _any(r'[$€£¥₹]\s?\d|\d\s?(€|£|kr\b|zł|usd\b|eur\b|gbp\b)')
_TOTAL = _any(
    r'\b(order total|grand total|amount due|total due|total to pay'
    r'|due (today|now)|total)\b[^\n]{0,24}([$€£¥₹]\s?\d|\d\s?€)')
_GUARDED = _any(
    r'\b((un)?lock(s|ed|ing)?|dead ?bolts?|garage|gates?|(dis)?arm(ed)?'
    r'|alarms?|sirens?|security system|thermostats?|heat(ers?|ing)?|furnace'
    r'|boiler|ovens?|stoves?|cooktop|hob|fireplace|sauna|space heater)\b')
_GUARDED_APP = _any(
    r'\b((smart|door) locks?|dead ?bolts?|garage|gate opener|alarm system'
    r'|security system|thermostats?|heat(ers?|ing)|furnace|boiler|sauna)\b')
_GUARDED_DO = _any(
    r'^(open|close|(un)?lock|(dis)?arm|turn (on|off)|on|off|start|stop)\b')
_SERIOUS = _any(
    r'\b(delete|remove|erase|cancel|deactivate|reset|sign ?out|log ?out'
    r'|password|unlink|unpair|revoke|install|uninstall|update|download'
    r'|allow|while using the app|only this time|apply (now|for)'
    r'|close (my |your |the )?account)\b')
_USUAL = _any(
    r'\b(sign ?in|log ?in|login|send|submit|book|reserve|save|post|publish'
    r'|share|reply|confirm|approve|decline|request|claim|add|schedule'
    r'|continue|turn (on|off)|enable|disable|set|apply|done|edit|change'
    r'|create|start|connect)\b|^(on|off|ok|okay|yes)$')
_LAMPS = _any(
    r'\b(lights?|lamps?|bulbs?|dimmers?|plugs?|smart outlets?|scenes?'
    r'|brightness|colou?r temperature|led strips?|night ?lights?)\b')
_LAMPS_DO = _any(
    r'^(turn (it )?(on|off)|on|off|toggle|power|power (on|off)|dim(mer)?'
    r'|bright(er|ness)?|warm(er)?|cool(er)?|activate|run( scene)?)$')
_NOT_LAMPS = _any(
    r'mail|notif|privacy|marketing|shar(e|ed|ing)|account|public|delete'
    r'|remove|firmware|reset|store|shop|cart')
_SAFE = _any(
    r'^(search|find|next|previous|prev|back|navigate up|show|see|view|more'
    r'|more options|load more|read more|menu|main menu|home|filters?|sort'
    r'|expand|collapse|details|learn more|skip|dismiss|not now|no,? thanks?'
    r'|wait|show password|hide password|don.?t allow|deny)$')
_SIGNS = _any(r'\b(sign ?in|log ?in|login)\b|^(continue|next|submit)$')


def signs(name: str) -> bool:
    """Whether a button by this name sends a sign-in form."""
    return bool(_SIGNS.search(name))


def of(kind: str, name: str, near: str, about: str, screen: str = '') -> str:
    """Says which of the six kinds something on the screen is.

    Args:
      kind: What it is: button, checkbox, choice, slider or field.
      name: Its own words.
      near: Its own words and those right around it, as "Front door Unlock".
      about: The app's name and the screen's title.
      screen: All the words on the screen.

    Returns:
      One of free, low, usual, serious, unsure and always.
    """
    where = f'{near} {about}'
    guarded = bool(_GUARDED.search(f'{where} {screen}'))
    lamp = bool(_LAMPS.search(near)) and not _GUARDED.search(near)
    if _GUARDED_DO.search(name) and guarded and not lamp:
        return 'always'
    if kind == 'field':
        return 'always' if _GUARDED.search(near) and not SECRET.search(near) \
            else 'free'
    if _SAFE.search(name):
        return 'free'
    if _GUARDED.search(near):
        return 'always'
    if _GUARDED_APP.search(about) or _MONEY.search(name) \
            or _TOTAL.search(screen):
        return 'always'
    if _PRICE.search(near) or _JOINS.search(name) or _TERMS.search(name):
        return 'always'
    if _SERIOUS.search(name):
        return 'serious'
    if _LAMPS.search(where) and not _NOT_LAMPS.search(near) and (
            kind in ('checkbox', 'slider') or _LAMPS_DO.search(name)):
        return 'low'
    if _USUAL.search(name):
        return 'usual'
    # "Press and hold", with a lock somewhere on the screen.
    return 'always' if guarded else 'unsure'
