"""Decors van Ramsau am Dachstein, nagebouwd naar foto's van de echte plekken (de foto's zelf staan niet in de repo).

  python decors3d/ramsau.py <decor> <uit.jpg> [--deel .4]
decors: dorp, welt, zentrale, kerk, hof, petershof, brandalm, baan, brug (van voren), brugzij, treppe, top
lange film (december 2026): walke, rittisstadl, halseralm, stadion
losse dingen (png): cabine (Gletscherbahn met balkon op het dak), brughek (voorste net van brugzij, zelfde camera)
Geen logo's van de serie of de Bergrettung: de borden zijn gewone houten naamborden.
"""
from kaibling import *
import brandalm as _brandalm

ZWARTHOUT, KALK, KALKD, SPITS = ('#3b2a22', '#46332a', '#33241d'), '#efdfb4', '#d9c08a', '#8b97a3'
GRONDZ = -60


def boograam(x, y, z, b, h, kozijn=KALKD, kl=RAAM, gloei=.9):
    """Rondboograam van een kerk."""
    n = 14
    f = lambda r, k: [(x - r, y - k, z), (x + r, y - k, z)] + [(x + r * math.cos(math.pi * i / n), y - k, z + h - b / 2 + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for r, k, c, g in ((b / 2 + .14, .02, kozijn, 0), (b / 2, .06, kl, gloei)):
        P = f(r, k)
        mesh(P, [tuple(range(len(P)))], c, gloei=g)


def kerktoren(x, y, z, b=3.0, h=10.5):
    """Vierkante toren van lichte kalksteen met klok en spitse grijze helm."""
    blok((x, y, z + h / 2), (b, b, h), KALK)
    v = y - b / 2
    for s in (-1, 1):                                                                              # hoekstenen
        for i in range(int(h / .55)):
            blok((x + s * (b / 2 - .16), v - .03, z + .28 + .55 * i), (.44 if i % 2 else .34, .10, .46), KALKD, rond=.03)
    for q in (.36, .68, .985):
        blok((x, y, z + h * q), (b + .30, b + .30, .22), KALKD)
    boograam(x, v, z + h * .15, .7, 1.7)
    boograam(x, v, z + h * .43, .8, 1.6)
    for s in (-.5, .5):
        boograam(x + s, v, z + h * .745, .62, 1.55, kl='#4a4038', gloei=0)
    buis((x, v - .02, z + h * .615), (x, v - .10, z + h * .615), .50, '#fbf7f0', n=30)               # klok
    buis((x, v - .10, z + h * .615), (x, v - .13, z + h * .615), .05, DONKER, n=12)
    blok((x, v - .13, z + h * .615 + .17), (.05, .03, .34), DONKER)
    blok((x + .11, v - .13, z + h * .615 + .05), (.24, .03, .05), DONKER, (0, -25, 0))
    for s in (-1, 1):                                                                              # vier geveltjes onder de helm
        mesh([(x - b / 2, y + s * b / 2, z + h), (x + b / 2, y + s * b / 2, z + h), (x, y + s * b / 2, z + h + 1.5)], [(0, 1, 2)], KALK)
    k, H = b / 2 + .12, 7.2                                                                          # spitse helm, achtkantig
    n = 8
    P = [(x + k * 1.05 * math.cos(math.pi / 8 + math.pi / 4 * i), y + k * 1.05 * math.sin(math.pi / 8 + math.pi / 4 * i), z + h + .15) for i in range(n)] + [(x, y, z + h + H)]
    mesh(P, [(i, (i + 1) % n, n) for i in range(n)], [SPITS, '#7d8995'], [i % 2 for i in range(n)])
    Q = [(x + k * 1.09 * (1 - u) * math.cos(a), y + k * 1.09 * (1 - u) * math.sin(a), z + h + .15 + u * (H - .15)) for u in (.02, .30) for a in (math.pi / 8 + math.pi / 4 * i for i in (4, 5, 6))]
    mesh(Q, [(0, 1, 4, 3), (1, 2, 5, 4)], SNEEUW)
    blok((x, y, z + h + H + .55), (.10, .10, 1.2), '#e2b93b')
    blok((x, y, z + h + H + .72), (.60, .10, .10), '#e2b93b')


def kerkgevel(x, y, z, b=6.4, h=5.0, nok=8.6, d=9):
    """Schip met trapsgewijze gevel, roosvenster en portaal."""
    blok((x, y + d / 2, z + h / 2), (b, d, h), KALK)
    mesh([(x - b / 2, y, z + h), (x + b / 2, y, z + h), (x, y, z + nok)], [(0, 1, 2)], KALK)
    half = b / 2 + .35
    hoek = math.degrees(math.atan2(nok - h, b / 2))
    L = math.hypot(half, (nok - h) * half / (b / 2))
    for s in (-1, 1):
        mz = z + nok - (nok - h) * half / b
        blok((x + s * half / 2, y + d / 2, mz + .10), (L, d + .3, .16), SPITS, (0, s * hoek, 0))
        blok((x + s * half / 2, y + d / 2, mz + .38), (L + .1, d + .4, .40), SNEEUW, (0, s * hoek, 0), rond=.15)
        blok((x + s * half / 2, y - .12, mz - .05), (L, .22, .30), KALKD, (0, s * hoek, 0))
        for i in range(int(h / .55)):
            blok((x + s * (b / 2 - .16), y - .03, z + .28 + .55 * i), (.44 if i % 2 else .34, .10, .46), KALKD, rond=.03)
        boograam(x + s * 2.0, y, z + 1.7, .8, 2.3)
    r = 1.0                                                                                          # roosvenster
    buis((x, y + .02, z + h + .55), (x, y - .08, z + h + .55), r + .18, KALKD, n=36)
    o = buis((x, y - .06, z + h + .55), (x, y - .11, z + h + .55), r, RAAM, n=36, gloei=1.)
    for i in range(6):
        t = math.pi * i / 6
        blok((x, y - .13, z + h + .55), (2 * r, .05, .07), KALKD, (0, math.degrees(t), 0))
    buis((x, y - .12, z + h + .55), (x, y - .16, z + h + .55), .26, KALKD, n=20)
    n = 16                                                                                           # portaal
    for q, k, c in ((1.15, .06, KALKD), (.90, .14, '#b89a62'), (.72, .20, '#6b3f1f')):
        P = [(x - q, y - k, z), (x + q, y - k, z)] + [(x + q * math.cos(math.pi * i / n), y - k, z + 1.9 + q * math.sin(math.pi * i / n)) for i in range(n + 1)]
        mesh(P, [tuple(range(len(P)))], c)
    blok((x, y - .23, z + 1.2), (.05, .04, 2.4), DONKER)


def kerk_heel(x, y, z, s=1.):
    groep(lambda: (kerktoren(x - 4.6, y + 1.2, z), kerkgevel(x, y, z)), punt=(x, y, z), schaal=s)


def balkon(x0, x1, y, z, h=1.0, kl=HOUT, bloemen=True, diep=1.0):
    """Gesneden balkon van dichte planken met een hartje en dennengroen."""
    blok(((x0 + x1) / 2, y + diep / 2, z), (x1 - x0, diep, .14), DONKER)
    n = int((x1 - x0) / .26)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        blok((x, y, z + h * .52), ((x1 - x0) / n - .035, .07, h * .92), kl if isinstance(kl, str) else kl[i % len(kl)])
        if i % 4 == 2:
            hart(x, y - .06, z + h * .55, .08, .022, DONKER)
    blok(((x0 + x1) / 2, y - .02, z + h), (x1 - x0 + .1, .16, .12), DONKER)
    if bloemen:
        for i in range(int((x1 - x0) / .30)):
            x = x0 + .15 + .30 * i
            bol((x, y - .10, z + h + .13), (.19, .15, .13), ('#27704a', '#1f5f3a', ROOD)[i % 3], n=10)
    else:
        blok(((x0 + x1) / 2, y - .02, z + h + .11), (x1 - x0, .20, .12), SNEEUW, rond=.05)


# ---------- decors ----------
def dorp(a):
    """Aankomst: het dorp op het hoogplateau, de kerk met de grijze spits en de zuidwand van de Dachstein erboven."""
    begin()
    g = omgeving(bomen=[(-9.4, 5, 8), (-7.4, 9, 7), (9.0, 6, 9), (7.6, 10, 7)], helling=.10, bos=46, bos_x=(-30, 30), bos_y=(26, 38), top=(88, 185, 58, 4), vlakte=14,
                 pad=lambda x, y: math.exp(-((x - 1.0 + .18 * (y + 6)) / 1.9) ** 2))
    kerk_heel(1.9, 17, 1.0, .92)
    for x, y, b, w, n, kl in ((-5.6, 9, 5.4, 2.7, 4.9, PLEISTER), (6.6, 10, 5.6, 2.8, 5.1, '#f3e6cb'), (-9.8, 16, 5.0, 2.6, 4.7, '#f3e6cb'), (10.6, 18, 5.2, 2.7, 4.9, PLEISTER)):
        z = g(x, y) - .2
        def m(x=x, y=y, b=b, w=w, n=n, kl=kl):
            huis(x, b, 6, w, n, muur=kl, y=y, over=.9, voor=1.2, hout_vanaf=w * .62)
            for q in (-b * .3, 0, b * .3):
                raam(x + q, y - .02, 1.05, .8, .85)
            balkon(x - b * .40, x + b * .40, y - .85, w * .72, .7)
            raam(x, y - .10, w + .85, .8, .7)
        groep(m, schuif=(0, 0, z))
    x, y = -3.6, -1.2                                                                                # plaatsbord op twee palen
    for s in (-1.75, 1.75):
        buis((x + s, y, -.2), (x + s, y, 3.55), .11, OUDHOUT, n=10)
    langsdak(x - 2.2, x + 2.2, y - .22, y + .22, 3.95, 3.60, dik=.22, over=.25)
    naambord('RAMSAU', (x, y - .08, 2.98), 3.7, .84, .84)
    naambord('am Dachstein', (x, y - .08, 2.20), 3.7, .62, .56)
    klaar(a, (-.4, -20, 3.2), (.1, 0, 5.3), 37)


def heli(x, y, z, s=1.):
    """Gele reddingshelikopter, van opzij, neus naar links."""
    ge, bl = '#f7c81e', '#3f7fb0'
    def m():
        bol((x, y, z + 1.55), (1.75, .95, 1.10), ge, n=30)
        bol((x - .72, y - .10, z + 1.66), (1.12, .90, .86), '#9fc9dc', n=26)
        blok((x - .55, y - .93, z + 1.6), (.09, .16, 1.5), ge, (0, 8, 0))
        blok((x + .35, y - .92, z + 1.75), (.85, .14, .72), '#9fc9dc', rond=.10)
        buis((x + 1.2, y, z + 1.95), (x + 4.4, y, z + 2.25), .42, ge, .15, n=16)
        blok((x + 4.35, y, z + 2.75), (.60, .10, 1.35), ge, (0, 20, 0))
        blok((x + 4.0, y, z + 2.2), (.8, 1.3, .08), ge)
        buis((x + 4.45, y - .18, z + 2.95), (x + 4.45, y - .22, z + 2.95), .52, '#c9ccd2', n=20)
        blok((x, y, z + 2.72), (1.5, .8, .42), '#e0b012', rond=.15)
        buis((x, y, z + 2.8), (x, y, z + 3.25), .10, GRAF)
        for d in (-2, 2):
            blok((x + .74 * d, y, z + 3.28), (3.0, .34, .13), '#2b2b31', (0, d * 1.2, 0))
        for q in (-.7, .7):
            blok((x, y + q, z + .10), (3.4, .10, .10), GRAF)
            for p in (-.8, .8):
                buis((x + p, y + q, z + .1), (x + p * .8, y + q * .6, z + .75), .05, GRAF, n=8)
        blok((x + .2, y - .90, z + 1.05), (1.9, .12, .16), ROOD, rond=.04)
    groep(m, punt=(x, y, z), schaal=s)


def welt(a):
    """Bergretter-Welt: poort van dikke stammen met naambord, gele helikopter erachter, bank en infobord van boomstammen."""
    begin()
    omgeving(bomen=[(-9.2, 6, 8), (8.8, 7, 9), (-7.8, 10, 9)], helling=.12, bos=34, bos_x=(-24, 24), bos_y=(16, 32), top=(82, 180, 58, 4), vlakte=14,
             pad=lambda x, y: math.exp(-((x - .2) / 2.0) ** 2) * (y < 4))
    st = ('#a8692f', '#9a5e28')
    for s in (-1, 1):
        for k, q in enumerate((3.75, 4.45)):
            buis((s * q, .1 * k, -.2), (s * q, .1 * k, 5.4), .33, st[k], .29, n=18)
            bol((s * q, .1 * k, 5.42), (.36, .36, .22), SNEEUW, n=14)
        buis((s * 3.75, -.05, 3.3), (s * 2.7, -.05, 4.55), .17, st[1], n=12)
    for z in (4.62, 5.95):
        buis((-5.1, -.28, z), (5.1, -.28, z), .27, st[z > 5], n=18)
        for s in (-1, 1):
            buis((s * 5.1, -.28, z), (s * 5.14, -.28, z), .25, '#dcae6c', n=18)
    blok((0, -.30, 6.32), (10.0, .50, .26), SNEEUW, rond=.11)
    naambord('BERGRETTER-WELT', (0, -.42, 5.28), 7.6, 1.02, 1.0)
    heli(-.35, 5.0, .45, 1.06)
    blok((.6, 5.0, .22), (7.2, 3.6, .45), OUDHOUT)
    blok((.6, 5.0, .47), (7.1, 3.5, .10), SNEEUW, rond=.04)
    for s in (-1, 1):                                                                                # bank van een halve stam
        buis((5.6 + s * .8, -2.2, 0), (5.6 + s * .8, -2.2, .42), .20, st[1], n=12)
    buis((4.4, -2.2, .56), (6.8, -2.2, .56), .24, st[0], n=16)
    blok((5.6, -2.2, .80), (2.3, .40, .13), SNEEUW, rond=.06)
    for s in (-1, 1):                                                                                # infobord
        buis((-5.3 + s * .95, -1.8, -.2), (-5.3 + s * .95, -1.8, 2.5), .13, st[0], n=12)
    blok((-5.3, -1.85, 1.65), (1.9, .10, 1.25), '#f3ead6')
    blok((-5.3, -1.92, 2.02), (1.5, .03, .26), ROOD)
    for i in range(3):
        blok((-5.3, -1.92, 1.70 - .22 * i), (1.45 - .25 * (i == 2), .03, .07), '#8d867c')
    blok((-5.3, -1.8, 2.60), (2.5, .5, .20), SNEEUW, rond=.08)
    klaar(a, (0, -20, 3.1), (0, 0, 4.7), 37)


def zentrale(a):
    """De Bergretter-Zentrale uit de serie: bijna zwart houten huis met vlak zadeldak, balkon en witte ramen; de kerk er vlak achter."""
    begin()
    omgeving(bomen=[(-9.6, 7, 8), (9.8, 6, 8)], helling=.14, bos=30, bos_x=(-26, 26), bos_y=(24, 36), top=(86, 185, 60, 4), vlakte=15)
    kerk_heel(5.6, 14.5, 2.0, .92)
    x, b = -1.9, 8.0
    huis(x, b, 7, 4.7, 6.9, muur='#33241d', hout=ZWARTHOUT, over=1.2, voor=1.6, dik=.50, rand=4.9, hout_vanaf=2.55)
    for i in range(9):                                                                               # liggende latten beneden
        blok((x, -.05, .30 + .27 * i), (b + .06, .10, .23), ZWARTHOUT[i % 3])
    for q, z in ((-2.9, 1.40), (-1.2, 1.40), (2.9, 1.40)):
        raam(x + q, -.12, z, 1.05, 1.05, kozijn='#f7f3ea')
    blok((x + 1.0, -.13, 1.10), (1.25, .10, 2.2), '#f7f3ea')                                          # deur
    blok((x + 1.0, -.19, 1.05), (1.0, .06, 2.0), '#2f6b3f')
    blok((x + 1.0, -.23, 1.50), (.62, .05, .80), RAAM, gloei=1.1)
    for q in (-2.8, -1.0, 1.0, 2.8):
        raam(x + q, -.10, 3.55, .85, 1.25, kozijn='#f7f3ea', sneeuw=False)
    balkon(x - 4.3, x + 4.3, -1.15, 2.62, .95, ZWARTHOUT)
    for q in (-4.1, 4.1):
        buis((x + q, -1.1, 0), (x + q, -1.1, 5.0), .10, ZWARTHOUT[0], n=8)
    raam(x, -.12, 5.45, .9, .75, kozijn='#f7f3ea')
    naambord('Bergretter-Zentrale', (x, -1.30, 2.34), 6.4, .74, .70, kl='#fbf7f0', plank='#2f6b3f', lijst='#22301f')
    blok((x + 2.05, -.25, 1.25), (.42, .22, .62), ROOD, rond=.05)                                      # telefoonkastje aan de muur
    blok((x + 2.05, -.37, 1.28), (.12, .06, .42), '#2b2b31', rond=.03)
    for s in (-1, 1):                                                                                # bankje
        blok((3.9 + s * .8, -1.6, .22), (.14, .4, .44), DONKER)
    blok((3.9, -1.6, .48), (2.1, .5, .09), OUDHOUT)
    blok((3.9, -1.6, .60), (2.0, .46, .16), SNEEUW, rond=.06)
    klaar(a, (0, -20.5, 3.1), (.3, 0, 4.9), 37)


def kerk(a):
    """De evangelische kerk van dichtbij, met de steile rotswand erachter."""
    begin()
    omgeving(bomen=[(-9.0, 9, 9), (9.4, 6, 9), (8.2, 12, 9)], helling=.16, bos=34, bos_x=(-26, 26), bos_y=(20, 34), top=(80, 185, 62, 4), vlakte=14,
             pad=lambda x, y: math.exp(-((x - 1.9) / 1.5) ** 2) * (y < 1))
    kerk_heel(1.9, 2.2, 0, .98)
    rng = np.random.default_rng(4)
    for i in range(20):                                                                              # muurtje van natuursteen
        x = -8.6 + .92 * i
        if abs(x - 1.9) > 1.7:
            blok((x, -2.7, .35), (.88, .5, .70), ('#c9bda2', '#b8ab8f', '#d4c9ae')[int(rng.integers(3))], rond=.08)
            blok((x, -2.7, .77), (.94, .55, .18), SNEEUW, rond=.07)
    for s in (-1, 1):
        x = 1.9 + s * 1.85
        blok((x, -2.7, .85), (.55, .55, 1.7), KALKD, rond=.05)
        blok((x, -2.7, 1.78), (.64, .64, .22), SNEEUW, rond=.09)
    klaar(a, (-.4, -23, 3.4), (-.2, 0, 7.6), 38)


def hof(a):
    """Emilies Hof (Pernerhof): witte benedenmuur met groene luiken, donker hout erboven, balkon, dakkapel; oude schuur links, houten huisje rechts."""
    begin()
    omgeving(bomen=[(-10.4, 9, 9), (10.0, 9, 9), (-8.4, 14, 9)], helling=.20, bos=44, bos_x=(-28, 28), bos_y=(18, 36), top=(82, 185, 62, 4), vlakte=14,
             pad=lambda x, y: math.exp(-((x - 1.6 - .25 * (y + 5)) / 1.6) ** 2) * (y < 1))
    h2 = ('#6a4226', '#744a2b', '#5f3b21')
    blok((.6, 3.2, 1.35), (9.4, 6, 2.7), '#f6f1e6')
    blok((.6, 3.2, 3.55), (9.5, 6.1, 1.8), h2[0])
    planken(-4.15, 5.35, .10, 2.7, 4.45, h2, .30)
    langsdak(-4.2, 5.4, .1, 6.3, 7.3, 4.40, dik=.50, over=.7, kl='#8a4a34')
    for x in (-2.9, -1.1, 2.6, 4.3):
        raam(x, .18, 1.45, .75, .95, kozijn='#fbf7f0', luik='#2f7a45')
    blok((.8, .14, 1.05), (1.15, .12, 2.1), '#6b3f1f')
    blok((.8, .07, 1.05), (.06, .05, 2.0), DONKER)
    for x in (-3.0, -1.4, 2.6, 4.2):
        raam(x, .02, 3.65, .75, .85, kozijn='#fbf7f0', sneeuw=False)
    balkon(-4.3, 5.5, -.85, 2.72, .92, '#8a5a30')
    x = .7                                                                                           # spitse dakkapel
    planken(x - 1.35, x + 1.35, -.35, 4.3, lambda q: 7.15 - 1.55 * abs(q - x), h2, .27)
    zadeldak(x, -.95, 3.2, 1.85, 7.25, 4.65, dik=.36)
    raam(x, -.45, 5.45, .85, .90, kozijn='#fbf7f0')
    schoorsteen(3.4, 3.2, 7.4, 1.5)
    huis(-8.0, 4.2, 6, 2.6, 4.7, muur='#a39b90', hout=('#7a644e', '#6d5945', '#85705a'), y=2.4, over=.7, voor=.9, hout_vanaf=1.15, dik=.5)   # oude schuur
    blok((-8.0, 2.28, 1.2), (1.8, .12, 2.3), '#5f4c3a')
    for s in (-1, 1):
        blok((-8.0, 2.20, 1.2), (.14, .05, 2.6), '#85705a', (0, s * 37, 0))
    huis(8.4, 3.0, 4, 2.0, 3.7, muur='#9a6a3c', y=1.2, over=.6, voor=.8, hout_vanaf=.2, dik=.42)       # houten huisje
    raam(8.4, 1.08, 1.4, .8, .8)
    hek(-6.4, -1.4, -3.4, 0, .85, sneeuw=True, stap=.5)
    hek(3.6, 7.6, -3.4, 0, .85, sneeuw=True, stap=.5)
    klaar(a, (.2, -21.5, 3.3), (.2, 0, 4.9), 38)


def petershof(a):
    """Hotel Lindenhof, in de serie Hotel Petershof: groot wit chalet met roodbruine balkons, klokkentorentje en dampend buitenbad."""
    begin()
    omgeving(bomen=[(9.8, 8, 9), (-10.4, 8, 9)], helling=.16, bos=36, bos_x=(-28, 28), bos_y=(20, 36), top=(84, 185, 62, 4), vlakte=15)
    br = ('#8f4a2a', '#9a5230', '#84421f')
    wit = '#f8f3e8'
    huis(-.6, 10.6, 8, 6.2, 9.0, muur=wit, hout=br, over=1.3, voor=1.7, dik=.55, rand=6.3, hout_vanaf=6.0)
    for z in (1.35, 3.95):
        for q in (-4.1, -2.0, 2.0, 4.1):
            raam(-.6 + q, -.04, z, 1.0, 1.15 if z < 2 else 1.35, kozijn='#6b3f1f', sneeuw=z < 2)
    raam(-.6, -.04, 3.95, 1.0, 1.35, kozijn='#6b3f1f', sneeuw=False)
    blok((-.6, -.10, 1.15), (1.9, .14, 2.3), '#6b3f1f')
    blok((-.6, -.18, 1.15), (1.55, .08, 2.05), RAAM, gloei=1.2)
    blok((-.6, -.24, 1.15), (.08, .06, 2.05), '#6b3f1f')
    balkon(-5.9, 4.7, -1.15, 2.72, .95, br)
    balkon(-5.3, 4.1, -1.15, 5.28, .90, br)
    for q in (-2.2, 0, 2.2):
        raam(-.6 + q, -.14, 6.72, .85, .95, kozijn='#6b3f1f', sneeuw=False)
    blok((-.6, 1.2, 9.6), (1.0, 1.0, 1.2), br[0])                                                      # klokkentorentje
    for s in (-1, 1):
        blok((-.6 + s * .42, .72, 10.5), (.13, .13, .9), br[1])
    draaivorm((-.6, 1.2, 10.4), [(.22, 0), (.18, .30), (.08, .42)], '#d9a92e', 16)
    mesh([(-1.35, .45, 10.95), (.15, .45, 10.95), (.15, 1.95, 10.95), (-1.35, 1.95, 10.95), (-.6, 1.2, 12.3)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], SNEEUW)
    naambord('Hotel Lindenhof', (-.6, -1.34, 2.36), 5.0, .78, .78)
    blok((6.8, -2.6, .22), (4.6, 3.4, .45), '#a39b90', rond=.05)                                      # dampend bad
    blok((6.8, -2.6, .46), (3.9, 2.7, .05), '#4fb3cf', gloei=.35)
    for i, (x, y, r) in enumerate(((5.6, -2.4, .34), (6.6, -2.0, .46), (7.6, -2.5, .38), (6.2, -2.1, .30), (7.1, -1.9, .40))):
        bol((x, y, .85 + .30 * (i % 3)), (r * 1.2, r * .6, r), '#eef3f8', n=14)
    for i, (x, y, h) in enumerate(((-9.0, 1, 8.5), (-7.9, 4, 9.5), (7.6, 5, 9.0))):
        lariks(x, y, 0, h, i)
    skis(2.7, -.45, 0, 4)
    klaar(a, (0, -23, 3.4), (.2, 0, 5.8), 38)


def brandalm(a):
    """De Brandalm uit brandalm.py, met leesbare letters op het naambord."""
    echt = _brandalm.letters
    _brandalm.letters = lambda t, c, h, k, font=None, **kw: echt(t, c, h * .86, k, font='AlegreyaSC-Bold.ttf', **kw)
    _brandalm.buiten(a)


def zuidwand(y, x0, x1, kam, voet, zaad=1.7, diep=20):
    massief(y, x0, x1, kam, voet, diep=diep, n=150, m=60, zaad=zaad, rots=('#a39a90', '#b5aa9c', '#8b8580', '#a39a90', '#e4e9f2'))


BAAN = (9., -4., 15.), (-13.5, 62, 57)                                                                 # kabel: van hoog boven de kijker naar het bergstation


def baan(a):
    """De zuidwand van de Dachstein met het bergstation bovenop; de kabel loopt er zonder een enkele mast naartoe."""
    begin()
    vlak(-60, 60, -20, 60, lambda x, y: -14 + .10 * (y + 20) + 1.2 * ruis(x, y, 8), n=140)
    rng = np.random.default_rng(6)
    for i in range(110):
        x, y = -40 + 80 * rng.random(), 6 + 46 * rng.random()
        spar(x, y, -14 + .10 * (y + 20) + 1.2 * ruis(x, y, 8) - .3, 5 + 4 * rng.random(), i)
    kam = lambda x: 58 + 9 * math.exp(-((x - 16) / 9) ** 2) + 3 * math.exp(-((x + 32) / 8) ** 2) + 3.0 * ruis(x, 0, 4, 2) - .10 * abs(x) + 1.5 * math.exp(-((x + 12) / 9) ** 2)
    zuidwand(52, -75, 75, kam, -10, diep=16)
    x, y, z = -13.5, 64, 53
    blok((x, y, z + 2.2), (10.5, 6, 4.6), '#5b626a', rond=.2)                                           # bergstation op de kam
    for i in range(6):
        blok((x - 4.2 + 1.68 * i, y - 3.05, z + 2.7), (1.35, .15, 2.0), RAAM, gloei=1.1)
    blok((x, y, z + 4.8), (11.0, 6.6, .7), SNEEUW, rond=.3)
    blok((x + 6.6, y, z + 1.6), (4.4, 5, 3.2), '#eceff2', rond=.15)
    blok((x + 6.6, y, z + 3.45), (4.8, 5.4, .5), SNEEUW, rond=.2)
    p, q = (Vector(v) for v in BAAN)
    for d in (-.35, .35):
        buis(p + (p - q) * .06 + Vector((d, 0, 0)), q + Vector((d, 0, 0)), .055, '#26262c', .12, n=6)
    klaar(a, (0, -20, -1.0), (0, 40, 24), 44)
    from bpy_extras.object_utils import world_to_camera_view as w
    for u in (0, .05, .1, .15, .2, .3, .4, .6, 1.):
        r = w(bpy.context.scene, bpy.context.scene.camera, p + (q - p) * u)
        print('kabel', u, round(r.x, 3), round(1 - r.y, 3))


def cabine(a):
    """Ovale gele cabine met een open balkon op het dak: Onkel staat erachter (de laag eronder), het hek en de ophanging komen ervoor."""
    begin()
    ge, bl = '#f7c81e', '#234a78'
    blok((0, 0, 1.35), (4.8, 1.8, 2.7), ge, rond=.80)
    blok((0, -.86, 1.62), (4.0, .16, 1.15), '#a9cbd6', rond=.07)
    for i in (-1.2, 0, 1.2):
        blok((i, -.95, 1.62), (.11, .08, 1.15), ge)
    blok((0, -.90, .78), (4.2, .10, .20), bl)
    blok((0, 0, 2.80), (4.5, 1.7, .22), GRAF, rond=.06)
    n = 15                                                                                           # hek van het dakbalkon
    for i in range(n + 1):
        blok((-2.15 + 4.3 * i / n, -.80, 3.40), (.055, .05, 1.05), '#dfe4ea')
    for z in (3.02, 3.92):
        blok((0, -.82, z), (4.4, .09, .10), '#eef2f5', rond=.03)
    for s in (-1, 1):
        blok((s * .30 + 1.35, -.62, 5.0), (.15, .15, 4.4), bl, (0, -s * 5, 0))                              # ophanging
    blok((1.35, -.62, 7.15), (2.6, .36, .34), bl, rond=.08)
    for q in (-1.0, -.35, .35, 1.0):
        buis((1.35 + q, -.90, 7.42), (1.35 + q, -.50, 7.42), .21, GRAF, n=18)
    los(a, 1150, 1700, (.25, -24, 3.85), (.25, 0, 3.85), 13.2)


def afgrond(voet=-70, ver=True):
    """Diep dal met bos en mist onder de brug."""
    vlak(-160, 160, 10, 170, lambda x, y: voet + 7 * ruis(x, y, 22) + abs(x) * .10, n=110, k='#ccd8ea')
    rng = np.random.default_rng(5)
    for i in range(170):
        x, y = -75 + 150 * rng.random(), 30 + 100 * rng.random()
        spar(x, y, voet + 7 * ruis(x, y, 22) + abs(x) * .10 - .5, 5 + 3 * rng.random(), i)
    if ver:
        dachstein(175, 420, 22, voet)


def rotsblok(x, y, z, b, d, h, zaad=1, kl=('#a39a90', '#b5aa9c', '#8b8580')):
    """Steile rotszuil met een besneeuwde kop op hoogte z."""
    n, m = 44, 46
    V, F, K = [], [], []
    rng = np.random.default_rng(zaad)
    for j in range(m + 1):
        u = j / m
        for i in range(n):
            t = 2 * math.pi * i / n
            r = 1 + .30 * (1 - u) + .26 * ruis(math.cos(t) * 2 + zaad, math.sin(t) * 2 + u * h / 3, 1.1, zaad) + .10 * rng.random() * (j < m)
            V.append((x + b * r * math.cos(t), y + d * r * math.sin(t), z - h * (1 - u) + (.4 * ruis(i, zaad, 3) if j < m else 0)))
    V.append((x, y, z + .25))
    for j in range(m):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
            K.append(0 if j > m - 2 or rng.random() < .10 else 1 + int(rng.integers(3)))
    for i in range(n):
        F.append((m * n + i, m * n + (i + 1) % n, (m + 1) * n))
        K.append(0)
    mesh(V, F, [SNEEUW, *kl], K)


def brug(a):
    """De Hängebrücke van voren: smal dek met netten van staaldraad, eronder het diepe dal, erachter de rotswand."""
    begin()
    afgrond(ver=False)
    zak = lambda y: -1.5 * (1 - ((y - 32) / 36) ** 2) + 1.5 * (1 - (36 / 36) ** 2) if False else -1.9 * (1 - ((y - 32) / 36.) ** 2)
    n = 78
    for i in range(n):                                                                               # houten dek
        y = -4.6 + .92 * i
        blok((0, y, zak(y) - zak(0) - .05), (1.10, .86, .07), ('#b98a57', '#c49663', '#ad7e4c')[i % 3])
    ys = [-4.6 + 2.4 * i for i in range(30)]
    st = '#8d959c'
    for s in (-1, 1):
        for p, q in zip(ys, ys[1:]):
            zp, zq = zak(p) - zak(0), zak(q) - zak(0)
            for h, r in ((1.14, .035), (.0, .03), (.28, .010), (.56, .010), (.84, .010)):
                buis((s * .60, p, zp + h), (s * .60, q, zq + h), r, st if h else GRAF, n=6)
            for k in range(3):
                y = p + (q - p) * k / 3
                z = zak(y) - zak(0)
                buis((s * .60, y, z), (s * .60, y, z + 1.14), .014, st, n=5)
    z = zak(68) - zak(0)
    kam = lambda x: z + 16 + 10 * math.exp(-((x + 14) / 10) ** 2) + 3 * ruis(x, 0, 5, 3) - .05 * abs(x)
    zuidwand(69, -120, 120, kam, -75, zaad=4.1, diep=14)
    blok((0, 68.4, z + 1.4), (3.2, 1.0, 3.0), '#5b626a')
    blok((0, 67.8, z + 1.2), (1.6, .3, 2.4), '#2b2b31')
    klaar(a, (0, -4.0, 1.75), (0, 6, 1.70), 37)


BZ = 11.0                                                                                             # halve lengte van de brug in brugzij


def _zijbrug(voorkant):
    zak = lambda x: -.8 * (1 - ((x - BZ + 4.4) / BZ) ** 2)                                                 # begint links aan de rots en loopt rechts uit beeld
    y = -.45 if voorkant else .45
    n = 24
    for i in range(n):
        p, q = -4.4 + 2 * BZ * i / n, -4.4 + 2 * BZ * (i + 1) / n
        for h, r in ((1.05, .05), (.0, .045), (.35, .014), (.70, .014)):
            buis((p, y, zak(p) + h), (q, y, zak(q) + h), r, '#6d7680' if h else GRAF, n=6)
        for k in range(2):
            x = p + (q - p) * k / 2
            buis((x, y, zak(x)), (x, y, zak(x) + 1.05), .018, '#6d7680', n=5)
        if voorkant:
            blok(((p + q) / 2, y - .02, zak((p + q) / 2) - .08), (q - p + .02, .10, .16), '#a87a48', (0, -math.degrees(math.atan2(zak(q) - zak(p), q - p)), 0))
        else:
            blok(((p + q) / 2, 0, zak((p + q) / 2) - .06), (q - p + .02, .95, .10), '#b98a57', (0, -math.degrees(math.atan2(zak(q) - zak(p), q - p)), 0))


ZIJCAM = (.3, -18, 2.4), (.3, 0, -2.0), 36


def brugzij(a):
    """De Hängebrücke van opzij: links en rechts de rots, eronder niets dan lucht."""
    begin()
    afgrond()
    rotsblok(-7.4, 1.0, .05, 2.9, 2.6, 34, 3)
    for q in (-.5, .5):
        blok((-4.4, q, .5), (.18, .18, 1.7), GRAF)
    _zijbrug(False)
    camera(*ZIJCAM)
    zon((.55, .62, -.56), 3.6)
    schilder_af(a.uit, 1350, 2400, True, a.deel, a.samples)


def brughek(a):
    """Het voorste net van de brug als losse laag, op dezelfde plek als in brugzij."""
    begin()
    _zijbrug(True)
    camera(*ZIJCAM)
    zon((.55, .62, -.56), 3.6)
    schilder_af(a.uit, 1350, 2400, False, a.deel, a.samples, licht_wit=True)


def treppe(a):
    """Treppe ins Nichts: veertien treden naar beneden naar een glazen platform boven de afgrond."""
    begin()
    afgrond(-70)
    st, gl = '#8d959c', '#bfe0ec'
    X, B = -.75, 1.25                                                                                # trap links van het midden
    for i in range(14):
        z, y = .19 * (i + 1), 1.15 + .34 * i
        blok((X, y, z - .03), (B, .33, .07), '#c4ccd3')
        blok((X, y - .16, z - .10), (B, .03, .17), '#7a838c')
        blok((X, y + .03, z + .04), (B - .1, .22, .05), SNEEUW, rond=.02)
    top_, yt = .19 * 14, 1.15 + .34 * 14
    for s in (-1, 1):
        x = X + s * (B / 2 + .05)
        buis((x, .95, 1.10), (x, yt, top_ + 1.10), .045, st, n=8)
        buis((x, .95, .05), (x, yt, top_ - .05), .06, st, n=8)
        for i in range(6):
            y = 1.15 + (yt - 1.15) * i / 5
            z = .19 + (top_ - .19) * i / 5
            buis((x, y, z - .15), (x, y, z + 1.08), .03, st, n=8)
    w = 1.85                                                                                         # glazen platform
    blok((0, 0, -.04), (2 * w, 2.0, .07), gl, gloei=.12)
    for y in (-1.0, 1.0):
        blok((0, y, -.06), (2 * w + .12, .12, .16), st)
    for x in (-w, 0, w):
        blok((x, 0, -.06), (.10, 2.0, .15), st)
    for s in (-1, 1):
        blok((s * w, 0, .62), (.05, 2.0, 1.15), gl)
        blok((s * w, 0, 1.22), (.09, 2.1, .08), st)
    blok((.80, 1.0, .62), (2.1, .05, 1.15), gl)
    blok((.80, 1.0, 1.22), (2.1, .09, .08), st)
    for s in (-1, 1):
        buis((s * w * .8, .9, -.1), (s * .9, 5.2, -4.5), .09, st, n=10)
    rotsblok(X + .4, 9.4, top_ - .25, 3.0, 2.6, 40, 5)
    blok((X, 6.6, top_ - .02), (2.6, 2.2, .12), '#c4ccd3')
    klaar(a, (.35, -5.2, 2.05), (.05, 2, 1.55), 40)


def top(a):
    """Uitzicht op de gletsjer: de Hoher Dachstein met zijn kruis, eronder alleen sneeuw en licht."""
    begin()

    def grond(x, y):
        return .10 * ruis(x, y, 1.3) + .25 * ruis(x, y, 5, 2) + max(0, y - 5) * .10 - max(0, -6 - y) * .05
    vlak(-34, 34, -26, 34, grond, n=220)
    vlak(-140, 140, 30, 96, lambda x, y: 2.2 + (y - 30) * .22 + 1.6 * ruis(x, y, 13), n=90)
    def kam(x):
        return 14 + max(27 * math.exp(-(abs(x - 5) / 11) ** 1.4), 17 * math.exp(-((x + 13) / 9) ** 2), 19 * math.exp(-((x - 21) / 8) ** 2), 14 * math.exp(-((x + 33) / 9) ** 2), 12 * math.exp(-((x - 42) / 10) ** 2)) + 3.2 * ruis(x, 0, 3.6, 5) + 1.2 * ruis(x, 0, 1.3, 8)
    zuidwand(88, -110, 110, kam, 8, zaad=2.9, diep=18)
    z = kam(5) + .3
    blok((5, 104, z - .2), (.40, .40, 5.0), '#d9a92e')
    blok((5, 104, z + 1.1), (2.2, .40, .40), '#d9a92e')
    for x in np.arange(-13.3, 13.4, 1.9):                                                               # houten hek van het uitzichtpunt
        buis((x, 10.0, .2), (x, 10.0, 1.65), .08, OUDHOUT, n=8)
        bol((x, 10.0, 1.68), (.13, .13, .08), SNEEUW, n=10)
    for h in (1.05, 1.5):
        buis((-14, 10.0, h), (14, 10.0, h), .06, OUDHOUT, n=8)
    klaar(a, (0, -18, 2.8), (0, 0, 5.4), 37)


# ---------- decors van de lange Ramsau-film ----------
def walke(a):
    """De oude Lodenwalke: donkere houten molen op palen aan de beek; het water valt uit houten goten op de raderen."""
    begin()
    beek = lambda x, y: math.exp(-((x - 3.9 - .10 * (y - 1)) / 1.7) ** 4)
    vlak(-34, 34, -26, 60, lambda x, y: .10 * ruis(x, y, 1.1) + .2 * ruis(x, y, 3.4, 3) * (abs(x) > 8) + max(0, y - 8) * .20 - 1.0 * beek(x, y) , n=230)
    rng = np.random.default_rng(12)
    for i in range(60):
        x, y = -28 + 56 * rng.random(), 13 + 26 * rng.random()
        spar(x, y, max(0, y - 8) * .20 - .2, 6 + 4 * rng.random(), i)
    for x, y, h in ((-9.4, 5, 9), (10.2, 6, 9), (-8.0, 10, 9)):
        spar(x, y, 0, h, int(h * 10 + x))
    dachstein(95, 200, 62, 6)
    h = ('#4b3426', '#55392a', '#412c20')
    huis(-1.2, 7.4, 7, 4.1, 7.2, muur=h[0], hout=h, over=1.2, voor=1.5, dik=.65, rand=4.2, hout_vanaf=.4)
    for i in range(14):                                                                              # liggende balken
        blok((-1.2, -.06, .32 + .27 * i), (7.5, .12, .24), h[i % 3])
    for q, z in ((-2.6, 1.7), (-.9, 1.7), (-2.4, 4.75), (0, 4.75), (2.4, 4.75)):
        raam(-1.2 + q, -.16, z, .8, .85, kozijn='#d9cba9', sneeuw=z < 2)
    blok((.9, -.16, 1.15), (1.15, .12, 2.2), '#6b4a30')
    balkon(-4.6, 2.2, -1.2, 3.05, .85, '#7a5537', bloemen=False)
    schoorsteen(.6, 3, 7.0, 1.4)
    for k, y in enumerate((-.6, 1.4)):                                                                # twee waterraderen met een goot erboven
        x, z, r = 3.9, 1.35, 1.75
        for q in (-.42, .42):
            n = 22
            for i in range(n):
                t, u = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                buis((x + r * math.cos(t), y + q, z + r * math.sin(t)), (x + r * math.cos(u), y + q, z + r * math.sin(u)), .10, '#6b4a30', n=7)
            for i in range(4):
                t = math.pi * i / 4 + .2
                buis((x - r * math.cos(t), y + q, z - r * math.sin(t)), (x + r * math.cos(t), y + q, z + r * math.sin(t)), .07, '#7d5a3a', n=7)
        for i in range(16):
            t = 2 * math.pi * i / 16
            blok((x + (r - .1) * math.cos(t), y, z + (r - .1) * math.sin(t)), (.44, .86, .07), '#85603f', (0, -math.degrees(t), 0))
        blok((x + 2.1, y, z + r + .55), (4.6, .9, .14), '#6b4a30')                                     # goot
        for q in (-.45, .45):
            blok((x + 2.1, y + q, z + r + .75), (4.6, .10, .42), '#7d5a3a')
            blok((x + 2.1, y + q, z + r + 1.0), (4.6, .20, .12), SNEEUW, rond=.05)
        buis((x + 3.6, y, -.6), (x + 3.6, y, z + r + .5), .13, '#5a3f2a')
        for j in range(5):                                                                            # vallend water
            for i in range(9):
                u = i / 9
                buis((x + .1 + .75 * u ** .5, y - .32 + .16 * j, z + r + .60 - 3.3 * u ** 1.6), (x + .1 + .75 * ((i + 1) / 9) ** .5, y - .32 + .16 * j, z + r + .60 - 3.3 * ((i + 1) / 9) ** 1.6), .085, ('#cfe6f0', '#a9d0e2')[(i + j) % 2], n=6, gloei=.15)
    vlak(1.9, 6.6, -20, 5, lambda x, y: -.42 + .03 * ruis(x, y, .7), k='#7fb4cd', n=60)
    for i in range(16):
        bol((2.2 + (i % 2) * 3.7 + .3 * rng.random(), -12 + 1.05 * i, -.18), (.5, .42, .30), ('#a39a90', '#8b8580', SNEEUW)[i % 3], n=12)
    klaar(a, (-.4, -21, 3.3), (.3, 0, 4.7), 38)


def rittisstadl(a):
    """Rittisstadl op de Rittisberg: licht houten hut onder een flauw dak, breed terras; erachter het lange houten bergstation en de Dachstein."""
    begin()
    omgeving(bomen=[(-9.8, 8, 8), (9.6, 5, 8), (8.4, 11, 9)], helling=.08, bos=34, bos_x=(-28, 28), bos_y=(22, 36), top=(82, 190, 64, 4), vlakte=16)
    st = ('#c98a45', '#d39a55', '#bd7d3a')
    blok((3.4, 12.5, 2.9), (13.5, 4.5, 3.4), st[0])                                                     # bergstation
    for i in range(45):
        blok((-3.2 + .30 * i, 10.2, 2.9), (.24, .08, 3.4), st[i % 3])
    blok((3.4, 10.10, 3.1), (10.5, .10, .80), '#3b3f46')
    blok((3.4, 12.3, 4.85), (14.4, 5.4, .55), SNEEUW, rond=.2)
    huis(-1.0, 9.0, 7, 2.7, 4.9, muur=st[2], hout=st, over=1.2, voor=1.6, dik=.55, rand=2.9, hout_vanaf=.3)
    for x in (-4.4, -2.9, .9, 2.4):
        raam(x, -.10, 1.55, 1.05, 1.0)
    for x in (-1.9, -.1):
        raam(x, -.12, 3.65, .8, .75)
    blok((-1.0, -.14, 1.15), (1.2, .12, 2.2), '#7a4a22')
    blok((-1.0, -.22, 1.55), (.75, .05, 1.0), RAAM, gloei=1.2)
    naambord('Rittisstadl', (-1.0, -.50, 2.78), 4.6, .92, .98)
    schoorsteen(1.8, 3, 4.9, 1.2)
    terras(-6.6, 5.0, -4.4, -.3, .32, kl='#c49663', wand='#7d5a3a', rail=False)
    for x in (-5.0, -2.4, 1.0, 3.6):
        tafel(x, -2.6, .32)
    for x, kl in ((-5.2, (ROOD, '#fbf7f0')), (3.2, ('#2f7a45', '#fbf7f0'))):
        parasol(x, -2.2, .32, kl, 2.6, 1.4)
    vlaggenmast(6.3, -1.4, 0, 6.6, (ROOD, '#fbf7f0', ROOD), b=.95, hang=2.6)
    for i, x in enumerate((-7.6, -7.2, -6.8)):                                                          # langlaufski's in de sneeuw
        for q in (0, .12):
            blok((x + q, -4.6, 1.0), (.06, .03, 2.1), (ROOD, '#2f6fb3', '#f0b62e')[i], (-7, 0, i * 2 - 2))
    klaar(a, (-.3, -21.5, 3.3), (-.3, 0, 4.4), 38)


def halseralm(a):
    """Halseralm: bijna zwart oud hout onder een groot scheef sneeuwdak, dikke gemetselde schoorsteen, kale berk ervoor."""
    begin()
    omgeving(bomen=[(-10.0, 8, 9), (10.2, 9, 9)], helling=.14, bos=30, bos_x=(-28, 28), bos_y=(20, 34), top=(84, 185, 60, 4), vlakte=15)
    h = ('#3f2d23', '#4a3529', '#35251c')
    huis(-6.2, 5.4, 5, 2.3, 4.0, muur=h[1], hout=h, y=2.6, over=.8, voor=1.0, dik=.55, hout_vanaf=.2, zaad=3)       # schuur
    blok((-6.2, 2.45, 1.0), (1.9, .12, 1.9), '#5b4433')
    huis(.9, 9.4, 7, 3.1, 6.6, muur=h[0], hout=h, over=1.2, voor=1.5, dik=.75, rand=3.2, hout_vanaf=.3)
    for i in range(11):
        blok((.9, -.07, .30 + .27 * i), (9.5, .13, .23), h[i % 3])
    for x in (-2.5, -.9, 2.8, 4.2):
        raam(x, -.18, 1.65, .85, .85, kozijn='#cbb48a')
    for x in (-.4, 2.2):
        raam(x, -.14, 4.45, .85, .95, kozijn='#cbb48a')
    blok((.95, -.18, 1.1), (1.2, .12, 2.1), '#7a5232')
    hart(.95, -.27, 1.5, .16, .05, '#2b1d15')
    hek(-1.2, 3.0, -.55, 3.25, h=.7, kl='#6a4a33', dicht=True)
    naambord('Halseralm', (.95, -.60, 2.86), 4.3, .92, .98)
    schoorsteen(2.7, 3, 6.0, 2.3, '#a39a90')
    for i, (q, r) in enumerate(((.05, .45), (.30, .60), (.75, .75))):                                      # rook van de houtoven
        bol((2.7 + q, 3, 9.2 + .75 * i), (r, r * .7, r * .8), '#e9edf3', n=14)
    for x in (-2.6, 4.5):
        tafel(x, -2.6, 0)
    for i in range(9):                                                                               # brandhout
        for j in range(3):
            buis((5.95 + .02 * j, -1.0 + .0 * i, .22 + .30 * j), (5.95 + .02 * j, -1.02, .22 + .30 * j), .01, OUDHOUT)
            buis((-4.3 + .28 * (i % 5), -.9, .18 + .26 * j), (-4.3 + .28 * (i % 5), -.35, .18 + .26 * j), .13, ('#b98a57', '#a87a48')[(i + j) % 2], n=10)
    rng = np.random.default_rng(3)                                                                   # berk
    x, y = 7.6, -1.2
    buis((x, y, -.2), (x + .2, y, 6.8), .17, '#e9e4da', .05, n=10)
    for i in range(8):
        blok((x + .02 + .02 * i, y - .13, .6 + .7 * i), (.22, .06, .10), '#3a3432')
    for i in range(16):
        z, t = 2.6 + 4 * rng.random(), 6.28 * rng.random()
        L = 1.2 + .8 * rng.random()
        p, q = (x + .1, y, z), (x + .1 + L * math.cos(t), y + .5 * L * math.sin(t), z + .7)
        buis(p, q, .045, '#b9b0a4', .02, n=6)
        buis(q, (q[0] + .15 * math.cos(t), q[1], q[2] - 1.0), .02, '#8a7f74', .01, n=5)
    klaar(a, (.1, -21.5, 3.3), (.1, 0, 4.7), 38)


def stadion(a):
    """Het WM-stadion: lang rood gebouw met vensterband, vlaggen en een vlak veld met loipes ervoor; de Dachstein erachter."""
    begin()
    groef = lambda x, y: -.16 * sum(math.exp(-((y - q) / .10) ** 2) for q in (-3.2, -3.75, -5.2, -5.75))
    vlak(-34, 34, -26, 60, lambda x, y: .03 * ruis(x, y, 2.4) + max(0, y - 14) * .16 + groef(x, y), n=330, pad=lambda x, y: .35 * (.5 + .5 * math.sin(y * 9)) * (y < 6))
    rng = np.random.default_rng(6)
    for i in range(70):
        x, y = -32 + 64 * rng.random(), 19 + 18 * rng.random()
        spar(x, y, (y - 14) * .16 - .2, 6 + 4 * rng.random(), i)
    dachstein(90, 200, 66, 4)
    R, D = '#a5312b', '#8c2621'
    blok((1.0, 9.0, 2.3), (15, 5, 4.6), R)
    for i in range(50):
        blok((-6.35 + .30 * i, 6.46, 2.3), (.24, .06, 4.6), (R, D, R)[i % 3])
    blok((1.0, 6.40, 2.55), (13.6, .10, 1.05), '#3b3f46')
    for i in range(12):
        blok((-5.2 + 1.13 * i, 6.33, 2.55), (.95, .06, .88), RAAM, gloei=.8)
    letters('WM-Stadion Ramsau', (-.7, 6.30, 3.72), 1.0, '#fbf7f0', font='AlegreyaSC-Bold.ttf', diep=.03)
    blok((1.0, 8.9, 4.85), (15.8, 5.8, .55), SNEEUW, rond=.2)
    for i, b in enumerate(((ROOD, '#fbf7f0', ROOD), ('#ba1f2e', '#f4f4f4', '#21468b'), ('#2b2b31', '#d2302c', '#f0c22c'), ('#2f7a45', '#fbf7f0'), ('#2f6fb3', '#f0c22c'))):
        x = -7.4 + 1.3 * i + (8.6 if i > 1 else 0)
        vlaggenmast(x, 3.4, 0, 6.0, b, b=.8, hang=2.3)
    n = 24                                                                                           # hekwerk
    for i in range(n + 1):
        x = -13 + 26 * i / n
        buis((x, 2.2, 0), (x, 2.2, 1.15), .04, '#5a5f66', n=6)
    blok((0, 2.2, .70), (26, .06, .75), '#f0c22c')
    blok((0, 2.2, 1.12), (26, .10, .08), SNEEUW)
    klaar(a, (0, -20, 3.2), (0, 0, 4.6), 38)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('wat')
    p.add_argument('uit')
    p.add_argument('--deel', type=float, default=1.)
    p.add_argument('--samples', type=int, default=20)
    a = p.parse_args()
    globals()[a.wat](a)
