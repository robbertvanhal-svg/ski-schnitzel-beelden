"""Poldi, de zoon van Onkel Wiener. Zelfde skelet, houdingen en mondvormen als Onkel (figuur2.py), maar kleiner en slanker:
bruine krullenbol in plaats van hoed en snor, donkerblauwe trui met kraag, skibril in het haar, rode halsdoek, sneakers."""
import bpy, math
from mathutils import Vector, Matrix
import figuur as F, figuur2 as G
import kind
pi = math.pi
MAAT = .87            # lengte t.o.v. Onkel; het hoofd blijft wat groter, dat maakt hem jong
HOOFD = 1.06
WEG = G.HOED + G.ZAK + ('snor.L', 'snor.R', 'krullen', 'borstzak', 'omslag.L', 'omslag.R', 'onderarm.L', 'onderarm.R', 'veters.L', 'veters.R')


def scene(q, sp):
    sc, ar, OB = G.scene(q, sp)
    K = kind.gereedschap(ar, OB)
    mat, obj, ring, buis, bol, samen, verf, schuif = K.mat, K.obj, K.ring, K.buis, K.bol, K.samen, K.verf, K.schuif
    TRUI, BOORD = mat('trui', '#2b4468'), mat('trui boord', '#1f3350')
    HAAR, LICHT = mat('haar', '#6e4021'), mat('haar licht', '#8f5a2e')
    ROOD, WIT, CREME = mat('rood', '#c9302f'), mat('wit', '#fbf3e0'), mat('knoop', '#f2e6c8')
    BAND, LENS, GLANS = mat('brilband', '#2f7a4a'), mat('brilglas', '#f39a2b', .2), mat('brilglans', '#fff0c4')
    RAND, SCHIL, WENK = mat('brilrand', '#262431'), mat('citroenschil', '#f0b81f'), mat('wenkbrauw', '#4a2914')
    K.slanker()
    for s, sg in (('L', 1), ('R', -1)):
        El, Po = (ar.data.bones[b + s].head_local.copy() for b in ('onderarm.', 'hand.'))
        verf('mouw.' + s, TRUI)
        # lange mouw met geribde boord
        q = (Po - El).normalized()
        v, f = buis([El - q * .05, El - q * .02] + [El.lerp(Po, i / 8) for i in range(1, 9)], [.06, .084] + [.084 - .012 * i / 8 for i in range(1, 9)], 22)
        obj('mouw onder.' + s, v, f, TRUI, 'onderarm.' + s)
        v, f = buis([Po - q * .065, Po - q * .06, Po - q * .008, Po], [.066, .080, .080, .066], 22)
        obj('boord.' + s, v, f, BOORD, 'onderarm.' + s)
        # sneakers: rood met witte zool, neus en veters
        verf('schoen.' + s, ROOD)
        verf('zool.' + s, WIT)
        x = sg * .165
        obj('neus.' + s, *bol((x, -.225, .075), (.098, .085, .062), 20, 12), WIT, 'voet.' + s)
        L = [buis([(x - .055, -.125 - .032 * i, .222 - .030 * i), (x, -.158 - .032 * i, .225 - .032 * i), (x + .055, -.125 - .032 * i, .222 - .030 * i)], .0095, 8) for i in range(3)]
        obj('veters.' + s, *samen(*L), WIT, 'voet.' + s)
    # ---- trui met kraag
    verf('overhemd', TRUI)
    for n in OB:
        if n.startswith('knoop '):
            verf(n, CREME)
        if n.startswith('kraag.'):
            verf(n, BOORD)
            schuif(n, lambda q: Vector((q.x * 1.0, q.y * .97 - .006, q.z + .002)))
    # ---- halsdoek in de ruit van Onkels overhemd
    ruit = bpy.data.materials['OW ruitoverhemd']
    R, n, k = [], 40, 5
    for j in range(k):
        u = j / (k - 1)
        z, r = 1.365 - .085 * u, .128 + .05 * math.sin(u * pi * .62)
        R.append(((0, -.008, z), (r, 0, 0), (0, r * .92, 0)))
    v, f = ring(R, n, False)
    m = len(v)
    # punt van de doek op de borst
    pt = [(-.135, -.125, 1.300), (.135, -.125, 1.300), (0, -.262, 1.165)]
    N = 8
    idx = {}
    for i in range(N + 1):
        for j in range(N + 1 - i):
            a, b = i / N, j / N
            w = Vector(pt[0]) * (1 - a - b) + Vector(pt[1]) * a + Vector(pt[2]) * b
            w.y -= .075 * (1 - (w.x / .135) ** 2) * (1 - b) + .012
            idx[i, j] = len(v)
            v.append(w)
    for i in range(N):
        for j in range(N - i):
            f.append((idx[i, j], idx[i + 1, j], idx[i, j + 1]))
            if i + j < N - 1:
                f.append((idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]))
    o = obj('halsdoek', v, f, ruit, 'romp')
    uv = o.data.uv_layers.new()
    for l in o.data.loops:
        w = v[l.vertex_index]
        uv.data[l.index].uv = ((math.atan2(w.x, -w.y) * 4.2, w.z * 15) if l.vertex_index < m else (w.x * 15 + w.z * 15, w.z * 15 - w.x * 15))
    # ---- schijfje citroen op de borst: hoort bij vaders schnitzel
    p = Vector((.142, -.292, 1.165))
    Q = Matrix.Rotation(.45, 3, 'Z')
    schijf = lambda r, d, y: ring([(p + Q @ Vector((0, y0, 0)), Q @ Vector((r, 0, 0)), Q @ Vector((0, 0, r))) for y0 in (y, y - d)], 26)
    obj('citroen schil', *schijf(.062, .045, .028), SCHIL, 'romp')
    obj('citroen wit', *schijf(.052, .004, -.016), WIT, 'romp')
    L = []
    for i in range(7):
        a0 = 2 * pi * i / 7
        P = [(.009, a0 + .45)] + [(.046, a0 + .09 + .72 * j / 4) for j in range(5)]
        L.append(([p + Q @ Vector((r * math.cos(a), -.0225, r * math.sin(a))) for r, a in P], [tuple(range(6))]))
    obj('citroen vlees', *samen(*L), SCHIL, 'romp', glad=False)
    # ---- gezicht: kleinere neus, stevige wenkbrauwen, mond iets hoger want er is geen snor
    nc = Vector((0, -.235, 1.575))
    schuif('neus', lambda q: nc + (q - nc) * .74 + Vector((0, .012, -.008)))
    for s in 'LR':
        verf('wenkbrauw.' + s, WENK)
        schuif('wenkbrauw.' + s, lambda q: q + Vector((0, -.004, -.006)))
    K.glimlach()
    # ---- krullen: een dikke bos bovenop, kort aan de zijkant
    C = Vector((0, .0, 1.62))
    obj('haar kap', *samen(bol((0, .052, 1.735), (.228, .200, .165), 32, 18), bol((0, .055, 1.62), (.212, .185, .165), 32, 18)), HAAR, 'hoofd')
    L = []
    for j, (z, r) in enumerate(((1.70, .222), (1.64, .224), (1.58, .216), (1.52, .195))):      # opgeschoren zijkant en nek
        for i in range(9 - j):
            a = math.radians((0 if j < 2 else 16) + (180 if j < 2 else 148) * i / (8 - j)) + .05 * math.sin(i * 5 + j * 3)
            k = .046 + .008 * math.sin(i * 2.7 + j * 1.9)
            L.append(bol((r * .97 * math.cos(a), .025 + r * .93 * math.sin(a), z + .014 * math.sin(i * 3.1 + j)), (k, k * .8, k * .9), 12, 8))
    obj('haar kort', *samen(*L), HAAR, 'hoofd')

    def krul(m_, r, dik, as_, start, slagen=1.35, kant=1):
        """Een lok die als een slakkenhuis naar binnen draait; as_ wijst van het hoofd af."""
        as_ = Vector(as_).normalized()
        x = as_.cross(Vector((0, 0, 1)))
        x = x.normalized() if x.length > .05 else Vector((1, 0, 0))
        y = x.cross(as_)
        P, D = [], []
        for i in range(22):
            u = i / 21
            a = start + kant * 2 * pi * slagen * u
            q = r * (1 - .72 * u)
            P.append(Vector(m_) + (x * math.cos(a) + y * math.sin(a)) * q + as_ * (.030 * u))
            D.append(dik * (.45 + .55 * math.sin(pi * min(1, .18 + u * .9))) if u < .97 else dik * .3)
        return buis(P, D, 10, as_)
    # rijen van krullen over de bovenkant; voorste rij valt over het voorhoofd
    rijen = [(1.850, -.178, .180, 6, .062), (1.905, -.120, .215, 7, .068), (1.965, -.050, .195, 6, .072), (1.975, .045, .190, 6, .070), (1.920, .135, .185, 6, .066), (1.830, .200, .17, 5, .062)]
    t = 0
    for j, (z, y, b, n, r) in enumerate(rijen):
        for i in range(n):
            u = (i + (.5 if j % 2 else .28)) / n * 2 - 1
            m_ = Vector((u * b * 1.12, y + .10 * u * u * (y < .1), z - .075 * u * u + .010 * math.sin(t * 2.3)))
            d = m_ - Vector((0, .03, 1.66))
            v, f = samen(bol(m_ - d.normalized() * .022, (r * .92, r * .86, r * .86), 14, 10))
            obj(f'krulbol {t}', v, f, HAAR, 'hoofd')
            obj(f'krul {t}', *krul(m_ + d.normalized() * .026, r * .74, .019, d, 1.1 * t, 1.3, 1 if t % 2 else -1), LICHT if t % 3 == 0 else HAAR, 'hoofd')
            t += 1
    # een eigenwijze krul die altijd voor zijn voorhoofd hangt
    P = [(.045 + .034 * math.sin(a) * (1 - i / 26), -.232 - .012 * math.sin(i / 8), 1.842 - .0038 * i + .022 * (math.cos(a) - 1)) for i, a in enumerate([k * .33 for k in range(20)])]
    obj('voorlok', *buis(P, [.018 - .0006 * i for i in range(20)], 10, (0, 1, 0)), LICHT, 'hoofd')
    # ---- skibril, omhoog in de krullen geschoven (alleen met bril=1)
    T = Matrix.Rotation(math.radians(-20), 3, 'X')
    B = Vector((0, .03, 1.84))

    def lens(kx, kz, e):
        v, n, k = [], 40, 7
        for j in range(k + 1):
            for i in range(n):
                a, r_ = 2 * pi * i / n, j / k
                x = abs(math.cos(a)) ** .6 * math.copysign(1, math.cos(a)) * kx * r_
                z = abs(math.sin(a)) ** .75 * math.copysign(1, math.sin(a)) * kz * r_
                v.append(B + T @ Vector((x, -.292 - e + 1.7 * x * x, z)))
        return v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]
    v1, f1 = lens(.178, .086, .014)
    v2, f2 = lens(.178, .086, -.05)
    m = len(v1)
    obj('bril rand', v1 + v2, f1 + [tuple(i + m for i in t_) for t_ in f2] + [(m - 40 + i, m - 40 + (i + 1) % 40, 2 * m - 40 + (i + 1) % 40, 2 * m - 40 + i) for i in range(40)], RAND, 'hoofd')
    obj('bril glas', *lens(.158, .066, .024), LENS, 'hoofd')
    L = []
    for x0, w in ((-.100, .017), (-.060, .008)):
        L.append(([B + T @ Vector((a, -.292 - .030 + 1.7 * a * a, b)) for a, b in ((x0 - .02, -.042), (x0 - .02 + w, -.042), (x0 + .03 + w, .042), (x0 + .03, .042))], [(0, 1, 2, 3)]))
    obj('bril glans', *samen(*L), GLANS, 'hoofd', glad=False)
    obj('bril band', *ring([(B + T @ Vector((0, 0, z)), T @ Vector((.283, 0, 0)), T @ Vector((0, .278, 0))) for z in (-.030, -.026, .026, .030)], 44, False), BAND, 'hoofd')
    K.klaar()
    return sc, ar, OB


def zet(p):
    p = dict(p)
    bril = p.pop('bril', None)
    kind.zet(p, MAAT, HOOFD, WEG)
    for n in F.OB:
        if n.startswith('Z bril'):
            F.OB[n].hide_render = not bril
