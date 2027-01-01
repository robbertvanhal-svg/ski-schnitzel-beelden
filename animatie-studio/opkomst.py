"""Hoe Onkel in beeld komt bij een film die met een vraag begint, zodat niet elke film hetzelfde opent.

    "opkomst": "auto"        kiest zelf: per film een andere, altijd dezelfde bij dezelfde vraag
    "opkomst": "sneeuw"      hij zit tot zijn kin in een hoop sneeuw en springt eruit (alleen buiten)
    "opkomst": "hup"         hij gluurt om de rand van het beeld en komt er met twee sprongetjes in
    "opkomst": "sta"         hij staat er gewoon

Na ruim een seconde is het voorbij. Wisselt het decor ("decors" of "plekken"), dan springt hij mee: omhoog op de ene plek, neer op de andere.
"meespringen": false zet dat uit. Bij een ernstig bericht staat hij er altijd gewoon."""
import json
import math
import re
import zlib

import cv2
import numpy as np

import houdingen as Hd
import leefdecor as Ld
import maatje as Mj
import teken as T

SOORTEN = ('sneeuw', 'hup', 'sta')
DUUR = 1.5                                    # daarna is er niets meer van te zien
OMHOOG, DIEP = (.10, .40), .40                # wanneer hij omhoog springt; zo diep zit hij, deel van zijn lengte
HUP, OPZIJ = (.10, .34, .58), .11            # begin, tussenlanding en einde van de sprongetjes; zover staat hij opzij, deel van de breedte
WIP = dict(zak=-.36, op=-.22, neer=.30, uit=.52, hoog=.11, diep=.075)      # sprong bij een decorwissel: seconden vanaf het midden van de sneeuwveeg, en delen van zijn lengte
DICHT = 1.3                                   # is hij groter in beeld dan dit, dan springt hij niet
WIT, SCHADUW = (252, 248, 242), (232, 206, 178)


def plan(spec):
    k = spec.get('opkomst')
    if not k or spec.get('stijl') != 'jaren50' or (spec.get('titel') or {}).get('vorm') != 'vraag' or spec.get('voorshots'):
        return spec
    if k not in SOORTEN + ('auto', True):
        raise SystemExit(f"Onbekende opkomst '{k}'. Kies uit: auto, {', '.join(SOORTEN)}")
    O = [l for l in spec.get('lagen', []) if l['soort'] == 'onkel']
    if len(O) != 1 or O[0].get('van') or O[0].get('vast') or O[0].get('uitrusting') == 'ski' or any(isinstance(O[0].get(q), list) for q in ('x', 'y', 'hoogte')):
        return spec
    a = spec.get('achtergrond', '')
    buiten = (a if isinstance(a, str) else a.get('naam', '')) in Ld.BUITEN
    alles = ' '.join(str(l.get(q, '')) for l in spec['lagen'] for q in ('kop', 'tekst')) + json.dumps(O[0].get('stem', ''), ensure_ascii=False)
    if re.search(Mj.ERNST, alles, re.I):
        return spec
    auto = k in ('auto', True)
    if auto:
        k = SOORTEN[zlib.crc32(str(spec['titel'].get('tekst', '')).encode()) % len(SOORTEN)]
    if k == 'sneeuw' and (not buiten or auto and O[0].get('y', .95) > .92):      # in het weerbericht staat hij zo laag dat zijn gezicht dan onder de knoppen van Instagram valt
        k = 'hup'
    if k == 'hup' and O[0].get('x', .5) > .5:             # hij komt van links
        k = 'sta'
    if k != 'sta':
        spec['_opkomst'] = k
    if spec.get('meespringen', True):
        spec['_wissels'] = _wissels(spec)
        spec['_wip'] = .035 if any(l['soort'] == 'kaart' for l in spec['lagen']) else WIP['hoog']       # onder de weerkaart is minder ruimte boven zijn hoed
    return spec


