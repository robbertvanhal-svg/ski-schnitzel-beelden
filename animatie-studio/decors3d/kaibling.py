"""Decors van de Hauser Kaibling, nagebouwd naar foto's van de echte plekken (de foto's zelf staan niet in de repo).

  python decors3d/kaibling.py <decor> <uit.jpg> [--deel .4]
decors: dal, tomiziel, krummholz, gipfel, kaiblingalm, genuss, laerchen, weltcup, schoarl, rauchkuchl, senderbahn, bergschloessl, knappl, gumpen, hoeflehner,
        schmied, duundi, stoeckl, fis, almarena, almarena_binnen
losse dingen (png): schaap, schaap_bloot (zonder hoed), schaap_loop, schaap_ski, schaap_kop, schaap_zwem, schaap_dans (met de hoed van Onkel; kijken naar rechts, "_l" erachter = gespiegeld),
        cabine (Tauern-Seilbahn), gondel10 (Senderbahn), krapfen, wol
almarena is overdag getekend: maak.py maakt er met "nacht" avond van.
"""
from reiteralm import *
from mathutils import Matrix, Vector          # pas na bpy (via reiteralm)

GRAF, LARIKS = '#4a525c', ('#c98440', '#d6924c', '#b97636')
WITMUUR = '#f4efe4'


def groep(maak, draai=0., punt=(0, 0, 0), schuif=(0, 0, 0), schaal=1.):
    """Alles wat maak() tekent samen draaien (graden om de kijkas), schalen en verschuiven."""
    voor = set(bpy.data.objects)
    maak()
    bpy.context.view_layer.update()
    p = Vector(punt)
    M = Matrix.Translation(p + Vector(schuif)) @ Matrix.Rotation(math.radians(draai), 4, 'Y') @ Matrix.Scale(schaal, 4) @ Matrix.Translation(-p)
    for o in set(bpy.data.objects) - voor:
        o.matrix_world = M @ o.matrix_world


def bank(x, y, z, kl=ROOD):
    """Stoel met rugleuning, van achteren gezien."""
    blok((x, y, z + .42), (.62, .55, .08), kl, rond=.03)
    blok((x, y - .26, z + .78), (.62, .07, .62), kl, (6, 0, 0), rond=.03)
    for s in (-.26, .26):
        buis((x + s, y - .25, z), (x + s, y - .25, z + .5), .03, DONKER, n=8)


def dichte_parasol(x, y, z, kl, h=3.6):
    buis((x, y, z), (x, y, z + h), .06, '#c9ccd2', n=8)
    draaivorm((x, y, z + .9), [(.10, 0), (.26, .15), (.22, h * .55), (.05, h - .9)], kl, 14)


def baniervlag(x, y, z, kl, tekst='', h=3.2, b=.7):
    buis((x - b / 2, y, z), (x - b / 2, y, z + h), .04, '#c9ccd2', n=8)
    blok((x, y, z + h * .60), (b, .04, h * .74), kl)
    if tekst:
        o = letters(tekst, (x, y - .05, z + h * .6), b * .62, '#fbf7f0', font='AlegreyaSC-Bold.ttf', diep=.01, draai=(90, 90, 0))


def bakken(xs, y, z):
    """Bloembakken met dennengroen."""
    for x in xs:
        blok((x, y, z), (1.1, .30, .26), OUDHOUT)
        for i in range(6):
            bol((x - .45 + .18 * i, y - .03, z + .2), .13, ('#2f6b3f', '#27704a', ROOD)[i % 3], n=10)


# ---------- decors ----------
def dal(a):
    """Dalstation van de Tauern-Seilbahn in Haus: helder gebouw met grote glasgevel, de cabine vertrekt net naar boven."""
    begin()
    g = omgeving(bomen=[(-9.6, 8, 8), (10.2, 10, 9)], helling=.24, bos=60, bos_x=(-28, 28), bos_y=(16, 38), top=(85, 190, 50, 4), vlakte=16,
                 pad=lambda x, y: math.exp(-((x + 7 + .10 * (y - 14)) / 3.0) ** 2) * (y > 12))
    blok((-1.0, 4.0, 2.4), (11.4, 7, 4.8), WITMUUR)
    blok((-1.0, 3.8, 5.05), (12.6, 8.6, .4), GRAF)
    blok((-1.0, 3.8, 5.45), (12.4, 8.4, .5), SNEEUW, rond=.2)
    for i in range(7):                                                                               # glasgevel
        blok((-5.4 + 1.30 * i, .42, 1.75), (1.18, .08, 2.7), RAAM if i % 3 else '#a9cbd6', gloei=.9 if i % 3 else .3)
        blok((-6.05 + 1.30 * i, .36, 1.75), (.10, .16, 2.9), GRAF)
    blok((3.05, .36, 1.75), (.10, .16, 2.9), GRAF)
    blok((-1.5, .34, .38), (9.2, .18, .12), GRAF)
    blok((-1.5, .0, 3.35), (9.8, 1.2, .16), GRAF)
    blok((-1.5, .0, 3.53), (9.7, 1.1, .22), SNEEUW, rond=.09)
    planken(3.3, 4.65, .42, .1, 4.7, LARIKS, .27)
    naambord('TAUERN-SEILBAHN', (-1.6, .28, 4.18), 7.6, 1.0, .98, kl='#fbf7f0', plank='#1f5f96', lijst=GRAF)
    lichtjes(-6.3, 3.3, -.62, 3.30, .16)
    p, q = (1.6, 7, 6.6), (5.4, 60, 32)                                                               # kabel en grote cabine
    for dx in (-.55, .55):
        buis((p[0] + dx, p[1], p[2]), (q[0] + dx, q[1], q[2]), .05, '#2b2b31', n=6)
    x, y, z = [p[i] + (q[i] - p[i]) * .13 for i in range(3)]
    buis((x, y, z + .1), (x, y, z - 1.1), .09, '#8d959c')
    groep(lambda: kabine(x, y, z - 3.2, 1.0))
    for u in (.42,):
        x, y, z = [p[i] + (q[i] - p[i]) * u for i in range(3)]
        for s in (-1, 1):
            buis((x + s * 1.6, y, g(x, y) - 1), (x + s * .5, y, z), .22, '#8d959c', .14)
        blok((x, y, z), (2.4, .4, .3), '#8d959c')
    feest(3.9, -1.9, 0, 2.5)
    skis(-6.4, -.5, 0, 5)
    for x in (-3.9, -2.6):
        blok((x, -1.2, .5), (.07, .07, 1.0), GRAF)
    klaar(a, (-.6, -22, 3.2), (.2, 0, 4.7), 38)


def kabine(x, y, z, s=1.):
    """Grote cabine van de Tauern-Seilbahn, geel en blauw."""
    blok((x, y, z + 1.05), (2.7, 1.9, 2.1), '#f7c81e', rond=.18)
    blok((x, y - .93, z + 1.35), (2.3, .10, 1.0), '#a9cbd6', rond=.05)
    for i in (-.4, .4):
        blok((x + i, y - .99, z + 1.35), (.09, .06, 1.0), '#f7c81e')
    blok((x, y - .95, z + .45), (2.6, .08, .24), '#1f5f96')
    blok((x, y, z + 2.22), (2.6, 1.8, .22), SNEEUW, rond=.09)


