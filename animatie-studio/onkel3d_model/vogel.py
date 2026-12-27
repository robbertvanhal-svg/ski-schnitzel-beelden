"""Het maatje van Onkel Wiener: een alpenkauw met een roodwit geruit halsdoekje. Ongeveer 1 eenheid hoog, voorkant = -Y, rechts in beeld = +X.

Elk onderdeel hoort bij een groep (lijf, kop, snavel, vleugel ...) en zet(p) legt alle groepen op hun plek. De houding p:
  draai    graden om de lengteas, + = naar rechts in beeld      helling  graden voorover        zak    door de poten (0..1)     rek  uitrekken (1 = gewoon)
  kop      (draaien, voorover, scheef) in graden, los van het lijf       reik   de nek naar voren, in eenheden
  kijk     (x, z) -1..1    lid  0 open .. 1 dicht    frons  1 streng, -1 verbaasd    bek  0..1
  open     vleugels 0 dicht, 1 open     slag  hoek van de open vleugels, + = omhoog     punt  hoek van de vleugelpunt
  staart   graden omhoog    los  poten van de grond (0..1)    lucht  hoe hoog hij van de grond is    wieg  zijwaarts leunen in graden
"""
import math

import bpy
from mathutils import Euler, Matrix, Vector

from onkel3d import hexc

R_ = math.radians
RUST = dict(draai=0., helling=0., zak=0., rek=1., kop=(0., 0., 0.), reik=0., kijk=(0., 0.), lid=0., frons=0., bek=0., open=0., slag=0., punt=0.,
            staart=0., los=0., lucht=0., wieg=0.)
DEEL = []                      # (object, groep)
T = lambda *v: Matrix.Translation(v)
E = lambda x=0, y=0, z=0: Euler((R_(x), R_(y), R_(z)), 'XYZ').to_matrix().to_4x4()
S = lambda *v: Matrix.Diagonal((*v, 1))


