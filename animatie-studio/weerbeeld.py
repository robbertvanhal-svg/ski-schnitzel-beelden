"""Het weer van elke plaats ook echt laten gebeuren: "weerbeeld": true in een film met een weerkaart.

Zolang een pin op de kaart oplicht, hoort het beeld erbij: hoe meer verse sneeuw er op het bord staat, hoe dichter de bui,
zonlicht en geen vlok bij zon, regen bij regen, en bij de koudste plaats (-8 graden of kouder) een rillende Onkel (zonder blauw licht of bevroren snor: zijn uiterlijk blijft hetzelfde).
Alles komt uit de pins ("icoon", "temp") en het bord ("3 cm") van de film zelf; er wordt niets bij verzonnen.
In het overzicht en bij de groet valt de gewone sneeuw van de film.
"""
import math
import re

import cv2
import numpy as np

import teken as T

WISSEL = .7                    # seconden waarin het ene weer in het andere overgaat
KOUD = -8                      # vanaf hier rilt Onkel, en alleen bij de koudste plaats
RUST = dict(vlok=None, midden=0., voor=0., bui=0., zon=0., koud=0., grijs=0., regen=0.)
_VOOR = np.random.default_rng(21).random((40, 4))
_MIDDEN = np.random.default_rng(23).random((300, 4))
_REGEN = np.random.default_rng(22).random((260, 3))


def _weer(pin, cm, koudst):
    s, i = dict(RUST), pin.get('icoon')
    if i == 'sneeuw':
        cm = .5 if cm is None else cm
        s.update(vlok=min(760., 60 + 60 * cm), midden=min(300., 26 * cm), voor=min(40., 3. * cm), bui=min(1., cm / 9))
    else:
        s.update(vlok=0., zon={'zon': 1., 'zonwolk': .65}.get(i, 0.), regen=float(i == 'regen'), grijs=float(i in ('wolk', 'regen')))
    s['koud'] = float(koudst)
    return s


def plan(spec):
    """Zet '_weerbeeld' klaar: [(begin, weer)]. Zonder kaart met pins gebeurt er niets."""
    kaart = next((l for l in spec.get('lagen', []) if l['soort'] == 'kaart' and l.get('pins') and l.get('licht')), None)
    if not spec.get('weerbeeld') or not kaart or 'duur' not in spec:
        return spec
    gewoon = next((l.get('aantal', 200) for l in spec['lagen'] if l['soort'] == 'sneeuw'), 0)
    pins, uit = kaart['pins'], [(0., {**RUST, 'vlok': float(gewoon)})]
    kou = sorted(p.get('temp', 0) for p in pins)
    for t, i in kaart['licht']:
        if not 0 <= i < len(pins):
            uit.append((t, dict(uit[0][1])))
            continue
        bord = next((l for l in spec['lagen'] if l['soort'] == 'bord' and abs(l.get('van', 0) - t) < .3), {})
        m = re.search(r'(\d+(?:[.,]\d+)?) cm', bord.get('tekst', ''))
        g = pins[i].get('temp', 0)
        uit.append((t, _weer(pins[i], float(m[1].replace(',', '.')) if m else None, g <= KOUD and g == kou[0] and kou.count(g) == 1)))
    spec['_weerbeeld'] = uit
    for l in spec['lagen']:
        if l['soort'] == 'onkel' and isinstance(l.get('houding'), list):
            l['houding'] = _rillen(l['houding'], uit, spec['duur'])
    return spec


def _rillen(sleutels, P, duur):
    """Bij de koudste plaats slaat hij in de tweede helft van de zin zijn armen om zich heen."""
    for k, (t, w) in enumerate(P):
        if w['koud']:
            tot = P[k + 1][0] if k + 1 < len(P) else duur
            a = t + max(1.2, (tot - t) * .45)
            na = [s for s in sleutels if s[0] >= tot - .3]
            sleutels = [s for s in sleutels if s[0] < a - .4] + [[round(a, 2), 'rillen']] + (na or [[round(tot, 2), 'vertel']])
    return sleutels


def nu(P, t):
    k = max(i for i, (a, _) in enumerate(P) if i == 0 or t >= a - WISSEL / 2)
    w = P[k][1]
    u = (t - P[k][0]) / WISSEL + .5
    if k == 0 or u >= 1:
        return w
    u = u * u * (3 - 2 * u)
    return {n: P[k - 1][1][n] * (1 - u) + w[n] * u for n in w}


