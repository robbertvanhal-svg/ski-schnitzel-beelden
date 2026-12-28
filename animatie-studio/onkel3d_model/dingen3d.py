"""Losse dingen in 3D voor een laag "groep" (groep.py): reddingsdeken, telefoon, reddingsslee (akja), krukken en een ski.
zet({"toon": naam, ...}) laat er een zien; de plek komt van de groep."""
import math
import bpy
from mathutils import Vector, Matrix
import figuur as F, figuur2 as G
import kind
pi = math.pi
NX, NY = 46, 26
HALF = .62                                                                    # halve breedte van de deken


def lijf(u):
    """(halve breedte, hoogte) van een liggend lichaam onder de deken; u = 0 schouders, 1 voeten."""
    b = .34 - .12 * max(0, min(1, (u - .30) / .25)) + .03 * math.sin(pi * u)
    h = .43 - .06 * u + .05 * math.exp(-((u - .97) / .06) ** 2) - .05 * math.exp(-((u - .55) / .16) ** 2)
    return b, h


def scene(q, sp):
    global D
    sc, ar, OB = G.scene(q, sp)
    K = kind.gereedschap(ar, OB)
    mat, obj, ring, buis, bol, samen = K.mat, K.obj, K.ring, K.buis, K.bol, K.samen
    for n in list(OB):
        OB[n].hide_render = True
    GOUD, ZW, SCHERM, ROOD, DONKER, WIT, STAAL = (mat(n, k) for n, k in (('foliedeken', '#e6b340'), ('telefoon', '#39374a'), ('scherm', '#8fd0e0'), ('akja', '#c9302f'), ('akja binnen', '#7c1f24'),
                                                                             ('ding wit', '#fbf3e0'), ('ding staal', '#c9ced6')))
    D = {}

    def maak(naam, delen):
        D[naam] = [obj(f'{naam} {i}', v, f, m, 'root') for i, (v, f, m) in enumerate(delen)]
    v = [(0., 0., 0.)] * ((NX + 1) * (NY + 1))
    f = [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i) for j in range(NY) for i in range(NX)]
    maak('deken', [(v, f, GOUD)])
    doos = lambda x, y, z, p=(0, 0, 0): ([(p[0] + a * x, p[1] + b * y, p[2] + c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)],
                                         [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    maak('telefoon', [(*doos(.072, .015, .132), ZW), (*doos(.060, .005, .112, (0, -.0155, .004)), SCHERM), (*doos(.026, .008, .026, (.036, .016, .092)), STAAL)])      # zelfde maat als in zijn hand (figuur2.py, gsm)
    # akja: ondiepe rode bak met opstaande neus en vier stangen
    L, bin_ = [], []
    for i in range(25):
        x = -1.15 + 2.30 * i / 24
        neus = max(0, abs(x) - .90) / .25
        b, z0 = .36 * (1 - .45 * neus ** 2), .03 + .20 * neus ** 2
        P = [(-b, z0 + .27), (-b * .93, z0 + .10), (-b * .72, z0 + .01), (0, z0), (b * .72, z0 + .01), (b * .93, z0 + .10), (b, z0 + .27)]
        L.append([(x, y, z) for y, z in P])
        bin_.append([(x, y * .94, z + .022) for y, z in P])
    net = lambda R: ([p for r in R for p in r], [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(24) for j in range(6)])
    rand = [buis([L[i][k] for i in range(25)], .022, 10) for k in (0, 6)] + [buis([L[i][k] for k in range(7)], .022, 10) for i in (0, 24)]
    stang = [buis([(s * 1.12, y, .36), (s * 1.45, y, .62), (s * 1.80, y, .86)], .017, 10) for s in (1, -1) for y in (.20, -.20)]
    greep = [bol((s * 1.80, y, .86), (.05, .032, .032), 12, 8) for s in (1, -1) for y in (.20, -.20)]
    maak('akja', [(*net(L), ROOD), (*net(bin_), DONKER), (*samen(*rand), WIT), (*samen(*stang), STAAL), (*samen(*greep), ZW)])
    # onderarmkruk, handgreep op 0
    maak('kruk', [(*samen(buis([(0, 0, -.88), (0, 0, .02)], .016, 10), buis([(0, 0, .02), (0, .05, .26)], .016, 10)), STAAL), (*samen(buis([(0, .03, 0), (0, -.11, 0)], .020, 10), bol((0, 0, -.89), (.028, .028, .03), 12, 8)), ZW),
                  (*buis([(.055 * math.cos(a), .045 - .055 * math.sin(a), .25) for a in [pi * i / 10 for i in range(11)]], .017, 8), ZW)])
    # losse ski, punt naar voren (-y), midden op 0
    S_ = []
    for i in range(31):
        y = .80 - 1.60 * i / 30
        punt, hiel = max(0, -y - .58) / .22, max(0, y - .70) / .10
        b, z0 = .052 * (1 - .80 * punt ** 2.5) * (1 - .35 * hiel ** 2) * (1 - .10 * math.cos(y * 2.2)), .012 + .15 * punt ** 2 + .015 * hiel ** 2
        S_.append([(-b, y, z0), (b, y, z0), (b, y, z0 + .024), (-b, y, z0 + .024)])
    f_ = [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(30) for k in range(4)] + [(3, 2, 1, 0), (120, 121, 122, 123)]
    SKI, PUNT = mat('losse ski', '#cf2f2a'), mat('losse skipunt', '#f2c14a')
    maak('ski', [([p for r in S_ for p in r], f_, [SKI, PUNT]), (*samen(doos(.036, .10, .022, (0, .02, .058)), doos(.030, .03, .040, (0, -.16, .066)), doos(.030, .03, .044, (0, .19, .070))), ZW)])
    pl = D['ski'][0].data.polygons
    pl.foreach_set('material_index', [1 if 23 <= i // 4 < 30 and i < 120 else 0 for i in range(len(pl))])
    # sneeuwbal met straal 1: hobbelig, maar rond genoeg om te rollen
    v, f = bol((0, 0, 0), (1, 1, 1), 56, 34)
    v = [q * (1 + .035 * math.sin(5 * q[0] + 2) * math.cos(4 * q[1]) + .025 * math.sin(9 * q[2] + 4 * q[0]) + .018 * math.sin(13 * q[1] - 7 * q[2])) for q in v]
    maak('bal', [(v, f, mat('sneeuwbal', '#f4f6fb'))])
    # stoel van de lift, klem op 0, voorkant naar -y; zelfde maat als de getekende stoeltjes op de piste (decors3d/skipiste.py), met beugel
    STAAL2, SNEEUW = mat('lift staal', '#4d6579'), mat('lift sneeuw', '#f7f8fc')
    bk = lambda x, y, z, p: doos(x / 2, y / 2, z / 2, p)
    zijde = [q for s in (-1, 1) for q in (buis([(s * .78, .22, -1.75), (s * .78, .12, -2.62), (s * .78, -.42, -2.70)], .032, 10),)]
    beugel = [buis([(-.76, .16, -2.12), (-.76, -.60, -2.26), (.76, -.60, -2.26), (.76, .16, -2.12)], .026, 10)]
    maak('stoel', [(*samen(buis([(0, 0, 0), (0, 0, -.5), (0, .22, -1.75)], .040, 12), buis([(-.80, .22, -1.75), (.80, .22, -1.75)], .036, 12), *zijde), STAAL2),
                   (*samen(bk(1.50, .07, .62, (0, .19, -2.22)), bk(1.50, .56, .08, (0, -.16, -2.66))), ROOD),
                   (*samen(*beugel), mat('lift beugel', '#f0b429')), (*bol((0, .22, -1.70), (.80, .09, .055), 24, 10), SNEEUW)])
    K.klaar()
    return sc, ar, OB


def deken(p):
    """over: 0 = opgevouwen bij de voeten, 1 = tot de schouders. De rand bij de schouders is een rol waar handen aan trekken. hoog: hoe ver die rand nog optilt."""
    over, hoog, zij, lang = p.get('over', 1.), p.get('hoog', 0.), p.get('zij', 0.), 1.42
    me = D['deken'][0].data
    U = []
    for j in range(NY + 1):
        w = (j / NY - .5) * 2                                                  # -1 .. 1 over het lichaam
        for i in range(NX + 1):
            s = i / NX                                                         # 0 = voorste rand, 1 = voeten
            u = 1.02 - (1.02 - s) * over if over > .02 else 1.02 - .06 * (1 - s)
            b, h = lijf(u)
            if zij:                                                            # op de zij: smaller en hoger
                b, h = b * (1 - .12 * zij), h + zij * (.17 + .06 * math.exp(-((u - .50) / .20) ** 2))
            h += p.get('dik', 0)
            y = w * (HALF if not p.get('rand') else .43)
            a = abs(y) / b
            top = h * math.sqrt(max(0, 1 - min(1, a * .90) ** 2.6)) if a < 1.1 else 0
            z = max(.015 + .012 * math.sin(9 * u + 5 * w), top + .02)
            y *= .96 - .20 * (a > .6) * (1 - min(1, abs(w)))
            z += .013 * math.sin(31 * s * over + 7 * w) + .010 * math.sin(17 * w + 13 * s * over + 2) + .008 * math.sin(47 * s * over - 23 * w)
            z += hoog * math.exp(-s * 5.5) * (1 - .35 * w * w)
            z = max(z, p.get('rand', 0))                                       # over de rand van de slee
            rol = math.exp(-(s / .035) ** 2)                                   # dikke omgeslagen rand
            U += [lang * (u - .5), y, z + .03 * rol + (1 - over) * .16 * (1 - abs(w) ** 3) * (1 - over) ** 2]
    me.vertices.foreach_set('co', U)
    me.update()


def zet(p):
    F.zet({})
    for n, o in F.OB.items():
        o.hide_render = True
    for n, L in D.items():
        for o in L:
            o.hide_render = n != p.get('toon')
    if p.get('toon') == 'deken':
        deken(p)
