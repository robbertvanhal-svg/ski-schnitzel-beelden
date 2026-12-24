"""Schrijft de scènes (s*.json) en film.json van de Reiteralm-film (kerstdag). Alle tijden volgen de woorden van de ingesproken zinnen.

  python bouw.py                 daarna: python ../../animatie-studio/plak.py film.json <uit.mp4>
Opzet als extra/planai-2026/bouw.py: een zin kan over meer decors lopen, Deel knipt de stem op een pauze tussen twee woorden.
Zolang stem/ ontbreekt, rekent dit bestand met geschatte woordtijden en stilte (map proef/), om de beelden vast te bekijken.
"""
import json
import os
import subprocess

M = os.path.dirname(os.path.abspath(__file__))
OV = .30                                   # overvloeien tussen twee scènes
TAG = '@de.ski.schnitzel'
Z = {z['id']: z for z in json.load(open(f'{M}/zinnen.json', encoding='utf-8'))['zinnen']}
STEM = 'stem' if all(os.path.exists(f'{M}/stem/{n}.json') for n in Z) else 'proef'
S = []

if STEM == 'proef':
    os.makedirs(f'{M}/proef', exist_ok=True)
    for n, z in Z.items():
        t, w = 0., []
        for x in z['de'].split():
            w.append([round(t, 3), round(.055 * len(x) + .08, 3), x.strip('.,!?:')])
            t += .06 * len(x) + .12 + (.35 if x[-1] in '.!?:' else .15 if x[-1] == ',' else 0)
        json.dump(w, open(f'{M}/proef/{n}.json', 'w', encoding='utf-8'), ensure_ascii=False)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', f'{t + 1:.2f}', f'{M}/proef/{n}.mp3'], check=True)


def woorden(n):
    return json.load(open(f'{M}/{STEM}/{n}.json', encoding='utf-8'))


def plek(n, woord, k=0):
    """Index van het k-de woord dat zo begint."""
    return [i for i, x in enumerate(woorden(n)) if x[2].startswith(woord)][k]


class Deel:
    """Stuk van een zin: stem uitgeknipt van woord a tot woord b (niet meegerekend), in de scène vanaf V seconden."""

    def __init__(s, naam, n, a=None, b=None, V=.35, staart=.35):
        w = woorden(n)
        zoek = lambda q: plek(n, *q) if isinstance(q, tuple) else plek(n, q)
        i, j = zoek(a) if a else 0, zoek(b) if b else len(w)
        begin = 0 if not i else max(w[i - 1][0] + w[i - 1][1], w[i][0] - .12)
        eind = w[-1][0] + w[-1][1] + .25 if j == len(w) else min(w[j][0] - .01, w[j - 1][0] + w[j - 1][1] + .15)
        s.naam, s.V = naam, V
        s.w = [[round(x[0] - begin, 3), x[1], x[2]] for x in w[i:j]]
        L = eind - begin
        os.makedirs(f'{M}/knip', exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{begin:.3f}', '-i', f'{M}/{STEM}/{n}.mp3', '-t', f'{L:.3f}', '-ac', '1', '-ar', '48000',
                        '-af', f'afade=t=in:d=0.01,afade=t=out:st={L - .03:.3f}:d=0.03', f'{M}/knip/{naam}.wav'], check=True)
        json.dump(s.w, open(f'{M}/knip/{naam}.json', 'w', encoding='utf-8'), ensure_ascii=False)
        s.duur = round(V + L + staart, 2)

    def t(s, woord, k=0, d=0.):
        return round([x[0] for x in s.w if x[2].startswith(woord)][k] + s.V + d, 2)

    def stem(s):
        return dict(bestand=f'knip/{s.naam}.wav', van=s.V, woorden=f'knip/{s.naam}.json')


def sub(d, *delen):
    """(beginwoord of tijd, tekst): elke ondertitel blijft staan tot de volgende begint."""
    T = [d.V - .1 if x is None else (x if isinstance(x, (int, float)) else d.t(*x) if isinstance(x, tuple) else d.t(x)) - .05 for x, _ in delen] + [d.duur]
    return [dict(soort='ondertitel', tekst=y, van=round(max(0, a), 2), tot=round(b, 2)) for (_, y), a, b in zip(delen, T, T[1:])]


def bord(kop, tekst='', van=.15, tag='', tot=None, y=.165, breedte=.84):
    return dict(soort='bord', kop=kop, tekst=tekst, x=.5, y=y, breedte=breedte, touw=True, van=round(van, 2), **(dict(tag=tag) if tag else {}), **(dict(tot=round(tot, 2)) if tot else {}))


