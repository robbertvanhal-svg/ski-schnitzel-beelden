"""Kerstfilm van de familie Wiener: wandeling in de sneeuw, cadeautjes bij de boom en een feestmaal. Schrijft s1.json, s2.json, s3.json en film.json.
Alle tijden volgen de woorden van de ingesproken zinnen (stem/). Zonder opname werkt het ook, met geschatte tijden (map proef/).

  python bouw.py && python ../../animatie-studio/plak.py film.json uit.mp4
"""
import json
import os
import subprocess

M = os.path.dirname(os.path.abspath(__file__))
Z = {z['id']: z for z in json.load(open(f'{M}/zinnen.json', encoding='utf-8'))}
GEZIN = ('resi', 'poldi', 'wastl')
SJAAL = False


def woorden(n, tekst):
    p = f'{M}/stem/{n}.json'
    if os.path.exists(p):
        return json.load(open(p, encoding='utf-8'))
    uit, q = [], 0.
    for w in tekst.split():
        uit.append([q, .055 * len(w) + .08, w.strip('.,!?:')])
        q += .06 * len(w) + .13 + (.35 if w[-1] in '.!?' else 0)
    return uit


W = {n: woorden(n, z['de']) for n, z in Z.items()}
KLAAR = all(os.path.exists(f'{M}/stem/{n}.mp3') for n in Z)
V = {}


def leg(t, rij):
    """Zet zinnen achter elkaar: rij = [(id, rust ervoor)]. Geeft het einde."""
    for n, rust in rij:
        V[n] = round(t + rust, 2)
        t = V[n] + W[n][-1][0] + W[n][-1][1]
    return round(t, 2)


def T(n, woord, d=0., k=0):
    return round([x[0] for x in W[n] if x[2].lower().startswith(woord.lower())][k] + V[n] + d, 2)


def E(n, d=0.):
    return round(V[n] + W[n][-1][0] + W[n][-1][1] + d, 2)


def stemrij(wie, ids):
    uit = []
    for n in ids:
        if Z[n]['wie'] == 'allen':
            v = V[n] if n == '16' or wie == 'onkel' else T(n, 'Tsch')
            f = n if wie == 'onkel' else f'{n}-{wie}'
            uit.append(dict(bestand=f'stem/{f}.mp3', van=round(v + (0 if wie == 'onkel' else .03 + .04 * GEZIN.index(wie)), 2), woorden=f'stem/{f}.json'))
        elif Z[n]['wie'] == wie:
            uit.append(dict(bestand=f'stem/{n}.mp3', van=V[n], woorden=f'stem/{n}.json'))
    return uit


def H(rij):
    """Houdingen op volgorde; buiten draagt iedereen een sjaal."""
    uit = []
    for t, h in sorted(rij, key=lambda x: x[0]):
        h = dict(basis=h) if isinstance(h, str) else dict(h)
        if SJAAL:
            h['sjaal'] = 1
        uit.append([round(t, 2), h])
    uit[0][0] = 0
    return uit


def figuur(wie, x, y, hoogte, houding, ids, **k):
    l = dict(soort='onkel', x=x, y=y, hoogte=hoogte, houding=H(houding), **k)
    if wie != 'onkel':
        l['uitrusting'] = wie
    if KLAAR:
        l['stem'] = stemrij(wie, ids)
    return l


def in_delen(l, delen):
    """Dezelfde figuur in stukken na elkaar, met of zonder iets in de hand: delen = [(van, tot, vast)]."""
    return [{**l, 'van': a, **({'tot': b} if b else {}), **({'vast': v} if v else {})} for a, b, v in delen]


def bord(kop, tekst, van, tot, **k):
    return dict(soort='bord', kop=kop, tekst=tekst, x=.5, y=.150, breedte=.82, touw=True, van=round(van, 2), tot=round(tot, 2), **k)


