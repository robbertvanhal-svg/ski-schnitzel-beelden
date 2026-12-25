"""Gebreide wollen sjaal voor Onkel Wiener en zijn gezin. Staat uit, tot een houding "sjaal": 1 meegeeft."""
import math
import bpy
from mathutils import Vector
from onkel3d import hexc

KLEUREN = {'dracht': ('#b3202a', '#f6efe0'), 'resi': ('#2f7a48', '#f6efe0'), 'poldi': ('#e8b23a', '#b3202a'), 'wastl': ('#d8492a', '#f3cf6a')}


def maak(wie, ar, OB):
    c = bpy.data.collections['Onkel']
    M = []
    for i, k in enumerate(KLEUREN[wie]):
        m = bpy.data.materials.new(f'sjaal {i}')
        m.use_nodes = True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = hexc(k)
        m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .95
        M.append(m)

    def obj(n, v, f, mi):
        me = bpy.data.meshes.new(n)
        me.from_pydata([tuple(p) for p in v], [], f)
        for m in M:
            me.materials.append(m)
        me.polygons.foreach_set('use_smooth', [True] * len(f))
        me.polygons.foreach_set('material_index', mi)
        o = bpy.data.objects.new(n, me)
        c.objects.link(o)
        o.parent = ar
        o.vertex_groups.new(name='romp').add(range(len(v)), 1, 'REPLACE')
        o.modifiers.new('s', 'ARMATURE').object = ar
        o.pass_index = len(bpy.data.objects) + 1
        o.hide_render = True
        OB[n] = o
    for j, (z, r, d) in enumerate(((1.325, .178, .052), (1.375, .160, .046))):        # twee slagen om de hals
        n, k, v = 48, 14, []
        for i in range(n):
            t = 2 * math.pi * i / n
            q = d * (1 + .06 * math.sin(9 * t + j))
            for l in range(k):
                a = 2 * math.pi * l / k
                w = r + q * math.cos(a)
                v.append((w * math.sin(t), -.02 - w * 1.02 * math.cos(t), z + q * 1.05 * math.sin(a) - .018 * math.cos(t)))
        f = [(i * k + l, ((i + 1) % n) * k + l, ((i + 1) % n) * k + (l + 1) % k, i * k + (l + 1) % k) for i in range(n) for l in range(k)]
        obj(f'Z sjaal {j}', v, f, [1 if (i // 4) % 3 == 2 else 0 for i in range(n) for l in range(k)])
    P = [Vector(p) for p in ((.075, -.225, 1.32), (.105, -.285, 1.22), (.120, -.330, 1.10), (.125, -.345, .98), (.125, -.340, .90))]        # los eind over de borst
    n, b, v = 16, .058, []
    for i in range(n + 1):
        u = i / n * (len(P) - 1)
        a = min(int(u), len(P) - 2)
        p = P[a].lerp(P[a + 1], u - a)
        for x, y in ((-b, 0), (-b, -.026), (b, -.026), (b, 0)):
            v.append((p.x + x, p.y + y, p.z))
    f = [(i * 4 + l, i * 4 + (l + 1) % 4, (i + 1) * 4 + (l + 1) % 4, (i + 1) * 4 + l) for i in range(n) for l in range(4)] + [(0, 3, 2, 1), tuple(n * 4 + l for l in range(4))]
    obj('Z sjaal eind', v, f, [1 if (i // 2) % 3 == 2 else 0 for i in range(n) for l in range(4)] + [0, 0])
    v, f = [], []
    for i in range(5):                                                                                                                      # franje
        x, o = .125 - b + .012 + .023 * i, len(v)
        v += [(x + dx, -.345 + dy, z) for z in (.905, .845) for dx, dy in ((-.008, 0), (.008, 0), (.008, -.016), (-.008, -.016))]
        f += [(o + l, o + (l + 1) % 4, o + 4 + (l + 1) % 4, o + 4 + l) for l in range(4)] + [(o + 4, o + 5, o + 6, o + 7)]
    obj('Z sjaal franje', v, f, [1] * len(f))
