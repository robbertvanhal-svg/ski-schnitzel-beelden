"""Rendert tekeningen van Onkel Wiener met Blender (Cycles, processor) en zet ze om naar inkt en verf.

Wordt door maak.py gestart:  python onkel_teken.py <opdrachten.json> <deel> <van>
Elke opdracht: {uit, houding, uitrusting, maat, lijn, samples}. Resultaat: <uit>.png (doorzichtig) en <uit>.json met de
ankerpunten (voet, handen, hoed) in beeldpunten van die png.
"""
import json
import math
import os
import sys
import tempfile
import zlib

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HIER, os.path.join(HIER, 'onkel3d_model')]
import bpy
import cv2
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import figuur
import figuur2
import figuur4
import poldi
import redder
import loper_rood
import loper_blauw
import resi
import sjaal
import skier
import dingen3d
import wastl
import schilder

BEELD = 4.0        # het vierkante beeld van de camera is op de plek van Onkel 4 x 4 meter
AFSTAND, KIJKHOOGTE = 7.4, 1.2
PAK = dict(pak=1, leder=1, laars=1, gesp=4, zak=0)
UITRUSTING = {      # welk model, en wat hij standaard draagt
    'dracht': (figuur2, dict(zak=0)),
    'pak': (figuur4, PAK),
    'resi': (resi, {}),          # het gezin van Onkel: zelfde houdingen, eigen figuur
    'poldi': (poldi, {}),
    'wastl': (wastl, {}),
    'skier': (skier, {}),        # de onbekende skier en de bergredding (film over een pisteongeval)
    'redder': (redder, {}),
    'loper_rood': (loper_rood, {}),          # twee langlaufers voor een wedstrijd
    'loper_blauw': (loper_blauw, {}),
    'ding': (dingen3d, {}),
    'ski': (figuur4, {**PAK, 'helm': 1, 'bril': 1, 'want': 1, 'hoedaan': 0}),
}
ALLEEN_PAK = ('helm', 'bril', 'want', 'dik', 'mist', 'gesp', 'pak', 'leder', 'laars', 'sok', 'flap')


def scene(uitrusting):
    sc, ar, ob = UITRUSTING[uitrusting][0].scene(1, 8)
    if uitrusting in sjaal.KLEUREN:
        sjaal.maak(uitrusting, ar, ob)
    r = sc.render
    sc.cycles.use_denoising = False
    sc.cycles.use_auto_tile = sc.cycles.use_light_tree = False      # één klein beeld en twee lampen: scheelt zoekwerk
    r.use_border = r.use_crop_to_border = True
    r.image_settings.exr_codec = 'RLE'      # tijdelijk bestand: licht inpakken is sneller dan klein maken
    cv2.setNumThreads(int(os.environ.get('STUDIO_DRADEN', '2')))
    r.threads_mode = 'FIXED'
    r.threads = int(os.environ.get('STUDIO_DRADEN', '2'))
    figuur.kijk((0, AFSTAND, 1.45), (0, 0, KIJKHOOGTE), 36 * AFSTAND / BEELD)
    return sc, ar, ob


def teken(sc, ar, ob, o):
    model, vast = UITRUSTING[o['uitrusting']]
    p = {k: tuple(v) if isinstance(v, list) else v for k, v in o['houding'].items()}
    if model in (figuur2, resi, poldi, wastl):
        p = {k: v for k, v in p.items() if k not in ALLEEN_PAK or (k == 'bril' and model is poldi)}
    om = p.pop('sjaal', 0)
    model.zet({**vast, **p})
    for n in ob:
        if n.startswith('Z sjaal'):
            ob[n].hide_render = not om
    maat = o['maat']
    sc.render.resolution_x = sc.render.resolution_y = maat
    sc.render.resolution_percentage = 100
    sc.cycles.samples = o['samples']
    bpy.context.view_layer.update()

    def punt(v):
        q = world_to_camera_view(sc, figuur.cam, v)
        return q.x * maat, (1 - q.y) * maat
    # alleen het vak rond de figuur renderen
    dg, hoeken = bpy.context.evaluated_depsgraph_get(), []
    for x in ob.values():
        if not x.hide_render:
            e = x.evaluated_get(dg)
            hoeken += [punt(e.matrix_world @ Vector(c)) for c in e.bound_box]
    h, rand = np.array(hoeken), .02 * maat
    x0, y0 = (int(max(0, v)) for v in h.min(0) - rand)
    x1, y1 = (int(min(maat, v)) for v in h.max(0) + rand)
    r = sc.render
    r.border_min_x, r.border_max_x = (x0 + .01) / maat, (x1 + .01) / maat
    r.border_min_y, r.border_max_y = 1 - (y1 - .01) / maat, 1 - (y0 - .01) / maat
    M, B = ar.matrix_world, figuur.P
    los = lambda v: [v[0] - x0, v[1] - y0]
    voet = (M @ B['root'].head).xy.to_3d()
    info = dict(voet=los(punt(voet)), L=los(punt(M @ B['hand.L'].tail)), R=los(punt(M @ B['hand.R'].tail)),
                hoed=los(punt(M @ B['hoed'].head)), sprong=figuur.P['root'].location.z)
    a, b = punt(M @ B['hoofd'].head), punt(M @ B['hoed'].head)
    info['kantel'] = math.degrees(math.atan2(a[0] - b[0], a[1] - b[1]))      # hoe schuin het hoofd staat, + = tegen de klok in
    with tempfile.TemporaryDirectory() as tmp:
        r.filepath = os.path.join(tmp, 'ruw.exr')
        bpy.ops.render.render(write_still=True)
        # bij doorlopende beweging steeds dezelfde penseelstreken, anders gaat de verf krioelen
        schilder.rng = np.random.default_rng(zlib.crc32((o['uitrusting'] if o.get('v') else os.path.basename(o['uit'])).encode()))
        im = schilder.verf('ruw', pad=tmp + os.sep, bol=0, ink=1.5, schaduw=(.70, .58, .60), warm=(1.10, 1.03, .90),
                           licht=.68, licht_wit=True, S=o['lijn'])
    cv2.imwrite(o['uit'] + '.png', cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA))
    with open(o['uit'] + '.json', 'w') as f:      # als laatste: json aanwezig = tekening af
        json.dump(info, f)


