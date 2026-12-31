"""Getekend vuurwerk boven de bergen in een nachtfilm over oud en nieuw: "vuurwerk": "auto" (of true: altijd in een nachtfilm).

"auto" doet alleen iets als de film 's nachts speelt en minstens twee keer over oud en nieuw of vuurwerk gaat, en nooit bij een
vuurwerkverbod of een ernstig bericht. Het vuurwerk staat achter Onkel en onder de borden; bij het slot komt er een hartje bij.
Zelf bepalen: "vuurwerk": [[tijd van de knal, x, y, grootte, soort], ...] in delen van het beeld; soort = rond, dubbel, wilg, hart of
"tekst:2027" (letters van vonken). Een zesde waarde [x, y] is de plek waar de pijl vertrekt, bijvoorbeeld een vuurwerkdoos in de sneeuw.
Net als bij getekende effecten: snel open, dan afremmen en zakken, en elke pijl anders. Alles volgt uit de tijd t."""
import math
import re

import cv2
import numpy as np

import maatje
from leefdecor import BOMEN, BOMEN_ZACHT, toeval

FEEST = r'oud en nieuw|oudjaar|nieuwjaar|jaarwisseling|silvester|vuurwerk|neujahr'
NIET = r'vuurwerkverbod|geen vuurwerk|verbod|verboden|afgelast|geannuleerd'
OM_DE, STIJGT, LEEFT = .95, .75, 1.75                    # seconden: tussen twee pijlen, omhoog, uitdoven
KLEUREN = [((40, 176, 255), (60, 60, 236)), ((66, 58, 240), (90, 220, 255)), ((84, 214, 112), (120, 236, 255)),
           ((190, 96, 250), (255, 236, 190)), ((50, 200, 255), (100, 220, 120))]          # (buitenste, binnenste ring) in b, g, r

SKIHUT = [[(0, .425), (.485, .215), (1, .435), (1, .75), (0, .75)]]
STATION = [[(.40, .37), (1, .37), (1, .70), (.47, .70)], [(0, .33), (.16, .33), (.28, .46), (.28, .60), (0, .60)]]
# Gebouwen die voor de lucht staan, in delen van de decortekening. Alleen in deze decors is er genoeg lucht voor vuurwerk.
GEBOUWEN = {'bergtop': [], 'feestveld': [], 'loipe': [], 'piste': [], 'skihut_buiten': SKIHUT, 'skihut_buiten_leeg': SKIHUT, 'dalstation': STATION, 'dalstation_leeg': STATION,
            'kerstpad': [[(.515, .445), (.575, .335), (.635, .445), (.62, .60), (.545, .60)], [(.10, .60), (.10, .51), (.24, .452), (.40, .52), (.46, .475), (.52, .52), (.60, .52), (.73, .452), (.87, .52), (.87, .62)],
                         [(-.02, .69), (.06, .345), (.13, .55), (.15, .355), (.24, .52), (.24, .69)], [(.84, .69), (.84, .52), (.905, .36), (.94, .50), (.965, .345), (1.02, .60), (1.02, .69)]],
            'berghut_buiten': [[(.03, .55), (.10, .475), (.86, .505), (.95, .59), (.95, .75), (.03, .75)]],
            'bergdorp': [[(.445, .47), (.495, .335), (.565, .47), (.555, .56), (.455, .56)],
                         [(0, .57), (.05, .555), (.23, .502), (.37, .545), (.425, .52), (.56, .56), (.71, .512), (.85, .55), (1, .535), (1, .66), (0, .66)]]}


def _bord(lagen, t):
    """Hangt er een bord in de lucht zolang deze pijl te zien is? Dan ontploft hij eronder, anders hoog in de lucht."""
    return any(l['soort'] == 'bord' and l.get('van', 0) < t + LEEFT * .7 and t < l.get('tot', 1e9) for l in lagen)


