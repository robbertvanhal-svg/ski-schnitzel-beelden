"""Kerstfilm van de familie Wiener: het winterpad naar het dorp in de avondschemering, en de losse dingen voor het verhaal.

  python decors3d/familiekerst.py kerstpad beelden/achtergronden/kerstpad.jpg [--deel .4]
  python decors3d/familiekerst.py sneeuwbal beelden/dingen/sneeuwbal.png        (of feesttafel, sneeuwkap, reuzenbreze, kersthart, cadeau_rood, cadeau_groen, cadeau_blauw)
"""
from reiteralm import *
from kaibling import groep
from kerst import GOUD, GROEN as DEN, bord3d, citroen, kaars, lap

BROOD, ZOUT = '#b5651f', '#fbf6ea'


def kerk(x, y, z, s=1.):
    """Dorpskerkje met spitse rode toren."""
    blok((x, y, z + 3.2 * s), (2.0 * s, 2.0 * s, 6.4 * s), PLEISTER)
    buis((x, y, z + 6.4 * s), (x, y, z + 11.2 * s), 1.62 * s, '#b23a2c', .03, n=4)
    bol((x, y, z + 11.3 * s), .14 * s, '#e8b23a')
    blok((x, y - 1.05 * s, z + 5.1 * s), (.62 * s, .08, 1.0 * s), '#5b3218')
    blok((x, y - 1.03 * s, z + 3.0 * s), (.50 * s, .06, .9 * s), RAAM, gloei=1.2)
    for q in (-1, 1):
        blok((x, y - .98 * s, z + 6.42 * s), (2.3 * s, .3, .18 * s), SNEEUW, rond=.05)


def lantaarnpaal(x, y, z, h=1.9):
    buis((x, y, z - .2), (x, y, z + h), .055, DONKER, n=8)
    blok((x, y, z + h + .20), (.30, .30, .40), '#ffd98a', gloei=2.6)
    for a in (-1, 1):
        for b in (-1, 1):
            blok((x + a * .15, y + b * .15, z + h + .20), (.045, .045, .44), DONKER)
    buis((x, y, z + h + .42), (x, y, z + h + .66), .27, DONKER, .02, n=4)
    bol((x, y, z + h + .60), (.24, .24, .09), SNEEUW, n=14)


def kerstpad(a):
    """Aangewalst pad langs lantaarns en sparren naar een verlicht dorpje met kerk; roze-blauwe avondlucht."""
    begin()
    weg = lambda y: 1.5 * math.sin((y + 2) / 6.5) * min(1, max(0, (y + 3) / 6))                    # het pad kronkelt naar het dorp
    g = omgeving(bomen=[(-5.6, 3.6, 6.4), (6.1, 5.0, 7.0), (-7.4, 7.2, 7.8), (8.0, 9.5, 8.0)], helling=.07, bos=44, bos_x=(-26, 26), bos_y=(21, 37), top=(85, 175, 46, 4), vlakte=7,
                 pad=lambda x, y: .85 * math.exp(-((x - weg(y)) / (1.75 - .035 * max(0, y))) ** 4))
    for x, b, d, w, n, m, y in ((-5.0, 4.4, 4.5, 2.5, 4.6, PLEISTER, 14.5), (4.9, 4.8, 4.5, 2.7, 4.9, '#b57838', 14.0), (-1.3, 3.4, 3.5, 2.2, 4.0, '#a8682e', 18.5), (9.0, 4.0, 4.0, 2.4, 4.4, PLEISTER, 17.5), (-9.4, 4.0, 4.0, 2.4, 4.4, '#b57838', 18.0)):
        def h(x=x, b=b, d=d, w=w, n=n, m=m):
            huis(x, b, d, w, n, muur=m, y=0, over=.6, voor=.8, dik=.42, zaad=int(x * 7) % 9)
            for q in (-.27, .27):
                raam(x + q * b, -.02, 1.35, .8, .85, luik='#2f7a45')
            raam(x, -.10, w + .55, .62, .62)
            lichtjes(x - b / 2 - .45, x, -.95, w + .05, 0, n - .1)
            lichtjes(x, x + b / 2 + .45, -.95, n - .1, 0, w + .05)
        voor_ = set(bpy.data.objects)
        h()
        for o in set(bpy.data.objects) - voor_:
            o.location.y += y
            o.location.z += g(x, y) - .1
    kerk(1.9, 21, g(1.9, 21), .92)
    for i, y in enumerate((.6, 4.2, 8.0, 11.6)):
        s = -1 if i % 2 == 0 else 1
        x = weg(y) + s * 2.55
        lantaarnpaal(x, y, g(x, y))
        lamp((x, y - .5, g(x, y) + 2.0), 55, (1, .68, .34), .3)
    kerstboom(4.35, 2.2, g(4.35, 2.2), 3.5, 3)
    hek(-7.5, -3.6, 1.6, 0, .8)
    lamp((4.2, .6, 2.0), 70, (1, .70, .38), .5)
    klaar(a, (0, -15.5, 2.9), (0, 0, 3.55), 37, ((.55, .62, -.50), 2.1), omgeving=((.46, .52, .86), .85), luchtk=((.15, .22, .48), (.96, .62, .56)), schaduw=(.46, .46, .74), warm=(1.08, .98, .92))


