"""Doorlopende beweging voor Onkel Wiener en zijn gezin ("beweging": {...} bij een laag 'onkel').

In plaats van van houding naar houding te springen, wordt elke figuur over de hele scène nagerekend, 24 keer per seconde:
  - elk lichaamsdeel hangt aan een veer en trekt naar de gevraagde houding: romp eerst, dan hoofd en handen, met uitzwaaien;
  - voeten staan vast op de grond en zetten echte stappen zodra het lijf zich verplaatst of draait (geen schuiven);
  - gewicht verplaatst van het ene been naar het andere, hij ademt, knippert en kijkt rond, iedereen in zijn eigen tempo;
  - bij praten knikt hij en slaan de handen de maat op de woorden met nadruk.

laag:  "beweging": {"zaad": 3, "pas": .40, "wereld": [[t, x], ...], "loopdraai": 62, "aandacht": [[t, x], ...], "acties": [[t, naam, maat], ...]}
  pas        seconden per stap                       wereld   verschuiving van de grond (deel van het beeld), bij een meerijdende camera
  aandacht   plek (x in beeld) of null waar hij naar kijkt; de ogen gaan eerst, dan het hoofd en een beetje de romp
  acties     knik (kracht), schud (seconden), lach (seconden), hop (meter), klap (kracht: iets raakt hem), kauw (seconden), buk (seconden)
"""
import math
import random

import houdingen as Hd

FPS = 24
HOEVEEL = 8                            # rekenstappen per beeld
# (keer per seconde, demping, later beginnen in seconden)
VEER = dict(romp=(1.9, .72, 0), heup=(1.7, .85, 0), draai=(1.35, .82, 0), kantel=(1.8, .7, 0), hoofd=(2.3, .60, .05), rek=(2.6, .5, 0), pos=(2.2, .8, 0), hoedop=(3.2, .45, 0),
            L=(2.15, .68, .05), R=(2.15, .68, .09), pL=(2.4, .5, .08), pR=(2.4, .5, .12), tL=(3., .9, .03), tR=(3., .9, .03), wL=(4., 1., 0), wR=(4., 1., 0), verr=(4., .9, 0), frons=(4., .9, 0),
            mond=(5., 1., 0), golf=(2.5, 1., 0), buik=(1.5, 1., 0), sjaal=None, knip=None, kijk=None)
VAST = ('schn', 'soort', 'ski', 'sL', 'sR', 'srot', 'sjaal', 'hoedaan', 'helm', 'bril', 'want', 'ijs', 'hoed', 'veer', 'vL', 'vR', 'rL', 'rR', 'knip', 'kijk')


def rij(v):
    return list(v) if isinstance(v, (tuple, list)) else [v]


def lijn(K, t):
    """Vloeiende kromme door [[t, waarde], ...] die niet doorschiet en geen knikken heeft (monotone kubische)."""
    if not isinstance(K, list):
        return K
    if t <= K[0][0]:
        return K[0][1]
    if t >= K[-1][0]:
        return K[-1][1]
    i = max(j for j in range(len(K) - 1) if K[j][0] <= t)
    h = lambda j: max(1e-6, K[j + 1][0] - K[j][0])
    s = lambda j: (K[j + 1][1] - K[j][1]) / h(j)

    def m(j):
        if j == 0 or j == len(K) - 1:
            return 0.
        a, b = s(j - 1), s(j)
        return 0. if a * b <= 0 else 2 * a * b / (a + b)
    u = (t - K[i][0]) / h(i)
    return ((2 * u ** 3 - 3 * u * u + 1) * K[i][1] + (u ** 3 - 2 * u * u + u) * h(i) * m(i) + (3 * u * u - 2 * u ** 3) * K[i + 1][1] + (u ** 3 - u * u) * h(i) * m(i + 1))


def meng(a, b, u):
    return [x + (y - x) * u for x, y in zip(rij(a), rij(b))]


def bult(d, breed):
    return math.exp(-(d / breed) ** 2)


def knipperen(rng, duur):
    t, uit = rng.uniform(.6, 1.8), []
    while t < duur:
        uit.append(t)
        if rng.random() < .2:
            uit.append(t + .30)
        t += rng.uniform(1.7, 4.2)
    return uit


