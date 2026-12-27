"""Tekent alle beeldjes van het maatje één keer en zet ze in beelden/vogel/. Alleen nodig als de vogel zelf verandert:

  python vogel_teken.py            alles (4 Blenders tegelijk, een paar minuten)
  python vogel_teken.py --nieuw    alleen de beeldjes die er nog niet zijn
  python vogel_teken.py --proef uit.png     een paar houdingen op één vel
De bewegingen staan in vogel_acts.py.
"""
import json
import os
import subprocess
import sys
import tempfile
import zlib

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HIER, os.path.join(HIER, 'onkel3d_model')]
UIT = os.path.join(HIER, 'beelden', 'vogel')
VAK, MAAT, MIDDEN, LIJN = 2.3, 620, .60, 1.05      # vak van 2,3 eenheden, zoveel beeldpunten, hoogte van het midden, inktlijn


def scene():
    import bpy
    import figuur
    import vogel
    sc, ar, ob = figuur.scene(1, 16)
    for o in ob.values():
        o.hide_render = True
    vogel.bouw(bpy.data.collections['Onkel'])
    sc.cycles.use_denoising = False
    sc.render.resolution_x = sc.render.resolution_y = MAAT
    sc.render.resolution_percentage = 100
    sc.render.threads_mode, sc.render.threads = 'FIXED', 1
    figuur.kijk((0, 7.4, MIDDEN + .55), (0, 0, MIDDEN), 36 * 7.4 / VAK)
    return sc, figuur


def teken(sc, figuur, p, naam, pad):
    import bpy
    import cv2
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    import schilder
    import vogel
    poot, _ = vogel.zet(p)
    bpy.context.view_layer.update()
    q = world_to_camera_view(sc, figuur.cam, poot)
    with tempfile.TemporaryDirectory() as tmp:
        sc.render.filepath = os.path.join(tmp, 'ruw.exr')
        bpy.ops.render.render(write_still=True)
        schilder.rng = np.random.default_rng(zlib.crc32(naam.encode()))
        im = schilder.verf('ruw', pad=tmp + os.sep, bol=0, ink=1.5, schaduw=(.70, .58, .60), warm=(1.10, 1.03, .90), licht=.68, licht_wit=True, S=LIJN)
    a = im[..., 3]
    yy, xx = np.nonzero(a > 4)
    x0, x1, y0, y1 = max(0, xx.min() - 3), xx.max() + 4, max(0, yy.min() - 3), yy.max() + 4
    cv2.imwrite(pad, cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_WEBP_QUALITY, 92] if pad.endswith('.webp') else [])
    return [round(q.x * MAAT - x0, 1), round((1 - q.y) * MAAT - y0, 1)]


def deel(i, n):
    import vogel_acts
    s = scene()
    A = {}
    B = {n_: p for n_, p in vogel_acts.beeldjes().items() if '--nieuw' not in sys.argv or not os.path.exists(os.path.join(UIT, n_ + '.webp'))}
    for k, (naam, p) in enumerate(sorted(B.items())):
        if k % n == i:
            A[naam] = teken(*s, p, naam, os.path.join(UIT, naam + '.webp'))
    with open(os.path.join(UIT, f'deel{i}.json'), 'w') as f:
        json.dump(A, f)


def main():
    import vogel_acts
    if sys.argv[1:2] == ['--deel']:
        return deel(int(sys.argv[2]), int(sys.argv[3]))
    if sys.argv[1:2] == ['--proef']:
        import cv2
        import numpy as np
        s, vel = scene(), []
        for naam, p in vogel_acts.PROEF.items():
            with tempfile.TemporaryDirectory() as tmp:
                f = os.path.join(tmp, 'a.png')
                x, y = teken(*s, p, naam, f)
                l = cv2.imread(f, -1)
            v = np.full((560, 620, 3), 205, np.uint8)
            X, Y = int(310 - x), int(500 - y)
            for b in range(l.shape[0]):
                if 0 <= Y + b < 560:
                    a0, a1 = max(0, -X), min(l.shape[1], 620 - X)
                    a = l[b, a0:a1, 3:] / 255
                    v[Y + b, X + a0:X + a1] = v[Y + b, X + a0:X + a1] * (1 - a) + l[b, a0:a1, :3] * a
            cv2.putText(v, naam, (8, 24), 0, .8, (0, 0, 160), 2)
            vel.append(v)
        while len(vel) % 4:
            vel.append(vel[0] * 0)
        return cv2.imwrite(sys.argv[2], np.vstack([np.hstack(vel[i:i + 4]) for i in range(0, len(vel), 4)]))
    os.makedirs(UIT, exist_ok=True)
    n = os.cpu_count() or 4
    P = [subprocess.Popen([sys.executable, os.path.abspath(__file__), '--deel', str(i), str(n), *sys.argv[1:]], stdout=subprocess.DEVNULL) for i in range(n)]
    if any([p.wait() for p in P]):
        raise SystemExit('Een van de Blenders is gestopt')
    oud = os.path.join(UIT, 'ankers.json')
    A = json.load(open(oud))['poten'] if '--nieuw' in sys.argv else {}
    for i in range(n):
        f = os.path.join(UIT, f'deel{i}.json')
        A.update(json.load(open(f)))
        os.remove(f)
    with open(os.path.join(UIT, 'ankers.json'), 'w') as f:
        json.dump({'eenheid': MAAT / VAK, 'poten': dict(sorted(A.items()))}, f, separators=(',', ':'))
    print(len(A), 'beeldjes')


if __name__ == '__main__':
    main()
