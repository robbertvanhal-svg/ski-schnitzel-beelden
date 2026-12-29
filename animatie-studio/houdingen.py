"""Kant-en-klare houdingen van Onkel Wiener, en het vloeiend overgaan van de ene naar de andere.

Een houding is een woordenboek; wat ontbreekt staat in rust. Maten in meters t.o.v. de voeten:
x (+ = rechts in beeld), y (- = naar de kijker toe), z (omhoog). L is de hand rechts in beeld, R links.
  L, R        plek van de handen          vL, vR   plek van de voeten      rL, rR  stand van de voeten (graden)
  tL, tR      hand om zijn as draaien      wL, wR   1 = wijsvinger vooruit, andere vingers dicht
  pL, pR      pols draaien (graden)       draai    hele figuur draaien     kantel  hele figuur schuin
  rek         uitrekken (1 = gewoon)      pos      verschuiven, z = sprong veer    zwiep van de hoedveer
  romp, hoofd (voorover, opzij, draaien) in graden; hoofd (-10,0,0) = omhoog kijken
  golf        1 = wuiven met hand L, dicht bij het hoofd
  kijk        (x, z) elk -1..1: 1 = naar rechts in beeld, omhoog       frons    1 = streng, -1 = bezorgd
  mond        (oo, open, lach) elk 0..1   verr     wenkbrauwen omhoog 0..1 knip    ogen: 0 open, .5 half, 1 dicht, of (L, R)
  schn        'L' of 'R' = schnitzel in die hand; soort 'heel' of 'half'
  ski         1 = ski's aan               sL, sR   stokken: stand in graden, bv. (25,0,0)
  ijs         bevroren snor 0..1          buik     bolle buik 0..1         hoedaan 0 = zonder hoed
Alleen bij uitrusting 'ski' en 'pak': helm, bril (0 = voor de ogen, 1 = op de helm), want, dik (0..1.8), mist (0..1)
"""
import bisect
import math
from onkel3d_model.figuur_rust import RUST as _R

# Nooit één gestrekte arm schuin omhoog: dat kan op een Hitlergroet lijken. `veilige_armen` bewaakt
# dit bij elke tekening, ook tijdens overgangen en bij eigen houdingen in een json-bestand.
RUST = {**_R, 'buik': 0, 'ijs': 0, 'srot': (0, 0, 0)}
LACH, OPEN, OO = (0, 0, 1), (0, 1, 0), (.9, 0, 0)
HEUP = dict(L=(.34, -.06, .97), R=(-.34, -.06, .97))
_SKI = dict(ski=1, sL=(25, 0, 0), sR=(25, 0, 0), vL=(.20, 0, .2), vR=(-.20, 0, .2))