def simuleer(laag, duur, breedte_m, accenten=(), praat=()):
    """Alle houdingen van een figuur, een per beeld. breedte_m = breedte van het beeld in meters van de figuur."""
    B = laag['beweging']
    rng = random.Random(B.get('zaad', 1))
    fase = rng.uniform(0, 6.28)
    K = [(t, {**Hd.RUST, **Hd.houding(h)}, Hd.houding(h)) for t, h in (laag['houding'] if isinstance(laag['houding'], list) else [[0, laag['houding']]])]
    n = int(duur * FPS) + 3
    X = lambda t: (lijn(laag.get('x', .5), t) + lijn(B.get('wereld', 0.), t)) * breedte_m          # plek op de grond in meters
    snel = lambda t: (X(t + .10) - X(t - .10)) / .20
    pas, hef = B.get('pas', .42), B.get('hef', .10)
    A = B.get('aandacht') or [[0, None]]
    knips = knipperen(rng, duur) + [a[0] + .02 for a in A[1:] if rng.random() < .6]
    leun, t = [[0, rng.choice((-1, 1)) * .8]], 0                                                   # op welk been hij staat
    while t < duur:
        t += rng.uniform(1.9, 3.6)
        leun.append([t, -leun[-1][1] if rng.random() < .8 else 0.])
    acties = B.get('acties', [])

    def sleutel(t):
        q = K[0]
        for k in K:
            if k[0] <= t + 1e-6:
                q = k
        return q

    # voeten: waar ze staan (wereld) en wanneer ze stappen
    def thuis(k, tt, hoek, g):
        s = 1 if k == 'L' else -1
        eigen = sleutel(min(tt, duur))[1]['v' + k]
        hx, hy = (eigen[0], eigen[1]) if g < .3 else (s * .10, 0.)
        c, d = math.cos(hoek), math.sin(hoek)
        return X(tt) + hx * c - hy * d, hx * d + hy * c

    staat, snelheid, uit = {}, {}, []
    voet = {k: dict(p=thuis(k, 0, math.radians(K[0][1]['draai'] + B.get('loopdraai', 62) * (1 if snel(.1) > 0 else -1) * min(1, abs(snel(.1)) / .35)), 1 if abs(snel(.1)) > .15 else 0), sw=None, land=-9.) for k in 'LR'}
    laatste, klaar_om, g = 'L', 0., min(1., abs(snel(.1)) / .35)
    dt = 1 / FPS / HOEVEEL
    for i in range(n):
        t = i / FPS
        v = snel(t)
        g += (min(1., abs(snel(t + .12)) / .35) - g) * .28                                         # hoeveel hij loopt, 0..1
        zijde = 1 if v >= 0 else -1
        # ---- doel van deze tel
        def doel(tt):
            _, q, eigen = sleutel(tt)
            q = dict(q)
            for s, h, _ in K:                                                                      # korte tegenbeweging vooraf
                if 0 < s - tt < .16:
                    w = -.11 * math.sin(math.pi * (1 - (s - tt) / .16) / 2)
                    for k in ('L', 'R', 'romp', 'hoofd', 'draai'):
                        q[k] = meng(q[k], h[k], w) if isinstance(q[k], (tuple, list)) else q[k] + (h[k] - q[k]) * w
                    q['rek'] *= 1 - .03 * math.sin(math.pi * (1 - (s - tt) / .16) / 2)
            return q, eigen
        D = {vt: doel(max(0, t - vt)) for vt in {w[2] for w in VEER.values() if w}}
        basis, eigen = D[0]
        # ---- voeten
        hoek = math.radians(staat['draai'][0] if staat else basis['draai'])
        for k in 'LR':
            f = voet[k]
            if f['sw'] and t >= f['sw'][1]:
                f['p'], f['land'], f['sw'] = f['sw'][3], f['sw'][1], None
        vrij = not voet['L']['sw'] and not voet['R']['sw']
        if vrij and t >= klaar_om:
            k = 'R' if laatste == 'L' else 'L'
            if g > .25 and abs(snel(t + pas * .8)) > .10:
                zw = .80 * pas
                doelhoek = math.radians(basis['draai'] + B.get('loopdraai', 62) * zijde)
                voet[k]['sw'] = (t, t + zw, voet[k]['p'], thuis(k, t + zw + .42 * pas, doelhoek, 1), hef)
                laatste, klaar_om = k, t + pas - .5 / FPS
            else:
                zw, eind = .27, math.radians(sleutel(t + .3)[1]['draai'])
                weg = {q: math.dist(voet[q]['p'], thuis(q, t + .35, eind, 0)) for q in 'LR'}
                k = max(weg, key=weg.get) if abs(weg['L'] - weg['R']) > .03 else k
                if weg[k] > .06:
                    voet[k]['sw'] = (t, t + zw, voet[k]['p'], thuis(k, t + .35, eind, 0), min(hef, .03 + .3 * weg[k]))
                    laatste, klaar_om = k, t + zw + .04
        P, plek = {}, {}
        for k in 'LR':
            f = voet[k]
            if f['sw']:
                a, b, van, naar, hoog = f['sw']
                u = min(1, max(0, (t - a) / (b - a)))
                e = u * u * (3 - 2 * u)
                e = .55 * e + .45 * u
                x, y = van[0] + (naar[0] - van[0]) * e, van[1] + (naar[1] - van[1]) * e
                z = .2 + hoog * math.sin(math.pi * u ** .85) + .05 * g * (1 - u) ** 2
                r = g * (34 * (1 - u) ** 1.6 - 20 * u ** 2.2)
            else:
                (x, y), z = f['p'], .2
                na = t - f['land']
                r = -20 * g * max(0, 1 - na / .09)
                voor = (t - f['land']) / max(.1, pas * 1.2)                                        # hiel komt los voor de afzet
                if g > .3 and voor > .55:
                    w = min(1, (voor - .55) / .6)
                    r, z = 34 * g * w * w, z + .05 * g * w * w
            dx, dy = x - X(t), y
            c, s = math.cos(-hoek), math.sin(-hoek)
            plek[k] = dx
            P['v' + k], P['r' + k] = (dx * c - dy * s, dx * s + dy * c, z), (r, 0, 0)
        # waar in de stap: +1 = L-voet ver voor
        voorL = max(-1, min(1, (plek['L'] - plek['R']) * zijde / max(.12, abs(v) * pas)))
        stand = 'R' if voet['L']['sw'] else 'L' if voet['R']['sw'] else None
        gang = dict(L=(.34, -.10 + .22 * voorL, .95 + .07 * max(0, -voorL)), R=(-.34, -.10 - .22 * voorL, .95 + .07 * max(0, voorL)))
        # ---- extra's op het doel: gewicht, praten, aandacht
        w = [x for q, x in leun if q <= t][-1] * (1 - g)
        spreekt = any(a - .05 <= t <= b for a, b in praat)
        kijkx = next((x for s, x in reversed(A) if s <= t), None)
        kijkh = next((x for s, x in reversed(A) if s <= t - .07), None)
        ik = lijn(laag.get('x', .5), t)
        R = {}
        for k, veer in VEER.items():
            if not veer:
                continue
            q, eig = D[veer[2]]
            d = rij(q[k] if k in q else Hd.RUST.get(k, 0))
            if k in 'LR' and g > .02 and not eig.get('eigen_armen'):
                d = meng(d, gang[k], g)
            if k in 'LR':
                front = 1 if d[1] < -.2 and g < .5 else 0
                d[0] += .030 * w + front * .012 * math.sin(.9 * t * 2 * math.pi * .55 + fase + (k == 'R') * 1.7)
                d[2] += front * .016 * math.sin(2 * math.pi * .43 * t + fase * 1.3 + (k == 'R') * 2.2) + .006 * math.sin(2 * math.pi * .27 * t + fase)
                if front and spreekt:                                                              # handen praten mee
                    for j, (ta, kr) in enumerate(accenten):
                        e = t - ta
                        if -.4 < e < .6:
                            m_ = kr * (1. if (j % 2 == 0) == (k == 'L') else .45)
                            d[2] += m_ * (.15 * bult(e + .14, .12) - .11 * bult(e - .06, .11))
                            d[1] -= m_ * .08 * bult(e - .03, .13)
                            d[0] += (1 if k == 'L' else -1) * m_ * .075 * bult(e - .05, .17)
            elif k == 'heup':
                d = [d[0] + .040 * w, d[1], d[2] - .012 * abs(w) - .030 * g]
            elif k == 'romp':
                d = [d[0] + 4 * g + (2.2 if spreekt else 0), d[1] - 2.2 * w - 2.5 * g * (1 if stand == 'L' else -1 if stand == 'R' else 0) * 1, d[2] + 7 * g * voorL * zijde]
                if kijkh is not None:
                    d[2] += 7 * max(-1, min(1, (kijkh - ik) * 3))
            elif k == 'hoofd':
                d = [d[0] + 1.6 * math.sin(2 * math.pi * .21 * t + fase), d[1] + 3.0 * w + 1.5 * math.sin(2 * math.pi * .17 * t + fase * 2), d[2] + 3 * math.sin(2 * math.pi * .13 * t + fase * 3)]
                if kijkh is not None:                                                              # hoofd en lijf samen nooit verder dan driekwart opzij
                    al = rij(D[0][0]['draai'])[0] * (1 - g) + 62 * zijde * g + (9 * (1 - g) + 7) * max(-1, min(1, (kijkh - ik) * 3))
                    d[2] = d[2] * .3 + max(-46, min(46, 40 * max(-1, min(1, (kijkh - ik) * 3)) - al))
                elif g > .3 and not eig.get('hoofd'):
                    d[2] -= 26 * g * zijde                                                         # onder het lopen half naar de kijker
                for ta, kr in accenten if spreekt else ():
                    e = t - ta
                    if -.4 < e < .5:
                        d[0] += kr * (-6 * bult(e + .10, .09) + 11 * bult(e - .07, .09))
                        d[1] += kr * 3.5 * bult(e - .1, .2) * (1 if int(ta * 7) % 2 else -1)
            elif k == 'draai':
                d = [d[0] + B.get('loopdraai', 62) * zijde * g]
                if kijkh is not None and g < .3:
                    d[0] += 9 * max(-1, min(1, (kijkh - ik) * 3))
            R[k] = d
        # ---- acties die ook aan de veren trekken
        spring, kauw = 0., 0.
        for ta, naam, maat in acties:
            e = t - ta
            if naam == 'knik' and -.1 < e < .9:
                R['hoofd'][0] += maat * (12 * bult(e - .12, .10) - 4 * bult(e - .30, .10) + 8 * bult(e - .46, .10))
            elif naam == 'schud' and 0 < e < maat:
                R['hoofd'][2] += 16 * math.sin(2 * math.pi * 1.9 * e) * min(1, (maat - e) * 4)
            elif naam == 'lach' and 0 < e < maat:
                om = min(1, e * 5, (maat - e) * 4)
                R['hoofd'][0] -= 7 * om
                R['romp'][0] += om * (2 + 3.4 * math.sin(2 * math.pi * 4.3 * e))
                R['heup'][2] += om * (-.012 + .014 * math.sin(2 * math.pi * 4.3 * e + 1))
                for k in 'LR':
                    R[k][2] += om * .028 * math.sin(2 * math.pi * 4.3 * e + .6)
            elif naam == 'klap' and 0 < e < .8:
                R['hoofd'][1] += maat * 22 * bult(e - .05, .09)
                R['romp'][1] += maat * 9 * bult(e - .06, .11)
                R['heup'][0] += maat * .06 * bult(e - .08, .12)
            elif naam == 'buk' and 0 < e < maat:
                om = Hd.zacht(min(1, e / .28)) * Hd.zacht(min(1, (maat - e) / .28))
                R['heup'][2] -= .20 * om
                R['heup'][1] += .10 * om
                R['romp'][0] += 34 * om
                for k in 'LR':
                    R[k] = meng(R[k], ((.15 if k == 'L' else -.15), -.46, .47), om)
            elif naam == 'hop' and -.2 < e < 1.1:
                lucht = 2.3 * math.sqrt(2 * maat / 9.8)
                R['heup'][2] -= .11 * bult(e + .06, .07) + .10 * bult(e - lucht - .05, .07)
                R['romp'][0] += 9 * bult(e + .06, .08) + 7 * bult(e - lucht - .05, .08)
                if 0 < e < lucht:
                    spring = 4 * maat * (e / lucht) * (1 - e / lucht)
                for k in 'LR':
                    R[k][2] += .16 * bult(e - lucht * .45, .13) - .07 * bult(e + .06, .08)
            elif naam == 'kauw' and 0 < e < maat:
                kauw = max(kauw, min(1, e * 6, (maat - e) * 6)) * (.5 + .5 * math.sin(2 * math.pi * 2.6 * e))
        # ---- veren
        if not staat:
            staat, snelheid = {k: list(d) for k, d in R.items()}, {k: [0.] * len(d) for k, d in R.items()}
        for k, d in R.items():
            f, demp, _ = VEER[k]
            if k in 'LR' and g > .3:
                f = 3.2                                                                            # losse armen volgen de stap
            wq = 2 * math.pi * f * eigen.get('vaart', 1.)
            for j in range(len(d)):
                x, s = staat[k][j], snelheid[k][j]
                for _ in range(HOEVEEL):
                    s += dt * (wq * wq * (d[j] - x) - 2 * demp * wq * s)
                    x += dt * s
                staat[k][j], snelheid[k][j] = x, s
        # ---- houding opbouwen
        p = {k: basis[k] for k in basis if k in VAST}
        for k, x in staat.items():
            p[k] = tuple(x) if isinstance(Hd.RUST.get(k, 0), tuple) or k in ('mond',) else x[0]
        p.update(P)
        stap = math.sin(math.pi * min(1, max(0, (t - voet[laatste]['sw'][0]) / (voet[laatste]['sw'][1] - voet[laatste]['sw'][0])))) if voet[laatste]['sw'] else 0.
        op = .035 * g * stap + .004 * math.sin(2 * math.pi * .27 * t + fase)                       # hoogste punt midden in de stap, en ademen
        hx, hy, hz = p['heup']
        p['heup'] = (hx + (.022 * g * (1 if stand == 'L' else -1) if stand else 0), hy, hz + op)
        for k in 'LR':                                                                             # de armen hangen aan de romp en gaan mee
            x, y, z = p[k]
            boog = min(.06, .035 * math.dist(snelheid[k], (0, 0, 0)))
            p[k] = (x + .75 * p['heup'][0], y - boog * (1 - g), z + .8 * p['heup'][2])
        p['rek'] = max(.86, min(1.12, p['rek'] * (1 + .005 * math.sin(2 * math.pi * .27 * t + fase))))
        p['pos'] = (p['pos'][0], p['pos'][1], max(0, p['pos'][2]) + spring)
        if spring:
            for k in 'LR':
                x, y, z = p['v' + k]
                p['v' + k] = (x, y, z + .10 * min(1, spring / .1) * (1.2 if k == 'L' else .7))
                p['r' + k] = (22 * min(1, spring / .06), 0, 0)
        # ogen
        kx = rij(basis['kijk'])
        if kijkx is not None:
            kx = [max(-1, min(1, (kijkx - ik) * 4)) * .8, kx[1]]
        else:
            m_ = int((t + fase) / 1.7)
            if abs(kx[0]) + abs(kx[1]) < .1 and m_ % 3 == 1:
                kx = [(.25, -.25)[m_ % 2], .1]
        vorig = uit[-1]['kijk'] if uit else kx
        p['kijk'] = tuple(a + (b - a) * .6 for a, b in zip(vorig, kx))
        kn = basis['knip']
        for q in knips:
            e = (t - q) * FPS
            if 0 <= e < 6:
                dicht = 1 if 1 <= e < 3 else .5
                kn = tuple(max(dicht, z) for z in (kn if isinstance(kn, tuple) else (kn, kn)))
        p['knip'] = kn
        p['mond'] = tuple(max(0, min(1, z)) for z in p['mond'])
        if kauw:
            p['mond'] = (.35 * (1 - kauw), .10 + .35 * kauw, .35)
        p['verr'], p['buik'] = max(0, min(1, p['verr'] + (.45 * max((kr * bult(t - ta, .16) for ta, kr in accenten), default=0) if spreekt else 0))), max(0, p.get('buik', 0))
        for k in ('wL', 'wR'):
            p[k] = max(0, min(1, p[k]))
        for k in ('eigen_armen', 'vaart'):
            p.pop(k, None)
        uit.append(p)
    return uit