def plan(spec):
    """Zet '_vuurwerk' klaar: [(tijdstip van de knal, x, y, grootte, soort, nummer)]."""
    wens = spec.get('vuurwerk')
    if not wens or not spec.get('nacht') or spec.get('stijl') != 'jaren50' or 'duur' not in spec:
        return spec
    if isinstance(wens, list):
        spec['_vuurwerk'] = sorted([(*p[:5], i, *p[5:6]) for i, p in enumerate(wens)], key=lambda p: p[0])
        spec['_eigen_vuurwerk'] = True
        return spec
    lagen = spec.get('lagen', [])
    if wens == 'auto':
        T_ = [f"{l.get('kop', '')} {l.get('tekst', '')}" for l in lagen if l['soort'] in ('bord', 'ondertitel')]
        T_.append((spec.get('titel') or {}).get('tekst', '')) if isinstance(spec.get('titel'), dict) else None
        if sum(bool(re.search(FEEST, s, re.I)) for s in T_) < 2 or re.search(NIET + '|' + maatje.ERNST, ' '.join(T_), re.I):
            return spec
    o = next((l for l in lagen if l['soort'] == 'onkel'), {})
    links = isinstance(o.get('x', .5), (int, float)) and o.get('x', .5) < .5                 # de meeste pijlen naast Onkel
    P, t, n = [], .9, 0
    while t < spec['duur'] - .8:
        x = .44 + .50 * ((n * .618 + .15 * toeval(n)) % 1)
        P.append((round(t, 3), x if links else 1 - x, (.355 + .045 * toeval(n, 1)) if _bord(lagen, t) or t < 3 and spec.get('titel') else (.15 + .11 * toeval(n, 1)), .19 + .08 * toeval(n, 2), ('dubbel', 'rond', 'wilg', 'dubbel', 'rond')[n % 5], n))
        t += OM_DE * (.65 + .7 * toeval(n, 4))
        n += 1
    slot = spec['duur'] - 1.9
    if not any(l['soort'] == 'keuze' for l in lagen):                  # daar hangen dan de kaartjes A en B
        P = [p for p in P if abs(p[0] - slot) > .8] + [(slot, .72 if links else .28, .385 if _bord(lagen, slot) else .22, .21, 'hart', 1)]
    spec['_vuurwerk'] = sorted(P)
    return spec


def _letters(tekst):
    """Vonken langs de hartlijn van dikke letters, netjes verdeeld; breedte van de tekst = 2."""
    if tekst not in LETTERS:
        (b, h), _ = cv2.getTextSize(tekst, cv2.FONT_HERSHEY_DUPLEX, 6, 1)
        m = np.zeros((h + 40, b + 40), np.uint8)
        cv2.putText(m, tekst, (20, h + 20), cv2.FONT_HERSHEY_DUPLEX, 6, 255, 1)
        P, uit = np.argwhere(m > 0), []
        for y, x in P:
            if all((x - q) ** 2 + (y - p) ** 2 > 15 ** 2 for q, p in uit):
                uit.append((x, y))
        LETTERS[tekst] = [((x - b / 2 - 20) / (b / 2), (y - h / 2 - 20) / (b / 2), i % 2) for i, (x, y) in enumerate(uit)]
    return LETTERS[tekst]


LETTERS = {}


def _leeft(soort):
    return 3.4 if soort.startswith('tekst:') else 2.4 if soort == 'hart' else LEEFT


def _vonken(soort, n):
    """Richting en snelheid van elke vonk, en bij welke kleur hij hoort."""
    if soort == 'hart':
        uit = []
        for i in range(30):
            a = 2 * math.pi * i / 30
            uit.append((math.sin(a) ** 3, -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16, 0))
        return uit
    if soort.startswith('tekst:'):
        return _letters(soort[6:])
    ringen = {'rond': ((22, 1.),), 'dubbel': ((20, 1.), (11, .52)), 'wilg': ((17, .95), (9, .5))}[soort]
    return [(v * (.88 + .24 * toeval(i, n)) * math.cos(a), v * (.88 + .24 * toeval(i, n)) * math.sin(a), k)
            for k, (aantal, v) in enumerate(ringen) for i in range(aantal) for a in [2 * math.pi * (i + .5 * k + .3 * toeval(i, n + 7)) / aantal]]


def _baan(u, zak):
    """Hoe ver een vonk is op deel u van zijn leven (snel open, dan afremmen) en hoeveel hij gezakt is."""
    return 1 - (1 - min(1., u)) ** 3.2, zak * u * u