HOUDINGEN = {
    'sta': dict(mond=LACH, **HEUP),
    'zwaai': dict(L=(.45, -.26, 1.42), golf=1, R=(-.34, -.06, .97), mond=LACH, romp=(0, -4, 0), hoofd=(0, 5, 0)),
    'wijs_rechts': dict(L=(.58, -.28, 1.00), wL=1, tL=-75, R=(-.34, -.06, .97), mond=LACH, kijk=(1, -.3), hoofd=(0, 0, 14)),
    'wijs_links': dict(L=(.34, -.06, .97), R=(-.58, -.28, 1.00), wR=1, tR=75, mond=LACH, kijk=(-1, -.3), hoofd=(0, 0, -14)),
    'wijs_omhoog': dict(L=(.42, -.28, 1.44), R=(-.42, -.28, 1.44), mond=OPEN, verr=1, hoofd=(-8, 0, 8)),
    'armen_wijd': dict(L=(.50, -.30, 1.02), R=(-.50, -.30, 1.02), mond=LACH, rek=1.03),
    'juich': dict(L=(.56, -.14, 1.64), R=(-.56, -.14, 1.64), mond=OPEN, verr=1, rek=1.04),
    'sprong': dict(pos=(0, 0, .30), L=(.60, -.14, 1.66), R=(-.60, -.14, 1.66), vL=(.26, -.10, .30), vR=(-.26, .06, .34),
                   rL=(20, 0, 0), rR=(-30, 0, 0), mond=OPEN, verr=1, rek=1.05, hoedop=.05),
    'dans': dict(pos=(0, 0, .10), draai=12, kantel=5, L=(.60, -.16, 1.60), R=(-.36, -.10, 1.0), vL=(.27, -.24, .44),
                 rL=(25, 0, 0), mond=LACH),
    'schrik': dict(L=(.60, -.20, 1.45), R=(-.60, -.20, 1.45), mond=OO, verr=1, rek=1.05, hoofd=(-6, 0, 0), hoedop=.10),
    'kou': dict(L=(.16, -.34, 1.20), R=(-.16, -.34, 1.20), mond=(.1, 0, .55), ijs=1, hoofd=(4, 0, 0)),
    'rillen': dict(L=(.16, -.34, 1.20), R=(-.16, -.34, 1.20), mond=(.1, 0, .55), hoofd=(4, 0, 0)),     # als kou, maar zonder bevroren snor: Onkel blijft er zelf hetzelfde uitzien
    'vertel': dict(L=(.44, -.30, 1.16), R=(-.44, -.30, 1.16), mond=(0, .6, .3)),
    'pasop': dict(L=(.40, -.30, 1.34), wL=1, tL=-60, R=(-.34, -.06, .97), mond=(0, .7, 0), frons=1, romp=(5, 0, 0), hoofd=(4, 0, 8)),
    'trots': dict(knip=.5, L=(.20, -.30, 1.14), R=(-.20, -.30, 1.14), mond=LACH, romp=(-5, 0, 0), hoofd=(-7, 0, 0), rek=1.02),
    'schouders': dict(L=(.46, -.30, 1.10), R=(-.46, -.30, 1.10), mond=(.3, 0, .1), verr=1, frons=-1, hoedop=.04, kijk=(.5, .8), hoofd=(-2, 9, 0)),
    'geheim': dict(L=(.34, -.31, 1.36), tL=-90, R=(-.34, -.06, .97), mond=(.5, 0, .3), knip=.5, kijk=(1, 0), romp=(6, -5, 0), hoofd=(3, -7, -12)),
    'denk': dict(L=(.15, -.36, 1.31), wL=1, R=(-.10, -.32, 1.02), mond=(.2, 0, 0), verr=.6, hoedop=.03, kijk=(-.6, 1), hoofd=(-6, 7, 10)),
    'verliefd': dict(L=(.12, -.36, 1.17), R=(-.08, -.37, 1.12), mond=LACH, knip=1, romp=(0, 4, 0), hoofd=(-3, 9, 0)),
    'knipoog': dict(mond=LACH, knip=(1, 0), hoofd=(0, 6, 0), **HEUP),
    'schnitzel': dict(L=(.42, -.30, 1.30), R=(-.34, -.06, .97), schn='L', mond=OPEN, verr=1, hoofd=(0, 0, 10)),
    'proost': dict(L=(.50, -.24, 1.52), R=(-.34, -.06, .97), mond=OPEN, verr=1, hoofd=(-4, 0, 8)),
    'ski_sta': dict(L=(.50, -.24, 1.02), R=(-.50, -.24, 1.02), mond=LACH, **_SKI),
    'ski_daal': dict(draai=38, kantel=-8, rek=.95, L=(.46, -.30, 1.02), R=(-.46, -.30, 1.02), romp=(12, 0, 0), mond=LACH, verr=1,
                     veer=12, **{**_SKI, 'sL': (55, 0, 0), 'sR': (55, 0, 0)}),
    'ski_juich': dict(L=(.58, -.16, 1.62), R=(-.58, -.16, 1.62), mond=OPEN, verr=1, **{**_SKI, 'sL': (0, -25, 0), 'sR': (0, 25, 0)}),
}


def houding(h):
    """Naam, of woordenboek met eigen waarden en eventueel 'basis': naam."""
    if isinstance(h, str):
        if h not in HOUDINGEN:
            raise SystemExit(f"Onbekende houding '{h}'. Keuze: {', '.join(HOUDINGEN)}")
        return dict(HOUDINGEN[h])
    h = {k: tuple(v) if isinstance(v, list) else v for k, v in h.items()}
    basis = h.pop('basis', None)
    return {**(houding(basis) if basis else {}), **h}


