"""Prentjes: een getekend kaartje naast Onkel dat laat zien waar hij over praat.

    {"soort": "prent", "prent": "lawine", "waarde": 4, "bij": "groot gevaar", "van": 6.7, "tot": 14.5}

prent         waarde                  wat je ziet
lawine        1 tot 5                 de lawineschaal, het geldende niveau licht op
sneeuw        "40 tot 60 cm"          een meetlat waar de sneeuw omhoog komt
helling       80 (procent)            een skiër op een helling die echt zo steil is
piste         "215" + kleur           het ronde pistebord (kleur: blauw, rood, zwart)
status        "open" of "gesloten"    een bordje aan een touw
getal         "4,7 km"                het getal, groot
bad           niets                   dampend buitenbad
snowpark      niets                   schans en rail
ding          naam uit beelden/dingen gondel, schnitzel, strudel, soep, pint ...

`bij` is de korte tekst eronder. Een waarde komt altijd uit hetzelfde feit als de zin; is er geen passend prentje, laat het dan weg."""
import math

import cv2
import numpy as np

import teken as T

PAPIER, SNEEUW, LUCHT = (222, 246, 255), (252, 250, 246), (232, 214, 178)
INKT_, ROOD_ = (44, 26, 22), (179, 38, 43)                # letters gaan als rood, groen, blauw
ROOD, BLAUW, GROEN, DONKER = (43, 38, 179), (150, 92, 40), (83, 130, 47), (52, 44, 40)
SCHAAL = [(96, 190, 130), (70, 222, 250), (50, 150, 245), (44, 44, 214), (36, 24, 110)]      # Europese lawineschaal 1 tot 5
SOORTEN = ('lawine', 'sneeuw', 'helling', 'piste', 'status', 'getal', 'bad', 'snowpark', 'ding')
B, HO, S = 460, 400, 2                                    # maat van het kaartje; er wordt op dubbele maat getekend


def _p(*q):
    return np.int32([[round(x * S), round(y * S)] for x, y in q])


def vorm(v, q, kleur, lijn=5):
    cv2.fillPoly(v, [_p(*q)], kleur, cv2.LINE_AA)
    if lijn:
        cv2.polylines(v, [_p(*q)], True, T.INKT, lijn * S, cv2.LINE_AA)


def rond(v, x, y, r, kleur, lijn=5):
    cv2.circle(v, tuple(_p((x, y))[0]), round(r * S), kleur, -1, cv2.LINE_AA)
    if lijn:
        cv2.circle(v, tuple(_p((x, y))[0]), round(r * S), T.INKT, lijn * S, cv2.LINE_AA)


def streep(v, q, kleur, dik):
    cv2.polylines(v, [_p(*q)], False, kleur, round(dik * S), cv2.LINE_AA)


def schrift(v, tekst, x, y, sz, kleur=INKT_, breed=400, rand=0, font=None):
    g = T.letters(str(tekst), font or T.TEKST, round(sz * S), tuple(kleur), rand * S, 0)
    T.plak(v, g, x * S, y * S, min(1., breed * S / g.shape[1]))


def golf(x0, x1, y, h, n, fase=0.):
    return [(x0 + (x1 - x0) * i / 40, y + h * math.sin(i / 40 * n * 2 * math.pi + fase)) for i in range(41)]


def _lawine(v, w, u, l):
    n = int(w)
    for i in range(5):
        aan = i < n and u * n > i
        h = (44 + 38 * i) * (1 if not aan else min(1., .55 + (u * n - i)))
        x, dik = 42 + i * 77, 68
        vorm(v, [(x, 292), (x, 292 - h), (x + dik, 292 - h), (x + dik, 292)], SCHAAL[i] if aan else (206, 222, 230), 7 if i == n - 1 and aan else 4)
        schrift(v, i + 1, x + dik / 2, 292 - min(h - 22, h / 2 + 8), 40 if i == n - 1 else 30, (255, 255, 255) if aan and i > 2 else INKT_)
    if u >= .95:                                          # pijltje boven het geldende niveau
        x, y = 42 + (n - 1) * 77 + 34, 292 - 44 - 38 * (n - 1) - 12
        if y > 48:
            vorm(v, [(x, y), (x - 20, y - 28), (x + 20, y - 28)], T.INKT, 0)