def _voorgrond(spec, W, H, boven, onder):
    """Masker dat het vuurwerk achter de grote bomen en de gebouwen van het decor houdt (0 = ervoor)."""
    a, plek = spec.get('achtergrond', ''), spec.get('_plek')
    naam = a if isinstance(a, str) else a.get('naam')
    B = [(b['x'], .40 * b['b'], b['top'], b['voet']) for b in BOMEN_ZACHT.get(naam, [])]
    B += [((b['x0'] + b['x1']) / 2, .46 * (b['x1'] - b['x0']), b['top'], b['voet']) for b in BOMEN.get(naam, [])]
    vormen = [[(x, top), (x + half, voet), (x - half, voet)] for x, half, top, voet in B] + GEBOUWEN.get(naam, [])
    if not plek or not vormen:
        return None
    z, cx, cy = spec.get('_shot') or (1., .5, .5)
    m = np.full((onder - boven, W), 255, np.uint8)
    for v in vormen:
        q = [((u * z + W * (.5 - cx * z)), (v * z + H * (.5 - cy * z)) - boven) for u, v in (plek(*p) for p in v)]
        cv2.fillPoly(m, [np.int32(q)], 0, cv2.LINE_AA)
    return m


def _tussen(spec, W, x):
    """Schuift een pijl naar de dichtstbijzijnde plek tussen de grote bomen. Rekent in de decortekening, dus hij blijft staan als de camera beweegt."""
    a, plek = spec.get('achtergrond', ''), spec.get('_plek')
    naam = a if isinstance(a, str) else a.get('naam')
    M = sorted([b['x'] for b in BOMEN_ZACHT.get(naam, [])] + [(b['x0'] + b['x1']) / 2 for b in BOMEN.get(naam, [])])
    if not plek:
        return x * W
    if len(M) > 1:
        gaten = [(p + q) / 2 for p, q in zip(M, M[1:])]
        x = min(gaten, key=lambda g: abs(g - x)) * .8 + x * .2
    z, cx, _ = spec.get('_shot') or (1., .5, .5)
    return min(max(plek(x, .3)[0] * z + W * (.5 - cx * z), .14 * W), .86 * W)


