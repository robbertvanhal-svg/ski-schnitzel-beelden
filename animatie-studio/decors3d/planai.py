"""Decors van de Planai in Schladming, nagebouwd naar foto's van de echte plekken (de foto's zelf staan niet in de repo).

  python decors3d/planai.py <decor> <uit.jpg> [--deel .4]
decor: dalstation, schladminger, schafalm, iglo, willy, piste7, maerchenwiese, piste8, weitmoos, piste3, wieslech, piste1, kessler, zielhang, tenne, tenne_binnen
losse dingen (png): cabine (gondel met open raam), stoel (zesstoelslift), kasnockerl
zielhang en tenne zijn overdag getekend; maak.py maakt er met "nacht" avond van, de gele ramen en lampen blijven dan branden.
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from basis import *
from brandalm import dachstein, picknick, zadeldak

RAAM, PLEISTER, STEEN, ROOD, GROEN = '#ffd98a', '#efe9dc', '#9a938a', '#c8282c', '#2f7a45'


# ---------- omgeving ----------
def omgeving(bomen=(), helling=.10, bos=22, bos_y=(14, 32), bos_x=(-17, 17), top=(75, 170, 58, 4), zaad=8, vlakte=9, pad=None, extra=None, boomhoogte=(5.5, 9)):
    """Sneeuwveld, sparrenbos en de Dachstein op de achtergrond."""
    def grond(x, y):
        rust = 0 if abs(x) < vlakte and -5 < y < 8 else 1
        z = rust * (.10 * ruis(x, y, 1.1) + .22 * ruis(x, y, 3.4, 3)) + max(0, y - 6) * helling - max(0, -6 - y) * .05
        return z + (extra(x, y) if extra else 0)
    vlak(-34, 34, -26, 40, grond, n=230, pad=pad)
    rng = np.random.default_rng(zaad)
    for i, (x, y, h) in enumerate(bomen):
        spar(x, y, grond(x, y), h, i)
    for i in range(bos):
        x, y = bos_x[0] + (bos_x[1] - bos_x[0]) * rng.random(), bos_y[0] + (bos_y[1] - bos_y[0]) * rng.random()
        spar(x, y, grond(x, y) - .1, boomhoogte[0] + (boomhoogte[1] - boomhoogte[0]) * rng.random(), 30 + i)
    vlak(-100, 100, 38, 80, lambda x, y: 32 * helling + (y - 38) * .22 + 1.5 * ruis(x, y, 9), n=60)
    if top:
        dachstein(*top)
    return grond


def klaar(a, oog, doel, hoek=37, zonlicht=((.55, .62, -.56), 3.6), **kw):
    camera(oog, doel, hoek)
    zon(*zonlicht)
    schilder_af(a.uit, 1350, 2400, True, a.deel, a.samples, **kw)


# ---------- onderdelen ----------
def raam(x, y, z, b=.95, h=.95, kozijn=DONKER, kruis=(1, 1), luik=None, sneeuw=True, dik=.10):
    """Verlicht raam in een gevel op y; kruis = aantal roeden (staand, liggend)."""
    blok((x, y - .02, z), (b, .05, h), RAAM, gloei=1.2)
    for s in (-1, 1):
        blok((x + s * b / 2, y - .08, z), (dik, .14, h + dik), kozijn)
        blok((x, y - .08, z + s * h / 2), (b + dik, .14, dik), kozijn)
    for i in range(kruis[0]):
        blok((x - b / 2 + b * (i + 1) / (kruis[0] + 1), y - .06, z), (dik * .55, .08, h), kozijn)
    for i in range(kruis[1]):
        blok((x, y - .06, z - h / 2 + h * (i + 1) / (kruis[1] + 1)), (b, .08, dik * .55), kozijn)
    if luik:
        for s in (-1, 1):
            blok((x + s * (b * .75 + dik / 2), y - .07, z), (b * .46, .07, h + .05), luik)
    if sneeuw:
        blok((x, y - .16, z - h / 2 - .03), (b + .2, .16, .09), SNEEUW, rond=.035)


def planken(x0, x1, y, z0, boven, kl=('#a8682e', '#b87838', '#99602c'), breed=.3, dik=.09):
    """Staande planken van z0 tot boven(x)."""
    n = max(1, int(round((x1 - x0) / breed)))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        t = boven(x) if callable(boven) else boven
        if t - z0 > .05:
            blok((x, y, (z0 + t) / 2), ((x1 - x0) / n - .015, dik, t - z0), kl[i % len(kl)])


def huis(x, b, d, wand, nok, muur=PLEISTER, hout=('#a8682e', '#b87838', '#99602c'), y=0, over=.9, voor=1.2, hout_vanaf=None, dik=.55, rand=None, zaad=1):
    """Huis met de puntgevel naar de kijker: muur beneden, planken in de nok, dik besneeuwd zadeldak."""
    half = b / 2 + over
    rand = wand if rand is None else rand
    hv = wand if hout_vanaf is None else hout_vanaf
    blok((x, y + d / 2 + .06, wand / 2), (b, d, wand), muur)
    vlakje = lambda q: nok - .12 - (nok - rand) * abs(q - x) / half
    planken(x - b / 2, x + b / 2, y - .02, hv, vlakje, hout)
    blok((x, y - .06, hv), (b + .1, .14, .16), DONKER)
    zadeldak(x, y - voor, y + d + .5, half, nok, rand, dik=dik, zaad=zaad)


def langsdak(x0, x1, y0, y1, nok, rand, dik=.45, over=.5, kl=OUDHOUT):
    """Dak met de nok evenwijdig aan de voorgevel."""
    ym, L = (y0 + y1) / 2, x1 - x0 + 2 * over
    half = (y1 - y0) / 2 + over
    hoek = math.degrees(math.atan2(nok - rand, half))
    for s in (-1, 1):
        c = ((x0 + x1) / 2, ym + s * half / 2, (nok + rand) / 2)
        blok(c, (L, math.hypot(half, nok - rand), .14), kl, (-s * hoek, 0, 0))
        q = blok((c[0], c[1], c[2] + dik / 2 + .06), (L - .06, math.hypot(half, nok - rand) + .05, dik), SNEEUW, (-s * hoek, 0, 0), rond=dik * .42)
    blok(((x0 + x1) / 2, ym - half, rand - .04), (L, .10, .24), DONKER)


def hek(x0, x1, y, z, h=.95, kl=OUDHOUT, stap=.22, dicht=False, sneeuw=True):
    """Balustrade van een terras of balkon."""
    n = int((x1 - x0) / stap)
    for i in range(n + 1):
        blok((x0 + (x1 - x0) * i / n, y, z + h / 2), ((x1 - x0) / n * (.92 if dicht else .42), .05, h), kl)
    for q in (.12, h):
        blok(((x0 + x1) / 2, y - .03, z + q), (x1 - x0 + .1, .10, .10), DONKER)
    if sneeuw:
        blok(((x0 + x1) / 2, y - .03, z + h + .10), (x1 - x0, .16, .11), SNEEUW, rond=.05)


def terras(x0, x1, y0, y1, h, kl=LICHTHOUT, wand=OUDHOUT, rail=True):
    blok(((x0 + x1) / 2, (y0 + y1) / 2, h / 2), (x1 - x0, y1 - y0, h), wand)
    blok(((x0 + x1) / 2, (y0 + y1) / 2, h), (x1 - x0 + .12, y1 - y0 + .12, .09), kl)
    if rail:
        hek(x0, x1, y0, h)


def trap(x, y, h, b=1.3, n=4):
    for i in range(n):
        blok((x, y - .28 * (n - 1 - i), h * (i + .5) / n / 1), (b, .32, h * (i + 1) / n), LICHTHOUT if i % 2 else '#bf8a49')


def parasol(x, y, z, kl, h=2.5, r=1.25):
    buis((x, y, z), (x, y, z + h), .04, OUDHOUT, n=8)
    n = 8
    V = [(x, y, z + h + .42)] + [(x + r * math.cos(2 * math.pi * i / n + .4), y + r * math.sin(2 * math.pi * i / n + .4), z + h - .12) for i in range(n)]
    mesh(V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], kl if isinstance(kl, (tuple, list)) else [kl], [i % (len(kl) if isinstance(kl, (tuple, list)) else 1) for i in range(n)])
    bol((x, y, z + h + .40), (.5, .5, .13), SNEEUW, n=12)


def skis(x, y, z, n=4, zaad=0):
    """Ski's tegen een hek."""
    kl = ['#d23b34', '#2f6fb3', '#f0b62e', '#3f8f52', '#ece7dc', '#e2762e']
    for i in range(n):
        xx = x + i * .36
        for k in (0, .11):
            blok((xx + k, y, z + .85), (.085, .03, 1.7), kl[(i + zaad) % 6], (-9, 0, (i % 3 - 1) * 1.5))
            blok((xx + k, y - .02, z + .75), (.10, .06, .24), '#2b2b31', (-9, 0, 0))


def tafel(x, y, z, draai=0):
    picknick(x, y, z, 2.0, draai)


