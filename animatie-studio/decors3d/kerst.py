"""Kerstdecors: de warme Stube met kerstboom en kachel, de gedekte kersttafel (los, voor Onkel langs) en zijn kerstmenu.

  python decors3d/kerst.py kerststube beelden/achtergronden/kerststube.jpg
  python decors3d/kerst.py kersttafel beelden/dingen/kersttafel.png        (of schnitzelbord, kipferl)
"""
import argparse
import math

import numpy as np

import basis
from basis import DONKER, LICHTHOUT, begin, blok, bol, buis, camera, draaivorm, lamp, mesh, schilder_af
from planai import los, planken

GROEN = ('#1f5f3a', '#27704a', '#1a5232')
ROOD, GOUD, CREME = '#b3202a', '#e8b23a', '#f6efe0'


def boom(x, y, z, h, zaad=1):
    """Volle kerstboom: takkenlagen, ballen, brandende kaarsjes en een ster."""
    rng = np.random.default_rng(zaad)
    buis((x, y, z), (x, y, z + .4), .11, DONKER)
    n, m = 7, 26
    for k in range(n):
        z0, r = z + .28 + (h - .45) * k / n, .36 * h * (1 - k / n) ** .85 + .05
        top = z0 + (h - .3) / n * 1.75
        V = [(x, y, top)]
        for i in range(m):
            t = 2 * math.pi * i / m
            q = r * (1.0 if i % 2 else .84) * (1 + .06 * rng.normal())
            V.append((x + q * math.cos(t), y + q * math.sin(t), z0 - (.09 if i % 2 else 0)))
        mesh(V, [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)], GROEN, [int(rng.integers(3)) for _ in range(m)])
        for i in range(max(3, 9 - k)):
            t = math.pi * (1.0 + (i + .5 * (k % 2) + .2) / max(3, 9 - k)) + .12 * rng.normal()
            q = r * .93
            p = (x + q * math.cos(t), y + q * math.sin(t), z0 + .03)
            if i % 2:
                bol(p, .085, (ROOD, GOUD, '#e9e4da', '#2f6fa8')[int(rng.integers(4))], n=14)
            else:
                buis((p[0], p[1], p[2] + .02), (p[0], p[1], p[2] + .16), .022, CREME, n=8)
                bol((p[0], p[1], p[2] + .21), (.030, .030, .055), '#ffd873', gloei=5, n=10)
    s, c = .2, z + h + .10
    P = [((s if i % 2 == 0 else s * .42) * math.sin(math.pi * i / 5), (s if i % 2 == 0 else s * .42) * math.cos(math.pi * i / 5)) for i in range(10)]
    mesh([(x, y - .07, c)] + [(x + a, y, c + b) for a, b in P], [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], '#ffd45a', gloei=1.4)


