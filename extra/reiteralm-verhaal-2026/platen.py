"""Getekende posters voor de Reiteralm-film: liften op hoogte, kilometers piste, de vier zwarte pistes als rockband, de vier bergen.
python platen.py schrijft platen/*.png. Alle getallen staan met bron in script.md."""
import math
import os
import sys

import cv2
import numpy as np

M = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(M, '..', '..', 'animatie-studio'))
import teken as T  # noqa: E402

os.makedirs(f'{M}/platen', exist_ok=True)
S = 2
INKT = tuple(int(x) for x in T.INKT)
PAPIER, SNEEUW, LUCHT, ROTS, GROEN, ROOD, BLAUW, GEEL = (214, 238, 248), (250, 248, 244), (226, 205, 160), (150, 138, 128), (84, 112, 52), (43, 38, 179), (150, 92, 40), (70, 190, 240)
INK_T, WIT_T, ROOD_T, GEEL_T = (44, 26, 22), (255, 250, 238), (179, 38, 43), (245, 200, 90)
P = lambda *q: np.int32([[round(x * S), round(y * S)] for x, y in q])


def doek(b, h, kleur):
    v = np.zeros((h * S, b * S, 3), np.uint8)
    v[:] = kleur
    return v


def vlak(v, q, kleur, lijn=4):
    cv2.fillPoly(v, [P(*q)], kleur, cv2.LINE_AA)
    if lijn:
        cv2.polylines(v, [P(*q)], True, INKT, lijn * S, cv2.LINE_AA)


def streep(v, q, kleur, dik):
    cv2.polylines(v, [P(*q)], False, kleur, round(dik * S), cv2.LINE_AA)


def tekst(v, t, x, y, sz, kleur=INK_T, breed=600, rand=0, font=None, draai=0):
    g = T.letters(t, font or T.TEKST, round(sz * S), kleur, rand * S, 0)
    T.plak(v, g, x * S, y * S, min(1., breed * S / g.shape[1]), draai)


def berg(v, q, basis, kleur, kap=SNEEUW, seed=1):
    """Berg met sneeuwkap en schaduwkant; q = toppenlijn van links naar rechts."""
    vlak(v, [(q[0][0], basis), *q, (q[-1][0], basis)], kleur)


def den(v, x, y, h):
    vlak(v, [(x - h * .07, y), (x + h * .07, y), (x + h * .07, y - h * .2), (x - h * .07, y - h * .2)], (50, 80, 120), 2)
    for i in range(3):
        w, a = h * (.34 - .08 * i), y - h * (.15 + .24 * i)
        vlak(v, [(x - w, a), (x + w, a), (x, a - h * .38)], GROEN, 2)
        vlak(v, [(x - w * .45, a - h * .17), (x + w * .45, a - h * .17), (x, a - h * .38)], SNEEUW, 0)


def af(v, naam):
    v = cv2.resize(v, None, fx=.75, fy=.75, interpolation=cv2.INTER_AREA).astype(np.float32)
    r = np.random.default_rng(3)
    k = cv2.GaussianBlur(r.normal(0, 1, v.shape[:2]).astype(np.float32), (0, 0), 2.2)
    g = cv2.resize(r.normal(0, 1, (12, 10)).astype(np.float32), (v.shape[1], v.shape[0]), interpolation=cv2.INTER_CUBIC)
    v *= .80                                                                 # wit papier niet laten uitbijten in het warme filmlicht
    v *= (1 + .035 * k / k.std() + .02 * g)[..., None]                       # papier en verf
    cv2.imwrite(f'{M}/platen/{naam}.png', v.clip(0, 255).astype(np.uint8))


# ---------------------------------------------------------------- 1. liften op hoogte
LIFTEN = [  # naam, soort + jaar, dal, top, x dal, x top, plek van het kaartje, kleur
    ('Silver Jet', 'gondel · 2005', 780, 1385, 95, 215, (330, 690), ROOD),
    ('Preunegg Jet', 'gondel · 2010', 1030, 1740, 640, 500, (330, 640), BLAUW),
    ("Sepp'n Jet", 'stoeltjeslift · 1991', 1370, 1740, 265, 335, (250, 600), GROEN),
    ('Schoberbahn', 'stoeltjeslift · 2020', 1584, 1810, 640, 585, (540, 470), (40, 120, 220)),
    ('Gasselhöhebahn', 'stoeltjeslift · 1997', 1375, 1860, 235, 262, (480, 420), (120, 50, 120)),
]
hy = lambda m: 860 - (m - 700) * .52


