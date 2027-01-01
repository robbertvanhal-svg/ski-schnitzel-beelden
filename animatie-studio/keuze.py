"""De vraag aan het eind in beeld: "keuze": "auto" zet bij "Dus: sauna of buitenbad?" twee kaartjes naast Onkel, A en B, precies wanneer hij ze zegt.

De tekst komt letterlijk uit de laatste ondertitel, in dezelfde volgorde als in het bijschrift. Is de vraag niet in twee korte keuzes te delen,
dan komt er niets. Hangt er dan een bord met alleen "Bron", dan vraagt dat bord zelf om het antwoord en staat de bron er klein onder;
"slotbord": false laat het bord zoals het was. Zelf schrijven kan ook: "keuze": ["sauna", "buitenbad"]."""
import math
import re

import cv2
import numpy as np

import maatje
import prent as Pr
import teken as T

SLOT = ('Wat kies jij?', 'Zet A of B in de reacties!')      # het bord in de laatste zin
LANGST = 32                                            # tekens op een kaartje
BR, HG = 460, 190                                      # maat van een kaartje
PLEK = dict(x=.735, y=(.375, .500), breedte=.45)
_AF = [r'^(?:dus|en|maar|wat denken jullie|wat kies jij|help me)\b\s*[:,]?\s*', r'^(?:ski|kijk|ga|kies|neem|wil|zit|sta) (?:je|jij)(?: het)?(?: liefst| liever)? (?=in |op |met |bij |thuis )',
       r'^(?:liever|toch|nog)\s+', r'^(?:de|het|een)\s+']


def deel(tekst):
    """(A, B) uit de eerste vraag met "of" erin, of None."""
    for zin in re.findall(r'[^.!?…]*\?', tekst):
        s = zin.strip(' ?')
        s = re.sub(r'^.*:\s*', '', s)
        d = re.split(r',?\s+of\s+', s)
        if len(d) != 2:
            continue
        for w in _AF:
            d = [re.sub(w, '', x.strip(' ,'), flags=re.I) for x in d]
        if all(re.search(r'\w je liever$', x) for x in d):
            d = [x[:-10] for x in d]
        if any(re.search(r'\bjij\b', x) for x in d):
            continue
        if all(2 < len(x) <= LANGST for x in d):
            return tuple('Eén' + x[3:] if x.startswith('één') else x[0].upper() + x[1:] for x in d)
    return None


def _slot(l, kop, tekst):
    """Van het bronbord een slotbord maken; de bron blijft er klein onder staan."""
    bron, naam = l['tekst'].replace('\n', ' ').strip(), l.pop('tag', '')
    l.update(kop=kop, tekst=tekst, klein=(f'{naam} · ' if naam and naam.lower() not in bron.lower() else '') + 'Bron: ' + bron)


def _bronbord(spec, na):
    return [l for l in spec.get('lagen', []) if l['soort'] == 'bord' and re.fullmatch(r'bron(?:nen)?:?', str(l.get('kop', '')).strip(), re.I) and l.get('van', 0) > na and l.get('tekst')]


def onthoud(spec):
    """"onthoud": "Blijf op de gemarkeerde piste" (bij een pisteregel): de regel in één zin op het laatste bord, in plaats van alleen de bron."""
    if spec.get('onthoud') and spec.get('slotbord', True):
        for l in _bronbord(spec, spec.get('duur', 0) / 2):
            _slot(l, 'Onthoud', str(spec['onthoud']).strip())
    return spec