def teken(fr, spec, t, per_seconde):
    """Telt het licht bij het beeld op; achter Onkel, zijn lamp en de sneeuw."""
    H, W = fr.shape[:2]
    t = math.floor(t * per_seconde + 1e-6) / per_seconde
    leeft = [p for p in spec['_vuurwerk'] if -STIJGT < t - p[0] < _leeft(p[4])]
    if not leeft:
        return fr
    boven, onder = 0, int(.66 * H)
    licht, gloed = np.zeros((onder - boven, W, 3), np.uint8), np.zeros(((onder - boven) // 4, W // 4, 3), np.uint8)
    dek = np.zeros((onder - boven, W), np.uint8)                       # verf, geen licht erbij tellen: anders bleekt elke kleur uit op de blauwe nacht
    punt = lambda x, y: (int(x * 8), int((y - boven) * 8))
    schijn = np.zeros(3)
    for t0, x, y, maat, soort, n, *van in leeft:
        vx0, vy0 = van[0] if van else (None, .60)
        X, Y, R, a = x * W if spec.get('_eigen_vuurwerk') else _tussen(spec, W, x), y * H, maat * W, t - t0
        kleur = ((70, 60, 245), (70, 60, 245)) if soort == 'hart' else ((60, 200, 255), (120, 235, 255)) if soort.startswith('tekst') else ((50, 170, 250), (90, 210, 255)) if soort == 'wilg' else KLEUREN[n % len(KLEUREN)]
        if a < 0:                                                      # de pijl klimt, remt af en slingert een beetje
            u = 1 + a / STIJGT
            plek = lambda v: (X + 9 * math.sin(9 * v + n) * (1 - v) + (0 if vx0 is None else (vx0 * W - X) * (1 - v)), Y + (vy0 * H - Y) * (1 - v) ** 1.8)
            for j in range(7):
                v = u - .035 * j
                if v > 0:
                    cv2.line(licht, punt(*plek(v)), punt(*plek(max(0, v - .035))), (130, 210, 255), max(1, 5 - j // 2), cv2.LINE_AA, 3)
                    cv2.line(dek, punt(*plek(v)), punt(*plek(max(0, v - .035))), int(230 * (1 - j / 7)), max(1, 5 - j // 2), cv2.LINE_AA, 3)
            continue
        u, vast = a / _leeft(soort), soort == 'hart' or soort.startswith('tekst')
        helder = min(1., (1 - u) * (2.6 if vast else 1.7)) ** 1.3
        for i, (vx, vy, k) in enumerate(_vonken(soort, n)):
            if u > .55 and (int(t * per_seconde) + i) % 3 == 0 and not vast:          # op het eind knipperen ze uit
                continue
            if soort.startswith('tekst') and u > .16:                                        # letters: na het openen staan de vonken stil en fonkelen ze
                s, val = _baan(u, R * .10)
                q, w = punt(X + vx * R * s, Y + vy * R * s + val), 8.5 + 2.5 * math.sin(i * 2.1 + t * 11)
                cv2.circle(licht, q, int(8 * w * W / 1080), kleur[k], -1, cv2.LINE_AA, 3)
                cv2.circle(licht, q, int(8 * .55 * w * W / 1080), (222, 244, 255), -1, cv2.LINE_AA, 3)
                cv2.circle(dek, q, int(8 * w * W / 1080), int(255 * helder), -1, cv2.LINE_AA, 3)
                continue
            zak = R * (.75 if soort == 'wilg' else .10 if soort.startswith('tekst') else .22 if soort == 'hart' else .38)
            L = []
            for d in (0., .05, .11, .18 if soort != 'wilg' else .30):
                s, val = _baan(max(0., u - d * (1 - .5 * u)), zak)
                L.append((X + vx * R * s, Y + vy * R * s + val))
            for j, (p, q) in enumerate(zip(L, L[1:])):                                       # spits toelopende streep, lichtste punt vooraan
                dik = max(1, round(((6 if soort.startswith('tekst') else 10) - 2.6 * j) * (1 - .4 * u) * W / 1080))
                cv2.line(licht, punt(*p), punt(*q), kleur[k], dik + 2, cv2.LINE_AA, 3)
                cv2.line(dek, punt(*p), punt(*q), int(255 * helder * (1 - .22 * j)), dik, cv2.LINE_AA, 3)
            top = int(8 * (6.5 - 2.5 * u) * W / 1080)
            cv2.circle(licht, punt(*L[0]), top, (222, 244, 255), -1, cv2.LINE_AA, 3)
            cv2.circle(dek, punt(*L[0]), top, int(255 * helder), -1, cv2.LINE_AA, 3)
        flits = math.exp(-a / .16)
        g = min(1., helder * .34 + flits * .5)
        cv2.circle(gloed, (int(X / 4), int((Y - boven) / 4)), int(R * (.55 + .4 * u) / 4), tuple(int(v * g * .55) for v in kleur[0]), -1, cv2.LINE_AA)
        schijn += np.array(kleur[0]) / 255 * (flits * .8 + helder * .25)
    gloed = cv2.GaussianBlur(gloed, (0, 0), W / 60)
    fr = fr.copy()
    strook = fr[boven:onder]
    lucht = cv2.add(strook, cv2.resize(gloed, (W, onder - boven), interpolation=cv2.INTER_LINEAR))
    boom = _voorgrond(spec, W, H, boven, onder)
    if boom is not None:
        dek = cv2.min(dek, boom)
    m = cv2.merge([dek] * 3)
    strook[:] = cv2.add(cv2.multiply(lucht, 255 - m, scale=1 / 255), cv2.multiply(licht, m, scale=1 / 255))
    s = np.clip(schijn, 0, 1.4)                                        # de sneeuw kleurt even mee
    sneeuw = fr[int(.54 * H):]
    sneeuw[:] = cv2.transform(sneeuw, np.diag(1 + .11 * s).astype(np.float32))
    return fr


def buiten(spec):
    a = spec.get('achtergrond', '')
    return (a if isinstance(a, str) else a.get('naam')) in GEBOUWEN
