"""In een lange zin een shot dichterbij: "dichtbij": "auto" in het json-bestand.

Met een kaartje in beeld blijft de camera ver weg, en omdat bijna elke zin een kaartje heeft gebeurde dat de hele film. Duurt een zin lang,
dan is het kaartje er alleen nog in het deel van de zin waar het over gaat; in het andere deel springt de camera naar Onkels gezicht.
Gaat het kaartje over het begin, dan komt het gezicht erna; gaat het over het eind, dan springt het kaartje pas in beeld als hij het zegt.
Past het kaartje bij allebei even goed of bij geen van beide, dan blijft alles zoals het was. De wissel valt op een komma, een punt of een "en".
Hooguit twee keer per film, nooit in de eerste of laatste zin, niet tijdens een clipje, een keuzekaartje of het bezoek van de vogel. Een brede
houding of wijzen naar een kaartje dat er dan niet is, wordt gewoon vertellen. Zonder de sleutel verandert er niets."""
import re

LANG, KAART, KORT, MAX = 5.4, 2.6, 1.9, 5.2          # seconden: de zin, het kaartje minstens, het shot minstens en hooguit
ZOOM, TOP, KEREN = 1.55, .305, 2                     # TOP = waar de punt van de hoed komt, net onder het bord
# woorden in de zin die bij de tekening horen, naast de woorden die op het kaartje zelf staan
BIJ = dict(mok=r'\bdrank\w*|\bthee\b|\bwijn\b', thermometer=r'-?\d+ ?°', stolp=r'\w*restaurant\w*|\w*keuken\b|\w*menu\w*|\w*diner\w*|\w*hauben\w*', ontbijt=r'\w*ontbijt\w*', helm=r'\w*helm\w*', gondel=r'\w*gondel\w*|\w*cabine\w*', fakkels=r'\w*fakkel\w*', noodset=r'\w*pieper\w*|\bsonde\b|\bschep\b', bad=r'\w*bad(?:en)?\b|\w*pools?\b|zwem\w*|\w*spa\b', sauna=r'\w*sauna\S*', klok=r'\buur\b', kalender=r'\b(?:jan|feb|mrt|maart|apr|dec|nov)\w*', lift=r'\w*lift\w*|\w*bahn\b',
           huis=r'\bhotel\b|\w*huis\b|\bhut\b', pizza=r'\w*pizza\S*', vuurwerk=r'\w*vuurwerk\w*', drones=r'\w*drone\w*', muziek=r'\w*muziek\w*|\bdj\b|\bband\b|concert\w*',
           slee=r'\w*rodel\w*|\bslee\w*', status=r'\bopen\b|\bdicht\b|gesloten|in bedrijf', ski=r"\bski's\b", nacht=r'nachtski\w*', kamer=r'\w*kamers?\b|\w*suites?\b',
           markt=r'\w*markt\w*', burger=r'\w*burgers?\b', pan=r'\bpan\b|kaiserschmarrn', skipas=r'\w*skipas\w*|\w*tickets?\b', skibus=r'\w*bus(?:sen)?\b',
           telefoon=r'\bbel\w*|\w*nummer\b', mensen=r'\bskiërs\b|\bmensen\b', beker=r'\w*beker\w*|wedstrijd\w*', racket=r'\w*racket\w*', piste=r'\bpistes?\b')
KLEIN = {'met', 'van', 'het', 'een', 'der', 'den', 'op', 'en', 'in', 'de', 'tot', 'uur', 'elke', 'dag', 'aan', 'bij', 'echt', 'per'}


def _naden(o):
    """Tijden (begin van een woord) waar Onkel even adem haalt, uit de woordtijden van de stem."""
    S = o.get('stem')
    uit = []
    for z in [S] if isinstance(S, dict) else S or []:
        W = z.get('woorden')
        if isinstance(W, list):
            uit += [(z.get('van', 0) + b[0], b[0] - a[0] - a[1]) for a, b in zip(W, W[1:])]
    return uit