def liften(n, aan):
    v = doek(720, 930, LUCHT)
    vlak(v, [(0, 330), (90, 250), (170, 300), (270, 215), (380, 290), (480, 230), (590, 300), (720, 240), (720, 700), (0, 700)], ROTS, 3)
    vlak(v, [(-9, 800), (110, 610), (215, 470), (262, 243), (330, 290), (420, 340), (500, 302), (585, 268), (650, 380), (730, 480), (730, 940), (-9, 940)], SNEEUW, 5)
    for x, y, h in ((40, 850, 66), (185, 860, 74), (330, 850, 70), (400, 780, 52), (455, 850, 66), (560, 790, 50), (690, 840, 70), (430, 470, 34), (460, 500, 34), (120, 860, 50)):
        den(v, x, y, h)
    for m in (800, 1000, 1200, 1400, 1600, 1800):
        streep(v, [(0, hy(m)), (12, hy(m))], INKT, 3)
        tekst(v, f'{m}', 38, hy(m), 19, breed=50)
    for i, (naam, soort, a, b, xa, xb, (tx, ty), k) in enumerate(LIFTEN[:n]):
        fel = i in aan
        kl = k if fel else tuple(int(.45 * c + .55 * 235) for c in k)
        streep(v, [(xa, hy(a)), (xb, hy(b))], INKT, 11 if fel else 7)
        streep(v, [(xa, hy(a)), (xb, hy(b))], kl, 6 if fel else 4)
        for x, m in ((xa, a), (xb, b)):
            vlak(v, [(x - 15, hy(m) + 10), (x + 15, hy(m) + 10), (x + 15, hy(m) - 8), (x, hy(m) - 21), (x - 15, hy(m) - 8)], kl, 3)
        u = .55
        x, y = xa + (xb - xa) * u, hy(a) + (hy(b) - hy(a)) * u
        vlak(v, [(x - 13, y + 9), (x + 13, y + 9), (x + 13, y + 33), (x - 13, y + 33)], kl, 3)
        streep(v, [(x, y), (x, y + 9)], INKT, 3)
        if fel:
            w, d = 330, soort.split(' · ')
            tx = min(max(tx, w / 2 + 8), 712 - w / 2)
            vlak(v, [(tx - w / 2, ty - 58), (tx + w / 2, ty - 58), (tx + w / 2, ty + 58), (tx - w / 2, ty + 58)], PAPIER, 5)
            tekst(v, naam, tx, ty - 24, 50, tuple(int(c * .62) for c in k[::-1]), w - 26, rand=1)
            tekst(v, f'{d[1]} · tot {b} m', tx, ty + 28, 34, breed=w - 26)
    vlak(v, [(0, 0), (720, 0), (720, 92), (0, 92)], ROOD, 5)
    tekst(v, 'De liften', 360, 46, 50, WIT_T, 640, font=T.SLAB)
    af(v, f'liften_{"".join(map(str, aan))}')


# ---------------------------------------------------------------- 2. kilometers piste: drie linten van een berg
def kilometers(n):
    v = doek(720, 930, LUCHT)
    vlak(v, [(-9, 700), (120, 430), (230, 330), (360, 170), (470, 300), (600, 420), (730, 690), (730, 940), (-9, 940)], SNEEUW, 5)
    banen = [((40, 110, 200), 'blauw', 11, BLAUW, 180, -1), ((0, 0, 0), 'rood', 18, ROOD, 372, 0), ((0, 0, 0), 'zwart', 3, (45, 38, 36), 580, 1)]
    for i, (_, naam, km, k, x, s) in enumerate(banen[:n]):
        q = [(360 + s * 22 + (x - 360 - s * 22) * (j / 30) ** .8 + 24 * math.sin(j / 30 * 9 + i) * (j / 30), 225 + 455 * j / 30) for j in range(31)]
        streep(v, q, INKT, 40), streep(v, q, k, 32), streep(v, q, tuple(min(255, c + 60) for c in k), 3)
        cv2.circle(v, tuple(P((x, 745))[0]), 82 * S, INKT, -1, cv2.LINE_AA)
        cv2.circle(v, tuple(P((x, 745))[0]), 77 * S, k, -1, cv2.LINE_AA)
        tekst(v, str(km), x, 730, 78, WIT_T, 130)
        tekst(v, 'km', x, 782, 30, WIT_T, 90)
        tekst(v, naam, x, 862, 40, INK_T, 150)
    for x, y, h in ((60, 640, 60), (105, 670, 60), (640, 640, 60), (680, 680, 60), (480, 500, 46), (258, 520, 46)):
        den(v, x, y, h)
    vlak(v, [(0, 0), (720, 0), (720, 92), (0, 92)], ROOD, 5)
    tekst(v, '32 kilometer piste', 360, 46, 44, WIT_T, 660, font=T.SLAB)
    af(v, f'km_{n}')


# ---------------------------------------------------------------- 3. het Black Quartett als concertposter
BAND = [('10', 'Black Horse', 'Rauner Steilhang', 60), ('3a', 'Black Power', 'Gasselhöhe Steilhang', 60), ('4', 'Black Queen', 'Finale Grande', 65), ('2', 'Black Rose', "Hahn'l Steilhang", 80)]