def tomiziel(a):
    """TOMiziel naast het bergstation: achthoekig glazen paviljoen met kegeldak en torentje, houten bar met witte letters."""
    begin()
    omgeving(bomen=[(-10, 6, 7), (9.4, 7, 7), (7.8, 10, 6)], helling=-.02, bos=30, bos_x=(-26, 26), bos_y=(12, 24), top=(85, 190, 44, 0), vlakte=14, boomhoogte=(3.5, 6.5))
    cx, cy, r, n = -2.2, 2.2, 4.3, 12
    for i in range(n):
        t0, t1 = 6.283 * (i + .5) / n, 6.283 * (i + 1.5) / n
        p, q = [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in (t0, t1)]
        m, d = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        b = math.hypot(q[0] - p[0], q[1] - p[1])
        if m[1] > cy + 1:
            continue
        blok((*m, .40), (b, .14, .8), LARIKS[i % 3], (0, 0, d))
        blok((*m, 1.72), (b, .06, 1.9), RAAM, (0, 0, d), gloei=1.25)
        blok((*m, 1.9), (b, .12, .07), GRAF, (0, 0, d))
        buis((*p, 0), (*p, 2.8), .11, '#b97636', n=10)
        blok((*m, 2.72), (b + .06, .2, .22), GRAF, (0, 0, d))
    m = 24                                                                                            # grijs dak met sneeuwplakken
    for (r0, z0), (r1, z1), k in (((5.0, 2.75), (2.9, 3.85), 0), ((2.9, 3.85), (1.0, 5.3), 1)):
        V = [(cx + q * math.cos(6.283 * i / m), cy + q * math.sin(6.283 * i / m), z) for q, z in ((r0, z0), (r1, z1)) for i in range(m)]
        mesh(V, [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], ['#7d8b96', '#8a98a3'], [i // 2 % 2 for i in range(m)])
        for i in range(m):
            if (i + k) % 3 != 1:
                continue
            f = lambda j, u: (cx + (r0 + (r1 - r0) * u) * math.cos(6.283 * j / m), cy + (r0 + (r1 - r0) * u) * math.sin(6.283 * j / m) - .06, z0 + (z1 - z0) * u + .10)
            mesh([f(i, .02), f(i + 2, .02), f(i + 2, .8), f(i, .8)], [(0, 1, 2, 3)], SNEEUW)
    draaivorm((cx, cy, 5.25), [(.95, 0), (.95, .75), (1.25, .75), (0, 1.9)], '#7d8b96', 12)
    for i in range(5):
        t = math.pi * (1.1 + .2 * i)
        blok((cx + .97 * math.cos(t), cy + .97 * math.sin(t), 5.62), (.42, .06, .55), RAAM, (0, 0, math.degrees(t) + 90), gloei=1.4)
    bol((cx, cy, 7.2), .12, '#f0c22c', n=12)
    blok((1.9, -1.2, 1.35), (4.2, 1.6, 2.7), LARIKS[0])                                               # houten kopstuk met letters
    planken(-.2, 4.0, -2.04, .1, 2.7, LARIKS, .3)
    blok((1.9, -1.2, 2.85), (4.6, 2.0, .16), OUDHOUT)
    blok((1.9, -1.0, 3.02), (4.5, 1.6, .26), SNEEUW, rond=.1)
    naambord('TOMIZIEL', (1.9, -2.26, 3.42), 4.4, 1.0, 1.08, kl='#fbf7f0', plank='#8a4a1e', lijst='#f3d9a4')
    blok((2.4, -2.10, 1.45), (1.7, .06, 1.15), RAAM, gloei=1.3)
    blok((2.4, -2.28, .85), (2.0, .5, .10), LICHTHOUT)
    blok((.5, -2.10, 1.1), (.95, .08, 1.95), '#7a4a22')
    huis(8.2, 4.4, 6, 3.0, 4.6, muur='#8a5c34', hout=OUD, y=7, over=.8, voor=1.0, hout_vanaf=.4)      # bergstation erachter
    for x in (7.3, 9.0):
        raam(x, 6.9, 1.8, 1.0, 1.0)
    for x in (-6.2, -3.4):
        tafel(x, -3.4, 0)
    lichtjes(-.3, 4.1, -2.26, 2.70, .12)
    feest(-.9, -3.9, 0, 2.2, 4)
    skis(-5.6, -4.9, 0, 5, 1)
    klaar(a, (0, -21, 3.2), (0, 0, 4.2), 37)


def krummholz(a):
    """Krummholzhütte: bijna zwart hout, witte letters op de gevel, groene luiken, laag terrasgebouw rechts, pal voor de rotswand."""
    begin()
    omgeving(bomen=[(-9.8, 6, 7), (9.2, 8, 8)], helling=-.03, bos=26, bos_x=(-26, 26), bos_y=(13, 24), top=(78, 175, 58, 0), vlakte=14, boomhoogte=(3.5, 6.5))
    z = ('#4a3222', '#553a28', '#412b1d')
    huis(-1.4, 8.8, 7.5, 5.0, 7.2, muur=z[0], hout=z, over=1.3, voor=1.5, dik=.55, rand=5.0, hout_vanaf=2.6)
    blok((-1.4, -.06, 1.3), (8.9, .10, 2.6), '#5e412c')
    for x in (-4.6, -2.9, .1, 1.8):
        raam(x, -.14, 1.45, 1.0, 1.0, kozijn='#efe9dc')
    for x in (-4.4, -2.4, -.4, 1.6):
        raam(x, -.14, 3.75, .8, 1.0, kozijn='#efe9dc', luik='#2f6b4a')
    blok((-1.4, -.16, 1.15), (1.05, .12, 2.1), '#8a5426')
    krans(-1.4, -.28, 1.5, .30)
    naambord('Krummholzhütte', (-1.4, -1.60, 5.15), 6.0, .98, .98, kl='#fbf7f0', plank='#2e1f16', lijst='#8a6a4a')
    dakrand(-1.4, -1.62, 5.7, 7.2, 5.0)
    blok((-1.4, -.7, 2.62), (9.6, 1.5, .16), OUDHOUT, (7, 0, 0))                                      # afdak boven het terras
    blok((-1.4, -.7, 2.84), (9.5, 1.4, .28), SNEEUW, (7, 0, 0), rond=.12)
    schoorsteen(.8, 3.5, 7.0, 1.4, '#a65a3c')
    blok((6.6, 3.4, 1.3), (6.4, 5, 2.6), '#8a5c34')                                                   # laag gebouw rechts
    langsdak(3.6, 9.8, .6, 6.2, 4.0, 2.6, dik=.45)
    for x in (4.6, 6.1, 7.6):
        raam(x, .82, 1.4, 1.2, 1.2)
    vlaggenmast(3.6, -2.0, 0, 5.4, (ROOD, '#fbf7f0', ROOD), b=.7, hang=2.4)
    for x in (-5.0, -2.0, 1.4):
        tafel(x, -3.0, 0)
    feest(-6.7, -2.6, 0, 2.6, 6)
    skis(4.6, -2.4, 0, 5, 2)
    klaar(a, (0, -21.5, 3.4), (0, 0, 4.7), 38)


def beeldschaap(x, y, z, s=1.):
    """Het blauwe schapenbeeld met het gele zadeldoek bij het topkruis."""
    blauw = '#1f86c8'
    for dx in (-.55, .5):
        for dy in (-.2, .2):
            buis((x + dx * s, y + dy, z), (x + dx * s, y + dy, z + .9 * s), .11 * s, blauw, .13 * s, n=12)
    bol((x, y, z + 1.22 * s), (.98 * s, .46 * s, .56 * s), blauw, n=24)
    bol((x + .30 * s, y - .02, z + 1.24 * s), (.62 * s, .485 * s, .585 * s), '#fbf7f0', n=24)
    bol((x - .38 * s, y - .02, z + 1.24 * s), (.52 * s, .478 * s, .565 * s), '#f7c81e', n=24)
    bol((x - 1.02 * s, y - .10, z + 1.72 * s), (.33 * s, .27 * s, .37 * s), blauw, n=20)
    bol((x - 1.22 * s, y - .16, z + 1.56 * s), (.24 * s, .20 * s, .20 * s), '#1a74ae', n=16)
    for d in (-1, 1):
        bol((x - 1.02 * s + d * .30 * s, y - .06, z + 1.84 * s), (.17 * s, .07 * s, .08 * s), '#1a74ae', n=10)
    bol((x - 1.10 * s, y - .37 * s, z + 1.80 * s), .045 * s, '#26364f', n=10)
    letters('KAIBLING', (x + .02 * s, y - .56 * s, z + 1.24 * s), .34 * s, '#1c3f66', font='AlegreyaSC-Bold.ttf', diep=.01)
    bol((x + .1 * s, y, z + 1.80 * s), (.62 * s, .34 * s, .12 * s), SNEEUW, n=14)


def gipfel(a):
    """Top van de Hauser Kaibling, 2015 m: zilverkleurig kruis op een sokkel, het blauwe schaap ernaast, rondom alleen bergen."""
    begin()

    def grond(x, y):
        r = math.hypot(x * .8, y - 1)
        return 1.1 * math.exp(-(r / 6.) ** 2) + .10 * ruis(x, y, 1.3) + .18 * ruis(x, y, 4, 2) - max(0, y - 6) * .6 - max(0, abs(x) - 9) * .15
    vlak(-34, 34, -26, 34, grond, n=220)
    rng = np.random.default_rng(3)
    for i in range(9):                                                                               # rotsen onder de sneeuw
        x, y = -6 + 12 * rng.random(), -3.5 + 7 * rng.random()
        if abs(x) > 2.8:
            bol((x, y, grond(x, y)), (.5, .4, .3), '#8d867c', n=8)
            bol((x, y + .05, grond(x, y) + .16), (.46, .38, .2), SNEEUW, n=10)
    vlak(-170, 170, 45, 130, lambda x, y: -20 + 6 * ruis(x, y, 16) + abs(x) * .06, n=90, k='#dfe6f2')
    for i in range(130):
        x, y = -75 + 150 * rng.random(), 48 + 60 * rng.random()
        spar(x, y, -20 + 6 * ruis(x, y, 16) - .4, 6 + 4 * rng.random(), 40 + i)
    dachstein(120, 260, 56, -10)
    z = grond(-1.0, 1.2)
    blok((-1.0, 1.2, z + .25), (1.9, 1.4, .9), '#a7a9ad', rond=.04)
    blok((-1.0, 1.2, z + .78), (1.8, 1.3, .16), SNEEUW, rond=.07)
    zi, zd = '#dfe4ea', '#aeb6be'
    for k, (w, y0) in enumerate(((.62, 1.2), (.40, .92))):                                            # kruis in twee lagen
        kl = (zd, zi)[k]
        blok((-1.0, y0, z + 3.35), (w, .26, 5.0), kl, rond=.05)
        blok((-1.0, y0, z + 4.45), (3.4, .26, w), kl, rond=.05)
    for x, h in ((-2.75, 4.45), (.75, 4.45), (-1.0, 5.95)):
        blok((x, 1.1, z + h), (.30, .5, .30) if h < 5 else (.8, .5, .3), zi, rond=.05)
    for s in (-1, 1):
        blok((-1.0 + s * 1.72, 1.1, z + 4.45), (.24, .4, .92), zi, rond=.05)
    blok((-1.0, .95, z + 4.45), (.92, .36, .92), zi, (0, 45, 0), rond=.05)
    blok((-1.0, .72, z + 4.45), (.5, .1, .5), '#2f6fb3', (0, 45, 0))
    blok((-1.0, 1.2, z + 5.98), (.7, .3, .12), SNEEUW, rond=.05)
    beeldschaap(-3.9, -1.2, grond(-3.9, -1.2) - .08, 1.15)
    klaar(a, (0, -19, 3.0), (0, 0, 4.6), 37)


def kaiblingalm(a):
    """Schutzhaus Kaiblingalm van de Naturfreunde: geel gestuukt met een blank houten kopgevel, sneeuwdak, blauwe parasol en rode stoelen."""
    begin()
    omgeving(bomen=[(-9.6, 7, 8), (8.6, 8, 9), (10.2, 9, 8)], helling=.22, bos=36, bos_x=(-24, 24), bos_y=(13, 32), top=(85, 185, 54, 4), vlakte=13)
    geel = '#f0dd8c'
    huis(-2.8, 6.2, 7, 3.0, 5.6, muur=geel, hout=OUD, over=1.0, voor=1.4, dik=.55, rand=3.4, hout_vanaf=2.6)
    planken(-5.9, .3, -.10, .75, 2.9, LARIKS, .3)
    blok((-2.8, -.06, .40), (6.3, .2, .8), '#9a9da0')
    for x in (-4.7, -.9):
        raam(x, -.18, 1.75, 1.05, 1.05)
    blok((-2.8, -.2, 1.2), (1.1, .12, 2.1), '#7a4a22')
    krans(-2.8, -.32, 1.5, .3)
    for x in (-3.9, -1.7):
        raam(x, -.14, 4.0, .85, .8)
    dakrand(-2.8, -1.52, 4.1, 5.6, 3.4)
    blok((3.4, 3.2, 1.55), (6.6, 5, 3.1), geel)                                                       # langgerekt deel
    langsdak(.6, 6.6, .4, 6.0, 4.5, 3.0, dik=.45)
    for x in (1.3, 2.7, 4.6, 5.9):
        raam(x, .62, 1.8, .9, .95, luik='#7a4a22')
    naambord('Kaiblingalm', (-2.8, -.42, 3.12), 4.6, .94, .98)
    for x, y in ((-5.4, -3.2), (-1.2, -3.0)):
        tafel(x, y, 0)
    parasol(1.6, -2.7, 0, ('#2f6fb3', '#3f82c8'), 2.5, 1.5)
    for x in (.7, 1.6, 2.5):
        bank(x, -3.5, 0)
    feest(-6.6, -1.2, 0, 2.4, 7)
    skis(3.6, -1.7, 0, 5, 3)
    klaar(a, (0, -21, 3.3), (0, 0, 4.1), 37)


def genuss(a):
    """d'Genussalm: wit met een grote blank houten kap ver over de gevel, balkon, dichte witte parasols en een terrashek van takken."""
    begin()
    omgeving(bomen=[(-9.6, 8, 9), (9.2, 9, 9)], helling=.12, bos=40, bos_x=(-24, 24), bos_y=(13, 30), top=(82, 185, 58, 4), vlakte=13)
    huis(-1.2, 8.0, 7.5, 5.2, 7.6, muur=WITMUUR, hout=BLANK, over=1.8, voor=2.0, dik=.6, rand=4.7, hout_vanaf=4.6)
    for s in (-1, 1):                                                                                 # zichtbare spanten
        buis((-1.2 + s * 3.9, -1.5, 3.7), (-1.2 + s * 2.2, -1.5, 6.1), .11, '#b57838')
        buis((-1.2 + s * 3.9, -.1, 3.2), (-1.2 + s * 4.9, -1.5, 4.7), .11, '#b57838')
    blok((-1.2, -1.5, 6.1), (3.6, .2, .22), '#b57838')
    for x in (-4.2, -2.7, .3, 1.8):
        raam(x, -.08, 1.6, 1.05, 1.15, kozijn='#a26426')
    for x in (-3.7, -1.2, 1.3):
        raam(x, -.08, 4.1, 1.05, 1.2, kozijn='#a26426')
    raam(-1.2, -.12, 6.0, .9, .8, kozijn='#a26426')
    blok((-1.2, -.10, 1.3), (1.2, .12, 2.4), '#a26426')
    krans(-1.2, -.22, 1.65, .34)
    blok((-1.2, -.7, 2.85), (8.2, 1.4, .15), '#a26426')
    hek(-5.3, 2.9, -1.38, 2.92, h=.85, kl='#dda963', dicht=True, stap=.27)
    lichtjes(-5.3, 2.9, -1.54, 3.68, .14)
    naambord("d'Genussalm", (-1.2, -1.60, 2.40), 4.6, .92, .96)
    dakrand(-1.2, -2.12, 5.8, 7.6, 4.7)
    for x in (-6.3, 3.9):
        dichte_parasol(x, -2.2, .1, '#f7f3ea', 4.2)
    rng = np.random.default_rng(8)
    for i in range(34):                                                                              # hek van takken
        x = -6.8 + .30 * i
        if -2.4 < x < .2:
            continue
        buis((x, -4.6, 0), (x + .10 * rng.normal(), -4.6, .75 + .25 * rng.random()), .06, ('#8a6a4a', '#7a5a3c')[i % 2], n=7)
    for x in (-4.6, 1.8):
        tafel(x, -3.2, 0)
    feest(3.0, -3.2, 0, 2.1, 9)
    klaar(a, (0, -21.5, 3.4), (0, 0, 4.7), 37)


def laerchen(a):
    """s'Lärchenpavillon: rond paviljoen van larikshout onder een bol sneeuwdak met torentje, lage vleugel rechts, terras met rond hek."""
    begin()
    omgeving(bomen=[(9.6, 8, 9), (8.0, 11, 9)], helling=.14, bos=34, bos_x=(-24, 24), bos_y=(14, 32), top=(85, 190, 52, 4), vlakte=13)
    for x, y, h in ((-9.0, 6, 8), (-7.6, 9, 9), (6.0, 10, 9)):
        lariks(x, y, 0, h, int(h * 3 + x))
    cx, cy, r, n = -2.6, 1.6, 3.4, 26
    for i in range(n):                                                                               # rond van staande planken
        t = math.pi * (1 + i / (n - 1))
        x, y, d = cx + r * math.cos(t), cy + r * math.sin(t), math.degrees(t) + 90
        blok((x, y, 1.45), (.40, .10, 2.9), LARIKS[i % 3], (0, 0, d))
        if i % 5 in (1, 2, 3) and i not in (12, 13):
            blok((cx + (r + .06) * math.cos(t), cy + (r + .06) * math.sin(t), 1.65), (.42, .05, 1.2), RAAM, (0, 0, d), gloei=1.3)
    blok((cx, cy - r - .10, 1.15), (1.15, .12, 2.2), '#8a5426')
    krans(cx, cy - r - .22, 1.5, .3)
    draaivorm((cx, cy, 2.85), [(r + .85, 0), (r + .85, .16)], OUDHOUT, 36)
    draaivorm((cx, cy, 2.98), [(r + .95, 0), (r + .95, .42), (r + .1, .85), (1.6, 1.35), (0, 1.5)], SNEEUW, 36)
    draaivorm((cx, cy, 4.35), [(.78, 0), (.78, .85), (1.15, .85), (1.15, 1.0), (0, 1.5)], '#a5672f', 10)
    bol((cx, cy, 5.72), (.95, .95, .20), SNEEUW, n=16)
    for i in range(4):
        t = math.pi * (1.17 + .22 * i)
        blok((cx + .80 * math.cos(t), cy + .80 * math.sin(t), 4.82), (.34, .06, .5), RAAM, (0, 0, math.degrees(t) + 90), gloei=1.4)
    blok((3.2, 3.0, 1.4), (6.4, 5, 2.8), LARIKS[0])                                                   # vleugel
    planken(0.2, 6.4, .46, .1, lambda x: 2.5 + .12 * x, LARIKS, .3)
    blok((3.4, 2.8, 3.05), (7.2, 6.0, .16), OUDHOUT, (0, -6.5, 0))
    blok((3.4, 2.8, 3.38), (7.2, 6.0, .50), SNEEUW, (0, -6.5, 0), rond=.2)
    for x in (1.8, 3.4, 5.0):
        raam(x, .40, 1.5, 1.1, 1.0)
    naambord("Lärchenpavillon", (cx, cy - r - .62, 2.62), 5.2, .90, .92)
    n = 30                                                                                           # rond terrashek
    for i in range(n):
        t = math.pi * (.98 + .80 * i / (n - 1))
        if 1.42 < t / math.pi < 1.58:
            continue
        x, y = cx + 5.4 * math.cos(t), cy + 5.6 * math.sin(t)
        blok((x, y, .5), (.52, .08, 1.0), LARIKS[i % 3], (0, 0, math.degrees(t) + 90))
        bol((x, y, 1.05), (.32, .16, .09), SNEEUW, n=8)
    baniervlag(3.0, -2.8, 0, '#5b5147', 'PIZZA', 3.0, .8)
    feest(4.6, -1.8, 0, 2.2, 10)
    skis(-6.6, -4.6, 0, 5)
    klaar(a, (0, -20.5, 3.6), (0, 0, 4.0), 37)


def weltcup(a):
    """Weltcup-Abfahrt, piste 4: breed en steil met poortjes, netten en een finishdoek."""
    begin()

    def v(g, l):
        pistepaal(-3.9, -1.0, g(-3.9, -1.0), 4)
        poortjes(g, l, (7, 14, 21, 29, 38), 2.2, ('#2f6fb3', ROOD))
        for s in (-1, 1):
            for y in np.arange(4, 44, 2.4):
                x0, x1 = l(y) + s * 5.3, l(y + 2.4) + s * 5.3
                z0, z1 = g(x0, y), g(x1, y + 2.4)
                buis((x0, y, z0 - .2), (x0, y, z0 + 1.9), .05, '#f0c22c', n=8)
                mesh([(x0, y, z0 + .2), (x1, y + 2.4, z1 + .2), (x1, y + 2.4, z1 + 1.7), (x0, y, z0 + 1.7)], [(0, 1, 2, 3)], '#2f6fb3' if s < 0 else '#d2382f')
    afdaling(4, 5.0, 38, 6, .25, v)
    klaar(a, (0, -17, 3.6), (0, 0, 5.2), 38)


def schoarl(a):
    """Schoarlhütte aan de Weltcup-Abfahrt: laag en breed met twee flauwe puntgevels, bruin hout en witte muren, hoge sparren erachter."""
    begin()
    omgeving(bomen=[(4.6, 9, 11), (6.6, 10, 12), (8.4, 8, 10), (10, 9, 11), (3.0, 11, 10)], helling=.02, bos=20, bos_x=(-24, 24), bos_y=(14, 26), top=(80, 180, 58, 2), vlakte=14, boomhoogte=(4, 7))
    b = ('#7a4a2a', '#8a5630', '#6b4024')
    huis(-3.3, 6.0, 6, 2.6, 4.2, muur=b[0], hout=b, over=1.0, voor=1.5, dik=.65, rand=2.8, hout_vanaf=.3, zaad=3)
    huis(3.0, 6.4, 6, 2.6, 4.1, muur=WITMUUR, hout=b, y=.4, over=1.0, voor=1.4, dik=.65, rand=2.8, hout_vanaf=2.3, zaad=5)
    for x in (-5.4, -1.6):
        raam(x, -.10, 1.45, 1.05, 1.0)
    blok((-3.4, -.12, 1.15), (1.15, .12, 2.1), '#a26426')
    krans(-3.4, -.24, 1.5, .3)
    for x in (.9, 2.4, 3.9, 5.4):
        raam(x, .30, 1.4, 1.0, 1.0)
    naambord('Schoarlhütte', (-3.3, -1.72, 2.66), 5.0, .94, .98)
    dakrand(-3.3, -1.62, 4.0, 4.2, 2.8)
    dakrand(3.0, -1.12, 4.2, 4.1, 2.8)
    bakken((.9, 2.4, 3.9), .10, .72)
    for x, k in ((-6.2, ROOD), (-3.6, None), (-.8, None), (2.0, None)):
        tafel(x, -3.0, 0)
        if k:
            parasol(x, -2.6, 0, k, 2.4, 1.25)
    feest(-6.6, -4.8, 0, 2.2, 12)
    skis(.2, -4.6, 0, 6, 2)
    klaar(a, (0, -21, 3.3), (0, 0, 3.9), 37)


def rauchkuchl(a):
    """Stoni's Rauchkuchl bij het bergstation van de 8er-Gondelbahn: ruwe balken en steen, rode letters, houten terras op palen; geel station links."""
    begin()
    omgeving(bomen=[(-10.4, 8, 9), (9.6, 10, 8)], helling=.03, bos=30, bos_x=(-26, 26), bos_y=(14, 28), top=(82, 185, 56, 3), vlakte=15)
    b = ('#a86c38', '#b67a44', '#96602f')
    blok((-7.6, 5.4, 1.6), (6.0, 6, 3.2), '#f2c53a')                                                  # gondelstation
    blok((-7.6, 5.2, 3.35), (6.6, 6.8, .3), GRAF)
    blok((-7.6, 5.2, 3.7), (6.4, 6.6, .5), SNEEUW, rond=.2)
    blok((-7.4, 2.34, 1.4), (3.6, .06, 1.9), '#a9cbd6', gloei=.3)
    huis(-.6, 9.4, 7, 3.2, 5.0, muur=b[0], hout=b, y=.4, over=1.1, voor=1.6, dik=.6, rand=3.5, hout_vanaf=.4)
    for i in range(9):                                                                               # liggende balken
        blok((-.6, .24, .55 + .32 * i), (9.4, .20, .27), b[i % 3], rond=.08)
    rng = np.random.default_rng(4)
    for s in (-1, 1):                                                                                # stenen hoeken
        for k in range(8):
            for i in range(2):
                blok((-.6 + s * (4.5 - .42 * i), .12, .2 + .40 * k), (.41, .34, .38), ('#a39b90', '#8d867c', '#b8afa2')[int(rng.integers(3))], rond=.05)
    for x in (-3.4, -1.9, .8, 2.4):
        raam(x, .10, 1.7, 1.15, 1.25)
    blok((-.6, .10, 1.4), (1.15, .12, 2.3), '#7a4a22')
    krans(-.6, -.02, 1.7, .3)
    naambord("Stoni's Rauchkuchl", (-.6, -1.34, 3.45), 6.2, .98, .98, kl='#c8282c', plank='#f6e6c0', lijst='#7a1a1c')
    dakrand(-.6, -1.32, 5.8, 5.0, 3.5)
    schoorsteen(2.0, 3.5, 5.0, 1.6, '#8d867c')
    terras(-5.4, 4.8, -2.7, .1, .42, kl='#c98d4c', wand='#6b4526', rail=False)                          # terras
    hek(-5.4, -1.9, -2.7, .46, kl='#c98440')
    hek(.7, 4.8, -2.7, .46, kl='#c98440')
    trap(-.6, -2.85, .42, 2.2, 3)
    for x in (-4.0, 2.8):
        tafel(x, -1.4, .46)
    lichtjes(-5.4, 4.8, -2.85, 2.5, .30)
    for x in (-5.4, 4.8):
        buis((x, -2.8, .4), (x, -2.8, 2.6), .08, '#7a4a22', n=8)
    feest(-4.8, -4.6, 0, 2.3, 13)
    skis(2.4, -3.6, 0, 6, 1)
    klaar(a, (0, -21, 3.3), (0, 0, 4.2), 37)


def senderbahn(a):
    """Bergstation van de Senderbahn: laag donker gebouw met geel, de hoge zendmast en geel-zwarte gondels."""
    begin()
    g = omgeving(bomen=[(-9.8, 7, 8), (9.6, 9, 8)], helling=.10, bos=50, bos_x=(-28, 28), bos_y=(14, 36), top=(90, 200, 54, 4), vlakte=14)
    blok((-2.0, 4.4, 1.5), (8.6, 6, 3.0), GRAF)
    blok((-2.0, 1.36, 1.5), (6.4, .06, 1.7), '#a9cbd6', gloei=.4)
    for i in range(6):
        blok((-5.2 + 1.28 * i, 1.30, 1.5), (.10, .1, 1.9), '#2b2f36')
    blok((-2.0, 4.2, 3.2), (9.4, 7, .34), '#f7c81e')
    blok((-2.0, 4.2, 3.6), (9.2, 6.8, .5), SNEEUW, rond=.2)
    naambord('SENDERBAHN', (-2.0, .62, 3.18), 5.4, .92, .94, kl='#fbf7f0', plank='#1f5f96', lijst='#2b2f36')
    for i, (x, r) in enumerate(((4.7, .40), (4.7, .30), (4.7, .20))):                                  # zendmast met rood-witte top
        buis((x, 12, 1 + 6.5 * i), (x, 12, 1 + 6.5 * (i + 1)), r, ('#aeb6be', '#aeb6be', '#d8d2c4')[i], r * .8, n=12)
    for i in range(5):
        buis((4.7, 12, 13.6 + 1.0 * i), (4.7, 12, 14.6 + 1.0 * i), .24, (ROOD, '#fbf7f0')[i % 2], n=12)
    for z in (7.5, 10.4):
        draaivorm((4.7, 12, z), [(.95, 0), (.95, .22)], '#8d959c', 18)
    bergbaan(-4.6, 7, 6.2, -17, 40, 13, 3, kl='#e8b41c', g=g)
    for s in (-1, 1):
        feest(-2.0 + s * 5.2, -1.6, 0, 2.2, 14 + s)
    skis(-5.4, -.8, 0, 5, 2)
    klaar(a, (0, -21, 3.2), (0, 0, 4.9), 38)


def bergschloessl(a):
    """Bergschlössl Alpenjuwel: grote houten poort met turquoise letters, glas en een trap erachter; links het oude torentje."""
    begin()
    omgeving(bomen=[(-10, 7, 9), (8.4, 8, 9), (10, 7, 8)], helling=.26, bos=34, bos_x=(-24, 24), bos_y=(14, 32), top=(85, 190, 60, 4), vlakte=13)
    turk = '#1aa3ad'
    P = [(-4.4, 0), (-3.7, 4.7), (-.2, 6.1), (3.3, 4.7), (4.0, 0)]                                    # poort
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        L, h = math.hypot(x1 - x0, z1 - z0), math.degrees(math.atan2(z1 - z0, x1 - x0))
        blok(((x0 + x1) / 2, .5, (z0 + z1) / 2), (L + .35, 2.0, .72), '#7d6a55', (0, -h, 0), rond=.05)
        m = max(3, int(L / .5))
        for i in range(m):
            u = (i + .5) / m
            blok((x0 + (x1 - x0) * u, -.53, z0 + (z1 - z0) * u), (L / m - .06, .06, .66), ('#8f7a62', '#a08a70', '#83705a')[i % 3], (0, -h, 0))
    for (x0, z0), (x1, z1) in (((-3.9, 4.75), (-.2, 6.25)), ((-.2, 6.25), (3.5, 4.75))):
        L, h = math.hypot(x1 - x0, z1 - z0), math.degrees(math.atan2(z1 - z0, x1 - x0))
        blok(((x0 + x1) / 2, .5, (z0 + z1) / 2 + .5), (L + .3, 2.1, .36), SNEEUW, (0, -h, 0), rond=.15)
    blok((-.2, 3.6, 1.25), (6.8, 5, 2.5), '#8a5c34')                                                  # gebouw achter de poort
    blok((-.2, 1.08, 1.3), (6.6, .06, 2.1), RAAM, gloei=1.1)
    for i in range(7):
        blok((-3.4 + 1.07 * i, 1.02, 1.3), (.10, .1, 2.2), GRAF)
    blok((-.2, 1.9, 2.75), (7.0, 2.6, .2), OUDHOUT)
    for i in range(6):                                                                               # glazen balkon
        blok((-2.95 + 1.1 * i, .55, 3.25), (1.04, .05, .8), '#b9dbe2')
    blok((-.2, .5, 3.7), (6.6, .10, .08), '#dfe4ea')
    naambord('Bergschlössl', (-.2, -.72, 4.30), 6.0, 1.0, 1.04, kl='#0e7f88', plank='#fbf7f0', lijst=turk)
    for i in range(8):                                                                               # trap
        blok((1.0 + .28 * i, .2, .3 + .30 * i), (.5, .9, .08), '#6d5a48')
    buis((.9, -.25, 1.1), (3.1, -.25, 3.5), .04, '#dfe4ea', n=8)
    blok((-6.7, 3.0, 1.4), (4.6, 5, 2.8), LARIKS[1])                                                 # oud deel met torentje
    for x in (-7.9, -6.5):
        raam(x, .44, 1.5, 1.0, 1.1)
    blok((-6.7, 2.8, 2.95), (5.2, 5.8, .2), OUDHOUT)
    blok((-6.7, 2.8, 3.25), (5.1, 5.6, .5), SNEEUW, rond=.2)
    draaivorm((-6.4, 2.0, 3.3), [(1.0, 0), (1.0, 1.0), (1.5, 1.0), (.5, 1.7), (.5, 2.0), (0, 2.5)], '#7d8b96', 8)
    for x in (-6.9, -5.9):
        blok((x, 1.05, 3.85), (.55, .06, .6), RAAM, gloei=1.4)
    for x, y, t in ((-3.0, -2.4, '1820 m'), (4.9, -1.6, 'Backhendl')):                                 # turquoise borden
        blok((x, y, 1.0), (1.15, .10, 1.7), turk, (-7, 0, 0))
        blok((x, y + .22, 1.0), (1.15, .06, 1.8), GRAF, (7, 0, 0))
        letters(t, (x, y - .20, 1.2), .30, '#fbf7f0', font='AlegreyaSC-Bold.ttf', diep=.01)
    for x in (-6.0, -4.9):
        vlaggenmast(x, -2.2, 0, 5.0, ('#fbf7f0', turk), b=.7, hang=2.6)
    feest(-4.6, -3.4, 0, 2.2, 15)
    skis(1.6, -2.2, 0, 5, 1)
    klaar(a, (0, -21, 3.2), (-.1, 0, 4.3), 37)


def knappl(a):
    """Knapplhütte aan de Höfi-Abfahrt: lage brede hut onder dikke sneeuwdaken, glazen gevel, puntgevel in het midden, rode vlaggen, vuurschaal."""
    begin()
    omgeving(bomen=[(-6.4, 7, 9), (9.0, 8, 9)], helling=.04, bos=30, bos_x=(-24, 24), bos_y=(14, 28), top=(82, 185, 56, 2), vlakte=14)
    for x, y, h in ((-9.2, 6, 9), (6.6, 9, 9), (10.4, 7, 10)):
        lariks(x, y, 0, h, int(h * 5 + x))
    b = ('#5e412c', '#6d4b32', '#523825')
    blok((-.8, 3.6, 1.4), (12.6, 6, 2.8), b[0])
    langsdak(-7.0, 5.4, -.2, 7.2, 4.3, 2.8, dik=.55, over=.7)
    for i in range(10):
        x = -6.4 + 1.24 * i
        blok((x, .56, 1.45), (1.08, .06, 1.9), RAAM, gloei=1.15)
        blok((x + .62, .50, 1.45), (.13, .14, 2.3), '#3c2a1e')
    blok((-.8, .48, .42), (12.6, .14, .22), '#3c2a1e')
    planken(-3.0, 1.0, -1.02, .2, lambda q: 4.35 - .55 * abs(q + 1.0), LARIKS, .3)                       # ingang
    zadeldak(-1.0, -1.9, 2.4, 2.9, 4.6, 3.0, dik=.5)
    blok((-1.0, -1.12, 1.2), (1.5, .10, 2.2), '#ffcf7a', gloei=1.3)
    for dx in (-.8, 0, .8):
        blok((-1.0 + dx, -1.18, 1.2), (.12, .12, 2.3), '#7a4a22')
    naambord('Knapplhütte', (-1.0, -2.02, 2.92), 4.4, .92, .96)
    dakrand(-1.0, -2.02, 2.9, 4.6, 3.0)
    for x in (-5.8, -4.2, 3.0, 4.6):
        vlaggenmast(x, -2.6, 0, 3.6, ('#d8564a',), b=.7, hang=1.9)
    draaivorm((2.0, -3.4, 0), [(.25, 0), (.30, .4), (.75, .62), (.70, .66), (0, .5)], GRAF, 20)         # vuurschaal
    for i, (dx, h) in enumerate(((-.25, .7), (.05, 1.15), (.28, .8))):
        draaivorm((2.0 + dx, -3.4, .62), [(.05, 0), (.22, .22), (.12, h * .6), (0, h)], ('#ff9a2e', '#ffd24a', '#ff7a1e')[i], 12)
    for x in (-5.4, -3.2):
        tafel(x, -4.0, 0)
        vacht(x - .3, -4.9, .62, .7, zaad=int(-x))
    feest(-6.7, -1.2, 0, 2.4, 16)
    klaar(a, (0, -21, 3.3), (0, 0, 3.9), 37)


def gumpen(a):
    """Gumpenbar bij het dalstation van de Höfi-Express: glazen terrasdaken, stenen schoorsteen, paarse vlaggen en gele kussens."""
    begin()
    omgeving(bomen=[(-10, 8, 8), (10, 9, 8)], helling=-.02, bos=26, bos_x=(-26, 26), bos_y=(14, 26), top=(85, 190, 48, 0), vlakte=14, boomhoogte=(4, 6))
    paars, b = '#6b2f8a', ('#6d5a48', '#7b6753', '#5e4d3d')
    huis(-.6, 6.2, 6, 3.4, 5.3, muur=b[0], hout=b, y=1.2, over=1.0, voor=1.5, dik=.5, rand=3.7, hout_vanaf=.3)
    blok((-.6, 1.06, 1.5), (4.4, .06, 2.1), RAAM, gloei=1.2)
    for i in range(5):
        blok((-2.8 + 1.1 * i, 1.0, 1.5), (.11, .12, 2.3), GRAF)
    naambord('GUMPENBAR', (-.6, -.48, 3.72), 4.6, .98, 1.0, kl=paars, plank='#f6e6c0', lijst=OUDHOUT)
    rng = np.random.default_rng(2)                                                                    # stenen schoorsteen
    for i in range(3):
        for k in range(14):
            blok((-3.6 - .40 * i, .9, .2 + .42 * k), (.39, .8, .40), ('#a39b90', '#8d867c', '#b8afa2', '#7f7a72')[int(rng.integers(4))], rond=.05)
    blok((-4.0, .9, 6.15), (1.5, 1.1, .3), SNEEUW, rond=.12)
    for x0, x1 in ((-8.0, -4.8), (2.7, 6.6)):                                                        # glazen terrasdaken
        for i in range(4):
            x = x0 + (x1 - x0) * i / 3
            buis((x, -1.6, 0), (x, -1.6, 2.7), .08, GRAF, n=8)
            buis((x, -1.6, 2.7), (x, 2.6, 3.7), .08, GRAF, n=8)
        mesh([(x0, -1.6, 2.75), (x1, -1.6, 2.75), (x1, 2.6, 3.75), (x0, 2.6, 3.75)], [(0, 1, 2, 3)], '#b9dbe2')
        blok(((x0 + x1) / 2, 1.0, 3.55), (x1 - x0, 2.4, .26), SNEEUW, (13.4, 0, 0), rond=.1)
        blok(((x0 + x1) / 2, 2.5, 1.6), (x1 - x0, .1, 3.0), RAAM, gloei=.7)
        lichtjes(x0, x1, -1.7, 2.62, .16)
    dakrand(-.6, -.42, 4.1, 5.3, 3.7)
    for x in (-5.6, 3.0):
        baniervlag(x, -2.6, 0, paars, 'Gumpen', 3.3, .72)
    for i, x in enumerate((-3.8, -2.9, 1.0, 1.9)):
        bank(x, -2.6, 0, ('#f0c22c', paars)[i % 2])
    for x in (-3.3, 1.5):
        tafel(x, -1.4, 0)
    feest(-7.0, -3.0, 0, 2.2, 17)
    skis(4.2, -2.8, 0, 5, 3)
    klaar(a, (0, -21, 3.3), (0, 0, 4.0), 37)


def hoeflehner(a):
    """Höflehner: hotel met wit en hout aan de piste, houten huisjes en een groot dampend buitenbad ervoor."""
    begin()

    def bad(x, y):
        return -.7 * (abs(x + 1.2) < 4.6 and -8.2 < y < -2.4)
    omgeving(bomen=[(-10.4, 5, 9), (9.8, 6, 9), (-8.2, 9, 8)], helling=.20, bos=36, bos_x=(-26, 26), bos_y=(14, 34), top=(85, 190, 54, 4), vlakte=15, extra=bad,
             pad=lambda x, y: math.exp(-((x - 9.5) / 3.0) ** 2) * (y > 9))
    huis(-1.2, 9.4, 7, 6.6, 9.0, muur=WITMUUR, hout=WARM, y=2.0, over=1.6, voor=1.7, dik=.6, rand=6.3, hout_vanaf=5.8)
    for z in (1.5, 3.7):
        for x in (-4.6, -2.9, .5, 2.2):
            raam(x, 1.9, z, 1.15, 1.25, kozijn='#a26426')
    raam(-1.2, 1.9, 1.5, 1.5, 1.6, kozijn='#a26426')
    raam(-1.2, 1.9, 3.7, 1.5, 1.4, kozijn='#a26426')
    for x in (-3.6, -1.2, 1.2):
        raam(x, 1.85, 6.4, 1.05, 1.1, kozijn='#a26426')
    for z in (2.65, 5.05):
        blok((-1.2, 1.4, z - .08), (9.4, 1.1, .14), '#a26426')
        hek(-5.9, 3.5, .86, z - .02, h=.75, kl=WARM[1], dicht=True, stap=.27)
    naambord('Höflehner', (-1.2, .30, 7.55), 4.0, .98, 1.02)
    dakrand(-1.2, .18, 6.3, 9.0, 6.3)
    for s, x in ((1, -7.4), (2, 5.6)):                                                               # huisjes bij het bad
        huis(x, 3.0, 3.4, 1.9, 3.3, muur=WARM[0], hout=WARM, y=-1.6, over=.6, voor=.7, dik=.45, hout_vanaf=.3, zaad=s)
        raam(x, -1.72, 1.2, 1.0, .9)
        lichtjes(x - 2, x + 2, -2.4, 1.95, .1)
    x0, x1, y0, y1 = -5.4, 3.0, -7.8, -2.8                                                            # bad
    mesh([(x0, y0, -.02), (x1, y0, -.02), (x1, y1, -.02), (x0, y1, -.02)], [(0, 1, 2, 3)], '#2fa9c9')
    for i in range(16):
        x, y = x0 + .6 + (x1 - x0 - 1.2) * rngv(i, 1), y0 + .3 + (y1 - y0 - .6) * rngv(i, 2)
        blok((x, y, .0), (.9, .07, .02), '#8fdbe8', (0, 0, 8 * rngv(i, 3) - 4))
    for c, s in (((-1.2, y0 - .25, .02), (9.4, .5, .20)), ((-1.2, y1 + .25, .02), (9.4, .5, .20)), ((x0 - .25, -5.3, .02), (.5, 5.4, .20)), ((x1 + .25, -5.3, .02), (.5, 5.4, .20))):
        blok(c, s, '#c9b79a', rond=.04)
    for x in (-5.4, 3.0):
        blok((x, -2.3, .55), (.26, .26, .5), '#ffdf90', gloei=2.6)
        blok((x, -2.3, .85), (.36, .36, .10), SNEEUW, rond=.04)
    feest(-6.0, -1.6, 0, 2.3, 18)
    klaar(a, (0, -23, 5.4), (0, 0, 4.6), 37)


def rngv(i, k):
    return float(np.random.default_rng(100 * k + i).random())


def schmied(a):
    """Schmiedhütte aan de Ennslingalm-Abfahrt: warme blokhut in twee delen onder brede sneeuwdaken, hek met uitgezaagde hartjes."""
    begin()
    omgeving(bomen=[(-9.6, 7, 10), (-7.6, 10, 10), (-5.4, 11, 9)], helling=.02, bos=24, bos_x=(-26, 4), bos_y=(13, 26), top=(80, 180, 62, 2), vlakte=14)
    b = ('#a5552a', '#b26032', '#964a22')
    blok((-5.0, 4.4, 1.35), (6.4, 5, 2.7), b[0])
    langsdak(-8.0, -2.2, 1.6, 7.2, 4.0, 2.7, dik=.6, over=.5)
    for x in (-7.2, -5.6):
        raam(x, 1.84, 1.5, 1.05, 1.05, kozijn='#efe0bd')
    huis(.6, 8.0, 7, 3.0, 5.0, muur=b[0], hout=b, over=1.3, voor=1.6, dik=.65, rand=3.2, hout_vanaf=2.9)
    for i in range(9):
        blok((.6, -.12, .3 + .31 * i), (8.0, .20, .27), b[i % 3], rond=.09)
    for x in (-2.4, -.8, 2.1, 3.7):
        raam(x, -.26, 1.65, 1.05, 1.1, kozijn='#efe0bd', luik='#7a3a1c')
    blok((.65, -.26, 1.25), (1.15, .12, 2.2), '#7a3a1c')
    krans(.65, -.38, 1.6, .3)
    naambord('Schmiedhütte', (.6, -.62, 3.18), 5.0, .94, .98)
    raam(.6, -.12, 4.15, .9, .65, kozijn='#efe0bd', kruis=(1, 0))
    dakrand(.6, -1.72, 5.3, 5.0, 3.2)
    schoorsteen(-1.0, 3.5, 4.8, 1.5)
    terras(-7.4, 5.0, -3.4, -.2, .35, kl='#dda963', wand='#b57838', rail=False)
    for i in range(27):                                                                              # hek met hartjes
        x = -7.3 + .46 * i
        if -.4 < x < 1.6:
            continue
        blok((x, -3.42, .85), (.42, .07, .95), BLANK[i % 3])
        if i % 2:
            for s in (-1, 1):
                bol((x + s * .055, -3.47, 1.0), (.07, .03, .07), '#6b4526', n=8)
            blok((x, -3.47, .93), (.11, .03, .11), '#6b4526', (0, 45, 0))
    for x in (-5.4, 3.4):
        tafel(x, -1.8, .4)
    n = 14                                                                                           # groen-witte paal
    for i in range(n):
        buis((-3.0, -3.7, .35 * i), (-3.0, -3.7, .35 * (i + 1)), .09, ('#2f7a45', '#fbf7f0')[i % 2], n=10)
    bol((-3.0, -3.7, 5.0), .16, '#f0c22c', n=12)
    for i in range(4):                                                                               # houtstapel
        for k in range(3):
            buis((-7.8 + .34 * i, -3.9, .18 + .33 * k), (-7.8 + .34 * i, -3.0, .18 + .33 * k), .16, ('#c98d4c', '#b57838')[(i + k) % 2], n=12)
    feest(4.6, -4.4, 0, 2.2, 19)
    skis(-6.2, -4.2, 0, 5, 3)
    klaar(a, (0, -21, 3.4), (-.2, 0, 4.0), 37)


def duundi(a):
    """Du & I Alm aan de FIS-Abfahrt: blank hout boven donkere steen, grote letters, trap naar het verhoogde terras 'Hochsitz', rode parasols."""
    begin()
    omgeving(bomen=[(9.8, 9, 9), (8.6, 12, 9)], helling=.01, bos=20, bos_x=(2, 26), bos_y=(14, 26), top=(85, 190, 48, 0), vlakte=15)
    b, st = ('#cf9450', '#dca25c', '#bf8542'), ('#5f5a55', '#6d6761', '#54504c')
    huis(1.0, 7.6, 7, 3.4, 5.5, muur=st[0], hout=b, over=1.2, voor=1.6, dik=.45, rand=3.8, hout_vanaf=2.3)
    rng = np.random.default_rng(6)
    for i in range(17):
        for k in range(5):
            blok((-2.6 + .45 * i, -.04, .25 + .46 * k), (.43, .12, .43), st[int(rng.integers(3))], rond=.05)
    for x in (-1.2, 3.2):
        raam(x, -.16, 1.3, 1.5, 1.2, kozijn='#a26426')
    blok((1.0, -.16, 1.1), (1.15, .12, 2.1), '#a26426')
    krans(1.0, -.28, 1.4, .28)
    naambord('du & i alm', (1.0, -1.74, 3.42), 4.2, .98, 1.04, kl='#2b2b31', plank='#f3d9a4')
    raam(1.0, -.12, 4.3, 1.2, .7, kozijn='#a26426', kruis=(1, 0))
    dakrand(1.0, -1.72, 5.0, 5.5, 3.8)
    blok((-5.2, 2.6, 1.45), (5.0, 6, 2.9), b[0])                                                     # Hochsitz: verhoogd terras links
    planken(-7.7, -2.7, -.44, .1, 2.9, b, .3)
    blok((-5.2, 2.4, 3.0), (5.3, 6.4, .16), '#a26426')
    hek(-7.8, -2.7, -.72, 3.08, h=.85, kl=b[1], dicht=True, stap=.27)
    for x in (-7.4, -3.0):
        buis((x, 2.6, 3.0), (x, 2.6, 5.0), .11, '#a26426', n=10)
        buis((x, -.3, 3.0), (x, -.3, 5.0), .11, '#a26426', n=10)
    zadeldak(-5.2, -.9, 4.6, 3.1, 6.1, 4.9, dik=.4)
    naambord('Hochsitz', (-5.2, -1.02, 5.02), 3.0, .74, .78)
    for i in range(9):                                                                               # trap
        blok((-2.4 + .0 * i, -3.3 + .30 * i, .17 + .33 * i), (1.1, .34, .12), '#dca25c')
    buis((-1.9, -3.4, 1.0), (-1.9, -.7, 3.9), .05, '#a26426', n=8)
    for x in (-6.6, -4.2):
        raam(x, -.50, 1.5, 1.4, 1.2, kozijn='#a26426')
    for x in (4.9, -7.9):
        dichte_parasol(x, -2.2, 0, ROOD, 4.0)
    tafel(-5.6, -3.0, 0)
    tafel(2.6, -3.0, 0)
    feest(-3.6, -4.4, 0, 2.2, 20)
    skis(3.2, -4.6, 0, 4, 1)
    klaar(a, (0, -21, 3.3), (-.4, 0, 4.1), 37)


def stoeckl(a):
    """Stöcklhütte: donkere blokhut met witte ronde ingang, balkon, ligstoelen in de zon en een sneeuwheuvel voor de kinderen."""
    begin()

    def heuvel(x, y):
        return 1.5 * math.exp(-((x + 5.6) / 1.9) ** 2 - ((y + 4.4) / 1.3) ** 2)
    omgeving(bomen=[(-8.8, 7, 10), (-6.6, 9, 11), (6.8, 8, 11), (8.8, 7, 10), (4.6, 11, 11)], helling=.04, bos=26, bos_x=(-24, 24), bos_y=(13, 26), top=(82, 180, 52, 2), vlakte=13, extra=heuvel)
    b = ('#7a3f26', '#87492d', '#6b3620')
    huis(-.6, 9.0, 7, 3.0, 5.4, muur=b[0], hout=b, over=1.4, voor=1.8, dik=.65, rand=3.1, hout_vanaf=2.7)
    for i in range(9):
        blok((-.6, -.10, .3 + .31 * i), (9.0, .18, .27), b[i % 3], rond=.09)
    blok((-.6, -.35, 1.25), (2.9, .7, 2.5), WITMUUR, rond=.14)
    P = [(.62 * math.cos(math.pi * i / 12), 1.5 + .62 * math.sin(math.pi * i / 12)) for i in range(13)]
    mesh([(-.6 + .62, -.73, .05)] + [(-.6 + x, -.73, z) for x, z in P] + [(-.6 - .62, -.73, .05)], [tuple(range(15))], '#7a4a22')
    krans(-.6, -.84, 1.5, .28)
    for x in (-3.9, 2.0, 3.3):
        raam(x, -.24, 1.6, 1.0, 1.05, kozijn='#d9a35c', luik='#c98440')
    for x in (-2.4, -.6, 1.2):
        raam(x, -.12, 3.95, .85, .8, kozijn='#d9a35c')
    naambord('Stöcklhütte', (-.6, -.78, 2.88), 4.7, .92, .96)
    dakrand(-.6, -1.92, 5.9, 5.4, 3.1)
    schoorsteen(1.6, 3.5, 5.2)
    for x, k, d in ((-3.0, ROOD, 10), (1.8, '#f7f3ea', -6), (3.0, ROOD, -12)):
        ligstoel(x, -3.0, 0, k, 180 + d)
    blok((1.0, -3.6, .75), (.9, .10, 1.4), '#2f8f4a', (-7, 0, 0))                                     # groen krijtbord
    blok((1.0, -3.67, .72), (.72, .04, 1.05), '#2b2f36', (-7, 0, 0))
    letters('Kasknödel', (1.0, -3.74, .85), .17, '#fbf7f0', font='AlegreyaSC-Bold.ttf', diep=.01)
    feest(4.4, -3.8, 0, 2.2, 21)
    skis(-3.4, -4.6, 0, 4, 2)
    klaar(a, (0, -21, 3.3), (0, 0, 4.0), 37)


def fis(a):
    """FIS-Abfahrt, piste 1, tot in het dal: breed tussen hoge sparren."""
    begin()

    def v(g, l):
        pistepaal(3.4, -1.4, g(3.4, -1.4), 1)
        poortjes(g, l, (12, 24, 36), 2.6)
    afdaling(5, 4.8, 48, 11, .20, v)
    klaar(a, (0, -17, 3.6), (0, 0, 4.7), 38)


def almletters(x, y, z, s=1.):
    naambord('AlmArenA', (x, y, z + .1), 4.6 * s, 1.05 * s, 1.1 * s, kl='#d8282c', plank='#fbf7f0', lijst='#3fae4a')


def almarena(a):
    """AlmArenA aan het dalstation van de 8er-Gondelbahn: ronde zaal met een kegeldak vol gekleurd licht, houten gevel met rood-groene letters."""
    begin()
    omgeving(bomen=[(-10.4, 9, 9), (10.4, 10, 9)], helling=.26, bos=50, bos_x=(-28, 28), bos_y=(15, 36), top=(90, 200, 46, 4), vlakte=16,
             pad=lambda x, y: math.exp(-((x + 9 + .10 * y) / 3.2) ** 2) * (y > 9))
    b = ('#c9a066', '#d6ae74', '#b98f56')
    cx, cy, r, n = -1.0, 5.0, 5.4, 24
    kl = ('#b04adf', '#ff5a8a', '#3fa7ff', '#ffc04a', '#4adf9a', '#ff7a3a')
    for i in range(n):                                                                               # kegeldak met lichtbanen
        t0, t1 = 6.283 * i / n, 6.283 * (i + 1) / n
        f = lambda t, q, z: (cx + q * math.cos(t), cy + q * math.sin(t), z)
        mesh([f(t0, r, 4.0), f(t1, r, 4.0), f(t1, 3.3, 5.3), f(t0, 3.3, 5.3)], [(0, 1, 2, 3)], kl[i % 6], gloei=.9)
        mesh([f(t0, 3.3, 5.3), f(t1, 3.3, 5.3), f(t1, .7, 7.3), f(t0, .7, 7.3)], [(0, 1, 2, 3)], ('#3d4650', '#4a525c')[i % 2])
        buis(f(t0, r, 4.02), f(t0, .7, 7.32), .07, '#2b2f36', n=6)
        buis(f(t0, 3.3, 5.32), f(t1, 3.3, 5.32), .06, '#2b2f36', n=6)
    draaivorm((cx, cy, 7.25), [(.8, 0), (.8, .5), (1.05, .5), (0, 1.3)], GRAF, 14)
    buis((cx, cy, 8.4), (cx, cy, 9.6), .04, '#c9ccd2', n=6)
    mesh([(cx + .05, cy, 9.6), (cx + 1.0, cy, 9.45), (cx + .05, cy, 9.1)], [(0, 1, 2)], ROOD)
    blok((-1.0, 3.8, 1.9), (12.4, 6.6, 3.8), b[0])
    planken(-7.2, 5.2, .44, .1, 2.7, b, .32)
    blok((-1.0, .30, 3.35), (12.6, .3, 1.2), WITMUUR)
    blok((-1.0, .30, 4.05), (12.7, .5, .22), SNEEUW, rond=.09)
    almletters(-1.0, .10, 3.15, .92)
    for x in (-5.9, -4.2, 2.2, 3.9):
        raam(x, .36, 1.5, 1.35, 1.3, kozijn='#7a4a22')
    blok((-1.0, .34, 1.25), (2.7, .1, 2.4), '#ffcf7a', gloei=1.5)
    for dx in (-1.4, -.47, .47, 1.4):
        blok((-1.0 + dx, .26, 1.25), (.12, .16, 2.5), '#7a4a22')
    blok((-1.0, -.5, 2.62), (4.0, 1.7, .16), OUDHOUT)
    blok((-1.0, -.5, 2.82), (3.9, 1.6, .26), SNEEUW, rond=.1)
    for i, x in enumerate(np.arange(-6.9, 5.2, .8)):
        bol((x, .10, 2.62), .10, kl[i % 6], gloei=3.4, n=10)
    for x in (-6.0, 3.6):
        buis((x, -2.4, 0), (x, -2.4, 1.08), .08, DONKER)
        draaivorm((x, -2.4, 1.08), [(0, 0), (.6, 0), (.6, .08), (0, .08)], LICHTHOUT, 22)
        for d in (-.2, .2):
            draaivorm((x + d, -2.5, 1.16), [(0, 0), (.10, 0), (.115, .27), (0, .27)], '#e9a92c', 12)
            bol((x + d, -2.5, 1.46), (.125, .125, .07), '#fbf7f0', n=10)
    feest(-4.0, -2.6, 0, 2.5, 22)
    skis(1.6, -.6, 0, 6, 1)
    klaar(a, (0, -22, 3.2), (-.2, 0, 4.4), 38)


def almarena_binnen(a):
    """Binnen in de AlmArenA: dansvloer met lichttegels onder het ronde kegeldak, bar met lampjes, spots en discobol."""
    begin()
    W, D = 5.6, 9.
    kl = ('#b04adf', '#ff5a8a', '#3fa7ff', '#ffc04a', '#4adf9a', '#ff7a3a')
    for i in range(26):
        blok((-W + .22 + .44 * i, 1.5, -.05), (.43, 17, .1), ('#7a4a26', '#6d4121', '#825130')[i % 3])
    for i in range(7):                                                                               # dansvloer
        for j in range(7):
            blok((-2.7 + .9 * i, -2.4 + .9 * j, .03), (.86, .86, .08), kl[(i * 2 + j * 3) % 6], gloei=.55 if (i + j) % 2 else .2, rond=.02)
    b = ('#8a5a34', '#9a6840', '#7a4e2c')
    planken(-W - .2, W + .2, D, 0, 11, b, .42)
    for s in (-1, 1):
        for i in range(24):
            blok((s * (W + .2), -5 + .6 * i, 5.5), (.1, .58, 11), b[i % 3])
        for y in (-1.0, 2.6, 6.2):
            blok((s * (W - .1), y, 3.2), (.34, .34, 6.4), '#6b4526')
            blok((s * (W - .4), y, 2.7), (.26, .26, .40), '#ffcf7a', gloei=2.4)
    cx, cy, r, n = 0, 3.0, 7.4, 20
    for i in range(n):                                                                               # kegeldak van binnen
        t0, t1 = 6.283 * i / n, 6.283 * (i + 1) / n
        f = lambda t, q, z: (cx + q * math.cos(t), cy + q * math.sin(t), z)
        mesh([f(t0, 14, 2.9), f(t1, 14, 2.9), f(t1, 3.4, 7.2), f(t0, 3.4, 7.2)], [(3, 2, 1, 0)], ('#8a5a34', '#9a6840')[i % 2])
        mesh([f(t0, 3.4, 7.2), f(t1, 3.4, 7.2), f(t1, .6, 9.0), f(t0, .6, 9.0)], [(3, 2, 1, 0)], kl[i % 6], gloei=.5)
        buis(f(t0, r, 5.5), f(t0, .6, 8.9), .11, '#5b3820', n=8)
    n, R = 22, 3.0                                                                                    # bar achterin
    for i in range(n):
        t0, t1 = math.pi * (1 + i / n), math.pi * (1 + (i + 1) / n)
        p, q = (R * math.cos(t0), 7.4 + 1.6 * math.sin(t0)), (R * math.cos(t1), 7.4 + 1.6 * math.sin(t1))
        for z0, z1, k, gl, o in ((0, 1.0, b[i % 3], 0, 0), (1.0, 1.10, '#ffb04a', 2.6, .03), (1.10, 1.20, '#d9994f', 0, .12)):
            P = [(x * (1 + o / R), 7.4 + (y - 7.4) * (1 + o / 1.6), z) for z in (z0, z1) for x, y in (p, q)]
            mesh(P, [(0, 1, 3, 2)], k, gloei=gl)
    blok((0, D - .35, 1.9), (4.6, .3, 1.9), '#ffb866', gloei=.75)
    rng = np.random.default_rng(3)
    for z in (1.35, 2.05):
        blok((0, D - .62, z - .03), (4.6, .34, .07), DONKER)
        for i in range(20):
            draaivorm((-2.1 + .22 * i, D - .65, z), [(0, 0), (.075, 0), (.075, .28), (.025, .38), (.025, .50), (0, .50)], ('#2f6b3f', '#8a4a1f', '#d9a53a', '#a8332e', '#ece7dc')[int(rng.integers(5))], 10)
    blok((0, D - .5, 3.75), (6.4, .16, 1.7), WITMUUR, rond=.05)
    almletters(0, D - .66, 3.65, 1.0)
    for i in range(23):
        x = -3.3 + .3 * i
        for z in (2.95, 4.58):
            bol((x, D - .64, z), .07, GEEL, gloei=4, n=8)
    buis((0, 2.6, 8.6), (0, 2.6, 6.9), .02, '#c9ccd2', n=6)                                            # discobol
    n, m = 22, 12
    V = [(.62 * math.sin(math.pi * j / m) * math.cos(6.283 * i / n), 2.6 + .62 * math.sin(math.pi * j / m) * math.sin(6.283 * i / n), 6.35 + .62 * math.cos(math.pi * j / m)) for j in range(m + 1) for i in range(n)]
    F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m) for i in range(n)]
    mesh(V, F, ['#dfe6ee', '#aeb9c8', '#f7c8a0', '#f3f5fa'], [int(rng.integers(4)) for _ in F])
    for i, x in enumerate((-3.6, -1.9, 1.9, 3.6)):
        blok((x, 2.0, 6.1), (.34, .4, .34), '#2b2b31', (30, 0, 0))
        bol((x, 1.8, 5.92), .16, kl[i + 1], gloei=3, n=12)
    lamp((0, 1.5, 6.0), 900, (1, .62, .46), 1.4)
    lamp((-3, 4.6, 2.6), 200, (.85, .40, 1), .6)
    lamp((3, 4.6, 2.6), 200, (.40, .65, 1), .6)
    lamp((0, -3.8, 3.0), 280, (1, .78, .60), 1.4)
    camera((0, -8.4, 2.1), (0, 3, 3.1), 47)
    schilder_af(a.uit, 1350, 2400, False, a.deel, a.samples, ((1, .66, .56), .34), bol=8, schaduw=(.56, .40, .50), warm=(1.08, .98, .88))