def naambord(t, c, b, h, hoogte, kl='#3a1a0c', plank='#f3d9a4', lijst='#6d3f1d', font='AlegreyaSC-Bold.ttf'):
    """Houten naambord; te lange namen worden smaller gezet. Geen gotische letters: daarin lijkt een T op een C en een A op een R."""
    blok(c, (b, .10, h), lijst, rond=.03)
    blok((c[0], c[1] - .06, c[2]), (b - .16, .04, h - .14), plank)
    o = letters(t, (c[0], c[1] - .11, c[2] + .04 * h), hoogte, kl, font=font, diep=.02)
    bpy.context.view_layer.update()
    o.scale[0] = min(1, (b - .45) / o.dimensions[0])


def vlaggenmast(x, y, z, h, banen, b=.9, hang=3.2):
    """Mast met een hangend doek; banen = kleuren naast elkaar."""
    buis((x, y, z - .2), (x, y, z + h), .055, '#c9ccd2', n=10)
    n, m = 6, 16
    q = b / len(banen)
    for k, kl in enumerate(banen):
        V = [(x + .08 + (k + i / n) * q, y - .04 + .08 * math.sin(i / n * 2 + k * 2 + j * .5), z + h - .1 - hang * j / m) for j in range(m + 1) for i in range(n + 1)]
        F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
        mesh(V, F, kl, glad=True)


def rwr(x, y0, half, nok, rand, dik=.10, z=.02):
    """Rood-wit-rode dakrand."""
    hoek = math.degrees(math.atan2(nok - rand, half))
    L = math.hypot(half, nok - rand) + .1
    for s in (-1, 1):
        for k, kl in enumerate((ROOD, '#fbf7f0', ROOD)):
            blok((x + s * half / 2, y0 - .06, (nok + rand) / 2 + z - .11 * (k - 1) - .02), (L, dik, .112), kl, (0, s * hoek, 0))


def schoorsteen(x, y, z, h=1.6, kl='#e8e0d2'):
    blok((x, y, z), (.7, .7, h), kl)
    blok((x, y, z + h / 2 + .06), (.9, .9, .12), '#7d6a60')
    blok((x, y, z + h / 2 + .22), (.84, .84, .24), SNEEUW, rond=.1)


def pistepaal(x, y, z, nr, h=2.3):
    """Rond pistebord met nummer op een paal. Neutraal donkerblauw en wit: geen uitspraak over de zwaarte."""
    buis((x, y, z - .3), (x, y, z + h), .05, '#d8d2c4', n=10)
    buis((x, y - .02, z + h + .30), (x, y - .07, z + h + .30), .46, '#f7f3ea', n=30)
    buis((x, y - .06, z + h + .30), (x, y - .09, z + h + .30), .40, '#26364f', n=30)
    letters(str(nr), (x, y - .11, z + h + .28), .62, '#fbf7f0', font='AlfaSlabOne-Regular.ttf', diep=.01)
    bol((x, y, z + h + .76), (.30, .14, .09), SNEEUW, n=12)


# ---------- decors ----------
def dalstation(a):
    """Planet Planai: lang, gebogen gebouw met grote glasgevel, metalen welfdak en zwart-gele gondels."""
    begin()
    g = omgeving(bomen=[(-9.5, 9, 7), (-11, 6, 6)], helling=.16, bos=46, bos_y=(20, 38), bos_x=(-24, 24), top=(78, 175, 46, 4), vlakte=16,
                 pad=lambda x, y: math.exp(-((x - 5.5 - .22 * (y - 14)) / 3.2) ** 2) * (y > 12))
    n = 26
    def boog(u):                                                                                  # gebogen gevellijn
        return -8.5 + 17 * u, 1.9 * (2 * u - 1) ** 2 + 1.0
    for i in range(n):
        (x0, y0), (x1, y1) = boog(i / n), boog((i + 1) / n)
        xm, ym, r = (x0 + x1) / 2, (y0 + y1) / 2, math.degrees(math.atan2(y1 - y0, x1 - x0))
        b = math.hypot(x1 - x0, y1 - y0)
        blok((xm, ym + .05, .35), (b + .03, .4, .7), '#a7a9ad', (0, 0, r))
        for k in range(3):
            blok((xm, ym, 1.32 + 1.18 * k), (b - .06, .06, 1.12), ('#7fb8ad', '#8cc3b4', '#74aca6')[(i + k) % 3], (0, 0, r))
            blok((xm, ym - .05, .74 + 1.18 * k), (b + .02, .08, .07), '#40505c', (0, 0, r))
        blok((x0, y0 - .06, 2.5), (.08, .12, 3.7), '#40505c', (0, 0, r))
        blok((xm, ym + 2.2, 2.4), (b + .2, 4.3, 4.7), '#6d7f86', (0, 0, r))
        blok((xm, ym - .02, 4.5), (b + .04, .14, .75), '#8fa3b4', (0, 0, r))
        for j in range(7):                                                                        # welfdak van metalen platen
            q0, q1 = j / 7, (j + 1) / 7
            f = lambda q: (-.9 + 6.5 * q, 4.45 + 1.35 * math.sin(math.pi * min(1, .12 + q * .62)))
            (a0, h0), (a1, h1) = f(q0), f(q1)
            V = [(x0, y0 + a0, h0), (x1, y1 + a0, h0), (x1, y1 + a1, h1), (x0, y0 + a1, h1)]
            mesh(V + [(p[0], p[1], p[2] + .10) for p in V], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4)], ['#8fa3b4', '#9fb2c1'][i % 2])
            if j > 1:
                mesh([(p[0], p[1], p[2] + .30) for p in V] + [(p[0], p[1], p[2] + .08) for p in V], [(0, 1, 2, 3), (0, 1, 5, 4)], SNEEUW)
    blok((-1.8, .62, 3.55), (5.2, .16, 1.15), '#2b2b31', rond=.05)
    letters('PLANAI', (-1.8, .48, 3.52), 1.22, '#f7c81e', font='AlfaSlabOne-Regular.ttf', diep=.04)
    blok((3.6, .80, 1.25), (2.4, .1, 2.1), RAAM, gloei=1.1)                                         # ingang
    for dx in (-1.2, -.4, .4, 1.2):
        blok((3.6 + dx, .70, 1.25), (.08, .12, 2.2), '#40505c')
    blok((3.6, .3, 2.42), (3.2, 1.3, .14), '#40505c')
    blok((3.6, .3, 2.58), (3.1, 1.25, .18), SNEEUW, rond=.07)
    # kabelbaan boven het gebouw naar de berg
    def kabel(u):
        return 2.6 + 6.5 * u, 5 + 27 * u, 9.6 + 8 * u
    for dx in (-.7, .7):
        p, q = kabel(0), kabel(1)
        buis((p[0] + dx, p[1], p[2]), (q[0] + dx, q[1], q[2]), .035, '#2b2b31', n=6)
    for u, dx in ((.10, -.7), (.36, .7), (.62, -.7)):
        x, y, z = kabel(u)
        gondel(x + dx, y, z, 1.25)
    for u in (.24, .8):
        x, y, z = kabel(u)
        buis((x, y, g(x, y) - .2), (x, y, z), .16, '#8d959c', .11, n=10)
        blok((x, y, z + .05), (1.9, .2, .16), '#8d959c')
    skis(6.0, .4, 0, 5)
    for x in (-7.2, -6.0, -4.8):
        blok((x, -.6, .5), (.06, .06, 1.0), '#40505c')
    klaar(a, (-.6, -22, 3.0), (.4, 0, 5.2), 37)


def gondel(x, y, z, s=1.):
    """Zwarte cabine met gele zwaai, hangend onder de kabel op hoogte z."""
    buis((x, y, z), (x, y, z - .75 * s), .05 * s, '#3a3a40', n=8)
    blok((x, y, z - 1.75 * s), (1.75 * s, 1.5 * s, 1.95 * s), '#26262c', rond=.26 * s)
    blok((x, y - .72 * s, z - 1.52 * s), (1.35 * s, .12 * s, .95 * s), '#a9cbd6', rond=.05 * s)
    blok((x, y - .76 * s, z - 2.32 * s), (1.6 * s, .08 * s, .30 * s), '#f7c81e', (0, 9, 0))
    blok((x, y, z - .80 * s), (1.5 * s, 1.3 * s, .16 * s), SNEEUW, rond=.06 * s)