def plan(spec):
    wens, lagen = spec.get('keuze'), spec.get('lagen', [])
    if not wens or spec.get('stijl') != 'jaren50' or 'duur' not in spec:
        return spec
    O = [l for l in lagen if l['soort'] == 'onkel']
    Z = sorted((l for l in lagen if l['soort'] == 'ondertitel'), key=lambda l: l.get('van', 0))
    H = spec['_maat'][1] / spec['_maat'][0]
    if len(O) != 1 or not Z or H < 1.6 or isinstance(O[0].get('x', .5), list) or O[0].get('x', .5) > .4 or O[0].get('hoogte', .62) > .5 or any(l['soort'] == 'kaart' for l in lagen):
        return spec
    if re.search(maatje.ERNST, ' '.join(l['tekst'] for l in Z), re.I):
        return spec
    slot = Z[-1]
    van, tot = slot.get('van', 0), slot.get('tot') or spec['duur']
    ab = tuple(map(str, wens)) if isinstance(wens, (list, tuple)) and len(wens) == 2 else deel(slot['tekst'])
    S = O[0].get('stem')
    S = [S] if isinstance(S, dict) else S or []
    W = next((s['woorden'] for s in S if abs(s.get('van', 0) - van) < .6 and isinstance(s.get('woorden'), list)), None)
    if not ab or not W or any(l['soort'] in ('prent', 'clip') and (l.get('tot') or 1e9) > van + .1 for l in lagen):
        return spec
    kaal = [re.sub(r'\W', '', w).lower() for *_, w in W]
    if 'oder' not in kaal:
        return spec
    i = kaal.index('oder')
    begin = next((j for j in range(i) if kaal[j] not in ('also', 'und', 'na')), 0)
    t0 = S[[s.get('van', 0) for s in S].index(min((s.get('van', 0) for s in S), key=lambda v: abs(v - van)))].get('van', 0)
    a, b = t0 + W[begin][0], t0 + W[min(i + 1, len(W) - 1)][0]
    weg = tot - .5                                     # ze blijven staan, zodat de kijker kan kiezen
    for n, (t, tekst) in enumerate(((a, ab[0]), (b, ab[1]))):
        lagen.append(dict(soort='keuze', letter='AB'[n], tekst=tekst, x=PLEK['x'], y=PLEK['y'][n], breedte=PLEK['breedte'], van=round(max(.01, t), 3), tot=round(weg, 3), wiebel=round(b + .9 + .55 * n, 3)))
    if spec.get('slotbord', True):
        for l in _bronbord(spec, van - .6):
            _slot(l, *SLOT)
    return spec


def kaartje(l):
    def maak():
        S = Pr.S
        v = np.full((HG * S, BR * S, 3), Pr.PAPIER, np.uint8)
        kleur = Pr.ROOD if l['letter'] == 'A' else Pr.BLAUW
        cv2.rectangle(v, (0, 0), (118 * S, HG * S), kleur, -1)
        cv2.line(v, (118 * S, 0), (118 * S, HG * S), T.INKT, 6 * S, cv2.LINE_AA)
        Pr.schrift(v, l['letter'], 62, HG / 2, 118, (255, 250, 236), 90, 4)
        for sz in (54, 48, 42, 36):
            R = T.regels(l['tekst'], T.TEKST, sz * S, 306 * S)
            if len(R) <= 2:
                break
        for i, r in enumerate(R):
            Pr.schrift(v, r, 286, HG / 2 + (i - (len(R) - 1) / 2) * sz * 1.12, sz, breed=310)
        cv2.rectangle(v, (0, 0), (BR * S - 1, HG * S - 1), T.INKT, 14 * S)
        v = cv2.resize(v, (BR, HG), interpolation=cv2.INTER_AREA)
        k = np.zeros((HG + 9, BR + 9, 4), np.uint8)
        k[9:, 9:] = (0, 0, 0, 90)
        k[:HG, :BR, :3], k[:HG, :BR, 3] = v, 255
        return k
    return T.onthoud(('keuze', l['letter'], l['tekst']), maak)


def teken(fr, l, t, x, y, W, pop, film):
    r = -1.5 if l['letter'] == 'A' else 1.2
    z = 1.
    if film:                                           # om de beurt een duwtje: kies mij!
        u = (t - l['wiebel']) % 1.8
        if t > l['wiebel'] and u < .5:
            z = 1 + .05 * math.sin(math.pi * u / .5)
            r += 2.2 * math.sin(2 * math.pi * u / .5)
    T.plak(fr, kaartje(l), x, y, l['breedte'] * W / BR * pop * z, r)