def klomp(punten, kl=SNEEUW):
    for x, y, z, r in punten:
        bol((x, y, z), r, kl, n=18)


def sneeuwbal(a):
    begin()
    klomp([(0, 0, 0, (.32, .30, .30)), (-.12, -.12, .10, .19), (.14, -.10, -.09, .20)])
    los(a, 400, 400, (0, -6, .3), (0, 0, 0), 8.5)


def sneeuwkap(a):
    """Hoop sneeuw die op een hoed blijft liggen, zacht en bol."""
    begin()
    klomp([(0, 0, .10, (.50, .30, .26)), (-.30, -.04, .02, (.36, .28, .15)), (.34, -.04, .00, (.38, .28, .15)), (.10, -.03, .16, (.36, .28, .26)), (-.12, -.03, .17, (.32, .28, .22)),
           (-.50, -.10, -.03, (.16, .16, .09)), (.58, -.10, -.05, (.17, .16, .08)), (.05, -.16, -.04, (.30, .16, .11))])
    los(a, 700, 460, (0, -6, .4), (0, 0, .12), 15)


def reuzenbreze(a):
    """Enorme Breze met zout en een rode strik."""
    begin()
    P, D = [], []
    for i in range(121):
        t = -3.95 + 7.9 * i / 120
        P.append(((3.3 - .4 * t * t) * math.sin(t) * .20, -.09 * math.cos(t * 1.55), (2.5 - .3 * t * t) * math.cos(t) * .20))
        D.append(.055 + .062 * max(0, math.cos(t / 3.95 * math.pi / 2)) ** 1.1)
    for p, q, r in zip(P, P[1:], D):
        bol(p, r, BROOD, n=16)
    rng = np.random.default_rng(3)
    for i in range(12, 110, 2):
        p, r, w = P[i], D[i], 1.6 * (rng.random() - .5)
        bol((p[0] + r * .7 * math.sin(w), p[1] - r * .92, p[2] + r * .7 * math.cos(w * 2) * .5), (.024, .015, .020), ZOUT, n=8)
    z = max(p[2] for p in P) + .02
    for s in (-1, 1):
        bol((s * .13, -.15, z), (.15, .06, .10), ROOD, n=16)
        buis((s * .03, -.16, z - .04), (s * .14, -.17, z - .34), .05, ROOD, .035, n=8)
    bol((0, -.20, z), .055, ROOD, n=12)
    los(a, 900, 800, (0, -8, .3), (0, 0, .06), 13.5)


def kersthart(a):
    """Lebkuchenherz aan een lint, met suikerrand en 'Meine Resi'."""
    begin()
    n, s = 60, .62
    R = [(s * math.sin(t) ** 3, s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 15) for t in (6.283 * i / n for i in range(n))]
    V = [(0, -.12, 0)] + [(k * x, y, k * z) for k, y in ((.88, -.12), (1, -.05), (1, .08)) for x, z in R]
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(2) for i in range(n)]
    mesh(V, F, '#8a4a22', glad=False)
    for i in range(4, n - 3, 2):
        bol((.90 * R[i][0], -.13, .90 * R[i][1]), (.042, .03, .042), ZOUT if i % 4 else '#e8414a', n=10)
    letters('Meine', (0, -.14, .17), .30, ZOUT, diep=.012)
    letters('Resi', (0, -.14, -.12), .36, ZOUT, diep=.012)
    for q in (-1, 1):
        buis((q * .16, 0, .46), (q * .30, 0, .98), .03, ROOD, n=8)
    los(a, 800, 900, (0, -8, .15), (0, 0, .14), 11.5)