def schladminger(a):
    """Schladminger Hütte: groot, licht mintgroen gestuukt huis met houten gevels, dakkapellen en ronde ingangshoek; bergstation ernaast."""
    begin()
    omgeving(helling=.06, bos=7, bos_y=(16, 30), bos_x=(5, 20), top=(75, 175, 50, 4), vlakte=14)
    mint, h2 = '#bfdccb', ('#8a5a30', '#96643a', '#7d5029')
    blok((-.3, 3.2, 1.9), (11.6, 6, 3.8), mint)                                                    # hoofdgebouw
    langsdak(-6.1, 5.5, .2, 6.2, 6.2, 3.75, dik=.6)
    for x in (-4.4, -1.6, 1.2):                                                                    # drie houten dakkapellen
        planken(x - .85, x + .85, -.02, 3.75, lambda q: 5.63 - 1.0 * abs(q - x), h2, .24)
        zadeldak(x, -.37, 2.9, 1.2, 5.75, 4.55, dik=.34)
        raam(x, -.12, 4.35, .8, .8)
    for x in (-5.0, -3.4, -1.8):
        raam(x, .16, 2.75, .85, .95)
        raam(x, .16, 1.05, .85, 1.0)
    for x in (-.1,):
        raam(x, .16, 2.75, .85, .95)
    # achthoekige ingangshoek met houten luifel
    draaivorm((3.6, .3, 0), [(2.1, 0), (2.1, 3.9)], mint, 8)
    draaivorm((3.6, .3, 3.75), [(2.6, 0), (2.62, .14), (.05, 1.9)], OUDHOUT, 8)
    draaivorm((3.6, .3, 3.98), [(2.66, 0), (2.5, .36), (.4, 1.95), (0, 2.05)], SNEEUW, 16)
    for x in (2.75, 4.45):
        raam(x, -1.72, 2.8, .7, .9)
    blok((3.6, -1.78, 1.15), (1.15, .12, 2.1), '#7a4a22')
    blok((3.6, -1.86, 1.45), (.6, .06, .9), RAAM, gloei=1.1)
    for x in (2.4, 4.8):
        blok((x, -2.9, 1.25), (.18, .18, 2.5), LICHTHOUT)
    blok((3.6, -2.4, 2.52), (3.2, 1.5, .14), OUDHOUT, (8, 0, 0))
    blok((3.6, -2.4, 2.74), (3.2, 1.5, .32), SNEEUW, (8, 0, 0), rond=.13)
    naambord('Schladminger Hütte', (-1.7, -.62, 3.5), 6.8, .98, 1.0)
    # bergstation: bruine houten toren met antenne
    blok((8.4, 5, 3.2), (3.2, 4, 6.4), '#6b4123')
    planken(6.8, 10.0, 2.92, 0, 6.4, ('#80512a', '#6f4523', '#744826'), .32)
    blok((8.4, 5, 6.7), (3.7, 4.5, .55), SNEEUW, rond=.2)
    raam(7.75, 2.8, 4.9, .8, .8)
    buis((8.8, 5, 6.7), (8.8, 5, 10.2), .07, '#c9ccd2', .03)
    for z in (8.4, 9.2):
        blok((8.8, 5, z), (1.1, .05, .05), '#c9ccd2')
    for x, y, k in ((-4.6, -2.9, ROOD), (-.6, -3.3, ROOD)):
        parasol(x, y + .9, 0, k, h=1.9, r=1.1)
        tafel(x, y, 0, 4)
    skis(5.7, -2.2, 0, 4)
    klaar(a, (-.6, -21.5, 3.2), (.3, 0, 4.6), 37)


