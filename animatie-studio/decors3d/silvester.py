"""Oudejaarsavond: versierde Stube, gedekte tafel met kaasfondue, tin gieten, geluksvarkentje, klok, Sekt en vuurwerk.

  python decors3d/silvester.py silvesterstube beelden/achtergronden/silvesterstube.jpg
  python decors3d/silvester.py sektfles beelden/dingen/sektfles.png        (of een ander los ding hieronder)
"""
import argparse
import math

import numpy as np

import kerst
from basis import DONKER, LICHTHOUT, SNEEUW, begin, blok, bol, buis, draaivorm, lamp, letters, mesh
from familiekerst import beker
from kaibling import groep
from kerst import CREME, GOUD, GROEN, ROOD, kaars
from planai import los

NACHTBLAUW, ZILVER, SEKT = '#1f3c78', '#c9d0d6', '#f0cf62'
FEEST = (ROOD, '#e8b23a', '#2f7a48', '#2f6fa8', '#d9608a')


def ballon(x, y, z, r, kl):
    draaivorm((x, y, z - r * 1.15), [(0, 0), (r * .12, .02), (r * .55, r * .35), (r * .93, r * .95), (r, r * 1.35), (r * .88, r * 1.85), (r * .5, r * 2.2), (0, r * 2.32)], kl, 24)
    bol((x - r * .35, y - r * .78, z + r * .45), (r * .16, r * .06, r * .22), '#ffffff', n=10)
    buis((x, y, z - r * 1.2), (x + .05, y + .05, z - r * 1.2 - .55), .008, '#f6efe0', n=5)


def silvesterstube(a):
    """De kerststube, maar dan versierd: ballonnen, vlaggetjes, slingers en 2027 boven het raam."""
    eigen = kerst.camera

    def versier(*k):
        D = 3.2
        for i in range(17):                                                                          # vlaggetjes onder de balk
            x = -2.75 + 5.5 * i / 16
            z = 3.22 - .30 * 4 * (((i % 8) / 8) * (1 - (i % 8) / 8))
            mesh([(x - .14, D - .72, z), (x + .14, D - .72, z), (x, D - .72, z - .30)], [(0, 1, 2)], FEEST[i % 5])
        for i, (x, z, r, kl) in enumerate(((-2.35, 2.95, .26, 0), (-1.95, 3.12, .24, 1), (-2.15, 2.55, .25, 3), (2.45, 3.05, .26, 4), (2.05, 3.18, .23, 1), (2.62, 2.62, .22, 3))):
            ballon(x, D - 1.35 - .07 * i, z, r, FEEST[kl])
        for i, c in enumerate('2027'):                                                               # gouden folieballonnen
            letters(c, ((-.98, -.56, .74, 1.16)[i], D - 1.95, 2.98 + .04 * (i % 2)), .62, '#f0b429', font='AlegreyaSC-Bold.ttf', diep=.05)
            buis(((-.98, -.56, .74, 1.16)[i], D - 1.93, 3.2), ((-.98, -.56, .74, 1.16)[i], D - 1.93, 3.55), .008, '#f6efe0', n=5)
        rng = np.random.default_rng(2)
        for s, x in enumerate((-1.25, 1.42)):                                                        # krulslingers
            for i in range(44):
                t = i / 43
                q = lambda t: (x + .09 * math.cos(26 * t), 1.9 + .09 * math.sin(26 * t), 3.35 - 1.15 * t)
                buis(q(t), q(t + 1 / 43), .018, FEEST[(s * 2 + 4) % 5], n=5)
        for _ in range(60):                                                                          # confetti op de vloer
            x, y = rng.uniform(-2.4, 2.4), rng.uniform(-2.6, 2.2)
            blok((x, y, .012), (.07, .05, .008), FEEST[int(rng.integers(5))], (0, 0, rng.uniform(0, 90)))
        eigen(*k)
    kerst.camera = versier
    kerst.kerststube(a)