def scene(d, decor, onkel, lagen, voor=(), **extra):
    """onkel: een laag, of een lijst lagen (bv. een andere outfit vanaf een tijdstip)."""
    O = [dict(soort='onkel', **o) for o in (onkel if isinstance(onkel, list) else [onkel])]
    for o in O:
        o['stem'] = d.stem()
    a = decor if isinstance(decor, dict) else dict(naam=decor, zoom=[[0, 1.0], [d.duur, 1.05]])
    s = dict(formaat='reel', duur=d.duur, stijl='jaren50', vloeiend='licht', crf=16, achtergrond=a, lagen=[*voor, *O, *lagen], **extra)
    pad, tekst = f'{M}/{d.naam}.json', json.dumps(s, indent=1, ensure_ascii=False)
    if not os.path.exists(pad) or open(pad, encoding='utf-8').read() != tekst:      # ongewijzigde scènes hoeven niet opnieuw gerenderd
        open(pad, 'w', encoding='utf-8').write(tekst)
    S.append(dict(bestand=f'{d.naam}.json', stem=f'knip/{d.naam}.wav', stem_van=d.V))


DAG = dict(licht=dict(x=.86, y=.30, straal=.8, kleur=[255, 226, 160], schaduw=[.55, .62, .92], diepte=.32, flakker=False, sterkte=.45))
NACHT = lambda x, y, r=.8, k=(205, 218, 255), s=.3: dict(licht=dict(x=x, y=y, straal=r, kleur=list(k), sterkte=s, diepte=.3, flakker=False))
SNEEUW = dict(soort='sneeuw', aantal=70)
SKI = dict(uitrusting='ski')
BOD = dict(basis='armen_wijd', L=[.40, -.34, 1.10], R=[-.34, -.06, .97])               # iets in zijn linkerhand (rechts in beeld) aanbieden
BODR = dict(basis='armen_wijd', R=[-.40, -.34, 1.10], L=[.34, -.06, .97])              # en in zijn rechterhand
HUT = dict(x=.80, y=.86, hoogte=.36, **SKI)
LINKS = dict(HUT, x=.20)
IN_HAND = dict(naam='reiter_kipferl1', hand='L', breedte=.17, anker=[.5, .75])
IN_HAND_R = dict(IN_HAND, hand='R')


def geef(d, wanneer, H, basis=HUT, naar=(.47, .640), deur=.045):
    """Onkel heeft een kipferl in zijn hand en gooit het op tijdstip 'wanneer' met een boog naar de hut. H: houdingen daarna."""
    w, (x, y) = round(wanneer, 2), naar
    rechts = basis['x'] > .5                                    # hij houdt het kipferl aan de kant van de hut
    hx, hy = basis['x'] + (-.105 if rechts else .105), basis['y'] - basis['hoogte'] * .47
    n = 10
    P = [(w + .62 * i / n, hx + (x - hx) * i / n, hy + (y - hy) * i / n - .15 * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    lagen = [dict(soort='ding', naam='reiter_kipferl1', x=[[round(a, 2), round(b, 3)] for a, b, _ in P], y=[[round(a, 2), round(c, 3)] for a, _, c in P],
                  breedte=[[w, .17], [round(w + .62, 2), deur]], draai=[[w, 0], [round(w + .62, 2), 540]], van=w, tot=round(w + .62, 2), belicht=False, helder=True)]
    return [dict(basis, tot=w, houding=[[0, BODR if rechts else BOD]], vast=IN_HAND_R if rechts else IN_HAND), dict(basis, van=w, houding=[[round(max(w, a), 2) if i else 0, h] for i, (a, h) in enumerate(H)])], lagen


def hut(naam):
    return dict(naam=f'reiter_{naam}', x=.5, y=.6)


def bochten(d, x0=.62, h0=.10, h1=.46, y0=.47, y1=.86, tot=None, slag=.13, stap=.85, einde=()):
    """Slalom naar de kijker toe: steeds groter, van links naar rechts leunend."""
    tot = tot or d.duur
    X, Yy, H, K, t, i = [], [], [], [], 0., 0
    while True:
        u = min(1, t / tot)
        v = u ** 1.6
        s = 1 if i % 2 else -1
        X.append([round(t, 2), round(.5 + (x0 - .5) * (1 - u) + s * slag * (.25 + .75 * v) * (0 if u == 1 else 1), 3)])
        Yy.append([round(t, 2), round(y0 + (y1 - y0) * v, 3)])
        H.append([round(t, 2), round(h0 + (h1 - h0) * v, 3)])
        if u == 1:
            break
        K.append([round(t, 2), dict(basis='ski_daal', draai=-42 * s, kantel=9 * s)])
        t, i = min(tot, t + stap), i + 1
    return dict(x=X, y=Yy, hoogte=H, houding=K + [[round(tot - .1, 2), 'ski_juich'], *einde], **SKI)


# ---------- 1 thuis, kerstochtend
KAMER = dict(licht=dict(x=.53, y=.37, straal=.80, kleur=[255, 190, 110], diepte=.35, sterkte=.45))
LANTAARNS = [dict(soort='lantaarn', x=x, y=y, straal=.045, sterkte=.35) for x, y in ((.062, .47), (.21, .475), (.325, .435), (.922, .43))]
d = Deel('s01a', '01', None, 'In')
o, h = dict(x=.5, y=.84, hoogte=.50), d.t('neue') - .1
scene(d, dict(naam='kerststube', zoom=[[0, 1.0], [d.duur, 1.06]]),
      [dict(o, tot=h, houding=[[0, 'zwaai'], [d.t('Das') - .1, 'vertel']]),
       dict(o, van=h, **SKI, houding=[[0, dict(basis='juich', ski=1, pos=[0, 0, .12])], [h + .5, 'ski_sta'], [d.t('die') - .1, dict(basis='ski_sta', kijk=[0, -1])], [d.t('Reiteralm') - .1, 'ski_juich']])],
      [*LANTAARNS, bord('Kerstdag op de Reiteralm', 'langs alle 16 hutten', van=0, y=.150),
       *sub(d, (None, 'Vrolijk kerstfeest!'), ('Das', "Het Christkind heeft mij nieuwe ski's gebracht,"), ('und', 'en die willen vandaag naar de Reiteralm!'))], **KAMER)
d = Deel('s01b', '01', 'In', V=.2)
q = d.t('Warum') - .12
scene(d, dict(naam='kerststube', zoom=1.0), dict(x=.5, y=.815, hoogte=.53, schaduw=False, uitrusting='ski',
      houding=[[0, dict(basis='verliefd', knip=0, kijk=[0, -1])], [d.t('siebzehn') - .1, 'armen_wijd'], [q, 'denk'], [d.t('Das') - .1, 'geheim']]),
      [dict(soort='ding', naam='kersttafel', x=.5, y=.720, breedte=1.25, belicht=False), dict(soort='ding', naam='kipferl', x=.5, y=.612, breedte=.46), *LANTAARNS,
       bord('17 vanillekipferl', 'gaan mee in de rugzak', van=d.t('siebzehn') - .1, tot=q, y=.150),
       *[dict(x, y=.80) for x in sub(d, (None, 'In mijn rugzak gaan zeventien vanillekipferl.'), ('Warum', 'Waarom zeventien?'), ('Das', 'Dat verklap ik je op het einde.'))]],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=q), dict(van=q, zoom=1.42, x=.5, y=.54, naar=1.5, tot=d.duur)], **KAMER)