def schafalm(a):
    """Schafalm: oud donker hout, brede nok met groot boograam, rood-wit-rode dakrand, stenen terras, groene parasols en schapen."""
    begin()
    omgeving(bomen=[(-8.6, 6, 8), (8.8, 7, 8.5)], bos=16, bos_x=(-20, 20))
    oud = ('#6f4727', '#7b502e', '#644022')
    huis(0, 8.6, 7, 2.7, 5.9, muur='#6a4325', hout=oud, over=1.2, voor=1.6, dik=.6, rand=2.9, hout_vanaf=.6)
    rwr(0, -1.72, 5.5, 5.9, 2.9, z=-.16)
    # boograam in de nok
    n = 18
    P = [(-1.45, 2.75), (1.45, 2.75)] + [(1.45 * math.cos(math.pi * i / n), 3.45 + 1.15 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    mesh([(x, -.12, z) for x, z in P], [tuple(range(len(P)))], RAAM, gloei=1.2)
    for i in range(n):
        q = P[2 + i], P[3 + i]
        buis((q[0][0], -.16, q[0][1]), (q[1][0], -.16, q[1][1]), .08, DONKER, n=8)
    for x in (-1.45, -.5, .5, 1.45):
        blok((x, -.17, 3.1 if abs(x) > 1 else 3.6), (.10, .10, .8 if abs(x) > 1 else 1.8), DONKER)
    blok((0, -.17, 3.42), (2.9, .10, .09), DONKER)
    blok((0, -.17, 2.75), (3.1, .12, .12), DONKER)
    for x in (-3.2, 3.2, -1.9):
        raam(x, -.08, 1.85, .95, .95)
    blok((1.0, -.12, 1.6), (1.2, .1, 2.0), '#8a5a30')
    blok((1.0, -.19, 1.85), (.7, .05, .8), RAAM, gloei=1.1)
    naambord('Schafalm', (0, -1.82, 2.62), 3.3, .95, 1.0)
    for x in (-1.3, 1.3):
        buis((x, -1.75, 3.0), (x, -1.75, 4.4), .025, DONKER, n=6)
    # terras: muur van natuursteen met houten hek
    rng = np.random.default_rng(3)
    blok((0, -2.6, .3), (11.6, 4.4, .6), '#8b847b')
    for i in range(27):
        for k in range(2):
            blok((-5.65 + .43 * i + .2 * k, -4.83, .16 + .29 * k), (.40, .08, .26), ('#a39b90', '#8d867c', '#b3aa9d')[int(rng.integers(3))], rond=.05)
    hek(-5.7, -1.0, -4.75, .6)
    hek(1.0, 5.7, -4.75, .6)
    trap(0, -4.9, .6, 1.8, 3)
    for x in (-3.7, 3.7):
        parasol(x, -3.0, .6, GROEN)
        tafel(x, -3.4, .6)
    skis(2.2, -5.05, 0, 5)
    for x, y, s in ((-4.6, -6.3, 1), (-3.2, -6.9, -1)):
        schaap(x, y, 0, s)
    klaar(a, (0, -21, 3.2), (.0, 0, 4.1), 36)


def schaap(x, y, z, kant=1, s=1.):
    """Schapenfiguur, zoals ze bij de hut staan."""
    rng = np.random.default_rng(int(abs(x * 10)))
    for i in range(16):
        a, b = rng.random() * 6.28, rng.random() * 3.14
        bol((x + .42 * s * math.sin(b) * math.cos(a), y + .24 * s * math.sin(b) * math.sin(a), z + .72 * s + .25 * s * math.cos(b)), .21 * s, '#f1e9d8', n=10)
    for dx in (-.28, .28):
        for dy in (-.13, .13):
            buis((x + dx * s, y + dy * s, z), (x + dx * s, y + dy * s, z + .5 * s), .05 * s, '#3b2b24', n=8)
    hx = x + kant * .62 * s
    bol((hx, y - .06, z + .95 * s), (.18 * s, .15 * s, .22 * s), '#3b2b24', n=12)
    bol((hx - .02 * kant, y - .02, z + 1.13 * s), (.17 * s, .15 * s, .11 * s), '#f1e9d8', n=10)
    for d in (-1, 1):
        bol((hx + d * .19 * s, y - .02, z + 1.02 * s), (.11 * s, .04 * s, .05 * s), '#3b2b24', n=8)
        bol((hx + d * .07 * s, y - .20 * s, z + 1.0 * s), .032 * s, '#fbf7f0', n=8)


def iglo(a):
    """1966: de iglo met sneeuwbar van Onkel Willy."""
    begin()
    omgeving(bomen=[(-7.5, 7, 7), (7.8, 5, 8), (6.4, 9, 7)], bos=16, bos_x=(-20, 20))
    R, y0 = 3.3, 2.5
    for j in range(8):                                                                             # rijen sneeuwblokken
        p0, p1 = math.pi / 2 * j / 8, math.pi / 2 * (j + 1) / 8
        n = max(5, int(20 * math.cos((p0 + p1) / 2)))
        for i in range(n):
            t0, t1 = 2 * math.pi * (i + .5 * (j % 2)) / n + .022, 2 * math.pi * (i + 1 + .5 * (j % 2)) / n - .022
            V = [((R + d) * math.cos(p) * math.cos(t), y0 + (R + d) * math.cos(p) * math.sin(t), (R + d) * math.sin(p) * 1.02) for d in (0, .16) for p, t in ((p0 + .012, t0), (p0 + .012, t1), (p1 - .012, t1), (p1 - .012, t0))]
            mesh(V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ('#eef2f9', '#e2e9f5', '#f5f7fb')[(i + j) % 3])
    bol((0, y0, 0), (R, R, R * 1.02), '#cfd9ec', n=40)
    for k in range(4):                                                                             # ingangstunnel
        y = y0 - R - .1 - .42 * k
        for i in range(9):
            t0, t1 = math.pi * i / 9 + .02, math.pi * (i + 1) / 9 - .02
            V = [(r * math.cos(t), yy, r * 1.15 * math.sin(t)) for yy in (y, y + .38) for r, t in ((.92, t0), (1.28, t0), (1.28, t1), (.92, t1))]
            mesh(V, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ('#eef2f9', '#dfe7f4')[(i + k) % 2])
    mesh([(.95 * math.cos(math.pi * i / 16), y0 - R - .2, 1.1 * math.sin(math.pi * i / 16)) for i in range(17)], [tuple(range(17))], '#ffd98a', gloei=1.1)
    # sneeuwbar links met plank, flessen en glazen
    for i in range(7):
        for k in range(3):
            blok((-5.6 + .56 * i + .28 * (k % 2), -3.0, .19 + .36 * k), (.53, .7, .34), ('#eef2f9', '#e0e8f4', '#f6f8fc')[(i + k) % 3], rond=.05)
    blok((-3.75, -3.0, 1.14), (4.5, .95, .10), LICHTHOUT, rond=.02)
    for i, k in enumerate(('#2f6b3f', '#8a4a1f', '#c9983e', '#2f6b3f', '#a8332e')):
        x = -5.3 + .32 * i
        draaivorm((x, -2.9, 1.19), [(0, 0), (.09, 0), (.09, .32), (.03, .42), (.03, .56), (0, .56)], k, 14)
    for i in range(4):
        draaivorm((-3.3 + .36 * i, -3.1, 1.19), [(0, 0), (.09, 0), (.10, .24), (.0, .24)], '#e9b23c', 14)
        bol((-3.3 + .36 * i, -3.1, 1.45), (.11, .11, .06), '#fbf7f0', n=10)
    naambord('1966', (3.9, -2.2, 1.55), 1.7, .85, .85)
    buis((3.9, -2.1, 0), (3.9, -2.1, 1.3), .07, OUDHOUT)
    skis(2.0, -1.8, .15, 3, 3)
    klaar(a, (0, -18, 3.0), (.1, 0, 3.6), 37)


def willy(a):
    """Onkel Willy's Hütte: wit pleisterwerk met donkere balken, breed flauw dak met klokkentorentje, hoge banier en groot terras."""
    begin()
    omgeving(bomen=[(9.4, 9, 7)], bos=10, bos_x=(-20, 20), vlakte=13)
    huis(-.6, 9.8, 8, 3.3, 5.6, muur='#f4efe4', hout=('#5f3b20', '#6a4426', '#55341b'), over=1.4, voor=1.6, dik=.6, rand=3.1, hout_vanaf=3.55)
    for x in (-5.4, -3.0, -.6, 1.8, 4.2):                                                            # vakwerk
        blok((x, -.10, 1.9), (.22, .16, 3.3), DONKER)
    for z in (.75, 2.35, 3.5):
        blok((-.6, -.09, z), (9.9, .14, .20), DONKER)
    for x in (-4.2, -1.8, .6, 3.0):
        raam(x, -.10, 1.55, 1.25, 1.15, luik=None)
    for x in (-1.9, -.6, .7):
        raam(x, -.12, 4.2, .85, .72)
    naambord("Onkel Willy's Hütte", (-.6, -.30, 2.92), 6.4, 1.0, .96, kl='#3a1a0c', plank='#fbf4e2')
    blok((-.6, 2.4, 6.35), (1.0, 1.0, 1.1), '#5f3b20')                                               # klokkentorentje
    blok((-.6, 1.88, 6.45), (.5, .05, .7), '#2b1a12')
    draaivorm((-.6, 1.80, 6.32), [(0, .26), (.08, .24), (.10, .1), (.16, 0)], '#d8a93f', 16)
    draaivorm((-.6, 2.4, 6.9), [(1.0, 0), (1.0, .08), (0, .95)], SNEEUW, 4)
    blok((5.95, -2.0, 3.6), (1.05, .07, 4.6), '#23232a')                                             # hoge donkere banier OWH
    buis((5.38, -2.0, 0), (5.38, -2.0, 6.2), .06, '#c9ccd2')
    for i, l in enumerate('OWH'):
        letters(l, (5.95, -2.08, 5.1 - 1.15 * i), 1.0, '#f3d9a4', font='AlfaSlabOne-Regular.ttf')
    terras(-6.6, 4.7, -4.4, -.2, .55, rail=False)
    hek(-6.6, -1.7, -4.4, .55)
    hek(.3, 4.7, -4.4, .55)
    trap(-.7, -4.55, .55, 1.8, 3)
    for x in (-4.6, 2.6):
        parasol(x * 1.12, -2.3, .55, ('#c8282c', '#fbf7f0'), h=1.8, r=1.0)
        tafel(x, -2.9, .55)
    # houten wagenwiel met gewei boven de trap
    skis(1.0, -4.75, 0, 5, 1)
    klaar(a, (-.2, -21.5, 3.2), (.1, 0, 4.3), 37)


def afdaling(nr, breed, bos, zaad, steil, versier):
    """Piste gezien van beneden naar boven, met pistebord en paaltjes."""
    lijn = lambda y: 2.2 * math.sin(y * .10 + zaad) * min(1, max(0, y + 8) / 12)

    def grond(x, y):
        d = abs(x - lijn(y)) / breed
        p = 1 / (1 + d ** 8)
        return (1 - p) * (.45 + .10 * ruis(x, y, 1.2) + .35 * ruis(x, y, 4, 2)) + max(0, y + 2) * steil + .015 * p * math.sin(x * 14)
    vlak(-30, 30, -20, 62, grond, n=250, pad=lambda x, y: .55 / (1 + (abs(x - lijn(y)) / breed) ** 8) * (.6 + .4 * math.sin(x * 14)))
    rng = np.random.default_rng(zaad)
    for i in range(bos):
        y = 1 + 56 * (i / bos) ** 1.1
        for s in (-1, 1):
            x = lijn(y) + s * (breed + 1.6 + 8 * rng.random() ** 1.3)
            spar(x, y, grond(x, y) - .1, 5.5 + 4.5 * rng.random(), 2 * i + (s > 0))
    for y in range(0, 50, 7):                                                                      # paaltjes langs de rand
        for s, k in ((-1, '#d8431f'), (1, '#d8431f')):
            x = lijn(y) + s * (breed + .35)
            buis((x, y, grond(x, y) - .2), (x, y, grond(x, y) + 1.5), .05, k, n=8)
            buis((x, y, grond(x, y) + 1.15), (x, y, grond(x, y) + 1.4), .056, '#fbf7f0', n=8)
    versier(grond, lijn)
    dachstein(95, 210, 74 if steil < .2 else 80, 8)


def piste7(a):
    """Piste 7, de Märchenwieseabfahrt: breed en zacht golvend tussen hoge sparren."""
    begin()

    def v(g, l):
        pistepaal(3.35, -1.5, g(3.35, -1.5), 7)
    afdaling(7, 4.6, 40, 4, .13, v)
    klaar(a, (0, -17, 3.6), (0, 0, 4.4), 38)


def piste1(a):
    """Piste 1, de WM Herrenstrecke: steile wedstrijdpiste met vangnetten en blauwe lijnen."""
    begin()

    def v(g, l):
        pistepaal(-3.5, -1.5, g(-3.5, -1.5), 1)
        for s in (-1, 1):                                                                            # rode vangnetten
            for y in np.arange(2, 44, 2.2):
                x0, x1 = l(y) + s * 4.75, l(y + 2.2) + s * 4.75
                z0, z1 = g(x0, y), g(x1, y + 2.2)
                buis((x0, y, z0 - .2), (x0, y, z0 + 2.1), .05, '#f0c22c', n=8)
                for h0, h1, k in ((.15, .75, '#d2382f'), (.75, 1.35, '#e04a3c'), (1.35, 1.95, '#d2382f')):
                    mesh([(x0, y, z0 + h0), (x1, y + 2.2, z1 + h0), (x1, y + 2.2, z1 + h1), (x0, y, z0 + h1)], [(0, 1, 2, 3)], k)
        for k, y in enumerate((5, 12, 19, 26, 34)):                                                  # poortjes
            x = l(y) + (1.9 if k % 2 else -1.9)
            z, kl = g(x, y), (ROOD, '#2f6fb3')[k % 2]
            for d in (0, 1.0):
                buis((x + d, y, z - .2), (x + d, y, z + 1.9), .045, kl, n=8)
            blok((x + .5, y, z + 1.25), (.95, .04, .85), kl)
    afdaling(1, 4.4, 34, 2, .27, v)
    klaar(a, (0, -17, 3.6), (0, 0, 5.4), 38)


def maerchenwiese(a):
    """Märchenwiesenhütte: licht oranje hout op witte muur, breed sneeuwdak, houten terras, sparrenbos erachter en vrolijke figuren van het kinderland."""
    begin()
    omgeving(helling=.14, bos=60, bos_x=(-19, 19), bos_y=(10, 28), top=(75, 170, 60, 4), boomhoogte=(7, 11))
    licht = ('#d18a45', '#dc9850', '#c67e3b')
    huis(0, 9.2, 7, 2.6, 5.2, muur='#f4efe4', hout=licht, over=1.3, voor=1.7, dik=.7, rand=2.75, hout_vanaf=2.0)
    for x in (-3.3, -1.1, 1.1, 3.3):
        raam(x, -.08, 1.35, 1.1, 1.05, kozijn='#8a5426')
    for x in (-1.2, 1.2):
        raam(x, -.12, 3.45, 1.0, .95, kozijn='#8a5426')
    for x in (-3.6, -2.35, -1.2, 0, 1.2, 2.35, 3.6):                                                  # balkon
        blok((x, -.75, 2.45), (.10, 1.3, .12), OUDHOUT)
    hek(-3.7, 3.7, -1.3, 2.5, h=.75, kl='#c67e3b', dicht=True)
    terras(-5.9, 5.9, -4.6, -.2, .6, kl='#dfa862', wand='#c67e3b', rail=False)
    hek(-5.9, -1.1, -4.6, .6, kl='#d18a45', dicht=True, stap=.3)
    hek(1.1, 5.9, -4.6, .6, kl='#d18a45', dicht=True, stap=.3)
    naambord('Märchenwiesenhütte', (0, -1.45, 2.92), 6.0, .92, .92)
    trap(0, -4.75, .6, 1.8, 3)
    for x in (-3.4, 3.4):
        parasol(x * 1.35, -2.4, .6, ('#f0b62e', '#fbf7f0'), h=2.0, r=1.0)
    # kinderland: een paddenstoel, een houten beer met vlag en een regenboogpoort
    for x, y, s in ((-5.2, -6.6, 1.), (-4.2, -7.3, .62)):
        draaivorm((x, y, 0), [(.26 * s, 0), (.20 * s, .7 * s), (.18 * s, .95 * s)], '#fbf4e2', 18)
        draaivorm((x, y, .85 * s), [(.0, 0), (.72 * s, .02), (.66 * s, .30 * s), (.36 * s, .56 * s), (0, .64 * s)], '#d2302c', 24)
        for t, r, h in ((-1.6, .55, .38), (-2.3, .60, .26), (-.9, .58, .30), (-1.4, .30, .57)):
            bol((x + r * s * math.cos(t), y + r * s * math.sin(t), (.85 + h) * s), .085 * s, '#fbf7f0', n=10)
    for k, kl in enumerate(('#d2302c', '#f0b62e', '#3f8f52', '#2f6fb3')):
        r, n = 1.55 - .17 * k, 14
        for i in range(n):
            t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
            buis((4.4 + r * math.cos(t0), -6.6, r * 1.15 * math.sin(t0)), (4.4 + r * math.cos(t1), -6.6, r * 1.15 * math.sin(t1)), .088, kl, n=8)
    klaar(a, (0, -20.5, 3.2), (0, 0, 4.0), 37)


def weitmoos(a):
    """Weitmoosalm: fris licht hout, verspringende puntgevels op natuursteen, lang terras en glazen wintertuin."""
    begin()
    omgeving(bomen=[(-9, 8, 8)], helling=.14, bos=34, bos_x=(-19, 19), bos_y=(13, 32), vlakte=13)
    fris = ('#dba560', '#e5b26e', '#d09a55')
    huis(3.4, 5.4, 7, 3.0, 5.4, muur='#d9a25c', hout=fris, y=2.2, over=.9, voor=1.1, dik=.5, rand=2.9, hout_vanaf=.8, zaad=3)
    huis(-1.2, 6.0, 7, 3.6, 6.5, muur='#d9a25c', hout=fris, y=.8, over=1., voor=1.2, dik=.55, rand=3.5, hout_vanaf=.8, zaad=4)
    for x in (-2.7, -1.2, .3):
        raam(x, .74, 2.05, 1.2, 1.7, kozijn='#7a4a22', kruis=(1, 0))
    raam(-1.2, .72, 4.5, 2.2, 1.2, kozijn='#7a4a22', kruis=(2, 0))
    for x in (2.6, 4.4):
        raam(x, 2.12, 2.0, 1.15, 1.5, kozijn='#7a4a22', kruis=(1, 0))
    raam(3.4, 2.10, 3.95, 1.4, .8, kozijn='#7a4a22')
    # wintertuin links
    blok((-5.9, 1.4, .42), (3.6, 3.2, .84), '#a59c90')
    blok((-5.9, -.14, 1.75), (3.4, .05, 1.8), '#ffe2a0', gloei=.95)
    for i in range(6):
        blok((-7.6 + .68 * i, -.2, 1.75), (.10, .12, 1.95), '#7a4a22')
    for z in (.85, 2.05, 2.68):
        blok((-5.9, -.2, z), (3.6, .12, .10), '#7a4a22')
    blok((-5.9, 1.3, 3.02), (3.9, 3.5, .12), OUDHOUT, (10, 0, 0))
    blok((-5.9, 1.3, 3.22), (3.9, 3.5, .34), SNEEUW, (10, 0, 0), rond=.14)
    rng = np.random.default_rng(4)
    for i in range(16):                                                                             # stenen plint
        for k in range(2):
            blok((-4.0 + .62 * i + .2 * k, .62 if i < 9 else 2.0, .2 + .38 * k), (.58, .12, .35), ('#a39b90', '#8d867c', '#b8afa2')[int(rng.integers(3))], rond=.05)
    terras(-7.6, 6.4, -3.6, -.5, .5, kl='#e2b06c', wand='#c98f4b', rail=False)
    hek(-7.6, -2.2, -3.6, .5, kl='#dba560')
    hek(-.2, 6.4, -3.6, .5, kl='#dba560')
    trap(-1.2, -3.75, .5, 1.8, 3)
    naambord('Weitmoosalm', (-1.2, -.42, 3.52), 4.4, .98, .98, plank='#fbf0d4')
    for x in (-4.6, 2.2, 4.9):
        tafel(x, -2.1, .5)
    skis(1.0, -3.95, 0, 5, 2)
    klaar(a, (-.6, -21, 3.2), (-.4, 0, 4.4), 37)


def wieslech(a):
    """Wieslechalm: licht oranje hout, glazen puntgevel, achthoekig torentje met weerhaan en houten terrashek."""
    begin()
    omgeving(bomen=[(-8.8, 7, 8), (-10, 10, 9)], bos=18, bos_x=(-20, 20), vlakte=12)
    licht = ('#cd843e', '#d8934a', '#c17a36')
    huis(-1.4, 7.6, 7, 2.9, 5.8, muur='#c98040', hout=licht, over=1.1, voor=1.5, dik=.75, rand=2.9, hout_vanaf=.4)
    # glazen punt
    for k in range(6):
        x0, x1 = -4.1 + .9 * k, -4.1 + .9 * (k + 1)
        t = lambda x: 5.8 - .55 - (5.8 - 2.9) * abs(x + 1.4) / 4.9
        mesh([(x0 + .05, -.12, 2.95), (x1 - .05, -.12, 2.95), (x1 - .05, -.12, t(x1 - .05)), (x0 + .05, -.12, t(x0 + .05))], [(0, 1, 2, 3)], RAAM, gloei=1.2)
        blok((x1, -.16, (2.9 + t(x1)) / 2), (.12, .12, t(x1) - 2.9), '#8a5426')
    blok((-1.4, -.17, 2.9), (7.4, .14, .16), '#8a5426')
    for x in (-4.0, -2.6):
        raam(x, -.08, 1.65, 1.05, 1.2, kozijn='#8a5426')
    raam(1.35, -.08, 1.65, 1.05, 1.2, kozijn='#8a5426')
    blok((-.6, -.12, 1.4), (1.25, .1, 2.2), '#7a4a22')
    blok((-.6, -.19, 1.75), (.7, .05, .8), RAAM, gloei=1.1)
    # achthoekig torentje rechts
    draaivorm((4.3, 1.0, 0), [(1.75, 0), (1.75, 4.1)], '#d08a45', 8)
    for t in range(8):
        r = math.pi / 4 * t
        buis((4.3 + 1.76 * math.cos(r), 1.0 + 1.76 * math.sin(r), 0), (4.3 + 1.76 * math.cos(r), 1.0 + 1.76 * math.sin(r), 4.1), .09, '#8a5426', n=8)
    for z in (1.6, 3.2):
        raam(4.3, -.66, z, .9, 1.0, kozijn='#8a5426')
    draaivorm((4.3, 1.0, 4.0), [(2.25, 0), (2.28, .14), (.05, 2.6)], OUDHOUT, 8)
    draaivorm((4.3, 1.0, 4.18), [(2.32, 0), (2.18, .34), (.22, 2.75), (0, 2.85)], SNEEUW, 8)
    buis((4.3, 1.0, 6.8), (4.3, 1.0, 8.3), .04, '#3a3a40')                                          # weerhaan
    haan = [(-.62, .30), (-.72, .72), (-.46, .52), (-.28, .30), (.12, .30), (.22, .62), (.20, .80), (.30, .92), (.42, .82), (.58, .74), (.42, .66), (.38, .30), (.22, .04), (-.22, .0)]
    mesh([(4.3 + x * .95, .96, 8.0 + z * .95) for x, z in haan], [tuple(range(len(haan)))[::-1]], '#c79a2e')
    terras(-6.4, 6.4, -4.0, -.7, .5, kl='#dfa862', wand='#b8743a', rail=False)
    hek(-6.4, -1.6, -4.0, .5, kl='#cd843e', dicht=True, stap=.28)
    hek(.4, 6.4, -4.0, .5, kl='#cd843e', dicht=True, stap=.28)
    trap(-.6, -4.15, .5, 1.8, 3)
    naambord('Wieslechalm', (-1.4, -1.62, 2.66), 4.3, .98, .98)
    for x in (-4.4, 3.0):
        tafel(x, -2.3, .5)
    skis(-5.9, -4.3, 0, 4, 1)
    schoorsteen(-3.6, 3.5, 5.6)
    klaar(a, (-.3, -21, 3.2), (.0, 0, 4.5), 37)


def kessler(a):
    """Kessler Alm: lang, laag en modern; roodachtig hout, een brede glasgevel en een plat dak, pal aan de piste."""
    begin()
    omgeving(bomen=[(-9.5, 8, 8), (9.2, 8, 9)], helling=.10, bos=26, bos_x=(-20, 20), bos_y=(15, 32), vlakte=14,
             pad=lambda x, y: .8 / (1 + (abs(x + .12 * y) / 9) ** 8) if y < -5 else 0)
    rood = ('#a4512c', '#b05a33', '#974827')
    blok((0, 3.4, 1.8), (12.4, 6, 3.6), '#8f4526')
    planken(-6.2, 6.2, .36, .3, 3.5, rood, .34)
    blok((-.6, .28, 1.75), (9.2, .06, 2.0), '#ffe0a0', gloei=1.)
    for i in range(9):
        blok((-5.2 + 1.15 * i, .2, 1.75), (.12, .14, 2.15), '#4a2a1a')
    for z in (.72, 2.8):
        blok((-.6, .2, z), (9.4, .14, .14), '#4a2a1a')
    blok((0, 2.2, 3.72), (13.8, 8.4, .30), '#5b3218')
    blok((0, 2.2, 4.12), (13.6, 8.2, .55), SNEEUW, rond=.22)
    blok((3.2, 4.0, 4.9), (4.4, 3.2, 1.7), '#8f4526')                                                # kleine opbouw
    planken(1.0, 5.4, 2.36, 4.2, 5.7, rood, .34)
    raam(3.2, 2.30, 5.0, 2.6, .8, kozijn='#4a2a1a', kruis=(3, 0), sneeuw=False)
    blok((3.2, 4.0, 5.98), (4.9, 3.7, .45), SNEEUW, rond=.18)
    terras(-6.8, 6.8, -3.4, .2, .45, kl='#b98a5a', wand='#7d4a2c', rail=False)
    hek(-6.8, -1.0, -3.4, .45, kl='#a4512c')
    hek(1.0, 6.8, -3.4, .45, kl='#a4512c')
    trap(0, -3.55, .45, 1.8, 3)
    naambord('Kessler Alm', (-2.6, -1.98, 3.72), 4.4, .92, .92, kl='#fbf0d4', plank='#4a2a1a', lijst='#2f1a10')
    for x in (-6.4, 6.4):
        blok((x, -1.7, 2.0), (.18, .18, 3.4), '#4a2a1a')
    for x in (-4.4, 4.0):
        parasol(x, -1.2, .45, '#e9e1cf')
        tafel(x, -2.0, .45)
    skis(1.8, -3.75, 0, 6, 4)
    klaar(a, (0, -21, 3.2), (0, 0, 4.0), 37)


def zielhang(a):
    """Boven aan de Zielhang: steile wedstrijdhelling met lichtmasten naar het stadion en de lichtjes van Schladming in het dal."""
    begin()
    top = lambda y: -max(0, y + 3) * .42 if y < 34 else -37 * .42

    def grond(x, y):
        d = max(0, abs(x) - 6.0)
        return top(y) + min(3.2, d * .42) + (.05 if d == 0 else .22) * ruis(x, y, 2.4, 3)
    vlak(-34, 34, -14, 38, grond, n=220, pad=lambda x, y: .5 * (abs(x) < 6) * (.6 + .4 * math.sin(x * 14)))
    vlak(-110, 110, 38, 110, lambda x, y: -15.6 + .5 * ruis(x, y, 6), n=70)
    rng = np.random.default_rng(11)
    for i in range(46):
        s = -1 if i % 2 else 1
        y = -1 + 36 * rng.random()
        x = s * (9.4 + 11 * rng.random())
        spar(x, y, grond(x, y) - .1, 5 + 4 * rng.random(), i)
    for y in np.arange(-1, 34, 2.4):                                                                # netten
        for s in (-1, 1):
            z0, z1 = grond(s * 6.3, y), grond(s * 6.3, y + 2.4)
            buis((s * 6.3, y, z0 - .2), (s * 6.3, y, z0 + 1.9), .05, '#d8d2c4', n=8)
            for h in (.4, .9, 1.4, 1.8):
                buis((s * 6.3, y, z0 + h), (s * 6.3, y + 2.4, z1 + h), .03, '#c8282c', n=5)
    for k, y in enumerate((3, 8, 13, 18, 23, 28)):                                                  # slalompoortjes
        x = 1.7 if k % 2 else -1.7
        buis((x, y, grond(x, y) - .2), (x, y, grond(x, y) + 1.9), .055, (ROOD, '#2f6fb3')[k % 2], n=8)
    for y in (4, 15, 27):                                                                           # lichtmasten
        for s in (-1, 1):
            x = s * 8.2
            z = grond(x, y)
            buis((x, y, z - .3), (x, y, z + 7.6), .12, '#8d959c', .08, n=10)
            for i in range(3):
                for j in range(2):
                    blok((x - s * .3 + (i - 1) * .62, y - .14, z + 7.35 + .52 * j), (.5, .16, .42), '#ffe9ac', gloei=2.2)
    # stadion met de grote boog en het stadje
    for s in (-1, 1):
        for k in range(5):
            blok((s * (8.5 + 1.1 * k), 44, -14.9 + .8 * k), (1.1, 13, .8 + .1 * k), ('#c9ccd2', '#aab0ba')[k % 2])
    n = 22
    for i in range(n):
        t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
        buis((9 * math.cos(t0), 52, -15.5 + 8.5 * math.sin(t0)), (9 * math.cos(t1), 52, -15.5 + 8.5 * math.sin(t1)), .42, '#f7c81e', n=10)
    for i in range(70):
        x, y = -48 + 96 * rng.random(), 58 + 42 * rng.random()
        b, h = 2.2 + 1.6 * rng.random(), 1.8 + 1.4 * rng.random()
        z = -15.6
        blok((x, y, z + h / 2), (b, 2.5, h), ('#e8dcc4', '#c98f4b', '#d9c4a0')[i % 3])
        mesh([(x - b * .65, y - 1.5, z + h), (x + b * .65, y - 1.5, z + h), (x, y - 1.5, z + h + 1.3), (x - b * .65, y + 1.5, z + h), (x + b * .65, y + 1.5, z + h), (x, y + 1.5, z + h + 1.3)],
             [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], [OUDHOUT, SNEEUW, SNEEUW], [0, 1, 2])
        for dx in (-.28, .28):
            blok((x + dx * b, y - 1.3, z + h * .5), (.5, .1, .6), '#ffd98a', gloei=2.)
    blok((6, 72, -12), (2.4, 2.4, 7.2), '#efe6d2')                                                  # kerktoren
    draaivorm((6, 72, -8.4), [(1.9, 0), (0, 6.2)], '#7d3a2c', 8)
    vlak(-140, 140, 104, 150, lambda x, y: -15.6 + (y - 104) * .42 + 2.5 * ruis(x, y, 14), n=70, k='#e6ebf5')
    dachstein(150, 330, 62, -6)
    klaar(a, (0, -13.5, 7.2), (0, 10, 2.0), 40)


def tenne(a):
    """Hohenhaus Tenne aan de voet van de Zielhang: donker houten chalet van vijf verdiepingen met rood-wit-rode dakrand en dakterras."""
    begin()
    omgeving(bomen=[(-11.5, 12, 8), (-12.5, 9, 8), (-10.5, 16, 9)], helling=.30, bos=12, bos_x=(-24, -10), bos_y=(16, 34), top=(85, 190, 62, 4), vlakte=16,
             pad=lambda x, y: .6 * (6.8 < x - .15 * y < 14 and y > 7) * (.6 + .4 * math.sin(x * 14)))
    d = ('#5f3b20', '#6a4426', '#55341b')
    blok((-.8, 5.1, 1.5), (13.2, 10, 3.0), '#8b847b')                                                # begane grond van steen
    rng = np.random.default_rng(6)
    for i in range(30):
        for k in range(6):
            blok((-7.2 + .44 * i + .2 * (k % 2), .04, .24 + .46 * k), (.42, .12, .43), ('#a39b90', '#8d867c', '#b3aa9d', '#989087')[int(rng.integers(4))], rond=.05)
    nok, rand, half = 12.6, 8.2, 7.9
    blok((-.8, 5.1, 5.6), (12.6, 9.8, 5.4), d[0])
    huis_top = lambda x: nok - .15 - (nok - rand) * abs(x + .8) / half
    planken(-7.1, 5.5, .10, 3.0, huis_top, d, .36)
    zadeldak(-.8, -1.5, 9.8, half, nok, rand, dik=.6, zaad=7)
    rwr(-.8, -1.62, half, nok, rand, dik=.12, z=-.18)
    for z, xs in ((4.2, (-5.9, -4.2, -2.5, -.8, .9, 2.6, 4.3)), (6.6, (-5.9, -4.2, -2.5, -.8, .9, 2.6, 4.3)), (9.0, (-3.6, -1.9, .3, 2.0))):
        for x in xs:
            raam(x, -.02, z, 1.25, 1.35, kruis=(1, 1), sneeuw=False)
    raam(-.8, -.02, 11.0, 1.5, .9, kruis=(1, 0), sneeuw=False)
    for z, x0, x1 in ((5.25, -7.3, 5.7), (7.65, -7.3, 5.7)):                                         # witte balkonbanden met lantaarns
        blok(((x0 + x1) / 2, -.62, z - .42), (x1 - x0, 1.1, .14), OUDHOUT)
        blok(((x0 + x1) / 2, -1.18, z), (x1 - x0, .10, .72), '#f4efe4')
        blok(((x0 + x1) / 2, -1.20, z + .42), (x1 - x0 + .1, .2, .12), DONKER)
        blok(((x0 + x1) / 2, -1.20, z + .53), (x1 - x0, .22, .10), SNEEUW, rond=.04)
        for x in np.arange(x0 + .5, x1, 1.72):
            blok((x, -1.32, z + .74), (.20, .20, .28), '#ffdf90', gloei=2.4)
            blok((x, -1.32, z + .92), (.28, .28, .07), DONKER)
    # schilden en rode letters
    for x in (-5.4, 3.8):
        P = [(-.95, .85), (.95, .85), (.95, -.1), (.62, -.72), (0, -1.1), (-.62, -.72), (-.95, -.1)]
        for s, y, kl in ((1.12, -.32, '#c79a2e'), (1., -.38, '#7d1a1c')):
            mesh([(x + p * s, y, 2.0 + q * s) for p, q in P], [tuple(range(7))[::-1]], kl)
        for t, dz, h in (('Tenne', .12, .78),):
            letters(t, (x, -.42, 2.0 + dz), h, '#fbf0d4', font='AlegreyaSC-Bold.ttf', diep=.01)
    naambord('Hohenhaus Tenne', (-.8, -1.36, 6.30), 7.0, 1.12, 1.16, kl='#fbf0d4', plank='#7d1a1c', lijst='#c79a2e')
    blok((-.8, -.06, 1.25), (2.6, .14, 2.4), '#ffcf7a', gloei=1.5)                                   # ingang
    for dx in (-1.35, 0, 1.35):
        blok((-.8 + dx, -.16, 1.25), (.16, .18, 2.5), DONKER)
    blok((-.8, -.9, 2.72), (4.2, 1.9, .18), OUDHOUT, (6, 0, 0))
    blok((-.8, -.9, 2.95), (4.2, 1.9, .30), SNEEUW, (6, 0, 0), rond=.12)
    for x in (-2.75, 1.15):
        blok((x, -1.7, 1.3), (.2, .2, 2.6), DONKER)
    # stalen dakterras op de nok
    for x in np.arange(-3.4, 2.0, .6):
        buis((x, 1.4, 12.2), (x, 1.4, 14.1), .05, '#c9ccd2', n=8)
    for z in (13.3, 14.1):
        buis((-3.4, 1.4, z), (1.8, 1.4, z), .06, '#c9ccd2', n=8)
    # Zielhang met lichtmasten en de gele boog rechts
    for x, y in ((8.4, 11), (10.6, 22)):
        z = max(0, y - 6) * .30
        buis((x, y, z), (x, y, z + 8), .14, '#8d959c', .09)
        for i in range(3):
            blok((x + (i - 1) * .7, y - .15, z + 7.9), (.56, .16, .5), '#ffe9ac', gloei=2.4)
    n = 16
    for i in range(n):
        t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
        buis((11.2 + 3.6 * math.cos(t0), 9, .8 + 4.6 * math.sin(t0)), (11.2 + 3.6 * math.cos(t1), 9, .8 + 4.6 * math.sin(t1)), .26, '#f7c81e', n=10)
    skis(5.9, -.6, 0, 3, 1)
    klaar(a, (.6, -31, 3.6), (.5, 0, 7.6), 34)


def tenne_binnen(a):
    """Binnen in de Tenne: donkerhouten galerijen boven elkaar, gebogen bar met verlichte rand, rode gloed en discobol."""
    begin()
    W, D = 5.2, 9.
    for i in range(24):
        blok((-W + .22 + .44 * i, 1.5, -.05), (.43, 17, .1), ('#7a4a26', '#6d4121', '#825130')[i % 3])
    planken(-W - .2, W + .2, D, 0, 11, ('#5f3322', '#6b3a26', '#54301f'), .42)
    for s in (-1, 1):
        for i in range(24):
            blok((s * (W + .2), -5 + .6 * i, 5.5), (.1, .58, 11), ('#5f3322', '#6b3a26', '#54301f')[i % 3])
    for k, z in enumerate((3.35, 6.3)):                                                               # twee galerijen rondom
        blok((0, D - 1.4, z), (2 * W, 2.8, .24), DONKER)
        hek(-W + .9, W - .9, D - 2.75, z + .1, h=.9, kl='#a8682e', stap=.26, sneeuw=False)
        for s in (-1, 1):
            blok((s * (W - .55), 2.4, z), (1.5, 11, .24), DONKER)
            for y in np.arange(-2.4, 7.2, .34):
                blok((s * (W - 1.28), y, z + .55), (.06, .12, .9), '#a8682e')
            blok((s * (W - 1.28), 2.4, z + 1.05), (.14, 10.2, .13), LICHTHOUT)
            for y in (-1.8, 1.4, 4.6):
                blok((s * (W - 1.28), y, z - 1.45), (.26, .26, 2.9), '#7a4a26')
        for x in (-2.7, 2.7):
            blok((x, D - 2.7, z - 1.45), (.28, .28, 2.9), '#7a4a26')
        for x in np.arange(-3.4, 3.6, 1.7):
            blok((x, D - 2.9, z - .3), (.2, .2, .26), '#ffcf7a', gloei=2.2)
    for i in range(20):                                                                               # houten plafond met balken
        blok((-W + .27 + .54 * i, 1.5, 9.35), (.53, 17, .1), ('#6b3a26', '#5f3322', '#754230')[i % 3])
    for y in np.arange(-5.4, 9, 1.9):
        blok((0, y, 9.1), (2 * W + .3, .34, .42), DONKER)
    for x in (-3.4, 3.4):
        blok((x, 1.5, 8.8), (.32, 17, .34), '#7a4a26')
    # gebogen bar achterin
    n, r = 22, 3.0
    for i in range(n):
        t0, t1 = math.pi * (1 + i / n), math.pi * (1 + (i + 1) / n)
        p, q = (r * math.cos(t0), 7.0 + 1.9 * math.sin(t0)), (r * math.cos(t1), 7.0 + 1.9 * math.sin(t1))
        for z0, z1, kl, gl, o in ((0, 1.0, ('#7a3f22', '#8a4a28')[i % 2], 0, 0), (1.0, 1.10, '#ffb04a', 2.6, .03), (1.10, 1.20, '#c98a48', 0, .12)):
            P = [(x * (1 + o / r), 7.0 + (y - 7.0) * (1 + o / 1.9), z) for z in (z0, z1) for x, y in (p, q)]
            mesh(P, [(0, 1, 3, 2)], kl, gloei=gl)
        mesh([(p[0] * 1.05, 7 + (p[1] - 7) * 1.06, 1.21), (q[0] * 1.05, 7 + (q[1] - 7) * 1.06, 1.21), (q[0] * .8, 7 + (q[1] - 7) * .76, 1.21), (p[0] * .8, 7 + (p[1] - 7) * .76, 1.21)], [(0, 1, 2, 3)], '#d9994f')
    blok((0, D - .35, 1.9), (4.6, .3, 1.9), '#ffb866', gloei=.75)
    rng = np.random.default_rng(2)
    for z in (1.35, 2.05):
        blok((0, D - .62, z - .03), (4.6, .34, .07), DONKER)
        for i in range(20):
            draaivorm((-2.1 + .22 * i, D - .65, z), [(0, 0), (.075, 0), (.075, .28), (.025, .38), (.025, .50), (0, .50)], ('#2f6b3f', '#8a4a1f', '#d9a53a', '#a8332e', '#ece7dc')[int(rng.integers(5))], 10)
    for i in range(6):                                                                                 # bierglazen op de bar
        t = math.pi * (1.15 + .14 * i)
        x, y = 2.75 * math.cos(t), 7.0 + 1.7 * math.sin(t)
        draaivorm((x, y, 1.22), [(0, 0), (.10, 0), (.115, .27), (0, .27)], '#e9a92c', 12)
        bol((x, y, 1.52), (.125, .125, .07), '#fbf7f0', n=10)
    for s in (-1, 1):                                                                                  # statafels
        for x, y in ((3.0, 1.2), (3.5, 3.9)):
            buis((s * x, y, 0), (s * x, y, 1.08), .07, DONKER)
            draaivorm((s * x, y, 1.08), [(0, 0), (.48, 0), (.48, .07), (0, .07)], LICHTHOUT, 24)
            draaivorm((s * x - .1, y - .1, 1.15), [(0, 0), (.09, 0), (.105, .25), (0, .25)], '#e9a92c', 12)
            bol((s * x - .1, y - .1, 1.43), (.115, .115, .06), '#fbf7f0', n=10)
    buis((0, 3.4, 9.0), (0, 3.4, 7.4), .02, '#c9ccd2', n=6)                                             # discobol
    n, m = 22, 12
    V = [(.62 * math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), 3.4 + .62 * math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n), 6.85 + .62 * math.cos(math.pi * j / m)) for j in range(m + 1) for i in range(n)]
    F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m) for i in range(n)]
    mesh(V, F, ['#dfe6ee', '#aeb9c8', '#f7c8a0', '#f3f5fa'], [int(rng.integers(4)) for _ in F])
    for i, x in enumerate((-3.2, -1.6, 1.6, 3.2)):                                                      # spots
        blok((x, 2.2, 7.9), (.34, .4, .34), '#2b2b31', (30, 0, 0))
        bol((x, 2.0, 7.72), .15, ('#ff5a3c', '#ffc04a', '#ff5a3c', '#ffc04a')[i], gloei=3, n=12)
    naambord('Hohenhaus Tenne', (0, D - 2.95, 3.38), 4.6, .74, .74, kl='#fbf0d4', plank='#7d1a1c', lijst='#c79a2e')
    lamp((0, 1.5, 7.2), 900, (1, .55, .36), 1.4)
    lamp((-3, 5.2, 2.6), 170, (1, .38, .26), .6)
    lamp((3, 5.2, 2.6), 170, (1, .38, .26), .6)
    lamp((0, -3.8, 3.0), 260, (1, .78, .56), 1.4)
    camera((0, -8.4, 1.9), (0, 3, 3.1), 47)
    schilder_af(a.uit, 1350, 2400, False, a.deel, a.samples, ((1, .62, .48), .32), bol=8, schaduw=(.58, .38, .42), warm=(1.10, .98, .86))


