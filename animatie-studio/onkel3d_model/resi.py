"""Tante Resi, de vrouw van Onkel Wiener. Asblonde bob met een scheiding in het midden, dirndl met een lichtgeel lijfje,
wijde tule mouwen, een schort in de ruit van Onkels overhemd en de medaille van de familieskirace."""
import math
from mathutils import Vector, Matrix
import bpy
import figuur as F, figuur2 as G
import kind
pi = math.pi
MAAT = .95
HOOFD = 1.0
WEG = G.HOED + G.ZAK + ('snor.L', 'snor.R', 'krullen', 'borstzak', 'omslag.L', 'omslag.R', 'mouw.L', 'mouw.R', 'veters.L', 'veters.R', 'kraag.L', 'kraag.R',
                        'broek', 'broekband', 'bretel.L', 'bretel.R', 'gespen.L', 'gespen.R', 'borststuk', 'latz', 'stiksel.L', 'stiksel.R',
                        'broekspijp.L', 'broekspijp.R', 'zoom.L', 'zoom.R', 'knoop 1.215', 'knoop 1.145', 'edelweiss borst', 'edelweisshart borst',
                        'edelweiss pijp.L', 'edelweiss pijp.R', 'edelweisshart pijp.L', 'edelweisshart pijp.R')


def scene(q, sp):
    sc, ar, OB = G.scene(q, sp)
    K = kind.gereedschap(ar, OB)
    mat, obj, ring, buis, bol, samen, verf, schuif, lok = K.mat, K.obj, K.ring, K.buis, K.bol, K.samen, K.verf, K.schuif, K.lok
    BLOND, LICHT, WORTEL, WENK = mat('asblond', '#d2b47c'), mat('asblond licht', '#ecd9a8'), mat('haarwortel', '#8f7047'), mat('wenkbrauw', '#7a5a38')
    LIJF, BOORD, TULE, TULED = mat('lijfje', '#f0dc92'), mat('boord', '#d9bd68'), mat('tule', '#f8e9d2'), mat('tule rand', '#ecd2b4')
    ROK, BIES, SCHOEN, ZOOL = mat('rok', '#3f6f5a'), mat('bies', '#f0dc92'), mat('schoen', '#8e2f36'), mat('schoenzool', '#4d2814')
    GOUD, WIT, ROOD, LIP, CREME = mat('goud', '#f2bd36', .35), mat('wit', '#fbf3e0'), mat('lint', '#c4262e'), mat('lippen', '#c4505a'), mat('kous', '#f7ecd0')
    ruit = bpy.data.materials['OW ruitoverhemd']
    K.slanker()
    verf('overhemd', LIJF)
    schuif('overhemd', lambda q: Vector((q.x * 1.12 * (1 - .05 * math.exp(-((q.z - .985) / .07) ** 2)), q.y * 1.10 * (1 - .04 * math.exp(-((q.z - .985) / .07) ** 2)), q.z)))
    obj('halsboord', *ring([((0, -.012, z), (r, 0, 0), (0, r * .90, 0)) for z, r in ((1.246, .204), (1.254, .220), (1.276, .206), (1.292, .180), (1.296, .150))], 36), BOORD, 'romp')
    for s, sg in (('L', 1), ('R', -1)):
        S, El, Po = (ar.data.bones[b + s].head_local.copy() for b in ('bovenarm.', 'onderarm.', 'hand.'))
        d, e = (El - S).normalized(), (Po - El).normalized()
        schuif('onderarm.' + s, lambda q: El + e * (q - El).dot(e) + (q - El - e * (q - El).dot(e)) * .74)
        schuif('hand.' + s, lambda q: Po + (q - Po) * .92)
        # wijde tule mouw: pofje met plooien en een golvende rand
        x = d.cross(Vector((0, 0, 1))).normalized()
        y = x.cross(d)

        def pof(n_, stukken, golf, m):
            v, f, n = [], [], 40
            for u, r in stukken:
                p = S.lerp(El, u)
                for i in range(n):
                    a = 2 * pi * i / n
                    k = r * (1 + golf * math.cos(8 * a))
                    v.append(p + (x * math.cos(a) + y * math.sin(a)) * k)
            for j in range(len(stukken) - 1):
                f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
            f += [tuple(range(n - 1, -1, -1)), tuple(range(len(v) - n, len(v)))]
            obj(n_ + s, v, f, m, 'bovenarm.' + s)
        pof('pofmouw.', ((-.30, .05), (-.22, .10), (-.05, .138), (.18, .152), (.42, .150), (.62, .128), (.76, .098)), .035, TULE)
        pof('mouwband.', ((.72, .094), (.74, .104), (.80, .104), (.82, .094)), 0, BOORD)
        pof('mouwrand.', ((.80, .092), (.92, .122), (1.04, .146), (1.05, .138)), .10, TULED)
        verf('schoen.' + s, SCHOEN)
        verf('zool.' + s, ZOOL)
        OB['sok.' + s].data.materials[1] = CREME
        x0 = sg * .165
        obj('schoenrand.' + s, *ring([((x0, .005, z), (r, 0, 0), (0, r * 1.05, 0)) for z, r in ((.276, .096), (.280, .112), (.312, .114), (.316, .098))], 26), WIT, 'voet.' + s)
        obj('strik.' + s, *samen(bol((x0 - .036, -.150, .235), (.036, .014, .020), 10, 6), bol((x0 + .036, -.150, .235), (.036, .014, .020), 10, 6), bol((x0, -.158, .235), (.014, .012, .014), 8, 6)), WIT, 'voet.' + s)
    # ---- rok met plooien; de onderkant beweegt half mee met de benen
    prof = [(1.000, .282), (.985, .292), (.93, .334), (.84, .386), (.72, .432), (.60, .466), (.48, .492), (.440, .498)]

    def wijd(z):
        for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
            if z1 <= z <= z0:
                return r0 + (r1 - r0) * (z0 - z) / (z0 - z1)
        return prof[-1][1] if z < .5 else prof[0][1]

    def plooi(z, a, e=0.):
        r = wijd(z) * (1 + .030 * math.cos(16 * a) * min(1, (1.0 - z) / .3)) + e
        return Vector((r * math.sin(a), -.86 * r * math.cos(a), z))

    def rokgewicht(o):
        for v in o.data.vertices:
            u = max(0, min(1, (.92 - v.co.z) / .5)) * .55
            links = max(0, min(1, .5 + v.co.x / .30))
            for n_, g in (('heup', 1 - u), ('bovenbeen.L', u * links), ('bovenbeen.R', u * (1 - links))):
                (o.vertex_groups.get(n_) or o.vertex_groups.new(name=n_)).add([v.index], g, 'REPLACE')

    def baan(n_, z0, z1, e, m, a0=-pi, a1=pi, stap=96, rijen=14, uv=False):
        v = [plooi(z0 + (z1 - z0) * j / rijen, a0 + (a1 - a0) * i / stap, e) for j in range(rijen + 1) for i in range(stap + 1)]
        w = stap + 1
        f = [(j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1) for j in range(rijen) for i in range(stap)]
        o = obj(n_, v, f, m, 'heup')
        rokgewicht(o)
        if uv:
            u = o.data.uv_layers.new()
            for l in o.data.loops:
                p = v[l.vertex_index]
                u.data[l.index].uv = (math.atan2(p.x, -p.y) * 5.2, p.z * 13)
        return o
    baan('rok', 1.0, .440, 0, ROK)
    baan('rokbies', .492, .468, .006, BIES, rijen=2)
    baan('schort', .985, .530, .014, ruit, -.68, .68, 40, uv=True)
    obj('schortband', *ring([((0, 0, z), (r, 0, 0), (0, r * .86, 0)) for z, r in ((.962, .306), (.966, .318), (1.006, .304), (1.010, .292))], 44), ROOD, 'heup')
    p = Vector((.195, -.238, .984))
    L = [bol(p + Vector((sg * .046, 0, .012)), (.046, .018, .028), 12, 8, Matrix.Rotation(-sg * .35, 3, 'Y')) for sg in (1, -1)] + [bol(p + Vector((0, -.010, 0)), (.017, .016, .017), 10, 6)]
    L += [buis([p, p + Vector((sg * .024, -.028, -.07)), p + Vector((sg * .040, -.044, -.15))], [.012, .017, .020], 8) for sg in (1, -1)]
    obj('strik schort', *samen(*L), ROOD, 'heup')
    # ---- medaille van de familieskirace
    c = Vector((0, -.312, 1.085))
    for i, (dx, m) in enumerate(((0, ROOD), (.013, WIT), (.026, ROOD))):
        L = [buis([(sg * (.004 + dx), -.312, 1.125), (sg * (.060 + dx), -.282, 1.19), (sg * (.105 + dx), -.188, 1.262), (sg * (.112 + dx), -.06, 1.300)], .0078, 8) for sg in (1, -1)]
        obj(f'lint {i}', *samen(*L), m, 'romp')
    schijf = lambda r, y0, y1, n_: ring([(c + Vector((0, y, 0)), Vector((r, 0, 0)), Vector((0, 0, r))) for y in (y0, y1)], n_)
    obj('medaille', *schijf(.054, .014, -.008, 28), GOUD, 'romp')
    ster = [c + Vector(((.036 if i % 2 == 0 else .015) * math.sin(pi * i / 5), -.0105, (.036 if i % 2 == 0 else .015) * math.cos(pi * i / 5))) for i in range(10)]
    obj('ster', ster + [c + Vector((0, -.012, 0))], [(i, (i + 1) % 10, 10) for i in range(10)], WIT, 'romp', glad=False)
    # ---- gezicht: kleine neus, dunne wenkbrauwen, wimpers, oorbellen
    nc = Vector((0, -.235, 1.575))
    schuif('neus', lambda q: nc + (q - nc) * .60 + Vector((0, .016, -.010)))
    for s, sg in (('L', 1), ('R', -1)):
        verf('wenkbrauw.' + s, WENK)
        wc = Vector((sg * .072, -.215, 1.752))
        schuif('wenkbrauw.' + s, lambda q: wc + Vector(((q.x - wc.x) * 1.0, q.y - wc.y, (q.z - wc.z) * .62 + .004)))
        L = []
        for x, z, dx, dz in ((.108, 1.700, .020, .018), (.117, 1.684, .026, .010), (.121, 1.666, .026, .000)):
            b = Vector((sg * x, -.200, z))
            L.append(buis([b, b + Vector((sg * dx * .5, -.006, dz * .35)), b + Vector((sg * dx, -.004, dz))], [.0062, .0055, .002], 8))
        obj('wimpers.' + s, *samen(*L), WENK, 'hoofd')
        obj('oorbel.' + s, *bol((sg * .236, -.022, 1.500), (.016, .016, .020), 12, 8), GOUD, 'hoofd')
    K.glimlach()
    verf('Z glimlach', LIP)
    # ---- bob: de voorste lokken vallen langs het gezicht, alles recht afgeknipt op kinhoogte
    obj('haar kap', *samen(bol((0, .066, 1.72), (.224, .194, .178), 32, 18), bol((0, .070, 1.58), (.214, .176, .180), 32, 18)), WORTEL, 'hoofd')
    n = 0
    for sg in (1, -1):
        for i in range(12):
            a = sg * math.radians(74 + 106 * i / 11)
            lok(n, a * .85, a, 1.432 + .012 * math.sin(i * 2.1) - .012 * (i > 6), .048, (BLOND, LICHT, BLOND)[(i + (sg > 0)) % 3], .012 + .016 * (i < 4), .55)
            n += 1
        for i, (a, z) in enumerate(((66, 1.428), (58, 1.440))):
            lok(n, math.radians(sg * 12), math.radians(sg * a), z, .040, LICHT if i == 0 else BLOND, .030 + .010 * i, .42)
            n += 1
        for i, a in enumerate((30, 52, 74)):                                  # volume bovenop, vanaf de scheiding opzij
            lok(n, math.radians(sg * 4), math.radians(sg * a), 1.70 - .06 * i, .046, (LICHT, BLOND, LICHT)[i], .014, .30)
            n += 1
    K.klaar()
    return sc, ar, OB


def zet(p):
    kind.zet({k: v for k, v in p.items() if k != 'bril'}, MAAT, HOOFD, WEG)