def kaaspot(z=0):
    """Rode fonduepan op een rechaud met vlammetje."""
    for t in range(3):
        q = 2.09 * t + .5
        buis((.13 * math.cos(q), .13 * math.sin(q), z), (.11 * math.cos(q), .11 * math.sin(q), z + .13), .010, '#2b2b33', n=6)
    draaivorm((0, 0, z + .125), [(.12, 0), (.14, .012), (.12, .02)], '#2b2b33', 24)
    draaivorm((0, 0, z), [(0, 0), (.06, 0), (.06, .04), (0, .045)], ZILVER, 20)
    bol((0, 0, z + .075), (.022, .022, .04), '#ffb43a', gloei=4, n=10)
    draaivorm((0, 0, z + .14), [(0, 0), (.13, 0), (.175, .05), (.18, .13), (.165, .135), (.155, .115), (0, .115)], ROOD, 30)
    draaivorm((0, 0, z + .256), [(0, .006), (.10, .004), (.155, 0)], '#f7d154', 30)
    for x, y, r in ((-.06, -.05, .025), (.05, -.08, .018), (.08, .03, .022), (-.02, .06, .02)):
        bol((x, y, z + .262), (r, r, r * .5), '#fbe38a', n=10)
    buis((.17, -.02, z + .22), (.33, -.06, z + .235), .022, ROOD, .018, n=12)
    for x, d in ((-.09, .10), (.03, .07), (.10, .12)):                                                # druipers
        bol((x, -math.sqrt(.178 ** 2 - x * x) - .003, z + .27 - d / 2), (.016, .010, d / 2), '#f7d154', n=10)


def silvestertafel(a):
    """Feesttafel voor vier: nachtblauw kleed met gouden sterren, fonduepan in het midden, borden met brood en augurk, kaarsen en confetti."""
    begin()
    B, y0, y1 = 2.1, -.62, .72
    mesh([(-B, y0, 0), (B, y0, 0), (B, y1, 0), (-B, y1, 0)], [(0, 1, 2, 3)], NACHTBLAUW)
    n = 150
    X = [(-B + 2 * B * i / n) for i in range(n + 1)]
    diep = lambda x, k: y0 - (.02 + .055 * k * (1 + math.sin(x * 11 + .8 * math.sin(3 * x))))
    R = [(0, 0), (.06, .25), (.8, 1), (.9, 1.02), (.96, 1.03), (1.7, 1.2)]
    V = [(x, diep(x, k), -z) for z, k in R for x in X]
    F = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(len(R) - 1) for i in range(n)]
    mesh(V, F, [NACHTBLAUW, GOUD, '#f1e7d2'], [(0, 0, 1, 2, 0)[j] for j in range(len(R) - 1) for i in range(n)], glad=True)
    rng = np.random.default_rng(5)
    for i in range(26):                                                                              # sterren op het kleed
        x, z, s = -1.3 + 2.6 * ((i * .618) % 1), -.16 - .52 * ((i * .37) % 1), .028 + .016 * (i % 3)
        P = [((s if j % 2 == 0 else s * .42) * math.sin(math.pi * j / 5), (s if j % 2 == 0 else s * .42) * math.cos(math.pi * j / 5)) for j in range(10)]
        mesh([(x, -.80, z)] + [(x + p, -.80, z + q) for p, q in P], [(0, 1 + j, 1 + (j + 1) % 10) for j in range(10)], GOUD)
    mesh([(-B, -.52, .006), (B, -.52, .006), (B, .56, .006), (-B, .56, .006)], [(0, 1, 2, 3)], '#f6efe0')
    for y in (-.52, .56):
        blok((0, y, .008), (2 * B, .035, .012), GOUD)
    for i, x in enumerate((-.90, -.45, .45, .90)):
        draaivorm((x, -.27, .008), [(0, .004), (.11, .004), (.17, .022), (.175, .028), (.11, .012), (0, .012)], '#fbf7ee', 34)
        draaivorm((x, -.27, .030), [(.165, .002), (.176, .002)], ROOD, 34)
        for k in range(7):
            q = rng.normal(size=2) * .045
            blok((x + q[0] - .03, -.27 + q[1], .045 + .022 * (k % 3)), (.042, .042, .040), ('#e2b25e', '#d59c45')[k % 2], (0, 0, 40 * k))
        for k in range(2):
            bol((x + .09, -.30 + .05 * k, .035), (.035, .014, .014), '#5a8f35', n=10)
        for q in (-.21, .21):
            blok((x + q, -.27, .02), (.014, .22, .010), ZILVER)
    kaaspot(.0)
    for x in (-.66, .66):
        kaars(x, .30, .02, .15, .04, GOUD)
        for i in range(60):
            t = 6.283 * i / 60
            q = (x + .09 * math.cos(t), .30 + .08 * math.sin(t), .04)
            d = rng.normal(size=3) * (.05, .04, .03)
            buis(q, (q[0] + d[0], q[1] + d[1], max(.02, q[2] + abs(d[2]))), .022, GROEN[i % 3], r2=.005, n=6)
    los(a, 1500, 1500, (0, -8.2, 3.3), (0, 0, -.52), 18.6)


