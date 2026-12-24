"""Schrijft film.json: Onkel Wiener aan zijn kerstmenu. Alle tijden volgen de woorden van de ingesproken zinnen (stem/).

  python bouw.py && python ../../animatie-studio/maak.py film.json uit.mp4
"""
import json
import os

M = os.path.dirname(os.path.abspath(__file__))
Z = json.load(open(f'{M}/zinnen.json', encoding='utf-8'))['zinnen']
RUST = {'02': .55, '03': .60, '04': .70, '05': .85, '06': .75}          # stilte voor de zin
W, V, t = {}, {}, .35
for z in Z:
    n = z['id']
    p = f'{M}/stem/{n}.json'
    if os.path.exists(p):
        W[n] = json.load(open(p, encoding='utf-8'))
    else:                                                               # proefopstelling zolang er nog geen opname is
        W[n], q = [], 0.
        for w in z['de'].replace('…', '').split():
            W[n].append([q, .055 * len(w) + .08, w.strip('.,!?')])
            q += .06 * len(w) + .13 + (.35 if w[-1] in '.!?' else 0)
    t += RUST.get(n, 0)
    V[n] = round(t, 2)
    t += W[n][-1][0] + W[n][-1][1]
duur = round(t + 2.6, 2)
KLAAR = all(os.path.exists(f"{M}/stem/{z['id']}.json") for z in Z)


def T(n, woord, k=0, d=0.):
    return round([x[0] for x in W[n] if x[2].startswith(woord)][k] + V[n] + d, 2)


soep, schn, berg, kipf = T('02', 'Zuerst', d=-.35), T('03', 'Dann', d=-.35), T('03', 'noch', d=.10), T('04', 'Und', d=-.35)
mooi, wens, dag = V['05'] - .3, V['06'] - .25, T('06', 'Pfiat', d=-.1)
hap = T('04', 'na', d=-.12)
BORD, Y = .47, .612


def schuif(naam, van, weg, breedte, y=Y):
    """Een bord schuift van rechts over de tafel voor zijn neus, en later links weer weg."""
    return dict(soort='ding', naam=naam, x=[[van, 1.35], [van + .55, .49], [van + .72, .505], [van + .85, .5], [weg, .5], [weg + .4, -.4]], y=y, breedte=breedte, van=van, tot=weg + .45)


H = [[0, 'zwaai'], [T('01', 'Heute', d=-.1), 'vertel'], [T('01', 'Onkel', d=-.1), 'trots'],
     [V['02'] - .1, dict(basis='vertel', verr=1, hoofd=[0, 7, 0])], [soep + .3, dict(basis='verliefd')], [T('02', 'schön', d=-.1), 'armen_wijd'],
     [schn + .3, dict(basis='armen_wijd', verr=1, kijk=[0, -1], mond=[0, .7, .3])], [T('03', 'Und', d=-.1), 'denk'],
     [berg + .30, dict(basis='schrik', kijk=[0, -.8])], [T('03', 'Es', d=-.1), dict(basis='schouders')],
     [kipf + .3, dict(basis='verliefd')], [T('04', 'Eines', d=-.1), 'vertel'], [T('04', 'na', d=-.1), 'denk'], [T('04', 'der', d=-.1), dict(basis='trots', kijk=[0, -.8])],
     [mooi, 'vertel'], [T('05', 'Das', d=-.15), dict(basis='verliefd', knip=0)],
     [wens, 'armen_wijd'], [T('06', 'frohe', d=-.1), 'juich'], [T('06', 'Lasst', d=-.1), 'knipoog'], [dag, 'zwaai']]


def sub(*d):
    d = [(a - .05, x) for a, x in d]
    return [dict(soort='ondertitel', tekst=x, van=round(max(0, a), 2), tot=round(b, 2), y=.80) for (a, x), b in zip(d, [a for a, _ in d[1:]] + [duur])]


def bord(kop, tekst, van, tot, **k):
    return dict(soort='bord', kop=kop, tekst=tekst, x=.5, y=.150, breedte=.80, touw=True, van=round(van, 2), tot=round(tot, 2), **k)


