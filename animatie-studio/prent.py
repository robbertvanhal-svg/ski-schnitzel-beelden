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
klok          "14 uur"                klok die dat uur aanwijst, met het uur ernaast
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
gondel        niets                   gondel aan de kabel, met skiërs erin
sauna         niets                   houten sauna met damp
pizza         niets                   pizza op een houten plank, dampend
vuurwerk      "0:00" of niets         vuurwerk boven een besneeuwde berg, het tijdstip eronder
muziek        niets                   accordeon die op en neer gaat, met noten: concert, live muziek, après-ski
markt         niets                   kraampje met lichtjes
kamer         niets                   opgemaakt bed onder een raam met bergen
pan           niets                   dampende pan kaiserschmarrn met poedersuiker
burger        niets                   hamburger met een vlaggetje
skipas        "79 euro" of niets      skipas aan een koord
skibus        niets                   bus met ski's achterop
drones        "23:55" of niets        droneshow: lichtjes vormen een ster boven de bergen
fakkels       "17:00" of niets        fakkeltocht: skiërs met fakkels komen in een slinger de berg af
noodset       niets                   lawinepieper, schep en sonde: de vaste uitrusting naast de piste
stolp         niets                   zilveren stolp die omhooggaat van een bord met schnitzel: goed restaurant, menu, chef-kok
ontbijt       niets                   koffie, kaisersemmel en een eitje bij zonsopkomst
helm          niets                   skihelm met bril
mok           "glühwein"              dampende glazen mok; ook "jagertee", "chocolade", "koffie"
thermometer   "-10°"                  thermometer met het getal ernaast
hoogte        "3.040 - 2.670"         berg met de start bovenaan en de finish beneden, in meters

Een kaartje `lift` in een zin over een gondel of cabinelift wordt vanzelf `gondel`, ook `ding` gondel (maak.py, "regie": "auto").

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
           'telefoon', 'klok', 'kalender', 'huis', 'ski', 'racket', 'schans', 'nacht', 'slee', 'beker', 'mensen', 'lift', 'sauna', 'pizza', 'vuurwerk',
           'muziek', 'markt', 'kamer', 'pan', 'burger', 'skipas', 'skibus', 'drones', 'fakkels', 'noodset', 'gondel', 'stolp', 'ontbijt', 'helm', 'mok', 'thermometer', 'hoogte')
STAPPEN = 24                                              # tekeningen in een rondje leven, 12 per seconde: een rondje duurt 2 tellen
LEVEND = ('lawine', 'status', 'getal', 'bad', 'ding', 'telefoon', 'huis', 'nacht', 'slee', 'beker', 'mensen', 'lift', 'sauna', 'pizza', 'vuurwerk',
          'muziek', 'markt', 'kamer', 'pan', 'burger', 'skibus', 'drones', 'fakkels', 'noodset', 'gondel', 'stolp', 'ontbijt', 'helm', 'mok')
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


def _hoogte(v, w, u, l):
    """Van de start boven naar de finish beneden; het rode spoor loopt langzaam naar het dal."""
    top, dal = (q.strip() for q in re.split(r'\s+(?:-|–|tot)\s+', str(w))[:2])
    K = [(62, 96), (104, 104), (140, 138), (168, 188), (206, 232), (262, 258), (330, 272), (412, 280)]
    vorm(v, [(20, 306), (20, 128)] + K + [(440, 282), (440, 306)], SNEEUW, 6)
    vorm(v, [(20, 306), (20, 200), (64, 232), (110, 218), (150, 252), (214, 276), (250, 306)], (240, 214, 190), 0)
    L = np.cumsum([0] + [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(K, K[1:])])
    bij_ = lambda s: (float(np.interp(s, L, [k[0] for k in K])), float(np.interp(s, L, [k[1] for k in K])) - 9)
    ver = L[-1] * u
    streep(v, [bij_(s) for s in np.linspace(0, ver, 24)] if u > .02 else [bij_(0), bij_(1)], ROOD, 9)
    for (x, y), kl in ((K[0], GROEN), (K[-1], ROOD)):                # vlaggetjes bij start en finish
        streep(v, [(x, y), (x, y - 62)], T.INKT, 6)
        vorm(v, [(x, y - 62), (x + (34 if kl is GROEN else -34), y - 50), (x, y - 38)], kl, 4)
    rond(v, *bij_(ver), 11, BLAUW, 4)
    schrift(v, top + ' m', 222, 62, 64, INKT_, 210)
    schrift(v, dal + ' m', 318, 176, 64, ROOD_, 210)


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


def _uur(v, w, u, t):
    """Eén tijdstip: de wijzers lopen er het laatste stuk naartoe, het uur staat ernaast."""
    x0, y0, r = 138, 168, 112
    rond(v, x0, y0, r, HOUTD, 7)
    rond(v, x0, y0, r - 18, SNEEUW, 4)
    for i in range(12):
        c, s = math.cos(i * math.pi / 6), math.sin(i * math.pi / 6)
        streep(v, [(x0 + (r - (38 if i % 3 == 0 else 32)) * c, y0 + (r - (38 if i % 3 == 0 else 32)) * s), (x0 + (r - 25) * c, y0 + (r - 25) * s)], T.INKT, 7 if i % 3 == 0 else 4)
    nu_ = t - 1.5 * (1 - u)
    m, h = math.radians(nu_ % 1 * 360 - 90), math.radians(nu_ % 12 * 30 - 90)
    streep(v, [(x0, y0), (x0 + 70 * math.cos(m), y0 + 70 * math.sin(m))], T.INKT, 8)
    streep(v, [(x0, y0), (x0 + 48 * math.cos(h), y0 + 48 * math.sin(h))], ROOD, 13)
    rond(v, x0, y0, 9, T.INKT, 0)
    g = re.search(r'\d{1,2}(?:[.:]\d\d)?', str(w))[0]
    schrift(v, g, 346, 148, 92, ROOD_, 172)
    schrift(v, 'uur', 346, 222, 50, INKT_, 160)