def zintafel(a):
    """Houten tafel met een kom water, een kaars met gietlepel en drie klaargelegde stukjes tin."""
    begin()
    for i in range(6):
        blok((0, -.52 + .22 * i, -.04), (3.6, .215, .08), ('#a8682e', '#b87838', '#99602c')[i % 3], rond=.01)
    blok((0, -.64, -.12), (3.6, .05, .22), '#8a5626')
    for x in (-1.05, 1.05):
        blok((x, -.55, -.75), (.14, .14, 1.2), '#8a5626')
    blok((0, -.50, -.75), (2.2, .06, .5), '#99602c')
    draaivorm((0, -.12, 0), [(0, 0), (.13, 0), (.22, .07), (.26, .17), (.245, .175), (.235, .15), (0, .15)], '#2f6fa8', 36)
    draaivorm((0, -.12, .152), [(0, .002), (.236, 0)], '#a9dcef', 36)
    for r in (.08, .15):
        draaivorm((0, -.12, .155), [(r, 0), (r + .01, .003)], '#ffffff', 36)
    kaars(.52, -.15, 0, .12, .05, CREME)
    kaars(-.60, .05, 0, .22, .04, ROOD)
    for x, s in ((-.42, 0), (-.34, 1), (-.50, 1)):
        bol((x, -.32 + .04 * s, .025), (.04, .03, .02), ZILVER, n=10)
    los(a, 1500, 1500, (0, -8.2, 3.3), (0, 0, -.52), 18.6)


def fonduevork(wat):
    begin()
    buis((0, 0, -.75), (0, 0, -.42), .036, ROOD, n=12)
    buis((0, 0, -.42), (0, 0, .30), .020, ZILVER, n=10)
    if wat == 'brood':
        blok((0, 0, .36), (.24, .20, .22), '#e2b25e', (0, 8, 20), rond=.03)
        bol((0, -.03, .45), (.16, .14, .09), '#f7d154', n=16)
        for x, d in ((-.08, .10), (.06, .14)):
            bol((x, -.13, .40 - d / 2), (.03, .02, d), '#f7d154', n=10)
    if wat == 'schnitzel':
        for x, z, r in ((0, .48, 1.), (.10, .55, .7), (-.12, .44, .7)):
            bol((x, 0, z), (.34 * r, .07, .24 * r), '#dd9434', n=22)
        bol((.05, -.07, .52), (.10, .03, .06), '#c97f28', n=12)
    los(a_, 400, 800, (0, -7, .2), (0, 0, -.02), 6.2 if wat != 'schnitzel' else 7.6)


def vork_brood(a):
    global a_
    a_ = a
    fonduevork('brood')


def vork_schnitzel(a):
    global a_
    a_ = a
    fonduevork('schnitzel')


def vork_leeg(a):
    global a_
    a_ = a
    fonduevork('leeg')


def kaasspat(a):
    begin()
    bol((0, 0, 0), (.16, .08, .22), '#f7d154', n=16)
    bol((-.04, -.06, .07), (.04, .03, .07), '#fdf0b8', n=10)
    los(a, 200, 240, (0, -7, .2), (0, 0, 0), 4)