def zacht(u):
    u = max(0, min(1, u))
    return u * u * (3 - 2 * u)


def terug(u):
    """Schiet even door en veert terug, zoals in oude tekenfilms."""
    u = max(0, min(1, u)) - 1
    return 1 + 2.7 * u ** 3 + 1.7 * u * u


def _meng(a, b, u):
    if isinstance(a, tuple) or isinstance(b, tuple):
        a, b = (x if isinstance(x, tuple) else (x, x) for x in (a, b))
        return tuple(_meng(x, y, u) for x, y in zip(a, b))
    return a + (b - a) * u


NAIJL = dict(romp=0., draai=0., kantel=0., rek=0., pos=0., hoofd=.04, L=.05, R=.08, veer=.09, mond=0., knip=0., kijk=-.10, frons=-.06, verr=-.05)   # wie begint wanneer


BIJ_GEVOEL = {        # welke houdingen passen bij het gevoel van een zin (zie GEVOEL in stem.py)
    'groet': ['zwaai'], 'afscheid': ['zwaai'], 'blij': ['armen_wijd', 'verliefd', 'vertel'], 'trots': ['trots', 'armen_wijd'],
    'feit': ['vertel', 'wijs_rechts', 'sta'], 'vraag': ['denk', 'vertel'], 'gezellig': ['verliefd', 'knipoog', 'sta'],
    'spanning': ['geheim', 'denk'], 'terzijde': ['geheim'], 'citaat': ['schouders', 'armen_wijd'], 'pasop': ['pasop', 'vertel'], 'grap': ['schouders', 'knipoog'],
}
WISSEL = 2.8          # een houding blijft ongeveer zo lang staan


def uit_gevoel(zinnen, wijs='wijs_rechts'):
    """zinnen: [(begin, einde, gevoel)]. Geeft sleutels [[tijd, houding], ...]: per zin een passende houding, nooit twee keer dezelfde achter elkaar."""
    uit, teller = [], {}
    for van, tot, g in sorted(zinnen):
        keuze = BIJ_GEVOEL.get(g, BIJ_GEVOEL['feit'])
        if g in ('groet', 'afscheid') and tot - (van if uit else 0) > 4.2:       # niet de hele zin blijven zwaaien: alleen bij de groet zelf
            praat = next(h for h in ('vertel', 'armen_wijd') if not uit or h != uit[-1][1])
            stuk = [(van - .1, keuze[0]), (van + 2.2, praat)] if g == 'groet' else [(van - .1, praat), (tot - 2.6, keuze[0])]
            uit += [[round(max(0, t), 2) if uit or i else 0, h] for i, (t, h) in enumerate(stuk)]
            continue
        if g == 'grap' and tot - van > 1.6:                                       # eerst onschuldig kijken, op het laatste woord een knipoog
            uit += [[round(max(0, van - .1), 2) if uit else 0, keuze[0]], [round(max(van + .8, tot - 1.), 2), keuze[1]]]
            continue
        n = 1 if len(keuze) == 1 else max(1, round((tot - van) / WISSEL))
        for i in range(n):
            j = teller.get(g, 0)
            h = keuze[j % len(keuze)]
            if uit and h == uit[-1][1] and len(keuze) > 1:
                j += 1
                h = keuze[j % len(keuze)]
            teller[g] = j + 1
            if not uit or h != uit[-1][1]:
                uit.append([round(max(0, van - .1) + i * (tot - van) / n, 2) if uit else 0, h])
    return [[t, wijs if h == 'wijs_rechts' else h] for t, h in uit] or [[0, 'sta']]


def _veer(u):
    """Rustig op gang, één keer zacht doorschieten en uitveren."""
    if u <= 0:
        return 0.
    a = zacht(min(1, u / .62))
    return a + .09 * math.sin(math.pi * (u - .5) / .5) * math.exp(-1.5 * (u - .5)) if u > .5 else a


AANLOOP = .17         # seconden waarin hij eerst even de andere kant op beweegt