def _klok(v, w, u, l):
    t = [int(q[0]) + int(q[1] or 0) / 60 for q in re.findall(r'(\d{1,2})(?:[.:](\d\d))?', str(w))]
    if len(t) == 1 and 0 <= t[0] <= 24:
        return _uur(v, w, u, t[0])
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
    jaar = not str(w).strip() and re.fullmatch(r'([^\W\d]+) (\d{4})', str(l.get('bij', '')).strip())      # alleen "sinds 1917" eronder: dan staat dat ook op het blaadje
    if jaar:
        w = f'{jaar[2]} {jaar[1]}'
    w = re.sub(r'\s*(?:[-–—]|t/m|tot)\s*', '–', str(w).strip())
    twee = re.fullmatch(r'(\d+ [^\W\d]+)\.?–(\d+ [^\W\d]+)\.?', w)
    dag, _, maand = w.partition(' ')
    vlak(v, 128, 66, 344, 304, (206, 214, 222))
    vlak(v, 118, 54, 334, 294, SNEEUW, 6)
    vlak(v, 118, 54, 334, 116, ROOD, 6)
    if re.fullmatch(r'\d{4}', dag):
        schrift(v, dag, 226, 206, 92, ROOD_, 192)                # een jaartal
    elif twee:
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


def _gondel(v, w, u, l):
    vlak(v, 20, 24, 440, 306, LUCHT, 0)
    vorm(v, [(20, 306), (20, 236), (110, 150), (186, 214), (300, 108), (440, 226), (440, 306)], SNEEUW)
    streep(v, [(20, 86), (440, 34)], T.INKT, 7)
    x = 176 + 60 * u
    y = 86 - (x - 20) * 52 / 420
    zw = lambda q: draai(q, x, y, math.radians(3.2 * math.sin(F)))              # de cabine schommelt aan de kabel
    streep(v, zw([(x - 20, y - 1), (x + 20, y - 5)]), T.INKT, 17)
    streep(v, zw([(x, y), (x, y + 52)]), T.INKT, 13)
    kap = [(x + 84 * math.cos(a / 10), y + 84 - 40 * math.sin(a / 10)) for a in range(0, 32)]
    vorm(v, zw(kap + [(x - 88, y + 100), (x - 88, y + 186), (x - 70, y + 206), (x + 70, y + 206), (x + 88, y + 186), (x + 88, y + 100)]), ROOD)
    for a, b in ((-74, -8), (8, 74)):
        vorm(v, zw([(x + a, y + 88), (x + b, y + 88), (x + b, y + 146), (x + a, y + 146)]), (240, 226, 200), 5)
        m = x + (a + b) / 2                                                     # in elk raam zit iemand
        kl, muts = ((GROEN, GEEL) if a < 0 else (BLAUW, (60, 150, 240)))
        vorm(v, zw([(m - 20, y + 143), (m - 14, y + 128), (m + 14, y + 128), (m + 20, y + 143)]), kl, 3)
        rond(v, *zw([(m, y + 116)])[0], 13, HUID, 3)
        streep(v, zw([(m - 12, y + 108), (m + 12, y + 108)]), muts, 9)
    streep(v, zw([(x - 86, y + 166), (x + 86, y + 166)]), SNEEUW, 9)
    streep(v, zw([(x, y + 88), (x, y + 204)]), T.INKT, 5)
    for a in (-60, -44, 44, 60):                                                # ski's in de houder buiten op de deur
        streep(v, zw([(x + a, y + 214), (x + a, y + 156)]), T.INKT, 12)
        streep(v, zw([(x + a, y + 214), (x + a, y + 156)]), GEEL if a < 0 else (230, 180, 90), 6)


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


def damp(v, X, y, u, lang=13):
    for i, x in enumerate(X):
        streep(v, [(x + 8 * math.sin(j / 3 + 5 * u + i - F), y - j * 5 * (.3 + .7 * u)) for j in range(lang)], T.INKT, 13)
        streep(v, [(x + 8 * math.sin(j / 3 + 5 * u + i - F), y - j * 5 * (.3 + .7 * u)) for j in range(lang)], SNEEUW, 8)


def noot(v, x, y, kleur, dubbel=False, z=1.):
    streep(v, [(x + 11 * z, y), (x + 11 * z, y - 46 * z)], kleur, 6 * z)
    rond(v, x, y, 12 * z, kleur, 0)
    if dubbel:
        streep(v, [(x + 47 * z, y - 6 * z), (x + 47 * z, y - 52 * z)], kleur, 6 * z)
        rond(v, x + 36 * z, y - 6 * z, 12 * z, kleur, 0)
        streep(v, [(x + 11 * z, y - 44 * z), (x + 47 * z, y - 50 * z)], kleur, 11 * z)
    else:
        streep(v, [(x + 11 * z, y - 46 * z), (x + 26 * z, y - 30 * z)], kleur, 7 * z)


def _muziek(v, w, u, l):
    b = 54 + 46 * u - 26 * math.sin(F)                     # half de breedte van de balg
    n = 7
    boven = [(230 - b + 2 * b * i / (2 * n), 152 - (12 if i % 2 else 0)) for i in range(2 * n + 1)]
    onder = [(x, 290 + (10 if i % 2 else 0)) for i, (x, _) in enumerate(boven)]
    vorm(v, boven + onder[::-1], ROOD, 5)
    for i in range(1, 2 * n):
        streep(v, [boven[i], onder[i]], T.INKT if i % 2 else (110, 110, 226), 4)
    vlak(v, 230 - b - 74, 144, 230 - b, 300, GROEN, 6)
    vlak(v, 230 + b, 144, 230 + b + 74, 300, GROEN, 6)
    for i in range(6):
        vlak(v, 230 + b + 40, 154 + i * 23, 230 + b + 70, 154 + i * 23 + 21, SNEEUW, 3)
        for k in (0, 1):
            rond(v, 230 - b - 52 + 26 * k, 166 + i * 22, 7, GEEL, 2)
    for i, (x, d) in enumerate(((96, True), (214, False), (318, True))):
        noot(v, x, 100 + 12 * math.sin(F + 2.1 * i) + 30 * (1 - u), (ROOD, BLAUW, GROEN)[i], d)


