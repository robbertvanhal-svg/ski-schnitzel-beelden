"""Schrijft de scènes (s1.json ... s7.json) en film.json van de Brandalm-film. Tijden volgen de ingesproken zinnen."""
import json
import os
import subprocess

M = os.path.dirname(os.path.abspath(__file__))
V = .45                                   # seconden beeld vóór de stem


def stem(n):
    w = json.load(open(f'{M}/stem/{n}.json'))
    eind = w[-1][0] + w[-1][1] + .25
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{M}/stem/{n}.mp3', '-t', f'{eind:.3f}', '-ac', '1', '-ar', '48000',
                    '-af', f'afade=t=out:st={eind - .1:.3f}:d=0.1', f'{M}/stem/{n}.wav'], check=True)
    return eind


def t(n, woord, k=0):
    """Tijd in de scène waarop een woord begint."""
    w = json.load(open(f'{M}/stem/{n}.json'))
    return round([x[0] for x in w if x[2].startswith(woord)][k] + V, 2)


def sub(*delen):
    return [dict(soort='ondertitel', tekst=x, van=a, tot=b) for a, b, x in delen]


def scene(naam, n, achtergrond, lagen, houding, onkel, staart=.55, voor=(), **extra):
    d = round(V + stem(n) + staart, 2)
    o = dict(soort='onkel', houding=houding, stem=dict(bestand=f'stem/{n}.wav', van=V), **onkel)
    s = dict(formaat='reel', duur=d, stijl='jaren50', crf=16, achtergrond=achtergrond, lagen=[*voor, o, *lagen], **extra)
    for l in s['lagen']:
        if l.get('tot') == 'eind':
            l['tot'] = d
    json.dump(s, open(f'{M}/{naam}.json', 'w'), indent=1, ensure_ascii=False)
    return dict(bestand=f'{naam}.json', stem=f'stem/{n}.wav', stem_van=V)


def loop(van, tot, stap=.25, draai=55):
    """Stapcyclus: voeten en armen om en om, met een klein hupje."""
    K, i, x = [], 0, van
    while x < tot:
        s = 1 if i % 2 else -1
        K.append([round(x, 2), dict(draai=draai, kantel=-3, mond=[0, 0, 1], pos=[0, 0, .02 if i % 2 else .05], hoofd=[0, 3 * s, -18],
                                    vL=[.14, -.24 * s, .2 + (.10 if s < 0 else 0)], vR=[-.14, .24 * s, .2 + (.10 if s > 0 else 0)],
                                    L=[.36, .20 * s - .1, .98], R=[-.36, -.20 * s - .1, .98])])
        x += stap
        i += 1
    return K


S = []
# 1 storm in het dorp
a = '01'
d = scene('s1', a, dict(naam='dorp_storm.jpg', zoom=1.1),
          [dict(soort='sneeuw', aantal=600), dict(soort='voorgrond', naam='denneboom', x=1.02, y=.86, breedte=.85, wazig=9, donker=.2),
           *sub((V, t(a, 'Es') - .1, 'Servus, skivrienden!'), (t(a, 'Es') - .05, t(a, 'Was') - .3, 'Het sneeuwt, het sneeuwt, en het houdt niet meer op!'),
                (t(a, 'Was') - .1, 'eind', 'Wat doe je met zoveel sneeuw?'))],
          [[0, 'kou'], [.35, 'zwaai'], [t(a, 'Es'), {'basis': 'schrik', 'ijs': .6}], [t(a, 'es', 1), {'basis': 'kou'}], [t(a, 'nimmer') - .1, 'schrik'],
           [t(a, 'Was'), {'basis': 'vertel', 'verr': 1, 'hoofd': [0, 8, 0]}]],
          dict(x=.44, y=.80, hoogte=.50), titel=dict(duur=2.0, regels=[['Onkel Wiener', .135, 'gotisch'], ['en de zware sneeuwval', .072, 'gewoon']]))