def op_moment(sleutels, t, overgang=.35, aanloop=False, vloeiend=False):
    """sleutels: [[seconde, houding], ...]; elke houding wordt vlak voor haar tijdstip ingezet en veert dan in.
    vloeiend: romp eerst, dan hoofd en handen (elk iets later), en de handen gaan in een boog."""
    p = {**RUST, **houding(sleutels[0][1])}
    for s, h in sleutels[1:]:
        q = {**RUST, **houding(h)}
        if aanloop and t >= s - AANLOOP:           # aanloop: klein stukje tegen de beweging in en even inzakken
            w = zacht((t - s + AANLOOP) / AANLOOP)
            if vloeiend:                               # de ogen gaan eerst, dan pas het hoofd en het lijf
                p['kijk'] = _meng(p['kijk'], q['kijk'], zacht((t - s + .12) / .08))
            for k in ('L', 'R', 'romp', 'hoofd', 'draai', 'kantel'):
                p[k] = _meng(p[k], q[k], -.13 * w)
            p['rek'] = p['rek'] * (1 - .035 * w)
            if s - .08 <= t < s + .08:
                p['knip'] = 1                      # knipperen verbergt en versterkt de wissel
        if t < s:
            break
        u = terug((t - s) / overgang)
        n = {k: v for k, v in q.items() if k not in RUST}
        for k in RUST:
            n[k] = _meng(p[k], q[k], _veer((t - s - NAIJL.get(k, .02)) / .46) if vloeiend else u)
        if vloeiend and t - s < .5:                # handen in een boog naar voren in plaats van recht erheen
            for k in 'LR':
                w = math.sin(math.pi * max(0, min(1, (t - s - NAIJL[k]) / .3)))
                weg = min(1, math.dist(p[k], q[k]) / .4)
                n[k] = (n[k][0], n[k][1] - .10 * w * weg, n[k][2])
        if vloeiend and t - s > .1:                # knippert elke keer maar half zolang hij praat: loom of trots mag, de rest open
            n['knip'] = q['knip']
        n['kijk'] = tuple(max(-1, min(1, x)) for x in n['kijk'])
        if (vloeiend or aanloop) and t - s > 1.1:  # eerst kijkt hij ernaar, daarna weer naar de kijker
            n['kijk'] = _meng(q['kijk'], (0, 0), zacht((t - s - 1.1) / .1))
        for k in ('mond', 'knip', 'ijs', 'buik', 'verr'):
            n[k] = tuple(max(0, min(1, x)) for x in n[k]) if isinstance(n[k], tuple) else max(0, min(1, n[k]))
        p = n
        if aanloop and t - s < 1.2:                # het hoofd komt later en deint na (de hoedveer doet dat in hoedveer())
            d = t - s
            p['hoofd'] = _meng(p['hoofd'], (p['hoofd'][0], p['hoofd'][1] + 5, p['hoofd'][2]), math.exp(-5 * d) * math.sin(9 * d))
            if d < .08:
                p['knip'] = 1
    return p


def knippert(t):
    """0, .5 of 1: ongeveer elke twee seconden, 2 beelden dicht gaan, 1 dicht, 4 open, en soms twee keer kort na elkaar."""
    n = int(t / 2.1)
    d = (t - n * 2.1 - .9 - .55 * math.sin(n * 2.4)) * 24
    for a in ((0, 9) if n % 4 == 2 else (0,)):
        if a <= d < a + 7:
            return 1 if a + 1 <= d < a + 3 else .5
    return 0


def telling(t, tellen):
    """Hoeveel tellen er op tijd t voorbij zijn (met breuken ertussen); voor de eerste en na de laatste tel loopt hij even snel door."""
    n = len(tellen)
    if t < tellen[0]:
        return (t - tellen[0]) / (tellen[1] - tellen[0])
    if t >= tellen[-1]:
        return n - 1 + (t - tellen[-1]) / ((tellen[-1] - tellen[0]) / (n - 1))
    i = bisect.bisect_right(tellen, t) - 1
    return i + (t - tellen[i]) / (tellen[i + 1] - tellen[i])