VERSTOPT = {}


def teken_groep(sc, ar, ob, o):
    """Een lid van een laag "groep" (groep.py): vrije plek in de ruimte, vaste camera, met de diepte erbij in <uit>.z.png (halve millimeters)."""
    from mathutils import Matrix
    model, vast = UITRUSTING[o['uitrusting']]
    p = {k: tuple(v) if isinstance(v, list) else v for k, v in o['houding'].items()}
    om = p.pop('sjaal', 0)
    if model in (figuur2, resi, poldi, wastl):
        p = {k: v for k, v in p.items() if k not in ALLEEN_PAK or (k == 'bril' and model is poldi)}
    for x, h in VERSTOPT.pop(o['uitrusting'], []):
        x.hide_render = h
    model.zet({**vast, **p})
    if o.get('alleen'):                                  # de volgende tekening begint weer met alles erop
        VERSTOPT[o['uitrusting']] = [(x, x.hide_render) for x in ob.values()]
    for n in ob:
        if n.startswith('Z sjaal'):
            ob[n].hide_render = not om
        if o.get('alleen') and not n.startswith(tuple(o['alleen'])):
            ob[n].hide_render = True
    ar.matrix_world = Matrix(o['M'])
    W, H = o['W'], o['H']
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage, sc.cycles.samples = W, H, 100, o['samples']
    figuur.kijk(o['oog'], o['doel'], 36 * math.dist(o['oog'], o['doel']) / o['hoogte'])
    bpy.context.view_layer.update()
    dg, H_ = bpy.context.evaluated_depsgraph_get(), []
    for x in ob.values():
        if not x.hide_render:
            e = x.evaluated_get(dg)
            H_ += [world_to_camera_view(sc, figuur.cam, e.matrix_world @ Vector(c)) for c in e.bound_box]
    h, rand = np.array([(q.x * W, (1 - q.y) * H) for q in H_]), .012 * H
    (x0, y0), (x1, y1) = (int(max(0, v)) for v in h.min(0) - rand), (min(m, int(v)) for v, m in zip(h.max(0) + rand, (W, H)))
    if x1 - x0 < 8 or y1 - y0 < 8:                       # helemaal buiten beeld
        with open(o['uit'] + '.json', 'w') as f:
            json.dump({}, f)
        return
    r.border_min_x, r.border_max_x = (x0 + .01) / W, (x1 + .01) / W
    r.border_min_y, r.border_max_y = 1 - (y1 - .01) / H, 1 - (y0 - .01) / H
    with tempfile.TemporaryDirectory() as tmp:
        r.filepath = os.path.join(tmp, 'ruw.exr')
        bpy.ops.render.render(write_still=True)
        schilder.rng = np.random.default_rng(zlib.crc32(o['uitrusting'].encode()))
        im = schilder.verf('ruw', pad=tmp + os.sep, bol=0, ink=1.5, schaduw=(.70, .58, .60), warm=(1.10, 1.03, .90), licht=.68, licht_wit=True, S=o['lijn'])
        z = schilder.lees('ruw', tmp + os.sep)['Depth.Z']
    cv2.imwrite(o['uit'] + '.z.png', np.where(z < 30, z * 2000, 0).astype(np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    cv2.imwrite(o['uit'] + '.png', cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    with open(o['uit'] + '.json', 'w') as f:
        json.dump(dict(x0=x0, y0=y0), f)


def main():
    with open(sys.argv[1]) as f:
        werk = json.load(f)
    werk = werk[int(sys.argv[2])::int(sys.argv[3])]
    nu, s = None, None
    for o in sorted(werk, key=lambda o: o['uitrusting']):
        if o['uitrusting'] != nu:
            nu, s = o['uitrusting'], scene(o['uitrusting'])
        (teken_groep if 'M' in o else teken)(*s, o)
        print('getekend', os.path.basename(o['uit']), flush=True)


if __name__ == '__main__':
    main()