S.append({**d, 'stem_van': V + 2.0})
# 2 thuis bij de kachel: eerst checken
a = '02'
S.append(scene('s2', a, dict(naam='berghut_kachel'),
               [dict(soort='bord', kop='Eerst checken', tekst='Lawinebericht, weer en of het pad open is', x=.5, y=.185, breedte=.84, touw=True, van=t(a, 'Lawinen') - .1),
                *sub((V, t(a, 'Und') - .3, 'Eerst: het lawinebericht lezen!'), (t(a, 'Und') - .1, 'eind', 'En bij storm blijven we lekker thuis bij de kachel.'))],
               [[0, {'basis': 'vertel', 'verr': 1}], [t(a, 'Lawinen'), {'basis': 'wijs_omhoog'}], [t(a, 'Und'), 'vertel'], [t(a, 'daheim') - .1, 'armen_wijd'], [t(a, 'Ofen'), 'knipoog']],
               dict(x=.40, y=.80, hoogte=.50), licht=dict(x=.545, y=.6, straal=.55),
               voor=[dict(soort='raam', x=.105, y=.365, breedte=.19, hoogte=.13), dict(soort='vuurgloed', x=.535, y=.585, straal=.09, sterkte=.6)]))
# 3 wandeling
a = '03'
aan = t(a, 'In') - .1
S.append(scene('s3', a, dict(naam='winterpad_brandalm', zoom=1.0),
               [dict(soort='sneeuw', aantal=130), dict(soort='bord', kop='Winterwandeling', tekst='Brandhof naar Brandalm: zo’n 3 km over een geprepareerd pad', x=.5, y=.175, breedte=.86, touw=True, van=t(a, 'drei') - .1),
                *sub((V, aan, 'Maar daarna: een winterwandeling!'), (aan + .05, t(a, 'drei') - .1, 'In Ramsau am Dachstein,'),
                     (t(a, 'drei') - .05, 'eind', 'drie kilometer rustig omhoog over het geprepareerde pad.'))],
               [*loop(0, aan), [aan, {'basis': 'armen_wijd'}], [t(a, 'drei'), 'vertel'], [t(a, 'gemütlich'), 'wijs_rechts']],
               dict(x=[[0, -.12], [aan, .40]], y=.80, hoogte=.47)))
# 4 daar is ze
a = '04'
S.append(scene('s4', a, dict(naam='brandalm_buiten', zoom=[[0, 1.28], [2.2, 1.0]], x=.45, y=.55),
               [dict(soort='sneeuw', aantal=110), dict(soort='bord', kop='Brandalm', tekst='bijna 1.600 m · Ramsau am Dachstein @brandalm_am_dachstein', x=.5, y=.17, breedte=.84, touw=True, van=t(a, 'Fast') - .1),
                *sub((V, t(a, 'Fast') - .3, 'En daar is ze: de Brandalm!'), (t(a, 'Fast') - .1, 'eind', 'Bijna 1600 meter hoog, met de Dachstein in de rug.'))],
               [[0, dict(basis='sta', hoofd=[0, 0, -14])], [t(a, 'da') - .1, 'wijs_links'], [t(a, 'Brandalm'), 'juich'], [t(a, 'Fast'), 'vertel'], [t(a, 'Dachstein') - .1, 'armen_wijd']],
               dict(x=.77, y=.845, hoogte=.38)))