def _sneeuw(v, w, u, l):
    y = 278 - 150 * u
    for i in range(9):                                    # meetlat, zonder cijfers: het getal staat ernaast
        cv2.rectangle(v, *map(tuple, _p((76, 40 + i * 29), (112, 69 + i * 29))), ROOD if i % 2 else SNEEUW, -1)
    cv2.rectangle(v, *map(tuple, _p((76, 40), (112, 301))), T.INKT, 5 * S, cv2.LINE_AA)
    q = golf(22, 438, y, 9, 1.3, .6)
    vorm(v, q + [(438, 304), (22, 304)], SNEEUW)
    for x, d in ((60, 60), (190, 96), (300, 70), (395, 110)):
        if y + d < 292:
            streep(v, [(x, y + d), (x + 26, y + d + 5)], (214, 196, 170), 5)
    schrift(v, w, 280, 74, 58, ROOD_, 290)


def _helling(v, w, u, l):
    m = float(str(w).strip(' %').replace(',', '.')) / 100
    b = min(360., 225 / m)
    h = b * m
    x0, y0 = 40, 296
    vorm(v, [(x0, y0), (x0, y0 - h), (x0 + b, y0)], SNEEUW, 6)
    a = math.atan(m)
    k = .30 + .32 * u
    px, py = x0 + b * k, y0 - h * (1 - k)
    c, s = math.cos(a), math.sin(a)
    z = lambda x, y: (px + 1.25 * (c * x + s * y), py + 1.25 * (s * x - c * y))       # x langs de helling, y er loodrecht op
    streep(v, [z(-34, 3), z(34, 3), z(42, 9)], ROOD, 7)
    streep(v, [z(-4, 5), z(12, 20), z(-6, 34)], T.INKT, 13)
    streep(v, [z(-6, 34), z(12, 58)], BLAUW, 19)
    streep(v, [z(8, 50), z(26, 42)], BLAUW, 9)
    streep(v, [z(26, 42), z(4, 8)], T.INKT, 4)
    rond(v, *z(18, 74), 12, (150, 190, 236), 3)
    streep(v, [z(8, 82), z(26, 86)], GROEN, 9)
    schrift(v, f"{str(w).strip(' %')}%", 348, 74, 74, ROOD_, 200)


def _piste(v, w, u, l):
    kl = dict(blauw=(176, 104, 30), rood=(40, 36, 200), zwart=(44, 38, 36))[l.get('kleur', 'rood')]
    cv2.rectangle(v, *map(tuple, _p((218, 160), (242, 306))), (70, 104, 150), -1)
    cv2.rectangle(v, *map(tuple, _p((218, 160), (242, 306))), T.INKT, 5 * S)
    r = 104 * (.8 + .2 * u)
    rond(v, 230, 146, r, (250, 252, 255), 6)
    rond(v, 230, 146, r - 14, kl, 0)
    schrift(v, w, 230, 146, 84, (255, 255, 255), 150)


def _status(v, w, u, l):
    dicht = str(w).lower() != 'open'
    a = math.radians(7 * (1 - u) * math.cos(u * 9))
    d = lambda x, y: (230 + math.cos(a) * (x - 230) - math.sin(a) * (y - 30), 30 + math.sin(a) * (x - 230) + math.cos(a) * (y - 30))
    streep(v, [d(86, 130), (230, 34), d(374, 130)], (96, 150, 190), 9)
    rond(v, 230, 34, 11, (150, 170, 180), 4)
    vorm(v, [d(48, 126), d(412, 126), d(412, 252), d(48, 252)], (40, 36, 190) if dicht else GROEN, 7)
    schrift(v, str(w).upper(), *d(230, 189), 66, (255, 255, 255), 320)