def bouw(coll):
    M = {}
    def mat(n, c, r=.75):
        m = bpy.data.materials.new('V ' + n)
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = hexc(c), r
        M[n] = m
    for n, c in dict(zwart='#3d4668', donker='#2b3352', slag='#343c5e', wit='#fffaf0', pupil='#15101a', geel='#f6bd22', bek='#8e2a26',
                     poot='#e0492c', rood='#c4262e', creme='#f7ecd0', wenk='#1c1a2a').items():
        mat(n, c)

    def ob(naam, v, f, m, groep, mi=None):
        me = bpy.data.meshes.new('V ' + naam)
        me.from_pydata([tuple(x) for x in v], [], f)
        for x in m if isinstance(m, list) else [m]:
            me.materials.append(M[x])
        me.polygons.foreach_set('use_smooth', [True] * len(f))
        if mi:
            me.polygons.foreach_set('material_index', mi)
        o = bpy.data.objects.new('V ' + naam, me)
        coll.objects.link(o)
        o.pass_index = 200 + len(DEEL)
        DEEL.append((o, groep))
        return o

    def bol(naam, mx, m, groep, vorm=None, a=28, b=18, half=False):
        """Bol met straal 1, vervormd door de matrix mx; vorm(v) mag elk punt eerst verschuiven."""
        v, f = [], []
        for j in range(b + 1):
            t = math.pi * j / b * (.56 if half else 1)
            for i in range(a):
                g = 2 * math.pi * i / a
                p = Vector((math.sin(t) * math.cos(g), math.sin(t) * math.sin(g), math.cos(t)))
                v.append(mx @ (vorm(p) if vorm else p))
        for j in range(b):
            for i in range(a):
                f.append((j * a + i, (j + 1) * a + i, (j + 1) * a + (i + 1) % a, j * a + (i + 1) % a))
        return ob(naam, v, f, m, groep)

    def veer(naam, van, naar, breed, m, groep, dik=.016, n=(0, 0, 1)):
        """Een veer: plat, van smal naar rond uiteinde."""
        d = Vector(naar) - Vector(van)
        x = d.normalized()
        y = Vector(n).cross(x).normalized()
        z = x.cross(y)
        mx = Matrix((x, y, z)).transposed().to_4x4()
        mx.translation = Vector(van)
        return bol(naam, mx, m, groep, lambda p: Vector(((p.x + 1) / 2 * d.length, p.y * breed * (.62 + .38 * p.x), p.z * dik)), 20, 12)

    # lijf: peertje, met een lichtere borst door het licht
    bol('lijf', T(0, .02, 0) @ E(-24) @ S(.205, .215, .25), 'zwart', 'lijf', lambda p: Vector((p.x * (1 - .16 * p.z), p.y * (1 - .10 * p.z), p.z)), 36, 24)
    for i, x in enumerate((-.055, .055, 0)):
        veer(f'staart{i}', (x * .5, .15, -.10), (x * 1.5, .47, -.20 + .012 * (i == 2)), .055, 'donker', 'staart')
    # kop
    bol('kop', S(.182, .176, .172), 'zwart', 'kop', None, 36, 24)
    for i, (x, z, k) in enumerate(((-.05, .115, -.6), (.05, .11, .6), (0, .145, 0))):
        veer(f'kuif{i}', (x * .5, .0, .13), (x + .05 * k, .10, .15 + z), .034, 'donker', 'kop', .02, (1, 0, 0))
    for s, k in ((1, 'R'), (-1, 'L')):                         # R = rechts in beeld als hij naar ons kijkt
        oog = T(s * .079, -.112, .040) @ E(0, 0, s * 20)
        bol('oog' + k, oog @ S(.080, .066, .096), 'wit', 'kop')
        bol('pupil' + k, oog, 'pupil', 'pupil' + k, lambda p: Vector((p.x * .037, p.y * .012 - .066, p.z * .050)), 20, 12)
        bol('glans' + k, oog, 'wit', 'pupil' + k, lambda p: Vector((p.x * .011 - .012, p.y * .006 - .078, p.z * .013 + .017)), 12, 8)
        bol('lid' + k, S(.087, .075, .102), 'zwart', 'lid' + k, None, 24, 10, True)
        bol('wenk' + k, S(.062, .022, .017), 'wenk', 'wenk' + k)
    snavel = lambda diep: lambda p: Vector((p.x * .056 * (1 - ((1 - p.y) / 2) ** 1.5 * .9), -.115 - (1 - p.y) / 2 * diep, p.z * .042 * (1 - ((1 - p.y) / 2) ** 2 * .75) - .035 * ((1 - p.y) / 2) ** 3))
    bol('snavel', T(0, -.03, -.030), 'geel', 'kop', snavel(.205), 24, 16)
    bol('kaak', Matrix.Identity(4), 'geel', 'kaak', lambda p: Vector((p.x * .046 * (1 - (1 - p.y) / 2 * .8), -(1 - p.y) / 2 * .165, p.z * .022)), 20, 12)
    bol('keel', T(0, -.150, -.045) @ S(.036, .045, .016), 'bek', 'kop')
    # halsdoek: geruit
    v, f, mi, a, b = [], [], [], 40, 8
    for i in range(a):
        g = 2 * math.pi * i / a
        for j in range(b):
            h = 2 * math.pi * j / b
            r = .140 + .040 * math.cos(h)
            v.append((r * math.cos(g), r * math.sin(g) * 1.02, .046 * math.sin(h) - .020 * math.sin(-g)))
    for i in range(a):
        for j in range(b):
            f.append((i * b + j, ((i + 1) % a) * b + j, ((i + 1) % a) * b + (j + 1) % b, i * b + (j + 1) % b))
            mi.append((i // 2 + j // 2) % 2)
    ob('doek', v, f, ['rood', 'creme'], 'hals', mi)
    for q, (dx, dz) in enumerate(((-.075, -.155), (.055, -.165))):        # twee punten voor op de borst
        v, f, mi, n = [], [], [], 6
        for i in range(n + 1):
            for j in range(n + 1):
                u, w = i / n, (j / n - .5) * (.045 + .10 * math.sin(math.pi * min(1, i / n * .95)) * (1 - .35 * i / n))
                v.append((dx * u + w, -.182 - .050 * math.sin(u * 2.2) - .012 * q, -.012 + dz * u + w * .2))
        for i in range(n):
            for j in range(n):
                f.append((i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j))
                mi.append((i // 2 + j // 2) % 2)
        ob(f'punt{q}', v, f, ['rood', 'creme'], 'hals', mi)
    bol('knoop', T(0, -.190, -.012) @ S(.036, .028, .030), 'rood', 'hals')
    for s, k in ((1, 'R'), (-1, 'L')):
        # dichte vleugel: schouder met drie rijen veren naar achteren
        bol('dicht' + k, T(s * .190, .035, .015) @ E(-32, 0, -s * 7) @ S(.040, .185, .125), 'slag', 'lijf')
        for i in range(3):
            veer(f'dichtveer{i}{k}', (s * .200, .06, -.02 - .045 * i), (s * .150, .34 - .05 * i, -.13 - .035 * i), .050, 'donker', 'dicht', .018, (1, 0, 0))
        # open vleugel: x = naar buiten, y = naar achteren
        bol('arm' + k, T(s * .14, 0, 0) @ S(.17, .055, .036), 'zwart', 'arm' + k)
        for i in range(4):
            veer(f'arm{i}{k}', (s * (.05 + .065 * i), .0, -.004), (s * (.07 + .09 * i), .27 + .012 * i, -.012), .055, 'slag', 'arm' + k)
        bol('hand' + k, T(s * .11, 0, 0) @ S(.13, .042, .028), 'zwart', 'hand' + k)
        for i in range(5):
            g = R_(74 - 17 * i)
            veer(f'hand{i}{k}', (s * (.05 + .035 * i), .0, -.004), (s * (.05 + .035 * i + .30 * math.cos(g)), .30 * math.sin(g), -.010), .042, 'donker', 'hand' + k)
        bol('poot' + k, S(.017, .017, 1), 'poot', 'poot' + k, lambda p: Vector((p.x, p.y, (p.z + 1) / 2)), 12, 8)
        bol('broek' + k, T(s * .080, .03, -.185) @ S(.062, .066, .070), 'zwart', 'lijf')
        for i, (tx, ty) in enumerate(((-.045, -.085), (.0, -.105), (.045, -.085), (0, .055))):
            veer(f'teen{i}{k}', (0, 0, .012), (tx, ty, .008), .020, 'poot', 'voet' + k, .015)


def zet(p):
    """Zet alle onderdelen op hun plek; geeft het punt tussen de poten en het midden van het lijf terug."""
    p = {**RUST, **p}
    zak, los = p['zak'], p['los']
    grond = T(0, 0, p['lucht']) @ E(0, p['wieg'], 0) @ E(0, 0, p['draai'])
    been = .200 * (1 - .62 * zak)
    k = p['rek']
    lijf = grond @ T(0, 0, been + .235) @ E(p['helling']) @ S(k ** -.5, k ** -.5, k)
    hals = lijf @ T(0, -.085, .205) @ E(6)
    schoon = grond @ T(*(grond.inverted() @ lijf @ Vector((0, -.112, .335))))      # de kop blijft waterpas als het lijf kantelt
    d, v_, s_ = p['kop']
    kop = schoon @ E(0, 0, d) @ T(0, -p['reik'], 0) @ E(v_, s_, 0) @ S(1.13, 1.13, 1.13)
    G = dict(lijf=lijf, staart=lijf @ T(0, .15, -.10) @ E(-p['staart']) @ T(0, -.15, .10), hals=hals, kop=kop,
             kaak=kop @ T(0, -.125, -.052) @ E(4 + 38 * p['bek']), dicht=lijf)
    for s, q in ((1, 'R'), (-1, 'L')):
        x, z = p['kijk']
        oog = kop @ T(s * .079, -.112, .040) @ E(0, 0, s * 20)
        G['pupil' + q] = oog @ E(-z * 24, 0, x * 26 - s * 8) @ oog.inverted() @ kop
        G['lid' + q] = oog @ E(-78 + 164 * p['lid'])
        fr = p['frons']
        G['wenk' + q] = kop @ T(s * .080, -.128, .150 - .020 * fr - .035 * p['lid']) @ E(0, s * (-6 - 20 * fr) * -1, s * 24)
        o = p['open']
        arm = lijf @ T(s * .150, -.02, .085) @ E(0, 0, s * (1 - o) * -70) @ E(0, -s * p['slag'], 0) @ S(.35 + .65 * o, 1, 1)
        G['arm' + q] = arm
        G['hand' + q] = arm @ T(s * .27, 0, 0) @ E(0, -s * p['punt'], 0)
        heup = lijf @ Vector((s * .080, .03, -.20))
        voet = grond @ T(s * .080, .01, 0)
        hang = lijf @ T(s * .070, .10, -.36) @ E(58)
        voet = voet.lerp(hang, los)
        G['voet' + q] = voet
        r = voet @ Vector((0, 0, .012)) - heup
        G['poot' + q] = Matrix.Translation(heup) @ r.to_track_quat('Z', 'X').to_matrix().to_4x4() @ S(1, 1, max(.02, r.length))
    for o, g in DEEL:
        o.matrix_world = G[g]
        n = o.name[2:]
        if g[:3] in ('arm', 'han'):
            o.hide_render = p['open'] < .12
        elif n.startswith('dicht'):
            o.hide_render = p['open'] > .45
    return grond @ Vector((0, 0, 0)), lijf.translation.copy()