# 5 en 6 binnen aan tafel
binnen = dict(naam='brandalm_binnen', zoom=1.22, x=.42, y=.56)
tafel = dict(soort='ding', naam='bratljause_tafel', x=.5, y=.71, breedte=1.12)
vuur = dict(soort='vuurgloed', x=.13, y=.60, straal=.07, sterkte=.5)
a = '05'
S.append(scene('s5', a, binnen,
               [tafel, dict(soort='bord', kop='Bratljause', tekst='gebraad, spek, kaas en boerenbrood', x=.5, y=.17, breedte=.8, touw=True, van=t(a, 'Brat')),
                *sub((V, t(a, 'Und') - .3, 'Binnen is het lekker warm.'), (t(a, 'Und') - .1, t(a, 'Mahl') - .2, 'En nu: een stevige Bratljause!'), (t(a, 'Mahl') - .1, 'eind', 'Eet smakelijk!'))],
               [[0, 'sta'], [.3, 'armen_wijd'], [t(a, 'Und'), {'basis': 'vertel', 'hoofd': [8, 0, 0]}], [t(a, 'Brat') - .1, 'juich'], [t(a, 'Mahl'), 'armen_wijd']],
               dict(x=.5, y=.80, hoogte=.50), voor=[vuur]))
a = '06'
S.append(scene('s6', a, binnen,
               [tafel, dict(soort='bord', kop='Zirbenschnaps', tekst='van de alpenden · 18+', x=.5, y=.17, breedte=.8, touw=True, van=t(a, 'Zirben')),
                *sub((V, t(a, 'Oder') - .3, 'Met een zirbenschnaps erbij.'), (t(a, 'Oder') - .1, t(a, 'Prost') - .3, 'Of twee!'), (t(a, 'Prost') - .1, 'eind', 'Proost!'))],
               [[0, {'basis': 'proost', 'L': [.42, -.30, 1.28]}], [t(a, 'Zirben'), 'proost'], [t(a, 'Oder'), {'basis': 'proost', 'L': [.44, -.30, 1.34], 'knip': [1, 0], 'hoofd': [0, 8, 0], 'mond': [0, 0, 1]}],
                [t(a, 'Prost') - .1, {'basis': 'proost', 'rek': 1.04, 'hoofd': [-8, 0, 8]}]],
               dict(x=.5, y=.80, hoogte=.50, vast=dict(naam='zirbenschnaps', hand='L', breedte=.11, anker=[.5, .55])), voor=[vuur]))
# 7 afscheid in de blauwe avond
a = '07'
S.append(scene('s7', a, dict(naam='brandalm_buiten', zoom=1.12, x=.45, y=.56),
               [dict(soort='sneeuw', aantal=170), dict(soort='bord', kop='Donderdag rustdag', tekst='Vanaf vrijdag 25 december weer open, van 9.30 tot 17 uur', x=.5, y=.175, breedte=.86, touw=True, van=t(a, 'Donners') - .1, tot=t(a, 'Pfiat') - .1),
                dict(soort='bord', kop='Tschüss!', tekst='@de.ski.schnitzel', x=.5, y=.175, breedte=.74, touw=True, van=t(a, 'Pfiat') - .1),
                *sub((V, t(a, 'Am') - .3, 'Maar let op: donderdag is rustdag!'), (t(a, 'Am') - .1, t(a, 'Pfiat') - .3, 'Vrijdag gaan ze weer open.'), (t(a, 'Pfiat') - .1, 'eind', 'Het ga jullie goed, en tschüss!'))],
               [[0, 'vertel'], [t(a, 'Donners') - .1, 'wijs_omhoog'], [t(a, 'Am'), 'armen_wijd'], [t(a, 'Pfiat'), 'zwaai']],
               dict(x=.755, y=.845, hoogte=.39), staart=1.6, nacht=dict(ramen_vanaf=.45), licht=dict(x=.40, y=.60, straal=.6, flakker=False)))
json.dump(dict(scenes=S, overgang=.35, muziek=dict(bestand='../../muziek/almhuettn-liacht.mp3', volume=.17, uitvloeien=2.2), wind=[[1.6, 10.2, .5]]),
          open(f'{M}/film.json', 'w'), indent=1, ensure_ascii=False)
print([json.load(open(f'{M}/s{i}.json'))['duur'] for i in range(1, 8)])