def piste8(a):
    """Piste 8, de Weitmoosabfahrt: open en zonnig, met losse sparren en veel uitzicht."""
    begin()

    def v(g, l):
        pistepaal(-3.35, -1.5, g(-3.35, -1.5), 8)
    afdaling(8, 5.2, 17, 7, .10, v)
    klaar(a, (0, -17, 3.6), (0, 0, 4.2), 38)


def piste3(a):
    """Piste 3, de Streicherabfahrt: smaller, door het bos."""
    begin()

    def v(g, l):
        pistepaal(3.1, -1.5, g(3.1, -1.5), 3)
    afdaling(3, 3.7, 52, 9, .18, v)
    klaar(a, (0, -17, 3.6), (0, 0, 4.7), 38)


def los(a, B, H, oog, doel, hoek, **kw):
    """Los ding met doorzichtige achtergrond."""
    camera(oog, doel, hoek)
    zon((.45, .75, -.6), 3.0, (1, .93, .82), 6)
    schilder_af(a.uit, B, H, False, a.deel, a.samples, ((.8, .85, 1), .8), bol=4, licht_wit=True, S=B * a.deel / 1080, **kw)


def cabine(a):
    """Zwart-gele Planaibahn-cabine met open raam: Onkel staat erachter en kijkt erdoor."""
    begin()
    zw = '#2b2b33'
    blok((0, 0, .52), (2.5, .10, 1.04), zw, rond=.05)
    blok((0, -.07, .72), (2.44, .05, .26), '#f7c81e', (0, 5, 0))
    blok((0, -.07, .36), (2.42, .05, .10), '#f7c81e', (0, 3, 0))
    blok((0, 0, 2.66), (2.5, .12, .36), zw, rond=.05)
    for s in (-1, 1):
        blok((s * 1.17, 0, 1.75), (.16, .10, 1.65), zw)
    blok((0, 0, 2.92), (2.3, .5, .18), SNEEUW, rond=.08)
    blok((0, .1, 3.35), (.14, .14, .95), '#8d959c')
    blok((0, .1, 3.86), (.75, .16, .16), '#5b626a', rond=.04)
    letters('PLANAI', (0, -.09, 2.65), .30, '#f7c81e', font='AlfaSlabOne-Regular.ttf', diep=.01)
    los(a, 1100, 1700, (0, -12, 1.95), (0, 0, 1.95), 12.5)