# ---------- losse dingen ----------
WOL, ZWART = ('#fbf6ea', '#f3ecdc', '#fffaf0'), '#3a2f2c'


def hoedje(x, y, z, s=1., draai=-8):
    """De groene hoed van Onkel Wiener: rood lint, hulst en de bruine veer."""
    def teken():
        gr = '#5f9a34'
        draaivorm((x, y, z), [(0, .02), (.78, .06), (.98, .12), (1.0, .16), (.92, .15), (.62, .10)], gr, 40)
        draaivorm((x, y, z + .08), [(.64, 0), (.60, .30), (.50, .56), (.26, .68), (0, .70)], gr, 40)
        draaivorm((x, y, z + .10), [(.655, 0), (.645, .16)], '#c8282c', 40)
        P = [(-.36, .18), (-.52, .62), (-.70, 1.02), (-.98, 1.30), (-1.28, 1.42)]                      # veer
        B = [.05, .15, .19, .16, .02]
        V = []
        for i, (px, pz) in enumerate(P):
            q, w = P[min(i + 1, 4)], P[max(i - 1, 0)]
            dx, dz = q[0] - w[0], q[1] - w[1]
            L = math.hypot(dx, dz)
            for e in (-1, 1):
                V.append((x + px - e * dz / L * B[i], y - .62, z + pz + e * dx / L * B[i]))
        mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], '#b56a2c')
        for p, q in zip(P, P[1:]):
            buis((x + p[0], y - .64, z + p[1]), (x + q[0], y - .64, z + q[1]), .018, '#f3d9a4', n=6)
        for i, (dx, dz) in enumerate(((-.46, .17), (-.24, .15), (-.35, .27))):
            bol((x + dx, y - .68, z + dz), (.14, .04, .08), '#2f6b3f', n=10)
        for dx, dz in ((-.38, .14), (-.29, .19)):
            bol((x + dx, y - .74, z + dz), .055, '#d2302c', n=10)
    groep(teken, draai, (x, y, z), schaal=s)