def lucht(fr, P, t, per_seconde):
    """Achter Onkel: de vlokken van deze plaats, elke vlok groeit of krimpt rustig als de bui dichter of dunner wordt."""
    n = nu(P, t)['vlok']
    T.sneeuw(fr, t, int(n + .999), per_seconde, n)


def ervoor(fr, P, t, per_seconde):
    """Over Onkel heen, onder de borden: licht van de zon, kou, regen en een paar grote vlokken vlak voor de camera."""
    w = nu(P, t)
    H, W = fr.shape[:2]
    if w['grijs']:                     # bij kou geen blauw licht over Onkel: zijn eigen uiterlijk blijft ongewijzigd (alleen rillen)
        g = w['grijs']
        fr = cv2.transform(fr, np.diag((1 - .05 * g, 1 - .08 * g, 1 - .11 * g)).astype(np.float32))
    if w['bui']:                       # een dichte bui houdt licht tegen; zo zijn witte vlokken ook voor de witte piste te zien
        b = w['bui']
        fr = cv2.transform(fr, np.diag((1 - .13 * b, 1 - .22 * b, 1 - .29 * b)).astype(np.float32))
    if w['zon']:
        fr = cv2.transform(fr, np.diag((1 - .05 * w['zon'], 1 + .02 * w['zon'], 1 + .06 * w['zon'])).astype(np.float32))
        golf = .92 + .08 * math.sin(t * 1.3)
        fr = cv2.add(fr, cv2.convertScaleAbs(T.onthoud(('zonnestralen', W, H), lambda: _stralen(W, H)), alpha=w['zon'] * golf))
    td = math.floor(t * per_seconde + 1e-6) / per_seconde
    if w['regen']:
        for x, y, z in _REGEN[:int(len(_REGEN) * w['regen'])]:
            X, Y = (x - td * .10) % 1.05 * W, ((y + td * (1.3 + .5 * z)) % 1.1 - .05) * H
            cv2.line(fr, (int(X), int(Y)), (int(X - 5 - 4 * z), int(Y + 38 + 34 * z)), (224, 206, 186), 2 + int(2 * z), cv2.LINE_AA)
    for i, (x, y, z, p) in enumerate(_MIDDEN[:int(w['midden'] + .999)]):
        r = (3 + 4.5 * z) * W / 1080 * min(1., w['midden'] - i)
        X, Y = ((x + .03 * math.sin(td * 1.3 + p * 6) + td * .05) % 1.04 - .02) * W, ((y + td * (.16 + .16 * z)) % 1.04 - .02) * H
        cv2.circle(fr, (int(X * 8), int(Y * 8)), int(8 * r), (246, 250, 252), -1, cv2.LINE_AA, 3)
    for i, (x, y, z, p) in enumerate(_VOOR[:int(w['voor'] + .999)]):
        r = (9 + 8 * z) * W / 1080 * min(1., w['voor'] - i)
        X = ((x + .05 * math.sin(td * 1.4 + p * 6) + td * .07) % 1.08 - .04) * W
        Y = ((y + td * (.30 + .16 * z)) % 1.08 - .04) * H
        cv2.circle(fr, (int(X * 8), int(Y * 8)), int(8 * r), (232, 243, 250), -1, cv2.LINE_AA, 3)
    return fr


def _stralen(W, H):
    """Zachte bundels zonlicht van rechtsboven over de sneeuw; in het klein getekend en vergroot."""
    w, h = W // 4, H // 4
    g = np.zeros((h, w), np.uint8)
    bron = (int(w * 1.12), int(h * .16))
    for hoek, dik, kracht in ((108, 5., 70), (121, 7., 105), (136, 5., 80), (150, 8., 95), (165, 4., 60)):
        p = [bron] + [(int(bron[0] + 1.6 * h * math.cos(math.radians(hoek + s))), int(bron[1] + 1.6 * h * math.sin(math.radians(hoek + s)))) for s in (-dik, dik)]
        laag = np.zeros_like(g)
        cv2.fillPoly(laag, [np.array(p, np.int32)], kracht, cv2.LINE_AA)
        g = cv2.add(g, laag)
    g = cv2.GaussianBlur(g, (0, 0), 7).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    g *= np.clip(1.15 - np.hypot((xx - bron[0]) / w, (yy - bron[1]) / h) * .62, .15, 1)
    return cv2.resize(np.clip(g[..., None] * np.array((.36, .72, .95), np.float32), 0, 255).astype(np.uint8), (W, H))