def _wissels(spec):
    """De decorwissels waarbij hij meespringt: niet als er een clipje speelt of als hij van dichtbij in beeld is."""
    S = sorted(spec.get('shots') or [], key=lambda s: s.get('van', 0))
    uit = []
    for s in sorted(d.get('van', 0) for d in spec.get('decors') or [])[1:]:
        a, b = s + WIP['zak'], s + WIP['uit']
        groot = any(q.get('zoom', 1) > DICHT and q.get('van', 0) < b and (i + 1 == len(S) or S[i + 1].get('van', 0) > a) for i, q in enumerate(S))
        clip = any(l['soort'] == 'clip' and l.get('van', 0) < b and (l.get('tot') or 1e9) > a for l in spec['lagen'])
        if a > DUUR and not groot and not clip:
            uit.append(s)
    return uit


def mee(spec, t):
    """(omhoog, ingedrukt) bij een decorwissel, als deel van zijn lengte."""
    for s in spec.get('_wissels', ()):
        q = t - s
        if WIP['zak'] < q < WIP['uit'] and spec.get('_shot', (1.,))[0] <= DICHT:
            if q < WIP['op']:
                return 0., WIP['diep'] * Hd.zacht((q - WIP['zak']) / (WIP['op'] - WIP['zak']))
            if q < WIP['neer']:
                u = (q - WIP['op']) / (WIP['neer'] - WIP['op'])
                return spec['_wip'] * 4 * u * (1 - u), WIP['diep'] * (1 - u / .12) if u < .12 else -.03 * math.sin(math.pi * (u - .12) / .88)
            u = (q - WIP['neer']) / (WIP['uit'] - WIP['neer'])
            return 0., WIP['diep'] * math.sin(math.pi * min(1., u * 1.15) ** .6) if u * 1.15 < 1 else 0.
    return 0., 0.


def verzet(spec, t, W, hoog):
    """(dx, dy) in beeldpunten: hoeveel Onkel nu van zijn plek staat."""
    k = spec.get('_opkomst')
    if not k or t > DUUR:
        return 0., 0.
    if k == 'sneeuw':
        a, b = OMHOOG
        u = (t - a) / (b - a)
        if u <= 0:
            return 0., hoog * (DIEP + .02 * Hd.zacht(t / a))      # nog even dieper, dan omhoog
        if u < 1:
            return 0., hoog * (DIEP + .02) * (1 - u) ** 2 - hoog * .07 * math.sin(math.pi / 2 * u) * u
        return 0., -hoog * .07 * max(0., 1 - ((t - b) / .16) ** 2) if t < b + .16 else 0.
    a, m, e = HUP
    if t <= a:
        return -OPZIJ * W, 0.
    if t >= e:
        return 0., 0.
    i = t >= m
    u = (t - (m if i else a)) / ((e - m) if i else (m - a))
    return -OPZIJ * W * (1 - (i + u) / 2), -hoog * .07 * 4 * u * (1 - u)


def _kleur(k, nacht):
    return tuple(int(c * f) for c, f in zip(k, (.90, .70, .64))) if nacht else k


def _hoop(fr, x, y, b, h, nacht):
    """De sneeuwhoop: een bobbelige berg met een blauwe schaduwkant en een inktlijn."""
    vaag = min(1., h / (.22 * b))                          # het laatste laagje vervloeit met de grond
    if h < 3:
        return
    s = np.linspace(0, math.pi, 60)
    r = 1 + .045 * np.sin(5 * s + .6) + .03 * np.sin(11 * s)
    q = np.stack([x - b * np.cos(s) * r, y - h * np.sin(s) ** .8 * r], 1)
    onder = np.stack([x + b * np.cos(s[1:-1]) * 1.0, y + .13 * b * np.sin(s[1:-1])], 1)
    P = np.int32(np.concatenate([q, onder]))
    m = np.zeros(fr.shape[:2], np.uint8)
    cv2.fillPoly(m, [P], 255, cv2.LINE_AA)
    v = np.empty_like(fr)
    v[:] = _kleur(WIT, nacht)
    cv2.ellipse(v, (int(x + .45 * b), int(y + .25 * h)), (int(.95 * b), int(.75 * h)), 0, 0, 360, _kleur(SCHADUW, nacht), -1, cv2.LINE_AA)
    cv2.ellipse(v, (int(x - .1 * b), int(y - .12 * h)), (int(.75 * b), int(.62 * h)), 0, 0, 360, _kleur(WIT, nacht), -1, cv2.LINE_AA)
    a = (m.astype(np.float32) / 255)[..., None] * vaag
    fr[:] = (fr * (1 - a) + v * a).astype(np.uint8)
    if vaag == 1:
        cv2.polylines(fr, [P[:60]], False, T.INKT[:3], max(3, round(b * .022)), cv2.LINE_AA)