def leven(p, t, tempo=1.0, kracht=1.0, tellen=None, zwiep=True):
    """Meeveren op de maat en af en toe knipperen (tempo = tellen per seconde, kracht = hoe sterk hij veert).
    tellen: tijden van de tellen in de muziek; op elke tel zakt hij door zijn knieën, een beeld eerder dan het geluid."""
    p, b, k = dict(p), telling(t + .04, tellen) if tellen else t * tempo, kracht
    p['rek'] *= 1 - .014 * k * (math.cos(2 * math.pi * b) + .3)
    if zwiep:                                          # zonder hoedveer(): een vaste zwiep
        p['veer'] += 4 * k * math.sin(2 * math.pi * b - 1)
    r, h = p['romp'], p['hoofd']
    p['romp'] = (r[0], r[1] + 1.4 * k * math.sin(math.pi * b), r[2])
    p['hoofd'] = (h[0], h[1] - 2 * k * math.sin(math.pi * b - .4), h[2])
    k = knippert(t)
    if k:
        o = p['knip'] if isinstance(p['knip'], tuple) else (p['knip'],) * 2
        p['knip'] = tuple(max(k, x) for x in o)
    x, z = p['kijk']
    n = int(t / 1.9)                                   # af en toe een klein sprongetje met de ogen, dan leeft hij ook als hij stilstaat
    if abs(x) + abs(z) < .1 and n % 2 and t % 1.9 < .8:
        p['kijk'] = ((.32, -.32, .22)[n % 3], (0., .1, .25)[n % 3])
    return p


def hoedveer(houdingen, stap, slag=1.7, demping=.2, grens=26.):
    """De veer op zijn hoed beweegt niet zelf, maar wordt meegesleept: hij blijft achter als het hoofd draait, zwiept door als het stopt en
    deint daarna uit. houdingen: alle houdingen achter elkaar, stap = seconden ertussen. Geeft per houding de uitwijking in graden.
    slag = keer per seconde dat de losse veer heen en weer gaat, demping = hoe snel hij uitdeint (0-1)."""
    kanteling = [p['hoofd'][1] + 1.6 * p['romp'][1] + p['kantel'] for p in houdingen]
    hoogte = [1.8 * p['rek'] + p['pos'][2] for p in houdingen]
    w, fijn = 2 * math.pi * slag, 4                                  # in vier kleine stapjes per beeld, dan blijft de som rustig
    h, x, snel, uit = stap / fijn, 0., 0., []
    laatste = len(houdingen) - 1
    for i in range(len(houdingen)):
        a, c = max(0, i - 1), min(laatste, i + 1)
        duw = -1.7 * (kanteling[c] - 2 * kanteling[i] + kanteling[a]) / stap ** 2 + 170 * (hoogte[c] - 2 * hoogte[i] + hoogte[a]) / stap ** 2
        for _ in range(fijn):
            snel += h * (duw - w * w * x - 2 * demping * w * snel)
            x += h * snel
        uit.append(grens * math.tanh(x / grens))                     # nooit verder dan de veer kan buigen
    return uit


GROET = 1.15          # seconden dat de groet duurt


def hoedgroet(p, u, rustig=False):
    """De groet bij "Hawidere!" (Habe die Ehre): hand op het hart, een buiging, en de hoed wipt even van zijn hoofd.
    u = seconden sinds het woord begint. Geen hand aan de hoedrand: dat is met zijn korte armen bijna een gestrekte arm.
    rustig: alleen de buiging, voor een ernstige film."""
    if not -.22 < u < GROET + .25:
        return p
    p = dict(p)
    rek_op = math.exp(-((u + .06) / .08) ** 2)                           # aanloop: even omhoog
    w = zacht((u + .16) / .26) * zacht((GROET + .22 - u) / .34)          # hand op het hart
    buig = zacht((u - .02) / .22) * zacht((GROET - .02 - u) / .36)
    for k, v in (('L', (.09, -.29, 1.07)), ('R', HEUP['R']), ('romp', (0, 0, 0)), ('hoofd', (0, 0, 0)), ('kijk', (0, .4)), ('mond', LACH)):
        p[k] = _meng(p[k], v, w)
    for k in ('tL', 'pL', 'wL', 'golf'):
        p[k] = p.get(k, 0) * (1 - w)
    r, h = p['romp'], p['hoofd']
    p['romp'] = (r[0] + 9 * buig - 3 * rek_op, r[1], r[2])
    p['hoofd'] = (h[0] + 7 * buig - 5 * rek_op, h[1], h[2])
    p['rek'] *= 1 + .02 * rek_op - .03 * buig
    if w > .3:                                                           # niet knipperen: een halfdicht oog lijkt in een buiging boos
        p['knip'] = 0
    if not rustig:
        a = (u - .12) / .62                                              # de hoed wipt op, hangt even en ploft terug
        if 0 < a < 1:
            boog = (4 * a * (1 - a)) ** .7
            p['hoedop'] += .15 * boog
            p['hoed'] = p.get('hoed', 0) + 13 * math.sin(2 * math.pi * a) * boog ** .5
        d = u - .74
        if d > 0:                                                        # landing: hoofd en wenkbrauwen veren na
            p['rek'] *= 1 - .025 * math.exp(-9 * d) * math.cos(16 * d)
            p['hoed'] = p.get('hoed', 0) + 5 * math.exp(-7 * d) * math.sin(20 * d)
        p['verr'] = max(p['verr'], .9 * zacht((u - .05) / .15) * zacht((1.0 - u) / .3))
    return p