lagen = [
    dict(soort='onkel', x=.5, y=.815, hoogte=.53, schaduw=False, houding=H, **(dict(stem=[dict(bestand=f'stem/{n}.mp3', van=V[n], woorden=f'stem/{n}.json') for n in W]) if KLAAR else {})),
    dict(soort='ding', naam='kersttafel', x=.5, y=.720, breedte=1.25, belicht=False),
    schuif('soep', soep, schn, .36, .590), schuif('schnitzelbord', schn, kipf, BORD),
    dict(soort='ding', naam='schnitzelberg', x=[[berg, .5], [kipf, .5], [kipf + .4, -.4]], y=[[berg, -.15], [berg + .32, .575], [berg + .42, .555], [berg + .54, .572]], breedte=.36, van=berg, tot=kipf + .45),
    schuif('kipferl', kipf, duur + 1, .43),
    *(dict(soort='lantaarn', x=x, y=y, straal=.045, sterkte=.35) for x, y in ((.062, .47), (.21, .475), (.325, .435), (.922, .43))),
    bord('Voorgerecht', 'Frittatensuppe', soep + .3, schn - .1), bord('Hoofdgerecht', 'Wiener Schnitzel', schn + .3, T('03', 'Und', d=-.15)),
    bord('Nog een hoofdgerecht', 'nog een schnitzel', berg + .35, kipf - .1), bord('Nagerecht', 'Vanillekipferl', kipf + .3, hap - .05),
    bord('Vrolijk kerstfeest!', '', T('06', 'frohe', d=-.35), duur + 1, tag='@de.ski.schnitzel'),
    *sub((V['01'], 'Servus!'), (T('01', 'Heute'), 'Vanavond is het kerstavond,'), (T('01', 'und'), 'en de oom zit al lang aan tafel.'),
         (V['02'], 'Willen jullie mijn kerstmenu horen?'), (T('02', 'Zuerst'), 'Eerst een Frittatensuppe, lekker heet!'),
         (V['03'], 'Dan een schnitzel.'), (T('03', 'Und'), 'En daarna...'), (T('03', 'noch'), 'nog een schnitzel!'), (T('03', 'Es'), 'Het is tenslotte Kerstmis.'),
         (V['04'], 'En als toetje Vanillekipferl.'), (T('04', 'Eines'), 'Eentje voor jullie...'), (T('04', 'na'), 'nou goed, de rest is voor mij!'),
         (V['05'], 'Maar het mooiste aan Kerstmis is niet de schnitzel.'), (T('05', 'Das'), 'Dat zijn jullie!'),
         (V['06'], 'Ik wens jullie allemaal van harte een vrolijk kerstfeest!'), (T('06', 'Lasst'), 'Eet smakelijk.'), (T('06', 'Pfiat'), 'Het ga jullie goed, en tschüss!')),
]
shots = [dict(van=0, zoom=1., naar=1.06, tot=V['02'] - .3), dict(van=V['02'] - .25, zoom=1.4, x=.5, y=.52, naar=1.46, tot=soep), dict(van=soep, zoom=1.),
         dict(van=T('03', 'Und', d=-.12), zoom=1.42, x=.5, y=.55, naar=1.48, tot=berg - .02), dict(van=berg, zoom=1.),
         dict(van=hap, zoom=1.42, x=.5, y=.55, naar=1.48, tot=mooi), dict(van=mooi, zoom=1.15, x=.5, y=.57, naar=1.5, tot=T('05', 'ihr', d=.4)),
         dict(van=wens, zoom=1.12, x=.5, y=.5, naar=1., tot=wens + 2.5)]
VOOR = 2.8
film = dict(formaat='reel', duur=duur, stijl='jaren50', vloeiend='licht', crf=18, achtergrond=dict(naam='kerststube', zoom=1.0),
            licht=dict(x=.53, y=.37, straal=.80, kleur=[255, 190, 110], diepte=.35, sterkte=.45), shots=shots, lagen=lagen,
            voorshots=[dict(duur=VOOR, overvloei=.6, achtergrond=dict(naam='berghut_buiten', zoom=[[0, 1.05], [VOOR, 1.35]], x=.5, y=.62), nacht=dict(ramen_vanaf=.45),
                            lagen=[dict(soort='sneeuw', aantal=170), dict(soort='bord', kop='Kerstavond', tekst='het menu van Onkel Wiener', x=.5, y=.20, breedte=.80, touw=True, van=.1)])],
            geluid=[dict(bestand='../../muziek-kerst/kerst-in-de-alpen.mp3', volume=.20, uitvloeien=2.4)])
json.dump(film, open(f'{M}/film.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('duur', duur, '+', VOOR, '| stem', 'echt' if KLAAR else 'PROEF', '|', V)
json.dump(dict(V=V, soep=soep, schn=schn, berg=berg, kipf=kipf, hap=hap, mooi=mooi, wens=wens, dag=dag, duur=duur), open('/tmp/kt.json', 'w'))
