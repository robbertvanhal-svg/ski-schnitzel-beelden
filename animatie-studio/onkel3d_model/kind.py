"""Gereedschap voor het gezin van Onkel Wiener (resi.py, poldi.py, wastl.py): zelfde skelet, houdingen en mondvormen als Onkel
(figuur2.py), maar kleiner en slanker. Wie iets nieuws aantrekt, doet dat in zijn eigen bestand."""
import bpy, math
from types import SimpleNamespace
from mathutils import Vector, Matrix
import figuur as F, figuur2 as G
from onkel3d import hexc
pi = math.pi
ROMP = ('overhemd', 'broekband', 'bretel.', 'gespen.', 'borststuk', 'edelweiss borst', 'edelweisshart borst', 'knoop ', 'latz', 'stiksel.')


def gereedschap(ar, OB):
    c = bpy.data.collections['Onkel']

    def mat(n, k, r=.75):
        m = bpy.data.materials.new('PW ' + n)
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = hexc(k)
        b.inputs['Roughness'].default_value = r
        return m

    def obj(n, v, f, m, bot, mi=None, glad=True):
        me = bpy.data.meshes.new('Z ' + n)
        me.from_pydata([tuple(x) for x in v], [], f)
        for x in (m if isinstance(m, list) else [m]):
            me.materials.append(x)
        me.polygons.foreach_set('use_smooth', [glad] * len(f))
        if mi:
            me.polygons.foreach_set('material_index', mi)
        o = bpy.data.objects.new('Z ' + n, me)
        c.objects.link(o)
        o.parent = ar
        o.vertex_groups.new(name=bot).add(range(len(v)), 1, 'REPLACE')
        o.modifiers.new('s', 'ARMATURE').object = ar
        OB['Z ' + n] = o
        return o

    def ring(R, n=24, dicht=True):
        v, f = [], []
        for p, ax, ay in R:
            v += [Vector(p) + Vector(ax) * math.cos(2 * pi * i / n) + Vector(ay) * math.sin(2 * pi * i / n) for i in range(n)]
        for j in range(len(R) - 1):
            f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        if dicht:
            f += [tuple(range(n - 1, -1, -1)), tuple(range(len(v) - n, len(v)))]
        return v, f

    def buis(P, r, n=12, up=(0, 0, 1)):
        P = [Vector(p) for p in P]
        R = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            x = d.cross(Vector(up))
            x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0))
            q = r[i] if isinstance(r, list) else r
            R.append((p, x * q, x.cross(d) * q))
        return ring(R, n)

    def bol(m_, r, n=20, k=12, rot=None):
        v = []
        for j in range(k + 1):
            for i in range(n):
                t, a = pi * j / k, 2 * pi * i / n
                w = Vector((r[0] * math.sin(t) * math.cos(a), r[1] * math.sin(t) * math.sin(a), r[2] * math.cos(t)))
                v.append(Vector(m_) + (rot @ w if rot else w))
        return v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k) for i in range(n)]

    def samen(*L):
        V, Fc = [], []
        for v, f in L:
            o = len(V)
            V += list(v)
            Fc += [tuple(i + o for i in t) for t in f]
        return V, Fc

    def verf(n, m):
        OB[n].data.materials.clear()
        OB[n].data.materials.append(m)

    def schuif(n, fn):
        """Vormt een onderdeel van Onkel om, ook als er vormsleutels op zitten."""
        me = OB[n].data
        for lijst in ([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else []) + [me.vertices]:
            for w in lijst:
                w.co = fn(w.co.copy())
        me.update()
    def slanker():
        """Romp smaller, armen en benen dunner rond hun eigen as."""
        for n in list(OB):
            if n.startswith(ROMP) or n == 'broek':
                schuif(n, lambda q: Vector((q.x * (.80 + .10 * max(0, min(1, (q.z - 1.0) / .2))), q.y * .82, q.z)))
        for s, sg in (('L', 1), ('R', -1)):
            H, K = (ar.data.bones[b + s].head_local.copy() for b in ('bovenbeen.', 'onderbeen.'))
            E = ar.data.bones['onderbeen.' + s].tail_local.copy()

            def dun(k, A, B):
                d = (B - A).normalized()

                def g(q):
                    p = A + d * (q - A).dot(d)
                    return p + (q - p) * k
                return g
            for n in ('broekspijp.', 'zoom.', 'edelweiss pijp.', 'edelweisshart pijp.'):
                schuif(n + s, dun(.80, H, K))
            schuif('knie.' + s, dun(.86, H, E))
            schuif('sok.' + s, dun(.86, K, E))
            S, El, Po = (ar.data.bones[b + s].head_local.copy() for b in ('bovenarm.', 'onderarm.', 'hand.'))
            schuif('mouw.' + s, dun(.84, S, El))
            schuif('hand.' + s, lambda q, Po=Po: Po + (q - Po) * .92)
        # edelweissen iets groter, anders lopen ze dicht met inkt
        for n in list(OB):
            if n.startswith(('edelweiss ', 'edelweisshart ')):
                bij = n.replace('hart', '')
                if n == bij:
                    midden = sum((w.co for w in OB[n].data.vertices), Vector()) / len(OB[n].data.vertices)
                    for m_ in (n, n.replace('edelweiss', 'edelweisshart')):
                        schuif(m_, lambda q, c_=midden: c_ + (q - c_) * 1.35 + Vector((0, -.012, 0)))

    def glimlach():
        """Lijntje voor de dichte mond: bij Onkel zit daar zijn snor."""
        def gezicht(x, z, e):
            zz = (z - 1.59) / .235
            b = (1 - .09 * math.sin(zz * pi)) if zz < 0 else 1 - .05 * zz * zz
            return Vector((x, -.01 - .205 * b * math.sqrt(max(0, 1 - zz * zz - (x / (.215 * b)) ** 2)) - e, z))
        P = [gezicht(.082 * u, 1.462 + .034 * u * u, .004) for u in [k / 10 - 1 for k in range(21)]]
        obj('glimlach', *buis(P, [.004 + .0055 * math.sin(pi * k / 20) ** .5 for k in range(21)], 8), mat('mondlijn', '#4a1214'), 'hoofd')

    # gladde lokken over het hoofd (Wastl en Resi)
    M_, R_ = Vector((0, .022, 1.655)), (.236, .226, .235)

    def op_hoofd(a, h, e):
        """a = richting (0 = voorkant), h = hoogte -1..1 op de bol, e = dikte erbovenop."""
        r = math.sqrt(max(0, 1 - h * h)) if h > 0 else 1 - .10 * h * h
        return M_ + Vector(((R_[0] + e) * r * math.sin(a), -(R_[1] + e) * r * math.cos(a), (R_[2] + e) * h))

    def lok(n, a0, a1, eind, breed, m, uit=.0, snel=.8):
        """Platte lok van de scheiding (a0) naar zijn punt (a1); eind = hoogte van de punt in meters."""
        h1 = (eind - M_.z) / R_[2]
        P, N = [], 12
        for i in range(N + 1):
            u = i / N
            a = a0 + (a1 - a0) * u ** snel
            h = .985 + (h1 - .985) * u ** 1.25
            P.append(op_hoofd(a, h, .020 + .016 * math.sin(pi * u) + uit * u * u))
        R = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, N)] - P[max(i - 1, 0)]).normalized()
            nr = (p - M_).normalized()
            z = d.cross(nr).normalized()
            u = i / N
            b = breed * (.42 + .75 * math.sin(pi * min(1, .12 + u * .62))) * (1 if u < .8 else 1 - .85 * ((u - .8) / .2) ** 1.4)
            R.append((p, z * b, z.cross(d) * .017))
        obj(f'lok {n}', *ring(R, 12), m, 'hoofd')

    def klaar():
        for i, o in enumerate(bpy.data.objects):
            o.pass_index = i + 1
        ar.data.bones['hoofd'].inherit_scale = 'FULL'
        for s in 'LR':
            ar.data.bones['bovenarm.' + s].inherit_scale = 'FULL'
    return SimpleNamespace(**{k: v for k, v in locals().items() if callable(v)})


def zet(p, maat, hoofd, weg, hoedaan=0, verr=.45):
    """Onkels houding op een kleiner kind. Ski's en stokken rekenen met de root en gaan dus vanzelf mee."""
    p = {**p, 'ijs': 0, 'buik': 0, 'zak': 0, 'hoedaan': hoedaan, 'verr': max(verr, p.get('verr', 0))}
    P, echt = F.P, F.zet

    def kleiner(q):
        echt(q)
        P['root'].scale = [k * maat for k in P['root'].scale]
        P['hoofd'].scale = (hoofd,) * 3
    F.zet = kleiner
    try:
        G.zet(p)
    finally:
        F.zet = echt
    for n in weg:
        F.OB[n].hide_render = True
    F.OB['Z glimlach'].hide_render = max(p.get('mond', (0, 0, 0))) > .12
