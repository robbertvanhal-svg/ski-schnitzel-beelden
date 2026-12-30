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
telefoon      "140"                   telefoon die overgaat, het nummer op het scherm
klok          "18-21"                 klok met het stuk tussen die uren gekleurd (hele of halve uren, 18.30)
kalender      "2 jan"                 scheurkalender met de dag en de maand; ook "3-7 jan" of "30 dec - 1 jan"
huis          "1507" of niets         oud houten huis, het jaartal boven de deur
ski           "1947" of niets         een paar ski's
racket        niets                   tennisracket en bal
schans        niets                   springer vliegt van de schans
nacht         niets                   maan, lichtmasten en een verlichte piste
slee          niets                   slee op de rodelbaan
beker         "1" of niets            wedstrijdbeker
mensen        "40" of niets           skiërs op een rij
lift          niets                   stoeltjeslift
sauna         niets                   houten sauna met damp
pizza         niets                   pizza op een houten plank, dampend
vuurwerk      "0:00" of niets         vuurwerk boven een besneeuwde berg, het tijdstip eronder

Neem liever een echt beeld dan getal: een getal staat al op het bord.

`bij` is de korte tekst eronder. Een waarde komt altijd uit hetzelfde feit als de zin; is er geen passend prentje, laat het dan weg."""
import math
import re

import cv2
import numpy as np

import teken as T

PAPIER, SNEEUW, LUCHT = (222, 246, 255), (252, 250, 246), (232, 214, 178)
INKT_, ROOD_ = (44, 26, 22), (179, 38, 43)                # letters gaan als rood, groen, blauw
ROOD, BLAUW, GROEN, DONKER = (43, 38, 179), (150, 92, 40), (83, 130, 47), (52, 44, 40)
SCHAAL = [(96, 190, 130), (70, 222, 250), (50, 150, 245), (44, 44, 214), (36, 24, 110)]      # Europese lawineschaal 1 tot 5
SOORTEN = ('lawine', 'sneeuw', 'helling', 'piste', 'status', 'getal', 'bad', 'snowpark', 'ding',
           'telefoon', 'klok', 'kalender', 'huis', 'ski', 'racket', 'schans', 'nacht', 'slee', 'beker', 'mensen', 'lift', 'sauna', 'pizza', 'vuurwerk')
STAPPEN = 24                                              # tekeningen in een rondje leven, 12 per seconde: een rondje duurt 2 tellen
LEVEND = ('lawine', 'status', 'getal', 'bad', 'ding', 'telefoon', 'huis', 'nacht', 'slee', 'beker', 'mensen', 'lift', 'sauna', 'pizza', 'vuurwerk')
F = 0.                                                    # waar we in dat rondje zijn (0 tot 2 pi); 0 = het prentje zoals het stilstaat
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
    if not str(tekst).strip():
        return
    g = T.letters(str(tekst), font or T.TEKST, round(sz * S), tuple(kleur), rand * S, 0)
    T.plak(v, g, x * S, y * S, min(1., breed * S / g.shape[1]))


def golf(x0, x1, y, h, n, fase=0.):
    return [(x0 + (x1 - x0) * i / 40, y + h * math.sin(i / 40 * n * 2 * math.pi + fase)) for i in range(41)]


def draai(q, x, y, a):
    c, s = math.cos(a), math.sin(a)
    return [(x + c * (p[0] - x) - s * (p[1] - y), y + s * (p[0] - x) + c * (p[1] - y)) for p in q]


def vlokken(v, x0, y0, x1, y1, banen=6, op_baan=4):
    """Rustig vallende sneeuw: elke vlok schuift in een rondje op naar de plek van de volgende, dus het loopt naadloos door."""
    for b in range(banen):
        for i in range(op_baan):
            k = ((i + F / (2 * math.pi)) / op_baan + .618 * b) % 1
            rond(v, x0 + (x1 - x0) * (b + .5) / banen + 9 * math.sin(4 * math.pi * k + b), y0 + (y1 - y0) * k, 5.5 if b % 2 else 4.2, (236, 206, 170), 0)


def _lawine(v, w, u, l):
    n = int(w)
    for i in range(5):
        aan = i < n and u * n > i
        h = (44 + 38 * i) * (1 if not aan else min(1., .55 + (u * n - i)))
        x, dik = 42 + i * 77, 68
        vorm(v, [(x, 292), (x, 292 - h), (x + dik, 292 - h), (x + dik, 292)], SCHAAL[i] if aan else (206, 222, 230), 7 if i == n - 1 and aan else 4)
        schrift(v, i + 1, x + dik / 2, 292 - min(h - 22, h / 2 + 8), 40 if i == n - 1 else 30, (255, 255, 255) if aan and i > 2 else INKT_)
    if u >= .95:                                          # pijltje boven het geldende niveau
        x, y = 42 + (n - 1) * 77 + 34, 292 - 44 - 38 * (n - 1) - 12 - 7 * abs(math.sin(F))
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
    a = math.radians(7 * (1 - u) * math.cos(u * 9) + 2.4 * math.sin(F))
    d = lambda x, y: (230 + math.cos(a) * (x - 230) - math.sin(a) * (y - 30), 30 + math.sin(a) * (x - 230) + math.cos(a) * (y - 30))
    streep(v, [d(86, 130), (230, 34), d(374, 130)], (96, 150, 190), 9)
    rond(v, 230, 34, 11, (150, 170, 180), 4)
    vorm(v, [d(48, 126), d(412, 126), d(412, 252), d(48, 252)], (40, 36, 190) if dicht else GROEN, 7)
    schrift(v, str(w).upper(), *d(230, 189), 66, (255, 255, 255), 320)


def _getal(v, w, u, l):
    schrift(v, w, 230, 168, 128 * (.86 + .14 * u), ROOD_, 392)
    streep(v, golf(230 - 150 * u, 230 + 150 * u, 262, 5, 3, -F), GROEN, 8)


def _bad(v, w, u, l):
    vorm(v, [(20, 24), (440, 24), (440, 190), (20, 190)], LUCHT, 0)
    vorm(v, [(20, 190), (110, 74), (170, 140), (262, 48), (360, 160), (400, 122), (440, 170), (440, 190)], SNEEUW)
    vorm(v, [(46, 196), (414, 196), (442, 306), (18, 306)], (206, 176, 78), 6)
    for i, y in enumerate((222, 250, 280)):
        streep(v, golf(62 - i * 9, 398 + i * 9, y, 5, 4, i + 5 * u + F), (246, 232, 190), 6)
    for x in (130, 230, 330):                             # damp
        q = [(x + 11 * math.sin(i / 3 + 4 * u + x - F), 188 - i * 6 * (.4 + .6 * u)) for i in range(16)]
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
    a = 3.2 * math.sin(F) if l.get('naam', w) == 'gondel' else 0.       # de gondel schommelt aan zijn kabel, het eten wipt even op
    k = math.radians(a) * d.shape[0] * z / 2
    T.plak(v, d, 230 * S + k, 166 * S - (0 if a else 5 * S * max(0., math.sin(F))), z, a)


HOUT, HOUTD, GEEL, HUID, NACHT = (86, 134, 190), (52, 84, 128), (90, 205, 250), (150, 190, 236), (112, 62, 38)


def vlak(v, x0, y0, x1, y1, kleur, lijn=5):
    vorm(v, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], kleur, lijn)


def _telefoon(v, w, u, l):
    s = 5 * math.sin(u * 40) * (1 - u) + (4 * math.sin(6 * F) if F < 3.2 else 0)                    # trilt terwijl hij overgaat
    vorm(v, [(150 + s, 26), (310 + s, 26), (318 + s, 34), (318 + s, 292), (310 + s, 300), (150 + s, 300), (142 + s, 292), (142 + s, 34)], (74, 60, 54), 6)
    vlak(v, 156 + s, 50, 304 + s, 262, (244, 232, 206), 3)
    schrift(v, w, 230 + s, 122, 74, ROOD_, 132)
    rond(v, 230 + s, 212, 30, (96, 178, 80), 4)
    streep(v, [(216 + s, 204), (218 + s, 218), (230 + s, 226), (244 + s, 224)], (255, 255, 255), 8)
    rond(v, 230 + s, 281, 8, (190, 190, 190), 0)
    for i in range(1 + int(2.99 * u)):
        for k in (-1, 1):
            q = [(230 + k * (112 + 26 * i) * math.cos(a), 160 + (112 + 26 * i) * math.sin(a)) for a in [(-.42 + .84 * j / 12) for j in range(13)]]
            streep(v, q, ROOD, 8)


def _klok(v, w, u, l):
    t = [int(q[0]) + int(q[1] or 0) / 60 for q in re.findall(r'(\d{1,2})(?:[.:](\d\d))?', str(w))]
    if len(t) != 2 or not 0 < t[1] - t[0] <= 12:             # niet te lezen als twee tijden: dan het getal zelf
        return _getal(v, w, u, l)
    a, b = t
    h = lambda t: math.radians(t % 12 * 30 - 90)
    eind = a + (b - a) * u
    rond(v, 230, 166, 134, HOUTD, 7)
    rond(v, 230, 166, 114, SNEEUW, 4)
    n = max(2, int((eind - a) * 8))
    vorm(v, [(230, 166)] + [(230 + 108 * math.cos(h(a) + math.radians(30 * (eind - a)) * i / n), 166 + 108 * math.sin(h(a) + math.radians(30 * (eind - a)) * i / n)) for i in range(n + 1)], GEEL, 0)
    for i in range(12):
        c, s = math.cos(i * math.pi / 6), math.sin(i * math.pi / 6)
        r = 88 if i % 3 == 0 else 97
        streep(v, [(230 + r * c, 166 + r * s), (230 + 105 * c, 166 + 105 * s)], T.INKT, 8 if i % 3 == 0 else 5)
    m = math.radians(eind % 1 * 360 - 90)
    streep(v, [(230, 166), (230 + 88 * math.cos(m), 166 + 88 * math.sin(m))], T.INKT, 8)
    streep(v, [(230, 166), (230 + 62 * math.cos(h(eind)), 166 + 62 * math.sin(h(eind)))], ROOD, 13)
    rond(v, 230, 166, 10, T.INKT, 0)


def _kalender(v, w, u, l):
    # "3 – 7 jan" is één blaadje met "3–7"; loopt het over twee maanden ("30 dec – 1 jan"), dan staan beide dagen er voluit op
    w = re.sub(r'\s*(?:[-–—]|t/m|tot)\s*', '–', str(w).strip())
    twee = re.fullmatch(r'(\d+ [^\W\d]+)\.?–(\d+ [^\W\d]+)\.?', w)
    dag, _, maand = w.partition(' ')
    vlak(v, 128, 66, 344, 304, (206, 214, 222))
    vlak(v, 118, 54, 334, 294, SNEEUW, 6)
    vlak(v, 118, 54, 334, 116, ROOD, 6)
    if twee:
        schrift(v, 'VAN – T/M', 226, 88, 36, (255, 255, 255), 196)
        schrift(v, twee[1], 226, 164, 74, INKT_, 190)
        schrift(v, twee[2], 226, 242, 74, INKT_, 190)
    else:
        schrift(v, maand.upper(), 226, 84, 46, (255, 255, 255), 196)
        schrift(v, dag, 226, 206, 146, INKT_, 190)
    for x in (166, 286):
        streep(v, [(x, 34), (x, 70)], T.INKT, 13)
        streep(v, [(x, 36), (x, 68)], (196, 200, 206), 6)
    if u < 1:                                             # het vorige blaadje waait weg
        a, dx, dy = -.9 * u, 210 * u, -230 * u * u
        d = lambda x, y: (226 + dx + math.cos(a) * (x - 226) - math.sin(a) * (y - 206), 206 + dy + math.sin(a) * (x - 226) + math.cos(a) * (y - 206))
        vorm(v, [d(124, 122), d(328, 122), d(328, 288), d(124, 288)], (232, 240, 244), 5)


def _huis(v, w, u, l):
    vlokken(v, 24, 24, 436, 276)
    vorm(v, [(18, 306), (18, 284), (160, 276), (300, 282), (442, 276), (442, 306)], SNEEUW)
    vlak(v, 96, 204, 364, 286, (214, 230, 240))
    vlak(v, 96, 132, 364, 206, HOUT)
    for y in (150, 168, 187):
        streep(v, [(99, y), (361, y)], HOUTD, 3)
    vorm(v, [(96, 132), (230, 62), (364, 132)], HOUT)
    vorm(v, [(52, 142), (230, 34), (408, 142), (396, 158), (230, 62), (64, 158)], SNEEUW, 6)
    for x in (112, 304):
        vlak(v, x, 222, x + 44, 260, GEEL if u > .4 else (150, 130, 110), 4)
        streep(v, [(x + 22, 222), (x + 22, 260)], T.INKT, 3)
        vlak(v, x, 148, x + 44, 184, GEEL if u > .7 else (150, 130, 110), 4)
    vlak(v, 204, 224, 256, 286, GROEN, 4)
    if str(w).strip():
        vlak(v, 168, 134, 292, 190, PAPIER, 4)
        schrift(v, w, 230, 162, 44, ROOD_, 112)


def _ski(v, w, u, l):
    for k in (-1, 1):
        a = k * (.10 + .30 * u)
        d = lambda x, y: (230 + math.cos(a) * x - math.sin(a) * (y - 170), 170 + math.sin(a) * x + math.cos(a) * (y - 170))
        q = [(-17, 304), (-15, 150), (-19, 62), (-12, 36), (0, 24), (12, 36), (19, 62), (15, 150), (17, 304)]
        vorm(v, [d(*p) for p in q], (212, 206, 198) if k < 0 else ROOD, 5)
        streep(v, [d(0, 70), d(0, 146)], (255, 255, 255) if k > 0 else (150, 140, 130), 5)
        vorm(v, [d(-15, 176), d(15, 176), d(15, 222), d(-15, 222)], T.INKT, 0)
    if w:
        vlak(v, 156, 146, 304, 214, PAPIER, 5)
        schrift(v, w, 230, 178, 58, ROOD_, 132)


def _racket(v, w, u, l):
    a = math.radians(-32 + 22 * u)
    d = lambda x, y: (196 + math.cos(a) * x - math.sin(a) * y, 206 + math.sin(a) * x + math.cos(a) * y)
    o = [d(70 * math.cos(i * math.pi / 20), -84 + 86 * math.sin(i * math.pi / 20)) for i in range(41)]
    cv2.fillPoly(v, [_p(*o)], SNEEUW, cv2.LINE_AA)
    for i in range(-3, 4):
        x, y = 70 * math.sqrt(1 - (i / 4) ** 2), 86 * math.sqrt(1 - (i / 4) ** 2)
        streep(v, [d(-x, -84 + 21.5 * i), d(x, -84 + 21.5 * i)], (176, 170, 164), 3)
        streep(v, [d(17.5 * i, -84 - y), d(17.5 * i, -84 + y)], (176, 170, 164), 3)
    streep(v, o, T.INKT, 20)
    streep(v, o, (206, 200, 194), 11)
    streep(v, [d(-26, -2), d(0, 34), d(26, -2)], T.INKT, 14)
    streep(v, [d(-26, -2), d(0, 34), d(26, -2)], (206, 200, 194), 6)
    streep(v, [d(0, 32), d(0, 104)], T.INKT, 30)
    streep(v, [d(0, 34), d(0, 102)], ROOD, 20)
    x, y = 300 + 78 * u, 150 - 80 * math.sin(u * 2.2)
    rond(v, x, y, 27, (70, 236, 214), 5)
    streep(v, [(x - 20, y - 12), (x - 4, y - 2), (x - 6, y + 20)], (255, 255, 255), 4)


def _schans(v, w, u, l):
    vlak(v, 20, 24, 440, 200, LUCHT, 0)
    vorm(v, [(20, 306), (20, 200), (110, 250), (230, 268), (440, 290), (440, 306)], SNEEUW)
    vorm(v, [(20, 62), (44, 62), (96, 150), (150, 178), (182, 178), (182, 190), (146, 192), (84, 170), (20, 96)], ROOD, 5)
    for x, y in ((52, 128), (112, 184), (160, 192)):
        streep(v, [(x, y), (x, y + 62)], T.INKT, 7)
    x, y = 170 + 170 * u, 150 - 74 * math.sin(.35 + 1.9 * u)
    a = -.32 + .5 * u
    d = lambda p, q: (x + 1.2 * (math.cos(a) * p - math.sin(a) * q), y + 1.2 * (math.sin(a) * p + math.cos(a) * q))
    streep(v, [d(-46, 14), d(46, 4), d(56, -4)], GEEL, 8)
    streep(v, [d(-46, 14), d(46, 4)], T.INKT, 3)
    streep(v, [d(-8, 6), d(14, -20)], T.INKT, 12)
    streep(v, [d(12, -18), d(44, -38)], BLAUW, 18)
    streep(v, [d(34, -36), d(10, -26)], BLAUW, 8)            # armen strak langs het lijf
    rond(v, *d(57, -47), 13, ROOD, 4)


def _nacht(v, w, u, l):
    vlak(v, 20, 24, 440, 306, NACHT, 0)
    for i, (x, y) in enumerate(((60, 60), (130, 44), (212, 84), (300, 46), (404, 118), (90, 120))):
        rond(v, x, y, 4 + 2.6 * math.sin(F + 2 * i) * bool(F), (255, 255, 255), 0)
    rond(v, 368, 76, 32, GEEL, 0)
    rond(v, 354, 68, 27, NACHT, 0)
    aan = u > .35
    vorm(v, [(20, 306), (20, 250), (150, 196), (300, 158), (440, 190), (440, 306)], (250, 246, 236) if aan else (186, 150, 120))
    if aan:
        vorm(v, [(150, 306), (236, 180), (300, 160), (352, 172), (330, 306)], (206, 246, 255), 0)
    for x, y in ((112, 214), (398, 182)):
        streep(v, [(x, y), (x, y - 92)], T.INKT, 9)
        vlak(v, x - 24, y - 112, x + 24, y - 88, (160, 240, 255) if aan else (120, 110, 104), 4)
    for x, y in ((56, 244), (424, 206)):
        vorm(v, [(x - 26, y), (x, y - 62), (x + 26, y)], (70, 74, 40), 4)
    k = .2 + .7 * u
    x, y = 300 - 74 * k, 176 + 110 * k
    streep(v, [(x - 26, y + 12), (x + 26, y + 2)], ROOD, 7)
    streep(v, [(x, y + 4), (x - 4, y - 18)], BLAUW, 15)
    rond(v, x - 4, y - 32, 10, ROOD, 3)


def _slee(v, w, u, l):
    vorm(v, [(20, 306), (20, 172), (440, 268), (440, 306)], SNEEUW)
    dx, dy = -60 + 80 * u, (-60 + 80 * u) * .2286 - 5 * abs(math.sin(2 * F))
    d = lambda x, y: (230 + dx + .974 * x - .223 * y, 214 + dy + .223 * x + .974 * y)
    streep(v, [d(-104, -4), d(84, -4), d(112, -22), d(108, -48)], T.INKT, 16)
    streep(v, [d(-104, -4), d(84, -4), d(112, -22), d(108, -48)], HOUT, 7)
    for x in (-70, 0, 62):
        streep(v, [d(x, -8), d(x, -44)], T.INKT, 13)
        streep(v, [d(x, -8), d(x, -44)], HOUT, 5)
    vorm(v, [d(-108, -62), d(94, -62), d(94, -44), d(-108, -44)], ROOD, 5)
    streep(v, [d(-20, -70), d(34, -72), d(74, -56)], T.INKT, 22)
    streep(v, [d(-22, -76), d(-30, -128)], BLAUW, 44)
    streep(v, [d(-26, -112), d(16, -92), d(56, -98)], BLAUW, 15)
    streep(v, [d(56, -98), d(106, -48)], (70, 90, 110), 4)
    rond(v, *d(-28, -168), 24, HUID, 4)
    vorm(v, [d(-54, -174), d(-50, -196), d(-28, -206), d(-6, -196), d(-2, -174)], GROEN, 4)
    streep(v, golf(230 + dx - 150, 230 + dx - 112, 190 + dy, 6, 1.5, -F), LUCHT, 10)
    if F:                                                 # opstuivende sneeuw achter de slee
        for i in range(6):
            k = (i / 6 + F / math.pi) % 1
            rond(v, 118 + dx - 74 * k, 186 - 60 * math.sin(math.pi * k) * (.5 + .1 * i), 11 * (1 - k) + 2, SNEEUW, 2)


def _beker(v, w, u, l):
    for k in (-1, 1):
        q = [(230 + k * (76 + 42 * math.sin(t)), 104 - 40 * math.cos(t)) for t in [i * math.pi / 12 for i in range(13)]]
        streep(v, q, T.INKT, 21)
        streep(v, q, (60, 190, 240), 11)
    vorm(v, [(142, 46), (318, 46), (308, 122), (276, 172), (244, 194), (216, 194), (184, 172), (152, 122)], (60, 200, 250), 6)
    vlak(v, 216, 194, 244, 246, (50, 170, 226))
    vlak(v, 176, 246, 284, 266, (60, 200, 250))
    vlak(v, 156, 266, 304, 302, HOUTD)
    streep(v, [(170, 64), (178, 116), (196, 148)], (190, 244, 255), 10)
    if w:
        schrift(v, w, 236, 112, 78, INKT_, 110)
    for i, (x, y) in enumerate(((78, 60), (386, 56), (356, 216), (92, 210))):
        if u * 5 > i + 1:
            k = 15 + 6 * math.sin(F + 1.6 * i) * bool(F)
            streep(v, [(x - k, y), (x + k, y)], ROOD, 6)
            streep(v, [(x, y - k), (x, y + k)], ROOD, 6)


def _mensen(v, w, u, l):
    vorm(v, golf(20, 440, 280, 4, 2) + [(440, 306), (20, 306)], SNEEUW)
    for i, (x, kl, hoed) in enumerate(((78, BLAUW, ROOD), (154, GROEN, GEEL), (230, ROOD, BLAUW), (306, (60, 150, 240), GROEN), (382, (150, 80, 130), ROOD))):
        k = min(1., max(0., u * 6 - i))
        if not k:
            continue
        y = 284 - 24 * math.sin(k * math.pi) - (13 * max(0., math.sin(2 * F - .9 * i)) if F else 0)
        vorm(v, [(x - 30, y), (x - 26, y - 66), (x - 12, y - 80), (x + 12, y - 80), (x + 26, y - 66), (x + 30, y)], kl)
        rond(v, x, y - 100, 23, HUID, 4)
        vorm(v, [(x - 24, y - 104), (x - 20, y - 124), (x, y - 134), (x + 20, y - 124), (x + 24, y - 104)], hoed, 4)
        rond(v, x - 8, y - 97, 2.6, T.INKT, 0)
        rond(v, x + 8, y - 97, 2.6, T.INKT, 0)
    if w:
        schrift(v, w, 230, 78, 96, ROOD_, 380)


def _lift(v, w, u, l):
    vlak(v, 20, 24, 440, 250, LUCHT, 0)
    vorm(v, [(20, 250), (130, 150), (210, 214), (330, 120), (440, 226), (440, 306), (20, 306)], SNEEUW)
    streep(v, [(20, 92), (440, 40)], T.INKT, 7)
    streep(v, [(392, 46), (392, 262)], T.INKT, 20)
    streep(v, [(392, 48), (392, 258)], (176, 170, 164), 11)
    x = 130 + 90 * u
    y = 92 - (x - 20) * 52 / 420
    zw = lambda q: draai(q, x, y, math.radians(3.6 * math.sin(F)))              # het stoeltje schommelt aan de kabel
    streep(v, zw([(x, y), (x, y + 60), (x - 74, y + 66), (x - 74, y + 128)]), T.INKT, 8)
    vorm(v, zw([(x - 84, y + 82), (x + 78, y + 82), (x + 78, y + 136), (x - 84, y + 136)]), ROOD, 5)
    for i, kl in enumerate((BLAUW, GROEN, (60, 150, 240))):
        a = x - 50 + i * 48
        streep(v, zw([(a, y + 126), (a, y + 92)]), kl, 30)
        rond(v, *zw([(a, y + 68)])[0], 14, HUID, 3)
        streep(v, zw([(a - 13, y + 60), (a + 13, y + 60)]), ROOD if i != 1 else GEEL, 9)
        streep(v, zw([(a + 2, y + 138), (a + 10, y + 172)]), T.INKT, 11)
        streep(v, zw([(a - 14, y + 180), (a + 34, y + 172)]), GEEL, 6)
    vorm(v, zw([(x - 90, y + 132), (x + 84, y + 132), (x + 84, y + 146), (x - 90, y + 146)]), HOUTD, 4)


def _sauna(v, w, u, l):
    vlak(v, 40, 30, 420, 300, HOUT, 6)
    for y in range(66, 300, 36):
        streep(v, [(44, y), (416, y)], HOUTD, 3)
    vlak(v, 66, 212, 270, 234, (130, 180, 226), 5)
    vlak(v, 66, 234, 270, 294, HOUTD, 5)
    streep(v, [(150, 204), (150, 150)], SNEEUW, 50)
    rond(v, 150, 112, 27, HUID, 4)
    vorm(v, [(122, 104), (128, 78), (150, 68), (172, 78), (178, 104)], GROEN, 4)
    streep(v, [(139, 114), (146, 116)], T.INKT, 4)
    streep(v, [(155, 116), (162, 114)], T.INKT, 4)
    vlak(v, 306, 206, 396, 296, (96, 88, 84), 5)
    for x, y in ((322, 202), (350, 196), (378, 202), (338, 184), (364, 182)):
        rond(v, x, y, 16, (140, 132, 128), 4)
    for i, x in enumerate((322, 350, 378)):
        q = [(x + 10 * math.sin(j / 3 + 5 * u + i - F), 166 - j * 7 * (.3 + .7 * u)) for j in range(15)]
        streep(v, q, (244, 246, 250), 12)


def _pizza(v, w, u, l):
    """Pizza op een houten plank; één punt schuift eruit en trekt kaasdraden."""
    vorm(v, [(330, 246), (356, 222), (438, 282), (418, 306)], HOUTD, 5)
    rond(v, 214, 176, 150, HOUT, 6)
    cx, cy, a0, a1 = 206, 174, .02, .80
    schuif = 44 * u
    dx, dy = schuif * math.cos((a0 + a1) / 2), schuif * math.sin((a0 + a1) / 2)
    op = lambda r, a, x=0., y=0.: (cx + x + r * math.cos(a), cy + y + r * math.sin(a))
    boog = lambda r, van, tot, x=0., y=0.: [op(r, van + (tot - van) * i / 40, x, y) for i in range(41)]
    KORST, KAAS, SAUS = (92, 158, 214), (128, 216, 250), (52, 62, 196)
    BELEG = [(66, 1.35), (88, 2.15), (52, 2.95), (92, 3.55), (60, 4.35), (90, 5.05), (72, 5.85)]

    def stuk(van, tot, x=0., y=0.):
        for r, kleur, lijn in ((126, KORST, 5), (106, SAUS, 0), (99, KAAS, 0)):
            vorm(v, [(cx + x, cy + y)] + boog(r, van, tot, x, y), kleur, lijn)
    stuk(a1, a0 + 2 * math.pi)
    for r, a in BELEG:
        rond(v, *op(r, a), 15, (58, 66, 188), 3)
    for r, a in ((30, 2.3), (84, 2.85), (40, 5.3), (82, 4.35), (76, 1.75)):
        x, y = op(r, a)
        vorm(v, [(x - 13, y), (x, y - 7), (x + 13, y), (x, y + 7)], GROEN, 2)
    for f, d in ((.45, 6), (.75, 5)):                      # kaasdraden tussen de punt en de rest
        for a in (a0, a1):
            streep(v, [op(99 * f, a), op(99 * f, a, dx, dy)], KAAS, d)
    stuk(a0, a1, dx, dy)
    rond(v, *op(70, (a0 + a1) / 2, dx, dy), 15, (58, 66, 188), 3)
    for i, x in enumerate((150, 206, 262)):
        q = [(x + 8 * math.sin(j / 3 + 5 * u + i - F), 60 - j * 4 * (.3 + .7 * u)) for j in range(12)]
        streep(v, q, (244, 246, 250), 10)


def _vuurwerk(v, w, u, l):
    vlak(v, 22, 22, 438, 306, NACHT, 5)
    vorm(v, [(22, 306), (22, 256), (96, 206), (150, 240), (232, 170), (318, 246), (366, 214), (438, 262), (438, 306)], (206, 164, 128), 5)
    vorm(v, [(196, 201), (232, 170), (274, 207), (250, 214), (232, 200), (214, 216)], SNEEUW, 3)
    for i, (x, y, r, k1, k2) in enumerate(((132, 112, 74, (70, 196, 255), (60, 60, 236)), (322, 96, 60, (84, 214, 112), (120, 236, 255)), (238, 78, 34, (190, 110, 250), SNEEUW))):
        g = min(1., max(0., u * 1.5 - .25 * i))
        k = (F / (2 * math.pi) + .33 * i) % 1                # na elkaar opnieuw open
        g = g if not F else 1 - (1 - min(1., k * 2.2)) ** 3
        for n in range(16):
            a = 2 * math.pi * n / 16
            c, s = math.cos(a), math.sin(a)
            streep(v, [(x + c * r * .42 * g, y + s * r * .42 * g), (x + c * r * g, y + s * r * g)], k1 if n % 2 else k2, 6)
            rond(v, x + c * r * g, y + s * r * g, 4, SNEEUW, 0)
    if w:
        schrift(v, w, 230, 268, 62, (255, 250, 236), 300, 5)


def kaartje(l, u, na=0.):
    """Het hele kaartje (b, g, r, dekking); u loopt van 0 naar 1 terwijl het prentje tot leven komt.
    na = seconden sinds het klaar is: dan blijft het zachtjes bewegen (damp, schommelen, sneeuw)."""
    soort, w, bij = l['prent'], l.get('waarde', ''), l.get('bij', '')
    if soort not in SOORTEN:
        raise SystemExit(f"Onbekende prent '{soort}'. Kies uit: {', '.join(SOORTEN)}")
    u = round(min(1., max(0., u)) * 12) / 12

    stap = 1 + int(na * 12 + 1e-6) % STAPPEN if na > 0 and u >= 1 and soort in LEVEND else 0        # 1 tot 24; 0 = stil

    def maak():
        global F
        F = 2 * math.pi * stap / STAPPEN
        v = np.full((HO * S, B * S, 3), PAPIER, np.uint8)
        globals()['_' + soort](v, w, 1 - (1 - u) ** 2, l)
        F = 0.
        if bij:
            schrift(v, bij, B / 2, 348, 44, INKT_, B - 44)
        cv2.rectangle(v, (0, 0), (B * S - 1, HO * S - 1), T.INKT, 14 * S)
        v = cv2.resize(v, (B, HO), interpolation=cv2.INTER_AREA)
        k = np.zeros((HO + 9, B + 9, 4), np.uint8)
        k[9:, 9:] = (0, 0, 0, 90)
        k[:HO, :B, :3], k[:HO, :B, 3] = v, 255
        return k
    return T.onthoud(('prent', soort, str(w), bij, l.get('kleur'), l.get('naam'), u, stap), maak)