def _kluiten(fr, x, y, maat, t, n, hoog, breed, nacht, zaad):
    """Kluitjes en stuifsneeuw die wegvliegen; t = seconden na de klap."""
    if not 0 <= t < .95:
        return
    H, W = fr.shape[:2]
    g = np.random.default_rng(zaad)
    k, u = 8, 1 - (1 - min(1., t / .85)) ** 2                    # het stuifsel is wazig: klein tekenen en vergroten
    m = np.zeros((H // k, W // k), np.float32)
    for _ in range(16):
        a, rr, op = g.uniform(-1, 1), g.uniform(.07, .16) * maat, g.uniform(.2, 1)
        cv2.circle(m, (int((x + a * breed * (.5 + .9 * u)) / k), int((y - rr * .4 - hoog * .45 * u * op) / k)), max(1, int(rr * (.5 + .9 * u) / k)), 1., -1)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), max(1., .035 * maat / k)), (W, H))[..., None] * .8 * max(0., 1 - t / .85) ** 1.3
    fr[:] = (fr * (1 - m) + np.array(_kleur(WIT, nacht), np.float32) * m).astype(np.uint8)
    rand = tuple(int(.55 * a + .45 * b) for a, b in zip(_kleur(SCHADUW, nacht), T.INKT[:3]))
    for _ in range(n):
        a, v, rr, w, laat = g.uniform(-1, 1), g.uniform(.25, 1.35), g.uniform(.008, .034) * maat, g.uniform(.5, .85), g.uniform(0, .09)
        bobbel = g.uniform(.72, 1.12, 9)
        q = (t - laat) / w
        if not 0 < q < 1:
            continue
        px, py = x + a * breed * (.45 + 1.7 * q), y - v * hoog * 4 * q * (1 - q) + .1 * maat * q * q
        h = np.arange(9) * 2 * math.pi / 9 + 5 * q * (1 if a > 0 else -1)
        P = np.int32(np.stack([px + rr * bobbel * np.cos(h), py + rr * bobbel * np.sin(h)], 1) * 8)
        cv2.fillPoly(fr, [P], _kleur(SCHADUW, nacht), cv2.LINE_AA, 3)
        cv2.circle(fr, (int(px - .16 * rr), int(py - .2 * rr)), max(1, int(.72 * rr)), _kleur(WIT, nacht), -1, cv2.LINE_AA)
        cv2.polylines(fr, [P], True, rand, max(1, round(.0035 * maat)), cv2.LINE_AA, 3)


def onder_de_grond(spec, t):
    return spec.get('_opkomst') == 'sneeuw' and t < OMHOOG[1]


def ervoor(fr, spec, t, x, y, hoog, nacht):
    """De hoop en de rondvliegende sneeuw, voor Onkel langs. (x, y) = waar zijn voeten horen te staan."""
    for s in spec.get('_wissels', ()):
        if spec.get('_shot', (1.,))[0] <= DICHT and (spec['achtergrond'] if isinstance(spec['achtergrond'], str) else spec['achtergrond'].get('naam')) in Ld.BUITEN:
            _kluiten(fr, x, y, hoog * .6, t - s - WIP['neer'], 0, hoog * .08, hoog * .22, nacht, 17)
    k = spec.get('_opkomst')
    if not k or t > DUUR:
        return
    if k == 'sneeuw':
        na = t - OMHOOG[0] - .06
        u = Hd.zacht(na / .55)                             # de hoop zakt in elkaar en loopt uit
        _hoop(fr, x, y + .02 * hoog, hoog * (.33 + .07 * u), hoog * .24 * (1 - u), nacht)
        _kluiten(fr, x, y - .16 * hoog * (1 - u), hoog, na, 26, hoog * .42, hoog * .30, nacht, 5)
    else:
        for i, m in enumerate(HUP[1:]):
            dx = -OPZIJ * spec['_maat'][0] * (.5 if i == 0 else 0)
            _kluiten(fr, x + dx, y, hoog * .55, t - m, 7, hoog * .07, hoog * .2, nacht, 11 + i)