def glueckspig(a):
    """Marsepeinen geluksvarken met een klavertje vier."""
    begin()
    R = '#f4a9b4'
    bol((0, 0, 0), (.50, .34, .38), R, n=30)
    bol((-.40, -.10, .12), (.30, .27, .28), R, n=26)
    bol((-.62, -.24, .08), (.12, .10, .10), '#ea8f9d', n=18)
    for s in (-.045, .045):
        bol((-.65 + s, -.335, .085), (.018, .014, .028), '#8a3f4c', n=8)
    for x, y in ((-.30, -.10), (-.56, .02)):
        buis((x, y - .05, .32), (x + .03 * (1 if x > -.4 else -1), y - .10, .50), .10, R, .01, n=10)
    for x in (-.50, -.32):
        bol((x, -.335 + .02 * (x > -.4), .20), (.028, .018, .040), '#2b1a16', n=10)
    for i in range(7):
        t = math.pi * (1.15 + .7 * i / 6)
        bol((-.46 + .12 * math.cos(t), -.345, .02 + .06 * math.sin(t)), .013, '#8a3f4c', n=8)
    for x in (-.28, .28):
        for y in (-.16, .12):
            buis((x, y, -.24), (x, y, -.52), .10, '#ea8f9d', .09, n=14)
    q = lambda t: (.46 + .20 * t + .05 * math.sin(11 * t), -.04, .12 + .12 * t + .06 * math.cos(11 * t))
    for i in range(14):
        buis(q(i / 14), q((i + 1) / 14), .026, '#ea8f9d', n=8)
    for i in range(4):                                                                               # klavertje vier op de rug
        t = math.pi / 4 + math.pi / 2 * i
        bol((.12 + .10 * math.cos(t), -.12, .55 + .10 * math.sin(t)), (.085, .03, .085), '#2f8a45', n=16)
    buis((.12, -.11, .55), (.10, -.10, .36), .018, '#2f8a45', n=8)
    los(a, 760, 680, (0, -7, .9), (-.03, 0, .08), 13.4)


def tin(vorm):
    begin()
    n = 72
    if vorm == 'hart':
        P = [(.52 * math.sin(t) ** 3, .52 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 15) for t in (6.283 * i / n for i in range(n))]
    elif vorm == 'berg':
        K = [(-.62, -.38), (-.44, -.08), (-.32, -.02), (-.14, .46), (-.04, .30), (.06, .20), (.20, .34), (.34, .02), (.48, -.10), (.64, -.38)]
        P = [(K[i][0] + (K[i + 1][0] - K[i][0]) * j / 8, K[i][1] + (K[i + 1][1] - K[i][1]) * j / 8) for i in range(9) for j in range(8)][::-1]
    else:
        P = [((.62 + .07 * math.sin(3 * t + 1) + .03 * math.sin(7 * t)) * math.sin(t), (.42 + .05 * math.sin(4 * t)) * math.cos(t)) for t in (6.283 * i / n for i in range(n))]
    n = len(P)
    c = (sum(p[0] for p in P) / n, sum(p[1] for p in P) / n)
    mesh([(c[0], -.17, c[1])] + [(c[0] + k * (x - c[0]), y, c[1] + k * (z - c[1])) for k, y in ((.72, -.14), (1, 0)) for x, z in P],
         [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)], '#b9c3cc', glad=True)
    rng = np.random.default_rng(len(vorm))
    for i in range(16):                                                                              # grillige klontjes, zoals echt gegoten tin
        x, z = P[int(rng.integers(n))]
        bol((x * .93, -.05, z * .93), .035 + .03 * rng.random(), ('#c9d2da', '#a7b2bc')[i % 2], n=10)
    for x, z in ((-.12, .10), (.14, -.02)):
        bol((x, -.165, z), (.09, .015, .035), '#eef3f7', n=10)
    los(a_, 520, 440, (0, -7, .2), (0, 0, 0), 12.4)


for _v in ('hart', 'berg', 'schnitzel'):
    def _maak(a, v=_v):
        global a_
        a_ = a
        tin(v)
    globals()[f'tin_{_v}'] = _maak


def gietlepel(a):
    begin()
    draaivorm((-.45, 0, 0), [(0, -.14), (.12, -.10), (.18, 0), (.165, .01), (.15, -.01), (0, -.02)], ZILVER, 26)
    draaivorm((-.45, 0, -.02), [(0, .004), (.15, 0)], '#e9eef2', 26)
    buis((-.28, 0, 0), (.55, 0, .16), .028, DONKER, .036, n=10)
    los(a, 700, 300, (0, -7, 1.2), (0, 0, .02), 10.8)


def klok(a):
    """Grote ronde keukenklok zonder wijzers; die zijn los (wijzer_groot, wijzer_klein) en draaien in de film."""
    begin()
    buis((0, 0, 0), (0, -.12, 0), 1.0, '#8a5626', n=72)
    buis((0, -.10, 0), (0, -.15, 0), .92, GOUD, n=72)
    buis((0, -.12, 0), (0, -.17, 0), .85, '#fbf6e6', n=72)
    for i in range(60):
        t = 6.2832 * i / 60
        r, l = .79, (.05 if i % 5 == 0 else .02)
        buis((r * math.sin(t), -.18, r * math.cos(t)), ((r - l) * math.sin(t), -.18, (r - l) * math.cos(t)), .012 if i % 5 == 0 else .005, '#2b1a16', n=6)
    for u in range(1, 13):
        t = 6.2832 * u / 12
        letters(str(u), (.60 * math.sin(t), -.18, .60 * math.cos(t)), .30, ROOD if u == 12 else '#2b1a16', font='AlegreyaSC-Bold.ttf', diep=.01)
    los(a, 900, 900, (0, -9, 0), (0, 0, 0), 13.4)


