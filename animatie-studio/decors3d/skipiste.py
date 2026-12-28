"""Bouwstenen voor de skipiste waar de camera doorheen kan rijden (piste.py zet ze neer).

  python decors3d/skipiste.py <wat> <uit.png> [--deel .5]
wat: spar0 .. spar5, paal_links, paal_rechts, bord_blauw, bord_rood, bord_zwart, kanon, mast, stoeltje, hooihut, poort_ziel, poort_start (los, doorzichtig),
     bergen (breed panorama, doorzichtig boven de kam)
Bij elk los ding komt een json met de voet (beeldpunt) en de schaal (beeldpunten per meter).
"""
import argparse
import json

import basis
from basis import *

LICHT = 1.0          # hoeveel licht er nodig is om niet in de schaduw te liggen (bergen)
GROEN, GROEN2, DIEPGROEN = '#2c6a4c', '#377a58', '#1d4a3a'


def besneeuwde_spar(h, zaad, smal=1.):
    """Volle spar met doorhangende takken en dikke kussens sneeuw erop."""
    rng = np.random.default_rng(zaad)
    buis((0, 0, -.1), (0, 0, h * .25), h * .028, '#5a3a26', n=10)
    N = 7
    for j in range(N):
        u = j / (N - 1)
        z0, r = h * (.13 + .70 * u ** .95), h * .235 * smal * (1 - u) ** .80 + h * .035
        dik, lob = h * .20 * (1 - .35 * u), int(9 - 3 * u)
        fase, n, m = rng.random() * 6.28, 72, 7
        arm = [(1 + .16 * rng.normal(), .75 + .5 * rng.random()) for _ in range(lob)]

        def tak(a):
            q = (a + fase) / 6.2832 * lob
            i = int(math.floor(q))
            w = (math.cos(2 * math.pi * (q - i - .5)) + 1) / 2                # 1 midden op een tak, 0 in de oksel
            return w, arm[i % lob]
        V, S, zak_wit = [], [], rng.random(9)
        for k in range(m + 1):
            v = k / m
            for i in range(n):
                a = 2 * math.pi * i / n
                w, (lang, zak) = tak(a)
                R = r * v * (.66 + .34 * w ** .7 * lang + .02 * rng.normal())
                z = z0 + dik * (1 - v) ** 1.25 - h * .045 * zak * v ** 2.2 * w
                V.append((R * math.cos(a), R * math.sin(a), z))
                # sneeuw ligt op de tak, niet in de oksel, en houdt op voor de punt
                ligt = max(0, min(1, (w - .34 - .22 * zak_wit[i % 9]) * 3.2)) * max(0, min(1, (.90 - v) * 8)) * max(0, min(1, (v - .10) * 7))
                S.append((R * .97 * math.cos(a), R * .97 * math.sin(a), z + h * .034 * ligt ** .6 - h * .012 * (1 - ligt)))
        F = [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(m) for i in range(n)]
        mesh(V, F, [GROEN, GROEN2, DIEPGROEN], [2 if (i // n) >= m - 1 else (i // 9) % 2 for i in range(len(F))], glad=True)
        mesh([(x, y, z - h * .012) for x, y, z in V], F, DIEPGROEN, glad=True)
        mesh(S, F, SNEEUW, glad=True)
    buis((0, 0, h * .90), (0, 0, h * 1.02), h * .013, GROEN, .012, n=8)


def paal(kant):
    buis((0, 0, -.1), (0, 0, 1.75), .035, '#e2571f', n=12)
    buis((0, 0, 1.42), (0, 0, 1.72 if kant < 0 else 1.60), .037, '#fbf7f0', n=12)
    bol((0, 0, 1.76), (.05, .05, .035), SNEEUW, n=12)
    bol((0, 0, 0), (.13, .12, .05), SNEEUW, n=14)


def bord(kl):
    buis((0, 0, -.1), (0, 0, 1.95), .045, '#8a5a34', n=12)
    draai = Matrix.Rotation(math.radians(90), 4, 'X')
    for r, k, y in ((.37, '#fbf7f0', -.05), (.32, kl, -.075)):
        o = draaivorm((0, 0, 0), [(0, -.02), (r, -.02), (r, .02), (0, .02)], k, 40)
        o.matrix_world = Matrix.Translation((0, y, 1.75)) @ draai
    bol((0, -.04, 2.13), (.25, .09, .07), SNEEUW, n=18)
    bol((0, 0, 0), (.18, .16, .07), SNEEUW, n=14)


def kanon():
    """Sneeuwkanon op een poot."""
    for x, y in ((-.55, -.3), (.55, -.3), (0, .55)):
        buis((x, y, 0), (0, 0, .95), .05, '#33475c', n=10)
    buis((0, 0, .8), (0, 0, 1.45), .09, '#33475c', n=12)
    o = draaivorm((0, 0, 0), [(.0, -.62), (.40, -.62), (.47, -.5), (.44, .35), (.52, .55), (.47, .57), (.36, .35), (0, .30)], '#f0b429', 36)
    o.matrix_world = Matrix.Translation((0, 0, 1.85)) @ Matrix.Rotation(math.radians(68), 4, 'Y') @ Matrix.Rotation(math.radians(24), 4, 'X')
    bol((-.05, 0, 2.27), (.42, .30, .10), SNEEUW, n=20)
    for x, y in ((-.55, -.3), (.55, -.3), (0, .55)):
        bol((x, y, 0), (.2, .18, .07), SNEEUW, n=14)


def mast():
    """Mast van de stoeltjeslift, 9 m hoog; de kabels lopen op 1,7 m links en rechts van het midden."""
    buis((0, 0, -.2), (0, 0, 9.), .24, '#6f8598', .15, n=18)
    blok((0, 0, 8.95), (3.7, .22, .20), '#5b7186', rond=.04)
    blok((0, 0, 9.12), (3.6, .26, .14), SNEEUW, rond=.06)
    for s in (-1, 1):
        blok((s * 1.7, 0, 8.72), (.16, .95, .16), '#33475c', rond=.04)
        for y in (-.35, 0, .35):
            o = draaivorm((0, 0, 0), [(0, -.05), (.12, -.05), (.12, .05), (0, .05)], '#2b2b36', 18)
            o.matrix_world = Matrix.Translation((s * 1.7, y, 8.60)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    for z in (1.2, 2.4):
        buis((0, 0, z), (0, 0, z + .5), .252 - .01 * z, '#f0b429', n=18)
    bol((0, 0, 0), (.55, .5, .2), SNEEUW, n=20)


def stoeltje():
    """Stoel van de lift; de klem zit op z = 0."""
    buis((0, 0, 0), (.0, 0, -.5), .035, '#33475c', n=8)
    buis((0, 0, -.5), (0, .22, -1.75), .035, '#33475c', n=8)
    blok((0, .22, -1.75), (1.5, .06, .06), '#33475c')
    for x in (-.72, .72):
        buis((x, .22, -1.75), (x, .1, -2.65), .03, '#33475c', n=8)
        buis((x, .1, -2.65), (x, -.45, -2.70), .03, '#33475c', n=8)
    blok((0, .17, -2.22), (1.42, .07, .62), '#c9302f', (-8, 0, 0), rond=.03)
    blok((0, -.18, -2.66), (1.42, .55, .08), '#c9302f', rond=.03)
    blok((0, -.18, -2.58), (1.36, .5, .07), SNEEUW, rond=.03)
    blok((0, .22, -1.70), (1.5, .10, .06), SNEEUW, rond=.02)


def hooihut():
    """Oude hooihut van balken onder een dik pak sneeuw."""
    for i in range(9):
        z = .16 + .26 * i
        for y in (-1.4, 1.4):
            buis((-2.0, y, z), (2.0, y, z), .14, ('#8a5a34', '#7a4c2a')[i % 2], n=10)
        for x in (-1.8, 1.8):
            buis((x, -1.7, z + .12), (x, 1.7, z + .12), .14, ('#7a4c2a', '#8a5a34')[i % 2], n=10)
    blok((0, -1.56, .95), (1.0, .06, 1.7), '#5b3218')
    mesh([(-2.0, -1.4, 2.4), (2.0, -1.4, 2.4), (0, -1.4, 3.7)], [(0, 1, 2)], '#8a5a34')
    for s in (-1, 1):
        blok((s * 1.32, 0, 3.0), (3.1, 4.1, .12), '#5b3218', (0, s * 32, 0))
        blok((s * 1.30, 0, 3.27), (3.1, 4.2, .48), SNEEUW, (0, s * 32, 0), rond=.22)
    bol((0, 0, 3.98), (.62, 2.1, .32), SNEEUW, n=24)
    for x in (-1.7, 0, 1.6):
        bol((x, -1.7, 0), (.9, .5, .25), SNEEUW, n=20)


def poort(start=False):
    """Finishpoort over de loipe: twee dikke palen en een doek met ZIEL (of START) erop, blokjes eronder."""
    for s in (-1, 1):
        blok((s * 1.98, 0, 1.75), (.34, .34, 3.5), '#c22f2b' if s < 0 else '#c22f2b', rond=.05)
        for i in range(4):
            blok((s * 1.98, -.02, .55 + .8 * i), (.37, .37, .34), '#fbf7f0', rond=.04)
        blok((s * 1.98, 0, 3.58), (.46, .46, .20), SNEEUW, rond=.08)
    blok((0, 0, 3.05), (3.8, .12, .95), '#a5231f', rond=.03)
    for j in range(2):
        for i in range(18):
            blok((-1.7 + .2 * i, -.08, 2.42 - .17 * j), (.195, .06, .165), ('#26262e', '#fbf7f0')[(i + j) % 2])
    letters('START' if start else 'ZIEL', (0, -.12, 3.08), .88, '#fbf7f0', font='AlegreyaSC-Bold.ttf', diep=.03)
    blok((0, 0, 3.60), (3.7, .30, .16), SNEEUW, rond=.07)


HOOG = dict(poort_ziel=4.0, poort_start=4.0, paal_links=2.2, paal_rechts=2.2, bord_blauw=2.6, bord_rood=2.6, bord_zwart=2.6, kanon=3.0, mast=10.2, stoeltje=3.4, hooihut=5.2)
BREED = dict(poort_ziel=4.7, poort_start=4.7, kanon=2.6, mast=4.6, stoeltje=2.2, hooihut=6.0, paal_links=.8, paal_rechts=.8)


def los_ding(a):
    """Recht van voren, licht van linksboven, met de voet op z = 0."""
    begin()
    w = a.wat
    if w.startswith('spar'):
        i = int(w[4:])
        h, b = 8., 5.4
        besneeuwde_spar(h, 11 + 7 * i, (1., .86, 1.12, .95, .78, 1.05)[i])
        H = h * 1.09
    else:
        {'paal_links': lambda: paal(-1), 'paal_rechts': lambda: paal(1), 'bord_blauw': lambda: bord('#1f5fa8'), 'bord_rood': lambda: bord('#c9302f'),
         'bord_zwart': lambda: bord('#26262e'), 'kanon': kanon, 'mast': mast, 'stoeltje': stoeltje, 'hooihut': hooihut, 'poort_ziel': poort, 'poort_start': lambda: poort(True)}[w]()
        H, b = HOOG[w], BREED.get(w, 1.1)
    onder = -3.05 if w == 'stoeltje' else -.05 * H
    pm = min(130 if w.startswith('spar') else 300, 1500 / H)
    d = bpy.data.cameras.new('c')
    d.type, d.sensor_fit = 'ORTHO', 'HORIZONTAL'
    d.ortho_scale = b
    o = bpy.data.objects.new('c', d)
    basis.sc.collection.objects.link(o)
    mz = onder + H / 2
    o.location = (0, -30, mz + 3.2)
    o.rotation_euler = (Vector((0, 0, mz)) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()
    basis.sc.camera = o
    zon((.55, .62, -.56), 3.6)
    B_, H_ = int(b * pm), int(H * pm)
    schilder_af(a.uit, B_, H_, False, a.deel, a.samples, S=max(.9, pm * a.deel / 100) if not w.startswith('spar') else 1.15 * a.deel, bol=0, ink=.8,
                schaduw=(.55, .62, .86), warm=(1.08, 1.03, .92))
    if w.startswith('bord'):                                                  # het nummer van de piste
        from PIL import Image, ImageDraw, ImageFont
        im, f = Image.open(a.uit), pm * a.deel
        t = {'bord_blauw': '3', 'bord_rood': '7', 'bord_zwart': '9'}[w]
        ImageDraw.Draw(im).text((B_ * a.deel / 2, (H + onder - 1.74) * f), t, font=ImageFont.truetype(os.path.join(FONTS, 'AlegreyaSC-Bold.ttf'), int(.52 * f)), fill=(251, 247, 240, 255), anchor='mm')
        im.save(a.uit)
    json.dump(dict(voet=[B_ * a.deel / 2, (H + onder) * pm * a.deel], schaal=pm * a.deel), open(a.uit[:-4] + '.json', 'w'))


def _keten(xs, ys, toppen, zaad, grof=1.):
    """Hoogteveld van een bergketen: richels die van de toppen naar beneden lopen."""
    Z = np.zeros((len(ys), len(xs)))
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            wx, wy = x + 5 * noise.noise(Vector((x / 22, y / 22, zaad))), y + 5 * noise.noise(Vector((x / 22, y / 22, zaad + 9)))
            t = 0
            for cx, cy, h, br in toppen:
                r = math.hypot((wx - cx) / br, (wy - cy) / (br * 1.15))
                a = math.atan2(wy - cy, wx - cx)
                kam = .72 + .34 * abs(math.sin(2.5 * a + cx + .5 * noise.noise(Vector((x / 12, y / 12, 7))))) ** .9
                t = max(t, h * max(0, 1 - r * kam) ** 1.12)
            rf = noise.ridged_multi_fractal(Vector((wx / 17, wy / 17, zaad)), .95, 2.1, 6, 1., 2.) - 1.05
            Z[j, i] = t + (rf * 5.0 + 1.1 * noise.noise(Vector((x / 3.2, y / 3.2, 5)))) * grof * min(1, t / 14 + .12)
    return Z


def bergen(a, dal=False):
    """Panorama van 150 graden: besneeuwde toppen met rotsrichels, daarvoor beboste heuvels. De onderkant is de voet van de bergen."""
    begin()
    n, m = int(620 * max(.5, a.deel)), int(230 * max(.5, a.deel))
    xs, ys = np.linspace(-190, 190, n), np.linspace(150, 262, m)
    toppen = [(-168, 205, 40, 52), (-128, 214, 58, 50), (-92, 222, 46, 42), (-58, 216, 66, 46), (-24, 226, 52, 40), (8, 214, 78, 50), (44, 224, 56, 42), (80, 212, 64, 48), (118, 222, 50, 44), (156, 210, 60, 50)]
    Z = _keten(xs, ys, toppen, 3.1)
    dy, dx = np.gradient(Z, ys, xs)
    steil = np.hypot(dx, dy)
    # rots alleen waar het echt steil is, in verticale banen; de rest is sneeuw
    baan = np.array([[noise.ridged_multi_fractal(Vector((x / 9 + .12 * Z[j, i], Z[j, i] / 30, 2)), .9, 2.2, 4, 1., 2.) - 1.15 for i, x in enumerate(xs)] for j, y in enumerate(ys)])
    rots = np.clip((.62 * (steil - 1.25) + .62 * baan - .22) / .10, 0, 1) * np.clip((Z - 6) / 6, 0, 1)
    rng = np.random.default_rng(2)
    V = [(x, y, Z[j, i]) for j, y in enumerate(ys) for i, x in enumerate(xs)]
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)]
    o = mesh(V, F, SNEEUW, glad=True)
    w, r1, r2 = (np.array(kleur(c)) for c in ('#f6f7fb', '#8d8f9f', '#a3979a'))
    u = np.clip(.5 + baan, 0, 1)[..., None]
    K = w + (r1 * u + r2 * (1 - u) - w) * rots[..., None]
    _verfpunten(o, K.reshape(-1, 4))
    # beboste heuvels
    for k, (y0, h, kl, wit) in enumerate(((128, 15, '#5f7f8c', .35), (104, 9, '#3f6a63', .30))):
        X = np.linspace(-150, 150, n)
        Y = np.linspace(y0 - 9, y0 + 12, 60)
        H = lambda x, y: h * (.62 + .38 * noise.noise(Vector((x / 34, k * 7., 1)))) * math.sin(math.pi * min(1, max(0, (y - y0 + 9) / 21)) * .5 + 0) + .25 * h * noise.noise(Vector((x / 9, y / 9, k)))
        VV = [(x, y, H(x, y) - 2) for y in Y for x in X]
        FF = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(59) for i in range(n - 1)]
        mesh(VV, FF, '#eef1f8', glad=True)
        for _ in range(int(5200 * max(.5, a.deel))):
            x, y = -145 + 290 * rng.random(), y0 - 8 + 19 * rng.random()
            if noise.noise(Vector((x / 13, y / 9, 4 + k))) < -.20:
                continue                                                      # open almen tussen het bos
            z, hh = H(x, y) - 2, (1.5 + 1.3 * rng.random()) * (1.15 - .25 * k)
            buis((x, y, z - .2), (x, y, z + hh), hh * .21, kl if rng.random() > wit else '#dfe6f2', .01, n=6)
    d = bpy.data.cameras.new('c')
    d.sensor_fit, d.clip_end, d.type = 'HORIZONTAL', 2000, 'ORTHO'
    d.ortho_scale = 270
    c = bpy.data.objects.new('c', d)
    basis.sc.collection.objects.link(c)
    c.location = (0, -100, 38 + 40)
    c.rotation_euler = (Vector((0, 210, 38)) - Vector(c.location)).to_track_quat('-Z', 'Y').to_euler()
    basis.sc.camera = c
    zon((.93, .20, -.42), 5.0, (1, .90, .74))
    schilder_af(a.uit, 3600, 1300, False, a.deel, a.samples, omgeving=((.42, .58, 1.), .55), bol=0, S=1.5 * a.deel, ink=.55, licht=LICHT, schaduw=(.68, .76, .94), warm=(1.06, 1.01, .90))


def _verfpunten(o, K):
    m = bpy.data.materials.new('punten')
    m.use_nodes = True
    nt = m.node_tree
    q = nt.nodes.new('ShaderNodeVertexColor')
    q.layer_name = 'k'
    nt.links.new(q.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9
    o.data.materials.clear()
    o.data.materials.append(m)
    laag = o.data.color_attributes.new('k', 'FLOAT_COLOR', 'POINT')
    laag.data.foreach_set('color', np.asarray(K, float).ravel())


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('wat')
    p.add_argument('uit')
    p.add_argument('--deel', type=float, default=1.)
    p.add_argument('--samples', type=int, default=16)
    a = p.parse_args()
    bergen(a) if a.wat == 'bergen' else los_ding(a)
