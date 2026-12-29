"""Meer plekken in één film: "plekken": "auto" naast "regie": "auto" (maak.py zet het om naar "decors").

Bij elk bord kijkt dit naar kop, tekst, prentje en ondertitel en kiest het geschilderde decor dat erbij past: eten = binnen in de hut,
lift = dalstation, afdaling = piste. Past er niets, dan blijft Onkel waar hij is;
past er in de hele film niets, dan gaat hij halverwege naar een plek in de buurt. De film begint en eindigt op de plek uit
"achtergrond". Staat er al "decors" in het bestand, dan verandert er niets.
In het weerbericht ("weerbeeld": true met een kaart) loopt hij vanzelf rond: om de twee plaatsen een ander decor, begin en slot op de plek uit
"achtergrond"; "plekken": false zet dat uit. Het zijn getekende plekken in het algemeen, geen beeld van die plaats zelf.
"plekken": ["bergtop", null, "piste"] zegt per bord zelf waar hij staat (null = blijf staan).
"""
import re

# van bijzonder naar gewoon: de eerste die past telt. Alleen decors zonder naam erop.
WOORDEN = [
    ('berghut_bar', r'\bbar\b|après|apres|glühwein|gluhwein|\bbier|jagertee|\bdisco|\bdj\b'),
    ('skihut_binnen', r'keuken|\beten\b|gerecht|menu|schnitzel|strudel|kaiserschmarrn|soep|ontbijt|restaurant|knödel|kaas|\bstube\b|gebak|chocolademelk'),
    ('berghut_kachel', r'kachel|open haard|gezellig|familiehotel|familiebedrijf|sauna|wellness'),
    ('slaapkamer', r'\bkamers?\b|suite|\bbed(den)?\b|overnacht|slapen|appartement'),
    ('dalstation_leeg', r'\w*bahn\b|gondel|stoeltjeslift|cabinelift|dalstation|parkeren|\bliften?\b|skipas'),
    ('loipe', r'loipe|langlauf|rodel|\bslee\b|winterwandel'),
    ('piste', r'\bpistes?\b|skipiste|nachtpiste|afdaling|kilometer lang|hoogtemeter|carve|\bhelling\b|steil'),
    ('bergdorp', r'\bdorp|kerk|\bmarkt|\bplein\b|evenement|tournee|optocht|\bin [A-Z][a-zäöüß]+, (?:Tirol|Vorarlberg|Salzburg|Steiermark|Karinthië)'),
    ('bergtop', r'bergtop|\btop\b|gletsjer|uitzicht|panorama|hoogste punt|op \d[\d.]* meter'),
]
# past er in de hele film niets, dan gaat hij halverwege naar een plek in de buurt
BUUR = {'bergtop': 'piste', 'piste': 'bergtop', 'loipe': 'bergdorp', 'bergdorp': 'skihut_buiten_leeg', 'dalstation_leeg': 'piste', 'skihut_buiten_leeg': 'bergdorp',
        'berghut_buiten': 'bergtop', 'berghut_avond': 'berghut_bar', 'berghut_deur': 'berghut_kachel', 'skihut_deur_leeg': 'skihut_binnen'}
RAMEN = ('loipe', 'bergdorp', 'skihut_buiten_leeg', 'dalstation_leeg')      # 's nachts alleen buiten, waar licht uit de ramen valt
KORTST = 5.                                                                  # seconden dat hij minstens op één plek blijft


def tekst_bij(lagen, van, tot):
    """Alles wat in dit stuk te lezen is, eerst het bord en het prentje, dan de ondertitel."""
    samen = lambda l: min(l.get('tot') or tot, tot) - max(l.get('van', 0), van)      # hoe lang hij in dit stuk in beeld is
    L = [l for l in lagen if l['soort'] in ('bord', 'prent', 'ondertitel') and samen(l) > min(1.5, (tot - van) / 2)]
    lees = lambda s, *k: ' '.join(str(l.get(q, '')) for l in L if l['soort'] in s for q in k)
    return re.sub(r'@[\w.]+', '', lees(('bord', 'prent'), 'kop', 'tekst', 'bij', 'prent')), re.sub(r'@[\w.]+', '', lees(('ondertitel',), 'tekst'))


def past(tekst):
    return next((naam for naam, w in WOORDEN if re.search(w, tekst, re.I)), None)


ROND = ('bergdorp', 'loipe', 'dalstation_leeg', 'bergtop', 'piste')          # het weerrondje, alles buiten


def weerrondje(spec, basis):
    """Om de twee plaatsen op de kaart een ander decor."""
    kaart = next((l for l in spec['lagen'] if l['soort'] == 'kaart' and l.get('licht') and l.get('pins')), None)
    if not kaart or basis.get('naam') not in ROND or spec.get('nacht'):
        return spec
    L = sorted(kaart['licht'])
    plaats = [t for t, i in L if 0 <= i < len(kaart['pins'])]
    if len(plaats) < 4:
        return spec
    D, keus = [dict(basis, van=0)], [n for n in ROND if n != basis['naam']]
    for n, t in enumerate(plaats[::2]):
        if n == 0 or t - D[-1]['van'] >= KORTST:
            D.append(dict(basis, naam=keus[(len(D) - 1) % len(keus)], van=t))
    slot = next((t for t, i in L if i < 0 and t > plaats[-1]), None)
    if slot is not None:
        if slot - D[-1]['van'] < KORTST and len(D) > 2:
            D.pop()
        D.append(dict(basis, van=slot))
    spec['decors'] = D
    return spec


def plekken(spec):
    wens = spec.get('plekken')
    lagen, a = spec.get('lagen', []), spec.get('achtergrond', '')
    basis = {'naam': a} if isinstance(a, str) else dict(a)
    if spec.get('decors') or spec.get('stijl') != 'jaren50':
        return spec
    if any(l['soort'] == 'kaart' for l in lagen):
        return weerrondje(spec, basis) if spec.get('weerbeeld') and wens is not False else spec
    if not wens:
        return spec
    borden = sorted((l for l in lagen if l['soort'] == 'bord' and l.get('tot')), key=lambda l: l.get('van', 0))
    if len(borden) < 3 or not basis.get('naam') or basis['naam'] == 'stralen':
        return spec
    D = [dict(basis, van=0)]
    for i, b in enumerate(borden):
        van, tot = b.get('van', 0), b['tot']
        if i in (0, len(borden) - 1):
            naam = basis['naam']                                             # begin en slot op dezelfde plek
        elif isinstance(wens, list):
            naam = (wens[i] if i < len(wens) else None) or D[-1]['naam']
        else:
            naam = next(filter(None, map(past, tekst_bij(lagen, van, tot))), None) or D[-1]['naam']
            if spec.get('nacht') and naam not in RAMEN:
                naam = D[-1]['naam']
        slot = i == len(borden) - 1
        if naam == D[-1]['naam'] or not slot and (van - D[-1]['van'] < KORTST or tot - van < KORTST - 1):
            continue
        d = dict(basis, naam=naam, van=van)
        D.append(d)
    ander = BUUR.get(basis['naam'])
    if len(D) == 1 and wens == 'auto' and len(borden) > 3 and ander and (not spec.get('nacht') or ander in RAMEN):
        D += [dict(basis, naam=ander, van=borden[len(borden) // 2 - 1]['van']), dict(basis, van=borden[-1]['van'])]
    if len(D) > 1:
        if spec.get('nacht') and spec.get('licht'):
            for d in D:
                d['licht'] = spec['licht']
        spec['decors'] = D
    return spec