def _past_bij(p, tekst):
    """Hoeveel woorden van dit stuk zin horen bij het kaartje?"""
    tekst = tekst.lower()
    n = len(re.findall(BIJ.get(p.get('prent'), r'(?!)'), tekst))
    waarde = re.findall(r'[\w.,:]*\w', str(p.get('waarde', '')).lower())
    for w in waarde + re.findall(r'[\w.,:]*\w', f"{p.get('bij', '')} {p.get('naam', '')}".lower()):
        if w not in KLEIN and (len(w) > 2 or w.isdigit()):      # een getal dat groot op het kaartje staat telt het zwaarst
            n += (3 if w in waarde and w[0].isdigit() else 1) * bool(re.search(r'(?<![\w.,])' + re.escape(w) + r'(?!\w)' if w[0].isdigit() else re.escape(w[:7]), tekst))
    return n


def _knippen(l, einde, naden):
    """[(moment, eerste deel, tweede deel, straf)]: waar de zin in tweeën kan."""
    w, van, kan = l['tekst'].split(), l.get('van', 0), []
    tot = sum(map(len, w))
    for i in range(2, len(w) - 1):
        komma = re.search(r'[.,:;!?]$', w[i - 1])
        if not komma and w[i] not in ('en', 'maar', 'want') or w[i - 1].endswith('-'):
            continue
        t = van + (einde - van) * sum(map(len, w[:i])) / tot
        n = min(naden, key=lambda q: abs(q[0] - t) - 1.5 * min(.4, q[1]), default=None)
        if n and abs(n[0] - t) < .7:
            t = n[0] - .04                             # op het woord dat hij dan net begint
        kan.append((round(t * 12) / 12, ' '.join(w[:i]), ' '.join(w[i:]), 0 if komma else 1.))
    return kan


def _smal(H_, a, e, breed, naam):
    """Tijdens het shot geen brede houding of wijzen naar een kaartje dat er niet is: dan vertelt hij gewoon."""
    uit = []
    for (t, p), eind in zip(H_, [q[0] for q in H_[1:]] + [1e9]):
        if naam(p) not in breed or t >= e - .3 or eind <= a + .05:
            uit.append([t, p])
            continue
        if t < a - .3:
            uit.append([t, p])
        uit.append([max(t, a) if t < a - .3 else t, 'trots' if uit and naam(uit[-1][1]) == 'vertel' else 'vertel'])
        if eind > e + .8:
            uit.append([e, p])
    return uit


def _shots(S, a, e, nieuw):
    """Het nieuwe shot van a tot e tussen de bestaande; daarna gaat het shot verder dat er dan hoort."""
    S = sorted(S or [dict(van=0., zoom=1.)], key=lambda s: s.get('van', 0))
    straks = [s for s in S if s.get('van', 0) <= e + 1e-6][-1]
    return [s for s in S if s.get('van', 0) < a - 1e-6] + [nieuw, {**straks, 'van': e}] + [s for s in S if s.get('van', 0) > e + 1e-6]


