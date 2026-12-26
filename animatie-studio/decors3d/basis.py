"""Bouwstenen voor 3D-decors: vormen, bomen, bergen, sneeuw, licht en de omzetting naar inkt en verf (schilder_decor.py).
x = rechts, y = van de kijker af, z = omhoog; maten in meters."""
import math
import os
import sys
import tempfile

import bpy
import cv2
import numpy as np
from mathutils import Matrix, Vector, noise

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import schilder_decor as schilder

FONTS = os.path.join(HIER, '..', '..', 'onkel-wiener', 'fonts')
_mat = {}
SNEEUW, HOUT, DONKER, LICHTHOUT, OUDHOUT = '#f3f5fa', '#a8692f', '#5b3218', '#cf9a55', '#7d5230'


def begin():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module='cycles')
    sc = bpy.context.scene
    _mat.clear()
    return sc


def kleur(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v) + (1,)


def mat(h, gloei=0):
    k = (h, gloei)
    if k not in _mat:
        m = bpy.data.materials.new(h)
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = kleur(h)
        b.inputs['Roughness'].default_value = .85
        if gloei:
            b.inputs['Emission Color'].default_value = kleur(h)
            b.inputs['Emission Strength'].default_value = gloei
        _mat[k] = m
    return _mat[k]


def mesh(v, f, k, mi=None, glad=False, gloei=0):
    me = bpy.data.meshes.new('m')
    me.from_pydata([tuple(p) for p in v], [], f)
    for h in ([k] if isinstance(k, str) else k):
        me.materials.append(mat(h, gloei))
    if mi is not None:
        me.polygons.foreach_set('material_index', [int(i) for i in mi])
    me.polygons.foreach_set('use_smooth', [glad] * len(f))
    me.update()
    o = bpy.data.objects.new('m', me)
    sc.collection.objects.link(o)
    return o


def blok(c, s, k, draai=(0, 0, 0), gloei=0, rond=0.):
    """Balk met midden c en maat s; draai in graden om x, y, z."""
    v = [Vector((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(v, f, k, gloei=gloei)
    o.location, o.rotation_euler = c, [math.radians(a) for a in draai]
    if rond:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = rond, 4
        o.data.polygons.foreach_set('use_smooth', [True] * 6)
    return o


def buis(a, b, r, k, r2=None, n=14, gloei=0):
    """Ronde stam of kegel van a naar b."""
    a, b = Vector(a), Vector(b)
    q = (b - a).to_track_quat('Z', 'Y').to_matrix()
    r2 = r if r2 is None else r2
    v = [a + q @ Vector((r * math.cos(t), r * math.sin(t), 0)) for t in (2 * math.pi * i / n for i in range(n))]
    v += [b + q @ Vector((r2 * math.cos(t), r2 * math.sin(t), 0)) for t in (2 * math.pi * i / n for i in range(n))]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return mesh(v, f + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], k, glad=False, gloei=gloei)


def bol(c, r, k, gloei=0, n=20):
    r = r if isinstance(r, (tuple, list)) else (r,) * 3
    v, f, m = [], [], n // 2
    for j in range(m + 1):
        for i in range(n):
            a, b = 2 * math.pi * i / n, math.pi * j / m
            v.append((c[0] + r[0] * math.sin(b) * math.cos(a), c[1] + r[1] * math.sin(b) * math.sin(a), c[2] + r[2] * math.cos(b)))
    for j in range(m):
        for i in range(n):
            f.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
    return mesh(v, f, k, glad=True, gloei=gloei)


def draaivorm(c, profiel, k, n=36):
    """Omwentelingsvorm: profiel = [(straal, hoogte), ...]."""
    v = [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n), c[2] + z) for r, z in profiel for i in range(n)]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(profiel) - 1) for i in range(n)]
    return mesh(v, f, k, glad=True)