def band(n, kop):
    v = doek(720, 930, (52, 40, 38))
    for j in range(24):                                                     # stralen van het podium
        a, b = math.radians(j * 15), math.radians(j * 15 + 7)
        cv2.fillPoly(v, [P((360, 520), (360 + 900 * math.cos(a), 520 + 900 * math.sin(a)), (360 + 900 * math.cos(b), 520 + 900 * math.sin(b)))], (66, 52, 112), cv2.LINE_AA)
    for i, (nr, naam, piste, pct) in enumerate(BAND[:n]):
        y = 228 + 172 * i
        ster = [(118 + (74 if j % 2 else 50) * math.cos(math.radians(j * 18)), y + (74 if j % 2 else 50) * math.sin(math.radians(j * 18))) for j in range(20)]
        vlak(v, ster, GEEL, 4)
        cv2.circle(v, tuple(P((118, y))[0]), 46 * S, INKT, -1, cv2.LINE_AA)
        cv2.circle(v, tuple(P((118, y))[0]), 41 * S, (40, 34, 32), -1, cv2.LINE_AA)
        tekst(v, nr, 118, y, 46, WIT_T, 70)
        vlak(v, [(205, y - 66), (700, y - 66), (700, y + 66), (205, y + 66)], PAPIER, 4)
        vlak(v, [(560, y + 58), (692, y + 58), (692, y + 58 - 132 * pct / 100)], SNEEUW, 3)      # helling op schaal
        tekst(v, naam, 375, y - 26, 47, ROOD_T, 335)
        tekst(v, piste, 380, y + 28, 27, breed=335)
        tekst(v, f'{pct}%', 598, y - 36, 34, INK_T, 90)
    if kop:
        vlak(v, [(0, 0), (720, 0), (720, 128), (0, 128)], ROOD, 5)
        tekst(v, 'Black Quartett', 360, 62, 62, GEEL_T, 680, font=T.SLAB)
    else:
        vlak(v, [(0, 0), (720, 0), (720, 128), (0, 128)], ROOD, 5)
        tekst(v, 'De vier zwarte pistes', 360, 62, 44, WIT_T, 680, font=T.SLAB)
    af(v, f'band_{n}{"k" if kop else ""}')


# ---------------------------------------------------------------- 4. vier bergen, een skigebied
def bergen(n):
    v = doek(1000, 700, LUCHT)
    top = [('Reiteralm', 130, 300), ('Hochwurzen', 375, 335), ('Planai', 625, 290), ('Hauser Kaibling', 870, 265)]
    vlak(v, [(0, 330), (120, 240), (260, 320), (430, 215), (560, 310), (700, 200), (850, 300), (1000, 220), (1000, 700), (0, 700)], ROTS, 3)
    vlak(v, [(-9, 470), (1009, 470), (1009, 720), (-9, 720)], SNEEUW, 0)
    for i in (1, 3, 0, 2):
        naam, x, y = top[i]
        kl = SNEEUW if i < n else (222, 214, 204)
        vlak(v, [(x - 330, 790), (x - 95, y + 150), (x - 38, y + 40), (x, y), (x + 45, y + 55), (x + 105, y + 160), (x + 330, 790)], kl, 5)
        for dx, dy, h in ((-90, 330, 54), (-45, 350, 60), (85, 340, 56), (45, 330, 48)):
            den(v, x + dx, y + dy, h)
    for i, (naam, x, y) in enumerate(top[:n]):
        if i:
            q = top[i - 1]
            boog = [(q[1] + (x - q[1]) * u / 12, q[2] - 26 + (y - q[2]) * u / 12 + 40 * math.sin(math.pi * u / 12)) for u in range(13)]
            streep(v, boog, INKT, 5)
            cx, cy = boog[6]
            vlak(v, [(cx - 16, cy + 8), (cx + 16, cy + 8), (cx + 16, cy + 36), (cx - 16, cy + 36)], ROOD, 3)
        streep(v, [(x, y), (x, y - 62)], INKT, 5)
        vlak(v, [(x, y - 62), (x + 48, y - 48), (x, y - 32)], ROOD, 3)
        yy = 520 if i % 2 == 0 else 590
        w = 232
        vlak(v, [(max(6, x - w / 2), yy - 32), (min(994, x + w / 2), yy - 32), (min(994, x + w / 2), yy + 32), (max(6, x - w / 2), yy + 32)], PAPIER, 4)
        tekst(v, naam, (max(6, x - w / 2) + min(994, x + w / 2)) / 2, yy, 36, tuple(int(c * .7) for c in ROOD_T) if i == 0 else INK_T, w - 24)
    vlak(v, [(0, 0), (1000, 0), (1000, 92), (0, 92)], ROOD, 5)
    tekst(v, '4 bergen, 123 kilometer piste', 500, 46, 42, WIT_T, 940, font=T.SLAB)
    af(v, f'bergen_{n}')


if __name__ == '__main__':
    liften(1, (0,)), liften(2, (1,)), liften(4, (2, 3)), liften(5, (4,)), liften(5, (0, 1, 2, 3, 4))
    [kilometers(n) for n in (0, 1, 2, 3)]
    [band(n, k) for n, k in ((0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (4, 1))]
    [bergen(n) for n in (1, 2, 3, 4)]
