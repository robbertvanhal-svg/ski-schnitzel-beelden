"""Decors van de Brandalm in Ramsau am Dachstein, nagebouwd naar de foto's op brandhof.com/brandalm.

  python decors3d/brandalm.py buiten|pad|binnen|tafel <uit.jpg|uit.png> [--deel .4]
buiten: hut met flauw, dik besneeuwd dak, 'Brand Alm' in de nok, blokhutwanden, terras, hangende vlag, hutje rechts, Dachstein
pad:    het geprepareerde winterwandelpad met lariksen, wegwijzer en de zuidwand van de Dachstein
binnen: stube van oud hout met witte muur, groene kachelofen, streepkussens en emaille lampen
tafel:  losse laag (doorzichtig): houten tafel met de Bratljause en Zirbenschnaps
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from basis import *

BLOK, BLOKD = '#c08040', '#a86a30'


def dachstein(y, breed=150, hoog=52, voet=-4, zaad=2.3):
    """De zuidwand: drie brede torens met een grillige kam (Torstein, Mitterspitz, Hoher Dachstein)."""
    toppen = [(-46, .70, 20), (-27, .84, 13), (-13, .97, 12), (1, .90, 8), (14, 1.0, 13), (30, .80, 12), (48, .66, 20)]

    def kam(x):
        q = x * 110 / breed
        b = max(h * max(0, 1 - abs(q - c) / w * .32) for c, h, w in toppen)
        return voet + (hoog - voet) * max(.62, b) + ruis(x, 0, 3.1, zaad) * 3.2 + ruis(x, 0, 1.1, 7) * 1.5
    massief(y, -breed / 2, breed / 2, kam, voet, zaad=zaad)


def blokwand(x0, x1, y, z0, z1, gaten=()):
    """Wand van liggende stammen; gaten = [(x0, x1, z0, z1)] voor ramen en deuren."""
    d, z, i = .25, z0 + .125, 0
    while z < z1:
        stuk = [(x0 - .28, x1 + .28)]
        for a, b, g0, g1 in gaten:
            if g0 < z < g1:
                stuk = [q for s, e in stuk for q in ((s, min(e, a)), (max(s, b), e)) if q[1] - q[0] > .05] if any(s < b and e > a for s, e in stuk) else stuk
        for s, e in stuk:
            buis((s, y, z), (e, y, z), d / 2 + .012, BLOK if i % 3 else BLOKD, n=12)
        z += d
        i += 1
    for x in (x0, x1):                       # koppen van de zijwanden
        for k in range(int((z1 - z0) / d)):
            buis((x, y - .30, z0 + d * (k + 1) - .02), (x, y + .5, z0 + d * (k + 1) - .02), d / 2, '#d9a566' if k % 2 else '#cd9450', n=12)


def raampje(x, y, z, b=.95, h=.95):
    blok((x, y + .05, z), (b, .05, h), '#ffd98a', gloei=1.3)
    for dx in (-1, 1):
        blok((x + dx * b / 2, y - .10, z), (.12, .16, h + .2), DONKER)
    for dz in (-1, 1):
        blok((x, y - .10, z + dz * h / 2), (b + .2, .16, .12), DONKER)
    blok((x, y - .06, z), (.06, .08, h), DONKER)
    blok((x, y - .06, z), (b, .08, .06), DONKER)
    blok((x, y - .18, z - h / 2 - .08), (b + .35, .22, .08), LICHTHOUT)
    blok((x, y - .20, z - h / 2 - .01), (b + .25, .16, .10), SNEEUW, rond=.04)


def zadeldak(x, y0, y1, half, nok, rand, dik=.5, z0=0., zaad=1):
    """Flauw zadeldak met balken, planken en een dik, bol pak sneeuw. nok/rand = hoogte in het midden en aan de rand."""
    hoek = math.degrees(math.atan2(nok - rand, half))
    L = math.hypot(half, nok - rand)
    ym, ly = (y0 + y1) / 2, y1 - y0
    for s in (-1, 1):
        c = (x + s * half / 2, ym, (nok + rand) / 2)
        blok(c, (L + .1, ly, .14), OUDHOUT, (0, s * hoek, 0))
        blok((c[0], y0 - .05, c[2] - .03), (L + .12, .10, .30), DONKER, (0, s * hoek, 0))         # windveer
        n, m = 26, 14
        V, F = [], []                                                                              # sneeuwpak
        for j in range(m + 1):
            for i in range(n + 1):
                u, v = i / n, j / m
                over = .22
                xx, yy = x + s * u * (half + over), y0 - .22 + v * (ly + .3)
                bol_ = min(1, min((1 - u) * 5 + .0, v * 6, (1 - v) * 6)) ** .5
                zz = nok + .07 + (rand - nok) * u * (half + over) / half
                V.append((xx, yy, zz + dik * bol_ * (1 + .28 * ruis(xx, yy, 1.3, zaad)) + .02))
        basis_ = len(V)
        for j in range(m + 1):
            for i in range(n + 1):
                xx, yy, _ = V[j * (n + 1) + i]
                V.append((xx, yy, nok + .06 + (rand - nok) * i / n * (half + .22) / half))
        q = lambda i, j, b=0: b + j * (n + 1) + i
        for j in range(m):
            for i in range(n):
                F.append((q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)))
        for i in range(n):
            F.append((q(i, 0, basis_), q(i + 1, 0, basis_), q(i + 1, 0), q(i, 0)))
        for j in range(m):
            F.append((q(n, j, basis_), q(n, j + 1, basis_), q(n, j + 1), q(n, j)))
        mesh(V, F, SNEEUW, glad=True)
    for s in (-1, 0, 1):                                                                           # pannen (ronde dakbalken)
        zz = (nok if s == 0 else rand + .45 * (nok - rand)) - .22
        buis((x + s * half * .55, y0 - .02, zz), (x + s * half * .55, y0 + 1.6, zz), .13, LICHTHOUT, n=12)
    rng = np.random.default_rng(zaad)
    for s in (-1, 1):                                                                              # ijspegels
        for u in np.arange(.12, 1.0, .085):
            zz = nok - .16 + (rand - nok) * u
            buis((x + s * half * u, y0 - .10, zz), (x + s * half * u, y0 - .10, zz - .14 - .24 * rng.random()), .035, '#dcebf6', .004, n=6)


def picknick(x, y, z, b=2.2, draai=0):
    c, s = math.cos(math.radians(draai)), math.sin(math.radians(draai))
    p = lambda dx, dy: (x + dx * c - dy * s, y + dx * s + dy * c)
    blok((*p(0, 0), z + .74), (b, .8, .07), OUDHOUT, (0, 0, draai))
    blok((*p(0, 0), z + .84), (b - .06, .76, .15), SNEEUW, (0, 0, draai), rond=.06)
    for k in (-.75, .75):
        blok((*p(0, k), z + .44), (b, .28, .06), OUDHOUT, (0, 0, draai))
        blok((*p(0, k), z + .51), (b - .05, .26, .09), SNEEUW, (0, 0, draai), rond=.04)
    for k in (-1, 1):
        blok((*p(k * b * .38, 0), z + .37), (.10, .75, .74), DONKER, (0, 0, draai))
        blok((*p(k * b * .38, 0), z + .37), (.10, 1.7, .09), DONKER, (0, 0, draai))


def vlag(x, y, z, h=6.2):
    """Hoge, smalle Oostenrijkse vlag aan een mast, zoals voor de hut."""
    buis((x, y, z - .2), (x, y, z + h), .06, OUDHOUT, n=10)
    blok((x + .5, y, z + h - .1), (1.1, .07, .07), OUDHOUT)
    n, m = 12, 20
    for k, kl in enumerate(('#d8232a', '#fbf7f0', '#d8232a')):
        V = [(x + .10 + (k + i / n) * .30, y - .04 + .10 * math.sin(i / n * 2 + k * 2 + j * .5), z + h - .15 - 3.6 * j / m)
             for j in range(m + 1) for i in range(n + 1)]
        F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
        mesh(V, F, kl, glad=True)


def hut():
    """De Brandalm zelf; voorgevel op y = 0, midden op x = 0."""
    ramen = [(-2.35, 1.42), (-.75, 1.42), (.85, 1.42)]
    gaten = [(x - .5, x + .5, .92, 1.92) for x, _ in ramen] + [(1.95, 2.95, 0, 2.05)]
    blok((0, 2.6, 1.2), (6.9, 5, 2.4), DONKER)
    blokwand(-3.4, 3.4, 0, 0, 2.45, gaten)
    for x, z in ramen:
        raampje(x, -.02, z)
    blok((2.45, .06, 1.02), (.95, .08, 2.0), '#8a4f22')                                            # deur
    for dx in (-.3, 0, .3):
        blok((2.45 + dx, .01, 1.02), (.03, .04, 1.95), DONKER)
    for dx in (-.55, .55):
        blok((2.45 + dx, -.08, 1.05), (.13, .16, 2.15), LICHTHOUT)
    blok((2.45, -.08, 2.13), (1.3, .16, .14), LICHTHOUT)
    bol((2.78, -.04, 1.0), .05, '#e8c25a')
    nok, rand, half = 4.35, 2.45, 4.5
    n = 26                                                                                         # puntgevel: staande planken
    for i in range(n):
        x = -3.7 + 7.4 * (i + .5) / n
        top = nok - .12 - (nok - rand) * abs(x) / half
        o = blok((x, -.10, (2.5 + top) / 2), (7.4 / n - .015, .09, max(.05, top - 2.5)), ('#a8682e', '#b87838', '#99602c')[i % 3])
    blok((0, -.14, 2.52), (7.5, .16, .16), DONKER)
    blok((0, -1.46, 3.40), (3.3, .10, .84), '#6d3f1d', rond=.03)                                   # naambord in de nok
    blok((0, -1.52, 3.40), (3.1, .04, .68), '#f3d9a4')
    letters('Brand Alm', (0, -1.58, 3.36), .80, '#3a1a0c', diep=.02)
    zadeldak(0, -1.35, 5.4, half, nok, rand, dik=.62)
    blok((1.5, 2.6, 4.9), (.75, .75, 1.7), '#a8553a')                                              # gemetselde schoorsteen
    blok((1.5, 2.6, 5.8), (.95, .95, .12), '#7d6a60')
    blok((1.5, 2.6, 5.95), (.9, .9, .26), SNEEUW, rond=.1)
    blok((5.0, 1.6, 1.15), (3.2, 2.6, 2.3), '#6b4123')                                             # lage aanbouw rechts
    for i in range(14):
        blok((3.5 + i * .23, .27, 1.15), (.21, .06, 2.3), ('#80512a', '#6f4523')[i % 2])
    blok((5.0, 1.2, 2.42), (3.6, 3.8, .14), OUDHOUT, (-5, 0, 0))
    blok((5.0, 1.2, 2.74), (3.7, 3.9, .52), SNEEUW, (-5, 0, 0), rond=.2)
    for x, z in ((-3.1, 2.0), (1.78, 2.0)):                                                        # lampen
        blok((x, -.32, z), (.17, .17, .24), '#ffdf90', gloei=2)
        blok((x, -.32, z + .16), (.25, .25, .06), DONKER)
    for x, y, d in ((-2.3, -2.1, 3), (.6, -2.0, -4), (3.9, -1.5, 5)):
        picknick(x, y, 0, draai=d)
    for x in np.arange(-3.4, 1.6, .18):                                                            # brandhout onder het raam
        for z in (.09, .25, .41):
            buis((x, -.52, z), (x, -.15, z), .083, ('#dcb079', '#c99658')[int(x * 7 + z * 9) % 2], n=9)


def hutje(x, y, z, s=1.):
    """Het kleine hutje rechtsvoor."""
    blok((x, y + 1.1 * s, z + .95 * s), (2.5 * s, 2.1 * s, 1.9 * s), DONKER)
    for i in range(8):
        zz = z + (.12 + .235 * i) * s
        buis((x - 1.55 * s, y, zz), (x + 1.55 * s, y, zz), .122 * s, '#a86c38' if i % 2 else '#9a6031', n=12)
        for k in (-1, 1):
            buis((x + k * 1.3 * s, y - .25 * s, zz + .1 * s), (x + k * 1.3 * s, y + 2 * s, zz + .1 * s), .115 * s, '#d2a062', n=12)
    blok((x - .1 * s, y - .16 * s, z + .82 * s), (.85 * s, .1, 1.6 * s), '#8a5426')
    blok((x - .1 * s, y - .22 * s, z + 1.15 * s), (.34 * s, .04, .34 * s), '#ffd98a', gloei=1.2)
    mesh([(x - 1.5 * s, y - .05, z + 1.9 * s), (x + 1.5 * s, y - .05, z + 1.9 * s), (x, y - .05, z + 2.75 * s)], [(0, 1, 2)], '#8f5a2c')
    zadeldak(x, y - .8 * s, y + 2.6 * s, 2.1 * s, z + 2.85 * s, z + 1.85 * s, dik=.45 * s, zaad=5)


def buiten(a):
    begin()

    def grond(x, y):
        pad = math.exp(-((x + 3.2 + .16 * (y + 8)) / 1.7) ** 2)                                   # geprepareerd pad links
        ruw = (1 - pad) * (.10 * ruis(x, y, 1.1) + .22 * ruis(x, y, 3.4, 3))
        rechts = max(0, x - 6.3) * .42 + max(0, y - 6) * .10
        return ruw * (0.25 if abs(x) < 5.5 and -3.4 < y < .6 else 1) - .10 * pad + rechts - max(0, -4 - y) * .05
    vlak(-26, 26, -15, 34, grond, n=230, pad=lambda x, y: math.exp(-((x + 3.2 + .16 * (y + 8)) / 1.7) ** 2) if y > -9 else 0)
    hut()
    hutje(4.75, -5.2, -.05, .72)
    vlag(-4.55, -1.2, 0, 7.0)
    rng = np.random.default_rng(8)
    for i, (x, y, h) in enumerate([(-7.2, 5, 7.5), (-8.8, 8, 9), (-6.6, 11, 8), (-11, 12, 10), (-5.2, 16, 8.5)]):
        spar(x, y, 0, h, i)
    for i in range(26):
        x, y = -14 + 29 * rng.random(), 13 + 18 * rng.random()
        lariks(x, y, grond(x, y), 6.5 + 4 * rng.random(), i)
    for i, x in enumerate((8.6, 7.4, 10.4)):
        lariks(x, 5 + 2 * i, grond(x, 5), 8.5 + i, 40 + i)
    vlak(-90, 90, 30, 75, lambda x, y: (y - 30) * .22 + 1.5 * ruis(x, y, 9), n=60)
    dachstein(75, 170, 58, 4)
    camera((-.4, -17.5, 3.1), (.35, 0, 4.0), 37)
    zon((.55, .62, -.56), 3.6)
    schilder_af(a.uit, 1350, 2400, True, a.deel, a.samples)


def pad(a):
    begin()
    lijn = lambda y: 2.6 * math.sin(y * .13 + .3) * min(1, max(0, y + 6) / 10) + .4

    def grond(x, y):
        d = abs(x - lijn(y)) / 1.7
        p = 1 / (1 + d ** 6)
        return (1 - p) * (.50 + .10 * ruis(x, y, 1.2) + .35 * ruis(x, y, 4, 2)) + max(0, y) * .085 + p * .02 * math.sin(x * 16)
    vlak(-22, 22, -13, 46, grond, n=260, pad=lambda x, y: 1 / (1 + (abs(x - lijn(y)) / 1.6) ** 6))
    rng = np.random.default_rng(5)
    for i in range(30):
        y = 1 + 38 * (i / 30)
        for s in (-1, 1):
            x = lijn(y) + s * (3.4 + 6 * rng.random() + y * .05)
            (lariks if rng.random() < .55 else spar)(x, y, grond(x, y) - .1, 6 + 4 * rng.random(), i * 2 + s + 1)
    x, y = 2.75, -3.2                                                                                # gele wegwijzer
    z = grond(x, y)
    buis((x, y, z - .3), (x, y, z + 2.75), .06, OUDHOUT, n=10)
    blok((x, y, z + 2.83), (.3, .3, .16), SNEEUW, rond=.07)
    for dz, t in ((2.35, 'Brandalm'), (1.88, 'Dachstein')):
        blok((x - .35, y - .09, z + dz), (1.7, .05, .40), '#f2c230')
        mesh([(x - 1.2, y - .065, z + dz - .2), (x - 1.2, y - .065, z + dz + .2), (x - 1.45, y - .065, z + dz)], [(0, 1, 2)], '#f2c230')
        letters(t, (x - .37, y - .13, z + dz), .34, '#26180f', 'AlfaSlabOne-Regular.ttf' if 0 else 'Alegreya.ttf', diep=.008)
        blok((x - .35, y - .09, z + dz + .235), (1.7, .16, .08), SNEEUW, rond=.03)
    for i in range(9):                                                                              # houten hek langs het pad
        yy = -5 + i * 2.4
        xx = lijn(yy) - 2.6
        buis((xx, yy, grond(xx, yy) - .2), (xx, yy, grond(xx, yy) + 1.0), .07, OUDHOUT, n=8)
        bol((xx, yy, grond(xx, yy) + 1.05), (.12, .12, .08), SNEEUW, n=12)
        if i:
            for dz in (.45, .82):
                buis((px, py, grond(px, py) + dz), (xx, yy, grond(xx, yy) + dz), .045, LICHTHOUT, n=8)
        px, py = xx, yy
    vlak(-90, 90, 42, 80, lambda x, y: 3.4 + (y - 42) * .2 + 1.5 * ruis(x, y, 9), n=60)
    dachstein(80, 170, 62, 8)
    camera((0, -14, 2.9), (.1, 0, 4.1), 37)
    zon((.6, .5, -.62), 3.6)
    schilder_af(a.uit, 1350, 2400, True, a.deel, a.samples)


def lampje(x, y, z, top):
    buis((x, y, z + .2), (x, y, top), .018, '#2a201c', n=6)
    draaivorm((x, y, z), [(.05, .26), (.09, .22), (.12, .14), (.40, .02), (.42, 0), (.40, -.01), (.08, .1)], '#f4f0e6')
    bol((x, y, z + .0), .105, '#ffe9a8', gloei=5, n=14)
    lamp((x, y - .1, z - .25), 55, maat=.15)


def binnen(a):
    begin()
    W, D, H = 3.1, 4.2, 3.0                                                                         # halve breedte, diepte, hoogte
    for i in range(22):                                                                             # plankenvloer
        blok((-W + 2 * W * (i + .5) / 22, .2, -.05), (2 * W / 22 - .012, 10, .1), ('#a8713a', '#9c6631', '#b27a41')[i % 3])
    for i in range(14):                                                                             # achterwand: oud hout
        blok((.75, D, H * (i + .5) / 14), (5.2, .10, H / 14 - .008), ('#8f5b2e', '#7f4f28', '#9c6535', '#86542b')[i * 7 % 4])
    for i in range(14):                                                                             # rechterwand
        blok((W, 0, H * (i + .5) / 14), (.10, 9, H / 14 - .008), ('#875528', '#784a24', '#946032')[i * 5 % 3])
    blok((-W, 0, H / 2), (.1, 9, H), '#efe6d6')                                                     # witte muren
    blok((-2.35, D - .05, H / 2), (1.6, .14, H), '#efe6d6')
    blok((0, 0, H + .22), (2 * W, 9, .06), '#a06a38')                                               # plafond met zware balken
    for i in range(9):
        blok((-W + 2 * W * i / 8, 0, H + .17), (.03, 9, .05), DONKER)
    for y in (3.4, 1.9, .4, -1.1, -2.3, -3.2):
        blok((0, y, H + .02), (2 * W, .30, .34), '#6d431f', rond=.03)
    # groene kachelofen met witte bovenbouw en boogopening
    ox, oy = -2.15, 2.75
    blok((ox, oy, .16), (1.75, 1.7, .32), '#d9cdb8')
    for z in range(3):
        for i in range(5):
            for vv in ((ox - .80 + .4 * i, oy - .82, 0), (ox + .82, oy - .80 + .4 * i, 90)):
                blok((vv[0], vv[1], .52 + .37 * z), (.375, .08, .345), ('#1f7a4d', '#24875a', '#1b6d45')[(i + z) % 3], (0, 0, vv[2]), rond=.035)
    blok((ox, oy, .9), (1.62, 1.6, 1.14), '#154f35')
    blok((ox, oy, 1.51), (1.9, 1.8, .10), '#b98a55')
    draaivorm((ox - .1, oy + .1, 1.55), [(.78, 0), (.76, .5), (.66, .9), (.45, 1.2), (.38, 1.5)], '#f1e9da')
    blok((ox + .1, oy - .87, .62), (.62, .06, .56), '#2a1a14')
    blok((ox + .1, oy - .90, .60), (.46, .04, .42), '#ff9a3a', gloei=3)
    for k in (-1, 0, 1):
        blok((ox + .1 + k * .17, oy - .94, .62), (.03, .03, .5), '#3a2a22')
    lamp((ox + .1, oy - 1.4, .7), 40, (1, .5, .2))
    # raam met wit-groene gordijnen
    rx, rz = 1.1, 1.78
    blok((rx, D - .06, rz), (1.25, .04, .95), '#a9c4dd', gloei=.55)
    blok((rx, D - .085, rz - .33), (1.25, .03, .32), '#f3f6fb', gloei=.5)
    for dx in (-.64, 0, .64):
        blok((rx + dx, D - .12, rz), (.08 if dx else .05, .1, 1.05), DONKER)
    for dz in (-.5, 0, .5):
        blok((rx, D - .12, rz + dz), (1.36, .1, .08 if dz else .05), DONKER)
    for s in (-1, 1):
        n, m = 16, 14
        V = [(rx + s * (.80 - (.52 * i / n) * (1 - .62 * math.sin(min(1, j / m * 1.25) * math.pi / 2) ** 2)), D - .22 - .045 * math.sin(i * 1.5), rz + .62 - 1.25 * j / m)
             for j in range(m + 1) for i in range(n + 1)]
        F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
        mesh(V, F, ['#f3eee0', '#3f7d4a'], [1 if (i // 2 + j // 2) % 4 == 0 else 0 for j in range(m) for i in range(n)], glad=True)
    blok((rx, D - .25, rz + .66), (1.75, .05, .05), DONKER)
    # hoekbank met gestreepte kussens
    streep = ['#2f7a45', '#e9c65a', '#b8322c', '#efe3c2']
    blok((.85, D - .35, .44), (4.4, .6, .07), LICHTHOUT)
    blok((.85, D - .08, .85), (4.4, .07, .75), '#a9713a')
    blok((.85, D - .30, .2), (4.3, .08, .42), DONKER)
    for i in range(40):
        x = -1.25 + 4.2 * i / 40
        blok((x, D - .35, .52), (.105, .56, .10), streep[i % 4], rond=.02)
        blok((x, D - .16, .86), (.105, .09, .52), streep[i % 4], rond=.02)
    blok((W - .35, 1.4, .44), (.6, 4.6, .07), LICHTHOUT)
    for i in range(36):
        blok((W - .35, 3.4 - i * .105, .52), (.56, .1, .10), streep[i % 4], rond=.02)
        blok((W - .14, 3.4 - i * .105, .86), (.09, .1, .52), streep[i % 4], rond=.02)
    # aan de wand: hart, koebel en gewei-rekje
    blok((-.62, D - .09, 2.15), (.5, .04, .62), DONKER)
    blok((-.62, D - .12, 2.15), (.4, .03, .52), '#cfe0ea')
    mesh([(-.80, D - .14, 1.95), (-.70, D - .14, 2.2), (-.62, D - .14, 2.08), (-.52, D - .14, 2.32), (-.44, D - .14, 1.95)], [(0, 1, 2, 3, 4)], '#8e949e')
    for x in (2.25, 2.62):
        draaivorm((x, D - .22, 2.05), [(.02, .24), (.08, .22), (.10, .1), (.15, 0), (.13, -.01)], '#c9983e')
    for k in (0, 1, 2):                                                                             # kaarsjes op het kachelrandje
        buis((ox - .5 + .45 * k, oy - .78, 1.56), (ox - .5 + .45 * k, oy - .78, 1.76), .035, '#f6ecd2', n=10)
        bol((ox - .5 + .45 * k, oy - .78, 1.82), (.022, .022, .05), '#ffc04a', gloei=5, n=8)
    lampje(.45, 1.9, 2.18, H)
    lampje(2.05, .9, 2.18, H)
    camera((0, -5.6, 1.62), (0, 2, 1.62), 45)
    lamp((0, -3.2, 2.6), 200, (1, .82, .6), 1.2)
    schilder_af(a.uit, 1350, 2400, False, a.deel, a.samples, ((1, .8, .6), .42), bol=8, schaduw=(.66, .52, .46))


def glaasje(x, y, z):
    draaivorm((x, y, z), [(.0, 0), (.052, 0), (.050, .01), (.040, .03), (.052, .16), (.055, .175), (.050, .175), (.046, .135), (0, .135)], '#e9f2f4')
    draaivorm((x, y, z + .03), [(0, 0), (.044, 0), (.0545, .108), (0, .108)], '#d98f45')                 # goudbruine Zirbenschnaps


def tafel(a):
    """Tafel met de Bratljause, gezien van iets boven tafelhoogte. Losse laag."""
    begin()
    for i in range(5):
        blok((0, -.42 + .21 * i, 0), (2.5, .205, .07), ('#c98b48', '#bd7f3e', '#d1944f')[i % 3], rond=.012)
    for x in (-1.02, 1.02):
        blok((x, -.36, -.45), (.13, .13, .85), '#9c6430', rond=.02)
    blok((0, -.40, -.10), (2.2, .05, .14), '#9c6430')
    # rond-ovale jauseplank
    n = 40
    V = [(.60 * math.cos(2 * math.pi * i / n) * (1 + .05 * math.cos(6.28 * i / n * 2)) - .12, .30 * math.sin(2 * math.pi * i / n) - .05, z) for z in (.036, .075) for i in range(n)]
    mesh(V, [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], '#8a5528')
    pz = .076
    for i in range(6):                                                                              # plakken Schweinsbratl met korst
        x, d = -.50 + .092 * i, 58
        o = draaivorm((0, 0, 0), [(0, 0), (.118, 0), (.118, .02), (0, .02)], '#e2b592', 26)
        r = draaivorm((0, 0, 0), [(.112, -.002), (.128, -.002), (.128, .022), (.112, .022)], '#9a4f1e', 26)
        v = draaivorm((0, 0, 0), [(0, .0205), (.035, .0215), (.05, .0205)], '#f4dcc4', 14)
        for q in (o, r, v):
            q.location, q.rotation_euler = (x, -.02, pz + .085), (math.radians(20), math.radians(d), 0)
    for i in range(5):                                                                              # speck: rood met witte rand
        for k, (dz, kl) in enumerate(((0, '#a8332e'), (.022, '#f6e3d4'), (.040, '#b9423a'))):
            blok((.10 + .055 * i, -.18 + .012 * i, pz + .022 + dz), (.035, .20, .02), kl, (0, -18, 8))
    for i, (x, y, r) in enumerate(((.20, .06, 14), (.29, .09, -10), (.24, .10, 40))):               # bergkaas in punten
        w = [(0, 0), (.20, -.055), (.20, .055)]
        q = mesh([(p[0], p[1], z) for z in (0, .085) for p in w], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], ['#f2cc55', '#c98f35'], [0, 0, 0, 1, 0])
        q.location, q.rotation_euler = (x - .05, y, pz + .03 * (i == 2)), (0, 0, math.radians(r))
    for x, y in ((-.02, -.24), (.05, -.27), (-.08, -.265)):                                          # radijsjes
        bol((x, y, pz + .035), .036, '#c92a4a', n=14)
        bol((x + .008, y, pz + .085), (.022, .012, .026), '#4ea24b', n=10)
    for i in range(4):                                                                              # augurken
        o = bol((-.40 + .07 * i, -.24 + .01 * i, pz + .025), (.055, .020, .020), '#5f8a35', n=14)
    draaivorm((-.02, .13, pz), [(0, 0), (.075, 0), (.085, .06), (.075, .062), (.07, .035), (0, .035)], '#f3ede0')   # mosterd/mierikswortel
    draaivorm((-.02, .13, pz + .035), [(0, .035), (.04, .025), (.07, .0)], '#f8f4e4')
    for i in range(5):                                                                              # bosje peterselie
        bol((-.60 + .03 * (i % 3), .02 + .03 * (i // 3), pz + .03 + .015 * (i % 2)), (.035, .03, .03), ('#3c8a3f', '#4ea24b')[i % 2], n=10)
    o = bol((.78, .12, .16), (.27, .17, .13), '#a9672c', n=26)                                        # boerenbrood
    for i in range(4):
        blok((.66 + .08 * i, .10, .278 - .012 * abs(i - 1.5)), (.018, .19, .02), '#f0d6a4', (0, 0, 24))
    for i in range(3):
        blok((.62 + .10 * i, -.20, .075 + .012 * i), (.20, .15, .028), '#e9c892', (0, -8, 14 - 7 * i), rond=.012)
        blok((.62 + .10 * i, -.20, .071 + .012 * i), (.215, .165, .022), '#8e5122', (0, -8, 14 - 7 * i), rond=.012)
    glaasje(-.98, -.22, .036)
    glaasje(-.82, -.28, .036)
    # fles Zirbenschnaps met dennenappel erin
    fx, fy = -.95, .12
    draaivorm((fx, fy, .036), [(0, 0), (.10, 0), (.105, .02), (.105, .30), (.085, .37), (.036, .42), (.034, .52), (.04, .52), (.04, .54), (0, .54)], '#d08a3c')
    draaivorm((fx, fy, .57), [(0, 0), (.034, 0), (.036, .06), (0, .065)], '#b98a5a')
    blok((fx, fy - .108, .20), (.155, .012, .17), '#f7edd2')
    letters('Zirbe', (fx, fy - .118, .235), .078, '#2f5233', diep=.003)
    for i, (dx, dz) in enumerate(((0, .152), (-.018, .165), (.018, .165))):
        bol((fx + dx, fy - .116, dz), (.014, .004, .02), '#7a4a22', n=8)
    camera((0, -3.5, 1.45), (0, 0, -.06), 42)
    zon((.35, .55, -.75), 2.4, (1, .86, .66), 12)
    schilder_af(a.uit, 1500, 1000, False, a.deel, a.samples, ((1, .85, .7), .6), bol=0, ink=1.1, schaduw=(.72, .58, .52), warm=(1.08, 1.02, .92), licht_wit=True, S=(1500 * a.deel) / 1080 * .85)


def glas(a):
    """Los glaasje Zirbenschnaps, om in de hand te geven."""
    begin()
    glaasje(0, 0, 0)
    camera((0, -1.2, .16), (0, 0, .085), 12)
    zon((.35, .55, -.75), 2.4, (1, .86, .66), 12)
    schilder_af(a.uit, 420, 420, False, a.deel, a.samples, ((1, .85, .7), .6), bol=0, ink=1.6, schaduw=(.78, .66, .6), licht_wit=True, S=1.1)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('wat', choices=['buiten', 'pad', 'binnen', 'tafel', 'glas'])
    p.add_argument('uit')
    p.add_argument('--deel', type=float, default=1.)
    p.add_argument('--samples', type=int, default=20)
    a = p.parse_args()
    globals()[a.wat](a)