def stoel(a):
    """Zesstoelslift: bank met rugleuning, zes plaatsen, aan de kabel."""
    begin()
    for i in range(6):
        x = -1.5 + .6 * i
        blok((x, 0, 1.25), (.54, .12, .75), '#2f3a48', (-8, 0, 0), rond=.05)
        blok((x, -.32, .86), (.54, .62, .13), '#3c4a5c', rond=.05)
    for s in (-1, 1):
        buis((s * 1.9, 0, .8), (s * 1.9, 0, 2.3), .05, '#aeb6be', n=10)
        blok((s * 1.86, -.32, 1.12), (.10, .62, .08), '#aeb6be')
    buis((-1.9, 0, 2.3), (1.9, 0, 2.3), .055, '#aeb6be', n=10)
    buis((0, 0, 2.3), (0, 0, 3.6), .06, '#aeb6be', n=10)
    buis((-2.3, 0, 3.6), (2.3, 0, 3.75), .035, '#2b2b31', n=8)
    blok((0, 0, 3.66), (.5, .14, .16), '#5b626a', rond=.04)
    los(a, 1300, 1150, (0, -14, 2.3), (0, 0, 2.2), 19)


def kasnockerl(a):
    """IJzeren pannetje met Ennstaler Kasnockerl: deegknikkers met kaas en gebakken ui."""
    begin()
    draaivorm((0, 0, 0), [(0, 0), (.52, 0), (.66, .20), (.70, .20), (.72, .23), (.66, .24), (.60, .16), (0, .16)], '#2f2d31')
    draaivorm((0, 0, 0), [(.57, .19), (.4, .28), (0, .33)], '#eec25a')
    for s in (-1, 1):
        for i in range(8):
            t0, t1 = math.pi * i / 8 - math.pi / 2, math.pi * (i + 1) / 8 - math.pi / 2
            buis((s * (.68 + .20 * math.cos(t0)), .17 * math.sin(t0), .21), (s * (.68 + .20 * math.cos(t1)), .17 * math.sin(t1), .21), .035, '#2f2d31', n=8)
    rng = np.random.default_rng(3)
    for i in range(110):
        r, t = .56 * math.sqrt(rng.random()), 6.28 * rng.random()
        bol((r * math.cos(t), r * math.sin(t), .18 + .22 * (1 - (r / .56) ** 2) * rng.random() + .03), (.085, .07, .06), ('#f3cf6a', '#f0c050', '#f7dc8c')[i % 3], n=12)
    for i in range(16):
        r, t, q = .42 * math.sqrt(rng.random()), 6.28 * rng.random(), 6.28 * rng.random()
        x, y, z = r * math.cos(t), r * math.sin(t), .43 - .2 * (r / .56) ** 2
        buis((x - .07 * math.cos(q), y - .07 * math.sin(q), z), (x + .07 * math.cos(q), y + .07 * math.sin(q), z + .02), .018, '#a65c22', n=7)
    for i in range(14):
        r, t = .4 * rng.random(), 6.28 * rng.random()
        blok((r * math.cos(t), r * math.sin(t), .45 - .2 * (r / .56) ** 2), (.05, .018, .018), '#4ea24b', (0, 0, 360 * rng.random()))
    los(a, 900, 620, (0, -4, 2.1), (0, 0, .16), 25)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('wat', choices=['dalstation', 'schladminger', 'schafalm', 'iglo', 'willy', 'piste7', 'maerchenwiese', 'weitmoos', 'wieslech', 'piste1', 'kessler', 'zielhang', 'tenne', 'tenne_binnen', 'piste8', 'piste3', 'cabine', 'stoel', 'kasnockerl'])
    p.add_argument('uit')
    p.add_argument('--deel', type=float, default=1.)
    p.add_argument('--samples', type=int, default=20)
    a = p.parse_args()
    globals()[a.wat](a)
