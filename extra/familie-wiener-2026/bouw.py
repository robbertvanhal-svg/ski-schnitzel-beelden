"""Schrijft film.json: Onkel Wiener stelt zijn gezin voor. Alle tijden volgen de woorden van de ingesproken zinnen (stem/).

  python bouw.py muziek.mp3 && python ../../animatie-studio/maak.py film.json uit.mp4
"""
import json
import os
import sys

M = os.path.dirname(os.path.abspath(__file__))
Z = json.load(open(f'{M}/zinnen.json', encoding='utf-8'))
RUST = {'02': .35, '03': .55, '04': .25, '05': .45, '06': .75, '07': .75, '08': .45, '09': .8, '10': .8, '11': .35}     # stilte voor de zin
WIE = ('onkel', 'resi', 'poldi', 'wastl')
W, V, t = {}, {}, .3


def woorden(n, tekst=''):
    p = f'{M}/stem/{n}.json'
    if os.path.exists(p):
        return json.load(open(p, encoding='utf-8'))
    uit, q = [], 0.                                                     # proefopstelling zolang er nog geen opname is
    for w in tekst.split():
        uit.append([q, .055 * len(w) + .08, w.strip('.,!?')])
        q += .06 * len(w) + .13 + (.35 if w[-1] in '.!?' else 0)
    return uit


for z in Z:
    n = z['id']
    W[n] = woorden(n, z['de'])
    t += RUST.get(n, 0)
    V[n] = round(t, 2)
    t += W[n][-1][0] + W[n][-1][1]
duur = round(t + 1.7, 2)
KLAAR = all(os.path.exists(f"{M}/stem/{z['id']}.mp3") for z in Z)


def T(n, woord, d=0., k=0):
    return round([x[0] for x in W[n] if x[2].lower().startswith(woord.lower())][k] + V[n] + d, 2)


def E(n):
    return round(V[n] + W[n][-1][0] + W[n][-1][1], 2)


dag = T('11', 'Tsch')
STEM = {w: [] for w in WIE}
for z in Z:
    w = 'onkel' if z['wie'] == 'allen' else z['wie']
    STEM[w].append(dict(bestand=f"stem/{z['id']}.mp3", van=V[z['id']], woorden=f"stem/{z['id']}.json"))
for w in WIE[1:]:
    STEM[w].append(dict(bestand=f'stem/11-{w}.mp3', van=round(dag + .06 * WIE.index(w), 2), woorden=f'stem/11-{w}.json'))

DICHT = [0, 0, 0]                                                       # mond dicht zolang een ander praat
stil = dict(basis='sta', mond=DICHT)
r, p, w = V['02'] - .55, V['06'] - .6, V['07'] - .6                     # Resi, Poldi en Wastl komen in beeld
slot = V['11'] - .1
HOUDING = {
    'onkel': [[0, 'zwaai'], [T('01', 'Mich', -.1), 'trots'], [T('01', 'Aber', -.1), 'vertel'], [T('01', 'meine', -.1), 'armen_wijd'], [r + .3, dict(basis='wijs_rechts')],
              [T('02', 'Die', -.1), 'knipoog'], [V['03'], dict(basis='sta', mond=DICHT, kijk=[1, 0])], [T('03', 'hinter', -.1), dict(basis='schouders', mond=DICHT)],
              [V['04'] - .1, 'pasop'], [V['05'], dict(basis='schrik', mond=[0, .3, 0])], [p, dict(basis='trots', mond=DICHT)], [w, dict(basis='sta', mond=DICHT, kijk=[-1, 0])],
              [V['09'], dict(basis='denk', mond=DICHT)], [V['10'] - .1, 'schouders'], [T('10', 'Und', -.1), 'vertel'], [T('10', 'Schreib', -.1), 'armen_wijd'], [slot, 'zwaai']],
    'resi': [[r, stil], [r + .7, 'zwaai'], [T('03', 'Einer', -.1), 'vertel'], [T('03', 'Und', -.1), 'denk'], [T('03', 'hinter', -.15), 'trots'],
             [V['04'], dict(basis='denk', mond=DICHT)], [V['05'] - .1, 'pasop'], [E('05') + .15, 'knipoog'], [p, stil], [w, dict(basis='sta', mond=DICHT, kijk=[-1, 0])],
             [V['10'], dict(basis='verliefd', mond=DICHT)], [slot, 'zwaai']],
    'poldi': [[p, stil], [p + .6, 'zwaai'], [T('06', 'Papa', -.1), 'schouders'], [T('06', 'Meine', -.1), 'vertel'], [T('06', 'stärker', -.1), 'trots'],
              [w, dict(basis='sta', mond=DICHT, kijk=[-1, 0])], [V['08'] - .1, dict(basis='vertel', kijk=[-1, 0])], [E('08'), dict(basis='sta', kijk=[-1, 0])], [E('09') + .1, dict(basis='schrik', mond=[0, .4, 0])],
              [T('10', 'Und', -.1), dict(basis='trots', mond=DICHT)], [slot, 'zwaai']],
    'wastl': [[w, stil], [w + .7, 'sta'], [T('07', 'Ich', -.1), 'trots'], [T('07', 'Für', -.1), 'geheim'], [V['08'], dict(basis='sta', mond=DICHT, kijk=[1, 0])],
              [V['09'] - .1, dict(basis='denk', kijk=[1, 0])], [E('09') + .1, dict(basis='knipoog', mond=DICHT)], [T('10', 'Und', -.1), stil], [slot, 'zwaai']],
}
PLEK = {'onkel': (.36, .715, 0), 'resi': (.655, .715, r), 'wastl': (.17, .775, w), 'poldi': (.835, .775, p)}
VER = {'resi': 1.35, 'poldi': 1.35, 'wastl': -.35}