def kop(x, y, z, s=1., kijk=(.25, -.1), hoed=True, mond=1, knip=0):
    """Schapenkop van voren, grote ogen, een brede grijns."""
    bol((x, y, z), (.42 * s, .36 * s, .52 * s), ZWART, n=30)
    bol((x, y - .20 * s, z - .22 * s), (.33 * s, .26 * s, .27 * s), '#4a3d39', n=24)
    for d in (-1, 1):
        def oor():
            bol((x + d * .60 * s, y + .02, z + .16 * s), (.30 * s, .10 * s, .13 * s), ZWART, n=18)
            bol((x + d * .62 * s, y - .06 * s, z + .15 * s), (.19 * s, .05 * s, .07 * s), '#d99a8a', n=14)
        groep(oor, d * 22, (x + d * .36 * s, y, z + .2 * s))
        ox = x + d * .165 * s
        bol((ox, y - .30 * s, z + .16 * s), (.155 * s, .09 * s, .185 * s), '#ffffff', n=24)
        if knip and d > 0:
            bol((ox, y - .32 * s, z + .20 * s), (.165 * s, .09 * s, .165 * s), ZWART, n=20)
        else:
            bol((ox + kijk[0] * .10 * s, y - .385 * s, z + (.14 + kijk[1] * .10) * s), (.075 * s, .03 * s, .095 * s), '#1c1614', n=16)
            bol((ox + kijk[0] * .10 * s + .025 * s, y - .42 * s, z + (.175 + kijk[1] * .10) * s), .022 * s, '#ffffff', n=8)
        bol((x + d * .09 * s, y - .455 * s, z - .16 * s), (.035 * s, .02 * s, .025 * s), '#1c1614', n=8)
    if mond:                                                                                         # grijns
        P = [(x + .22 * s * q, y - .455 * s + .06 * s * q * q, z - .33 * s + .075 * s * q * q) for q in np.linspace(-1, 1, 9)]
        for p, q in zip(P, P[1:]):
            buis(p, q, .020 * s, '#fbf6ea', n=6)
    rng = np.random.default_rng(4)
    for i in range(12):                                                                              # kuif
        t = math.pi * i / 11
        bol((x + .36 * s * math.cos(t), y - .05 * s, z + (.40 + .14 * math.sin(t)) * s), (.16 * s, .17 * s, .14 * s), WOL[int(rng.integers(3))], n=12)
    if hoed:
        hoedje(x + .02 * s, y, z + .52 * s, .74 * s)