SCHOUDER, ARMLENGTE, GEBOGEN, JUICHEN = (.24, 0., 1.24), .515, .36, .43


def wuif(p, t):
    """Wuiven: de hand gaat naast het hoofd heen en weer, met gebogen elleboog."""
    p = dict(p)
    g = p.pop('golf', 0)
    if g:
        u = math.sin(2 * math.pi * 1.9 * t)
        x, y, z = p['L']
        p['L'], p['pL'] = (x + .055 * g * u, y, z - .015 * g * abs(u)), p['pL'] + 16 * g * u
    return p


def veilige_armen(p):
    """Gaat één hand omhoog, dan blijft die elleboog gebogen. Bij juichen met
    twee armen boven de schouders mag het iets ruimer (niet opzij op schouderhoogte), maar ook daar nooit gestrekt: in een dichtbij-shot kan één arm buiten beeld vallen."""
    p = dict(p)
    op = {k: zacht((p[k][2] - 1.02) / .12) for k in 'LR'}              # 0 = onder de schouder, 1 = geheven
    nieuw = {}
    for k, ander, kant in (('L', 'R', 1), ('R', 'L', -1)):
        samen = op[ander] * zacht((min(p['L'][2], p['R'][2]) - 1.36) / .12) * zacht(1 - (abs(p['L'][2] - p['R'][2]) - .10) / .15)
        grens = ARMLENGTE - (ARMLENGTE - GEBOGEN - (JUICHEN - GEBOGEN) * samen) * op[k]
        s = (kant * SCHOUDER[0], SCHOUDER[1], SCHOUDER[2])
        d = [a - b for a, b in zip(p[k], s)]
        n = math.sqrt(sum(v * v for v in d))
        nieuw[k] = tuple(b + v * grens / n for b, v in zip(s, d)) if op[k] > 0 and n > grens else p[k]
    p.update(nieuw)
    return p


def nadruk(p, t, accenten):
    """Kleine beweging op de woorden met kracht: eerst iets omhoog, dan een knikje, wenkbrauwen op en de handen slaan de maat."""
    for t0, k in accenten:
        d = t - t0
        if not -.16 < d < .6:
            continue
        op = math.exp(-((d + .05) / .06) ** 2)                       # aanloop vlak voor het woord
        neer = math.exp(-((d - .10) / .09) ** 2)                     # de klap op het woord
        na = math.exp(-((d - .24) / .16) ** 2)
        p = dict(p)
        h = p['hoofd']
        p['hoofd'] = (h[0] - 4 * k * op + 7 * k * neer, h[1], h[2])
        p['rek'] *= 1 + .010 * k * op - .016 * k * neer
        p['verr'] = min(1, p['verr'] + .8 * k * max(op, neer, na))
        for a in 'LR':
            x, y, z = p[a]
            if y < -.2:                                              # alleen een hand die al voor hem hangt, niet op de heup
                p[a] = (x, y - .03 * k * neer, z + .035 * k * op - .05 * k * neer)
    return p
