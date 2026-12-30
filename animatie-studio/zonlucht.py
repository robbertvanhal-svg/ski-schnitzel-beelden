"""Zet de getekende zon in de lucht: achter bergen, bomen en daken, en net boven het bord zodat hij eroverheen gluurt.

Een laag "zon" stond vroeger op een vaste plek in beeld en hing daardoor soms voor de dennen. De lucht wordt uit de decortekening zelf gehaald.
Uitzetten: "vast": true bij de laag "zon"."""
import cv2
import numpy as np

import teken as T

DECORS = ('bergdorp', 'loipe', 'piste', 'bergtop', 'berghut_buiten', 'skihut_buiten', 'skihut_buiten_leeg', 'dalstation', 'dalstation_leeg')
BREED = 540


def _lucht(naam):
    """Masker van de lucht in de decortekening (255 = lucht), op BREED beeldpunten breed. Loopt van boven door tot de eerste berg, boom of dak."""
    def maak():
        l = T.lees(T.os.path.join(T.BEELDEN, 'achtergronden', naam + '.jpg'))[..., :3]
        klein = lambda b: cv2.resize(l, (b, round(b * l.shape[0] / l.shape[1])), interpolation=cv2.INTER_AREA)
        s = np.ascontiguousarray(klein(300))
        m = np.zeros((s.shape[0] + 2, 302), np.uint8)
        for x in range(2, 300, 12):
            if not m[3, x + 1]:
                cv2.floodFill(s, m, (x, 2), 0, (3,) * 3, (3,) * 3, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY)
        m = cv2.morphologyEx(m[1:-1, 1:-1], cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        return cv2.resize(m, (BREED, round(BREED * l.shape[0] / l.shape[1])), interpolation=cv2.INTER_CUBIC)
    return T.onthoud(('zonlucht', naam), maak)


def past(spec, l):
    a = spec.get('achtergrond', '')
    naam = a if isinstance(a, str) else a.get('naam')
    vast = l.get('vast') or isinstance(l.get('y', .5), list) or l.get('y', .5) < .24            # wie zelf een plek in de lucht koos, houdt die
    return naam if spec.get('stijl') == 'jaren50' and not vast and not spec.get('nacht') and naam in DECORS and spec.get('_plek') else None


def teken(fr, spec, l, naam, t, schuif=(0., 0.)):
    H, W = fr.shape[:2]
    borden = any(b['soort'] == 'bord' and b.get('y', .5) < .4 for b in spec.get('lagen', []))
    r = l.get('straal', .09) * W
    x, y = W * (.665 if l.get('x', .5) >= .5 else .335), H * (.068 if borden else .13)
    plek, (z, cx, cy) = spec['_plek'], spec.get('_shot') or (1., .5, .5)
    m = _lucht(naam)
    (ax, ay), (bx, by) = plek(0, 0), plek(1, 1)
    kx, ky = (bx - ax) * z / m.shape[1], (by - ay) * z / m.shape[0]
    R = int(r * 1.8) + 4
    x0, y0, x1, y1 = max(0, int(x) - R), max(0, int(y) - R), min(W, int(x) + R), min(H, int(y) + R)
    M = np.array([[kx, 0, ax * z + W * (.5 - cx * z) + schuif[0] - x0], [0, ky, ay * z + H * (.5 - cy * z) + schuif[1] - y0]])
    m = cv2.warpAffine(m, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.merge([m] * 3)
    oud = fr[y0:y1, x0:x1].copy()
    T.zon(fr, x, y, r, t)
    s = fr[y0:y1, x0:x1]
    s[:] = cv2.add(cv2.multiply(s, m, scale=1 / 255), cv2.multiply(oud, 255 - m, scale=1 / 255))
