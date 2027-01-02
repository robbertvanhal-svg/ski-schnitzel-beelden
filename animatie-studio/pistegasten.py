"""Op de grote lege sneeuwvlakte achter Onkel skiën kleine mensen de berg af: bochtjes, een pluimpje sneeuw en een spoor dat weer vervaagt.

Alleen overdag in de decors van BANEN, en niet in een film over gevaar of een gesloten piste. Aan zodra er een "opkomst" in het json-bestand
staat; "pistegasten": false zet het uit. Alles volgt uit de tijd t. Armen blijven altijd laag en gebogen."""
import math
import re

import cv2
import numpy as np

import maatje as Mj
import teken as T

DICHT = Mj.ERNST + r'|gesloten|\bdicht\b|verbod|verboden|steenslag'
JASJES = ((52, 62, 214), (60, 184, 244), (176, 132, 40), (112, 160, 62))             # b, g, r: rood, geel, blauw, groen
# per decor: van en tot (deel van de tekening), lengte van de skiër boven en onder, zijwaartse uitslag, bochten, duur, en achter welke rand hij verdwijnt
BANEN = {
    'piste': [dict(van=(.47, .462), tot=(.66, .74), maat=(.018, .105), uit=(.018, .085), bocht=4.5, duur=7.5, begin=.6, rust=5.5),
              dict(van=(.60, .466), tot=(.44, .74), maat=(.017, .100), uit=(.014, .075), bocht=4.0, duur=8.5, begin=8.2, rust=4.5)],
    'bergtop': [dict(van=(.605, .512), tot=(.575, .672), maat=(.020, .040), uit=(.014, .020), bocht=4.0, duur=6.5, begin=.8, rust=5.0, rand=.6455),
                dict(van=(.70, .516), tot=(.90, .672), maat=(.020, .040), uit=(.014, .032), bocht=3.5, duur=7.0, begin=5.4, rust=4.5, rand=.650)],
}


def mag(spec):
    """Horen er skiërs in deze film?"""
    if not spec.get('opkomst') or spec.get('pistegasten') is False or spec.get('nacht'):
        return False
    return not re.search(DICHT, ' '.join(str(l.get(k, '')) for l in spec.get('lagen', []) for k in ('kop', 'tekst')), re.I)


def plan(spec):
    if mag(spec):
        for s in [spec] + [d[1] for d in spec.get('_decors', [])]:
            s['_gasten'] = True
    return spec


def _plek(b, u):
    """Plek in het decor, maat en bocht (hoek) als hij op deel u van zijn afdaling is."""
    p = u ** 1.35 if b['maat'][1] > .05 else u                       # wie dichterbij komt, lijkt sneller te gaan
    f = 2 * math.pi * b['bocht'] * (u ** .9) / 2
    mix = lambda q: q[0] + (q[1] - q[0]) * p
    return mix((b['van'][0], b['tot'][0])) + mix(b['uit']) * math.sin(f), mix((b['van'][1], b['tot'][1])), mix(b['maat']), f