def wijzer(l, d):
    begin()
    mesh([(-d * .6, 0, -.14), (d * .6, 0, -.14), (d, 0, l * .62), (0, 0, l), (-d, 0, l * .62)], [(0, 1, 2, 3, 4)], '#2b1a16')
    buis((0, 0, 0), (0, -.03, 0), .055, GOUD, n=20)
    los(a_, 900, 900, (0, -9, 0), (0, 0, 0), 13.4)


def wijzer_groot(a):
    global a_
    a_ = a
    wijzer(.72, .035)


def wijzer_klein(a):
    global a_
    a_ = a
    wijzer(.48, .055)


def sektfles(a):
    """Groene Sektfles met goudfolie. Zonder kurk (die vliegt los)."""
    begin()
    draaivorm((0, 0, -.95), [(0, 0), (.24, 0), (.26, .05), (.26, .85), (.22, 1.05), (.12, 1.28), (.095, 1.42), (.095, 1.72), (.11, 1.74), (.11, 1.80), (0, 1.80)], '#2a6b3c', 34)
    draaivorm((0, 0, .37), [(.125, 0), (.102, .12), (.100, .40), (.115, .42), (.115, .475), (0, .475)], GOUD, 30)
    buis((0, 0, -.70), (0, 0, -.18), .266, CREME, n=36)
    for z in (-.70, -.20):
        buis((0, 0, z), (0, 0, z + .03), .270, GOUD, n=36)
    letters('SEKT', (0, -.268, -.45), .19, ROOD, font='AlegreyaSC-Bold.ttf', diep=.012)
    bol((-.13, -.215, .02), (.02, .02, .17), '#7fc08d', n=10)
    los(a, 420, 1200, (0, -8, .3), (0, 0, -.03), 5)


def kurk(a):
    begin()
    draaivorm((0, 0, -.14), [(0, 0), (.10, 0), (.085, .13), (.13, .17), (.14, .24), (.10, .30), (0, .31)], '#c99a5b', 24)
    draaivorm((0, 0, .115), [(0, .062), (.10, .055), (.10, .05)], GOUD, 20)
    los(a, 260, 300, (0, -7, .3), (0, 0, .02), 3.6)


def sektglas(a):
    """Hoog glas met Sekt en belletjes."""
    begin()
    draaivorm((0, 0, -.50), [(0, 0), (.20, 0), (.20, .015), (.03, .04), (.022, .40), (.05, .44)], '#dfeaf0', 30)
    draaivorm((0, 0, -.06), [(0, 0), (.05, 0), (.115, .10), (.135, .30), (.135, .42), (0, .42)], SEKT, 30)
    draaivorm((0, 0, .36), [(.136, 0), (.130, .16), (.122, .16), (.126, 0)], '#dfeaf0', 30)
    bol((0, 0, .37), (.128, .128, .035), '#fffbe6', n=20)
    rng = np.random.default_rng(3)
    for _ in range(12):
        bol((rng.uniform(-.09, .09), -.137, rng.uniform(.06, .33)), .012, '#fffbe6', n=8)
    bol((-.085, -.115, .24), (.012, .01, .12), '#ffffff', n=8)
    los(a, 320, 760, (0, -7, .4), (0, 0, .01), 3.7)


def vuurpot(a):
    """Vuurwerkdoos met kokers en een lont, stevig in de sneeuw gezet."""
    begin()
    bol((0, .1, -.40), (.92, .55, .20), SNEEUW, n=30)
    blok((0, 0, -.02), (1.10, .62, .62), ROOD, rond=.02)
    for z in (-.29, .25):
        blok((0, 0, z), (1.13, .65, .07), GOUD)
    letters('2027', (0, -.325, -.12), .34, '#ffe28a', font='AlegreyaSC-Bold.ttf', diep=.02)
    for i in range(5):
        for j in range(3):
            buis((-.42 + .21 * i, -.18 + .18 * j, .28), (-.42 + .21 * i, -.18 + .18 * j, .40), .085, (NACHTBLAUW, CREME)[(i + j) % 2], n=16)
    for i in range(12):
        t = i / 11
        q = lambda t: (-.55 - .42 * t, -.10 - .10 * t, .28 - .38 * t + .16 * math.sin(3.1 * t))
        buis(q(t), q(t + 1 / 11), .022, '#cfc3a0', n=6)
    los(a, 900, 640, (0, -8, 2.0), (-.06, 0, -.02), 15)


