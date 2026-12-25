"""Kerstfilm van de familie Wiener: kerstwandeling met sneeuwballen, pakjes bij de boom en een feestmaal. Schrijft s1..s4.json en film.json.
Alle tijden volgen de woorden van de ingesproken zinnen (stem/). Zonder opname werkt het ook, met geschatte tijden.
De figuren bewegen met animatie-studio/beweging.py: hier staan alleen de doelen (houdingen, looproutes, waar ze naar kijken en wat ze doen).

  python bouw.py && python ../../animatie-studio/plak.py film.json uit.mp4
"""
import json
import math
import os
import random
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
V = {}


def zin(t, n, rust=0.):
    """Zet zin n neer op t + rust en geeft het einde."""
    V[n] = round(t + rust, 2)
    return E(n)


def T(n, woord, d=0., k=0):
    return round([x[0] for x in W[n] if x[2].lower().startswith(woord.lower())][k] + V[n] + d, 2)


def E(n, d=0.):
    return round(V[n] + W[n][-1][0] + W[n][-1][1] + d, 2)


def heeft(n):
    return os.path.exists(f'{M}/stem/{n}.mp3')


def stemrij(wie, ids):
    uit = []
    for n in ids:
        if not heeft(n):
            continue
        if Z[n]['wie'] == 'allen':
            v = V[n] if n == '16' or wie == 'onkel' else T(n, 'Tsch')
            f = n if wie == 'onkel' else f'{n}-{wie}'
            uit.append(dict(bestand=f'stem/{f}.mp3', van=round(v + (0 if wie == 'onkel' else .03 + .04 * GEZIN.index(wie)), 2), woorden=f'stem/{f}.json'))
        elif Z[n]['wie'] == wie:
            uit.append(dict(bestand=f'stem/{n}.mp3', van=V[n], woorden=f'stem/{n}.json'))
    return uit


def lijn(*K):
    return dict(lijn=[[round(t, 2), round(x, 3)] for t, x in K])


def H(rij):
    uit = []
    for t, h in sorted(rij, key=lambda x: x[0]):
        h = dict(basis=h) if isinstance(h, str) else dict(h)
        if SJAAL:
            h['sjaal'] = 1
        uit.append([round(t, 2), h])
    uit[0][0] = 0
    return uit


def figuur(wie, plek, y, hoogte, houding, ids, x=None, vast=(), acties=(), kijk=(), pas=.42, wereld=None, **k):
    """plek = {naam: x} van iedereen; hij kijkt vanzelf naar wie er praat. kijk = [(tijd, x of None of naam)] gaat voor."""
    A = [(0, None)]
    for n in ids:
        w = Z[n]['wie']
        if w not in ('allen', wie):
            A += [(V[n] + .12 + .06 * (len(wie) % 3), plek[w]), (E(n, .9), None)]
        elif w == wie:
            A += [(V[n] - .1, None)]
    vrij = [(a, b) for a, b, _ in kijk]
    A = [a for a in A if not any(p <= a[0] < q for p, q in vrij)] + [z for a, b, q in kijk for z in ((a, plek.get(q, q) if isinstance(q, str) else q), (b, None))]
    B = dict(zaad=dict(onkel=1, resi=2, poldi=3, wastl=4)[wie], pas=pas, aandacht=[[round(t, 2), q] for t, q in sorted(A, key=lambda z: z[0])],
             acties=[[round(t, 2), n, m] for t, n, m in acties])
    if wereld:
        B['wereld'] = wereld['lijn']
    l = dict(soort='onkel', x=x or plek[wie], y=y, hoogte=hoogte, houding=H(houding), beweging=B, **k)
    if wie != 'onkel':
        l['uitrusting'] = wie
    if vast:
        l['vast'] = list(vast)
    s = stemrij(wie, ids)
    if s:
        l['stem'] = s
    return l


def pak(naam, hand, breedte, anker, van=None, tot=None, **k):
    v = dict(naam=naam, hand=hand, breedte=breedte, anker=anker, **k)
    if van is not None:
        v['van'] = round(van, 2)
    if tot is not None:
        v['tot'] = round(tot, 2)
    return v


def bord(kop, tekst, van, tot, **k):
    return dict(soort='bord', kop=kop, tekst=tekst, x=.5, y=.150, breedte=.82, touw=True, van=round(van, 2), tot=round(tot, 2), **k)


def ding(naam, x, y, breedte, van=None, tot=None, **k):
    l = dict(soort='ding', naam=naam, x=x, y=y, breedte=breedte, **k)
    if van is not None:
        l['van'] = round(van, 2)
    if tot is not None:
        l['tot'] = round(tot, 2)
    return l


def boog(t0, t1, p, q, top, n=9):
    """Worp van p naar q met een boog van 'top' beeldhoogtes erboven. Geeft (x, y) als lijn."""
    X, Y = [], []
    for i in range(n):
        u = i / (n - 1)
        X.append((t0 + (t1 - t0) * u, p[0] + (q[0] - p[0]) * u))
        Y.append((t0 + (t1 - t0) * u, p[1] + (q[1] - p[1]) * u - 4 * top * u * (1 - u)))
    return lijn(*X), lijn(*Y)


def snippers(t, x, y, zaad=1, n=16):
    """Papiersnippers die uit een pakje spatten en naar beneden dwarrelen."""
    r, uit = random.Random(zaad), []
    for i in range(n):
        vx, vy, d = r.uniform(-.34, .34), r.uniform(-.75, -.38), r.uniform(1.1, 1.6)
        P = [(t + d * j / 10, d * j / 10) for j in range(11)]
        uit.append(ding('snipper_' + ('rood', 'geel', 'groen', 'wit')[i % 4], lijn(*((a, x + vx * (1 - math.exp(-2.2 * q)) / 1.4 + .012 * math.sin(9 * q + i)) for a, q in P)),
                        lijn(*((a, y + vy * (1 - math.exp(-3 * q)) / 3 + .155 * q * q) for a, q in P)), r.uniform(.022, .038), t, t + d, draai=lijn((t, 0), (t + d, r.uniform(-700, 700))), belicht=False))
    return uit