# ---------- 2 Gleiming
d = Deel('s02a', '02', None, 'Drei', staart=.2)
scene(d, dict(naam='reiter_muehlstodl', zoom=[[0, 1.16], [d.duur, 1.0]], x=.5, y=.6),
      dict(HUT, houding=[[0, dict(basis='sta')], [d.t('drei') - .1, 'armen_wijd'], [d.t('die', 0) - .1, 'vertel'], [d.t('Mühl') - .1, 'wijs_links']]),
      [bord('Gleiming', 'dalstation van de Silver Jet', van=.3, tot=d.t('die') - .15),
       bord('Kipferl 1, 2 en 3', "Gondlstub'n · Restaurant Brunner · Mühlstodl", van=d.t('die') - .1, tag='@brunner.reiteralm'), SNEEUW,
       *sub(d, (None, 'In Gleiming, vlak bij de Silver Jet, staan al drie huizen:'), ('die', "de Gondlstub'n, Restaurant Brunner"), ('und', 'en de Mühlstodl met het grote waterrad.'))], **DAG)
d = Deel('s02b', '02', 'Drei', V=.2)
O, L = geef(d, d.t('Kipferl') - .1, [[0, dict(basis='juich')], [d.t('Und') - .1, 'vertel'], [d.t('sech') - .1, 'armen_wijd']], naar=(.45, .655))
L += [dict(l, x=[[a + e, b + f] for a, b in l['x']], y=[[a + e, b] for a, b in l['y']], breedte=[[a + e, b] for a, b in l['breedte']],
           draai=[[a + e, b] for a, b in l['draai']], van=l['van'] + e, tot=l['tot'] + e) for l in L[:1] for e, f in ((.18, -.05), (.36, -.11))]
scene(d, dict(hut('muehlstodl'), zoom=1.0), O, [*L, bord('Nog 13 hutten', 'elke hut krijgt er één', van=d.t('sech') - .1), SNEEUW,
      *sub(d, (None, 'Drie huizen, drie kipferl!'), ('Und', 'En zo gaat het vandaag verder, bij alle zestien hutten.'))], **DAG)
# ---------- 3 Silver Jet
d = Deel('s03a', '03', None, 'Schau', staart=.2)
e = d.duur
Y = lambda y: [[0, y + .10], [e * .55, y], [e, y - .015]]
scene(d, dict(naam='bergtop', zoom=1.35, x=[[0, .40], [e, .60]], y=[[0, .62], [e, .40]]),
      dict(x=.5, y=Y(.855), hoogte=.42, **SKI, schaduw=False, houding=[[0, 'vertel'], [d.t('erste') - .1, 'armen_wijd'], [d.t('oben') - .1, 'trots'], [d.t('Meter') - .1, 'vertel']]),
      [dict(soort='ding', naam='reiter_silverjet', x=.5, y=Y(.548), breedte=.80, belicht=False), bord('Silver Jet', '780 → 1385 meter', van=d.t('fünf') - .1),
       *sub(d, (None, 'Om kwart over acht gaat de eerste gondel,'), ('und', 'en vijf minuten later ben je boven, op bijna 1400 meter.'))])
