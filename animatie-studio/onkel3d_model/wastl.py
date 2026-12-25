"""Wastl, de tweede zoon van Onkel Wiener. Blond haar met een scheiding in het midden, een grijsblauwe trui met oranje,
een ondeugende glimlach, oranje sneakers en altijd een Breze om zijn nek voor onderweg."""
import math
from mathutils import Vector
import figuur as F, figuur2 as G
import kind
pi = math.pi
MAAT = .80
HOOFD = 1.09
WEG = G.HOED + G.ZAK + ('snor.L', 'snor.R', 'krullen', 'borstzak', 'omslag.L', 'omslag.R', 'onderarm.L', 'onderarm.R', 'veters.L', 'veters.R',
                        'kraag.L', 'kraag.R', 'knoop 1.215', 'knoop 1.145', 'edelweiss borst', 'edelweisshart borst', 'borststuk')


def scene(q, sp):
    sc, ar, OB = G.scene(q, sp)
    K = kind.gereedschap(ar, OB)
    mat, obj, ring, buis, bol, samen, verf, schuif = K.mat, K.obj, K.ring, K.buis, K.bol, K.samen, K.verf, K.schuif
    BLOND, LICHT, WORTEL, WENK = mat('blond', '#d3a044'), mat('blond licht', '#edc56a'), mat('haarwortel', '#a87734'), mat('wenkbrauw', '#94682f')
    TRUI, BOORD, ORANJE = mat('trui', '#8fa9b5'), mat('trui boord', '#5d7a8a'), mat('oranje', '#ec7a2a')
    WIT, BROOD, KOORD = mat('wit', '#fbf3e0'), mat('breze', '#b8641f'), mat('koord', '#e0702a')
    K.slanker()
    for s, sg in (('L', 1), ('R', -1)):
        El, Po = (ar.data.bones[b + s].head_local.copy() for b in ('onderarm.', 'hand.'))
        verf('mouw.' + s, TRUI)
        q = (Po - El).normalized()
        obj('mouw onder.' + s, *buis([El - q * .05, El - q * .02] + [El.lerp(Po, i / 8) for i in range(1, 9)], [.06, .086] + [.088 - .012 * i / 8 for i in range(1, 9)], 22), TRUI, 'onderarm.' + s)
        obj('boord.' + s, *buis([Po - q * .070, Po - q * .065, Po - q * .008, Po], [.068, .082, .080, .066], 22), BOORD, 'onderarm.' + s)
        # oranje sneakers met witte zool, neus en veters
        verf('schoen.' + s, ORANJE)
        verf('zool.' + s, WIT)
        OB['sok.' + s].data.materials[1] = BOORD
        x = sg * .165
        obj('neus.' + s, *bol((x, -.225, .075), (.098, .085, .062), 20, 12), WIT, 'voet.' + s)
        L = [buis([(x - .055, -.125 - .032 * i, .222 - .030 * i), (x, -.158 - .032 * i, .225 - .032 * i), (x + .055, -.125 - .032 * i, .222 - .030 * i)], .0095, 8) for i in range(3)]
        obj('veters.' + s, *samen(*L), WIT, 'voet.' + s)
    # ---- trui met ronde geribde hals
    verf('overhemd', TRUI)
    obj('halsboord', *ring([((0, -.012, z), (r, 0, 0), (0, r * .90, 0)) for z, r in ((1.268, .165), (1.276, .182), (1.305, .165), (1.330, .140), (1.334, .118))], 36), BOORD, 'romp')
    # ---- gezicht
    nc = Vector((0, -.235, 1.575))
    schuif('neus', lambda q: nc + (q - nc) * .68 + Vector((0, .013, -.010)))
    for s in 'LR':
        verf('wenkbrauw.' + s, WENK)
        schuif('wenkbrauw.' + s, lambda q: q + Vector((0, -.004, -.010)))
    K.glimlach()
    # ---- haar: gladde lokken vanaf een scheiding in het midden, voor als twee gordijntjes, opzij en achter recht afgeknipt
    obj('haar kap', *samen(bol((0, .040, 1.70), (.226, .205, .190), 32, 18), bol((0, .056, 1.62), (.214, .184, .150), 32, 18)), WORTEL, 'hoofd')
    lok = K.lok
    n = 0
    for sg in (1, -1):
        for i in range(12):                                                 # opzij en achter
            a = sg * math.radians(64 + 116 * i / 11)
            lok(n, a * .9, a, 1.575 - .030 * min(1, i / 5) + .010 * math.sin(i * 2.3), .046, (BLOND, LICHT, BLOND)[(i + (sg > 0)) % 3], .010)
            n += 1
        for i, (a, z) in enumerate(((60, 1.635), (50, 1.668), (39, 1.698), (28, 1.722), (17, 1.742))):       # gordijntje
            lok(n, math.radians(sg * 5), math.radians(sg * a), z + .008 * math.sin(i * 4 + sg), .036, LICHT if i % 2 else BLOND, .034 if i % 2 else .012)
            n += 1
    for i, (x, z) in enumerate(((-.030, 1.778), (.026, 1.764))):            # een paar losse plukjes in de opening
        lok(100 + i, x, x * 4.2, z, .017, LICHT, .014)
    # ---- Breze aan een koord
    C, k = Vector((0, -.325, 1.050)), .050
    P, D = [], []
    for i in range(61):
        t = -3.95 + 7.9 * i / 60
        P.append(C + Vector(((3.3 - .4 * t * t) * math.sin(t) * k, -.020 * math.cos(t * 1.55), (2.5 - .3 * t * t) * math.cos(t) * k)))
        D.append(.0125 + .010 * math.cos(t / 3.95 * pi / 2) ** 1.2)
    obj('breze', *buis(P, D, 12, (0, 1, 0)), BROOD, 'romp')
    L = [bol(P[i] + Vector((.006 * math.sin(i * 3), -D[i] * .95, .008 * math.cos(i * 2))), (.0075, .005, .0075), 8, 5) for i in range(16, 46, 3)]
    obj('zout', *samen(*L), WIT, 'romp')
    top = max(P, key=lambda q: q.z).z
    L = [buis([(sg * .045, -.318, top - .02), (sg * .085, -.292, 1.195), (sg * .120, -.215, 1.270), (sg * .118, -.10, 1.325)], .0095, 8) for sg in (1, -1)]
    obj('koord', *samen(*L), KOORD, 'romp')
    K.klaar()
    return sc, ar, OB


def zet(p):
    kind.zet({k: v for k, v in p.items() if k != 'bril'}, MAAT, HOOFD, WEG)