def letters(t, c, hoogte, k, font='GrenzeGotisch.ttf', diep=.02, draai=(90, 0, 0)):
    d = bpy.data.curves.new('t', 'FONT')
    d.body, d.size, d.extrude, d.align_x, d.align_y = t, hoogte, diep, 'CENTER', 'CENTER'
    d.font = bpy.data.fonts.load(os.path.join(FONTS, font), check_existing=True)
    d.materials.append(mat(k))
    o = bpy.data.objects.new('t', d)
    sc.collection.objects.link(o)
    o.location, o.rotation_euler = c, [math.radians(a) for a in draai]
    return o


def vlak(x0, x1, y0, y1, hoogte, k=SNEEUW, n=90, pad=None):
    """Sneeuwveld: hoogte(x, y) geeft z; pad(x, y) > .5 kleurt het aangewalste pad."""
    v = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n) for j in range(n + 1) for i in range(n + 1)]
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    o = mesh([(x, y, hoogte(x, y)) for x, y in v], f, k, glad=True)
    if pad:                          # kleur loopt zacht over van losse sneeuw naar aangewalst pad
        m = bpy.data.materials.new('pad')
        m.use_nodes = True
        nt = m.node_tree
        q = nt.nodes.new('ShaderNodeVertexColor')
        q.layer_name = 'pad'
        nt.links.new(q.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
        nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .85
        o.data.materials.clear()
        o.data.materials.append(m)
        w, d = np.array(kleur(k)), np.array(kleur('#bccbe4'))
        laag = o.data.color_attributes.new('pad', 'FLOAT_COLOR', 'POINT')
        laag.data.foreach_set('color', np.array([w + (d - w) * min(1, max(0, pad(x, y))) for x, y in v]).ravel())
    return o


def ruis(x, y, s=1., z=0.):
    return noise.noise(Vector((x / s, y / s, z)))


def spar(x, y, z, h, zaad=0):
    """Besneeuwde spar: gekartelde kegels met sneeuwranden."""
    rng = np.random.default_rng(zaad)
    buis((x, y, z - .3), (x, y, z + h * .2), h * .025, DONKER, n=8)
    N, n = 6, 22
    for j in range(N):
        z0, r = z + h * (.10 + .135 * j), h * .21 * (1 - j / (N + .6))
        top = z0 + h * .26
        v = [(x, y, top)]
        for ring, kk in ((.55, .42), (1., 0.)):
            for i in range(n):
                a = 2 * math.pi * i / n + rng.random() * .1
                rr = r * ring * (1.0 if i % 2 else .78) * (1 + .08 * rng.standard_normal())
                v.append((x + rr * math.cos(a), y + rr * math.sin(a), z0 + (top - z0) * kk + (0 if i % 2 else .03 * h)))
        f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
        mesh(v, f, [SNEEUW, '#23573f'], [0] * n + [1 if i % 5 else 0 for i in range(n)])


def lariks(x, y, z, h, zaad=0):
    """Kale winterlariks, zoals rond de Brandalm: rechte stam met dunne bruine takken."""
    rng = np.random.default_rng(zaad)
    buis((x, y, z - .3), (x, y, z + h), h * .016, '#6b4226', h * .003, n=7)
    for i in range(34):
        u = .18 + .78 * i / 34
        a, l = rng.random() * 6.28, h * .20 * (1 - u) ** .8 * (.7 + .5 * rng.random()) + .1
        p = Vector((x, y, z + h * u))
        q = p + Vector((l * math.cos(a), l * math.sin(a), l * (.12 - .25 * rng.random())))
        buis(p, q, h * .0055, '#8a5a34', h * .002, n=5)
        if i % 3 == 0:
            buis(p + (q - p) * .25 + Vector((0, 0, h * .006)), q + Vector((0, 0, h * .005)), h * .005, SNEEUW, n=5)


def massief(y, x0, x1, kam, voet, diep=26, n=110, m=34, zaad=0., rots=('#8f939c', '#a59d95', '#777d8a')):
    """Rotswand met grillige kam. kam(x) = hoogte; steile vlakken zijn rots, flauwe vlakken en richels sneeuw."""
    V, F, K = [], [], []
    for j in range(m + 1):
        u = j / m
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            h = kam(x)
            w = u ** 1.0
            r = noise.ridged_multi_fractal(Vector((x / 9 + zaad, u * 2.2, zaad)), .9, 2.1, 4, 1., 2.)
            z = voet + (h - voet) * (.18 * u + .82 * np.clip((u - .22) / .78, 0, 1) ** .8)
            z += (r - 1.1) * 2.0 * math.sin(math.pi * min(1, u * 1.02)) + (ruis(x, u * 20, 1.6, 4) * .9 if u > .15 else 0)
            V.append((x + ruis(x, u * 9, 2.5) * .6, y + diep * w + (r - 1) * 3.2, z))
    a = n + 1
    rng = np.random.default_rng(3)
    for j in range(m):
        for i in range(n):
            for t in ((j * a + i, j * a + i + 1, (j + 1) * a + i + 1), (j * a + i, (j + 1) * a + i + 1, (j + 1) * a + i)):
                p, q, s = (Vector(V[k]) for k in t)
                N = (q - p).cross(s - p).normalized()
                F.append(t)
                K.append(0 if abs(N.z) > .56 + .16 * ruis(p.x, p.z, 5, 9) or j < m * .16 else 1 + int(rng.integers(len(rots))))
    return mesh(V, F, [SNEEUW, *rots], K)


def zon(richting, sterkte, kl=(1, .93, .8), hoek=2.):
    d = bpy.data.lights.new('zon', 'SUN')
    d.energy, d.color, d.angle = sterkte, kl, math.radians(hoek)
    o = bpy.data.objects.new('zon', d)
    sc.collection.objects.link(o)
    o.rotation_euler = Vector(richting).to_track_quat('-Z', 'Y').to_euler()


def lamp(c, sterkte, kl=(1, .75, .45), maat=.3):
    d = bpy.data.lights.new('lamp', 'POINT')
    d.energy, d.color, d.shadow_soft_size = sterkte, kl, maat
    o = bpy.data.objects.new('lamp', d)
    sc.collection.objects.link(o)
    o.location = c


def camera(oog, doel, breed_graden):
    d = bpy.data.cameras.new('c')
    d.sensor_fit, d.angle, d.clip_end = 'HORIZONTAL', math.radians(breed_graden), 2000
    o = bpy.data.objects.new('c', d)
    sc.collection.objects.link(o)
    o.location = oog
    o.rotation_euler = (Vector(doel) - Vector(oog)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = o


def schilder_af(uit, B, H, lucht=False, deel=1., samples=20, omgeving=((.55, .68, .9), .8), kwaliteit=95, **verf):
    """Rendert alle benodigde lagen en maakt er inkt en verf van. deel < 1 = klein proefbeeld."""
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    a = w.node_tree.nodes['Background'].inputs
    a[0].default_value, a[1].default_value = (*omgeving[0], 1), omgeving[1]
    for i, o in enumerate(x for x in bpy.data.objects if x.type in ('MESH', 'FONT')):
        o.pass_index = i + 1
    v = sc.view_layers[0]
    v.use_pass_z = v.use_pass_normal = v.use_pass_diffuse_color = v.use_pass_emit = v.use_pass_object_index = True
    r = sc.render
    r.engine, r.film_transparent = 'CYCLES', not lucht
    sc.cycles.samples, sc.cycles.max_bounces, sc.cycles.use_denoising = samples, 3, False
    r.image_settings.media_type, r.image_settings.file_format, r.image_settings.color_depth = 'MULTI_LAYER_IMAGE', 'OPEN_EXR_MULTILAYER', '16'
    r.resolution_x, r.resolution_y, r.resolution_percentage = int(B * deel), int(H * deel), 100
    with tempfile.TemporaryDirectory() as tmp:
        r.filepath = os.path.join(tmp, 'ruw.exr')
        bpy.ops.render.render(write_still=True)
        im = schilder.verf('ruw', pad=tmp + os.sep, sky=lucht, **verf)
    im = cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA)
    cv2.imwrite(uit, im[..., :3] if uit.endswith('.jpg') else im, [cv2.IMWRITE_JPEG_QUALITY, kwaliteit] if uit.endswith('.jpg') else [])
    print('klaar', uit)
