"""Decors van de Reiteralm op kerstdag, nagebouwd naar foto's van de echte plekken (de foto's zelf staan niet in de repo).

  python decors3d/reiteralm.py <decor> <uit.jpg> [--deel .4]
decors: muehlstodl, steireralm, lena, herz, gasselhoeh, piste1, eiskar, reiteralmhuette, hochalm, rodelbaan, finale, mulde, schnepfn, herzerl, edelweiss, bankwirt, sautrog, schirmbar
losse dingen (png): silverjet (gondel met open raam), kipferl1, traktor, slee, schaumrol
Voor avond (muehlstodl, rodelbaan, sautrog, schirmbar) gebruikt maak.py "nacht"; gele ramen en lampjes blijven branden.
"""
import planai
from planai import *
from kerst import boom as kerstboom, pakje

WARM = ('#a8602c', '#b56c34', '#985525')
BLANK = ('#dda963', '#e6b571', '#d29d56')
OUD = ('#6f4727', '#7b502e', '#644022')
GEEL = '#ffd873'


# ---------- kerst buiten ----------
def lichtjes(x0, x1, y, z, door=.3, z1=None):
    """Lichtsnoer met gele lampjes; z1 = hoogte aan het andere eind."""
    z1 = z if z1 is None else z1
    n = max(6, int(math.hypot(x1 - x0, z1 - z) / .42))
    P = [(x0 + (x1 - x0) * i / n, y, z + (z1 - z) * i / n - door * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    for p, q in zip(P, P[1:]):
        buis(p, q, .018, '#2f4a34', n=5)
    for p in P:
        bol((p[0], p[1] - .04, p[2] - .07), .085, GEEL, gloei=4, n=10)


def dakrand(x, y, half, nok, rand):
    """Lichtjes langs de twee schuine dakranden."""
    lichtjes(x - half + .2, x, y, rand + .02, 0, nok - .08)
    lichtjes(x, x + half - .2, y, nok - .08, 0, rand + .02)


def krans(x, y, z, r=.42):
    rng = np.random.default_rng(5)
    for i in range(70):
        t = 6.283 * i / 70
        a, b = (r + .10 * rng.normal()) * math.cos(t), (r + .10 * rng.normal()) * math.sin(t)
        buis((x + r * math.cos(t), y, z + r * math.sin(t)), (x + a, y - .10, z + b), .05, ('#1f5f3a', '#27704a', '#1a5232')[i % 3], .01, n=6)
    for i in range(7):
        t = 6.283 * i / 7
        bol((x + r * math.cos(t), y - .13, z + r * math.sin(t)), .06, ROOD, n=10)
    for s in (-1, 1):
        bol((x + s * .13, y - .14, z - r), (.14, .05, .10), ROOD, n=12)


def feest(x, y, z=0, h=2.6, zaad=3):
    """Kerstboom buiten met pakjes eronder."""
    kerstboom(x, y, z, h, zaad)
    pakje(x - .62, y - .55, z, .44, .4, .34, ROOD, '#e8b23a')
    pakje(x + .50, y - .60, z, .5, .4, .28, '#2f7a48', '#f6efe0')


def ligstoel(x, y, z, kl, draai=0):
    c, s = math.cos(math.radians(draai)), math.sin(math.radians(draai))
    p = lambda a, b, h: (x + a * c - b * s, y + a * s + b * c, z + h)
    for a in (-.36, .36):
        buis(p(a, -.75, .08), p(a, .62, 1.12), .035, LICHTHOUT, n=8)
        buis(p(a, .45, .05), p(a, -.55, .62), .035, LICHTHOUT, n=8)
    for i in range(6):
        a0, a1 = -.33 + .11 * i, -.33 + .11 * (i + 1)
        P = [(-.66, .20), (-.2, .24), (.18, .55), (.58, 1.08)]
        for (b0, h0), (b1, h1) in zip(P, P[1:]):
            mesh([p(a0, b0, h0), p(a1, b0, h0), p(a1, b1, h1), p(a0, b1, h1)], [(0, 1, 2, 3)], kl if i % 2 else '#fbf7f0')


def vacht(x, y, z, b=.8, kl='#f7f1e6', zaad=0):
    """Schapenvacht over een bank."""
    rng = np.random.default_rng(zaad)
    for i in range(16):
        bol((x + b * (rng.random() - .5), y - .06 * rng.random(), z - .30 * rng.random()), (.15, .10, .13), kl, n=10)


def hart(x, y, z, s, r, kl, dik=.0):
    """Gesloten hart als buis; s = halve breedte."""
    n = 44
    P = []
    for i in range(n):
        t = 6.283 * i / n
        P.append((x + s * math.sin(t) ** 3, y, z + s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16))
    for p, q in zip(P, P[1:] + P[:1]):
        buis(p, q, r, kl, n=10)
    return P


def bergbaan(x0, y0, z0, x1, y1, z1, n=3, kl='#2b2b33', g=None):
    """Gondelbaan de berg op."""
    for dx in (-.7, .7):
        buis((x0 + dx, y0, z0), (x1 + dx, y1, z1), .035, '#2b2b31', n=6)
    for i in range(n):
        u, dx = (i + .4) / n, (-.7, .7)[i % 2]
        x, y, z = x0 + (x1 - x0) * u + dx, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u
        buis((x, y, z), (x, y, z - .8), .05, '#aeb6be', n=8)
        blok((x, y, z - 1.8), (1.75, 1.5, 1.95), kl, rond=.26)
        blok((x, y - .72, z - 1.6), (1.35, .12, .9), '#a9cbd6', rond=.05)
        blok((x, y - .77, z - 2.4), (1.1, .06, .2), '#f7c81e')
    for u in (.3, .75):
        x, y, z = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u
        buis((x, y, (g(x, y) if g else 0) - .2), (x, y, z), .16, '#8d959c', .11, n=10)
        blok((x, y, z + .05), (1.9, .2, .16), '#8d959c')


def rondebar(x, y, r, h, dak, wand=LICHTHOUT, z=0, punt=1.6, ramen=9):
    """Ronde schirmbar: houten wand met ramen en een kegeldak in banen (dak = lijst kleuren)."""
    draaivorm((x, y, z), [(r, 0), (r, h)], wand, 18)
    for i in range(ramen):
        t = math.pi * (1 + (i + .5) / ramen)
        blok((x + (r + .03) * math.cos(t), y + (r + .03) * math.sin(t), z + h * .62), (.62, .06, h * .42), RAAM, (0, 0, math.degrees(t) + 90), gloei=1.4)
    n = 24
    for k, (r0, z0, r1, z1) in enumerate(((r + .55, h - .35, r + .55, h), (r + .55, h, .1, h + punt))):
        V = [(x + q * math.cos(6.283 * i / n), y + q * math.sin(6.283 * i / n), z + w) for q, w in ((r0, z0), (r1, z1)) for i in range(n)]
        mesh(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [dak[0]] if k == 0 else dak, [0 if k == 0 else (i // 2) % len(dak) for i in range(n)])


# ---------- decors ----------
def muehlstodl(a):
    """Mühlstodl in Gleiming: witte benedenverdieping, blank hout erboven, groot waterrad met ijs; Silver Jet ernaast."""
    begin()
    g = omgeving(bomen=[(-10.5, 8, 8)], helling=.24, bos=46, bos_x=(-26, 26), bos_y=(18, 38), top=(85, 190, 52, 4), vlakte=16,
                 pad=lambda x, y: math.exp(-((x - 6 - .15 * (y - 14)) / 3.4) ** 2) * (y > 12))
    huis(-.6, 8.6, 7.5, 3.0, 6.3, muur='#f4efe4', hout=WARM, over=1.1, voor=1.5, dik=.6, rand=3.1, hout_vanaf=2.7)
    for x in (-3.5, 2.3):
        raam(x, -.08, 1.6, 1.3, 1.2, kozijn='#c98d4c')
        blok((x, -.28, .82), (1.4, .34, .28), LICHTHOUT)
        for i in range(7):
            bol((x - .55 + .18 * i, -.32, 1.04), .13, ('#7d4a86', '#2f6b3f')[i % 2], n=10)
    for x in (-2.3, -.6, 1.1):
        raam(x, -.12, 4.35, 1.0, 1.0, kozijn='#c98d4c')
    blok((-.6, -.10, 1.25), (1.6, .14, 2.45), '#c98d4c')
    for i in range(6):
        blok((-1.15 + .22 * i, -.18, 1.2), (.20, .05, 2.2), BLANK[i % 3])
    blok((-.6, -.23, 1.65), (.5, .05, .5), RAAM, (0, 45, 0), gloei=1.2)
    krans(-.6, -.30, 1.0, .32)
    naambord('Mühlstodl', (-.6, -.42, 2.92), 4.2, .98, 1.02, plank='#f3d9a4')
    for x in (-1.75, .55):
        blok((x, -.28, 2.05), (.26, .26, .40), '#ffdf90', gloei=2.4)
        blok((x, -.28, 2.30), (.36, .36, .08), DONKER)
    dakrand(-.6, -1.62, 5.4, 6.3, 3.1)
    # waterrad links
    cx, cy, cz, R = -6.35, -.6, 2.15, 2.15
    n = 20
    for dy in (-.45, .45):
        for q in (R, R - .42):
            for i in range(n):
                t0, t1 = 6.283 * i / n, 6.283 * (i + 1) / n
                buis((cx + q * math.cos(t0), cy + dy, cz + q * math.sin(t0)), (cx + q * math.cos(t1), cy + dy, cz + q * math.sin(t1)), .10, WARM[i % 3], n=6)
        for i in range(4):
            t = math.pi * i / 4 + .2
            buis((cx - R * math.cos(t), cy + dy, cz - R * math.sin(t)), (cx + R * math.cos(t), cy + dy, cz + R * math.sin(t)), .09, '#8a5426', n=6)
    for i in range(n):
        t = 6.283 * i / n
        blok((cx + (R - .2) * math.cos(t), cy, cz + (R - .2) * math.sin(t)), (.50, .92, .07), '#9a6230', (0, -math.degrees(t), 0))
    buis((cx, cy - .8, cz), (cx, .6, cz), .16, DONKER)
    rng = np.random.default_rng(2)
    for i in range(16):                                                                             # ijspegels en sneeuw
        t = 6.283 * rng.random()
        x, z = cx + (R - .1) * math.cos(t), cz + (R - .1) * math.sin(t)
        buis((x, cy - .55, z), (x, cy - .55, z - .35 - .5 * rng.random()), .07, '#dbe9f8', .005, n=7)
    for i in range(7):
        t = .5 + 2.1 * i / 6
        bol((cx + (R + .05) * math.cos(t), cy, cz + (R + .05) * math.sin(t)), (.42, .55, .15), SNEEUW, n=12)
    # dalstation van de Silver Jet
    blok((8.0, 5.0, 1.7), (5.4, 5, 3.4), '#4a525c')
    blok((8.0, 2.46, 1.35), (4.4, .06, 2.1), '#a9cbd6', gloei=.35)
    for i in range(5):
        blok((5.9 + 1.05 * i, 2.4, 1.35), (.10, .1, 2.2), '#2b2f36')
    blok((8.0, 5.0, 3.75), (6.2, 6, .5), SNEEUW, rond=.2)
    naambord('SILVER JET', (6.35, 2.3, 3.0), 2.5, .62, .62, kl='#fbf7f0', plank='#2b6f96', lijst='#2b2f36')
    bergbaan(7.4, 7, 6.4, 13, 34, 16, 3, g=g)
    feest(3.7, -2.3, 0, 2.2)
    skis(5.6, -2.6, 0, 4)
    klaar(a, (-.6, -22, 3.2), (.2, 0, 4.7), 38)


def steireralm(a):
    """Steireralm: witte benedenverdieping, donker hout erboven, groen-gele schirmbar; Kinderland en de Muldenpiste erachter."""
    begin()
    baan = lambda x, y: math.exp(-((x + 3.5 + .10 * (y - 10)) / 5.2) ** 4)
    rng = np.random.default_rng(4)
    vlak(-34, 34, -26, 60, lambda x, y: (.10 * ruis(x, y, 1.1) + .2 * ruis(x, y, 3.4, 3)) * (0 if abs(x) < 9 and -5 < y < 8 else 1) + max(0, y - 9) * .42 + (1 - baan(x, y)) * max(0, y - 9) * .06, n=230,
         pad=lambda x, y: .5 * baan(x, y) * (y > 9) * (.6 + .4 * math.sin(x * 10)))
    for i in range(90):
        x, y = -30 + 60 * rng.random(), 12 + 40 * rng.random()
        if baan(x, y) < .15:
            spar(x, y, (y - 9) * .47 - .1, 6 + 4 * rng.random(), i)
    dachstein(95, 210, 60, 8)
    huis(-.3, 8.4, 7, 2.6, 5.5, muur='#f4efe4', hout=OUD, over=1.2, voor=1.5, dik=.7, rand=2.8, hout_vanaf=2.5)
    for x in (-3.2, -1.7, 1.2, 2.8):
        raam(x, -.08, 1.45, 1.0, 1.0)
    for x in (-1.6, -.3, 1.0):
        raam(x, -.12, 3.75, .9, .85)
    blok((-.3, -.10, 1.15), (1.2, .12, 2.2), '#8a5426')
    krans(-.3, -.22, 1.45, .34)
    naambord('Steireralm', (-.3, -.42, 2.72), 4.4, .98, 1.02)
    dakrand(-.3, -1.62, 5.4, 5.5, 2.8)
    rondebar(-5.9, -.6, 1.75, 2.1, ('#2f7a45', '#f0c22c'), wand='#c9893f', punt=1.1)
    for x in (2.3, 5.0):
        tafel(x, -2.6, 0)
    for k, kl in enumerate(('#d2302c', '#f0b62e', '#3f8f52', '#2f6fb3')):                             # poort van het Kinderland
        r, n = 1.75 - .19 * k, 14
        for i in range(n):
            t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
            buis((-5.3 + r * math.cos(t0), -5.6, r * 1.15 * math.sin(t0)), (-5.3 + r * math.cos(t1), -5.6, r * 1.15 * math.sin(t1)), .10, kl, n=8)
    for x, kl in ((-3.0, '#2f6fb3'), (-2.3, '#e2762e'), (-1.6, '#3f8f52')):                          # kegels
        draaivorm((x, -5.8, 0), [(.26, 0), (.05, .62), (0, .64)], kl, 14)
    feest(2.0, -4.4, 0, 2.3)
    klaar(a, (-.5, -21, 3.2), (.0, 0, 4.5), 38)


def lena(a):
    """Lena Alm: oud hout, stenen schoorsteen, glazen terras met zware balken en schapenvachten op de banken."""
    begin()
    omgeving(bomen=[(-9, 6, 8), (9, 8, 9)], bos=20, bos_x=(-20, 20), vlakte=13)
    huis(-2.2, 6.6, 7, 3.0, 6.0, muur='#8a5c34', hout=('#9a6d42', '#a97a4c', '#8c6038'), over=1.1, voor=1.5, dik=.6, rand=3.0, hout_vanaf=.4)
    blok((-2.2, -.12, 1.6), (4.6, .06, 1.9), RAAM, gloei=1.1)
    for i in range(5):
        blok((-4.5 + 1.15 * i, -.2, 1.6), (.13, .14, 2.05), '#6b4526')
    for z in (.62, 2.6):
        blok((-2.2, -.2, z), (4.8, .15, .16), '#6b4526')
    raam(-2.2, -.12, 4.3, 1.7, 1.1, kozijn='#6b4526', kruis=(2, 0))
    naambord('Lena Alm', (-2.2, -.42, 3.12), 3.6, .98, 1.02)
    dakrand(-2.2, -1.62, 4.4, 6.0, 3.0)
    rng = np.random.default_rng(3)                                                                   # stenen schoorsteen
    for i in range(3):
        for k in range(15):
            blok((1.75 + .42 * i, .7, .2 + .42 * k), (.40, .9, .39), ('#a39b90', '#8d867c', '#b8afa2', '#7f7a72')[int(rng.integers(4))], rond=.05)
    blok((2.17, .7, 6.6), (1.5, 1.2, .3), SNEEUW, rond=.12)
    for x in (2.9, 6.6):                                                                            # terras onder balken en glas
        for y in (-2.6, .6):
            blok((x, y, 1.6), (.3, .3, 3.2), '#9a6d42')
    for y in (-2.6, .6):
        blok((4.75, y, 3.3), (4.3, .3, .34), '#a97a4c')
    for x in (2.9, 4.1, 5.4, 6.6):
        blok((x, -1.0, 3.55), (.18, 3.8, .18), '#4a525c')
    blok((4.75, -1.0, 3.68), (4.3, 3.8, .06), '#a9cbd6')
    blok((4.75, -.2, 3.84), (4.4, 2.0, .24), SNEEUW, rond=.10)
    lichtjes(2.9, 6.6, -2.8, 3.1, .28)
    for x in (-4.6, -.4, 4.4):
        tafel(x, -3.2, 0)
        vacht(x - .4, -4.1, .62, .7, '#f7f1e6', int(x * 10) % 9)
        vacht(x + .6, -4.1, .62, .6, ('#8a6246', '#f7f1e6')[x > 0], int(x * 10) % 7)
    for i, (x, h) in enumerate(((-5.9, .9), (-5.5, .65), (-6.3, .6))):                              # boomstamkaarsen met rode strik
        buis((x, -5.2 - .2 * i, 0), (x, -5.2 - .2 * i, h), .20, '#6f5236', n=14)
        buis((x, -5.2 - .2 * i, h), (x, -5.2 - .2 * i, h + .02), .17, '#e6c08a', n=14)
        bol((x, -5.2 - .2 * i, h + .12), (.05, .05, .11), '#ffd873', gloei=5, n=10)
        buis((x, -5.2 - .2 * i, h * .5), (x, -5.2 - .2 * i, h * .5 + .09), .22, ROOD, n=14)
    feest(1.3, -4.9, 0, 2.3, 6)
    klaar(a, (0, -21, 3.2), (.1, 0, 4.4), 37)


def herz(a):
    """Steirerherz op de Gasselhöhe, 1860 m: groot dubbel hart van staal, pal voor de Dachstein."""
    begin()

    def grond(x, y):
        return .10 * ruis(x, y, 1.3) + .16 * ruis(x, y, 4, 2) - max(0, y - 7) * .55 - max(0, abs(x) - 9) * .08
    vlak(-34, 34, -26, 36, grond, n=220)
    rng = np.random.default_rng(6)
    for i in range(22):                                                                              # dwergdennen aan de rand
        x, y = -13 + 26 * rng.random(), 5.5 + 5 * rng.random()
        if abs(x) > 4.4:
            spar(x, y, grond(x, y) - .2, 1.6 + 2.2 * rng.random(), i)
    vlak(-170, 170, 45, 130, lambda x, y: -17 + 5 * ruis(x, y, 16) + abs(x) * .05, n=90, k='#dfe6f2')
    for i in range(170):
        x, y = -75 + 150 * rng.random(), 48 + 60 * rng.random()
        spar(x, y, -17 + 5 * ruis(x, y, 16) - .4, 7 + 4 * rng.random(), 40 + i)
    dachstein(120, 260, 74, -8)
    P = hart(0, 1.6, 4.15, 3.35, .13, '#dfe4ea')
    Q = hart(0, 2.3, 4.15, 3.05, .11, '#c3cad3')
    for i in range(0, 44, 4):
        buis(P[i], Q[i], .05, '#aeb6be', n=6)
    for x in (-1.1, 1.1):
        buis((x, 1.9, -.2), (x, 1.9, 2.2), .14, '#aeb6be')
    blok((0, 1.9, .10), (3.6, 1.5, .4), '#8d959c', rond=.05)
    blok((0, 1.9, .34), (3.5, 1.4, .16), SNEEUW, rond=.07)
    for i in range(0, 44):                                                                           # lampjes op het hart
        bol((P[i][0], P[i][1] - .15, P[i][2]), .09, GEEL, gloei=4, n=10)
    for i in range(5):
        t = 6.283 * (.36 + .28 * i / 4)
        bol((3.35 * math.sin(6.283 * (i - 2) / 26) ** 3, 1.6, 4.15 + .40), .01, SNEEUW, n=6)
    klaar(a, (0, -19, 2.9), (0, 0, 4.6), 37)


def gasselhoeh(a):
    """Gasselhöh Hütte: wit gestuukt met blank houten verdieping, balkon onder een breed flauw dak; het bevroren meer ervoor."""
    begin()

    def oever(x, y):
        d = math.hypot((x + 5.0) / 3.6, (y + 6.3) / 1.75)
        return -.32 * (d < 1) + .25 * math.exp(-((d - 1.12) / .14) ** 2)
    omgeving(bomen=[(8.8, 9, 6)], helling=.05, bos=9, bos_x=(-22, 22), bos_y=(17, 32), top=(80, 185, 60, 2), vlakte=14, boomhoogte=(3.5, 6), extra=oever)
    mesh([(-5.0 + 3.45 * math.cos(6.283 * i / 40), -6.3 + 1.65 * math.sin(6.283 * i / 40), -.10) for i in range(40)], [tuple(range(40))], '#a9c9e6')
    for i, (x, y, l, r) in enumerate(((-6.4, -6.5, 1.2, 20), (-4.4, -6.0, 1.5, -12), (-3.4, -6.8, .9, 30), (-5.6, -5.6, 1.0, -25))):
        blok((x, y, -.08), (l, .05, .02), '#e8f2fb', (0, 0, r))
    b, wand = 9.6, 2.9
    blok((-1.2, 3.7, wand / 2), (b, 7, wand), '#f4efe4')
    blok((-1.2, 3.9, 4.1), (b, 6.6, 2.4), BLANK[0])
    top = lambda x: 6.35 - (6.35 - 4.5) * abs(x + 1.2) / 6.2
    planken(-6.0, 3.6, .52, 2.95, lambda x: top(x) - .15, BLANK, .32)
    zadeldak(-1.2, -1.5, 7.6, 6.2, 6.45, 4.55, dik=.45)
    for x in (-5.0, -2.6, .2, 2.6):
        raam(x, .14, 1.35, 1.15, 1.1, kozijn='#2f5a45')
        raam(x, .46, 4.05, 1.15, 1.35, kozijn='#6b3f22', kruis=(1, 0))
    for x in (-5.9, -3.5, -1.2, 1.1, 3.5):
        blok((x, -1.0, 4.1), (.20, .20, 2.3), '#c98d4c')
        blok((x, -.4, 2.84), (.16, 1.5, .16), '#c98d4c')
    blok((-1.2, -.42, 2.95), (b + .2, 1.5, .12), '#c98d4c')
    hek(-6.0, 3.6, -1.1, 3.0, h=.85, kl='#dda963', stap=.26)
    lichtjes(-6.0, 3.6, -1.28, 3.72, .16)
    naambord("Gasselhöh Hütte", (-1.2, -1.24, 2.52), 6.4, .92, .92)
    dakrand(-1.2, -1.62, 6.0, 6.45, 4.55)
    blok((7.0, 4.2, 1.3), (5.0, 5, 2.6), '#7b502e')                                                # laag bijgebouw
    langsdak(4.6, 9.6, 1.6, 6.8, 4.2, 2.6, dik=.4)
    raam(6.2, 1.62, 1.4, 1.1, 1.0)
    raam(8.0, 1.62, 1.4, 1.1, 1.0)
    for x in (.2, 3.4):
        tafel(x, -2.6, 0)
    feest(4.8, -2.4, 0, 2.7, 5)
    skis(-1.6, -2.2, 0, 4, 2)
    klaar(a, (0, -21.5, 3.4), (0, 0, 4.2), 38)


def poortjes(g, l, ys, af=1.9, kl=(ROOD, '#2f6fb3')):
    for k, y in enumerate(ys):
        x = l(y) + (af if k % 2 else -af)
        z, c = g(x, y), kl[k % 2]
        for d in (0, 1.0):
            buis((x + d, y, z - .2), (x + d, y, z + 1.9), .045, c, n=8)
        blok((x + .5, y, z + 1.25), (.95, .04, .85), c)


def piste1(a):
    """Piste 1, de Weltcupstrecke van de Gasselhöhe: breed, met trainingspoortjes en rode netten."""
    begin()

    def v(g, l):
        pistepaal(-3.9, -1.0, g(-3.9, -1.0), 1)
        poortjes(g, l, (6, 13, 20, 28, 37), 2.3)
        for y in np.arange(4, 44, 2.4):                                                              # net aan de rechterkant
            x0, x1 = l(y) + 5.4, l(y + 2.4) + 5.4
            z0, z1 = g(x0, y), g(x1, y + 2.4)
            buis((x0, y, z0 - .2), (x0, y, z0 + 1.9), .05, '#f0c22c', n=8)
            mesh([(x0, y, z0 + .2), (x1, y + 2.4, z1 + .2), (x1, y + 2.4, z1 + 1.7), (x0, y, z0 + 1.7)], [(0, 1, 2, 3)], '#d2382f')
    afdaling(1, 5.0, 36, 7, .21, v)
    klaar(a, (0, -17, 3.6), (0, 0, 4.9), 38)


def eiskar(a):
    """Eiskarhütte: drie donkere houten puntgevels die achter elkaar verspringen, terras vol banken, hoge sparren."""
    begin()
    omgeving(bomen=[(-9.4, 7, 9), (5.6, 10, 10), (8.4, 8, 11), (10.5, 9, 9)], bos=16, bos_x=(-20, 20), vlakte=13)
    roest = ('#94501f', '#a25a26', '#86471a')
    huis(-5.3, 5.2, 6, 3.6, 6.2, muur='#f4efe4', hout=roest, y=3.4, over=.9, voor=1.0, dik=.5, rand=3.7, hout_vanaf=2.2, zaad=2)
    huis(-1.6, 5.6, 6, 3.2, 5.9, muur='#94501f', hout=roest, y=1.7, over=.9, voor=1.1, dik=.5, rand=3.2, hout_vanaf=.3, zaad=3)
    huis(2.9, 6.2, 7, 2.7, 5.2, muur='#94501f', hout=roest, y=0, over=1.0, voor=1.3, dik=.55, rand=2.8, hout_vanaf=.3, zaad=4)
    for x in (-6.3, -4.6):
        raam(x, 3.32, 1.4, .9, .9)
        raam(x, 3.30, 3.6, .9, .9)
    hek(-7.6, -3.2, 2.5, 2.4, h=.7, kl='#a25a26', dicht=True)
    for x in (-2.8, -1.4):
        raam(x, 1.62, 1.6, 1.0, 1.0)
        raam(x, 1.60, 3.5, .9, .9)
    for x in (.7, 2.2, 3.7, 5.2):
        raam(x, -.08, 1.45, 1.05, 1.05)
    for x in (2.2, 3.7):
        raam(x, -.12, 3.75, .85, .8)
    naambord('Eiskarhütte', (2.9, -.36, 2.68), 4.8, .98, 1.02, kl='#fbf0d4', plank='#b8561f', lijst='#6b3413')
    dakrand(2.9, -1.42, 4.1, 5.2, 2.8)
    dakrand(-1.6, .50, 3.7, 5.9, 3.2)
    terras(-6.8, 6.4, -4.2, -.3, .35, kl='#b08a60', wand='#7d5a3a', rail=False)
    for x in (-5.0, -2.3, 1.0, 3.8):
        tafel(x, -2.4, .35)
    feest(-3.8, -4.9, 0, 2.5, 8)
    skis(.2, -4.5, 0, 6, 3)
    klaar(a, (0, -21.5, 3.6), (0, 0, 4.3), 37)


def reiteralmhuette(a):
    """Reiteralmhütte: lage bruine hut midden op de piste, houten vlonder en ligstoelen in de zon."""
    begin()
    omgeving(bomen=[(-10, 9, 9), (9.5, 10, 8)], helling=.26, bos=26, bos_x=(-24, 24), bos_y=(15, 34), top=(85, 190, 62, 4), vlakte=12,
             pad=lambda x, y: .5 * (.6 + .4 * math.sin(x * 11)) * (1 if y < -7 or (y > 9 and x < -2) else 0))
    b = ('#7a4a2a', '#86532f', '#6d4124')
    blok((-.4, 3.2, 1.4), (10.4, 6, 2.8), b[0])
    planken(-5.6, 4.8, .16, .2, 2.8, b, .32)
    langsdak(-5.6, 4.8, -.6, 6.4, 5.0, 2.75, dik=.42, over=.8)
    for x in (-4.6, -3.0, 1.2, 2.7, 4.1):
        raam(x, .06, 1.5, 1.05, 1.05)
    planken(-2.0, .8, -.92, .3, lambda q: 4.55 - .75 * abs(q + .6), b, .28)                          # ingangsgevel
    zadeldak(-.6, -1.6, 2.6, 2.0, 4.75, 3.2, dik=.42)
    blok((-.6, -1.02, 1.25), (1.2, .10, 2.2), '#9a6230')
    krans(-.6, -1.14, 1.55, .32)
    naambord('Reiteralmhütte', (-.6, -1.74, 3.05), 4.6, .90, .90)
    lichtjes(-6.2, -2.4, -.98, 2.74, .16)
    lichtjes(1.2, 5.6, -.98, 2.74, .16)
    terras(-6.6, 5.6, -4.6, -1.2, .3, kl='#c08d56', wand='#7d5230', rail=False)
    for x, d, k in ((-5.6, 14, ROOD), (-4.2, 6, '#2f6fb3'), (-2.8, -4, '#3f8f52'), (1.3, -8, ROOD), (2.8, -14, '#e2a02e')):
        ligstoel(x, -3.1, .33, k, 180 + d)
    schoorsteen(3.0, 3.6, 5.0)
    feest(-2.6, -5.4, 0, 2.3, 9)
    klaar(a, (0, -20.5, 3.4), (0, 0, 4.0), 37)


def hochalm(a):
    """Hochalm: groot donker huis met breed sneeuwdak, wit voorhuisje en een ronde bar met rode rand; vrij zicht op de Dachstein."""
    begin()
    omgeving(bomen=[(-10, 8, 7), (9.6, 8, 8), (7.8, 10, 7)], helling=.02, bos=30, bos_x=(-24, 24), bos_y=(13, 24), top=(80, 185, 62, 2), vlakte=15, boomhoogte=(4, 7))
    huis(1.3, 9.6, 8, 3.4, 6.1, muur='#5b3820', hout=OUD, y=2.6, over=1.3, voor=1.4, dik=.6, rand=3.5, hout_vanaf=.3, zaad=5)
    for x in (-1.4, .4, 2.2, 4.0):
        raam(x, 2.5, 4.05, .9, .8)
    huis(-.4, 5.4, 4, 2.2, 3.7, muur='#f4efe4', hout=OUD, y=-.4, over=.9, voor=1.1, dik=.45, rand=2.3, hout_vanaf=2.0, zaad=6)
    for x in (-2.3, -1.0, 1.4):
        raam(x, -.48, 1.2, .9, .85)
    blok((.25, -.5, 1.0), (1.0, .12, 1.9), '#8a5426')
    krans(.25, -.62, 1.25, .28)
    for x in (4.0, 5.3):
        raam(x, 2.5, 1.6, 1.0, 1.1)
    naambord('Hochalm', (-.4, -1.62, 2.62), 3.4, .92, .98)
    dakrand(1.3, 1.12, 6.1, 6.1, 3.5)
    lichtjes(-3.9, 3.1, -1.62, 2.25, .05)
    rondebar(-5.6, .6, 2.0, 2.0, ('#f3f5fa', '#e6ecf5'), wand='#8a5c34', punt=1.25)
    for i in range(24):                                                                              # rode rand
        t0, t1 = 6.283 * i / 24, 6.283 * (i + 1) / 24
        buis((-5.6 + 2.58 * math.cos(t0), .6 + 2.58 * math.sin(t0), 1.85), (-5.6 + 2.58 * math.cos(t1), .6 + 2.58 * math.sin(t1), 1.85), .16, '#a5242a', n=8)
    for x in (-4.2, -1.2, 1.9):
        tafel(x, -3.2, 0)
    for x in (4.4, 5.7):
        ligstoel(x, -2.6, 0, ROOD, 176)
    feest(3.4, -4.4, 0, 2.4, 11)
    skis(-6.6, -3.4, 0, 5, 1)
    klaar(a, (0, -21.5, 3.6), (0, 0, 4.2), 37)


def rodelbaan(a):
    """De verlichte rodelbaan van de Hochalm: smalle bosweg met lampen (bedoeld voor "nacht")."""
    begin()

    def v(g, l):
        for y in (1, 8, 16, 25, 36):
            for s in (-1, 1):
                x = l(y) + s * 3.2
                z = g(x, y)
                buis((x, y, z - .3), (x, y, z + 3.2), .08, OUDHOUT, n=8)
                blok((x - s * .25, y, z + 3.2), (.7, .10, .10), OUDHOUT)
                blok((x - s * .5, y - .02, z + 2.88), (.34, .34, .42), '#ffdf90', gloei=3)
                blok((x - s * .5, y - .02, z + 3.14), (.5, .5, .10), SNEEUW, rond=.04)
        naambord('RODELBAHN', (-3.1, -2.0, g(-3.1, -2) + 1.5), 2.2, .7, .6)
        buis((-3.1, -1.9, 0), (-3.1, -1.9, 1.3), .07, OUDHOUT)
    planai.afdaling(0, 2.6, 44, 12, .17, v)
    klaar(a, (0, -15, 3.2), (0, 0, 4.2), 38)


def finale(a):
    """Finale Grande, de brede dalafdaling, met een houten bord en kerstbomen langs de kant."""
    begin()

    def v(g, l):
        naambord('Finale Grande', (-2.7, -2.0, g(-2.7, -2) + 1.9), 3.3, .8, .72)
        for x in (-3.9, -1.5):
            buis((x, -1.9, -.2), (x, -1.9, 2.1), .07, OUDHOUT)
        for y, s in ((3, 1), (10, -1), (18, 1), (27, -1)):
            x = l(y) + s * 5.0
            kerstboom(x, y, g(x, y), 3.0, int(y))
    planai.afdaling(0, 5.2, 48, 21, .24, v)
    klaar(a, (0, -17, 3.6), (0, 0, 5.0), 38)


def mulde(a):
    """Muldenpiste: steil en breed, met wedstrijdpoortjes, oranje vlaggetjes en Nederlandse vlaggen."""
    begin()

    def v(g, l):
        poortjes(g, l, (4, 10, 16, 22, 29, 37), 2.1)
        for s in (-1, 1):
            x = l(-1) + s * 3.9
            vlaggenmast(x, -1, g(x, -1), 5.6, ('#ae1c28', '#fbf7f0', '#21468b'), b=1.05, hang=2.2)
        n = 26                                                                                      # oranje slinger over de piste
        P = [(-4.2 + 8.4 * i / n + l(-1), -1, 5.2 + g(0, -1) - 3.2 * (i / n) * (1 - i / n)) for i in range(n + 1)]
        for i, (p, q) in enumerate(zip(P, P[1:])):
            buis(p, q, .02, '#5b3218', n=5)
            mesh([p, q, ((p[0] + q[0]) / 2, -1.02, min(p[2], q[2]) - .42)], [(0, 1, 2)], ('#f07c1d', '#f59a3c')[i % 2])
    afdaling(3, 4.8, 40, 15, .30, v)
    klaar(a, (0, -17, 3.6), (0, 0, 5.4), 38)


def schnepfn(a):
    """Schnepf'n Alm in het huttendorp Almwelt Austria: roodbruine balken, witte ingang en een heel dik sneeuwdak."""
    begin()
    omgeving(bomen=[(-9.6, 7, 9), (9.6, 9, 9)], helling=.18, bos=24, bos_x=(-22, 22), bos_y=(18, 34), top=(80, 180, 60, 4), vlakte=14)
    r = ('#9a4524', '#a85030', '#8b3c1e')
    for x, y, s in ((6.6, 8, 1.), (10.2, 12, 1.1), (-8.4, 11, 1.)):                                    # huisjes van het dorp
        huis(x, 3.6 * s, 4, 2.2 * s, 4.2 * s, muur=r[0], hout=r, y=y, over=.7, voor=.8, dik=.65, hout_vanaf=.3)
        for dx in (-.8, .8):
            raam(x + dx, y - .1, 1.4 * s, .8, .8)
    huis(-1.2, 9.0, 7, 2.8, 5.7, muur=r[0], hout=r, over=1.2, voor=1.6, dik=.95, rand=2.9, hout_vanaf=.3)
    for i in range(9):
        blok((-1.2, -.10, .5 + .30 * i), (9.0, .16, .06), '#6e2f16')
    blok((-1.2, -.35, 1.3), (3.4, .7, 2.6), '#f4efe4', rond=.12)
    blok((-1.2, -.74, 1.15), (1.25, .10, 2.1), '#7a4a22')
    krans(-1.2, -.84, 1.45, .32)
    for x in (-2.35, -.05):
        raam(x, -.76, 1.5, .7, .8, kozijn='#7a4a22')
    for x in (-4.4, 2.0):
        raam(x, -.16, 1.5, 1.1, 1.0, luik='#6e2f16')
    for x in (-2.2, -.2):
        raam(x, -.12, 4.0, .9, .9)
    naambord("Schnepf'n Alm", (-1.2, -.92, 2.86), 4.8, .96, .98, kl='#8b1a1c')
    dakrand(-1.2, -1.72, 5.6, 5.7, 2.9)
    buis((-6.4, -2.4, 0), (-6.4, -2.4, 1.5), .08, OUDHOUT)                                          # houten vogelhuisje met schnepf
    zadeldak(-6.4, -2.9, -1.9, .55, 2.6, 2.0, dik=.2)
    blok((-6.4, -2.4, 1.8), (.7, .7, .6), r[1])
    for x in (-4.4, 2.2):
        tafel(x, -3.4, 0)
    feest(-3.4, -4.4, 0, 2.3, 12)
    skis(4.0, -2.6, 0, 5, 2)
    klaar(a, (0, -21, 3.3), (0, 0, 4.2), 37)


def herzerl(a):
    """Herzerl Alm: brede lage hut aan de Finale Grande met witte balken langs het dak en een groot rood hart op de nok."""
    begin()
    omgeving(helling=.20, bos=56, bos_x=(-22, 22), bos_y=(9, 30), top=(80, 180, 62, 4), vlakte=13, boomhoogte=(7, 11))
    nok, rand, half = 5.0, 2.8, 6.4
    huis(-1.2, 9.6, 7, 2.6, nok, muur='#f4efe4', hout=('#c27a36', '#cf8842', '#b46d2c'), over=1.6, voor=1.7, dik=.55, rand=rand, hout_vanaf=2.3)
    hoek = math.degrees(math.atan2(nok - rand, half))
    for s in (-1, 1):
        blok((-1.2 + s * half / 2, -1.92, (nok + rand) / 2 + .05), (math.hypot(half, nok - rand), .10, .62), '#fbf7f0', (0, s * hoek, 0))
        lichtjes(-1.2, -1.2 + s * (half - .1), -2.02, nok + .36, 0, rand + .36)
    P = [(math.sin(t) ** 3, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in (6.283 * i / 40 for i in range(40))]
    for q, y, kl in ((1.06, -2.02, '#fbf7f0'), (.94, -2.08, '#d8432f')):
        mesh([(-1.2 + q * u, y, 5.75 + q * w) for u, w in P], [tuple(range(40))], kl)
    for x in (-4.6, -3.0, .6, 2.2):
        raam(x, -.08, 1.4, 1.1, 1.0, kozijn='#8a5426')
    blok((-1.2, -.10, 1.15), (1.3, .12, 2.2), '#8a5426')
    krans(-1.2, -.22, 1.45, .34)
    for x in (-2.4, -1.2, 0):
        raam(x, -.12, 3.45, .85, .8, kozijn='#8a5426')
    naambord('Herzerl Alm', (-1.2, -1.45, 2.72), 4.6, .94, .98, kl='#b3202a')
    terras(-6.6, 4.2, -4.2, -.3, .4, kl='#cf9a55', wand='#8a5426', rail=False)
    hek(-6.6, -2.3, -4.2, .4, kl='#c27a36')
    hek(-.1, 4.2, -4.2, .4, kl='#c27a36')
    trap(-1.2, -4.35, .4, 1.8, 3)
    tafel(-4.4, -2.4, .4)
    tafel(2.4, -2.4, .4)
    vlaggenmast(5.2, -1.0, 0, 6.4, (ROOD, '#fbf7f0', ROOD), b=.9, hang=2.8)
    feest(2.2, -5.4, 0, 2.2, 14)
    klaar(a, (0, -20.5, 3.3), (0, 0, 4.1), 37)


def edelweiss(a):
    """Edelweiss in het Almdorf Reiteralm: witte en stenen begane grond, blank houten verdieping met hoge ramen en balkons."""
    begin()
    omgeving(bomen=[(-10, 9, 8)], helling=.12, bos=20, bos_x=(-22, 22), bos_y=(16, 32), top=(80, 185, 56, 4), vlakte=14)
    huis(8.6, 5.0, 6, 3.0, 5.0, muur=BLANK[0], hout=BLANK, y=8, over=.9, voor=1.0, hout_vanaf=.3, zaad=8)
    huis(-1.2, 9.0, 7.5, 3.0, 7.0, muur='#f4efe4', hout=BLANK, over=1.4, voor=1.8, dik=.6, rand=4.6, hout_vanaf=2.9)
    rng = np.random.default_rng(5)
    for x0 in (-3.4, .9):                                                                            # stenen pijlers
        for i in range(3):
            for k in range(9):
                blok((x0 - .4 + .40 * i, -.14, .18 + .31 * k), (.38, .30, .29), ('#9aa39f', '#838d8a', '#abb3ae')[int(rng.integers(3))], rond=.04)
    raam(-1.25, -.10, 1.5, 2.6, 1.5, kozijn='#c98d4c', kruis=(3, 1))
    raam(-4.9, -.10, 1.5, 1.3, 1.2, kozijn='#c98d4c')
    raam(2.6, -.10, 1.5, 1.4, 1.2, kozijn='#c98d4c')
    for x in (-3.0, -1.8, -.6, .6):
        raam(x, -.12, 4.35, .95, 2.0, kozijn='#d29d56', kruis=(1, 2), sneeuw=False)
    for x in (-4.0, 1.6):
        blok((x, -.2, 4.4), (.26, .26, 2.9), '#d29d56')
    for x0, x1 in ((-6.2, -3.9), (1.5, 3.8)):
        blok(((x0 + x1) / 2, -.6, 3.0), (x1 - x0, 1.2, .14), '#c98d4c')
        hek(x0, x1, -1.2, 3.05, h=.85, kl='#dda963', dicht=True, stap=.25)
        lichtjes(x0, x1, -1.36, 3.72, .10)
    dakrand(-1.2, -1.92, 5.8, 7.0, 4.6)
    naambord('Edelweiss', (-1.2, -.46, 2.78), 3.8, .90, .96)
    for i in range(8):                                                                               # houtgesneden edelweiss in de nok
        t = 6.283 * i / 8
        bol((-1.2 + .30 * math.cos(t), -.24, 6.0 + .30 * math.sin(t)), (.18, .05, .11) if i % 4 == 0 else (.12, .05, .15), '#fbf7f0', n=12)
    bol((-1.2, -.32, 6.0), .13, '#f0c22c', n=12)
    for x in (-4.4, 1.8):
        tafel(x, -3.0, 0)
    feest(3.7, -3.6, 0, 2.6, 16)
    klaar(a, (0, -21.5, 3.4), (0, 0, 4.7), 37)


def bankwirt(a):
    """Gasthaus Bankwirt in het Preuneggtal: hoog wit boerenhuis met twee houten balkons onder de steile Dachstein-wand."""
    begin()
    omgeving(bomen=[(-9.6, 6, 10), (9.0, 6, 11), (10.6, 9, 10)], helling=.05, bos=30, bos_x=(-24, 24), bos_y=(12, 26), top=(70, 170, 66, 2), vlakte=14, boomhoogte=(6, 10))
    huis(-.9, 8.8, 8, 5.3, 8.4, muur='#f4efe4', hout=('#b0702f', '#bd7c39', '#a26426'), over=1.4, voor=1.7, dik=.6, rand=5.2, hout_vanaf=5.1)
    for x in (-4.4, -2.7, .9, 2.6):
        raam(x, -.08, 1.5, 1.05, 1.1, kozijn='#a26426')
    for x in (-4.4, -2.7, -.9, .9, 2.6):
        raam(x, -.08, 3.95, 1.05, 1.2, kozijn='#a26426')
    for x in (-2.4, -.9, .6):
        raam(x, -.12, 6.3, .95, .95, kozijn='#a26426')
    blok((-.9, -.12, 1.2), (1.3, .12, 2.3), '#8a5426')
    krans(-.9, -.24, 1.5, .34)
    for z, x0, x1 in ((2.75, -5.6, 3.8), (5.15, -3.6, 1.8)):
        blok(((x0 + x1) / 2, -.65, z), (x1 - x0, 1.2, .14), '#a26426')
        hek(x0, x1, -1.25, z + .05, h=.8, kl='#bd7c39', dicht=True, stap=.25)
        lichtjes(x0, x1, -1.42, z + .72, .12)
        rng = np.random.default_rng(int(z * 10))                                                      # dennengroen aan het balkon
        for i in range(int((x1 - x0) / .16)):
            x = x0 + .16 * i
            buis((x, -1.36, z + .30), (x + .12 * rng.normal(), -1.5, z + .05 + .1 * rng.normal()), .07, ('#1f5f3a', '#27704a')[i % 2], .01, n=6)
    naambord('Bankwirt', (-.9, -1.52, 2.60), 3.8, .92, .98)
    dakrand(-.9, -1.82, 5.7, 8.4, 5.2)
    schoorsteen(.9, 3.5, 8.0)
    for x in (-4.3, 2.7):
        tafel(x, -3.0, 0)
    feest(-6.6, -2.4, 0, 2.9, 18)
    skis(.8, -3.2, 0, 4, 4)
    klaar(a, (0, -23, 3.4), (0, 0, 5.3), 37)


def sautrog(a):
    """Sautrogalm: heel klein en laag, rondom ramen onder een flauw sneeuwdak, pal aan de dalafdaling (bedoeld voor "nacht")."""
    begin()
    omgeving(bomen=[(-9.6, 7, 9), (9.4, 8, 9)], helling=.12, bos=26, bos_x=(-24, 24), bos_y=(14, 32), top=(85, 190, 50, 4), vlakte=14,
             pad=lambda x, y: .6 * (.6 + .4 * math.sin(x * 12)) * (1 if y < -5.5 else 0))
    blok((-.9, 3.0, .45), (9.8, 6, .9), '#f4efe4')
    blok((-.9, 2.9, 1.9), (9.6, 5.6, 2.2), '#8a5c34')
    top = lambda x: 4.0 - .16 * abs(x + .9)
    for i in range(10):
        x = -5.3 + .98 * i
        t = top(x) - .55
        blok((x, -.02, (.95 + t) / 2), (.86, .06, t - .95), RAAM, gloei=1.5)
    for i in range(11):
        x = -5.8 + .98 * i
        blok((x, -.10, (.9 + top(x)) / 2 - .2), (.14, .16, top(x) - 1.1), '#4a2a1a')
    for z in (.95, 2.0):
        blok((-.9, -.10, z), (9.9, .14, .12), '#4a2a1a')
    blok((-.9, -.14, 1.3), (1.2, .12, 2.4), '#7a4a22')
    blok((-.9, -.22, 1.6), (.8, .05, 1.3), RAAM, gloei=1.5)
    zadeldak(-.9, -1.2, 6.4, 5.9, 4.1, 3.05, dik=.55)
    schoorsteen(-1.9, 3.0, 4.5, 1.5)
    dakrand(-.9, -1.32, 5.8, 4.1, 3.05)
    naambord('Sautrogalm', (-.9, -.62, 2.95), 4.2, .86, .92, kl='#fbf0d4', plank='#a5242a', lijst='#5e1416')
    for x in (-4.0, 2.2):                                                                            # de trog als bloembak
        blok((x, -2.2, .35), (1.7, .6, .5), '#7d5230', rond=.12)
        for i in range(7):
            bol((x - .6 + .2 * i, -2.2, .68), .16, ('#1f5f3a', '#27704a', ROOD)[i % 3], n=10)
    for s in (-1, 1):
        buis((-.9 + s * 5.6, -2.6, 0), (-.9 + s * 5.6, -2.6, 2.4), .06, OUDHOUT)
        blok((-.9 + s * 5.6, -2.6, 2.5), (.36, .36, .46), '#ffdf90', gloei=3)
    feest(1.0, -4.0, 0, 2.3, 20)
    skis(-3.6, -3.2, 0, 4, 1)
    klaar(a, (0, -19.5, 3.1), (0, 0, 3.6), 37)


def schirmbar(a):
    """Andi's Schirmbar in Pichl: rond houten huisje met rood-wit dak en rood-witte luiken (bedoeld voor "nacht")."""
    begin()
    omgeving(bomen=[(-9.6, 7, 9), (9.4, 8, 9)], helling=.24, bos=40, bos_x=(-24, 24), bos_y=(14, 34), top=(85, 190, 50, 4), vlakte=13)
    rondebar(-1.0, 1.4, 4.0, 2.5, ('#c0282c', '#c0282c', '#f1e6d6'), wand='#c98d4c', punt=1.9, ramen=9)
    for i in range(10):
        t = math.pi * (1 + i / 9)
        x, y = -1.0 + 4.07 * math.cos(t), 1.4 + 4.07 * math.sin(t)
        for k in range(4):
            blok((x, y - .02, 1.02 + .27 * k), (.34, .08, .27), ('#c0282c', '#fbf7f0')[k % 2], (0, 0, math.degrees(t) + 90))
    n = 26
    for i in range(n):
        t0, t1 = math.pi * (1 + i / n), math.pi * (1 + (i + 1) / n)
        p, q = (-1.0 + 4.66 * math.cos(t0), 1.4 + 4.66 * math.sin(t0), 2.10), (-1.0 + 4.66 * math.cos(t1), 1.4 + 4.66 * math.sin(t1), 2.10)
        bol(p, .10, GEEL, gloei=4, n=10)
        buis(p, q, .02, '#2f4a34', n=5)
    bol((-1.0, 1.4, 4.35), (.9, .9, .22), SNEEUW, n=16)
    naambord("Andi's Schirmbar", (-1.0, -3.42, 2.72), 5.2, .90, .94, kl='#fbf0d4', plank='#a5242a', lijst='#5e1416')
    for x in (-6.0, 4.2):
        tafel(x, -3.2, 0)
    feest(-4.6, -5.0, 0, 2.3, 22)
    klaar(a, (0, -21, 3.2), (0, 0, 3.8), 37)


# ---------- losse dingen ----------
def silverjet(a):
    """Zwart-zilveren cabine met open raam: Onkel staat erachter en kijkt erdoor."""
    begin()
    zw, zi = '#2b2f36', '#aeb6be'
    blok((0, 0, .52), (2.5, .10, 1.04), zw, rond=.05)
    blok((0, -.07, .97), (2.46, .05, .09), zi)
    blok((0, 0, 2.66), (2.5, .12, .36), zw, rond=.05)
    for s in (-1, 1):
        blok((s * 1.17, 0, 1.75), (.16, .10, 1.65), zi)
    blok((0, 0, 2.92), (2.3, .5, .18), SNEEUW, rond=.08)
    blok((0, .1, 3.35), (.14, .14, .95), '#8d959c')
    blok((0, .1, 3.86), (.75, .16, .16), '#5b626a', rond=.04)
    letters('REITERALM', (0, -.09, .50), .46, '#f7c81e', font='AlegreyaSC-Bold.ttf', diep=.01)
    lichtjes(-1.15, 1.15, -.12, 2.52, .14)
    los(a, 1100, 1700, (0, -12, 1.95), (0, 0, 1.95), 12.5)


def kipferl1(a):
    """Eén groot Vanillekipferl, rechtop naar de kijker, met poedersuiker."""
    begin()
    m, k, V, P = 26, 18, [], []
    for i in range(m + 1):
        t = math.pi * (1.0 - .18 + 1.36 * i / m)
        r = .02 + .17 * max(0., math.sin(math.pi * i / m)) ** .8
        cx, cz = .42 * math.cos(t), .40 * math.sin(t)
        P.append((cx, cz, r))
        V += [(cx + r * math.cos(6.283 * j / k) * math.cos(t), r * math.sin(6.283 * j / k), cz + r * math.cos(6.283 * j / k) * math.sin(t)) for j in range(k)]
    mesh(V, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(m) for j in range(k)], '#e6ba76', glad=True)
    rng = np.random.default_rng(1)
    for i in range(190):
        x, z, r = P[int(rng.integers(2, m - 1))]
        q = 2.2 * (rng.random() - .5)
        bol((x + r * .8 * math.sin(q) * rng.random(), -r * math.cos(q) * .97, z + r * .75 * math.sin(q)), (.026, .012, .022), '#ffffff', n=8)
    los(a, 700, 560, (0, -6, .3), (0, 0, -.12), 12)


def traktor(a):
    """Rode oude tractor met een aanhanger vol planken, van opzij, rijdt naar links."""
    begin()
    def wiel(x, z, r, b=.3):
        for y in (-.62, .62):
            buis((x, y - b / 2, z), (x, y + b / 2, z), r, '#2b2b31', n=30)
            buis((x, y - b / 2 - .02, z), (x, y - b / 2, z), r * .55, '#f0c22c', n=24)
            buis((x, y - b / 2 - .05, z), (x, y - b / 2, z), r * .16, '#8a5426', n=12)
    wiel(-2.6, .42, .42, .22)
    wiel(-.75, .72, .72)
    blok((-2.0, 0, 1.05), (1.9, .72, .62), '#c0282c', rond=.10)
    blok((-2.93, 0, 1.02), (.08, .60, .5), '#d9d4c8')
    for s in (-.25, .25):
        bol((-2.98, s, 1.18), .10, GEEL, gloei=2, n=12)
    buis((-1.9, -.1, 1.3), (-1.9, -.1, 2.1), .05, '#3a3a40')
    blok((-.75, 0, 1.0), (.9, .7, .5), '#a82226', rond=.06)
    for y in (-.62, .62):
        blok((-.75, y, 1.52), (1.3, .34, .10), '#c0282c', rond=.04)
    blok((-.65, 0, 1.5), (.5, .5, .12), '#5b3218')
    blok((-.42, 0, 1.78), (.10, .5, .5), '#5b3218')
    buis((-1.3, 0, 1.25), (-1.02, 0, 1.75), .03, '#3a3a40')
    buis((-1.05, -.22, 1.72), (-1.00, .22, 1.78), .03, '#2b2b31')
    buis((-.2, 0, .6), (.6, 0, .6), .05, '#5b626a')
    wiel(1.7, .42, .42, .22)
    blok((1.9, 0, .85), (2.9, 1.2, .14), OUDHOUT)
    for k in range(4):
        for i in range(4):
            blok((1.9 + .06 * (i % 2), -.42 + .28 * i, 1.0 + .15 * k), (3.1, .25, .12), (WARM + BLANK)[(i * 2 + k) % 6])
    for x in (.9, 2.8):
        blok((x, 0, 1.28), (.06, 1.2, .74), '#8a6a3c')
    los(a, 1400, 620, (.2, -14, 1.6), (.2, 0, 1.15), 31)


def slee(a):
    """Houten rodelslee, van voren gezien; Onkel zit erachter."""
    begin()
    for s in (-1, 1):
        P = [(s * .55, .8, .05), (s * .55, -.6, .05), (s * .56, -.95, .22), (s * .60, -1.05, .60), (s * .62, -.92, .86)]
        for p, q in zip(P, P[1:]):
            buis(p, q, .065, '#c98d4c', n=10)
            buis((p[0], p[1], p[2] - .06), (q[0], q[1], q[2] - .06), .03, '#8d959c', n=8)
        for y in (-.4, .4):
            buis((s * .55, y, .05), (s * .42, y, .55), .05, '#b57838', n=8)
    for i in range(6):
        blok((-.42 + .17 * i, 0, .60), (.15, 1.5, .07), BLANK[i % 3], rond=.02)
    buis((-.62, -.92, .80), (.62, -.92, .80), .05, '#b57838', n=10)
    blok((0, -.95, .82), (.5, .10, .22), ROOD, rond=.05)
    los(a, 900, 620, (0, -9, 1.7), (0, 0, .45), 11)


def schaumrol(a):
    """Bordje met twee Schaumrollen: krokante bladerdeegrolletjes vol schuim."""
    begin()
    draaivorm((0, 0, 0), [(0, 0), (.50, 0), (.74, .09), (.76, .12), (.50, .05), (0, .05)], '#f4efe4', 40)
    draaivorm((0, 0, .004), [(.70, .10), (.735, .118)], '#b3202a', 40)
    for y, z, x0 in ((.18, .23, .02), (-.22, .23, -.03)):
        n = 9
        for i in range(n):
            x = x0 - .42 + .84 * i / (n - 1)
            buis((x - .065, y, z), (x + .065, y, z), .165, ('#d9973f', '#e6ad58')[i % 2], .185, n=20)
        for s in (-1, 1):
            for r, q in ((.15, .02), (.11, .09), (.05, .15)):
                bol((x0 + s * (.46 + q * .8), y, z), (.09, r, r), '#fffdf6', n=14)
    los(a, 900, 560, (0, -5, 2.4), (0, 0, .14), 17)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('wat')
    p.add_argument('uit')
    p.add_argument('--deel', type=float, default=1.)
    p.add_argument('--samples', type=int, default=20)
    a = p.parse_args()
    globals()[a.wat](a)