def plan(spec, breed=()):
    """Als laatste stap: de decors, de shots en de vogel staan dan al vast."""
    lagen, duur = spec.get('lagen', []), spec.get('duur', 0)
    O = [l for l in lagen if l['soort'] == 'onkel']
    if spec.get('dichtbij') != 'auto' or spec.get('regie') != 'auto' or spec.get('stijl') != 'jaren50' or len(O) != 1 or duur < 18 \
            or spec['_maat'][1] / spec['_maat'][0] < 1.6 or any(l['soort'] == 'kaart' for l in lagen):
        return spec
    o = O[0]
    x, y, h = o.get('x', .5), o.get('y', .95), o.get('hoogte', .62)
    if any(isinstance(v, list) for v in (x, y, h)) or o.get('van') or o.get('vast'):
        return spec                                    # hij loopt of houdt iets vast
    Z = sorted((l for l in lagen if l['soort'] == 'ondertitel'), key=lambda l: l.get('van', 0))
    bezet = [(l.get('van', 0), l.get('tot') or duur) for l in lagen if l['soort'] in ('clip', 'keuze', 'maatje')]
    prenten = [l for l in lagen if l['soort'] == 'prent']
    decors = spec.get('_decors') or [(0, spec)]
    bezet += [(s.get('van', 0), s.get('tot', duur)) for d, q in decors for s in q.get('shots', []) if s.get('zoom', 1.) > 1.1]
    hd = o.get('houding', 'sta')
    H_ = hd if isinstance(hd, list) else [[0, hd]]
    naam = lambda p: p if isinstance(p, str) else p.get('basis', 'eigen')
    naden, kan = _naden(o), []
    for n, l in list(enumerate(Z))[1:-1]:
        van, tot = round(l.get('van', 0) * 12) / 12, round((l.get('tot') or duur) * 12) / 12
        P = [p for p in prenten if p.get('van', 0) < tot - .1 and (p.get('tot') or duur) > van + .1]
        if tot - van < LANG or len(P) > 1 or P and (abs(P[0].get('van', 0) - van) > .3 or abs((P[0].get('tot') or duur) - tot) > .3):
            continue                                   # alleen als het kaartje bij precies deze zin hoort
        for t, een, twee, straf in _knippen(l, tot, naden):
            voor, na = (_past_bij(P[0], een), _past_bij(P[0], twee)) if P else (1, 0)
            for a, e, mag in ((t, tot, voor > na), (van, t, na > voor or not P)):
                if mag and KORT <= e - a <= MAX and tot - van - (e - a) >= KAART \
                        and not any(p < e - .05 and q > a + .05 for p, q in bezet) and not any(a + .3 < d < e - .3 for d, _ in decors):
                    kan.append((straf + abs(e - a - 3.) - .3 * (tot - van), n, a, e, t, een, twee, l, P))
    gekozen = []
    for c in sorted(kan, key=lambda c: c[:3]):
        if len(gekozen) < KEREN and all(abs(c[1] - g[1]) > 1 for g in gekozen):
            gekozen.append(c)
    for _, _, a, e, t, een, twee, l, P in gekozen:
        o['houding'] = H_ = _smal(H_, a, e, breed, naam)
        eerst = e == t                                 # het gezicht eerst, dan het kaartje
        for p in P:
            p.update({'van': t} if eerst else {'tot': t})
        kolom = l.pop('_buiten_clip', {})
        naast_ = {**l, **kolom}
        midden = {k: v for k, v in l.items() if k not in ('x', 'y', 'breedte', 'regels', 'grootte')}
        midden['tekst'] = re.sub(r'(?<=\w)- (?!en\b|of\b)(?=\w)', '-', een if eerst else twee)      # naast Onkel kan een woord op zijn koppelteken zijn afgebroken
        naast_['tekst'] = twee if eerst else een
        delen = [{**midden, 'tot': t}, {**naast_, 'van': t}] if eerst else [{**naast_, 'tot': t}, {**midden, 'van': t}]
        for L in {id(q['lagen']): q['lagen'] for q in [spec] + [q for _, q in decors]}.values():
            i = next((i for i, m in enumerate(L) if m is l), None)
            if i is not None:
                L[i:i + 1] = delen
        shot = dict(van=a, zoom=ZOOM, naar=round(ZOOM * 1.05, 3), tot=e, x=round(x + (.42 - x) / ZOOM, 4), y=round(y - h - (TOP - .5) / ZOOM, 4))
        for q in [spec] + [q for _, q in decors if q is not spec]:       # overal gelijk: de tekeningen van Onkel worden per film gemaakt, niet per decor
            q['shots'] = _shots(q.get('shots'), a, e, shot)
        spec.setdefault('_dichtbij', []).append((a, e))
    return spec