def slinger(x0, x1, y, z, door=.35, n=60, zaad=0):
    """Dennenslinger met rode strikken en lampjes."""
    rng = np.random.default_rng(zaad)
    P = [(x0 + (x1 - x0) * i / n, y, z - door * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    for i, p in enumerate(P):
        for _ in range(4):
            q = rng.normal(size=3) * (.06, .05, .09)
            buis(p, (p[0] + q[0], p[1] + q[1] - .04, p[2] + q[2]), .035, GROEN[int(rng.integers(3))], r2=.008, n=6)
        if i % 6 == 3:
            bol((p[0], p[1] - .09, p[2] - .03), .045, '#ffd873', gloei=4, n=10)
        if i % 12 == 0:
            bol((p[0], p[1] - .10, p[2] - .05), .075, ROOD, n=12)


def pakje(x, y, z, b, d, h, kl, lint):
    blok((x, y, z + h / 2), (b, d, h), kl)
    blok((x, y, z + h / 2), (b * .16, d + .02, h + .02), lint)
    blok((x, y, z + h / 2), (b + .02, d * .16, h + .02), lint)
    for s in (-1, 1):
        bol((x + s * .08, y, z + h + .05), (.09, .04, .05), lint, n=12)


def kerststube(a):
    begin()
    W, D, H = 2.9, 3.2, 3.55
    kl = ('#a8682e', '#b57838', '#99602c')
    for i in range(16):
        blok((-W + .19 + .39 * i, -1, -.05), (.38, 9, .1), ('#8f5a2c', '#9b6433', '#845227')[i % 3])
    for i in range(13):
        blok((0, D + .05, .14 + .285 * i), (2 * W + .4, .12, .275), kl[i % 3], rond=.02)
        for s in (-1, 1):
            blok((s * (W + .05), -1, .14 + .285 * i), (.12, 9, .275), kl[(i + 1) % 3], rond=.02)
    for i in range(13):
        blok((-W + .23 + .46 * i, -1, H + .05), (.45, 9, .1), ('#9a6230', '#a56c36', '#8f592a')[i % 3])
    for y in (-3.6, -1.9, -.2, 1.5):
        blok((0, y, H - .13), (2 * W, .26, .30), DONKER)
    # groene tegelkachel links
    x, y = -1.85, D - .55
    blok((x, y - .1, .20), (1.75, 1.25, .40), '#e8e0d2')
    for r in range(6):
        for c in range(4):
            blok((x - .57 + .38 * c, y - .55, .60 + .36 * r), (.365, .10, .345), ('#23704a', '#1d6340', '#2a7d54')[(r * 3 + c) % 3], rond=.03)
        for c in range(3):
            blok((x + .74, y - .32 + .36 * c, .60 + .36 * r), (.10, .345, .345), ('#1d6340', '#23704a')[(r + c) % 2], rond=.03)
    blok((x, y - .02, 1.5), (1.44, 1.0, 2.1), '#1d6340')
    blok((x, y - .1, 2.64), (1.70, 1.25, .13), '#efe8da', rond=.03)
    blok((x, y, 3.05), (1.0, .8, .72), '#23704a', rond=.04)
    blok((x, y - .625, .80), (.72, .06, .60), '#2b1a12')
    for i, (q, h) in enumerate(((-.2, .26), (-.05, .40), (.10, .33), (.22, .22))):
        buis((x + q, y - .67, .55), (x + q * .8, y - .67, .55 + h), .085, ('#ff9a2e', '#ffc84a')[i % 2], r2=.005, n=10, gloei=4)
    for i in range(3):                                                                               # sokken aan de kachel
        q = x - .5 + .46 * i
        blok((q, y - .70, 2.34), (.17, .07, .42), (ROOD, '#2f7a48', ROOD)[i], rond=.03)
        blok((q + .07, y - .70, 2.15), (.29, .07, .15), (ROOD, '#2f7a48', ROOD)[i], rond=.03)
        blok((q, y - .71, 2.53), (.21, .09, .11), '#f7f3ea', rond=.03)
    # raam in de nacht, met gordijnen
    for dx, b in ((0, 1.40),):
        blok((dx + .12, D - .03, 2.02), (b + .22, .10, 1.42), DONKER)
        blok((dx + .12, D - .09, 2.02), (b, .03, 1.20), '#27457c', gloei=.55)
        for s in range(22):
            q = np.random.default_rng(s).random(2)
            bol((dx + .12 - b / 2 + .06 + q[0] * (b - .12), D - .12, 1.50 + 1.05 * q[1]), .018, '#eef4ff', gloei=1.2, n=8)
        bol((dx + .12, D - .10, 1.42), (b / 2 - .02, .04, .10), '#dfe9ff', gloei=.6)
        blok((dx + .12, D - .13, 2.02), (.05, .05, 1.2), DONKER)
        blok((dx + .12, D - .13, 2.05), (b, .05, .05), DONKER)
        blok((dx + .12, D - .16, 1.30), (b + .36, .26, .07), LICHTHOUT)
        for s in (-1, 1):
            for i in range(4):
                for j in range(9):
                    w = .10 + .03 * abs(j - 4) / 4
                    blok((dx + .12 + s * (.86 - i * w), D - .17 - .02 * (i % 2), 1.40 + .155 * j), (w + .005, .03, .156), (ROOD, CREME, '#d9807f')[0 if (i % 2 and j % 2) else 1 if not (i % 2 or j % 2) else 2])
        for i in range(19):
            blok((dx + .12 - .80 + .10 * i, D - .20, 2.72), (.101, .03, .20), (ROOD, CREME)[i % 2])
    for i, q in enumerate((-.35, .12, .58)):                                                          # kaarsen in de vensterbank
        buis((q, D - .22, 1.34), (q, D - .22, 1.52 + .05 * (i % 2)), .035, CREME, n=10)
        bol((q, D - .22, 1.60 + .05 * (i % 2)), (.03, .03, .06), '#ffd873', gloei=5, n=10)
    blok((.2, D - .35, .52), (2.4, .6, .10), LICHTHOUT, rond=.03)                                      # bank met kussens
    blok((.2, D - .12, .98), (2.4, .08, .62), '#b57838')
    boom(1.92, D - 1.15, 0, 2.95, 4)
    for q in ((1.35, D - 2.0, .46, .40, .34, ROOD, GOUD), (1.92, D - 2.25, .52, .42, .28, '#2f7a48', CREME), (2.45, D - 2.05, .40, .40, .44, '#2f6fa8', GOUD)):
        pakje(q[0], q[1], 0, q[2], q[3], q[4], q[5], q[6])
    slinger(-W + .1, .1, D - .55, 3.32, .30, zaad=1)
    slinger(-.0, W - .1, D - .55, 3.32, .30, zaad=2)
    buis((.12, .6, H - .1), (.12, .6, 2.98), .02, '#3a2a20', n=6)                                      # lamp met rode kap
    draaivorm((.12, .6, 2.72), [(.36, 0), (.34, .03), (.10, .28), (.03, .30)], ROOD)
    draaivorm((.12, .6, 2.71), [(.37, 0), (.37, .05)], CREME)
    bol((.12, .6, 2.74), .10, '#ffe7a8', gloei=5)
    lamp((.12, .5, 2.45), 170, (1, .74, .42), .5)
    lamp((-1.85, 1.6, 1.0), 95, (1, .50, .20), .4)
    lamp((1.6, .6, 1.7), 75, (1, .72, .40), .5)
    lamp((0, -3.5, 2.6), 120, (1, .76, .50), 1.2)
    camera((0, -4.6, 1.75), (0, 3, 2.0), 39)
    schilder_af(a.uit, 1350, 2400, False, a.deel, a.samples, ((1, .72, .50), .30), bol=8, schaduw=(.60, .42, .40), warm=(1.10, 1.0, .86))


def kaars(x, y, z, h=.34, r=.05, kl=ROOD):
    buis((x, y, z), (x, y, z + h), r, kl, n=16)
    buis((x, y, z + h), (x, y, z + h + .03), .008, '#3a2a20', n=6)
    bol((x, y, z + h + .085), (.032, .032, .065), '#ffd560', gloei=3.5, n=14)


def kersttafel(a):
    """Lange tafel met rood kleed. Midden vrij voor de borden; hij is breder dan het beeld."""
    begin()
    B, y0, y1 = 2.1, -.62, .72
    mesh([(-B, y0, 0), (B, y0, 0), (B, y1, 0), (-B, y1, 0)], [(0, 1, 2, 3)], '#b3202a')
    n = 150                                                                                          # kleed valt in plooien naar voren
    X = [(-B + 2 * B * i / n) for i in range(n + 1)]
    diep = lambda x, k: y0 - (.02 + .055 * k * (1 + math.sin(x * 11 + .8 * math.sin(3 * x))))
    R = [(0, 0), (.06, .25), (.8, 1), (.9, 1.02), (.96, 1.03), (1.7, 1.2)]
    V = [(x, diep(x, k), -z) for z, k in R for x in X]
    F = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(len(R) - 1) for i in range(n)]
    mesh(V, F, ['#b3202a', '#f1e7d2', GOUD], [(0, 0, 1, 2, 0)[j] for j in range(len(R) - 1) for i in range(n)], glad=True)
    mesh([(-B, -.42, .006), (B, -.42, .006), (B, .50, .006), (-B, .50, .006)], [(0, 1, 2, 3)], '#f6efe0')   # witte loper
    for y in (-.42, .50):
        blok((0, y, .008), (2 * B, .035, .012), GOUD)
    # adventskrans links
    rng, cx, cy = np.random.default_rng(5), -1.06, .14
    for i in range(230):
        t = 6.283 * i / 230
        q = (cx + .30 * math.cos(t), cy + .26 * math.sin(t), .07)
        d = rng.normal(size=3) * (.07, .06, .05)
        buis(q, (q[0] + d[0], q[1] + d[1], max(.02, q[2] + abs(d[2]))), .032, GROEN[int(rng.integers(3))], r2=.006, n=6)
    for i in range(8):
        t = 6.283 * (i + .5) / 8
        bol((cx + .31 * math.cos(t), cy + .27 * math.sin(t), .13), .036, (ROOD, GOUD)[i % 2], n=12)
    for i in range(4):
        t = 6.283 * (i + .5) / 4
        kaars(cx + .28 * math.cos(t), cy + .22 * math.sin(t), .10, .28 + .03 * (i % 3))
    # rechts: broodmand, zout en een kandelaar
    draaivorm((1.18, .22, 0), [(0, .01), (.24, .01), (.31, .17), (.29, .17), (.23, .03), (0, .03)], '#b9823f')
    for i, (x, y) in enumerate(((1.06, .20), (1.24, .14), (1.20, .32), (1.32, .26))):
        bol((x, y, .19), (.12, .10, .08), ('#c07a34', '#cf8c42')[i % 2])
    draaivorm((.80, .40, 0), [(0, 0), (.10, 0), (.09, .03), (.025, .05), (.025, .20), (.07, .23), (0, .23)], GOUD)
    kaars(.80, .40, .23, .30, .035, CREME)
    draaivorm((-.60, .42, 0), [(0, 0), (.10, 0), (.09, .03), (.025, .05), (.025, .20), (.07, .23), (0, .23)], GOUD)
    kaars(-.60, .42, .23, .26, .035, CREME)
    # bestek en servet bij zijn bord
    for x in (-.50, .50):
        blok((x, -.20, .02), (.030, .36, .012), '#c9d0d6')
    blok((.50, -.02, .02), (.055, .24, .012), '#dfe5ea')
    for i in (-1, 0, 1):
        blok((-.50 + .022 * i, .02, .02), (.010, .14, .012), '#c9d0d6')
    mesh([(-.76, -.36, .02), (-.56, -.36, .02), (-.56, .0, .02), (-.76, .0, .02)], [(0, 1, 2, 3)], '#2f7a48')
    for i in range(16):                                                                              # dennentakjes en besjes op de loper
        x, y = (-.30 + .04 * i, .40 + .02 * math.sin(i))
        for _ in range(3):
            d = rng.normal(size=2) * .05
            buis((x, y, .015), (x + d[0] + .04, y + d[1], .05), .022, GROEN[int(rng.integers(3))], r2=.005, n=6)
        if i % 4 == 1:
            bol((x, y - .03, .05), .028, ROOD, n=10)
    los(a, 1500, 1500, (0, -8.2, 3.3), (0, 0, -.52), 18.6)


def bord3d(r=.52):
    draaivorm((0, 0, 0), [(0, 0), (.6 * r, 0), (r, .07), (1.01 * r, .085), (.99 * r, .09), (.62 * r, .03), (0, .03)], '#f7f3ea', 60)
    draaivorm((0, 0, .003), [(.93 * r, .075), (r, .092), (1.015 * r, .088)], ROOD, 60)


def lap(cx, cy, z, rx, ry, zaad):
    """Gepaneerde schnitzel: grillige rand, bultig korstje."""
    rng = np.random.default_rng(zaad)
    n, m = 54, 9
    rand = [1 + .09 * math.sin(3 * t + zaad) + .06 * math.sin(7 * t + 2 * zaad) + .03 * rng.normal() for t in (6.283 * i / n for i in range(n))]
    V = [(cx + rx * rand[i] * j / m * math.cos(6.283 * i / n), cy + ry * rand[i] * j / m * math.sin(6.283 * i / n), z + .075 * (1 - (j / m) ** 5) + .014 * rng.random()) for j in range(m + 1) for i in range(n)]
    F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m) for i in range(n)]
    mesh(V, F, ['#d98a2b', '#e29a38', '#cb7a20', '#eaa948'], [int(v) for v in rng.choice(4, len(F), p=[.42, .33, .12, .13])], glad=True)


