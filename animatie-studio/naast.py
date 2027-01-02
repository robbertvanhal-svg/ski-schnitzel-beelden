"""Ondertitel naast Onkel in plaats van over zijn handen en broek: "ondertitelplek": "naast" in het json-bestand.

Onkel gaat iets naar links en de zin staat rechts van hem, onder het bord of de prent, in hooguit vier korte regels.
Tijdens een clipje (dan is Onkel zelf niet in beeld) blijft de zin gewoon in het midden staan. Heeft een zin een woord dat
te lang is voor de smalle kolom (en geen koppelteken om af te breken), dan blijft die zin ook in het midden. Zonder de sleutel verandert er niets."""
import os
import re

from PIL import ImageFont

import teken as T

ONKEL_X = .26                # zijn plek als er tekst naast hem staat
ZOOM = 1.16                  # dichterbij mag de camera dan niet komen, anders schuift zijn elleboog onder de tekst
KOLOM = dict(x=.685, y=.825, breedte=.42, regels=4)
MATEN = (.055, .050)         # letterhoogte, als deel van de breedte
KLEIN = .046                 # op een tekstballon mag een zin met een heel lang woord nog iets kleiner, liever dan over zijn buik


def _past(tekst, sz, breed):
    """Geen regel met een woord dat breder is dan de kolom."""
    f = ImageFont.truetype(os.path.join(T.FONTS, T.TEKST), sz)
    return all(f.getlength(r) <= breed for r in T.regels(tekst, T.TEKST, sz, breed))


def _splits(tekst, sz, breed):
    """Een te breed woord met een koppelteken mag daar afbreken: "Schartenkogel-" / "Express"."""
    return ' '.join(w if _past(w, sz, breed) else re.sub(r'(?<=[^\W\d_])-(?=[^\W\d_])', '- ', w) for w in tekst.split(' '))


def plan(spec):
    if spec.get('ondertitelplek') != 'naast':
        return spec
    W, H = spec['_maat']
    lagen = spec.get('lagen', [])
    O = [l for l in lagen if l['soort'] == 'onkel']
    if H / W < 1.6 or len(O) != 1 or any(isinstance(O[0].get(k), list) for k in 'xy') or O[0].get('hoogte', .62) > .5 or O[0].get('x', .5) > .4:
        return spec                                    # alleen de gewone opstelling: staand beeld, één Onkel links die stilstaat
    clips = [(l.get('van', 0), l.get('tot') or 1e9) for l in lagen if l['soort'] == 'clip']
    raak = False
    for l in lagen:
        if l['soort'] != 'ondertitel' or 'x' in l or l.get('vrij'):
            continue
        van, tot = l.get('van', 0), l.get('tot') or spec.get('duur', 1e9)
        ski = sum(max(0, min(tot, b) - max(van, a)) for a, b in clips)
        if ski > tot - van - .3:
            continue
        breed = KOLOM['breedte'] * W
        kan = next(((m, x) for m in MATEN + ((KLEIN,) if spec.get('tekstballon') else ()) for x in [_splits(l['tekst'], int(m * W), breed)] if _past(x, int(m * W), breed)), None)
        if kan:
            kolom = dict(KOLOM, grootte=kan[0], tekst=kan[1])
            l.update({'_buiten_clip': kolom} if ski > .1 else kolom)          # deels tijdens een clipje: daar in het midden, daarna naast Onkel
            raak = True
    if raak:
        O[0]['x'] = min(O[0].get('x', .5), ONKEL_X)
        spec['_naast'] = ZOOM
    return spec