def cadeau(a, kl, lint):
    begin()
    blok((0, 0, .42), (1.0, .8, .84), kl, rond=.02)
    blok((0, 0, .90), (1.10, .90, .16), kl, rond=.02)
    blok((0, 0, .47), (.18, .84, 1.03), lint)
    blok((0, -.42, .90), (1.11, .08, .06), lint)
    for s in (-1, 1):
        bol((s * .20, -.05, 1.10), (.22, .10, .13), lint, n=18)
        buis((s * .05, -.30, 1.02), (s * .26, -.44, .99), .05, lint, .04, n=8)
    bol((0, -.10, 1.08), .09, lint, n=14)
    los(a, 640, 660, (0, -7, 1.9), (0, 0, .58), 11.5)


def cadeau_rood(a):
    cadeau(a, ROOD, '#e8b23a')


def cadeau_groen(a):
    cadeau(a, '#2f7a48', '#f6efe0')


def cadeau_blauw(a):
    cadeau(a, '#2f6fa8', '#e8b23a')


def cadeau_doos(a, kl, lint):
    """Pakje zonder deksel; wat erin zit komt erachter vandaan omhoog."""
    begin()
    for x, y, b, d in ((0, -.38, 1.0, .05), (0, .38, 1.0, .05), (-.475, 0, .05, .8), (.475, 0, .05, .8)):
        blok((x, y, .42), (b, d, .84), kl)
    blok((0, 0, .06), (.9, .7, .05), '#f1e7d2')
    blok((0, -.41, .42), (.18, .03, .85), lint)
    for i in range(14):                                                                              # vloeipapier over de rand
        x = -.42 + .84 * i / 13
        bol((x, -.30 + .05 * (i % 2), .86 + .03 * (i % 3)), (.07, .07, .07), '#fbf6ea', n=8)
    los(a, 640, 660, (0, -7, 1.9), (0, 0, .58), 11.5)


def cadeau_deksel(a, kl, lint):
    begin()
    blok((0, 0, .90), (1.10, .90, .16), kl, rond=.02)
    blok((0, 0, .90), (.18, .93, .18), lint)
    blok((0, 0, .90), (1.13, .10, .175), lint)
    for s in (-1, 1):
        bol((s * .20, -.05, 1.10), (.22, .10, .13), lint, n=18)
        buis((s * .05, -.30, 1.02), (s * .26, -.44, .99), .05, lint, .04, n=8)
    bol((0, -.10, 1.08), .09, lint, n=14)
    los(a, 640, 660, (0, -7, 1.9), (0, 0, .58), 11.5)


KLEUREN = dict(rood=(ROOD, '#e8b23a'), groen=('#2f7a48', '#f6efe0'), blauw=('#2f6fa8', '#e8b23a'))
for _k, _v in KLEUREN.items():
    globals()[f'doos_{_k}'] = lambda a, v=_v: cadeau_doos(a, *v)
    globals()[f'deksel_{_k}'] = lambda a, v=_v: cadeau_deksel(a, *v)


def schnitzelkussen(a):
    """Zacht kussen in de vorm van een schnitzel, met een citroenschijf erop geborduurd en stiksels."""
    begin()
    n, V, F = 48, [], []
    straal = lambda t: 1 + .07 * math.sin(3 * t + 1) + .04 * math.sin(7 * t)
    for j in range(17):
        q = math.pi * j / 16
        for i in range(n):
            t = 6.283 * i / n
            V.append((.98 * straal(t) * math.sin(q) ** .55 * math.cos(t), -.34 * math.cos(q) * (1 + .05 * math.sin(5 * t)), .72 * straal(t) * math.sin(q) ** .55 * math.sin(t)))
    for j in range(16):
        for i in range(n):
            F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
    mesh(V, F, '#dd9434', glad=True)
    for i in range(40):
        t = 6.283 * i / 40
        bol((.90 * straal(t) * math.cos(t), -.17, .655 * straal(t) * math.sin(t)), (.030, .02, .030), '#fbf0cf', n=8)
    buis((.26, -.30, .16), (.26, -.36, .16), .25, '#f3cf3a', n=30)
    buis((.26, -.33, .16), (.26, -.375, .16), .21, '#fdf3b0', n=30)
    for i in range(6):
        t = 6.283 * i / 6 + .3
        blok((.26 + .10 * math.cos(t), -.385, .16 + .10 * math.sin(t)), (.17, .012, .022), '#f3cf3a', (0, -math.degrees(t), 0))
    for x, z in ((-.40, -.10), (-.12, -.22)):                                                        # slapende oogjes
        for i in range(9):
            t = math.pi * i / 8
            bol((x + .085 * math.cos(t), -.345, z - .05 * math.sin(t)), .019, '#4a2a16', n=8)
    for i in range(9):
        t = math.pi * i / 8
        bol((-.26 + .06 * math.cos(t), -.35, -.31 - .035 * math.sin(t)), .016, '#4a2a16', n=8)
    los(a, 900, 720, (0, -8, .3), (0, 0, 0), 15.5)


