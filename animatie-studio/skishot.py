"""Laat Onkel echt skiën als het verhaal over skiën gaat: "clips": "auto" zet één vooraf getekend clipje (laag "clip") in de film.

Gekozen wordt de zin die het duidelijkst over een afdaling of piste gaat; nooit de eerste of de laatste. Is de zin langer dan het clipje, dan
staat Onkel er het andere deel gewoon bij. Een kaartje bij die zin maakt plaats: het blijft staan zolang Onkel in beeld is, en een kaartje
met alleen ski's of een piste vervalt. Niets gebeurt er bij een ernstig bericht, in het weerbericht, 's nachts (behalve bij nachtskiën),
of als de zin zegt dat iets niet mag of dicht is. Staat er al een clipje in het bestand, dan verandert er niets."""
import re
import zlib

import maatje

SKI = [(3, r'\w*afdaling(?:en)?\b|\bskiën\b|\bskiet?\b|\bafski\w*|\bcarv\w*|zwarte piste|blauwe pistes?|rode pistes?|ski-?in\b|ski in\b|\bnachtski\w*'),
       (2, r'\bpistes?\b|pistekilometers?|skipiste\w*|\bhelling\b|hoogtemeters'), (3, r'stoeltjeslift\w*')]
NIET = (r'\bniet\b|\bgeen\b|\bnooit\b|buiten de|\bnaast\b|verla[ta]|\bdicht\b|gesloten|verbod|verboden|risico|\bgevaar|rodel|\bslee|loipe|langlauf|te voet|lopen langs|'
        r'\bbots|\bval(?:len|t)?\b|stilsta|klim|snowboard|snowpark|schans|toernooi|wereldbeker|wedstrijd|\bna (?:het|een dag) (?:skiën|piste)|vroeger|nog in voorbereiding|tournee')
WELK = [('lift_stoel', r'stoeltjeslift'), ('ski_steil', r'\bzwarte?\b|\bsteil|\bprocent\b|\d\s*%'), ('ski_bos', r'\bbos\b|\bbomen\b|\bbossen\b'),
        ('ski_rustig', r'blauwe?\b|\bbrede?\b|rustig|beginner|gezin|familie|kinderen|gemarkeerd')]
LANG, KORT, KAART = 5.9, 2.8, 2.6                      # seconden: het clipje, het kortste shot, en hoe lang een kaartje minstens te zien is
WEG = ('ski', 'piste', 'helling')                     # kaartjes die hetzelfde laten zien als het clipje


def plan(spec):
    lagen, duur = spec.get('lagen', []), spec.get('duur', 0)
    if spec.get('clips') != 'auto' or spec.get('stijl') != 'jaren50' or duur < 18 or sum(l['soort'] == 'onkel' for l in lagen) != 1 or any(l['soort'] in ('clip', 'kaart') for l in lagen):
        return spec
    Z = sorted((l for l in lagen if l['soort'] == 'ondertitel'), key=lambda l: l.get('van', 0))
    alles = ' '.join(f"{l.get('kop', '')} {l.get('tekst', '')}" for l in lagen if l['soort'] in ('bord', 'ondertitel'))
    nacht = bool(spec.get('nacht'))
    if re.search(maatje.ERNST, alles, re.I) or nacht and not re.search(r'nachtski|nachtpiste|avondski', alles, re.I):
        return spec
    kan = []
    for n, z in enumerate(Z[1:-1]):
        van, tot, tekst = z.get('van', 0), z.get('tot') or duur, z['tekst']
        punten = sum(p for p, w in SKI if re.search(w, tekst, re.I))
        if not punten or re.search(NIET, tekst, re.I) or tot - van < KORT:
            continue
        kaarten = [l for l in lagen if l['soort'] == 'prent' and l.get('van', 0) < tot - .1 and (l.get('tot') or duur) > van + .1]
        blijft = [l for l in kaarten if l['prent'] not in WEG]
        woord = next(m.start() for _, w in SKI for m in [re.search(w, tekst, re.I)] if m) / len(tekst)
        if not blijft and tot - van <= LANG / .86:
            a, b = van, tot                            # het hele zinnetje
        elif woord < .4 and tot - van >= KORT + KAART:
            a, b = van, min(van + LANG, tot - KAART)   # eerst skiën, dan Onkel weer
        elif tot - van >= KORT + KAART:
            a, b = max(van + KAART, tot - LANG), tot
        else:
            continue
        kan.append((punten - .5 * bool(blijft), -n, a, b, tekst, kaarten))
    if not kan:
        return spec
    _, _, a, b, tekst, kaarten = max(kan, key=lambda k: k[:2])
    naam = 'ski_nacht' if nacht or re.search('nachtski', tekst, re.I) else next((c for c, w in WELK if re.search(w, tekst, re.I)), 'ski_steil' if re.search(r'\bzwarte piste|\bsteil', alles, re.I) else ('ski_voor', 'ski_achter')[zlib.crc32(alles.encode()) % 2])
    for l in kaarten:
        voor, na = a - l.get('van', 0), (l.get('tot') or duur) - b
        if l['prent'] in WEG and max(voor, na) < KAART:
            lagen.remove(l)
        elif voor >= na:
            l['tot'] = a
        else:
            l['van'] = b
    lagen.append(dict(soort='clip', naam=naam, van=round(a, 3), tot=round(b, 3)))
    return spec