def ondertitels(ids, duur):
    begin = []
    for n in ids:
        d, nl = Z[n]['de'].split(), Z[n]['nl']
        eerst = [0] + [i + 1 for i, x in enumerate(d[:-1]) if x[-1] in '.!?']
        begin += [(V[n] + W[n][min(i, len(W[n]) - 1)][0] - .05, E(n, .55), x) for i, x in zip(eerst, nl)]
    uit = []
    for i, (a, b, x) in enumerate(begin):
        b = min(b, begin[i + 1][0]) if i + 1 < len(begin) else min(b + .4, duur)
        uit.append(dict(soort='ondertitel', tekst=x, van=round(max(0, a), 2), tot=round(b, 2), y=.80))
    return uit


def shot(van, tot=None, zoom=1., x=.5, y=.5, naar=None):
    s = dict(van=round(max(0, van), 2), zoom=zoom, x=x, y=y)
    if naar:
        s.update(naar=naar, tot=round(tot, 2))
    return s


def schrijf(naam, ids, duur, **spec):
    spec = dict(formaat='reel', duur=round(duur, 2), stijl='jaren50', vloeiend=True, crf=14, maat=False, **spec)
    json.dump(spec, open(f'{M}/{naam}.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    s = dict(bestand=f'{naam}.json')
    G = [z for w in ('onkel', *GEZIN) for z in stemrij(w, ids)]
    if G:                                                              # alle stemmen van deze scene in een wav, voor plak.py
        F = [f"[{i}:a]aresample=48000,adelay={int(g['van'] * 1000)}:all=1[a{i}]" for i, g in enumerate(G)]
        F.append(''.join(f'[a{i}]' for i in range(len(G))) + f'amix={len(G)}:normalize=0,apad[a]')
        c = ['ffmpeg', '-v', 'error', '-y']
        for g in G:
            c += ['-i', f"{M}/{g['bestand']}"]
        subprocess.run(c + ['-filter_complex', ';'.join(F), '-map', '[a]', '-t', f'{duur:.3f}', '-ac', '1', f'{M}/stem/{naam}.wav'], check=True)
        s['stem'] = f'stem/{naam}.wav'
    return s


LACH, STIL = [0, 0, 1], [0, 0, .35]                                    # luisteren met een glimlach
LOS = dict(L=[.36, -.12, .93], R=[-.36, -.12, .93])
VOUW = dict(L=[.09, -.36, 1.01], R=[-.09, -.36, .99])
ZIJ = dict(L=[.34, -.06, .97], R=[-.37, -.12, .92])                    # een hand in de zij
los = lambda **k: dict(**LOS, **{'mond': LACH, **k})
vouw = lambda **k: dict(**VOUW, **{'mond': LACH, **k})
zij = lambda **k: dict(**ZIJ, **{'mond': LACH, **k})
vertel = lambda **k: dict(basis='vertel', **k)
BUITEN = dict(x=.72, y=.55, straal=.85, flakker=False, kleur=[255, 205, 150], diepte=.22, sterkte=.28)
BINNEN = dict(x=.53, y=.37, straal=.80, kleur=[255, 190, 110], diepte=.35, sterkte=.45)
scenes, KF, HG = [], {}, .385

# ================================================================ 1. samen door de dorpsstraat
SJAAL = True
ids = ['01']
duur = zin(0, '01', .9) + 1.0
P = dict(resi=.845, onkel=.605, wastl=.355, poldi=.135)
TEMPO = .30                                                            # beeldbreedtes per seconde
grond = lijn((-3, -3 * TEMPO), (-1, -TEMPO), (duur + 1, (duur + 1) * TEMPO), (duur + 3, (duur + 3) * TEMPO))
mee = lambda f, x0: lijn((-3, x0 + 3 * f * TEMPO), (-1, x0 + f * TEMPO), (duur + 1, x0 - (duur + 1) * f * TEMPO), (duur + 3, x0 - (duur + 3) * f * TEMPO))
drijf = lambda wie, a, f: lijn(*((t, P[wie] + a * math.sin(f * t + a * 90)) for t in [i * .5 - 1 for i in range(int(duur * 2) + 6)]))      # nooit precies in de pas
Y1, Y2 = .660, .710                                                    # hoog genoeg: de ondertitel mag niet over de lopende voeten
resi = figuur('resi', P, Y1, HG, [[0, los()], [T('01', 'Vor'), los(knip=.5)], [E('01', -.4), los()]], ids, x=drijf('resi', .012, .9), pas=.43, wereld=grond)
onkel = figuur('onkel', P, Y1, HG, [[0, los()], [V['01'] - .1, dict(basis='zwaai', eigen_armen=1)], [T('01', 'Vor', -.1), dict(basis='vertel', eigen_armen=1, L=[.40, -.32, 1.10], R=[-.36, -.24, 1.02])], [E('01', .1), los()]], ids, x=drijf('onkel', .010, .7), pas=.46, wereld=grond)
wastl = figuur('wastl', P, Y2, HG, [[0, los()], [2.6, dict(eigen_armen=1, L=[.40, -.24, 1.08], R=[-.40, -.24, 1.08], hoofd=[-17, 0, 6], mond=[0, .8, 0], kijk=[0, 1])], [4.3, los(verr=1)]], ids, x=drijf('wastl', .022, 1.3), pas=.33, wereld=grond,
               acties=[(.9, 'hop', .10), (1.75, 'hop', .10), (4.9, 'hop', .12), (5.8, 'hop', .10)], kijk=[(0, 4.4, None)])
poldi = figuur('poldi', P, Y2, HG, [[0, los()], [3.2, los(verr=1)]], ids, x=drijf('poldi', .020, 1.1), pas=.34, wereld=grond, acties=[(2.2, 'hop', .10), (3.9, 'hop', .11), (6.4, 'hop', .10)])
lagen = [ding('dorpsstraat', mee(.42, 1.62), .430, 4.7, belicht=False), ding('sneeuwstrook', mee(1., 2.1), .780, 5.0, belicht=False),
         dict(soort='sneeuw', aantal=150), resi, onkel, wastl, poldi,
         dict(soort='voorgrond', naam='denneboom', x=mee(1.75, 2.1), y=1.06, breedte=.50, wazig=9, donker=.35), dict(soort='voorgrond', naam='denneboom', x=mee(1.75, 4.3), y=1.08, breedte=.56, wazig=11, donker=.35),
         bord('Kerstmis', 'bij de familie Wiener', .15, T('01', 'Vor', 1.15)), *ondertitels(ids, duur)]
scenes.append(schrijf('s1', ids, duur, achtergrond=dict(naam='kerstpad', zoom=1.5, x=lijn((0, .40), (duur, .52)), y=.40), lagen=lagen, licht=BUITEN,
                      shots=[shot(0, duur, 1.0, .5, .5), shot(T('01', 'Vor', 1.35), duur, 1.18, .56, .50, 1.10)]))

# ================================================================ 2. sneeuwballen op het pad
ids = ['02', '03', '05', '04', '21', '22']
P = dict(poldi=.135, wastl=.375, onkel=.635, resi=.865)
Y1, Y2 = .725, .775
stop = 1.9
t = zin(stop, '02', .25)
schep = t - .55                                                        # Wastl raapt sneeuw op
t = zin(t, '03', .45)
gooi = t + .42
raak = gooi + .34
t = zin(raak, '05', .95)
t = zin(t, '04', .30)
schep2 = t + .02
gooi2 = schep2 + 1.35
raak2 = gooi2 + .42
t = zin(raak2, '21', .75)
lachen = t + .10
t = zin(t, '22', 1.15)
weg = T('22', 'Da', .25)
duur = max(t + .35, weg + 2.15)
KF['s2'] = dict(schep=schep, gooi=gooi, raak=raak, schep2=schep2, gooi2=gooi2, raak2=raak2, lachen=lachen, weg=weg, duur=duur)


def route(wie, na, snel):
    x = P[wie]
    return lijn((-1.2, x - .95), (0, x - .55), (stop + .1 * na, x), (weg + na, x), (weg + na + .45, x + .10 * snel), (weg + na + 2.4, x + 1.0 * snel), (weg + na + 4.4, x + 2.05 * snel))


worp = lambda s: [  # uithalen en gooien; s = richting (1 = naar rechts)
    dict(L=[.22, .06, 1.34], R=[-.30, -.26, 1.05], romp=[-7, 0, -18], hoofd=[-3, 0, 14 * s], mond=[0, .3, .8], kijk=[s, .4]),
    dict(L=[.30, -.42, 1.10], R=[-.32, .02, .96], romp=[13, 0, 20], hoofd=[2, 0, 14 * s], mond=[0, .6, .6], kijk=[s, .4], vaart=1.5)]
wastl = figuur('wastl', P, Y2, HG, [[0, los()], [V['02'], vouw()], [schep - .05, los(kijk=[0, -1])], [schep + .75, dict(basis='geheim', L=[.20, -.36, 1.12], tL=0)], [gooi - .34, {**worp(1)[0], 'draai': 24}], [gooi - .04, {**worp(1)[1], 'draai': 30}],
                                    [raak + .12, dict(basis='juich')], [raak + 1.0, dict(basis='verliefd', knip=0)], [V['04'] + .2, dict(basis='schouders')], [schep2 + .5, dict(basis='schrik', L=[.40, -.26, 1.24], R=[-.40, -.26, 1.24])],
                                    [raak2 + .4, zij(mond=[0, .3, 1])], [V['22'], los()]], ids, x=route('wastl', .28, 1.15), pas=.31,
               acties=[(schep, 'buk', .85), (raak + .2, 'hop', .14), (raak + 1.0, 'lach', 1.2), (gooi2 - .02, 'buk', .95), (lachen, 'lach', 1.2), (T('22', 'Geschenke'), 'hop', .13)],
               vast=[pak('sneeuwbal', 'L', .078, [.5, .62], schep + .42, gooi)], kijk=[(schep - .1, schep + .7, None), (schep + .75, raak + .7, 'onkel'), (gooi2 + .55, V['22'], 'poldi')])
onkel = figuur('onkel', P, Y1, HG, [[0, los()], [stop, zij()], [V['02'] + 1.0, vouw(knip=.5)], [V['03'], zij()], [raak, dict(basis='schrik', knip=1, vaart=1.4, L=[.40, -.28, 1.26], R=[-.40, -.28, 1.26])], [raak + .75, dict(basis='schouders', mond=STIL)],
                                    [V['04'] - .15, dict(basis='pasop', kijk=[-1, -.2])], [schep2, los(frons=.5, kijk=[-.4, -1])], [schep2 + .80, dict(L=[.10, -.38, 1.12], R=[-.13, -.36, 1.10], mond=LACH, knip=.5, frons=.4)],
                                    [gooi2 - .36, dict(R=[-.22, .06, 1.34], L=[.30, -.26, 1.05], romp=[-7, 0, 18], mond=[0, .3, .8], kijk=[-1, .2], draai=-24)],
                                    [gooi2 - .04, dict(R=[-.30, -.42, 1.10], L=[.32, .02, .96], romp=[13, 0, -20], mond=[0, .6, .6], kijk=[-1, .2], draai=-30, vaart=1.5)],
                                    [raak2 + .05, dict(basis='schrik', L=[.30, -.33, 1.20], R=[-.30, -.33, 1.20])], [V['21'] + .5, dict(basis='schouders')], [lachen, zij(mond=[0, .4, 1])], [weg - .1, los()]], ids, x=route('onkel', .10, .95), pas=.42,
               acties=[(raak, 'klap', 1.), (schep2, 'buk', .80), (lachen, 'lach', 1.3), (V['22'] + .9, 'knik', 1)],
               vast=[pak('sneeuwkap', 'hoed', .30, [.5, .98], raak), pak('sneeuwbal', 'R', .082, [.5, .62], schep2 + .42, gooi2)], kijk=[(raak + .7, gooi2 + .3, 'wastl'), (gooi2 + .35, V['22'], 'poldi')])
resi = figuur('resi', P, Y1, HG, [[0, los()], [V['02'] - .15, dict(basis='armen_wijd', kijk=[-.3, .8])], [T('02', 'Und', -.1), dict(basis='verliefd')], [E('02', .3), vouw()], [raak + .12, dict(basis='schrik', L=[.36, -.28, 1.24], R=[-.36, -.28, 1.24])],
                                  [raak + 1.0, vouw(mond=[0, .3, 1])], [schep2, zij()], [raak2 + .1, dict(basis='schrik', L=[.22, -.34, 1.30], R=[-.22, -.34, 1.30])], [lachen - .3, vouw(mond=[0, .4, 1])], [V['22'] - .1, vertel()], [weg - .05, dict(basis='armen_wijd')], [weg + .5, los()]],
              ids, x=route('resi', 0, .95), pas=.40, acties=[(raak + 1.0, 'lach', 1.3), (lachen, 'lach', .9), (V['04'] + .5, 'schud', .9)])
poldi = figuur('poldi', P, Y2, HG, [[0, los()], [stop, zij()], [V['02'] + .8, vouw()], [raak + .15, dict(basis='juich')], [V['05'] - .1, dict(basis='vertel', mond=[0, .6, 1])], [T('05', 'Genau', -.1), dict(basis='wijs_rechts', kijk=[1, .3])],
                                    [E('05', .1), vouw(mond=[0, .3, 1])], [raak2, dict(basis='schrik', knip=1, vaart=1.4, L=[.38, -.28, 1.24], R=[-.38, -.28, 1.24])], [V['21'] - .1, dict(basis='schouders', frons=-1)], [lachen + .15, zij(mond=[0, .4, 1])], [V['22'] + .4, los()], [T('22', 'Geschenke', -.1), dict(basis='juich')], [T('22', 'Geschenke', .7), los()]],
               ids, x=route('poldi', .45, 1.3), pas=.29, acties=[(raak + .15, 'hop', .16), (E('05', .1), 'lach', 1.4), (raak2, 'klap', -1.), (lachen + .1, 'lach', .9), (T('22', 'Geschenke'), 'hop', .16)],
               vast=[pak('sneeuwkap', 'hoed', .235, [.5, .78], raak2)], kijk=[(gooi2 - .5, raak2, 'onkel')])
b1 = boog(gooi, raak, (.468, .545), (.612, .385), .012)
b2 = boog(gooi2, raak2, (.545, .545), (.165, .455), .075)
rest = [ding('sneeuwbal', *(lijn(*((raak + .5 * i / 8, x + dx * i / 8) for i in range(9))), lijn(*((raak + .5 * i / 8, .378 - .10 * math.sin(math.pi * i / 10) + dy * (i / 8) ** 2) for i in range(9)))), w, raak, raak + .5, belicht=False)
        for x, dx, dy, w in ((.61, -.16, .20, .026), (.62, -.08, .13, .034), (.65, .12, .16, .028), (.66, .18, .24, .022))]
rest += [ding('sneeuwbal', *(lijn(*((raak2 + .5 * i / 8, x + dx * i / 8) for i in range(9))), lijn(*((raak2 + .5 * i / 8, .452 - .09 * math.sin(math.pi * i / 10) + dy * (i / 8) ** 2) for i in range(9)))), w, raak2, raak2 + .5, belicht=False)
         for x, dx, dy, w in ((.12, -.10, .18, .026), (.14, .08, .13, .032), (.16, .15, .20, .026))]
lagen = [dict(soort='sneeuw', aantal=170), resi, onkel, poldi, wastl, ding('sneeuwbal', *b1, .055, gooi, raak, belicht=False), ding('sneeuwbal', *b2, .058, gooi2, raak2, belicht=False), *rest, *ondertitels(ids, duur)]
scenes.append(schrijf('s2', ids, duur, achtergrond=dict(naam='kerstpad', zoom=1.25, x=.59, y=.47), lagen=lagen, licht=BUITEN,
                      shots=[shot(0), shot(V['02'] - .1, schep, 1.36, .72, .47, 1.46), shot(schep + .12, gooi - .1, 1.55, .42, .55, 1.65), shot(gooi - .08), shot(V['04'] - .15, schep2 + .3, 1.45, .56, .47, 1.55), shot(schep2 + .32),
                             shot(V['21'] - .25, E('21', .1), 1.62, .20, .56, 1.75), shot(E('21', .1), duur, 1.06, .5, .52, 1.0)]))

# ================================================================ 3. pakjes bij de boom
SJAAL = False
ids = ['23', '24', '07', '08', '25', '26', '09', '10', '27']
P = dict(wastl=.135, onkel=.375, resi=.625, poldi=.835)
Y1, Y2 = .725, .770
aan = 1.55                                                             # Poldi is bij de boom
t = zin(0, '23', .35)
open1 = max(t + .25, aan + .75)
hoed = open1 + .95                                                     # de hoed zit op zijn hoofd
t = zin(hoed, '24', .15)
plop = t + .45
t = zin(plop, '07', .90)
open2 = t + .55
t = zin(open2, '08', .70)
hap = t + .10
t = zin(hap, '25', 1.0)
duw = T('25', 'dich', -.45)
t = zin(max(t, duw + .8), '26', .15)
open3 = T('26', 'Ein', -.50)
kussen = open3 + .42
hart = t + .75
t = zin(hart, '09', .30)
geef = t + .20
t = zin(geef, '10', .45)
kus = t + .45
t = zin(kus, '27', 1.25)
duur = t + 1.15
KF['s3'] = dict(open1=open1, hoed=hoed, plop=plop, open2=open2, hap=hap, duw=duw, open3=open3, hart=hart, geef=geef, kus=kus, duur=duur)
GRAAI = dict(L=[.17, -.44, .80], R=[-.17, -.44, .80], romp=[24, 0, 0], heup=[0, .06, -.10], mond=[0, .3, .9], kijk=[0, -1], hoofd=[6, 0, 0])
VAST2 = dict(L=[.24, -.38, 1.08], R=[-.24, -.38, 1.08])
OPHOOFD = dict(L=[.22, -.20, 1.58], R=[-.22, -.20, 1.58], mond=[0, 0, 1], knip=1, hoofd=[4, 0, 0])
in_ = lambda x, a, b: lijn((a - 3, x - 2.6), (a - 1, x - 1.55), (a, x - .95), (b, x), (b + 9, x))
poldi = figuur('poldi', P, Y2, HG, [[0, los(verr=1)], [aan, dict(basis='juich')], [open1 - .55, GRAAI], [open1, dict(basis='schrik', L=[.42, -.26, 1.22], R=[-.42, -.26, 1.22], mond=[0, .8, .5])], [open1 + .28, GRAAI], [hoed - .36, {**VAST2, 'mond': LACH, 'verr': 1}], [hoed - .12, OPHOOFD],
                                    [V['24'] - .05, dict(basis='armen_wijd')], [T('24', 'Jetzt', -.1), dict(basis='trots', knip=0)], [T('24', 'Papa', -.1), zij(knip=[0, 0], hoofd=[-6, 6, 0])], [plop - .32, los(rek=.92, mond=[.4, 0, .2], kijk=[0, 1])],
                                    [plop, dict(basis='schrik', rek=1.08, kijk=[.3, 1], vaart=1.4)], [V['07'], dict(basis='schouders', mond=STIL)], [E('07', .1), vouw(mond=[0, .3, 1])], [open2, zij()], [V['25'], vouw()], [kussen, dict(basis='verliefd', knip=0)], [V['09'], vouw()], [kus, dict(basis='schouders')], [V['27'] + .5, zij(mond=[0, .3, 1])]], ids,
               x=in_(P['poldi'], 0, aan), pas=.25, acties=[(aan + .05, 'hop', .13), (E('07', .15), 'lach', 1.1), (kussen + .4, 'lach', 1.0), (E('27', -.2), 'lach', 1.2), (V['24'] + .1, 'hop', .10)],
               vast=[pak('hoed', 'L', .24, [.94, .55], open1 + .62, hoed), pak('hoed', 'hoed', .24, [.55, 1.28], hoed, plop)], kijk=[(0, V['24'], None), (plop, V['07'] + .1, None), (open2 - .3, open2 + .5, 'wastl'), (duw, E('26'), 'onkel')])
wastl = figuur('wastl', P, Y2, HG, [[0, los()], [aan + .5, zij()], [plop + .1, dict(basis='schrik', L=[.36, -.28, 1.24], R=[-.36, -.28, 1.24])], [V['07'], vouw(mond=[0, .3, 1])], [open2 - .55, GRAAI], [open2, dict(basis='schrik', L=[.42, -.26, 1.22], R=[-.42, -.26, 1.22], mond=[0, .8, .5])], [open2 + .28, GRAAI],
                                    [open2 + .62, {**VAST2, 'L': [.26, -.37, 1.06], 'R': [-.26, -.37, 1.06], 'mond': LACH, 'verr': 1}], [T('08', 'Für', -.1), {**VAST2, 'L': [.26, -.36, 1.10], 'R': [-.26, -.36, 1.10], 'mond': [0, 0, .6], 'knip': .5, 'hoofd': [-4, 6, 0]}],
                                    [hap, {**VAST2, 'L': [.26, -.35, 1.24], 'R': [-.26, -.35, 1.24], 'mond': [0, 1, 0], 'hoofd': [9, 0, 0], 'knip': .5}], [hap + .55, {**VAST2, 'mond': LACH}],
                                    [V['25'] - .1, dict(L=[.24, -.37, 1.04], R=[-.24, -.37, 1.04], mond=LACH)], [duw - .1, dict(L=[.34, -.44, .94], R=[-.18, -.38, 1.0], romp=[16, 0, 10], mond=LACH, kijk=[1, -.6])], [duw + .5, {**VAST2, 'mond': LACH, 'verr': 1}],
                                    [kus - .1, {**VAST2, 'mond': [.6, 0, 0], 'verr': 1}], [V['27'] - .1, dict(basis='schouders', L=[.17, -.33, 1.40], R=[-.17, -.33, 1.40], knip=1)], [E('27', -.1), dict(L=[.27, -.33, 1.32], R=[-.24, -.33, 1.36], mond=[0, .3, 1], knip=[.5, 1])]], ids,
               x=in_(P['wastl'], .75, aan + .35), pas=.27, acties=[(aan + .75, 'hop', .11), (E('07', .1), 'lach', .5), (hap + .45, 'kauw', 1.0), (V['27'] + .1, 'schud', 1.3), (kussen + .5, 'lach', .9)],
               vast=[pak('reuzenbreze', 'L', .47, [.76, .55], open2 + .45, V['27'] - .12)], kijk=[(0, V['24'], None), (open2 - .5, V['08'], None), (duw - .1, E('26'), 'onkel'), (kus - .1, V['27'], 'resi')])
onkel = figuur('onkel', P, Y1, HG, [[0, los()], [aan + .8, zij()], [hoed + .2, vouw(verr=1)], [T('24', 'Papa', .1), dict(basis='trots')], [plop + .12, dict(basis='schrik', kijk=[1, .8], L=[.42, -.26, 1.26], R=[-.42, -.26, 1.26])], [V['07'] + .3, vouw(mond=[0, .3, 1])], [open2 + .1, zij()], [V['25'] + .6, dict(basis='schouders', mond=LACH)],
                                    [V['26'] - .1, vertel(kijk=[0, -1], L=[.34, -.34, 1.08], R=[-.34, -.34, 1.08])], [open3 - .35, GRAAI], [open3 + .02, {**GRAAI, 'romp': [16, 0, 0], 'verr': 1}], [kussen, dict(L=[.27, -.38, 1.12], R=[-.27, -.38, 1.12], mond=LACH, verr=1)],
                                    [T('26', 'Da', -.1), dict(L=[.13, -.39, 1.18], R=[-.17, -.39, 1.12], mond=LACH, knip=1, hoofd=[4, 12, 0])], [E('26', .25), dict(L=[.20, -.38, 1.05], R=[-.20, -.38, 1.05], mond=LACH)],
                                    [hart - .05, dict(L=[.24, .10, .94], R=[-.24, .10, .94], mond=LACH, knip=.5, hoofd=[0, 6, 10], kijk=[1, 0])], [T('09', 'hier', -.12), dict(L=[.17, -.40, 1.16], R=[-.16, -.38, 1.10], mond=LACH, kijk=[1, 0])], [T('09', 'Von', -.1), dict(L=[.21, -.40, 1.20], R=[-.10, -.38, 1.14], mond=LACH, knip=.5, romp=[5, 0, 0])],
                                    [geef - .15, dict(L=[.36, -.38, 1.14], R=[-.12, -.36, 1.10], mond=LACH, draai=20)], [geef + .35, vouw(draai=14)], [kus, dict(L=[.30, -.28, 1.02], R=[-.12, -.36, 1.06], mond=[.7, 0, 0], knip=1, romp=[7, 5, 0], draai=36, hoofd=[4, 0, 0])], [E('27', -.6), dict(basis='verliefd', draai=10)]], ids,
               x=lijn((-3, P['onkel'] - 1.9), (-1, P['onkel'] - 1.4), (0, P['onkel'] - 1.0), (2.3, P['onkel']), (hart, P['onkel']), (hart + .8, P['onkel'] + .035), (geef + .5, P['onkel'] + .035), (kus, P['onkel'] + .065), (kus + 9, P['onkel'] + .065)), pas=.40,
               acties=[(E('24', -.2), 'knik', 1), (T('26', 'was', -.05), 'knik', .6), (E('07', .1), 'lach', 1.0), (E('27', -.5), 'lach', 1.2)],
               vast=[pak('schnitzelkussen', 'L', .42, [.80, .36], open3 + .22, hart - .3), pak('kersthart_los', 'L', .23, [.5, .55], hart + .12, T('09', 'hier', -.1), achter=True), pak('kersthart_los', 'L', .23, [.78, .55], T('09', 'hier', -.1), geef)],
               kijk=[(0, V['24'], 'poldi'), (V['26'] - .1, T('26', 'Da'), None), (hart, duur, 'resi')])
resi = figuur('resi', P, Y1, HG, [[0, los()], [aan + .8, vouw()], [V['24'] + .3, dict(basis='verliefd', knip=0)], [plop + .12, dict(basis='schrik', kijk=[1, .8], L=[.30, -.32, 1.28], R=[-.30, -.32, 1.28])], [V['07'] - .1, dict(basis='schouders')], [T('07', 'Deine', -.1), vertel()], [E('07', .1), vouw(mond=[0, .3, 1])], [open2 + .3, vouw(verr=1)], [V['25'], zij()],
                                  [kussen + .2, dict(basis='verliefd')], [T('26', 'Da'), vouw(mond=[0, .3, 1])], [T('09', 'hier'), dict(basis='schrik', L=[.20, -.34, 1.30], R=[-.20, -.34, 1.30], mond=[.4, 0, .5])], [T('09', 'Von'), dict(basis='verliefd')], [geef - .1, dict(L=[.10, -.38, 1.10], R=[-.34, -.38, 1.12], mond=LACH, draai=-16)],
                                  [V['10'] - .05, dict(L=[.12, -.36, 1.17], R=[-.10, -.37, 1.12], mond=LACH, draai=-10, hoofd=[0, 6, 0])], [T('10', 'mein', -.1), dict(basis='verliefd', draai=-14)], [kus - .05, dict(L=[.10, -.34, 1.08], R=[-.30, -.28, 1.04], mond=[.2, 0, .6], knip=1, draai=-26, romp=[3, -4, 0])], [E('27', -.6), vouw(mond=[0, .3, 1])]], ids,
              x=lijn((-3, P['resi'] - 1.9), (-1, P['resi'] - 1.4), (0, P['resi'] - 1.0), (2.2, P['resi']), (geef + .5, P['resi']), (kus, P['resi'] - .035), (kus + 9, P['resi'] - .035)), pas=.38,
              acties=[(E('07', .1), 'lach', .9), (kussen + .3, 'lach', 1.2), (V['08'] + .4, 'knik', .8), (E('27', -.4), 'lach', 1.2), (V['10'] + .1, 'schud', .5)],
              vast=[pak('kersthart_los', 'hoed', .20, [.5, -.52], geef)], kijk=[(0, V['24'], 'poldi'), (kussen, E('26'), 'onkel'), (hart, duur, 'onkel')])
TOP, KOP = (.905, .378), (.835, .432)
hx, hy = boog(plop, plop + .66, KOP, TOP, .13)
B = .20                                                                # breedte van een pakje


def pakje(kl, x, y, open_, dx, zaad, begin=None):
    t0 = open_
    lx, ly = boog(t0, t0 + .85, (x, y), (x + dx, y + .12), .30)
    return ([ding(f'doos_{kl}', begin or x, y, B), ding(f'deksel_{kl}', begin or x, [[0, y], [t0 - .5, y], [t0 - .42, y - .006], [t0 - .34, y], [t0 - .24, y - .006], [t0 - .16, y]], B, None, t0),
             ding(f'deksel_{kl}', lx, ly, B, t0, t0 + .85, draai=lijn((t0, 0), (t0 + .85, -260 if dx < 0 else 260)))], snippers(t0, x, y - .02, zaad))


r_, s1 = pakje('rood', P['poldi'] + .0, .815, open1, .34, 1)
g_, s2 = pakje('groen', P['wastl'] - .015, .815, open2, -.32, 2)
b_, s3 = pakje('blauw', .40, .835, open3, .30, 3, lijn((0, .325), (duw, .325), (duw + .55, .40), (duw + 9, .40)))
kx, ky = boog(kus + .1, kus + 1.5, (.50, .40), (.47, .22), 0)
hartjes = [ding('hartje', lijn(*((kus + d + q * .15, x + .022 * math.sin(q * 1.1 + d * 5)) for q in range(13))), lijn(*((kus + d + q * .15, .42 - .020 * q) for q in range(13))), w, kus + d, kus + d + 1.7, belicht=False) for d, x, w in ((.15, .50, .055), (.45, .54, .040), (.75, .47, .048), (1.1, .52, .036))]
lagen = [ding('hoed', hx, hy, .185, plop, None, draai=lijn((plop, 0), (plop + .66, 346))), resi, onkel, wastl, poldi, *r_, *g_, *b_, *s1, *s2, *s3, *hartjes,
         bord('Cadeautjes!', 'eerst een hoed voor Poldi', open1 + .2, plop - .2), bord('Een reuzenbreze', 'voor hele grote noodgevallen', open2 + .7, V['25'] - .1), bord('Voor papa', 'een schnitzelkussen', kussen + .3, hart - .2), bord('Voor Resi', 'met heel zijn hart', T('09', 'hier', .3), kus - .1),
         *ondertitels(ids, duur)]
scenes.append(schrijf('s3', ids, duur, achtergrond=dict(naam='kerststube', zoom=1.0), lagen=lagen, licht=BINNEN,
                      shots=[shot(0), shot(open1 - .5, plop - .15, 1.42, .72, .56, 1.52), shot(plop - .12), shot(V['07'] - .12, E('07', .2), 1.38, .70, .48, 1.46), shot(open2 - .45, V['25'] - .1, 1.46, .25, .56, 1.56), shot(V['25'] - .08, open3 - .5, 1.22, .32, .57, 1.28),
                             shot(open3 - .48, hart - .1, 1.42, .42, .54, 1.52), shot(hart - .08, geef - .1, 1.42, .50, .50, 1.50), shot(geef - .08, V['27'] - .12, 1.55, .52, .48, 1.72), shot(V['27'] - .1, E('27', .05), 1.32, .36, .52, 1.38), shot(E('27', .07))]))

# ================================================================ 4. feestmaal en kerstwens
ids = ['11', '12', '28', '13', '29', '14', '15', '16', '17']
P = dict(wastl=.13, onkel=.375, resi=.625, poldi=.865)
t = zin(0, '11', .45)
neer = max(T('11', 'Es', .5), 3.3)                                     # Resi zet de schaal neer
t = zin(max(t, neer), '12', .60)
pik = t + .15                                                          # Wastl pikt de grootste schnitzel
t = zin(pik, '28', .80)
t = zin(t, '13', .40)
eten = t + .35
smul = eten + 3.2
t = zin(smul, '29', .15)
klink = T('29', 'Prost', -.05)
t = zin(t, '14', 1.15)
t = zin(t, '15', .60)
t = zin(t, '16', .40)
t = zin(t, '17', .85)
duur = t + 1.8
wens, dag = V['16'] - .1, V['17'] - .1
KF['s4'] = dict(neer=neer, pik=pik, eten=eten, smul=smul, klink=klink, wens=wens, dag=dag, duur=duur)
Y1, Y2, HG = .760, .748, .42


def smikkel(t0, tot, stap, d0=0.):
    """Eten: hand naar het bord, hap naar de mond, kauwen; steeds opnieuw."""
    K, A, t = [], [], t0 + d0
    while t < tot - .5:
        K += [[t, dict(L=[.16, -.42, 1.02], R=[-.24, -.38, 1.00], romp=[9, 0, 0], kijk=[0, -1], mond=[0, 0, .6], hoofd=[7, 0, 0], sjaal=0)],
              [t + stap * .42, dict(L=[.10, -.37, 1.42], R=[-.24, -.38, 1.00], romp=[4, 0, 0], mond=[0, .9, .2], knip=.5, hoofd=[4, 0, 0])],
              [t + stap * .62, dict(L=[.22, -.38, 1.12], R=[-.24, -.38, 1.02], mond=[0, 0, 1], knip=1, hoofd=[-3, 7, 0])]]
        A.append((t + stap * .60, 'kauw', stap * .75))
        t += stap
    return K, A


vork = lambda a, b: pak('hapje', 'L', .062, [.5, .62], a, b)
proost = dict(L=[.33, -.32, 1.34], R=[-.26, -.36, 1.0], mond=LACH, verr=1)
omhoog = dict(L=[.36, -.30, 1.44], R=[-.26, -.36, 1.0], mond=[0, .6, 1], verr=1, hoofd=[-4, 0, 0])
slok = dict(L=[.11, -.38, 1.38], R=[-.24, -.38, 1.0], mond=[.4, 0, 0], knip=1, hoofd=[-9, 0, 0])
mok = lambda: pak('mok', 'L', .125, [.42, .55], smul - .05, V['14'] - .1)


def toost(d):
    return [[smul + d, proost], [klink + d * .5, omhoog], [klink + .75 + d, slok], [V['14'] - .2 + d, vouw()]]


K1, A1 = smikkel(eten, smul, 1.5)
K2, A2 = smikkel(eten, smul, 1.6, .25)
K3, A3 = smikkel(eten, smul, 1.05, .1)
K4, A4 = smikkel(eten, smul, 1.15, .4)
slot = lambda d: [[V['15'] + d, vouw()], [wens + d * .4, 'juich'], [dag + d, vouw(verr=1)], [T('17', 'Tsch', -.4 + d * .6), 'zwaai']]
onkel = figuur('onkel', P, Y1, HG, [[0, dict(basis='armen_wijd')], [T('11', 'jetzt', -.1), vertel()], [T('11', 'Es', -.1), dict(basis='armen_wijd', kijk=[1, 0])], [neer + .1, vouw(verr=1)], [V['12'] + .3, vouw()], [pik + .3, dict(basis='schrik', L=[.36, -.28, 1.24], R=[-.36, -.28, 1.24])], [V['28'], vouw(mond=[0, .3, 1])],
                                    [T('13', 'Sogar', .1), dict(basis='schouders')], *K1, *toost(0), [V['14'] - .1, vertel()], [T('14', 'Das', -.1), dict(basis='denk')], [T('14', 'hier', -.1), dict(basis='verliefd')], [V['15'] - .1, dict(basis='armen_wijd')], [wens, 'juich'], [dag, vertel()], [T('17', 'Tsch', -.4), 'zwaai']], ids, schaduw=False,
               acties=[*A1, (V['28'] + .2, 'lach', 1.0), (E('13', .05), 'lach', .5), (wens + .1, 'hop', .07)], vast=[vork(eten + .1, smul - .1), mok()], kijk=[(T('11', 'Es', -.1), neer + .5, 'resi'), (eten, smul, None), (smul, V['14'], None)])
resi = figuur('resi', P, Y1, HG, [[0, dict(L=[.28, -.40, 1.12], R=[-.28, -.40, 1.12], mond=LACH, eigen_armen=1)], [neer - .35, dict(L=[.24, -.46, 1.00], R=[-.30, -.46, 1.00], romp=[14, 0, 0], mond=LACH, kijk=[-.4, -.8])], [neer + .15, dict(basis='armen_wijd')], [V['12'] + .2, zij()], [pik + .25, dict(basis='schrik', L=[.30, -.32, 1.28], R=[-.30, -.32, 1.28])],
                                  [V['13'] - .1, vertel()], [T('13', 'Sogar', -.1), dict(basis='knipoog', kijk=[-1, 0])], *K2, *toost(.12), [T('14', 'hier'), dict(basis='verliefd')], *slot(.10)], ids, schaduw=False,
              x=lijn((-2, 1.95), (0, 1.38), (neer - .5, P['resi'] + .01), (neer + .2, P['resi']), (neer + 9, P['resi'])), pas=.40, acties=[*A2, (V['28'] + .5, 'schud', .8), (wens + .15, 'hop', .07), (T('14', 'hier', .3), 'knik', .7)],
              vast=[pak('schnitzelberg', 'L', .34, [.96, .80], None, neer), vork(eten + .35, smul - .1), mok()], kijk=[(0, neer, None), (neer + .2, V['12'], 'onkel'), (eten, smul, None)])
wastl = figuur('wastl', P, Y2, HG, [[0, vouw()], [T('11', 'Es', .3), dict(basis='juich')], [neer + .3, vouw(verr=1)], [V['12'] + .3, dict(basis='geheim', L=[.24, -.36, 1.06], R=[-.24, -.36, 1.02])], [pik - .28, dict(L=[.36, -.40, 1.06], R=[-.20, -.38, 1.0], romp=[8, 0, 10], mond=[0, 0, .8], kijk=[1, 0], knip=.5)],
                                    [pik + .38, dict(L=[.17, -.38, 1.24], R=[-.17, -.38, 1.10], mond=LACH, verr=1)], [pik + .75, dict(L=[.10, -.38, 1.38], R=[-.12, -.38, 1.24], mond=[0, 1, 0], knip=.5, hoofd=[5, 0, 0])], [pik + 1.2, dict(L=[.18, -.38, 1.20], R=[-.18, -.38, 1.12], mond=LACH, knip=1)],
                                    *K3, *toost(.2), [T('14', 'hier', .2), dict(basis='verliefd')], *slot(.18)], ids, schaduw=False,
               acties=[(T('11', 'Es', .3), 'hop', .09), (pik + 1.1, 'kauw', 1.8), *A3, (wens + .1, 'hop', .10), (dag + .3, 'knik', 1)], vast=[pak('schnitzel', 'L', .30, [.62, .72], pik + .34, eten + .1), vork(eten + .15, smul - .1), mok()], kijk=[(0, neer, 'resi'), (pik - .4, pik + .4, .5), (V['28'], V['13'], 'poldi'), (eten, smul, None)])
poldi = figuur('poldi', P, Y2, HG, [[0, vouw()], [T('11', 'Es', .4), dict(basis='juich')], [neer + .4, vouw(verr=1)], [V['12'] - .1, vertel(kijk=[-1, -.3])], [T('12', 'gehört', -.1), dict(basis='trots')], [pik + .25, dict(basis='schrik', kijk=[-1, 0], L=[.40, -.26, 1.24], R=[-.40, -.26, 1.24])], [V['28'] - .05, dict(basis='vertel', frons=1)],
                                    [E('28', .2), dict(basis='schouders', mond=STIL)], [T('13', 'alle'), vouw()], *K4, *toost(.28), [T('14', 'hier', .3), dict(basis='verliefd')], *slot(.25)], ids, schaduw=False,
               acties=[(T('11', 'Es', .4), 'hop', .09), (V['28'] - .05, 'hop', .06), *A4, (wens + .05, 'hop', .10), (E('13'), 'lach', .5)], vast=[vork(eten + .5, smul - .1), mok()], kijk=[(0, neer, 'resi'), (pik + .2, V['13'], 'wastl'), (eten, smul, None)])
px, py = boog(pik, pik + .36, (.50, .50), (.205, .47), .07)
lagen = [resi, onkel, wastl, poldi, ding('feesttafel', .5, .720, 1.25, belicht=False), ding('schnitzelberg', .5, .538, .25, neer), ding('schnitzel', px, py, .20, pik, pik + .36, draai=lijn((pik, 0), (pik + .36, 200))),
         *(dict(soort='lantaarn', x=x, y=.518, straal=.040, sterkte=.30) for x in (.243, .748)),
         bord('Feestmaal', 'schnitzel voor iedereen', .2, V['12'] - .2), bord('Zalig kerstfeest!', 'van de familie Wiener', wens - .15, duur + 1, tag='@de.ski.schnitzel'), *ondertitels(ids, duur)]
scenes.append(schrijf('s4', ids, duur, achtergrond=dict(naam='kerststube', zoom=1.0), lagen=lagen, licht=BINNEN,
                      shots=[shot(0), shot(V['12'] - .15, E('12', .02), 1.60, .78, .48, 1.70), shot(E('12', .04)), shot(V['28'] - .3, E('28', .15), 1.55, .74, .48, 1.62), shot(V['13'] - .12, eten - .05, 1.35, .55, .47, 1.42),
                             shot(eten - .03, eten + 1.6, 1.42, .27, .48, 1.50), shot(eten + 1.6, smul - .02, 1.42, .73, .48, 1.50), shot(smul), shot(V['14'] - .15, V['15'] - .2, 1.42, .42, .46, 1.0), shot(V['15'] - .15, wens, 1.0, .5, .5, 1.08), shot(wens - .02, duur, 1.10, .5, .47, 1.0)]))

json.dump(dict(scenes=scenes, overgang=.45, muziek=dict(bestand='../../muziek-kerst/kerst-in-de-alpen.mp3', volume=.17, uitvloeien=2.4)), open(f'{M}/film.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
D_ = [json.load(open(f"{M}/{s['bestand']}"))['duur'] for s in scenes]
print('zonder opname:', [n for n in Z if not heeft(n)], D_, 'samen', round(sum(D_) - .45 * (len(D_) - 1), 1))
KF['V'] = V
json.dump(KF, open('/tmp/kf.json', 'w'))