def vacht_bol(c, r, n=70, zaad=1, bol_=.20):
    """Wollig lijf: een kern met krullen erop."""
    rng = np.random.default_rng(zaad)
    bol(c, [q * .96 for q in r], WOL[0], n=28)
    for i in range(n):                                                                               # gelijkmatig verdeeld over de bol
        u = 1 - 2 * (i + .5) / n
        t = 2.39996 * i
        w = math.sqrt(1 - u * u)
        d = (w * math.cos(t), w * math.sin(t), u)
        if d[1] > .55:
            continue
        q = bol_ * (.85 + .35 * rng.random())
        bol([c[k] + r[k] * d[k] * .97 for k in range(3)], (q, q * .8, q), WOL[int(rng.integers(3))], n=12)


def poot(p, q, r=.10):
    buis(p, q, r, ZWART, r * .9, n=12)
    bol(q, (r * 1.35, r * 1.6, r * .9), '#241c1a', n=12)


def schaaplos(a, B=900, H=1000, midden=(.1, .98), hoek=17):
    los(a, B, H, (midden[0], -9, midden[1] + .25), (midden[0], 0, midden[1]), hoek)


def schaap(a, hoed=True):
    """Staand, kijkt over zijn schouder naar de kijker, met de hoed."""
    begin()
    for x, y in ((-.62, .15), (-.40, -.25), (.32, .15), (.50, -.25)):
        poot((x, y, .72), (x, y, .08))
    vacht_bol((-.05, 0, 1.0), (.86, .52, .56))
    bol((-.98, 0, 1.12), (.20, .14, .15), WOL[1], n=14)
    kop(.78, -.38, 1.52, 1.0, hoed=hoed)
    schaaplos(a, 940, 1030, midden=(.24, 1.56), hoek=19)


