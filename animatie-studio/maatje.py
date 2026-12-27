"""Een vast maatje: "maatje": "auto" laat in elke film een alpenkauw op Onkels hoed landen. Onkel zelf heeft niets in de gaten.

Halverwege trekt hij aan de veer, praat hij Onkel na, danst hij of valt hij in slaap, en als Onkel naar boven kijkt fluit hij onschuldig.
Aan het slot zit hij er weer en maakt hij na "Tschüss" een buiging. Welke streek het wordt hangt af van de tekst van de film, dus films
van dezelfde dag verschillen. Zelf kiezen: "maatje": "veer", "napraten", "dans" of "dutje".
De tekeningen staan klaar in beelden/vogel (gemaakt met vogel_teken.py), dus op de pc kost hij bijna geen tijd.
Hij komt niet in films over gevaar of ongevallen, niet bij de weerkaart, niet tijdens een clipje en niet als er onder het bord geen plek is.
"""
import json
import math
import os
import re
import zlib

import cv2

import teken as T
from vogel_acts import ACTS, FPS

STREKEN = ('veer', 'napraten', 'dans', 'dutje')
ERNST = r'lawine|ongeval|ongeluk|gewond|nood|overle[ed]|\bdood|dode|gevaar|vermist|redding|storm|\b140\b|\b112\b'
HOOGTE = .102                 # deel van de beeldhoogte, bij zoom 1
VLUCHT = .9                   # seconden vliegen, heen en terug
PLOF = .21                    # zo lang na het begin van de landing raken de poten de hoed
TREK = 30.                    # graden dat de veer meebuigt als hij trekt
LANG_BEELD = {n: len(a) for n, a in ACTS.items()}
LANG = {n: (k - 1) / FPS for n, k in LANG_BEELD.items()}
SLOT = 2.6                    # zo lang voor het laatste woord landt hij aan het slot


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
    eerst = STREKEN.index(wens) if wens in STREKEN else zlib.crc32(tekst.encode()) % len(STREKEN)
    keus = [wens] if wens in STREKEN else STREKEN[eerst:] + STREKEN[:eerst]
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
    tot = (slot if slot is not None else duur) - 3
    nieuw = []
    for streek in keus:                                         # past de eerste keus niet rond het midden, dan een andere streek
        d = duur_van(streek)
        kan = [t / 10 for t in range(50, int(max(0, tot - d) * 10))
               if vrij(t / 10, t / 10 + d, dicht + clips + vol + [(w, w + .8) for w in wissels])]
        if kan:
            t0 = min(kan, key=lambda t: abs(t + d / 2 - .45 * duur))
            nieuw.append((abs(t0 + d / 2 - .45 * duur) > .16 * duur, len(nieuw), dict(soort='maatje', van=t0, tot=round(t0 + d, 2), streek=streek)))
    nieuw = [min(nieuw, key=lambda n: n[:2])[2]] if nieuw else []
    if slot is not None:
        nieuw.append(dict(soort='maatje', van=round(slot, 2), streek='slot', krast=round(eind + .12, 2)))
    for l in nieuw:
        l['woorden'] = [w for w in woorden if w[1] > l['van']]
    o['bezoek'] = nieuw                                         # Onkel merkt er iets van
    i = lagen.index(o) + 1
    spec['lagen'] = lagen[:i] + nieuw + lagen[i:]
    for _, s in spec.get('_decors', []):
        k = s['lagen'].index(o) + 1
        s['lagen'] = s['lagen'][:k] + nieuw + s['lagen'][k:]
    return spec


# ---------- spelen: welk beeldje op welk moment, en wat Onkel ervan merkt
def _zacht(u):
    u = max(0., min(1., u))
    return u * u * (3 - 2 * u)


def verloop(l):
    """[(begin, act)] van een bezoek; begin in seconden vanaf het binnenvliegen. None = tot het volgende."""
    s = [(VLUCHT - PLOF, 'landing')]
    na = lambda: s[-1][0] + LANG[s[-1][1]]
    s.append((na(), 'rond'))
    if l['streek'] == 'slot':
        slot = l['krast'] - l['van']
        return s + [(na(), 'zit')] * (na() < slot - .05) + [(slot, 'buiging')]
    if l['streek'] == 'napraten':
        s.append((na(), 'praat'))
        s.append((s[-1][0] + 2.4, 'betrapt_p'))
    else:
        s.append((na(), l['streek']))
        if l['streek'] != 'dutje':
            s.append((na(), 'betrapt' if l['streek'] == 'veer' else 'betrapt_r'))
    return s + [(na(), 'opstijgen')]


def duur_van(streek):
    b, a = verloop(dict(streek=streek, van=0))[-1]
    return b + LANG[a] + VLUCHT - .1