d = Deel('s03b', '03', 'Schau', V=.15)
scene(d, dict(naam='bergtop', zoom=[[0, 1.18], [d.duur, 1.0]], x=.5, y=.45),
      dict(x=.40, y=.84, hoogte=.42, **SKI, houding=[[0, dict(basis='ski_sta', verr=1, kijk=[.6, .8])], [d.t('Dachstein') - .1, 'ski_juich'], [d.t('glän') + .1, dict(basis='ski_sta', knip=[1, 0])]]),
      [SNEEUW, dict(soort='voorgrond', naam='denneboom', x=1.03, y=.88, breedte=.75, wazig=9, donker=.22), *sub(d, (None, 'Kijk eens hoe de Dachstein glanst in de ochtendzon!'))], **DAG)
# ---------- 4 Steireralm, Lena Alm
d = Deel('s04a', '04', None, 'Und', staart=.2)
g = d.t('Steirer') - .1
O, L = geef(d, g, [[0, 'wijs_links'], [d.t('mit') - .1, 'verliefd']])
scene(d, hut('steireralm'), O, [*L, bord('Steireralm', 'kipferl 4 · Kaiserschmarrn bij het Kinderland', van=g), SNEEUW,
      *sub(d, (None, 'Naast het Kinderland staat de Steireralm,'), ('mit', 'met huisgemaakte Kaiserschmarrn.'))], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
d = Deel('s04b', '04', 'Und', V=.2)
g, q = d.t('Lena') - .1, d.t('Schwein', 1) - .15
O, L = geef(d, g, [[0, 'wijs_links'], [d.t('Schwein') - .1, 'armen_wijd'], [q, 'denk'], [d.t('Ach') - .1, 'schouders'], [d.t('Weih') - .1, 'juich']], naar=(.36, .640))
scene(d, hut('lena'), O, [*L, bord('Lena Alm', 'kipferl 5 · Schweinsbraten', van=g, tag='@lenaalm_reiteralm', tot=q), SNEEUW,
      *sub(d, (None, 'En langs de piste wacht de Lena Alm,'), ('mit', 'met varkensgebraad op de kaart.'), (('Schwein', 1), 'Varkensgebraad, in de voormiddag?'), ('Ach', 'Ach wat, het is Kerstmis!'))],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=q), dict(van=q, zoom=1.5, x=.665, y=.60, naar=1.56, tot=d.duur)], **DAG)
# ---------- 5 Gasselhöhe, Steirerherz, Almbar
d = Deel('s05a', '05', None, 'Ganz', staart=.2)
scene(d, dict(naam='bergtop', zoom=[[0, 1.0], [d.duur, 1.12]], x=.5, y=.5), dict(x=.44, y=.84, hoogte=.42, **SKI, houding=[[0, 'ski_sta'], [d.t('hinauf') - .1, 'ski_juich'], [d.t('acht') - .1, 'ski_sta']]),
      [bord('Gasselhöhebahn', 'naar 1860 meter', van=.3), SNEEUW, *sub(d, (None, 'Met de Gasselhöhebahn gaat het omhoog,'), ('auf', 'naar 1860 meter!'))], **DAG)
d = Deel('s05b', '05', 'Ganz', V=.2)
g, q = d.t('Almbar') - .1, d.t('Und') - .1
O, L = geef(d, g, [[0, dict(basis='juich')], [g + .8, 'vertel']], basis=dict(HUT, y=.875), naar=(-.08, .60), deur=.09)
O = [dict(HUT, y=.875, tot=q, houding=[[0, dict(basis='schrik', kijk=[-.6, .8])], [d.t('Herz') - .1, 'wijs_links'], [d.t('Steirerherz') - .1, 'verliefd'], [d.t('genau') - .1, 'armen_wijd']]), dict(O[0], van=q), O[1]]
scene(d, dict(naam='reiter_herz', zoom=[[0, 1.18], [2.5, 1.0], [d.duur, 1.05]], x=.5, y=.5), O,
      [*L, bord('Steirerherz', 'op 1860 meter, recht voor de Dachstein', van=d.t('Steirerherz') - .1, tot=q), bord('Almbar', 'kipferl 6 · op het hoogste punt', van=g), SNEEUW,
       *sub(d, (None, 'Helemaal boven staat een reuzengroot hart,'), ('das', 'het Steirerherz, recht voor de Dachstein.'), ('Und', 'En een kipferl krijgt de Almbar, op het hoogste punt van de Reiteralm.'))], **DAG)