def mok(a):
    begin()
    beker(0, 0)
    bol((0, 0, .15), (.055, .055, .03), '#fbf6ea', n=16)
    los(a, 420, 420, (0, -4, .55), (.012, 0, .085), 3.6)


def hapje(a):
    """Vork met een stukje schnitzel."""
    begin()
    buis((0, 0, -.62), (0, 0, .12), .030, '#c9d0d6', .024, n=10)
    blok((0, 0, .18), (.17, .03, .13), '#c9d0d6', rond=.02)
    for x in (-.065, 0, .065):
        buis((x, 0, .22), (x, 0, .46), .014, '#c9d0d6', n=8)
    bol((0, -.03, .42), (.19, .09, .13), '#dd9434', n=16)
    bol((.05, -.06, .46), (.09, .07, .07), '#c97f28', n=12)
    los(a, 300, 700, (0, -7, .2), (0, 0, -.03), 4.6)


def hartje(a):
    begin()
    n = 60
    R = [(.55 * math.sin(t) ** 3, .55 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 15) for t in (6.283 * i / n for i in range(n))]
    mesh([(0, -.16, 0)] + [(k * x, y, k * z) for k, y in ((.7, -.14), (1, 0)) for x, z in R], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 61 + i, 61 + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)], '#e2403c', glad=True)
    los(a, 300, 300, (0, -7, .2), (0, 0, 0), 11)


def snipper(a, kl):
    begin()
    blok((0, 0, 0), (.30, .05, .16), kl, (0, 25, 0))
    los(a, 160, 160, (0, -7, .2), (0, 0, 0), 4)


for _k, _v in dict(rood='#e2403c', geel='#f3c63f', groen='#4a9a5a', wit='#fbf6ea').items():
    globals()[f'snipper_{_k}'] = lambda a, v=_v: snipper(a, v)