def schaap_bloot(a):
    """Voor de diefstal: nog zonder hoed."""
    schaap(a, False)


def schaap_loop(a):
    """Rent weg, poten uit elkaar."""
    begin()
    for x, y, dx in ((-.55, .15, -.50), (-.45, -.25, -.20), (.35, .15, .28), (.45, -.25, .55)):
        poot((x, y, .82), (x + dx, y, .22))
    vacht_bol((-.05, 0, 1.05), (.90, .50, .52))
    bol((-1.02, 0, 1.24), (.20, .14, .15), WOL[1], n=14)
    kop(.88, -.36, 1.50, 1.0, kijk=(-.6, 0))
    schaaplos(a, 1000, 1010, midden=(.22, 1.60), hoek=20.4)


def schaap_ski(a):
    """Op ski's, door de knieën, stokken langs het lijf."""
    begin()
    for y, kl in ((-.42, '#d23b34'), (.18, '#d23b34')):
        blok((.10, y, .06), (2.7, .20, .07), kl, rond=.02)
        blok((1.52, y, .17), (.34, .20, .07), kl, (0, -38, 0), rond=.02)
    for x, y in ((-.50, .15), (-.36, -.38), (.30, .15), (.46, -.38)):
        poot((x, y * .7, .72), (x + .04, y, .18))
    vacht_bol((-.05, 0, .98), (.84, .52, .54))
    bol((-.96, 0, 1.12), (.20, .14, .15), WOL[1], n=14)
    kop(.76, -.38, 1.46, 1.0, kijk=(-.3, 0))
    schaaplos(a, 1000, 960, midden=(.24, 1.55), hoek=21.4)