def _getal(v, w, u, l):
    schrift(v, w, 230, 168, 128 * (.86 + .14 * u), ROOD_, 392)
    streep(v, golf(230 - 150 * u, 230 + 150 * u, 262, 5, 3), GROEN, 8)


def _bad(v, w, u, l):
    vorm(v, [(20, 24), (440, 24), (440, 190), (20, 190)], LUCHT, 0)
    vorm(v, [(20, 190), (110, 74), (170, 140), (262, 48), (360, 160), (400, 122), (440, 170), (440, 190)], SNEEUW)
    vorm(v, [(46, 196), (414, 196), (442, 306), (18, 306)], (206, 176, 78), 6)
    for i, y in enumerate((222, 250, 280)):
        streep(v, golf(62 - i * 9, 398 + i * 9, y, 5, 4, i + 5 * u), (246, 232, 190), 6)
    for x in (130, 230, 330):                             # damp
        q = [(x + 11 * math.sin(i / 3 + 4 * u + x), 188 - i * 6 * (.4 + .6 * u)) for i in range(16)]
        streep(v, q, (255, 255, 255), 13)


def _snowpark(v, w, u, l):
    vorm(v, [(20, 306), (20, 262), (120, 256), (196, 226), (238, 164), (262, 164), (268, 262), (440, 268), (440, 306)], SNEEUW, 6)
    streep(v, [(238, 164), (262, 164)], ROOD, 9)
    for x in (316, 402):
        streep(v, [(x, 266), (x, 226)], T.INKT, 9)
    streep(v, [(296, 224), (424, 224)], T.INKT, 17)
    streep(v, [(299, 224), (421, 224)], (60, 190, 250), 8)
    boog = [(212 + 178 * i / 30, 150 - 280 * (i / 30) * (1 - i / 30)) for i in range(int(30 * u) + 1)]
    for p, q in list(zip(boog, boog[1:]))[::2]:            # de sprong, gestippeld
        streep(v, [p, q], ROOD, 7)
    if u >= 1:
        streep(v, [(372, 136), (391, 151), (394, 126)], ROOD, 7)


def _ding(v, w, u, l):
    d = T.ding(l.get('naam', w))
    z = min(370 * S / d.shape[1], 262 * S / d.shape[0]) * (.9 + .1 * u)
    T.plak(v, d, 230 * S, 166 * S, z)


def kaartje(l, u):
    """Het hele kaartje (b, g, r, dekking); u loopt van 0 naar 1 terwijl het prentje tot leven komt."""
    soort, w, bij = l['prent'], l.get('waarde', ''), l.get('bij', '')
    if soort not in SOORTEN:
        raise SystemExit(f"Onbekende prent '{soort}'. Kies uit: {', '.join(SOORTEN)}")
    u = round(min(1., max(0., u)) * 12) / 12

    def maak():
        v = np.full((HO * S, B * S, 3), PAPIER, np.uint8)
        globals()['_' + soort](v, w, 1 - (1 - u) ** 2, l)
        if bij:
            schrift(v, bij, B / 2, 348, 44, INKT_, B - 44)
        cv2.rectangle(v, (0, 0), (B * S - 1, HO * S - 1), T.INKT, 14 * S)
        v = cv2.resize(v, (B, HO), interpolation=cv2.INTER_AREA)
        k = np.zeros((HO + 9, B + 9, 4), np.uint8)
        k[9:, 9:] = (0, 0, 0, 90)
        k[:HO, :B, :3], k[:HO, :B, 3] = v, 255
        return k
    return T.onthoud(('prent', soort, str(w), bij, l.get('kleur'), l.get('naam'), u), maak)