def dorpsstraat(a):
    """Lange strook met huizen, lantaarns en sparren om langs te lopen (doorzichtig, 5400 breed)."""
    begin()
    vlak(-22, 22, -9, 6, lambda x, y: .16 * ruis(x, y, 2.6) * min(1, max(0, (abs(y + 2.2) - 1.3) / 1.5)) + .05 * max(0, y), n=200, pad=lambda x, y: math.exp(-((y + 2.4) / 1.6) ** 4))
    H = ((-17.6, 5.0, 2.6, 5.0, PLEISTER), (-10.2, 4.6, 2.5, 4.7, '#b57838'), (-2.4, 5.4, 2.8, 5.3, PLEISTER), (6.2, 4.6, 2.5, 4.7, '#a8682e'), (13.8, 5.2, 2.7, 5.1, PLEISTER))
    for i, (x, b, w, n, m) in enumerate(H):
        voor_ = set(bpy.data.objects)
        huis(x, b, 3.2, w, n, muur=m, y=0, over=.6, voor=.8, dik=.42, zaad=i + 2)
        for q in (-.30, .30):
            raam(x + q * b, -.02, 1.35, .8, .85, luik=('#2f7a45', '#b23a2c')[i % 2])
        raam(x, -.10, w + .55, .62, .62)
        blok((x, -.05, .95), (.95, .12, 1.9), DONKER)
        krans(x, -.18, 1.35, .26)
        lichtjes(x - b / 2 - .45, x, -.95, w + .05, 0, n - .1)
        lichtjes(x, x + b / 2 + .45, -.95, n - .1, 0, w + .05)
        for o in set(bpy.data.objects) - voor_:
            o.location.y += 2.4
            o.location.z += .08
        lamp((x, .6, 1.6), 60, (1, .72, .40), .5)
    for i, x in enumerate((-20.9, -13.9, -6.2, 2.0, 9.9, 17.8, 20.6)):
        spar(x + .3, 3.4 + .5 * (i % 2), 0, 4.7 + .6 * (i % 3), i)
    for x in (-14.1, -6.3, 2.3, 10.1, 18.0):
        lantaarnpaal(x, -.1, 0, 2.2)
        lamp((x, -.7, 2.3), 45, (1, .68, .34), .3)
    kerstboom(1.0, .9, 0, 2.6, 5)
    for x in (-21, -9.0, 8.2):
        hek(x, x + 2.6, .7, 0, .8)
    for x, y, r in ((-12.2, .5, .5), (4.0, .4, .42), (16.4, .5, .5)):                                 # sneeuwpoppen
        bol((x, y, r * .8), r, SNEEUW)
        bol((x, y, r * 2.05), r * .72, SNEEUW)
        bol((x, y, r * 3.0), r * .50, SNEEUW)
        buis((x, y - r * .45, r * 3.0), (x + .1, y - r * 1.0, r * 2.95), .07 * r * 2, '#e8812a', .01, n=8)
        for s in (-1, 1):
            bol((x + s * r * .17, y - r * .46, r * 3.14), r * .07, '#2b2b33', n=8)
            buis((x + s * r * .6, y, r * 2.2), (x + s * r * 1.45, y - .1, r * 2.65), .025, DONKER, n=6)
        for k in range(3):
            bol((x, y - r * .70, r * (1.8 + .24 * k)), r * .07, '#b3202a', n=8)
        draaivorm((x, y, r * 3.42), [(0, 0), (r * .62, 0), (r * .62, .05), (r * .36, .06), (r * .34, .34), (0, .34)], '#2b2b33', 20)
    camera((0, -60, 9.4), (0, 0, 2.05), 34)
    zon((.45, .75, -.6), 2.0, (1, .86, .78), 4)
    schilder_af(a.uit, 5400, 1500, False, a.deel, a.samples, ((.46, .52, .86), .85), bol=4, licht_wit=True, S=1.25 * a.deel, schaduw=(.46, .46, .74), warm=(1.08, .98, .92))


def sneeuwstrook(a):
    """Besneeuwde weg van dichtbij met voetstappen en sleesporen; schuift onder de lopende figuren door (doorzichtig, 5400 breed)."""
    begin()
    rng = np.random.default_rng(8)
    V = lambda x, y: .10 * ruis(x, y, 1.1) + .05 * ruis(x, y, .4, 3) + .34 * math.exp(-((y - 3.1) / .8) ** 2) * (1 + .7 * ruis(x, 0, .9, 5))
    vlak(-9, 9, -20, 3.4, V, n=260, pad=lambda x, y: .55 * math.exp(-((y + 1.6) / 2.6) ** 4) + .45 * sum(math.exp(-((y - q - .15 * math.sin(x * .7)) / .13) ** 2) for q in (-3.9, -5.0)))
    for i in range(46):                                                                              # klompjes sneeuw
        x, y, r = rng.uniform(-8.5, 8.5), rng.uniform(-9, 2.6), rng.uniform(.05, .16)
        bol((x, y, V(x, y) + r * .3), (r * 1.3, r, r * .7), SNEEUW, n=12)
    for i in range(60):                                                                              # voetstappen
        x, y = -8.6 + .29 * i, -2.0 + .32 * (i % 2) + .2 * ruis(i, 0, 5)
        bol((x, y, V(x, y) - .005), (.13, .085, .028), '#a9bbdc', n=14)
    for x in (-7.4, -3.1, 1.7, 5.9):                                                                 # grassprieten en takjes
        for k in range(5):
            buis((x + .05 * k, 2.4, V(x, 2.4) - .05), (x + .05 * k + .16 * rng.normal(), 2.3, V(x, 2.4) + .28 + .1 * rng.random()), .012, '#8a6a3a', .004, n=5)
    camera((0, -60, 15), (0, -4.0, 0), 14.2)
    zon((.45, .75, -.42), 2.2, (1, .84, .76), 3)
    schilder_af(a.uit, 5400, 1150, False, a.deel, a.samples, ((.46, .52, .86), .85), bol=4, licht_wit=True, S=1.25 * a.deel, schaduw=(.46, .46, .74), warm=(1.08, .98, .92))


