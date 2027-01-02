"""Vult ontbrekende prentjes aan: "aanvullen": "auto" naast "regie": "auto" (vanzelf aan als er al een "opkomst" in het bestand staat).

Staat er bij een zin in het midden van de film geen prentje of clipje, en gaat die zin over iets waar een tekening van bestaat, dan komt die erbij.
De tekst op het kaartje is altijd een woord of een getal uit de zin zelf, nooit iets nieuws. Hooguit MAX kaartjes per film, elk kaartje één keer,
niet in de eerste of de laatste zin, niet bij "geen" of "zonder", niet in het weerbericht en niet in een film over gevaar. "aanvullen": false zet het uit."""
import re

import maatje as Mj

MAX, KORTST, KORT = 4, 3., 2.                           # kaartjes per film; zo lang (seconden) moet de zin minstens duren; een kleur of een getal lees je sneller
GRAAD = r'(?<![\d.,])(-?\d{1,3}) ?°(?: ?C)?'
# van bijzonder naar gewoon: (wat hij zegt, prentje, waarde). Zonder waarde komt alleen het woord onder de tekening.
REGELS = [
    (r'gl[üu]hwein', 'mok', 'glühwein'), (r'jagertee', 'mok', 'jagertee'), (r'(?:warme )?chocolademelk', 'mok', 'chocolade'), (r'punch', 'mok', 'glühwein'),
    (r'\w*pizza', 'pizza', ''), (r'kaiserschmarrn', 'pan', ''), (r'\w*burgers?', 'burger', ''),
    (r'(?:infinity-)?(?:buiten|binnen|zwem)bad(?:en)?|infinity-(?:buitenbad|pool)|\w*whirlpools?', 'bad', ''), (r'\w*sauna', 'sauna', ''),
    (r'fakkel(?:tocht|afdaling|show)?', 'fakkels', ''), (r'droneshow', 'drones', ''), (r'\w*vuurwerk', 'vuurwerk', ''),
    (r'(?:rodel|slee)(?:baan|en|ën|tocht)?', 'slee', ''), (r'(?:kerst|advents|boeren)markt', 'markt', ''), (r'nachtski[ëe]n|nachtpiste', 'nacht', ''),
    (r'(?:ski)?helm(?:en|plicht)?', 'helm', ''), (r'skibus(?:sen)?', 'skibus', ''), (r'skipas(?:sen)?', 'skipas', ''),
    (r'ontbijt(?:buffet)?', 'ontbijt', ''), (r'restaurant|haubenkeuken|(?:\w+gangen)?menu|diner', 'stolp', ''),
    (r'(?:hotel)?kamers?|suites?', 'kamer', ''), (r'snowpark|funpark', 'snowpark', ''), (r'stoeltjeslift(?:en)?', 'lift', ''), (r'gondel(?:lift|baan)?|cabinelift', 'gondel', ''),
    (r'live ?muziek|blaaskapel|\w*concert|(?:live)?band', 'muziek', ''),
]


def _sneeuw(t):
    """Berg en dal in één zin: de meetlat met allebei de getallen."""
    b, d = (re.search(r'(\d{1,3}) ?cm (?:sneeuw )?' + w, t, re.I) for w in (r'(?:op de|bij de) (?:berg|top)', r'in het dal'))
    if b and d and int(d[1]) < int(b[1]):
        return dict(prent='sneeuw', waarde=f'{d[1]} tot {b[1]} cm', bij='van dal tot berg')