# ---------- 6 Gasselhöh Hütte
d = Deel('s06', '06')
g, q, z = d.t('Gassel') - .1, d.t('Ich') - .15, d.t('Na') - .05
O, L = geef(d, g, [[0, 'wijs_links'], [d.t('Apfel') - .1, 'verliefd'], [q, 'denk']], naar=(.42, .640))
O[1]['tot'] = z
O.append(dict(HUT, van=z, houding=[[0, BOD], [d.t('großes') - .1, dict(BOD, knip=[1, 0], mond=[0, .5, .3])]], vast=dict(naam='strudel', hand='L', breedte=.36, anker=[.5, .75])))
scene(d, hut('gasselhoeh'), O, [*L, bord('Gasselhöh Hütte', 'kipferl 7 · bij het Reiteralmmeer', van=g, tot=q), SNEEUW,
      *sub(d, (None, 'Niet ver van het Reiteralmmeer wacht de Gasselhöh Hütte.'), ('Da', 'Daar komt de apfelstrudel vers uit de oven.'), ('Ich', 'Ik neem maar een klein stukje.'),
           ('Na', 'Nou goed, een groot klein stukje!'))],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=q), dict(van=q, zoom=1.5, x=.70, y=.60, naar=1.56, tot=d.duur)], **DAG)
# ---------- 7 piste 1
d = Deel('s07a', '07', None, 'Auf', V=.3, staart=.2)
scene(d, 'reiter_piste1', bochten(d, x0=.47, h0=.13, stap=.7), [bord('Piste 1', 'Weltcupstrecke', van=d.t('Piste') - .1), SNEEUW, *sub(d, (None, 'En nu piste 1, de Weltcupstrecke!'))], **DAG)
d = Deel('s07b', '07', 'Auf', V=.15)
q = d.t('Er') - .12
scene(d, dict(hut('piste1'), zoom=1.05), [dict(x=.44, y=.86, hoogte=.42, **SKI, tot=d.t('Kipf') - .1, houding=[[0, 'ski_sta'], [d.t('Marcel') - .1, dict(basis='ski_sta', verr=1, mond=[0, .8, .2])], [q, dict(basis='schouders', ski=1)], [d.t('Aber') - .1 if any(x[2].startswith('Aber') for x in d.w) else d.t('dafür') - .1, dict(basis='trots', ski=1)]]),
                                          dict(x=.44, y=.86, hoogte=.42, **SKI, van=d.t('Kipf') - .1, houding=[[0, dict(BOD, ski=1, mond=[1, .3, 0])]], vast=IN_HAND)],
      [bord('Reiteralm', 'hier trainde Marcel Hirscher', van=d.t('Marcel') - .1, tot=q), SNEEUW,
       *sub(d, (None, 'Op de Reiteralm heeft ook Marcel Hirscher getraind.'), ('Er', 'Hij was een tikje sneller dan ik.'), (('dafür', 0), 'Maar ik heb dan weer meer kipferl!'))],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=q), dict(van=q, zoom=1.42, x=.45, y=.58, naar=1.5, tot=d.duur)], **DAG)
# ---------- 8 Eiskarhütte
d = Deel('s08a', '08', None, 'Eine', staart=.2)
g = d.t('Eiskar') - .1 + .2
O, L = geef(d, g, [[0, 'wijs_rechts'], [d.t('am') - .1, 'vertel'], [d.t('drei') - .1, 'schouders']], basis=LINKS, naar=(.68, .640))
scene(d, hut('eiskar'), O, [*L, bord('Eiskarhütte', 'kipferl 8 · sinds 1971', van=g), SNEEUW,
      *sub(d, (None, 'De Eiskarhütte staat er sinds 1971,'), ('am', 'in het begin met maar drie tafels!'))], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
d = Deel('s08b', '08', 'Eine', V=.2)
a, e = d.t('Also') - .1, d.duur
X = [[round(a + (e + .3 - a) * i / 24, 2), round(1.55 - 1.25 * i / 24, 3)] for i in range(25)]
scene(d, dict(naam='reiter_finale', zoom=[[0, 1.5], [e, 1.56]], x=.95, y=.45),
      dict(x=.27, y=.90, hoogte=.36, **SKI, houding=[[0, 'schouders'], [a, dict(basis='schrik', kijk=[.8, 0])], [d.t('Trak') - .1, dict(basis='wijs_rechts')]]),
      [bord('Toen nog zonder weg', 'alles over de piste naar boven', van=.2), SNEEUW,
       *sub(d, (None, 'Een weg was er nog niet.'), ('Also', 'Dus kwam al het bouwmateriaal'), ('mit', 'met de tractor over de piste naar boven.'))],
      voor=[dict(soort='ding', naam='reiter_traktor', x=X, y=[[t, .615 + (.006 if i % 2 else 0)] for i, (t, _) in enumerate(X)], breedte=.95, draai=[[t, 1.2 if i % 2 else -1.0] for i, (t, _) in enumerate(X)], van=a)], **DAG)
# ---------- 9 Reiteralmhütte
d = Deel('s09', '09')
g, q, z = d.t('Reiteralm') - .1, d.t('Nur') - .1, d.t('Oh') - .12
O, L = geef(d, g, [[0, 'wijs_links'], [d.t('Liege') - .1, 'armen_wijd'], [q, 'trots'], [d.t('Augen') - .1, dict(basis='verliefd', knip=1, mond=[.1, 0, .3], hoofd=[0, 14, 0], kantel=5)], [z, dict(basis='schrik')], [d.t('Weiter') - .1, 'armen_wijd']],
            naar=(.44, .640))
scene(d, hut('reiteralmhuette'), O, [*L, bord('Reiteralmhütte', 'kipferl 9 · ligstoelen midden op de piste', van=g, tot=q), SNEEUW,
      *sub(d, (None, 'Midden op de piste ligt de Reiteralmhütte, met ligstoelen in de zon.'), ('Nur', 'Heel even maar de ogen dicht...'), ('Oh', 'Oh! We gaan verder!'))],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=q), dict(van=q, zoom=1.4, x=.70, y=.60, naar=1.62, tot=z), dict(van=z, zoom=1.12, x=.6, y=.6, naar=1.05, tot=d.duur)], **DAG)