def beker(x, y, z=0):
    """Rode mok met dampende (kinder)punch."""
    draaivorm((x, y, z), [(0, 0), (.062, 0), (.070, .02), (.070, .15), (.058, .15), (.055, .125), (0, .125)], ROOD, 26)
    draaivorm((x, y, z + .126), [(0, 0), (.056, 0)], '#7a2a1a', 26)
    for i in range(10):
        t = -1.4 + 2.8 * i / 9
        bol((x + .070 + .040 * math.cos(t), y, z + .078 + .042 * math.sin(t)), .013, ROOD, n=8)
    hart(x, y - .072, z + .085, .026, .008, '#f6efe0')


def feesttafel(a):
    """Kersttafel voor vier: rood kleed, vier borden met schnitzel, mokken, kaarsen en dennengroen. Midden achter is vrij voor de schnitzelberg."""
    begin()
    B, y0, y1 = 2.1, -.62, .72
    mesh([(-B, y0, 0), (B, y0, 0), (B, y1, 0), (-B, y1, 0)], [(0, 1, 2, 3)], '#b3202a')
    n = 150
    X = [(-B + 2 * B * i / n) for i in range(n + 1)]
    diep = lambda x, k: y0 - (.02 + .055 * k * (1 + math.sin(x * 11 + .8 * math.sin(3 * x))))
    R = [(0, 0), (.06, .25), (.8, 1), (.9, 1.02), (.96, 1.03), (1.7, 1.2)]
    V = [(x, diep(x, k), -z) for z, k in R for x in X]
    F = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(len(R) - 1) for i in range(n)]
    mesh(V, F, ['#b3202a', '#f1e7d2', GOUD], [(0, 0, 1, 2, 0)[j] for j in range(len(R) - 1) for i in range(n)], glad=True)
    mesh([(-B, -.52, .006), (B, -.52, .006), (B, .56, .006), (-B, .56, .006)], [(0, 1, 2, 3)], '#f6efe0')
    for y in (-.52, .56):
        blok((0, y, .008), (2 * B, .035, .012), GOUD)
    rng = np.random.default_rng(5)
    for i, x in enumerate((-.87, -.30, .28, .85)):
        def eten(i=i):
            bord3d()
            lap(-.06, -.05, .06, .42, .29, 3 + i)
            citroen(-.10, -.08, .15)
            for _ in range(10):
                bol((.30 + .07 * rng.normal(), .16 + .06 * rng.normal(), .12), .05, ('#3f9a4a', '#f2d77a')[int(rng.integers(2))], n=8)
        groep(eten, 0, (0, 0, 0), (x, -.27, .008), .46)
        for q in (-.268, .268):
            blok((x + q, -.27, .02), (.018, .26, .012), '#c9d0d6')
    for x in (-1.08, -.58, .56, 1.07):
        beker(x, .06)
    for x in (-.58, .57):                                                                            # lage kaarsen tussen de gezichten
        kaars(x, .38, .02, .13, .045, ROOD)
        for i in range(60):
            t = 6.283 * i / 60
            q = (x + .10 * math.cos(t), .38 + .09 * math.sin(t), .04)
            d = rng.normal(size=3) * (.05, .04, .03)
            buis(q, (q[0] + d[0], q[1] + d[1], max(.02, q[2] + abs(d[2]))), .024, DEN[i % 3], r2=.005, n=6)
            if i % 12 == 0:
                bol((q[0], q[1] - .02, .08), .026, (ROOD, GOUD)[(i // 12) % 2], n=10)
    los(a, 1500, 1500, (0, -8.2, 3.3), (0, 0, -.52), 18.6)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('wat', choices=['kerstpad', 'dorpsstraat', 'hartje', *(f'snipper_{k}' for k in ('rood', 'geel', 'groen', 'wit')), 'sneeuwstrook', 'schnitzelkussen', 'mok', 'hapje', *(f'{n}_{k}' for n in ('doos', 'deksel') for k in KLEUREN), 'feesttafel', 'sneeuwbal', 'sneeuwkap', 'reuzenbreze', 'kersthart', 'cadeau_rood', 'cadeau_groen', 'cadeau_blauw'])
    p.add_argument('uit')
    p.add_argument('--deel', type=float, default=1.)
    p.add_argument('--samples', type=int, default=20)
    a = p.parse_args()
    globals()[a.wat](a)
