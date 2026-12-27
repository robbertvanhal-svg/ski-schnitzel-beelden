"""Een vast maatje: "maatje": "auto" laat in elke film een alpenkauw op Onkels hoed landen. Onkel zelf heeft niets in de gaten.

Halverwege pikt hij aan de veer, praat hij Onkel na of kijkt hij mee, en als Onkel naar boven kijkt doet hij alsof er niets is.
Aan het slot zit hij er weer en krast hij na "Tschüss". Welke streek het wordt hangt af van de tekst van de film, dus films
van dezelfde dag verschillen. Zelf kiezen: "maatje": "veer", "napraten" of "meekijken".
Hij komt niet in films over gevaar of ongevallen, niet bij de weerkaart, niet tijdens een clipje en niet als er onder het bord geen plek is.
"""
import re
import zlib

import teken as T

STREKEN = ('veer', 'napraten', 'meekijken')
ERNST = r'lawine|ongeval|ongeluk|gewond|nood|overle[ed]|\bdood|dode|gevaar|vermist|redding|storm|\b140\b|\b112\b'
DUUR = 5.6                    # seconden dat hij halverwege blijft
HOOGTE = .098                 # deel van de beeldhoogte, bij zoom 1
VLUCHT = .75                  # seconden vliegen, heen en terug
SLOT = 2.3                    # zo lang voor het laatste woord landt hij aan het slot


def _vast(o, k, d):
    v = o.get(k, d)
    return None if isinstance(v, list) else v


def _tekst(lagen):
    return ' '.join(str(l.get(k, '')) for l in lagen for k in ('kop', 'tekst', 'bij', 'prent') if l['soort'] in ('bord', 'prent', 'ondertitel'))


def _woorden(o):
    """Alle gesproken woorden als (begin, eind) in de film."""
    st = o.get('stem') or []
    return [(s.get('van', 0) + b, s.get('van', 0) + b + d) for s in (st if isinstance(st, list) else [st])
            if isinstance(s.get('woorden'), list) for b, d, _ in s['woorden']]


def _plek(lagen, W, H, hoed):
    """De stukken film waarin een bord te laag hangt om eronder op de hoed te zitten."""
    vol = []
    for l in lagen:
        if l['soort'] == 'bord' and not isinstance(l.get('y', .5), list):
            g = T.bord(l.get('kop', ''), l.get('tekst', ''), int(l.get('breedte', .8) * W), l.get('stijl', 'papier'), l.get('tag', ''))
            if l.get('y', .5) + g.shape[0] / 2 / H > hoed - HOOGTE - .004:
                vol.append((l.get('van', 0), l.get('tot') or 1e9))
    return vol


def _knip(shots, t):
    """Vanaf t het hele beeld laten zien, zodat er boven de hoed plek is."""
    uit = []
    for s in shots:
        if s.get('tot', 1e9) <= t or s.get('zoom', 1.) < 1.1:
            uit.append(s)
        elif s['van'] >= t - 1.2:                               # te kort om eerst nog dichtbij te zijn
            uit.append(dict(van=s['van'], zoom=1., naar=1.03, tot=s['tot']))
        else:
            uit += [dict(s, tot=t), dict(van=t, zoom=1., naar=1.03, tot=s['tot'])]
    return uit