def _markt(v, w, u, l):
    vorm(v, [(20, 306), (20, 290), (230, 284), (440, 290), (440, 306)], SNEEUW)
    vlak(v, 82, 120, 378, 296, HOUTD)
    vlak(v, 100, 132, 360, 226, (120, 190, 240), 4)
    vlak(v, 66, 222, 394, 246, HOUT)
    vlak(v, 82, 246, 378, 296, HOUT)
    for x in range(122, 378, 40):
        streep(v, [(x, 250), (x, 292)], HOUTD, 3)
    for i, x in enumerate((126, 168, 292, 334)):           # peperkoekharten en kaarsen
        if i % 3:
            vlak(v, x - 9, 188, x + 9, 220, SNEEUW, 3)
            vorm(v, [(x - 6, 184), (x + 2 * math.sin(2 * F + i), 164 - 3 * math.sin(3 * F + i)), (x + 6, 184)], GEEL, 3)
        else:
            q = [(x + 1.35 * 16 * math.sin(a) ** 3, 196 - 1.35 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in [2 * math.pi * j / 24 for j in range(24)]]
            vorm(v, q, (52, 92, 150), 4)
    vorm(v, [(206, 220), (210, 178), (250, 178), (254, 220)], ROOD, 4)          # ketel glühwein
    damp(v, (222, 238), 168, u, 8)
    for i in range(8):                                     # luifel met rode en witte banen
        x0, x1 = 60 + i * 42.5, 60 + (i + 1) * 42.5
        b = lambda x: 96 + (x - 60) * 268 / 340
        vorm(v, [(b(x0), 50), (b(x1), 50), (x1, 116), ((x0 + x1) / 2, 134), (x0, 116)], ROOD if i % 2 else SNEEUW, 4)
    vorm(v, [(92, 52), (96, 36), (230, 28), (364, 36), (368, 52)], SNEEUW)
    for i in range(9):
        aan = (i + int(F / (math.pi / 2))) % 2 == 0 or not F
        rond(v, 72 + i * 39.5, 142 + 5 * (i % 2), 7, (120, 240, 255) if aan else (70, 150, 210), 3)


def _kamer(v, w, u, l):
    vlak(v, 22, 22, 438, 306, (150, 196, 228), 5)
    vlak(v, 22, 270, 438, 306, HOUT, 5)
    vlak(v, 148, 40, 312, 146, NACHT if u > .5 else LUCHT, 6)
    vorm(v, [(151, 143), (151, 122), (190, 86), (222, 116), (262, 74), (309, 124), (309, 143)], SNEEUW, 4)
    for i, (x, y) in enumerate(((172, 62), (214, 74), (238, 56), (296, 66))):
        if u > .5:
            rond(v, x, y, 3.4 + 1.8 * math.sin(F + 2 * i), (255, 255, 255), 0)
    streep(v, [(230, 40), (230, 146)], T.INKT, 5)
    for k in (-1, 1):                                      # geruite gordijnen
        vorm(v, [(230 + k * 92, 34), (230 + k * 52, 34), (230 + k * 66, 100), (230 + k * 92, 152)], ROOD, 4)
    vlak(v, 78, 152, 382, 232, HOUTD, 6)
    for x in (152, 308):
        vorm(v, [(x - 58, 186), (x - 50, 172), (x + 50, 172), (x + 58, 186), (x + 54, 224), (x - 54, 224)], SNEEUW, 5)
    y = 2.5 * math.sin(F)
    vorm(v, [(62, 292), (62, 226), (110, 208 - y), (230, 216), (350, 208 - y), (398, 226), (398, 292)], ROOD, 6)
    vorm(v, [(62, 240), (62, 224), (110, 208 - y), (230, 216), (350, 208 - y), (398, 224), (398, 240), (230, 236)], SNEEUW, 5)
    for x in range(100, 390, 44):
        streep(v, [(x, 246), (x, 288)], (110, 110, 226), 5)
    streep(v, [(66, 266), (394, 266)], (110, 110, 226), 5)
    for x in (76, 384):
        vlak(v, x - 10, 292, x + 10, 306, HOUTD, 4)


def _pan(v, w, u, l):
    vlak(v, 352, 206, 442, 228, (70, 62, 58), 5)
    e = lambda rx, ry, cy: [(206 + rx * math.cos(a), cy + ry * math.sin(a)) for a in [2 * math.pi * i / 48 for i in range(48)]]
    vorm(v, e(172, 78, 226), (62, 54, 50), 6)
    vorm(v, e(172, 78, 212), (96, 86, 80), 6)
    vorm(v, e(150, 62, 212), (72, 64, 60), 4)
    for i, (x, y, a, z) in enumerate(((112, 204, .3, 1.), (160, 180, -.4, 1.), (222, 176, .2, 1.05), (286, 192, .6, 1.), (142, 232, -.2, 1.1), (204, 216, .5, 1.15), (264, 232, -.35, 1.1), (312, 220, .1, .9), (210, 250, 0., .95))):
        q = draai([(x - 30 * z, y - 14 * z), (x + 26 * z, y - 18 * z), (x + 32 * z, y + 12 * z), (x - 24 * z, y + 17 * z)], x, y, a)
        vorm(v, q, (110, 206, 250) if i % 2 else (84, 178, 238), 4)
        streep(v, draai([(x - 14 * z, y - 4), (x + 14 * z, y - 5)], x, y, a), SNEEUW, 9)          # poedersuiker
    for x, y in ((186, 200), (246, 206), (170, 246), (296, 208), (236, 252)):
        rond(v, x, y, 6, (52, 48, 112), 2)
    damp(v, (142, 206, 270), 132, u, 15)


def _burger(v, w, u, l):
    d = 4 * (1 - u) + 1.4 * max(0., math.sin(F))              # de lagen veren even op
    BROOD = (96, 168, 228)
    vorm(v, [(96, 254), (364, 254), (352, 292), (326, 302), (134, 302), (108, 292)], BROOD, 6)
    vorm(v, [(88, 226 - d), (372, 226 - d), (378, 242 - d), (368, 258 - d), (92, 258 - d), (82, 242 - d)], (44, 62, 104), 5)
    vorm(v, [(84, 212 - 2 * d), (376, 212 - 2 * d), (376, 226 - 2 * d), (330, 226 - 2 * d), (300, 250 - 2 * d), (268, 226 - 2 * d), (176, 226 - 2 * d), (150, 244 - 2 * d), (122, 226 - 2 * d), (84, 226 - 2 * d)], (70, 200, 250), 4)
    vorm(v, [(98, 194 - 3 * d), (362, 194 - 3 * d), (362, 212 - 3 * d), (98, 212 - 3 * d)], (60, 66, 214), 4)
    sla = [(76 + 308 * i / 14, 184 - 4 * d + (12 if i % 2 else 0)) for i in range(15)]
    vorm(v, [(80, 172 - 4 * d)] + [(380, 172 - 4 * d)] + sla[::-1], (90, 190, 120), 4)
    y = -2 - 5 * d
    kap = [(230 + 146 * math.cos(a), 176 + y - 92 * math.sin(a)) for a in [math.pi * i / 24 for i in range(25)]]
    vorm(v, kap, BROOD, 6)
    for x, h in ((160, 120), (206, 100), (262, 104), (306, 126), (184, 144), (236, 134), (286, 150)):
        streep(v, [(x - 5, h + y), (x + 5, h + y - 3)], (206, 238, 250), 8)
    y += 14                                                # vlaggetje, blijft binnen het kaartje
    streep(v, [(230, 74 + y), (230, 26 + y)], T.INKT, 6)
    k = 5 * math.sin(F)
    vorm(v, [(230, 24 + y), (268, 28 + y + k), (304, 24 + y - k), (304, 40 + y - k), (268, 44 + y + k), (230, 40 + y)], ROOD, 4)
    vorm(v, [(230, 40 + y), (268, 44 + y + k), (304, 40 + y - k), (304, 56 + y - k), (268, 60 + y + k), (230, 56 + y)], SNEEUW, 4)


def _skipas(v, w, u, l):
    a = math.radians(9 * (1 - u) * math.cos(9 * u) - 4)
    d = lambda *q: draai(q, 230, 20, a)
    streep(v, d((150, 20), (222, 104)), ROOD, 11)
    streep(v, d((310, 20), (238, 104)), ROOD, 11)
    vorm(v, d((92, 106), (368, 106), (368, 290), (92, 290)), SNEEUW, 7)
    vorm(v, d((92, 106), (368, 106), (368, 170), (92, 170)), BLAUW, 6)
    schrift(v, 'SKIPAS', *d((230, 145))[0], 42, (255, 255, 255), 240)
    vorm(v, d((206, 92), (254, 92), (254, 116), (206, 116)), (190, 190, 190), 4)
    if str(w).strip():
        schrift(v, w, *d((230, 228))[0], 74, ROOD_, 250)
    else:
        vorm(v, d((108, 276), (108, 250), (166, 184), (206, 228), (262, 172), (352, 262), (352, 276)), (222, 196, 160), 5)
        vorm(v, d((243, 191), (262, 172), (284, 194), (270, 200), (260, 193)), SNEEUW, 3)


def _skibus(v, w, u, l):
    vorm(v, [(20, 306), (20, 276), (440, 276), (440, 306)], SNEEUW)
    dx, y = -90 * (1 - u), 2.5 * math.sin(4 * F)
    q = lambda x0, y0, x1, y1, kl, li=5: vlak(v, x0 + dx, y0 + y, x1 + dx, y1 + y, kl, li)
    for i, kl in enumerate((ROOD, GEEL)):
        streep(v, [(56 + dx + i * 18, 96 + y), (56 + dx + i * 18, 250 + y)], T.INKT, 13)
        streep(v, [(56 + dx + i * 18, 98 + y), (56 + dx + i * 18, 248 + y)], kl, 7)
    vorm(v, [(84 + dx, 92 + y), (376 + dx, 92 + y), (404 + dx, 172 + y), (408 + dx, 262 + y), (84 + dx, 262 + y)], GROEN, 6)
    q(84, 204, 407, 222, SNEEUW, 4)
    for i in range(3):
        x = 104 + i * 66
        q(x, 112, x + 54, 170, LUCHT, 5)
        rond(v, x + 27 + dx, 152 + y, 14, HUID, 3)
        streep(v, [(x + 13 + dx, 142 + y), (x + 41 + dx, 142 + y)], (ROOD, BLAUW, GEEL)[i], 11)
    vorm(v, [(312 + dx, 112 + y), (362 + dx, 112 + y), (384 + dx, 172 + y), (312 + dx, 172 + y)], LUCHT, 5)
    vlak(v, 84 + dx, 82 + y, 372 + dx, 94 + y, SNEEUW, 4)
    rond(v, 396 + dx, 236 + y, 9, GEEL, 4)
    for x in (146, 338):
        rond(v, x + dx, 266, 30, (64, 56, 52), 5)
        rond(v, x + dx, 266, 13, (200, 200, 200), 3)
        for k in range(3):
            b = 2 * math.pi * k / 3 + 2 * F + 6 * u
            streep(v, [(x + dx, 266), (x + dx + 11 * math.cos(b), 266 + 11 * math.sin(b))], T.INKT, 4)
    if F:
        for i in range(5):                                 # opstuivende sneeuw
            k = (i / 5 + F / math.pi) % 1
            rond(v, 66 - 48 * k, 282 - 26 * math.sin(math.pi * k), 9 * (1 - k) + 2, SNEEUW, 2)


def _drones(v, w, u, l):
    vlak(v, 22, 22, 438, 306, NACHT, 5)
    vorm(v, [(22, 306), (22, 266), (110, 222), (170, 252), (246, 206), (330, 258), (384, 232), (438, 266), (438, 306)], (206, 164, 128), 5)
    hoek = [(230 + (92 if i % 2 == 0 else 40) * math.sin(i * math.pi / 5 + .10 * math.sin(F)), 124 - (92 if i % 2 == 0 else 40) * math.cos(i * math.pi / 5 + .10 * math.sin(F))) for i in range(10)]
    n = 0
    for (x0, y0), (x1, y1) in zip(hoek, hoek[1:] + hoek[:1]):
        for k in (0, .33, .67):
            x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
            sx, sy = 40 + (n * 97) % 380, 236 - (n * 41) % 60                     # ze stijgen op en vliegen naar hun plek
            x, y = sx + (x - sx) * u, sy + (y - sy) * u
            kl = ((70, 210, 255), (230, 200, 90), (110, 110, 255))[n % 3]
            rond(v, x, y, 9 + 2 * math.sin(F + n), tuple(int(c * .55 + p * .45) for c, p in zip(kl, NACHT)), 0)
            rond(v, x, y, 5, kl, 0)
            n += 1
    if w:
        schrift(v, w, 230, 278, 54, (255, 250, 236), 300, 5)


def _fakkels(v, w, u, l):
    vlak(v, 22, 22, 438, 306, NACHT, 5)
    for x, y in ((70, 60), (140, 40), (300, 52), (392, 78), (356, 40), (96, 104)):
        rond(v, x, y, 2.6, SNEEUW, 0)
    vorm(v, [(22, 306), (22, 226), (120, 150), (182, 182), (262, 74), (340, 160), (380, 142), (438, 196), (438, 306)], (214, 176, 142), 5)
    vorm(v, [(226, 123), (262, 74), (302, 118), (280, 130), (262, 114), (246, 134)], SNEEUW, 3)
    baan = lambda k: (262 + (26 + 112 * k) * math.sin(1.1 + 1.95 * math.pi * k), 140 + 150 * k ** 1.25)      # een slinger die naar beneden breder wordt
    streep(v, [baan(i / 60) for i in range(61)], (236, 206, 178), 13)
    n = 9
    for i in range(n):
        k = (i + F / (2 * math.pi)) / n                      # elke skiër schuift op naar de plek van de volgende
        if k > u or k < .02:
            continue
        x, y = baan(k)
        z = .55 + .75 * k
        fl = 1 + .16 * math.sin(3 * F + 2.1 * i)
        for r, m in ((25, .20), (16, .42)):                  # gloed op de sneeuw
            laag = v.copy()
            rond(laag, x, y - 9 * z, r * z * fl, (70, 170, 255), 0)
            cv2.addWeighted(laag, m, v, 1 - m, 0, v)
        streep(v, [(x, y), (x, y - 15 * z)], T.INKT, 8 * z)
        rond(v, x, y - 20 * z, 5 * z, T.INKT, 0)
        streep(v, [(x - 11 * z, y + 2 * z), (x + 12 * z, y + 4 * z)], T.INKT, 3 * z)                 # de ski's
        streep(v, [(x, y - 11 * z), (x + 10 * z, y - 8 * z)], T.INKT, 4 * z)                         # de hand blijft laag, de fakkel staat rechtop
        streep(v, [(x + 10 * z, y - 5 * z), (x + 10 * z, y - 21 * z)], HOUTD, 3.4 * z)
        rond(v, x + 10 * z, y - 26 * z, 6.5 * z * fl, (40, 130, 250), 0)
        rond(v, x + 10 * z, y - 25 * z, 3.4 * z * fl, (140, 236, 255), 0)
    if w:
        schrift(v, w, 98, 268, 54, (255, 250, 236), 140, 5)


def _noodset(v, w, u, l):
    vlak(v, 20, 24, 440, 306, LUCHT, 0)
    vorm(v, [(20, 306), (20, 268), (120, 246), (250, 264), (360, 244), (440, 262), (440, 306)], SNEEUW, 4)
    op = lambda i: min(1., max(0., 2.2 * u - .55 * i))       # één voor één komen ze uit de sneeuw omhoog
    y = 150 * (1 - op(0))                                    # de pieper, met zijn draagband
    if op(0):
        streep(v, [(48, 100 + y), (62, 52 + y), (96, 40 + y), (130, 52 + y), (144, 100 + y)], T.INKT, 13)
        streep(v, [(48, 100 + y), (62, 52 + y), (96, 40 + y), (130, 52 + y), (144, 100 + y)], ROOD, 7)
        vorm(v, [(50, 92 + y), (142, 92 + y), (150, 102 + y), (150, 222 + y), (140, 234 + y), (52, 234 + y), (42, 222 + y), (42, 102 + y)], GEEL)
        vlak(v, 58, 110 + y, 134, 168 + y, (206, 226, 206), 4)
        streep(v, [(96, 156 + y), (96, 124 + y)], DONKER, 7)      # de pijl op het scherm
        vorm(v, [(82, 134 + y), (96, 116 + y), (110, 134 + y)], DONKER, 0)
        rond(v, 96, 202 + y, 14, ROOD, 4)
        g = .5 - .5 * math.cos(2 * F) if F else .5           # hij zendt: boogjes gaan aan en uit
        for r in (26, 40):
            kl = tuple(int(a * g + b * (1 - g)) for a, b in zip(ROOD, LUCHT))
            streep(v, [(148 + r * math.cos(a / 10), 118 + y + r * math.sin(a / 10)) for a in range(-7, 8)], kl, 6)
    y = 190 * (1 - op(1))                                    # de schep staat in de sneeuw
    if op(1):
        streep(v, [(268, 66 + y), (268, 190 + y)], T.INKT, 20)
        streep(v, [(268, 66 + y), (268, 190 + y)], (176, 170, 164), 11)
        streep(v, [(240, 58 + y), (296, 58 + y)], T.INKT, 24)
        streep(v, [(240, 58 + y), (296, 58 + y)], DONKER, 13)
        vorm(v, [(226, 172 + y), (310, 172 + y), (312, 242 + y), (290, 276 + y), (246, 276 + y), (224, 242 + y)], ROOD)
        streep(v, [(250, 188 + y), (250, 248 + y)], (30, 24, 130), 6)
        streep(v, [(286, 188 + y), (286, 248 + y)], (30, 24, 130), 6)
    y = 240 * (1 - op(2))                                    # de sonde, met streepjes om de diepte af te lezen
    if op(2):
        streep(v, [(382, 40 + y), (382, 282 + y)], T.INKT, 17)
        for i in range(6):
            streep(v, [(382, 46 + 40 * i + y), (382, 78 + 40 * i + y)], (60, 150, 240) if i % 2 else SNEEUW, 9)
        rond(v, 382, 38 + y, 9, ROOD, 4)
    vorm(v, [(22, 304), (22, 284), (90, 272), (200, 280), (300, 268), (438, 280), (438, 304)], SNEEUW, 0)      # sneeuw ervoor
    vlak(v, 4, 306, 456, 396, PAPIER, 0)                     # wat nog onder de sneeuw zit blijft onzichtbaar
    streep(v, [(20, 306), (440, 306)], T.INKT, 4)


def _damp(v, x, y, h, dik=9, kleur=(250, 250, 250), fase=0.):
    """Een sliert damp: smal aan beide kanten, hij kringelt omhoog."""
    for j in range(24):
        k = j / 23
        rond(v, x + 9 * math.sin(5 * k + fase - F), y - h * k, max(.8, dik * math.sin(math.pi * (.08 + .84 * k)) * .62), kleur, 0)


def _stolp(v, w, u, l):
    """Een keuken met allure: de zilveren stolp gaat omhoog en daar ligt de schnitzel."""
    vlak(v, 20, 24, 440, 306, (96, 62, 74), 0)
    vorm(v, [(20, 244), (440, 244), (440, 306), (20, 306)], (246, 250, 252), 5)                       # wit tafellaken
    for x in range(48, 440, 62):
        streep(v, [(x, 262), (x - 7, 304)], (222, 226, 232), 5)
    for x0, k in ((58, 1), (402, -1)):                       # vork links, mes rechts
        streep(v, [(x0, 196), (x0, 262)], T.INKT, 13)
        streep(v, [(x0, 196), (x0, 262)], (214, 208, 200), 6)
        if k > 0:
            for d in (-11, 0, 11):
                streep(v, [(x0 + d, 152), (x0 + d, 192)], T.INKT, 9)
                streep(v, [(x0 + d, 152), (x0 + d, 190)], (214, 208, 200), 4)
            streep(v, [(x0 - 11, 193), (x0 + 11, 193)], (214, 208, 200), 8)
        else:
            vorm(v, [(x0 - 9, 200), (x0 - 9, 158), (x0 - 2, 142), (x0 + 7, 148), (x0 + 7, 200)], (224, 218, 210), 4)
    ell = lambda x, y, a, b, van=0, tot=360: [(x + a * math.cos(math.radians(t)), y + b * math.sin(math.radians(t))) for t in np.linspace(van, tot, 49)]
    vorm(v, ell(230, 252, 142, 27), (236, 236, 236), 5)       # het bord
    vorm(v, ell(230, 248, 112, 18), (252, 252, 252), 2)
    op = max(0., (u - .25) / .75)
    if op > 0:
        q = [(230 + (86 + 5 * math.sin(3 * t) + 4 * math.sin(7 * t)) * math.cos(t), 226 + (24 + 2.5 * math.sin(4 * t)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)]
        vorm(v, [(x, y + 8) for x, y in q], (52, 108, 168), 5)                                         # goudbruine schnitzel
        vorm(v, q, (86, 166, 226), 4)
        for x, y in ((180, 220), (204, 234), (226, 217), (250, 238), (284, 226), (160, 230)):
            streep(v, [(x - 8, y), (x + 6, y - 3)], (60, 128, 196), 4)
        vorm(v, [(238, 226), (286, 214), (278, 190), (254, 190)], (110, 232, 250), 4)                  # partje citroen
        vorm(v, [(248, 220), (278, 212), (273, 198), (256, 198)], (190, 248, 255), 0)
        rond(v, 186, 214, 8, GROEN, 3)
        rond(v, 198, 208, 8, GROEN, 3)
        for i, x in enumerate((176, 222, 268)):
            _damp(v, x, 194, 44 * op, 8, (214, 208, 214), 1.7 * i)
    y = -84 * op                                             # de stolp; hij zweeft iets op en neer
    y += 3 * math.sin(F) * op
    a = -.16 * op
    dr = lambda q: [(px, py + y) for px, py in draai(q, 230, 232, a)]
    vorm(v, dr(ell(230, 232, 112, 104, 180, 360)), (206, 198, 190), 6)
    vorm(v, dr(ell(194, 226, 22, 66, 190, 300) + [(188, 222)]), (246, 244, 242), 0)
    streep(v, dr(ell(230, 232, 92, 86, 308, 350)), (164, 154, 146), 9)
    vorm(v, dr([(108, 226), (352, 226), (352, 242), (108, 242)]), (186, 176, 168), 5)
    k = dr([(230, 118)])[0]
    rond(v, *k, 15, (206, 198, 190), 5)
    vlak(v, 4, 4, 456, 23, PAPIER, 0)
    vlak(v, 4, 306, 456, 396, PAPIER, 0)
    streep(v, [(20, 24), (440, 24), (440, 306), (20, 306), (20, 24)], T.INKT, 4)


def _ontbijt(v, w, u, l):
    """Koffie, een kaisersemmel en een eitje, met de zon die opkomt achter de bergen."""
    vlak(v, 20, 24, 440, 306, (176, 214, 250), 0)
    rond(v, 318, 150 - 62 * u, 36, (110, 214, 252), 0)
    for i in range(12):
        t = i * math.pi / 6 + F / 12
        streep(v, [(318 + 46 * math.cos(t), 150 - 62 * u + 46 * math.sin(t)), (318 + 60 * math.cos(t), 150 - 62 * u + 60 * math.sin(t))], (110, 214, 252), 6)
    vorm(v, [(20, 214), (20, 176), (76, 140), (140, 178), (222, 98), (282, 166), (346, 132), (440, 184), (440, 214)], (226, 196, 164), 4)
    vorm(v, [(194, 125), (222, 98), (249, 129), (234, 138), (221, 126), (208, 139)], SNEEUW, 2)
    vlak(v, 20, 206, 440, 306, (250, 250, 250), 0)             # geruit tafelkleed
    for i in range(14):
        for j in range(4):
            if (i + j) % 2 == 0:
                vlak(v, 20 + 30 * i, 206 + 25 * j, 50 + 30 * i, 231 + 25 * j, (74, 66, 206), 0)
    streep(v, [(20, 206), (440, 206)], T.INKT, 5)
    ell = lambda x, y, a, b: [(x + a * math.cos(t), y + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 49)]
    streep(v, [(150 + 26 * math.sin(t), 204 - 24 * math.cos(t)) for t in np.linspace(.2, 2.9, 12)], T.INKT, 20)        # kop koffie
    streep(v, [(150 + 26 * math.sin(t), 204 - 24 * math.cos(t)) for t in np.linspace(.2, 2.9, 12)], (250, 250, 250), 10)
    vorm(v, ell(104, 250, 76, 16), (236, 236, 236), 5)
    vorm(v, [(52, 166), (156, 166), (152, 214), (132, 244), (76, 244), (56, 214)], (252, 252, 252))
    vorm(v, ell(104, 167, 52, 13), (236, 236, 236), 5)
    vorm(v, ell(104, 169, 43, 9), (34, 60, 104), 2)
    streep(v, [(58, 200), (150, 200)], ROOD, 7)
    for i, x in enumerate((86, 118)):
        _damp(v, x, 150, 78 * u, 11, (250, 250, 250), 2. * i)
    vorm(v, ell(262, 262, 84, 17), (236, 236, 236), 5)        # kaisersemmel op een bordje
    vorm(v, [(262 + 62 * math.cos(t) * (1 + .03 * math.cos(5 * t)), 230 + 36 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 49)], (92, 168, 226))
    for i in range(5):                                       # de vijf gedraaide lijnen van een kaisersemmel
        t = i * 2 * math.pi / 5 - .4
        streep(v, [(262 + 54 * k * math.cos(t + .9 * k), 222 + 29 * k * math.sin(t + .9 * k)) for k in np.linspace(.08, .95, 9)], (48, 108, 168), 5)
    vorm(v, [(366, 246), (416, 246), (406, 272), (398, 284), (412, 294), (370, 294), (384, 284), (376, 272)], ROOD)      # eitje in een dopje
    vorm(v, [(391 + 25 * math.cos(t), 226 + (36 if math.sin(t) < 0 else 22) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 49)], (206, 226, 246))
    streep(v, [(378, 210), (382, 202)], (246, 250, 252), 6)
    vlak(v, 4, 306, 456, 396, PAPIER, 0)
    vlak(v, 4, 4, 19, 396, PAPIER, 0)
    vlak(v, 441, 4, 456, 396, PAPIER, 0)
    streep(v, [(20, 24), (440, 24), (440, 306), (20, 306), (20, 24)], T.INKT, 4)


def _helm(v, w, u, l):
    """Een skihelm met bril; de bril klikt erop en het glas vangt het licht."""
    vlak(v, 20, 24, 440, 306, LUCHT, 0)
    vorm(v, [(20, 306), (20, 262), (130, 238), (260, 256), (370, 236), (440, 254), (440, 306)], SNEEUW, 4)
    ell = lambda x, y, a, b, van=0, tot=360: [(x + a * math.cos(math.radians(t)), y + b * math.sin(math.radians(t))) for t in np.linspace(van, tot, 49)]
    ROODD = (30, 24, 130)
    streep(v, [(150, 240), (172, 276), (206, 270), (226, 208)], T.INKT, 17)                                       # kinband met gesp
    streep(v, [(150, 240), (172, 276), (206, 270), (226, 208)], DONKER, 9)
    vlak(v, 176, 262, 204, 286, (60, 200, 250), 5)
    vorm(v, ell(226, 176, 130, 122, 172, 352) + [(350, 190), (330, 206), (214, 206), (196, 226), (176, 252), (132, 250), (108, 222)], ROOD, 7)
    vorm(v, ell(146, 214, 38, 42), DONKER, 5)                  # oorstuk
    vorm(v, ell(146, 214, 20, 23), (92, 82, 76), 0)
    streep(v, ell(226, 176, 98, 92, 205, 250), (150, 146, 240), 13)
    for x, y, a in ((206, 84, -.1), (250, 80, .1), (292, 92, .3)):                                     # luchtgaten
        vorm(v, draai([(x - 15, y - 6), (x + 15, y - 6), (x + 15, y + 6), (x - 15, y + 6)], x, y, a), ROODD, 3)
    d = 70 * (1 - min(1., u * 1.25))                          # de bril komt van rechts
    streep(v, [(112, 162), (170, 152), (262, 156)], T.INKT, 30)
    streep(v, [(112, 162), (170, 152), (262, 156)], GEEL, 19)
    bril = [(252, 130), (346, 122), (378, 138), (384, 178), (366, 206), (330, 208), (312, 196), (290, 210), (258, 204), (244, 172)]
    glas = [(266, 144), (342, 136), (364, 148), (368, 176), (356, 192), (334, 194), (312, 180), (286, 196), (268, 190), (258, 168)]
    vorm(v, [(x + d, y) for x, y in bril], DONKER, 6)
    vorm(v, [(x + d, y) for x, y in glas], (196, 128, 40), 4)
    k = (F / (2 * math.pi)) * 1.0 if F else .35                # een streep licht schuift over het glas
    x = 262 + d + 84 * k
    m = np.zeros(v.shape[:2], np.uint8)
    cv2.fillPoly(m, [_p(*[(a + d, b) for a, b in glas])], 255)
    laag = v.copy()
    cv2.fillPoly(laag, [_p((x, 136), (x + 20, 136), (x + 2, 198), (x - 18, 198))], (246, 226, 190), cv2.LINE_AA)
    cv2.fillPoly(laag, [_p((x + 27, 136), (x + 34, 136), (x + 16, 198), (x + 9, 198))], (246, 226, 190), cv2.LINE_AA)
    s = math.sin(math.pi * k) * .9
    mm = (m[..., None] > 0) * s
    v[:] = (v * (1 - mm) + laag * mm).astype(np.uint8)
    vlak(v, 441, 4, 456, 396, PAPIER, 0)
    vlak(v, 4, 306, 456, 396, PAPIER, 0)
    streep(v, [(20, 24), (440, 24), (440, 306), (20, 306), (20, 24)], T.INKT, 4)


DRANK = {'glühwein': (40, 30, 150), 'jagertee': (34, 84, 168), 'chocolade': (44, 66, 110), 'koffie': (30, 46, 78)}      # kleur in het glas


def _mok(v, w, u, l):
    """Een glazen mok die volloopt, met damp; glühwein met sinaasappel en kaneel, chocolade met slagroom."""
    w = str(w).lower() if str(w).lower() in DRANK else 'glühwein'
    kl = DRANK[w]
    vlak(v, 20, 24, 440, 306, (150, 196, 232), 0)
    for x in range(20, 440, 84):                              # houten wand
        streep(v, [(x, 24), (x, 250)], (124, 170, 210), 4)
    vlak(v, 20, 250, 440, 306, HOUT, 5)
    streep(v, [(40, 282), (180, 282)], HOUTD, 4)
    streep(v, [(290, 272), (420, 272)], HOUTD, 4)
    ell = lambda x, y, a, b, van=0, tot=360: [(x + a * math.cos(math.radians(t)), y + b * math.sin(math.radians(t))) for t in np.linspace(van, tot, 49)]
    for i, x in enumerate((182, 226, 270)):
        _damp(v, x, 96, 66 * u, 11, (248, 250, 252), 1.9 * i)
    streep(v, ell(304, 186, 44, 46, -80, 80), T.INKT, 27)      # oor
    streep(v, ell(304, 186, 44, 46, -80, 80), (238, 232, 222), 15)
    glas = [(142, 112), (310, 112), (300, 262), (288, 276), (164, 276), (152, 262)]
    if w == 'glühwein':                                      # kaneelstokje erachter
        vorm(v, [(258, 128), (290, 52), (306, 58), (276, 134)], (44, 84, 142), 5)
        streep(v, [(276, 110), (294, 66)], (74, 124, 184), 4)
    vorm(v, glas, (240, 236, 228), 6)
    top = 262 - 122 * u
    b = lambda y: 142 + 10 * (y - 112) / 150 + 10
    vorm(v, [(b(top), top), (452 - b(top), top), (290, 256), (282, 266), (170, 266), (162, 256)], kl, 0)
    licht = tuple(int(c + .35 * (255 - c)) for c in kl)
    vorm(v, ell(226, top, 226 - b(top), 10), licht, 3)
    if u >= .99 and w == 'glühwein':                         # schijf sinaasappel op de rand
        rond(v, 158, 118, 39, (60, 150, 244), 5)
        rond(v, 158, 118, 30, (150, 212, 252), 0)
        for i in range(8):
            t = i * math.pi / 4 + .2
            streep(v, [(158, 118), (158 + 29 * math.cos(t), 118 + 29 * math.sin(t))], (60, 150, 244), 4)
    if u >= .99 and w == 'chocolade':
        for x, y, r in ((180, 122, 26), (226, 112, 32), (270, 122, 26), (206, 98, 20), (244, 96, 20), (226, 82, 15)):
            rond(v, x, y, r, (250, 252, 254), 4)
        for x, y, r in ((180, 122, 22), (226, 112, 28), (270, 122, 22), (206, 98, 16), (244, 96, 16)):
            rond(v, x, y, r, (250, 252, 254), 0)
    if u >= .99 and w == 'jagertee':                         # citroen op de rand
        rond(v, 158, 116, 33, (90, 220, 248), 5)
        rond(v, 158, 116, 25, (190, 246, 254), 0)
        for i in range(8):
            t = i * math.pi / 4 + .2
            streep(v, [(158, 116), (158 + 24 * math.cos(t), 116 + 24 * math.sin(t))], (90, 220, 248), 3)
    streep(v, [(174, 172), (180, 244)], tuple(int(c + .55 * (255 - c)) for c in kl), 9)
    vlak(v, 4, 4, 456, 23, PAPIER, 0)
    streep(v, [(20, 24), (440, 24), (440, 306), (20, 306), (20, 24)], T.INKT, 4)


def _thermometer(v, w, u, l):
    """De kolom loopt naar het getal: onder nul blauw, erboven rood. Boven 40 graden is het een schaal tot 100."""
    g = float((re.search(r'-?\d+', str(w)) or ['0'])[0])
    a, b = (0, 100) if g > 40 else (-20, 20) if abs(g) <= 20 else (-40, 40)
    y = lambda t: 226 - 170 * (min(b, max(a, t)) - a) / (b - a)
    koud = g < 0
    kl = (196, 128, 40) if koud else ROOD
    streep(v, [(120, 60), (120, 252)], T.INKT, 62)
    streep(v, [(120, 60), (120, 252)], SNEEUW, 50)
    rond(v, 120, 262, 44, T.INKT, 0)
    rond(v, 120, 262, 38, SNEEUW, 0)
    rond(v, 120, 262, 29, kl, 0)
    streep(v, [(120, 262), (120, y(a + (g - a) * u))], kl, 22)
    for i in range(9):
        t = a + (b - a) * i / 8
        streep(v, [(160, y(t)), (182 if i % 4 == 0 else 173, y(t))], T.INKT, 6 if i % 4 == 0 else 4)
    schrift(v, w, 326, 156, 108, (40, 92, 150) if koud else ROOD_, 200)
    if koud:                                                 # sneeuwkristal
        for i in range(3):
            c, s = math.cos(i * math.pi / 3 + .52), math.sin(i * math.pi / 3 + .52)
            streep(v, [(326 - 34 * c, 262 - 34 * s), (326 + 34 * c, 262 + 34 * s)], (196, 128, 40), 7)
            for k in (-1, 1):
                for d in (-.6, .6):
                    x0, y0 = 326 + 20 * k * c, 262 + 20 * k * s
                    q = math.atan2(k * s, k * c) + d
                    streep(v, [(x0, y0), (x0 + 13 * math.cos(q), y0 + 13 * math.sin(q))], (196, 128, 40), 5)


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