def raketten(a):
    """Bos vuurpijlen om te dragen, met een strik."""
    begin()
    for i, x in enumerate((-.24, -.08, .08, .24)):
        q = x * 1.5
        buis((x * .3, .02 * i, -.95), (q, .02 * i, .20), .016, '#e2c48a', n=6)
        buis((q * .96, .02 * i, .12), (q * 1.12, .02 * i, .58), .075, FEEST[i], n=16)
        buis((q * 1.12, .02 * i, .58), (q * 1.19, .02 * i, .80), .10, GOUD, .005, n=16)
        buis((q * 1.02, .02 * i, .28), (q * 1.045, .02 * i, .36), .079, CREME, n=16)
    for s in (-1, 1):
        bol((s * .10, -.08, -.42), (.11, .05, .07), ROOD, n=14)
    bol((0, -.10, -.42), .045, ROOD, n=12)
    los(a, 560, 1060, (0, -8, .3), (0, 0, -.07), 7.6)


def lontstok(a):
    """Lange aansteekstok, zodat hij niet boven het vuurwerk hoeft te hangen."""
    begin()
    buis((-.60, 0, -.10), (.50, 0, .04), .022, '#e2c48a', n=8)
    buis((-.72, 0, -.115), (-.58, 0, -.098), .032, '#5a2a1a', n=8)
    bol((-.74, 0, -.10), (.035, .03, .05), '#ffb43a', gloei=4, n=10)
    los(a, 700, 220, (0, -7, .2), (-.10, 0, -.04), 11.4)


def telefoonfoto(a):
    """Telefoon met de foto van vorig jaar: Onkel slaapt met zijn snor in de soep."""
    begin()
    blok((0, 0, 0), (.62, .07, 1.10), '#2b2b33', rond=.05)
    blok((0, -.04, 0), (.54, .01, .98), '#a8682e')
    blok((0, -.047, -.31), (.54, .01, .36), ROOD)
    bol((0, -.05, .02), (.17, .03, .15), '#f2b98a', n=20)
    draaivorm((0, -.02, .13), [(0, 0), (.24, 0), (.24, .02), (.14, .03), (.12, .16), (.07, .20), (0, .19)], '#2f6a3c', 24)
    for s in (-1, 1):
        for i in range(5):
            bol((s * (.03 + .032 * i), -.095, -.075 + .010 * i * i / 2), (.034, .016, .030), '#5a3418', n=8)
            bol((s * .075 + .012 * (i - 2), -.082, .062 - .004 * (2 - abs(i - 2))), .006, '#2b1a16', n=6)
    draaivorm((0, -.06, -.30), [(0, 0), (.09, 0), (.19, .13), (.20, .18), (0, .18)], '#fbf7ee', 26)
    bol((0, -.07, -.125), (.185, .04, .035), '#e9b83c', n=18)
    letters('zzz', (.13, -.06, .33), .13, '#fbf7ee', font='AlegreyaSC-Bold.ttf', diep=.01)
    los(a, 480, 800, (0, -7, .1), (0, 0, 0), 9.6)


def feesthoedje(a):
    begin()
    draaivorm((0, 0, -.30), [(0, 0), (.28, 0), (.02, .72), (0, .72)], '#d9608a', 30)
    for z, r in ((-.30, .29), (-.05, .19), (.18, .105)):
        draaivorm((0, 0, z), [(r, 0), (r + .012, .03), (r - .015, .06)], GOUD, 30)
    for i in range(16):
        t = 6.283 * i / 16
        buis((0, 0, .42), (.12 * math.cos(t), .05 * math.sin(3 * t), .42 + .12 * math.sin(t)), .018, FEEST[i % 5], .004, n=5)
    los(a, 420, 560, (0, -7, .3), (0, 0, .06), 8.6)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('wat')
    p.add_argument('uit')
    p.add_argument('--deel', type=float, default=1.)
    p.add_argument('--samples', type=int, default=20)
    a = p.parse_args()
    globals()[a.wat](a)