# ---------- 10 Hochalm, rodelen bij avond
d = Deel('s10a', '10', None, 'über', staart=.05)
g = d.t('Hoch') - .1
O, L = geef(d, g, [[0, 'wijs_links'], [d.t('Abend') - .1, 'vertel'], [d.t('rodeln') - .1, 'juich']], naar=(.52, .640))
scene(d, hut('hochalm'), O, [*L, bord('Hochalm', 'kipferl 10', van=g, tag='@hochalm_reiteralm'), SNEEUW, *sub(d, (None, "En bij de Hochalm kun je 's avonds zelfs sleeën,"))],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
d = Deel('s10b', '10', 'über', V=.30, staart=.7)
e = d.duur
n = 5
K = [round(e * i / n, 2) for i in range(n + 1)]
V = [(i / n) ** 1.5 for i in range(n + 1)]
X = [[t, round(.5 + (.10 if i % 2 else -.10) * (.3 + v) * (i < n), 3)] for i, (t, v) in enumerate(zip(K, V))]
YO, HO = [[t, round(.50 + .33 * v, 3)] for t, v in zip(K, V)], [[t, round(.13 + .30 * v, 3)] for t, v in zip(K, V)]
scene(d, dict(naam='reiter_rodelbaan', zoom=[[0, 1.0], [e, 1.10]], x=.5, y=.5),
      dict(x=X, y=YO, hoogte=HO, uitrusting='ski', schaduw=False, houding=[[t, dict(basis='juich', kantel=6 if i % 2 else -6, L=[.50, -.22, 1.40], R=[-.50, -.22, 1.40])] for i, t in enumerate(K[:-1])]),
      [dict(soort='ding', naam='reiter_slee', x=X, y=[[t, round(y - .125 * h, 3)] for (t, y), (_, h) in zip(YO, HO)], breedte=[[t, round(1.02 * h, 3)] for t, h in HO], draai=[[t, (3 if i % 2 else -3)] for i, t in enumerate(K)], belicht=False, helder=True),
       bord('Rodelbahn Hochalm', 'ruim 4 kilometer, verlicht', van=.35), dict(soort='sneeuw', aantal=150), *sub(d, (None, 'meer dan vier kilometer, op een verlichte baan!'))],
      nacht=dict(ramen_vanaf=.42), **NACHT(.5, .62, .55, (255, 222, 160), .25))
# ---------- 11 Muldenpiste
d = Deel('s11a', '11', None, 'Auf', staart=.2)
scene(d, dict(hut('mulde'), zoom=[[0, 1.12], [d.duur, 1.0]]), dict(x=.56, y=.87, hoogte=.42, **SKI, houding=[[0, dict(basis='pasop', ski=1)], [d.t('liebe') - .1, 'ski_juich']]),
      [bord('Hollanders, opgelet!', '', van=.25), SNEEUW, *sub(d, (None, 'En nu opgelet, beste Hollanders!'))], **DAG)
d = Deel('s11b', '11', 'Auf', V=.15)
q = d.t('Ein') - .12
scene(d, dict(hut('mulde'), zoom=[[0, 1.0], [d.duur, 1.06]]), bochten(d, x0=.54, h0=.12, h1=.44, tot=q, stap=.62, einde=[[q + .25, dict(basis='schouders', ski=1)], [d.t('aber') - .1, 'ski_juich']]),
      [bord('Muldenpiste', 'Nederlandse skikampioenschappen 2025', van=d.t('Mulden') - .1, tot=q), SNEEUW,
       *sub(d, (None, 'Op de Muldenpiste werden in 2025'), ('die', 'de Nederlandse skikampioenschappen gehouden.'), ('Ein', 'Een land zonder bergen,'), ('aber', 'maar met heel veel lef!'))], **DAG)
# ---------- 12 Finale Grande en de huttendorpen
d = Deel('s12a', '12', None, 'Bei', V=.25, staart=.15)
scene(d, 'reiter_finale', bochten(d, x0=.47, h0=.13, stap=.6), [bord('Finale Grande', 'de dalafdaling', van=d.t('Finale') - .1), SNEEUW, *sub(d, (None, 'Dan komt de Finale Grande, de dalafdaling!'))], **DAG)
d = Deel('s12b', '12', 'Bei', ('für', 1), V=.15, staart=.05)
g = d.t('Edel') - .1
O, L = geef(d, g, [[0, 'wijs_links']], naar=(.43, .635))
scene(d, hut('edelweiss'), O, [*L, bord('Edelweiss', 'kipferl 11 · Almdorf Reiteralm', van=g), SNEEUW,
      *sub(d, (None, 'Bij de huttendorpen deel ik meteen drie kipferl uit:'), ('für', 'voor de Edelweiss,'))], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
d = Deel('s12c', '12', ('für', 1), 'und', V=.40, staart=.3)
O, L = geef(d, d.t('Schnepfn') - .1, [[0, 'armen_wijd']], naar=(.43, .635))
scene(d, hut('schnepfn'), O, [*L, bord("Schnepf'n Alm", 'kipferl 12', van=.15, tag='@almweltaustria'), SNEEUW, *sub(d, (None, "voor de Schnepf'n Alm,"))], **DAG)
d = Deel('s12d', '12', 'und', V=.15)
g = d.t('Herzerl') - .1
O, L = geef(d, g, [[0, 'wijs_links'], [d.t('Herz', 1) - .1, 'verliefd']], naar=(.41, .640))
scene(d, hut('herzerl'), O, [*L, bord('Herzerl Alm', 'kipferl 13', van=g, tag='@almweltaustria', y=.150), SNEEUW,
      *sub(d, (None, 'en voor de Herzerl Alm,'), ('mit', 'met het hart op het dak.'))], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
# ---------- 13 Bankwirt
d = Deel('s13', '13')
g, q = d.t('Ein') - .1, d.t('Ein') - .12
z = d.t('Schaum', 1) - .1
O, L = geef(d, d.t('Kipferl') - .1, [[0, 'wijs_links']], naar=(.43, .640))
O = [dict(HUT, tot=q, houding=[[0, dict(basis='sta')], [d.t('Bank') - .1, 'wijs_links'], [d.t('und') - .1, 'vertel'], [d.t('Schaum') - .1, 'verliefd']]), dict(O[0], van=q), dict(O[1], tot=z),
     dict(HUT, van=z, houding=[[0, BODR], [d.t('gell') - .1, dict(BODR, knip=[1, 0], mond=[0, .5, .3])]], vast=dict(naam='reiter_schaumrol', hand='R', breedte=.32, anker=[.5, .75]))]
scene(d, hut('bankwirt'), O, [*L, bord('Bankwirt', 'kipferl 14 · Schaumrollen sinds 1949', van=d.t('Bank') - .1, tot=q), SNEEUW,
      *sub(d, (None, 'Beneden in het Preuneggtal staat de Bankwirt,'), ('und', 'en daar maken ze sinds 1949 Schaumrollen, roomhoorntjes!'), ('Ein', 'Een kipferl voor een roomhoorntje,'), ('das', 'dat is goed geruild, hè?'))],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=q), dict(van=q, zoom=1.25, x=.62, y=.60, naar=1.35, tot=d.duur)], **DAG)
# ---------- 14 avond
AVOND = dict(nacht=dict(ramen_vanaf=.40))
d = Deel('s14a', '14', None, 'Und', staart=.2)
g = d.t('Sautrog') - .1
O, L = geef(d, g, [[0, 'wijs_links'], [d.t('klein') - .1, 'verliefd']], naar=(.42, .640))
scene(d, hut('sautrog'), O, [*L, bord('Sautrogalm', 'kipferl 15 · langs de dalafdaling', van=g), dict(soort='sneeuw', aantal=130),
      *sub(d, (None, 'Stilaan wordt het donker.'), ('An', 'Langs de dalafdaling brandt het licht in de Sautrogalm, klein en knus.'))],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **AVOND, **NACHT(.42, .62, .55, (255, 214, 150), .22))
d = Deel('s14b', '14', 'Und', V=.2)
g = d.t('Andi') - .1
O, L = geef(d, g, [[0, 'wijs_links'], [d.t('Das') - .1, 'armen_wijd'], [d.t('sech') - .1, 'juich']], naar=(.42, .645))
scene(d, hut('schirmbar'), O, [*L, bord("Andi's Schirmbar", 'kipferl 16 · in Pichl', van=g), dict(soort='sneeuw', aantal=130),
      *sub(d, (None, "En in Pichl wacht nog Andi's Schirmbar."), ('Das', 'Dat was kipferl nummer zestien!'))],
      shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **AVOND, **NACHT(.42, .62, .55, (255, 214, 150), .22))
# ---------- 15 het laatste kipferl
d = Deel('s15a', '15', None, 'Frohe', staart=.45)
q, z = d.t('und') - .1, d.t('Das') - .15
P = dict(x=.76, y=.86, hoogte=.38, **SKI)
scene(d, dict(hut('muehlstodl'), zoom=1.0),
      [dict(P, tot=q, houding=[[0, 'trots'], [d.t('sech', 0) - .1, 'armen_wijd']]), dict(P, van=q, tot=z, houding=[[0, BODR], [d.t('Weißt') - .1, dict(BODR, knip=[1, 0])]], vast=IN_HAND_R),
       dict(P, van=z, houding=[[0, dict(basis='armen_wijd', kijk=[0, 0], mond=[1, .3, 0])]])],
      [bord('16 hutten, 16 kipferl', "Gondlstub'n · Brunner · Mühlstodl · Steireralm · Lena\u00a0Alm · Almbar · Gasselhöh\u00a0Hütte · Eiskarhütte · Reiteralmhütte · Hochalm · Edelweiss · Schnepf'n\u00a0Alm · Herzerl\u00a0Alm · Bankwirt · Sautrogalm · Andi's\u00a0Schirmbar",
            van=.1, tot=q, y=.255, breedte=.92),
       dict(soort='ding', naam='reiter_kipferl1', x=[[z, .65], [z + .7, .36], [d.duur, .36]], y=[[z, .68], [z + .7, .44], [d.duur, .44]], breedte=[[z, .17], [z + .7, .58], [d.duur, .64]], draai=[[z, 0], [z + .7, 360], [d.duur, 366]], van=z, belicht=False, helder=True),
       bord('Kipferl 17', 'is voor jou!', van=z + .25), dict(soort='sneeuw', aantal=130),
       *sub(d, (None, 'Zestien hutten, zestien kipferl,'), ('und', 'en eentje is er nog over.'), ('Weißt', 'Weet je voor wie?'), ('Das', 'Die is voor jou!'))],
      shots=[dict(van=0, zoom=1., tot=q), dict(van=q, zoom=1.38, x=.63, y=.58, naar=1.46, tot=z), dict(van=z, zoom=1.)], **AVOND, **NACHT(.45, .62, .6, (255, 214, 150), .22))
d = Deel('s15b', '15', 'Frohe', V=.2, staart=2.6)
q, p = d.t('Und') - .12, d.t('Pfiat') - .1
scene(d, dict(naam='reiter_muehlstodl', x=.5, y=.6, zoom=[[0, 1.0], [d.duur, 1.06]]),
      dict(P, houding=[[0, 'juich'], [d.t('von') - .1, 'armen_wijd'], [q, 'vertel'], [d.t('bleibst') - .1, 'denk'], [d.t('Schreib') - .1, 'wijs_links'], [p, 'zwaai']]),
      [bord('Vrolijk kerstfeest!', 'vanaf de Reiteralm', van=.1, tot=q), bord('Bij welke hut blijf jij zitten?', 'Schrijf het in de reacties', van=q + .05, tot=p), bord('Tschüss!', TAG, van=p + .05, breedte=.74), dict(soort='sneeuw', aantal=170),
       *sub(d, (None, 'Vrolijk kerstfeest vanaf de Reiteralm!'), ('Und', 'En bij welke hut blijf jij zitten?'), ('Schreib', 'Schrijf het me!'), ('Pfiat', 'Het ga jullie goed, en tschüss!'))], **AVOND, **NACHT(.45, .62, .6, (255, 214, 150), .22))

t, B = 0, {}
for s in S:
    q = json.load(open(f"{M}/{s['bestand']}", encoding='utf-8'))
    B[s['bestand'][:-5]] = round(t, 2)
    t += q['duur'] - OV
print(B)
print('samen', round(t + OV, 1), 's met', len(S), 'scènes; stem:', STEM)
json.dump(B, open('/tmp/rei/begin.json', 'w')) if os.path.isdir('/tmp/rei') else None
# Robberts eigen muziek: "Kerst in de Alpen" thuis en aan het einde, zijn andere nummers onderweg
lied = lambda naam, van, tot, v=.17, uit=1.8, map='muziek': dict(bestand=f'../../{map}/{naam}.mp3', volume=v, van=van, tot=tot, invloeien=.4 if not van else 1.4, uitvloeien=uit)
muziek = [lied('kerst-in-de-alpen', 0, B['s03a'] + 1, .20, map='muziek-kerst'), lied('die-berge-leuchten', B['s03a'], B['s06'] + 1), lied('almhuettn-liacht', B['s06'], B['s07a'] + 1),
          lied('oesterreich-ausm-bilderbuch', B['s07a'], B['s10b'] + 1), lied('almhuettn-liacht', B['s10b'], B['s11a'] + 1), lied('apres-ski-jawoi', B['s11a'], B['s12b'] + 1),
          lied('die-berge-leuchten', B['s12b'], B['s14a'] + 1), lied('kerst-in-de-alpen', B['s14a'], round(t + OV, 2), .20, 2.6, 'muziek-kerst')]
json.dump(dict(scenes=S, overgang=OV, muziek=muziek), open(f'{M}/film.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