def _piste(t):
    """Hoe steil, hoeveel hoogtemeters, of welke kleur: het kaartje met precies dat getal of die kleur."""
    procent = re.search(r'(?<![\d.,])(\d{1,3}(?:,\d)?) ?(?:%|procent)', t)
    kleur = re.match(r'(?:en )?(blauw|rood|zwart)(?= (?:betekent|gaat|is|heeft|heet|mag)\b)', t, re.I) or re.search(r'\b(blauw|rood|rode|zwart)e? pistes?\b', t, re.I)
    if kleur and not re.search(r'\b(?:geen|zonder|niet)\b', t[:kleur.start()], re.I) and len(set(re.findall(r'\b(blauw|ro(?:od|de)|zwart)', t.lower()))) == 1:
        k = {'rode': 'rood'}.get(kleur[1].lower(), kleur[1].lower())
        tot = re.search(r'\btot (\d{1,3} ?(?:%|procent))', t)
        return dict(prent='piste', kleur=k, waarde='', bij=f'tot {tot[1]}' if tot else k)
    if procent and re.search(r'\b(?:helling|steil\w*)\b', t, re.I) and 5 <= float(procent[1].replace(',', '.')) <= 130:
        return dict(prent='helling', waarde=procent[1], bij='helling' if 'helling' in t else 'steil')
    hm = re.search(r'(?<![\d.,])(\d{1,2}\.\d{3}|\d{2,4}) hoogtemeters', t)
    af = re.search(r'\bstart op (\d\.\d{3}) meter,? (?:en )?(?:de )?finish op (\d\.\d{3}|\d{3}) meter', t, re.I)
    if af and float(af[1].replace('.', '')) > float(af[2].replace('.', '')):
        return dict(prent='hoogte', waarde=f'{af[1]} - {af[2]}', bij=f'{hm[1]} hoogtemeters' if hm else 'start en finish')
    if hm:
        return dict(prent='getal', waarde=hm[1], bij='hoogtemeters')


def kies(tekst):
    """Het kaartje bij deze zin, of None."""
    s = _sneeuw(tekst)
    if s:
        return s
    s = _piste(tekst)
    if s:
        return s
    for woord, prent, waarde in REGELS:
        m = re.search(r'(?<![\w@-])(?:' + woord + r')(?![\w-])', tekst, re.I)
        if m and not re.search(r'\b(?:geen|zonder|niet)(?: [\w-]+){0,2} $', tekst[:m.start()], re.I):
            return dict(prent=prent, bij=m[0][0].lower() + m[0][1:], **({'waarde': waarde} if waarde else {}))
    g = re.findall(GRAAD, tekst)
    if g:
        return dict(prent='thermometer', waarde=f'{g[0]}°', bij='')


def plan(spec):
    wens, lagen = spec.get('aanvullen', 'auto' if spec.get('opkomst') else None), spec.get('lagen', [])
    if not wens or spec.get('regie') != 'auto' or spec.get('stijl') != 'jaren50' or any(l['soort'] == 'kaart' for l in lagen):
        return spec
    if re.search(Mj.ERNST, ' '.join(str(l.get(k, '')) for l in lagen for k in ('kop', 'tekst')), re.I):
        return spec
    Z = sorted((l for l in lagen if l['soort'] == 'ondertitel'), key=lambda l: l.get('van', 0))
    P = [l for l in lagen if l['soort'] == 'prent']
    for z in Z[1:-1]:
        van, tot = z.get('van', 0), z.get('tot') or spec.get('duur', 0)
        if len(P) >= MAX or tot - van < KORT or any(l['soort'] in ('prent', 'clip', 'keuze', 'kaart') and l.get('van', 0) < tot - .3 and (l.get('tot') or 1e9) > van + .3 for l in lagen):
            continue
        k = kies(z.get('tekst', ''))
        if k and tot - van < KORTST and k['prent'] not in ('piste', 'helling', 'getal', 'hoogte'):
            continue
        if k and not any((p['prent'], p.get('waarde', ''), p.get('kleur')) == (k['prent'], k.get('waarde', ''), k.get('kleur')) for p in P):
            k = {'soort': 'prent', **k, 'van': van, 'tot': tot, '_aangevuld': True}
            P.append(k)
            lagen.insert(max(i for i, l in enumerate(lagen) if l['soort'] in ('bord', 'prent')) + 1, k)
    return spec