def figuur(wie):
    x, y, van = PLEK[wie]
    l = dict(soort='onkel', y=y, hoogte=.40, houding=HOUDING[wie], x=x)
    if wie != 'onkel':
        l.update(uitrusting=wie, van=round(van, 2), x=[[round(van, 2), VER[wie]], [round(van + .6, 2), x]])
    if KLAAR:
        l['stem'] = STEM[wie]
    return l


def bord(kop, tekst, van, tot, **k):
    return dict(soort='bord', kop=kop, tekst=tekst, x=.5, y=.155, breedte=.80, touw=True, van=round(van, 2), tot=round(tot, 2), **k)


def ondertitels():
    begin = []
    for z in Z:
        n = z['id']
        eerst = [0] + [i + 1 for i, x in enumerate(z['de'].split()[:-1]) if x[-1] in '.!?']       # begin van elke Duitse zin
        kies = [0, eerst[1] if n == '10' else eerst[-1]] if len(z['nl']) > 1 else [0]
        for i, tekst in zip(kies, z['nl']):
            begin.append((round(V[n] + W[n][min(i, len(W[n]) - 1)][0] - .05, 2), tekst))
    return [dict(soort='ondertitel', tekst=x, van=max(0, a), tot=b, y=.80) for (a, x), b in zip(begin, [a for a, _ in begin[1:]] + [duur])]


naar = T('10', 'Und', -.12)
shots = [dict(van=0, zoom=1.36, x=.38, y=.475, naar=1.42, tot=round(r - .05, 2)), dict(van=round(r, 2), zoom=1.), dict(van=round(V['03'] - .12, 2), zoom=1.45, x=.64, y=.48, naar=1.5, tot=round(V['04'] - .15, 2)),
         dict(van=round(V['04'] - .12, 2), zoom=1.3, x=.5, y=.52), dict(van=round(V['05'] - .3, 2), zoom=1.75, x=.655, y=.49, naar=1.85, tot=round(p - .05, 2)),
         dict(van=round(p, 2), zoom=1.), dict(van=round(p + .8, 2), zoom=1.38, x=.70, y=.475, naar=1.44, tot=round(w - .05, 2)),
         dict(van=round(w, 2), zoom=1.), dict(van=round(w + .8, 2), zoom=1.38, x=.30, y=.475, naar=1.44, tot=round(V['08'] - .2, 2)),
         dict(van=round(V['08'] - .15, 2), zoom=1.), dict(van=round(V['09'] - .55, 2), zoom=1.75, x=.20, y=.55, naar=1.85, tot=round(V['10'] - .2, 2)),
         dict(van=round(V['10'] - .15, 2), zoom=1.)]
film = dict(formaat='reel', duur=duur, stijl='jaren50', vloeiend='licht', crf=18, achtergrond=dict(naam='bergdorp', zoom=1.0),
            shots=shots, geluid=[dict(bestand=sys.argv[1] if len(sys.argv) > 1 else 'muziek.mp3', volume=.16, uitvloeien=2.)],
            lagen=[dict(soort='sneeuw', aantal=90), figuur('onkel'), figuur('resi'), figuur('wastl'), figuur('poldi'),
                   bord('Familie Wiener', 'even kennismaken', .1, r - .1),
                   bord('Tante Resi', 'de baas in huis', r + .3, V['04'] - .1), bord('Poldi', 'krullen sterker dan elke hoed', p + .4, w - .1),
                   bord('Wastl', 'altijd een Breze bij zich', w + .4, V['08'] - .1), bord('Wie is jouw favoriet?', 'Onkel, Resi, Poldi of Wastl', naar + .2, duur + 1, tag='@de.ski.schnitzel'),
                   *ondertitels()])
json.dump(film, open(f'{M}/film.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('duur', duur, '| stem', 'echt' if KLAAR else 'PROEF', '|', V)