def maatje(spec):
    """Na regie en decors: zoekt de goede momenten en zet de laag "maatje" erbij."""
    wens, lagen, duur = spec.get('maatje'), spec.get('lagen', []), spec.get('duur', 0)
    onkels = [l for l in lagen if l['soort'] == 'onkel']
    if not wens or spec.get('stijl') != 'jaren50' or len(onkels) != 1 or duur < 14 or any(l['soort'] == 'kaart' for l in lagen):
        return spec
    o, tekst = onkels[0], _tekst(lagen)
    x, y, h = _vast(o, 'x', .5), _vast(o, 'y', .95), _vast(o, 'hoogte', .62)
    woorden = _woorden(o)
    if None in (x, y, h) or y - h < .36 or o.get('van') or o.get('uitrusting', 'dracht') != 'dracht' or not woorden or re.search(ERNST, tekst, re.I):
        return spec
    subs = [s for _, s in spec.get('_decors', [])] or [spec]
    streek = wens if wens in STREKEN else STREKEN[zlib.crc32(tekst.encode()) % len(STREKEN)]
    eind = max(e for _, e in woorden)
    slot = max(0., min(eind - SLOT, duur - 2.8))
    dicht = [(s['van'], s.get('tot', duur)) for q in subs for s in q.get('shots', []) if s.get('zoom', 1.) > 1.1]
    clips = [(l.get('van', 0), l.get('tot') or duur) for l in lagen if l['soort'] == 'clip']
    wissels = [v - .4 for v, _ in spec.get('_decors', [])[1:]]
    vol = _plek(lagen, *spec['_maat'], y - .97 * h)
    vrij = lambda a, b, V: all(b <= p or a >= q for p, q in V)
    if vrij(slot, duur, clips + vol) and all(w <= slot - .5 for w in wissels):
        for s in [spec] + [s for s in subs if s is not spec]:
            if s.get('shots'):
                s['shots'] = _knip(s['shots'], slot)
    else:
        slot = None
    # halverwege: het vrije stuk dat het dichtst bij 45% van de film ligt
    tot = (slot if slot is not None else duur) - 5
    kan = [t / 10 for t in range(50, int(max(0, tot - DUUR) * 10))
           if vrij(t / 10, t / 10 + DUUR, dicht + clips + vol + [(w, w + .8) for w in wissels])]
    nieuw = []
    if kan:
        t0 = min(kan, key=lambda t: abs(t + DUUR / 2 - .45 * duur))
        nieuw.append(dict(soort='maatje', van=t0, tot=round(t0 + DUUR, 2), streek=streek))
        o['blik'] = [t0 + 2.75, t0 + 3.75]                      # dan kijkt Onkel even omhoog
    if slot is not None:
        nieuw.append(dict(soort='maatje', van=round(slot, 2), streek='slot', krast=round(eind + .12, 2)))
    for l in nieuw:
        l['woorden'] = [w for w in woorden if w[1] > l['van']]
    i = lagen.index(o) + 1
    spec['lagen'] = lagen[:i] + nieuw + lagen[i:]
    for _, s in spec.get('_decors', []):
        k = s['lagen'].index(o) + 1
        s['lagen'] = s['lagen'][:k] + nieuw + s['lagen'][k:]
    return spec


def zacht(u):
    u = max(0., min(1., u))
    return u * u * (3 - 2 * u)


def stand(l, t):
    """(pose, dx, dy, spiegel) op tijd t; dx en dy zijn de afstand tot de hoed, in eigen lengtes."""
    u = t - l['van']
    slag = ('vl0', 'vl1', 'vl2', 'vl3', 'vl2', 'vl1')[int(t * 14 + 1e-6) % 6]
    if u < VLUCHT:                                              # van links boven, onder het bord door, op de hoed
        k = zacht(u / VLUCHT)
        return slag, -5.2 * (1 - k), -.5 - .25 * (1 - k), False
    weg = l.get('tot', 1e9) - t
    if weg < VLUCHT:                                            # en terug naar links
        k = (1 - weg / VLUCHT) ** 1.6
        return ('vh0', 'vh2')[int(t * 14) % 2] if k < .3 else slag, -5.6 * k, -.5 - .3 * k, True
    u -= VLUCHT
    plof = .10 * max(0., 1 - u / .18)                           # veert even door bij het landen
    praat = any(a <= t < b for a, b in l.get('woorden', [])) and int(t * 9) % 2 == 0
    if l['streek'] == 'slot':
        if t >= l['krast']:
            return ('zitv3' if (t - l['krast']) % .5 < .3 and t - l['krast'] < 1. else 'zitv'), 0, plof, False
        return ('zit4' if u < .2 else 'zit3' if praat else 'zit0'), 0, plof, False
    if u < .2:
        return 'zit4', 0, plof, False
    if u < .8:
        return ('zitv' if u < .5 else 'zitv2'), 0, 0, False     # wie kijkt daar?
    if 1.9 <= u < 3.05:                                         # Onkel kijkt omhoog: doodstil doen alsof er niets is
        return 'zitv', 0, 0, False
    na = u >= 3.05
    if l['streek'] == 'veer':
        return ('hapt' if (u * 2.6) % 1 < .5 else 'zit4'), 0, 0, True
    if l['streek'] == 'napraten':
        return ('zitv3' if praat else 'zitv'), 0, 0, False
    return ('zit2' if (u * 1.1) % 1 < .5 else 'zit1'), 0, 0, na