def _skier(h, f, jas):
    """Het mannetje, h beeldpunten hoog, als laag met dekking; de voeten staan op (.5, .8) van de laag."""
    k = 4
    n = int(h * 1.9) * k
    q, l = np.zeros((n, n, 4), np.uint8), h * k
    s, c = math.sin(f), math.cos(f)
    leun, diep = -.50 * s, .15 * abs(s)                              # hij helt naar binnen en zakt in de bocht
    punt = lambda x, y: (x * math.cos(leun) + y * math.sin(leun), y * math.cos(leun) - x * math.sin(leun))
    P = lambda p: (int(n * .5 + p[0] * l), int(n * .8 - p[1] * l))
    def lijn(a, b, kleur, dik, rand=.035):
        if rand:
            cv2.line(q, P(a), P(b), (*T.INKT, 255), max(1, int((dik + 2 * rand) * l)), cv2.LINE_AA)
        cv2.line(q, P(a), P(b), (*kleur, 255), max(1, int(dik * l)), cv2.LINE_AA)
    r = (.30 * c, -.13 - .05 * abs(s))                               # de ski's wijzen schuin naar beneden, naar de kant waar hij heen gaat
    heup, schouder, hoofd = punt(0, .42 - diep), punt(0, .72 - diep), punt(0, .90 - diep)
    for v in (-.085, .085):
        lijn((v - r[0] * .8, -r[1] * .8), (v + r[0], r[1]), (60, 60, 190), .035, .02)
    for v in (-.085, .085):
        knie = (v * 1.25 + .5 * heup[0] + .05 * c, .23 - diep * .4)
        lijn((v, .03), knie, (96, 66, 44), .10)
        lijn(knie, (heup[0] + v * .6, heup[1]), (96, 66, 44), .10)
    for kant in (-1, 1):                                             # ellebogen gebogen, handen laag naast het lijf, stok naar achteren
        elle, hand = punt(.20 * kant, .56 - diep), punt(.25 * kant, .42 - diep)
        lijn(hand, (hand[0] + .10 * kant - .12 * c, hand[1] - .32), (70, 70, 80), .018, 0)
        lijn(punt(.10 * kant, .69 - diep), elle, jas, .09)
        lijn(elle, hand, jas, .08)
    lijn(heup, schouder, jas, .21)
    cv2.circle(q, P(hoofd), int(.125 * l), (*T.INKT, 255), -1, cv2.LINE_AA)
    cv2.circle(q, P(hoofd), int(.095 * l), (150, 190, 236, 255), -1, cv2.LINE_AA)
    cv2.ellipse(q, P((hoofd[0], hoofd[1] + .015)), (int(.10 * l), int(.10 * l)), math.degrees(leun), 180, 360, (*jas[::-1], 255), -1, cv2.LINE_AA)
    lijn((hoofd[0] - .055, hoofd[1]), (hoofd[0] + .055, hoofd[1]), (50, 40, 40), .035, 0)        # skibril
    a = q[..., 3:].astype(np.float32) / 255
    z = np.dstack([q[..., :3] * a, q[..., 3:]])
    return np.dstack([cv2.resize(z[..., i].astype(np.float32), (n // k, n // k), interpolation=cv2.INTER_AREA) for i in range(4)])


def teken(fr, naam, t, plek):
    """Tekent de skiërs op het decor. plek(x, y) rekent een punt van de tekening om naar het beeld; plek.k = beeldpunten per tekeningbreedte."""
    H, W = fr.shape[:2]
    for i, b in enumerate(BANEN.get(naam, [])):
        ronde, rest = divmod(t - b['begin'], b['duur'] + b['rust'])
        if t < b['begin'] or rest > b['duur'] + 2.5:
            continue
        rand = int(plek(0, b['rand'])[1]) if 'rand' in b else H
        u = rest / b['duur']
        # het spoor: twee dunne blauwe lijntjes die na een paar tellen weg zijn
        S = [(rest - d / 12, d / 12) for d in range(0, 42) if 0 <= rest - d / 12 <= b['duur']]
        for (s0, oud), (s1, _) in zip(S, S[1:]):
            (x0, y0, m, _), (x1, y1, _, _) = _plek(b, s0 / b['duur']), _plek(b, s1 / b['duur'])
            (X0, Y0), (X1, Y1) = plek(x0, y0), plek(x1, y1)
            o = .34 * (1 - oud / 3.5)
            dik = max(1, round(.05 * m * plek.k))
            if o < .03 or max(Y0, Y1) > rand or not (-50 < X0 < W + 50 and 0 < Y0 < H + 50):
                continue
            xa, xb, ya, yb = (int(max(0, min(X0, X1) - 9)), int(min(W, max(X0, X1) + 10)), int(max(0, min(Y0, Y1) - 6)), int(min(H, max(Y0, Y1) + 7)))
            if xb - xa < 2 or yb - ya < 2:
                continue
            stuk, v = fr[ya:yb, xa:xb], .085 * m * plek.k
            m_ = np.zeros(stuk.shape[:2], np.uint8)
            for kant in (-v, v):
                cv2.line(m_, (int((X0 + kant - xa) * 16), int((Y0 - ya) * 16)), (int((X1 + kant - xa) * 16), int((Y1 - ya) * 16)), 255, dik, cv2.LINE_AA, 4)
            g = (m_ / 255. * o)[..., None]
            stuk[:] = (stuk * (1 - g) + np.array((214, 160, 128)) * g).astype(np.uint8)
        if u > 1:
            continue
        x, y, m, f = _plek(b, u)
        X, Y = plek(x, y)
        h = m * plek.k
        if h < 8 or not (-h < X < W + h and 0 < Y - h and Y - h < rand):
            continue
        s = math.sin(f)
        if abs(s) > .45:                                             # in de bocht stuift er sneeuw naar buiten weg
            for j in range(5):
                a = (t * 3.1 + j * .2) % 1
                px, py, pr = X + math.copysign(h * (.16 + .42 * a), s), Y - h * (.02 + .24 * a * (1 - .4 * a) + .03 * j), h * (.06 + .11 * a)
                if py < rand and 0 < px < W:
                    x0, x1, y0, y1 = int(max(0, px - 2 * pr)), int(min(W, px + 2 * pr + 1)), int(max(0, py - 2 * pr)), int(min(H, rand, py + 2 * pr + 1))
                    if x1 - x0 > 1 and y1 - y0 > 1:
                        yy, xx = np.mgrid[y0:y1, x0:x1]
                        g = (np.clip(1.5 - np.hypot(xx - px, yy - py) / pr, 0, 1) * .8 * (1 - a) * (abs(s) - .45) / .55)[..., None]
                        fr[y0:y1, x0:x1] = (fr[y0:y1, x0:x1] * (1 - g) + np.array((255, 250, 244)) * g).astype(np.uint8)
        q = T.onthoud(('pistegast', round(h), round(f * 12) % 76, i, int(ronde) % 2), lambda: _skier(h, f, JASJES[(2 * i + int(ronde) % 2) % 4]))
        n = q.shape[0]
        x0, y0 = int(round(X - n * .5)), int(round(Y - n * .8))
        a0, a1, b0, b1 = max(0, -x0), min(n, W - x0), max(0, -y0), min(n, min(H, rand) - y0)
        if a1 > a0 and b1 > b0:
            z = q[b0:b1, a0:a1]
            hier = np.s_[y0 + b0:y0 + b1, x0 + a0:x0 + a1]
            fr[hier] = np.clip(fr[hier] * (1 - z[..., 3:] / 255) + z[..., :3], 0, 255).astype(np.uint8)