def ding(naam, x, y, breedte, van=None, tot=None, **k):
    l = dict(soort='ding', naam=naam, x=x, y=y, breedte=breedte, **k)
    if van is not None:
        l['van'] = round(van, 2)
    if tot is not None:
        l['tot'] = round(tot, 2)
    return l


def ondertitels(ids, duur):
    begin = []
    for n in ids:
        d = Z[n]['de'].split()
        eerst = [0] + [i + 1 for i, x in enumerate(d[:-1]) if x[-1] in '.!?']
        nl = Z[n]['nl']
        kies = [0, eerst[min(1, len(eerst) - 1)]] if len(nl) > 1 else [0]
        if n == '02':
            kies = [0, eerst[-1]]
        begin += [(V[n] + W[n][min(i, len(W[n]) - 1)][0] - .05, E(n, .55), x) for i, x in zip(kies, nl)]
    uit = []
    for i, (a, b, x) in enumerate(begin):
        b = min(b, begin[i + 1][0]) if i + 1 < len(begin) else min(b + .6, duur)
        uit.append(dict(soort='ondertitel', tekst=x, van=round(max(0, a), 2), tot=round(b, 2), y=.80))
    return uit


def shot(van, tot, zoom=1., x=.5, y=.5, naar=None):
    s = dict(van=round(max(0, van), 2), zoom=zoom, x=x, y=y)
    if naar:
        s.update(naar=naar, tot=round(tot, 2))
    return s