def citroen(x, y, z):
    draaivorm((x, y, z), [(0, 0), (.095, 0), (.10, .015), (.095, .03), (0, .03)], '#f3cf2f', 26)
    draaivorm((x, y, z + .031), [(0, 0), (.078, 0)], '#fbe98a', 26)


def schnitzelbord(a):
    """Groot bord met een Schnitzel, aardappelsalade, citroen en peterselie."""
    begin()
    bord3d()
    lap(-.06, -.05, .06, .44, .29, 3)
    citroen(-.12, -.10, .15)
    rng = np.random.default_rng(1)
    for i in range(26):                                                                              # Erdäpfelsalat
        r, t = .15 * math.sqrt(rng.random()), 6.283 * rng.random()
        draaivorm((.28 + r * math.cos(t), .24 + .7 * r * math.sin(t), .07 + .09 * rng.random()), [(0, 0), (.058, 0), (.058, .022), (0, .022)], ('#f2d77a', '#f7e29a')[i % 2], 12)
    for i in range(18):
        r, t = .13 * rng.random(), 6.283 * rng.random()
        blok((.28 + r * math.cos(t), .24 + .7 * r * math.sin(t), .19), (.03, .012, .012), '#3f9a4a', (0, 0, 360 * rng.random()))
    for i in range(9):
        bol((.10 + .035 * rng.normal(), -.12 + .03 * rng.normal(), .16), .024, '#3f9a4a', n=8)
    los(a, 900, 520, (0, -4.4, 2.5), (0, 0, .07), 13.6)