def stand(l, t):
    """(beeldje, dx, dy) op tijd t; dx en dy zijn de afstand van de poten tot de hoed, in vogels."""
    u = t - l['van']
    if u < VLUCHT - PLOF:
        naam, i = 'heen', int(u * FPS + 1e-6) % LANG_BEELD['heen']
    else:
        S = verloop(l)
        b, naam = max((x for x in S if x[0] <= u + 1e-6), key=lambda x: x[0])
        i = int((u - b) * FPS + 1e-6)
        if naam == 'praat':                                     # beweegt zijn snavel op Onkels woorden, en zijn kop per woord een andere kant op
            w = next((k for k, (p, q) in enumerate(l['woorden']) if p <= t < q), None)
            return f"stand_praat{(w or 0) % 2}{0 if w is None else (1, 2, 1, 0)[int(t * 12) % 4]}", 0, 0
        if naam == 'zit':
            return 'stand_zit' + ('dicht' if i % 40 in (18, 19, 20) else '10' if 24 < i % 60 < 46 else '00'), 0, 0
        if naam == 'opstijgen' and i >= LANG_BEELD[naam]:
            naam, i = 'weg', (i - LANG_BEELD[naam]) % LANG_BEELD['weg']
        i = min(i, LANG_BEELD[naam] - 1)
    k = 1.
    if u < VLUCHT:                                              # scheert van links omhoog en remt af boven de hoed
        k = 1 - (1 - u / VLUCHT) ** 1.7
        return f'{naam}_{i:02d}', -4.6 * (1 - k), .40 * (1 - k)
    if l['streek'] != 'slot':
        b = verloop(l)[-1][0] + .18
        if u > b:
            k = (u - b) / (VLUCHT + .1)
            return f'{naam}_{i:02d}', -4.8 * k ** 1.5, .22 * _zacht(k * 2) - .25 * k * k
    return f'{naam}_{i:02d}', 0, 0


def invloed(p, bezoeken, t):
    """Wat Onkel merkt: een knikje als de vogel landt, een zwiep aan de veer als hij trekt, en dan kijkt hij naar boven."""
    for l in bezoeken:
        u = t - l['van']
        if u < 0 or t > l.get('tot', 1e9):
            continue
        p, hoofd, veer, hoed = dict(p), 0., 0., 0.
        dreun = lambda a, sterk, snel=16.: sterk * math.exp(-5 * (u - a)) * math.sin(snel * (u - a)) if u > a else 0.
        hoofd += dreun(VLUCHT, 7.)
        hoed += dreun(VLUCHT, 5., 20.)
        for b, a in verloop(l):
            if a == 'veer':
                for q in (.86, 1.08):
                    veer += dreun(b + q, 9., 26.)
                trek = _zacht((u - b - 1.28) / .16) * (u < b + 1.95)
                veer += -TREK * trek * (1 + .12 * math.sin(28 * u)) + dreun(b + 1.95, TREK * 1.2, 21.)
                hoed += 3. * trek
                hoofd += 2. * trek
            if a == 'dutje':
                hoed += dreun(b + 1.98, 6., 20.)
            if a == 'dans' and b < u < b + 2.3:
                hoed += 2.2 * math.sin(math.pi * (u - b - .12) / .29)
            if a == 'opstijgen':
                hoed += dreun(b + .16, 5., 20.)
            if a.startswith('betrapt'):
                k = _zacht((u - b + .10) / .13) * _zacht((b + .74 - u) / .13)
                if k > 0:
                    mix = lambda x, y: tuple(c + (d - c) * k for c, d in zip(x, y))
                    p.update(kijk=mix(p['kijk'], (0., 1.)), hoofd=mix(p['hoofd'], (-11., 5., 0.)), frons=p['frons'] * (1 - k) - .8 * k, verr=max(p['verr'], .9 * k))
                    if k > .4:
                        p['knip'] = 0                           # ook als hij net lacht met zijn ogen dicht
        h = p['hoofd']
        p.update(hoofd=(h[0] + hoofd, *h[1:]), veer=p['veer'] + veer, hoed=p['hoed'] + hoed)
    return p


def teken(fr, l, t, x, y, g, licht):
    """Zet hem met zijn poten op (x, y); g = zijn hoogte in beeldpunten. licht(laag, x, y, breedte) geeft hem het licht van de plek."""
    A = T.onthoud('vogel-ankers', lambda: json.load(open(os.path.join(T.BEELDEN, 'vogel', 'ankers.json'))))
    naam, dx, dy = stand(l, t)
    d = T.onthoud(('vogel', naam), lambda: T.lees(os.path.join(T.BEELDEN, 'vogel', naam + '.webp')))
    z = g / (1.1 * A['eenheid'])
    ax, ay = A['poten'][naam]
    x, y = x + dx * g, y + dy * g
    if abs(dx) < .02:
        T.schaduw(fr, x, y, .30 * g, .45)
    n, kaal = d.shape, d
    d = licht(d, x + (n[1] / 2 - ax) * z, y + (n[0] / 2 - ay) * z, n[1] * z)
    if d.shape != n:                                            # het licht kreeg een rand lucht van 40 beeldpunten om hem heen
        f = (d.shape[1] - 80) / n[1]
        eigen = cv2.copyMakeBorder(cv2.resize(kaal, (d.shape[1] - 80, d.shape[0] - 80), interpolation=cv2.INTER_AREA), 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
        d = cv2.addWeighted(d, .3, eigen, .7, 0)                # veel zachter dan bij Onkel, anders verbleken zijn dunne poten
        ax, ay, z = 40 + ax * f, 40 + ay * f, z / f
    T.leg(fr, d, (ax, ay), x, y, z)