def schaap_kop(a):
    """Alleen de kop, om ergens achter vandaan te gluren (onderkant recht afgesneden door wol)."""
    begin()
    kop(0, 0, .75, 1.0, kijk=(.55, -.1))
    vacht_bol((0, .15, .05), (.58, .36, .34), 46, 3)
    schaaplos(a, 760, 1040, midden=(.02, .99), hoek=13.4)


def schaap_zwem(a):
    """Drijft in een zwemband, alleen kop en rug boven water."""
    begin()
    vacht_bol((0, .1, .30), (.62, .50, .40), 60, 5)
    n = 28
    for i in range(n):
        t0, t1 = 6.283 * i / n, 6.283 * (i + 1) / n
        buis((.86 * math.cos(t0), .1 + .70 * math.sin(t0), .16), (.86 * math.cos(t1), .1 + .70 * math.sin(t1), .16), .22, ('#d8282c', '#fbf7f0')[i // 4 % 2], n=16)
    kop(0, -.30, 1.02, 1.0, kijk=(.1, 0), knip=1)
    schaaplos(a, 860, 1120, midden=(0, 1.18), hoek=14.8)


def schaap_dans(a):
    """Op twee poten, voorpoten in de zij, danst."""
    begin()
    poot((-.24, 0, .62), (-.36, -.05, .08), .11)
    poot((.24, 0, .62), (.52, -.05, .22), .11)
    vacht_bol((0, 0, 1.12), (.60, .48, .68), 76, 7)
    for s in (-1, 1):
        poot((s * .50, -.2, 1.40), (s * .88, -.34, 1.06), .09)
        poot((s * .88, -.34, 1.06), (s * .56, -.52, .90), .09)
    kop(0, -.30, 2.02, 1.05, kijk=(.1, 0), knip=1)
    schaaplos(a, 800, 1330, midden=(.02, 1.86), hoek=14.6)


def cabine(a):
    """Geel-blauwe cabine van de Tauern-Seilbahn met open ramen: Onkel staat erachter en kijkt erdoor."""
    begin()
    ge = '#f7c81e'
    blok((0, 0, .52), (3.0, .10, 1.04), ge, rond=.06)
    blok((0, -.07, .20), (2.96, .05, .26), '#1f5f96')
    blok((0, 0, 2.70), (3.0, .12, .40), ge, rond=.06)
    for x in (-1.42, 1.42):
        blok((x, 0, 1.75), (.16, .10, 1.65), ge)
    blok((0, 0, 2.99), (2.8, .5, .20), SNEEUW, rond=.08)
    blok((0, .1, 3.5), (.18, .16, 1.1), '#8d959c')
    blok((0, .1, 4.05), (1.5, .18, .18), '#5b626a', rond=.04)
    for x in (-.6, .6):
        buis((x, 0, 4.2), (x, .2, 4.2), .13, '#3a3a40', n=16)
    letters('HAUSER KAIBLING', (0, -.10, .66), .34, '#1c3f66', font='AlegreyaSC-Bold.ttf', diep=.01)
    lichtjes(-1.4, 1.4, -.12, 2.54, .14)
    los(a, 1250, 1750, (0, -12, 2.05), (0, 0, 2.05), 14.6)


def gondel10(a):
    """Geel-zwarte gondel van de Senderbahn met open raam."""
    begin()
    ge, zw = '#f2b41c', '#2b2b33'
    blok((0, 0, .52), (2.7, .10, 1.04), ge, rond=.08)
    P = [(-1.33, .30), (-.95, .52), (-.7, .38), (-.35, .66), (0, .42), (.3, .60), (.62, .36), (1.0, .56), (1.33, .30)]
    mesh([(x, -.08, z + .18) for x, z in P] + [(x, -.08, .06) for x, _ in P[::-1]], [tuple(range(18))[::-1]], zw)
    blok((0, 0, 2.70), (2.7, .12, .40), zw, rond=.06)
    for x in (-1.27, 1.27):
        blok((x, 0, 1.75), (.16, .10, 1.65), ge)
    blok((0, 0, 2.99), (2.5, .5, .20), SNEEUW, rond=.08)
    blok((0, .1, 3.45), (.14, .14, 1.0), '#8d959c')
    blok((0, .1, 3.98), (.8, .16, .16), '#5b626a', rond=.04)
    letters('SENDERBAHN', (0, -.10, 2.68), .32, ge, font='AlegreyaSC-Bold.ttf', diep=.01)
    los(a, 1150, 1700, (0, -12, 1.98), (0, 0, 1.98), 13.2)


def krapfen(a):
    """Bord met drie krapfen, een plek is leeg: suiker en kruimels."""
    begin()
    draaivorm((0, 0, 0), [(0, 0), (.62, 0), (.92, .10), (.94, .13), (.62, .05), (0, .05)], '#f4efe4', 44)
    draaivorm((0, 0, .004), [(.86, .105), (.90, .122)], '#2f6fb3', 44)
    for x, y in ((-.36, .20), (.06, .34), (-.10, -.22)):
        bol((x, y, .26), (.29, .29, .20), '#c98338', n=26)
        bol((x, y, .265), (.297, .297, .055), '#f0cf96', n=26)
        bol((x, y, .40), (.21, .21, .075), '#fffdf6', n=20)
    rng = np.random.default_rng(3)
    for i in range(16):
        bol((.42 + .16 * rng.normal(), -.05 + .14 * rng.normal(), .07), .028 + .02 * rng.random(), '#c98338', n=8)
    los(a, 900, 600, (0, -5, 2.6), (0, 0, .15), 21)


def wol(a):
    """Plukje schapenwol."""
    begin()
    vacht_bol((0, 0, .3), (.42, .3, .24), 34, 9, .16)
    los(a, 560, 460, (0, -6, .5), (0, 0, .30), 12)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('wat')
    p.add_argument('uit')
    p.add_argument('--deel', type=float, default=1.)
    p.add_argument('--samples', type=int, default=20)
    a = p.parse_args()
    globals()[a.wat](a)
    if a.wat.startswith('schaap'):                                                                   # ook gespiegeld, naar links
        from PIL import Image, ImageOps
        ImageOps.mirror(Image.open(a.uit)).save(a.uit.replace('.png', '_l.png'))