def kipferl(a):
    """Bord met een berg Vanillekipferl onder poedersuiker."""
    begin()
    bord3d(.46)
    rng = np.random.default_rng(8)
    plekken = [(r * math.cos(t + .3 * k), .8 * r * math.sin(t + .3 * k), .07 + .085 * k) for k, (r, q) in enumerate(((.29, 7), (.19, 5), (.07, 2))) for t in (6.283 * i / q for i in range(q))]
    for x, y, z in plekken:
        w, m = 6.283 * rng.random(), 11
        P = [(x + .095 * math.cos(w + math.pi * 1.15 * i / m), y + .095 * math.sin(w + math.pi * 1.15 * i / m)) for i in range(m + 1)]
        k, V = 12, []
        for i, (u, v) in enumerate(P):                                                               # één gladde buis, dun aan de punten
            r, h = .010 + .040 * math.sin(math.pi * i / m), w + math.pi * 1.15 * i / m
            V += [(u + r * math.cos(6.283 * j / k) * math.cos(h), v + r * math.cos(6.283 * j / k) * math.sin(h), z + r * math.sin(6.283 * j / k)) for j in range(k)]
        mesh(V, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(m) for j in range(k)], '#ecc88a', glad=True)
        for i in range(16):
            p = P[int(rng.integers(1, m))]
            bol((p[0] + .012 * rng.normal(), p[1] + .012 * rng.normal(), z + .037), (.014, .014, .007), '#ffffff', n=8)
    los(a, 900, 620, (0, -4.2, 2.3), (0, 0, .12), 12.8)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('wat', choices=['kerststube', 'kersttafel', 'schnitzelbord', 'kipferl'])
    p.add_argument('uit')
    p.add_argument('--deel', type=float, default=1.)
    p.add_argument('--samples', type=int, default=20)
    a = p.parse_args()
    globals()[a.wat](a)
