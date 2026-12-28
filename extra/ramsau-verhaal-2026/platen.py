"""Getekende posters voor de Ramsau-film: de kabelbaan zonder masten, de kombibaan, 220 km loipe, loipes op hoogte, sneeuw onder houtsnippers, de finish op 0,2 s.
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



def kop(v, t, b=720, h=92, sz=46):
    vlak(v, [(0, 0), (b, 0), (b, h), (0, h)], ROOD, 5)
    tekst(v, t, b / 2, h / 2, sz, WIT_T, b - 50, font=T.SLAB)


def kaart(v, t, x, y, w, h=62, sz=40, kleur=INK_T, onder=None):
    vlak(v, [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], PAPIER, 4)
    tekst(v, t, x, y - (17 if onder else 0), sz, kleur, w - 24, rand=1 if kleur != INK_T else 0)
    if onder:
        tekst(v, onder, x, y + 23, 34, breed=w - 24)


def gondel(v, x, y, k=GEEL, s=1.):
    streep(v, [(x, y), (x, y + 22 * s)], INKT, 4)
    vlak(v, [(x - 34 * s, y + 22 * s), (x + 34 * s, y + 22 * s), (x + 34 * s, y + 66 * s), (x - 34 * s, y + 66 * s)], k, 4)
    vlak(v, [(x - 25 * s, y + 30 * s), (x + 25 * s, y + 30 * s), (x + 25 * s, y + 48 * s), (x - 25 * s, y + 48 * s)], (222, 214, 190), 2)


# ---------------------------------------------------------------- 1. de kabelbaan: 1000 meter omhoog zonder mast
def kabel(n):
    v = doek(720, 930, LUCHT)
    hy = lambda m: 830 - (m - 1702) * .56
    vlak(v, [(-9, 850), (150, 835), (300, 800), (380, 660), (430, 470), (480, 360), (520, 285), (600, 262), (730, 250), (730, 940), (-9, 940)], ROTS, 5)
    for q in ([(430, 470), (480, 360), (520, 285), (500, 420), (470, 540)], [(380, 660), (430, 540), (440, 640), (400, 740)], [(520, 285), (730, 255), (730, 300), (610, 330), (560, 316)], [(600, 480), (640, 420), (650, 560), (610, 640)]):
        cv2.fillPoly(v, [P(*q)], SNEEUW, cv2.LINE_AA)
    vlak(v, [(-9, 850), (150, 835), (300, 800), (380, 850), (730, 860), (730, 940), (-9, 940)], SNEEUW, 4)
    for x, y, h in ((40, 890, 70), (200, 890, 64), (270, 880, 56), (430, 900, 60), (560, 905, 70), (680, 900, 62)):
        den(v, x, y, h)
    A, B = (110, hy(1702) - 14), (560, hy(2700) - 10)
    if n:
        q = [(A[0] + (B[0] - A[0]) * u / 30, A[1] + (B[1] - A[1]) * u / 30 + 46 * math.sin(math.pi * u / 30)) for u in range(31)]
        streep(v, q, INKT, 6)
        gondel(v, *q[17])
    vlak(v, [(66, 838), (150, 838), (150, 792), (108, 768), (66, 792)], GEEL, 4)
    vlak(v, [(530, 268), (640, 268), (640, 226), (530, 226)], (60, 160, 215), 4)
    kaart(v, '1702 m', 120, 715, 190)
    kaart(v, '2700 m', 590, 160, 190)
    if n == 0:
        for i, (x, y, r) in enumerate(((585, 240, 74), (520, 225, 46), (655, 225, 46))):
            ster = [(x + (r if j % 2 else r * .55) * math.cos(j * math.pi / 9), y + (r if j % 2 else r * .55) * math.sin(j * math.pi / 9)) for j in range(18)]
            vlak(v, ster, GEEL if i else (40, 110, 230), 4)
        kaart(v, '3400 kilo', 215, 330, 330, 104, 54, ROOD_T, 'springstof')
    if n >= 2:
        kaart(v, '1000 m omhoog', 205, 330, 350, 70, 44, ROOD_T)
    if n >= 3:
        kaart(v, '0 masten', 205, 425, 350, 70, 48, ROOD_T)
    kop(v, 'Kabelbaan Dachstein, 1969', sz=42)
    af(v, f'kabel_{n}')


# ---------------------------------------------------------------- 2. de kombibaan: stoelen en gondels aan een kabel
def kombi():
    v = doek(720, 930, LUCHT)
    vlak(v, [(0, 420), (120, 300), (230, 380), (360, 240), (470, 350), (600, 230), (720, 360), (720, 700), (0, 700)], ROTS, 3)
    vlak(v, [(-9, 830), (160, 760), (420, 600), (640, 470), (730, 455), (730, 940), (-9, 940)], SNEEUW, 5)
    for x, y, h in ((60, 890, 74), (200, 860, 66), (340, 830, 70), (520, 790, 76), (640, 740, 66), (430, 900, 70), (600, 890, 80)):
        den(v, x, y, h)
    f = lambda x: 640 - (x - 60) * .56
    for x in (150, 560):
        streep(v, [(x, f(x) - 4), (x, f(x) + 250)], INKT, 14), streep(v, [(x, f(x)), (x, f(x) + 248)], (170, 160, 150), 8)
        streep(v, [(x - 34, f(x) + 12), (x + 34, f(x) - 26)], INKT, 9)
    streep(v, [(-10, f(-10)), (730, f(730))], INKT, 6)
    for i, x in enumerate((60, 250, 355, 460, 660)):
        y = f(x)
        if i % 2 == 0 and i != 2 or i == 2:
            pass
        if i in (1, 4):
            gondel(v, x, y, (90, 60, 50), 1.25)
        else:                                                              # zespersoons stoel
            streep(v, [(x, y), (x, y + 44)], INKT, 5)
            vlak(v, [(x - 46, y + 44), (x + 46, y + 44), (x + 46, y + 72), (x - 46, y + 72)], BLAUW, 4)
            streep(v, [(x - 46, y + 78), (x + 46, y + 78)], INKT, 7)
            for q in range(6):
                cv2.circle(v, tuple(P((x - 38 + 15.2 * q, y + 40))[0]), 7 * S, (90, 150, 215), -1, cv2.LINE_AA)
                cv2.circle(v, tuple(P((x - 38 + 15.2 * q, y + 40))[0]), 7 * S, INKT, 2 * S, cv2.LINE_AA)
    kaart(v, '3 minuten', 190, 205, 320, 104, 52, ROOD_T, 'naar 1500 meter')
    kop(v, 'Rittisbergbahn')
    af(v, 'kombi')


# ---------------------------------------------------------------- 3. 220 km loipe naast Graz - Wenen
def ver(n):
    v = doek(720, 930, SNEEUW)
    vlak(v, [(0, 0), (720, 0), (720, 300), (560, 250), (430, 320), (300, 240), (150, 320), (0, 260)], LUCHT, 0)
    vlak(v, [(-9, 330), (90, 220), (170, 290), (290, 170), (400, 300), (520, 190), (640, 290), (730, 220), (730, 360), (-9, 380)], ROTS, 3)
    vlak(v, [(-9, 345), (180, 330), (400, 350), (730, 320), (730, 420), (-9, 420)], SNEEUW, 0)
    q = [(70 + 580 * (.5 - .5 * math.cos(u / 60 * math.pi * 5)) , 390 + 230 * u / 60) for u in range(int(60 * (1 if n else 0)) + 1)]
    if n:
        for d in (-9, 9):
            streep(v, [(x, y + d) for x, y in q], INKT, 9), streep(v, [(x, y + d) for x, y in q], (226, 190, 120), 5)
        kaart(v, '220 km loipe', 360, 480, 430, 84, 56, ROOD_T)
    if n >= 2:
        y = 760
        streep(v, [(80, y), (640, y)], INKT, 24), streep(v, [(80, y), (640, y)], (120, 112, 108), 17)
        for i in range(12):
            streep(v, [(100 + 46 * i, y), (122 + 46 * i, y)], SNEEUW, 3)
        for x, t in ((92, 'Graz'), (628, 'Wenen')):
            cv2.circle(v, tuple(P((x, y))[0]), 21 * S, INKT, -1, cv2.LINE_AA), cv2.circle(v, tuple(P((x, y))[0]), 15 * S, ROOD, -1, cv2.LINE_AA)
            tekst(v, t, x + (18 if x < 300 else -22), y - 48, 42, INK_T, 200)
        x = 330                                                            # autootje
        vlak(v, [(x - 48, y - 12), (x - 48, y - 36), (x - 26, y - 40), (x - 12, y - 62), (x + 24, y - 62), (x + 40, y - 38), (x + 52, y - 34), (x + 52, y - 12)], ROOD, 4)
        for c in (-26, 30):
            cv2.circle(v, tuple(P((x + c, y - 12))[0]), 12 * S, INKT, -1, cv2.LINE_AA)
        kaart(v, 'ongeveer 200 km', 360, 850, 380, 62, 38)
    for x, y, h in ((40, 440, 50), (690, 440, 54), (40, 700, 54), (686, 640, 54)):
        den(v, x, y, h)
    kop(v, 'Langlaufen in Ramsau')
    af(v, f'ver_{n}')


# ---------------------------------------------------------------- 4. loipes op drie hoogtes
def hoog(n):
    v = doek(720, 930, LUCHT)
    hy = lambda m: 800 - (m - 1135) * .372
    vlak(v, [(300, 700), (420, 480), (500, 300), (560, 205), (600, 180), (660, 215), (730, 190), (730, 940), (300, 940)], ROTS, 5)
    vlak(v, [(536, 232), (570, 190), (730, 190), (730, 260), (640, 250), (590, 270)], SNEEUW, 3)
    vlak(v, [(-9, 810), (60, 790), (150, 690), (215, 655), (330, 660), (420, 740), (520, 800), (730, 810), (730, 940), (-9, 940)], SNEEUW, 5)
    for x, y, h in ((90, 770, 44), (130, 730, 44), (390, 740, 44), (440, 780, 48), (40, 870, 60), (330, 890, 62), (690, 860, 60), (560, 850, 50)):
        den(v, x, y, h)
    L = [((60, 860, 660), 'Stadion', '1135 m, met licht', (225, 780, 330)), ((180, 664, 330), 'Rittisberg', '1500 m', (190, 575, 290)), ((570, 226, 725), 'Gletsjer', '2700 m', (330, 255, 290))]
    for i in ((1,), (1, 2), (0, 1, 2))[n - 1]:
        (x0, y, x1), naam, sub_, (tx, ty, w) = L[i]
        for d in (-7, 7):
            streep(v, [(x0, y + d), (x1, y + d)], INKT, 8), streep(v, [(x0, y + d), (x1, y + d)], (226, 190, 120), 4)
        fel = i == (1, 2, 0)[n - 1]
        kaart(v, naam, tx, ty, w, 100, 46, ROOD_T if fel else INK_T, sub_)
    if n == 3:
        for x in (110, 420, 640):
            streep(v, [(x, 850), (x, 740)], INKT, 6)
            cv2.circle(v, tuple(P((x, 738))[0]), 17 * S, INKT, -1, cv2.LINE_AA), cv2.circle(v, tuple(P((x, 738))[0]), 13 * S, (120, 230, 255), -1, cv2.LINE_AA)
    kop(v, 'Loipes op drie hoogtes' if n == 3 else 'Hoog in de sneeuw')
    af(v, f'hoog_{n}')


# ---------------------------------------------------------------- 5. de sneeuwberg onder houtsnippers, doorgesneden
def depot(n):
    v = doek(720, 930, (232, 216, 170))
    vlak(v, [(-9, 380), (120, 260), (240, 340), (380, 220), (520, 330), (640, 250), (730, 330), (730, 760), (-9, 760)], (120, 160, 120), 3)
    vlak(v, [(-9, 700), (730, 700), (730, 940), (-9, 940)], (90, 170, 120), 5)
    cv2.circle(v, tuple(P((600, 180))[0]), 52 * S, INKT, -1, cv2.LINE_AA), cv2.circle(v, tuple(P((600, 180))[0]), 47 * S, GEEL, -1, cv2.LINE_AA)
    for j in range(12):
        a = j * math.pi / 6
        streep(v, [(600 + 60 * math.cos(a), 180 + 60 * math.sin(a)), (600 + 80 * math.cos(a), 180 + 80 * math.sin(a))], GEEL, 7)
    boog = lambda r, h, x0=360: [(x0 - r + 2 * r * u / 40, 760 - h * math.sin(math.pi * u / 40) ** .62) for u in range(41)]
    if n:
        g = np.random.default_rng(4)
        vlak(v, boog(330, 400), (80, 130, 185), 5)
        for _ in range(620):                                               # losse snippers
            u, k = g.random(), g.uniform(.86, .99)
            x, h = 30 + 660 * u, 400 * math.sin(math.pi * u) ** .62
            y = 760 - h * k - 2
            if h < 25:
                continue
            c = [(96, 150, 205), (60, 105, 160), (120, 175, 225)][int(g.integers(3))]
            a = g.uniform(0, 3.1)
            streep(v, [(x, y), (x + 13 * math.cos(a), y + 13 * math.sin(a))], c, 5)
    vlak(v, boog(280, 330), SNEEUW, 5)
    tekst(v, 'sneeuw', 360, 590, 64, INK_T, 340)
    tekst(v, 'van vorige winter', 360, 652, 36, INK_T, 400)
    if n:
        kaart(v, 'houtsnippers', 215, 225, 350, 100, 46, ROOD_T, '„Hackschnitzel“')
        streep(v, [(230, 275), (262, 392)], INKT, 6)
        vlak(v, [(262, 400), (246, 372), (274, 368)], INKT, 0)
        kaart(v, 'tot 80% blijft over', 360, 850, 460, 70, 42)
    kop(v, 'Zomer in Ramsau')
    af(v, f'depot_{n}')


# ---------------------------------------------------------------- 6. finishfoto
def finish(n):
    v = doek(720, 930, (214, 226, 232))
    for i in range(26):
        for j in range(2):
            vlak(v, [(420 + 14 * j, 120 + 24 * i), (434 + 14 * j, 120 + 24 * i), (434 + 14 * j, 144 + 24 * i), (420 + 14 * j, 144 + 24 * i)], (40, 38, 38) if (i + j) % 2 else SNEEUW, 0)
    for i, (naam, x, y, k) in enumerate((('Oostenrijk', 438, 330, ROOD), ('Noorwegen', 392, 590, BLAUW))):
        streep(v, [(x - 250, y + 46), (x - 10, y + 46), (x + 26, y + 30)], INKT, 14), streep(v, [(x - 250, y + 46), (x - 12, y + 46), (x + 22, y + 32)], k, 8)
        vlak(v, [(x - 92, y + 36), (x - 92, y - 12), (x - 46, y - 40), (x - 40, y + 4), (x, y + 14), (x + 4, y + 36)], SNEEUW, 5)
        vlak(v, [(x - 98, y - 10), (x - 44, y - 44), (x - 70, y - 118), (x - 136, y - 96)], k, 5)
        kaart(v, naam, 215, y + 112, 340, 62, 44, INK_T)
    kaart(v, '0,2 seconde', 360, 830, 480, 100, 62, ROOD_T)
    kop(v, 'WK estafette 1999')
    af(v, 'finish')


# ---------------------------------------------------------------- 7. de zuidwand met de route van 1909
def wand(n):
    v = doek(720, 930, LUCHT)
    g = np.random.default_rng(7)
    top = [(-9, 330), (60, 300), (130, 330), (215, 235), (290, 265), (365, 150), (430, 215), (500, 190), (590, 290), (660, 270), (730, 320)]
    vlak(v, [(-9, 940), *top, (730, 940)], ROTS, 6)
    for x, y in ((365, 150), (215, 235), (500, 190)):
        vlak(v, [(x, y), (x + 46, y + 56), (x + 14, y + 44), (x - 6, y + 80), (x - 26, y + 42), (x - 48, y + 66)], SNEEUW, 3)
    for _ in range(34):                                                    # scheuren, richels en schaduwvlakken
        x, y = g.uniform(20, 700), g.uniform(390, 800)
        l = g.uniform(40, 120)
        vlak(v, [(x, y), (x + 16, y + l * .3), (x + 9, y + l), (x - 12, y + l * .6)], (126, 114, 106) if g.random() < .7 else (176, 166, 156), 0)
        if g.random() < .4:
            streep(v, [(x + 20, y), (x + 34, y + l * .4), (x + 28, y + l * .8)], (96, 84, 78), 3)
    for x, y, b in ((120, 470, 110), (560, 430, 120), (250, 640, 130), (590, 660, 110), (90, 730, 90)):
        vlak(v, [(x - b / 2, y), (x + b / 2, y - 12), (x + b / 2 - 16, y + 9), (x - b / 2 + 20, y + 16)], SNEEUW, 2)
    vlak(v, [(-9, 850), (200, 800), (420, 840), (730, 790), (730, 940), (-9, 940)], SNEEUW, 5)
    route = [(330, 812), (345, 740), (315, 660), (372, 590), (350, 500), (400, 430), (362, 340), (384, 250), (365, 158)]
    dicht = []
    for (x0, y0), (x1, y1) in zip(route, route[1:]):
        dicht += [(x0 + (x1 - x0) * u / 8, y0 + (y1 - y0) * u / 8) for u in range(8)]
    k = len(dicht) if n else 0
    for i in range(0, k - 1, 2):
        streep(v, [dicht[i], dicht[i + 1]], INKT, 13), streep(v, [dicht[i], dicht[i + 1]], ROOD, 8)
    for i, c in ((26, ROOD), (20, BLAUW)):                                    # twee klimmers aan een touw
        x, y = dicht[i]
        if i == 26:
            streep(v, [(x + 30, y), dicht[20]], (120, 190, 220), 4)
        x += 28
        for q in ((-22, -34), (20, -44), (-16, 34), (16, 30)):
            streep(v, [(x, y), (x + q[0], y + q[1])], INKT, 9)
        vlak(v, [(x - 13, y - 20), (x + 13, y - 20), (x + 11, y + 14), (x - 11, y + 14)], c, 4)
        cv2.circle(v, tuple(P((x, y - 32))[0]), 12 * S, INKT, -1, cv2.LINE_AA), cv2.circle(v, tuple(P((x, y - 32))[0]), 9 * S, (170, 200, 240), -1, cv2.LINE_AA)
    if n > 1:
        streep(v, [(655, 160), (655, 800)], INKT, 9), streep(v, [(655, 160), (655, 800)], GEEL, 4)
        for y in (160, 800):
            streep(v, [(630, y), (680, y)], INKT, 9), streep(v, [(632, y), (678, y)], GEEL, 4)
        kaart(v, '850 meter', 555, 655, 280, 92, 52, ROOD_T)
    else:
        kaart(v, 'Irg en Franz Steiner', 360, 868, 480, 76, 42)
    if n > 1:
        kaart(v, 'recht omhoog', 360, 868, 380, 76, 42)
    kop(v, 'Zuidwand, 1909')
    af(v, f'wand_{n}')


# ---------------------------------------------------------------- 8. finishfoto van Onkel: zijn buik is over de streep, zijn schoen niet
def finish_onkel(n):
    v = doek(720, 930, (214, 226, 232))
    vlak(v, [(-9, 700), (730, 700), (730, 940), (-9, 940)], SNEEUW, 4)
    for i in range(24):
        for j in range(2):
            vlak(v, [(470 + 13 * j, 112 + 26 * i), (483 + 13 * j, 112 + 26 * i), (483 + 13 * j, 138 + 26 * i), (470 + 13 * j, 138 + 26 * i)], (40, 38, 38) if (i + j) % 2 else SNEEUW, 0)
    H, BR, GR = (170, 200, 240), (45, 72, 120), (70, 120, 60)
    # Resi: smal, haar schoen net over de streep
    y = 372
    streep(v, [(250, y + 8), (560, y + 8), (592, y - 6)], INKT, 13), streep(v, [(250, y + 8), (558, y + 8), (588, y - 5)], ROOD, 7)
    vlak(v, [(330, y - 120), (386, y - 124), (460, y - 44), (468, y - 14), (438, y - 12), (384, y - 70), (330, y - 26), (296, y - 40)], (120, 60, 40), 4)
    vlak(v, [(438, y - 26), (478, y - 26), (506, y - 8), (506, y + 4), (436, y + 4)], (60, 60, 200), 4)
    vlak(v, [(318, y - 190), (366, y - 200), (392, y - 120), (330, y - 112)], (60, 60, 200), 4)
    streep(v, [(350, y - 172), (410, y - 142), (432, y - 176)], INKT, 24), streep(v, [(350, y - 172), (410, y - 142), (432, y - 176)], SNEEUW, 15)
    cv2.circle(v, tuple(P((366, y - 226))[0]), 34 * S, INKT, -1, cv2.LINE_AA), cv2.circle(v, tuple(P((366, y - 226))[0]), 30 * S, H, -1, cv2.LINE_AA)
    vlak(v, [(330, y - 226), (344, y - 262), (384, y - 262), (396, y - 240), (360, y - 238), (346, y - 206), (318, y - 196)], (120, 190, 226), 4)
    cv2.circle(v, tuple(P((380, y - 226))[0]), 4 * S, INKT, -1, cv2.LINE_AA)
    # Onkel: buik ruim over de streep, schoen ervoor
    y = 690
    streep(v, [(150, y + 8), (426, y + 8), (452, y - 2)], INKT, 13), streep(v, [(150, y + 8), (424, y + 8), (449, y - 1)], BLAUW, 7)
    vlak(v, [(330, y - 110), (430, y - 104), (420, y - 20), (376, y - 20), (372, y - 66), (330, y - 26), (292, y - 38)], (70, 100, 150), 4)
    vlak(v, [(372, y - 28), (410, y - 28), (438, y - 10), (438, y + 4), (368, y + 4)], (45, 60, 90), 4)
    cv2.ellipse(v, tuple(P((432, y - 150))[0]), (94 * S, 76 * S), 0, 0, 360, INKT, -1, cv2.LINE_AA), cv2.ellipse(v, tuple(P((432, y - 150))[0]), (89 * S, 71 * S), 0, 0, 360, GR, -1, cv2.LINE_AA)
    streep(v, [(382, y - 196), (446, y - 164), (470, y - 206)], INKT, 28), streep(v, [(382, y - 196), (446, y - 164), (470, y - 206)], GR, 19)
    cv2.circle(v, tuple(P((400, y - 250))[0]), 42 * S, INKT, -1, cv2.LINE_AA), cv2.circle(v, tuple(P((400, y - 250))[0]), 37 * S, H, -1, cv2.LINE_AA)
    vlak(v, [(404, y - 244), (436, y - 250), (466, y - 236), (440, y - 228), (410, y - 228)], BR, 4)                 # snor
    cv2.circle(v, tuple(P((420, y - 262))[0]), 5 * S, INKT, -1, cv2.LINE_AA)
    vlak(v, [(346, y - 272), (456, y - 280), (452, y - 290), (430, y - 292), (420, y - 326), (376, y - 322), (366, y - 288)], (60, 90, 55), 4)
    for x0, y0, r in ((478, 372, 54), (424, 690, 50)):                           # de schoenen omcirkeld
        cv2.ellipse(v, tuple(P((x0, y0 - 12))[0]), (r * S, 34 * S), 0, 0, 360, GEEL, 5 * S, cv2.LINE_AA)
    kaart(v, 'Resi', 125, 330, 190, 72, 46, ROOD_T)
    kaart(v, 'Onkel', 125, 610, 190, 72, 46, INK_T)
    kaart(v, '0,2 seconde', 360, 838, 420, 96, 58, ROOD_T, 'de schoen telt')
    kop(v, 'Finishfoto')
    af(v, 'finish_onkel')


def vlam():
    """Kaiserschmarrn die in brand staat (twee beelden om te laten flakkeren), voor beelden/dingen."""
    D = os.path.join(M, '..', '..', 'animatie-studio', 'beelden', 'dingen')
    b = cv2.imread(f'{D}/schmarrn.png', -1)
    h, w = b.shape[:2]
    for k in (0, 1):
        g = np.random.default_rng(k + 2)
        v = np.zeros((h + 330, w, 4), np.uint8)
        for kl, maat in (((40, 26, 30), 1.16), ((60, 130, 250), 1.), ((90, 215, 255), .62), ((225, 250, 255), .30)):
            g = np.random.default_rng(k + 2)
            for i in range(6):
                x, H_ = w * (.31 + .078 * i), (250 + 170 * g.random()) * (1.25 - .16 * abs(i - 2.5)) * (.55 + .45 * maat)
                r, y0, z = 82 * maat, 330 + h * .55, 26 * (1 if (i + k) % 2 else -1)
                q = [(x - r, y0), (x - r * .9, y0 - H_ * .35), (x - r * .35 + z * .5, y0 - H_ * .62), (x + z, y0 - H_), (x + r * .55 + z * .3, y0 - H_ * .5), (x + r, y0 - H_ * .22), (x + r, y0)]
                q = np.int32([(sum(math.comb(6, j) * (1 - u) ** (6 - j) * u ** j * p[0] for j, p in enumerate(q)) * .55 + .45 * np.interp(u * 6, range(7), [p[0] for p in q]),
                               sum(math.comb(6, j) * (1 - u) ** (6 - j) * u ** j * p[1] for j, p in enumerate(q)) * .35 + .65 * np.interp(u * 6, range(7), [p[1] for p in q])) for u in np.linspace(0, 1, 49)])
                cv2.fillPoly(v, [q], (*kl, 255), cv2.LINE_AA)
        a = b[..., 3:] / 255.
        d = v[330:]
        d[..., :3] = d[..., :3] * (1 - a) + b[..., :3] * a
        d[..., 3] = np.maximum(d[..., 3], b[..., 3])
        cv2.imwrite(f'{D}/schmarrn_vlam{k}.png', v)


if __name__ == '__main__':
    [kabel(n) for n in (0, 1, 2, 3)]
    kombi()
    [ver(n) for n in (0, 1, 2)]
    [hoog(n) for n in (1, 2, 3)]
    [depot(n) for n in (0, 1)]
    finish(1)
    [wand(n) for n in (0, 1, 2)]
    finish_onkel(1)
    vlam()