def schrijf(naam, ids, duur, **spec):
    spec = dict(formaat='reel', duur=round(duur, 2), stijl='jaren50', vloeiend='licht', crf=14, maat=False, **spec)
    json.dump(spec, open(f'{M}/{naam}.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    s = dict(bestand=f'{naam}.json')
    if KLAAR:                                                          # alle stemmen van deze scene in een wav, voor plak.py
        G = [z for w in ('onkel', *GEZIN) for z in stemrij(w, ids)]
        F = [f"[{i}:a]aresample=48000,adelay={int(g['van'] * 1000)}:all=1[a{i}]" for i, g in enumerate(G)]
        F.append(''.join(f'[a{i}]' for i in range(len(G))) + f'amix={len(G)}:normalize=0,apad[a]')
        c = ['ffmpeg', '-v', 'error', '-y']
        for g in G:
            c += ['-i', f"{M}/{g['bestand']}"]
        subprocess.run(c + ['-filter_complex', ';'.join(F), '-map', '[a]', '-t', f'{duur:.3f}', '-ac', '1', f'{M}/stem/{naam}.wav'], check=True)
        s['stem'] = f'stem/{naam}.wav'
    return s


STIL = [0, 0, 0]                                                       # mond dicht zolang een ander praat
rust = lambda x=0, **k: dict(basis='sta', mond=STIL, kijk=[x, 0], **k)
blij = lambda x=0, **k: dict(basis='sta', kijk=[x, 0], **k)
scenes = []

# ---------------------------------------------------------------- 1. kerstwandeling
SJAAL = True
stop = 2.5                                                             # dan staan ze stil
t = leg(0, [('01', .6)])
t = leg(t, [('02', .55), ('03', .60)])
gooi = round(t + .30, 2)
raak = round(gooi + .42, 2)
t = leg(raak, [('04', 1.0), ('05', .45)])
duur = t + 1.35


def loop(stap, faseverschil=0., maat=1.):
    """Stapcyclus schuin naar rechts, armen los langs het lijf."""
    K, i, x = [], 0, faseverschil
    while x < stop - .15:
        s = 1 if i % 2 else -1
        K.append([x, dict(draai=52, mond=[0, 0, .9], pos=[0, 0, .015 if i % 2 else .035], hoofd=[0, 3 * s, -26],
                          vL=[.14, -.24 * s * maat, .2 + (.09 if s < 0 else 0)], vR=[-.14, .24 * s * maat, .2 + (.09 if s > 0 else 0)],
                          L=[.36, .17 * s - .1, .96], R=[-.36, -.17 * s - .1, .96])])
        x += stap
        i += 1
    return K


def aankomst(x):
    return [[0, x - .50], [stop, x]]


Y1, Y2, HG = .715, .770, .385
onkel = figuur('onkel', aankomst(.375), Y1, HG, [*loop(.58), [stop, 'vertel'], [E('01', .1), blij(1)], [V['02'] + .3, blij(1)], [V['03'], rust(-1)],
                                                 [gooi - .1, rust(0)], [raak, dict(basis='schrik', knip=1)], [raak + .65, dict(basis='schouders', mond=STIL)],
                                                 [V['04'] - .1, 'pasop'], [E('04', .1), dict(basis='sta', frons=.6, mond=STIL)], [V['05'] + .7, dict(basis='trots')], [E('05', .2), dict(basis='verliefd')]], ['01', '04'])
resi = figuur('resi', aankomst(.635), Y1, HG, [*loop(.60, .1), [stop, blij(-1)], [V['02'] - .1, 'wijs_rechts'], [T('02', 'Und', -.1), dict(basis='verliefd')],
                                               [V['03'], rust(-1)], [raak + .1, dict(basis='schrik', mond=[0, .5, .2])], [raak + .9, dict(basis='verliefd')], [V['05'], blij(1)], [E('05', .1), dict(basis='verliefd')]], ['02'])
wastl = figuur('wastl', aankomst(.14), Y2, HG, [*loop(.48, .05, .85), [stop, blij(1)], [V['02'] + .2, blij(1)], [V['03'] - .35, dict(basis='geheim', L=[.20, -.36, 1.12])],
                                                [gooi - .28, dict(L=[.30, .02, 1.46], R=[-.30, -.24, 1.05], romp=[-6, 0, 0], draai=20, mond=[0, .4, .6])],
                                                [gooi, dict(L=[.36, -.32, 1.16], R=[-.34, -.10, .97], romp=[12, 0, 0], draai=35, mond=[0, .6, .6])],
                                                [raak + .4, dict(basis='verliefd')], [V['04'], dict(basis='schouders')], [V['05'], blij(1)], [E('05', .1), 'knipoog']], ['03'])
poldi = figuur('poldi', aankomst(.855), Y2, HG, [*loop(.50, .15, .85), [stop, blij(-1)], [V['02'], blij(-1)], [V['03'], rust(-1)], [raak + .1, dict(basis='schrik')],
                                                 [V['04'], dict(basis='verliefd')], [V['05'] - .1, 'juich'], [T('05', 'Genau', -.1), dict(basis='vertel', kijk=[-1, .4], hoofd=[0, 4, -14])], [E('05', .1), dict(basis='verliefd')]], ['05'])
bal = dict(naam='sneeuwbal', hand='L', breedte=.075, anker=[.5, .62])
lagen = [dict(soort='sneeuw', aantal=170), resi,
         *in_delen(onkel, [(0, raak, None), (raak, None, dict(naam='sneeuwkap', hand='hoed', breedte=.30, anker=[.5, .98]))]),
         *in_delen(wastl, [(0, V['03'] - .35, None), (V['03'] - .35, gooi, bal), (gooi, None, None)]), poldi,
         ding('sneeuwbal', [[gooi, .215], [gooi + .22, .285], [raak, .355]], [[gooi, .535], [gooi + .22, .375], [raak, .375]], .055, gooi, raak, belicht=False),
         bord('Kerstmis', 'bij de familie Wiener', .1, V['02'] - .5), *ondertitels(['01', '02', '03', '04', '05'], duur)]
scenes.append(schrijf('s1', ['01', '02', '03', '04', '05'], duur, achtergrond=dict(naam='kerstpad', zoom=1.0), lagen=lagen,
                      licht=dict(x=.72, y=.55, straal=.85, flakker=False, kleur=[255, 205, 150], diepte=.22, sterkte=.28),
                      shots=[shot(0, 0), shot(V['02'] - .25, V['03'] - .45, 1.32, .62, .44, 1.40), shot(V['03'] - .40, gooi - .3, 1.85, .19, .55, 1.95),
                             shot(gooi - .28, 0), shot(raak + .60, E('04', .2), 1.75, .385, .42, 1.85), shot(V['05'] - .2, duur, 1.12, .5, .52, 1.0)]))

# ---------------------------------------------------------------- 2. cadeautjes
SJAAL = False
t = leg(0, [('06', .55)])
plop = round(t + .45, 2)                                               # de hoed springt van zijn krullen
t = leg(plop, [('07', .95), ('08', .60), ('09', .70)])
geef = round(t + .15, 2)
t = leg(geef, [('10', .55)])
duur = t + 1.0
hoed = T('06', 'Schaut', -.12)
Y1, Y2, HG = .730, .780, .385
breze = V['08'] - .25
hart = V['09'] - .30
houvast = dict(L=[.26, -.37, 1.06], R=[-.26, -.37, 1.06])
vasthart = dict(L=[.17, -.40, 1.16], R=[-.16, -.38, 1.10])
wastl = figuur('wastl', .14, Y2, HG, [[0, 'juich'], [T('06', 'Schaut'), blij(1)], [plop + .1, dict(basis='schrik')], [V['07'], dict(basis='verliefd')], [breze - .05, dict(**houvast, mond=[0, 0, 1])],
                                      [T('08', 'Für', -.1), dict(**houvast, mond=[0, 0, .6], knip=.5, hoofd=[-4, 6, 0])], [V['09'], dict(**houvast, mond=[0, 0, 1], kijk=[1, 0])]], ['08'])
onkel = figuur('onkel', .375, Y1, HG, [[0, blij(1)], [hoed, dict(basis='trots')], [plop + .1, dict(basis='schrik', kijk=[1, .8])], [V['07'], dict(basis='schouders', mond=STIL)], [V['08'], blij(-1)],
                                       [hart - .1, dict(**vasthart, mond=[0, 0, 1], kijk=[1, 0], hoofd=[0, 5, 14])], [T('09', 'Von', -.1), dict(**vasthart, mond=[0, 0, 1], hoofd=[-3, 8, 12], knip=.4)],
                                       [geef, blij(1)], [T('10', 'du'), dict(basis='verliefd')]], ['09'])
resi = figuur('resi', .635, Y1, HG, [[0, blij(1)], [hoed, dict(basis='verliefd')], [plop + .1, dict(basis='schrik', kijk=[1, .8])], [V['07'] - .1, dict(basis='schouders')], [T('07', 'Deine', -.1), 'vertel'],
                                     [V['08'], blij(-1)], [hart + .4, dict(basis='sta', verr=1, kijk=[-1, 0], mond=[.3, 0, .3])], [T('09', 'Von'), dict(basis='verliefd')], [geef - .05, blij(-1)],
                                     [V['10'] - .05, dict(basis='armen_wijd', hoofd=[0, 4, -12])], [T('10', 'mein', -.1), dict(basis='sta', hoofd=[0, 10, -14], knip=1)]], ['07', '10'])
poldi = figuur('poldi', .835, Y2, HG, [[0, 'juich'], [T('06', 'Schaut', -.1), 'trots'], [T('06', 'Hut', -.15), 'armen_wijd'], [plop - .25, dict(basis='sta', rek=.93, mond=[.4, 0, .2], kijk=[0, 1])],
                                       [plop, dict(basis='schrik', rek=1.08, kijk=[.3, 1])], [V['07'], dict(basis='schouders', mond=STIL)], [E('07', .1), dict(basis='verliefd')], [V['08'], blij(-1)], [V['09'], blij(-1)],
                                       [geef, dict(basis='verliefd')]], ['06'])
KOP = (.835, .440)                                                     # waar de hoed op zijn hoofd zit
TOP = (.905, .378)
lagen = [ding('hoed', [[plop, KOP[0]], [plop + .30, .87], [plop + .62, TOP[0]]], [[plop, KOP[1]], [plop + .30, .300], [plop + .62, TOP[1]]], .185, plop, None, draai=[[plop, 0], [plop + .30, 200], [plop + .62, 346]]),
         *in_delen(resi, [(0, geef, None), (geef, None, dict(naam='kersthart', hand='hoed', breedte=.20, anker=[.5, -.52]))]),
         *in_delen(onkel, [(0, hart, None), (hart, geef, dict(naam='kersthart_los', hand='L', breedte=.23, anker=[.78, .55])), (geef, None, None)]),
         *in_delen(wastl, [(0, breze, None), (breze, None, dict(naam='reuzenbreze', hand='L', breedte=.47, anker=[.76, .55]))]),
         *in_delen(poldi, [(0, hoed, None), (hoed, plop, dict(naam='hoed', hand='hoed', breedte=.24, anker=[.55, 1.28])), (plop, None, None)]),
         ding('cadeau_rood', .69, .845, .17, None, hoed), ding('cadeau_groen', .275, .850, .19, None, breze), ding('cadeau_blauw', .50, .835, .15, None, hart),
         bord('Cadeautjes!', 'eerst een hoed voor Poldi', .15, plop - .2), bord('Een reuzenbreze', 'voor hele grote noodgevallen', breze + .25, hart - .2), bord('Voor Resi', 'met heel zijn hart', hart + .35, duur - .3),
         *ondertitels(['06', '07', '08', '09', '10'], duur)]
scenes.append(schrijf('s2', ['06', '07', '08', '09', '10'], duur, achtergrond=dict(naam='kerststube', zoom=1.0), lagen=lagen,
                      licht=dict(x=.53, y=.37, straal=.80, kleur=[255, 190, 110], diepte=.35, sterkte=.45),
                      shots=[shot(0, 0), shot(hoed - .02, plop - .1, 1.50, .74, .53, 1.6), shot(plop - .06, 0), shot(V['07'] - .15, E('07', .1), 1.42, .70, .47, 1.5),
                             shot(breze - .04, hart - .1, 1.62, .24, .515, 1.70), shot(hart - .04, geef - .1, 1.38, .50, .50, 1.46), shot(geef - .03, duur, 1.46, .53, .50, 1.6)]))

# ---------------------------------------------------------------- 3. feestmaal en kerstwens
t = leg(0, [('11', .45), ('12', .75), ('13', .50), ('14', .85), ('15', .65), ('16', .45), ('17', .95)])
duur = t + 1.7
berg = T('11', 'Es', .15)
wens, dag = V['16'] - .1, V['17'] - .1
Y1, Y2, HG = .760, .748, .42
omlaag = dict(kijk=[0, -.9])
onkel = figuur('onkel', .375, Y1, HG, [[0, 'armen_wijd'], [T('11', 'jetzt', -.1), 'vertel'], [berg + .3, dict(basis='armen_wijd')], [V['12'], blij(1)], [V['13'], dict(basis='sta', mond=STIL, kijk=[1, 0])],
                                       [T('13', 'Sogar'), dict(basis='schrik', kijk=[1, 0])], [E('13', .1), dict(basis='verliefd')], [V['14'] - .1, 'vertel'], [T('14', 'Das', -.1), dict(basis='denk')],
                                       [T('14', 'sitzt', -.1), dict(basis='verliefd')], [V['15'] - .1, 'armen_wijd'], [wens, 'juich'], [dag, 'vertel'], [T('17', 'Tsch', -.35), 'zwaai']], ['11', '14', '15', '16', '17'], schaduw=False)
resi = figuur('resi', .625, Y1, HG, [[0, blij(-1)], [berg + .3, dict(basis='verliefd')], [V['12'], blij(1)], [V['13'] - .1, 'vertel'], [T('13', 'Sogar', -.1), dict(basis='knipoog', kijk=[-1, 0])], [V['14'], blij(-1)],
                                     [T('14', 'sitzt'), dict(basis='verliefd')], [V['15'], blij(0)], [wens, 'juich'], [dag, blij(0)], [T('17', 'Tsch', -.3), 'zwaai']], ['13', '16', '17'], schaduw=False)
wastl = figuur('wastl', .13, Y2, HG, [[0, blij(1)], [berg + .35, dict(basis='schrik', mond=[0, .6, .4])], [berg + 1.2, dict(basis='verliefd')], [V['12'], rust(1)], [V['13'], blij(1)], [V['14'], blij(1)],
                                      [T('14', 'sitzt', .15), dict(basis='verliefd')], [V['15'], blij(0)], [wens, 'juich'], [dag, 'knipoog'], [T('17', 'Tsch', -.25), 'zwaai']], ['16', '17'], schaduw=False)
poldi = figuur('poldi', .865, Y2, HG, [[0, blij(-1)], [berg + .35, 'juich'], [V['12'] - .1, dict(basis='vertel', **{'kijk': [-1, -.6]})], [T('12', 'gehört', -.1), 'trots'], [V['13'], rust(-1)], [T('13', 'Sogar'), dict(basis='verliefd')], [V['14'], blij(-1)],
                                       [T('14', 'sitzt', .1), dict(basis='verliefd')], [V['15'], blij(0)], [wens, 'juich'], [dag, blij(0)], [T('17', 'Tsch', -.2), 'zwaai']], ['12', '16', '17'], schaduw=False)
lagen = [resi, onkel, wastl, poldi, ding('feesttafel', .5, .720, 1.25, belicht=False),
         ding('schnitzelberg', .5, [[berg, -.15], [berg + .32, .540], [berg + .42, .522], [berg + .54, .538]], .25, berg),
         *(dict(soort='lantaarn', x=x, y=.518, straal=.040, sterkte=.30) for x in (.243, .748)),
         bord('Feestmaal', 'schnitzel voor iedereen', .2, V["12"] - .2),
         bord('Zalig kerstfeest!', 'van de familie Wiener', wens - .15, duur + 1, tag='@de.ski.schnitzel'), *ondertitels(['11', '12', '13', '14', '15', '16', '17'], duur)]
scenes.append(schrijf('s3', ['11', '12', '13', '14', '15', '16', '17'], duur, achtergrond=dict(naam='kerststube', zoom=1.0), lagen=lagen,
                      licht=dict(x=.53, y=.37, straal=.80, kleur=[255, 190, 110], diepte=.35, sterkte=.45),
                      shots=[shot(0, 0), shot(V['12'] - .15, E('12', .1), 1.75, .80, .49, 1.85), shot(V['13'] - .15, V['14'] - .3, 1.40, .52, .47, 1.46),
                             shot(V['14'] - .2, V['15'] - .15, 1.42, .40, .46, 1.0), shot(wens - .02, duur, 1.10, .5, .47, 1.0)]))

json.dump(dict(scenes=scenes, overgang=.45, muziek=dict(bestand='../../muziek-kerst/kerst-in-de-alpen.mp3', volume=.17, uitvloeien=2.2)), open(f'{M}/film.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('stem', 'echt' if KLAAR else 'PROEF', [json.load(open(f"{M}/{s['bestand']}"))['duur'] for s in scenes])
json.dump(dict(V=V, gooi=gooi, raak=raak, stop=stop, hoed=hoed, plop=plop, breze=breze, hart=hart, geef=geef, berg=berg, wens=wens, dag=dag), open('/tmp/kf.json', 'w'))
