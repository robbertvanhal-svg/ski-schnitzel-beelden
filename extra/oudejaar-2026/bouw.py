"""Oudejaarsavond bij de familie Wiener: Onkel wil eindelijk eens wakker blijven tot middernacht. Schrijft s01..s14.json en film.json.
Diner met kaasfondue, geluksvarkentjes, tin gieten, champagne, vuurwerk buiten het dorp en de wals om middernacht.
Alle tijden volgen de woorden van de ingesproken zinnen (stem/). Zonder opname werkt het ook, met geschatte tijden.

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
ADEM = .22                                                             # extra rust voor elke zin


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
    V[n] = round(t + rust + ADEM, 2)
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
            f = n if wie == 'onkel' else f'{n}-{wie}'
            uit.append(dict(bestand=f'stem/{f}.mp3', van=round(V[n] + (0 if wie == 'onkel' else .03 + .03 * GEZIN.index(wie)), 2), woorden=f'stem/{f}.json'))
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


# juichen aan een volle tafel: handen samen voor de borst; van een halve 'juich' aan de beeldrand blijft een gestrekte arm over
JUBEL = dict(L=[.15, -.42, 1.20], R=[-.15, -.42, 1.20], mond=[0, 1, .6], verr=1)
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

TAFEL = [ding('silvestertafel', .5, .720, 1.25, belicht=False)]
KAARS = [dict(soort='lantaarn', x=x, y=.560, straal=.040, sterkte=.30) for x in (.300, .700)]
STUBE = dict(naam='silvesterstube', zoom=1.0)
MAAN = dict(x=.5, y=.30, straal=.95, flakker=False, kleur=[255, 214, 160], diepte=.20, sterkte=.25)
slaap = lambda **k: dict(L=[.24, -.40, 1.00], R=[-.24, -.40, 1.00], romp=[17, 0, 0], hoofd=[24, 5, 0], knip=1, mond=[.25, 0, 0], **k)
hoedje = lambda van=None, tot=None: pak('feesthoedje', 'hoed', .20, [.5, .82], van, tot)


def zzz(t0, t1, x, y):
    """Snurkletters die opstijgen."""
    uit, t, i = [], t0, 0
    while t < t1:
        for j, g in enumerate((.045, .060, .080)):
            a = t + .28 * j
            uit.append(dict(soort='tekst', tekst='Z', kleur='creme', grootte=g, x=lijn((a, x + .03 * j), (a + 1.2, x + .06 + .05 * j)), y=lijn((a, y - .02 * j), (a + 1.2, y - .06 - .03 * j)), van=round(a, 2), tot=round(min(a + 1.1, t1), 2)))
        t += 1.7
        i += 1
    return uit


def spatten(naam, t, x, y, n, zaad, breed=(.02, .04), kracht=1., omhoog=.55):
    r, uit = random.Random(zaad), []
    for i in range(n):
        vx, vy, d = r.uniform(-.30, .30) * kracht, r.uniform(-omhoog, -.45 * omhoog) * kracht, r.uniform(.6, .95)
        P = [d * j / 8 for j in range(9)]
        uit.append(ding(naam, lijn(*((t + q, x + vx * q) for q in P)), lijn(*((t + q, y + vy * q * .62 + .62 * q * q) for q in P)), r.uniform(*breed), t, t + d, belicht=False))
    return uit


def knal(tekst, t, tot, x, y, g=.13, kleur='rood', **k):
    return dict(soort='tekst', tekst=tekst, x=x, y=y, grootte=g, kleur=kleur, van=round(t, 2), tot=round(tot, 2), **k)


# ================================================================ 1. Onkel alleen: de vraag
ids = ['01']
duur = zin(.25, '01', .1) + .55
P = dict(onkel=.5)
onkel = figuur('onkel', P, .765, .50, [[0, 'zwaai'], [T('01', 'Weißt', -.1), dict(basis='denk')], [T('01', 'noch', -.1), dict(basis='schouders')], [T('01', 'Bis', -.12), dict(basis='geheim')], [E('01', .02), dict(basis='schouders', mond=STIL)]], ids,
               acties=[(T('01', 'nie', .0), 'schud', .8)])
lagen = [onkel, bord('Oudejaarsavond', 'bij de familie Wiener', .1, T('01', 'Bis', -.1)), *ondertitels(ids, duur)]
scenes.append(schrijf('s01', ids, duur, achtergrond=STUBE, lagen=lagen, licht=BINNEN, shots=[shot(0, T('01', 'Bis'), 1.0, .5, .5, 1.10), shot(T('01', 'Bis', -.08), duur, 1.45, .5, .43, 1.58)]))

# ================================================================ 2. vorig jaar: snor in de soep
ids = ['02', '03']
t = zin(.55, '02', .35)
duur = zin(t, '03') + .9
P = dict(onkel=.5, resi=.9, poldi=.1)
onkel = figuur('onkel', P, .845, .50, [[0, slaap()], [1.4, slaap(rek=1.03)], [2.3, slaap()], [3.3, slaap(rek=1.03)], [4.2, slaap()]], [], schaduw=False)
onkel['beweging']['aandacht'] = [[0, None]]
lagen = [onkel, *TAFEL, ding('soep', .5, .575, .30), *KAARS, *zzz(.2, duur - .3, .60, .34), bord('Vorig jaar', 'negen uur in de avond', .1, duur + 1), *ondertitels(ids, duur)]
lagen += spatten('kaasspat', V['03'] + .5, .5, .55, 6, 3, (.012, .022), .7)
scenes.append(schrijf('s02', ids, duur, achtergrond=dict(naam='kerststube', zoom=1.0), lagen=lagen, licht=BINNEN, shots=[shot(0, V['03'], 1.05, .5, .48, 1.12), shot(V['03'] - .1, duur, 1.62, .5, .49, 1.78)]))

# ================================================================ 3. het bewijs en de belofte
ids = ['04', '05']
P = dict(poldi=.13, onkel=.375, wastl=.625, resi=.865)
Y1, Y2 = .725, .770
t = zin(.75, '04', .85)
duur = zin(t, '05') + .7
wastl = figuur('wastl', P, Y2, HG, [[0, vouw(mond=[0, .3, 1])], [V['04'] - .25, dict(L=[.40, -.34, 1.16], R=[-.16, -.38, 1.02], mond=LACH, verr=1)], [V['05'] + .2, dict(L=[.36, -.34, 1.06], R=[-.16, -.38, 1.0], mond=LACH)]], ids, acties=[(E('04', .1), 'lach', 1.0)],
               vast=[pak('telefoonfoto', 'L', .32, [.22, .80], V['04'] - .1), hoedje()])
onkel = figuur('onkel', P, Y1, HG, [[0, zij(mond=STIL)], [V['04'] + .35, dict(basis='schrik', L=[.36, -.28, 1.24], R=[-.36, -.28, 1.24])], [V['05'] - .1, dict(basis='pasop', frons=.6)], [T('05', 'Heute', -.1), dict(basis='trots', knip=0)], [T('05', 'bis', -.1), dict(basis='wijs_omhoog')], [T('05', 'kracht', -.1), dict(basis='juich')]], ids,
               acties=[(T('05', 'kracht', .02), 'hop', .10), (V['05'] + .4, 'knik', 1)])
resi = figuur('resi', P, Y1, HG, [[0, vouw(mond=[0, .3, 1])], [V['05'] + .5, dict(basis='schouders')], [T('05', 'bis'), dict(basis='verliefd', knip=0)]], ids, acties=[(E('04'), 'lach', 1.1), (V['05'] + 1.2, 'schud', .8)])
poldi = figuur('poldi', P, Y2, HG, [[0, vouw(mond=[0, .3, 1])], [V['05'] + .4, zij()], [T('05', 'kracht', .1), dict(JUBEL)]], ids, acties=[(.1, 'lach', 1.0), (T('05', 'kracht', .15), 'hop', .13)], vast=[hoedje()])
lagen = [resi, onkel, poldi, wastl, *ondertitels(ids, duur)]
scenes.append(schrijf('s03', ids, duur, achtergrond=STUBE, lagen=lagen, licht=BINNEN, shots=[shot(0, V['04'] - .2, 1.0, .5, .5, 1.05), shot(V['04'] - .15, V['05'] - .3, 1.75, .66, .56, 1.95), shot(V['05'] - .15, T('05', 'bis'), 1.42, .375, .47, 1.55), shot(T('05', 'bis', -.12), duur, 1.0, .5, .5, 1.06)]))

# ================================================================ 4. kaasfondue
ids = ['06', '07', '08', '09', '10', '11']
P = dict(wastl=.13, onkel=.375, resi=.625, poldi=.865)
Y1, Y2, HG = .760, .748, .42
t = zin(.35, '06', .30)
t = zin(t, '07', .45)
t = zin(t + 1.7, '08', .25)
t = zin(t, '09', .25)
t = zin(t, '10', .10)
dip = t + .15
weg = dip + .75                                                        # de schnitzel valt in de kaas
t = zin(weg, '11', 1.55)
duur = t + 1.15
KF['s04'] = dict(dip=dip, weg=weg)
vork = lambda w, a, b, **k: pak('vork_' + w, 'L', .20 if w == 'schnitzel' else .15, [.5, .80], a, b, **k)


def fondue(t0, tot, stap, d0):
    """Prikken, dopen, hap: brood met kaas."""
    K, A, t = [], [], t0 + d0
    while t < tot - .8:
        K += [[t, dict(L=[.26, -.42, 1.08], R=[-.24, -.38, 1.00], romp=[8, 0, 0], kijk=[0, -1], mond=[0, 0, .6], hoofd=[6, 0, 0])],
              [t + stap * .40, dict(L=[.15, -.37, 1.20], R=[-.24, -.38, 1.00], romp=[4, 0, 0], mond=[0, .9, .2], knip=.5, hoofd=[4, 0, 0])],
              [t + stap * .60, dict(L=[.27, -.38, 1.10], R=[-.24, -.38, 1.02], mond=[0, 0, 1], knip=1, hoofd=[-3, 7, 0])]]
        A.append((t + stap * .58, 'kauw', stap * .7))
        t += stap
    return K, A


F2, A2 = fondue(T('07', 'muss'), V['09'], 1.7, .0)
F3, A3 = fondue(V['07'], V['08'] + .4, 1.5, .1)
F4, A4 = fondue(V['08'] + .1, V['10'] + .5, 1.6, .1)
OP = dict(L=[.30, -.36, 1.16], R=[-.26, -.36, 1.0])
onkel = figuur('onkel', P, Y1, HG, [[0, vouw(verr=1)], [T('06', 'Es', -.1), dict(basis='armen_wijd')], [V['07'], vouw()], [V['08'] - .1, {**OP, 'mond': LACH, 'verr': 1}], [T('08', 'Ich', -.1), {**OP, 'L': [.30, -.36, 1.24], 'mond': LACH, 'knip': .5}], [V['09'] + .3, {**OP, 'mond': LACH, 'verr': 1}],
                                    [T('10', 'Das', -.1), {**OP, 'mond': LACH, 'knip': .5, 'hoofd': [-6, 5, 0]}], [dip - .1, dict(L=[.36, -.44, 1.12], R=[-.24, -.38, 1.0], romp=[8, 0, 8], mond=LACH, kijk=[1, -.6])], [weg, dict(basis='schrik', L=[.36, -.36, 1.20], R=[-.36, -.30, 1.20], kijk=[1, -1])],
                                    [weg + .9, {**OP, 'mond': [.3, 0, 0], 'verr': 1, 'frons': -1, 'kijk': [.4, .3]}], [V['11'] + .3, dict(basis='schouders', L=[.32, -.36, 1.14])]], ids, schaduw=False, acties=[(weg + .02, 'klap', .4), (E('11', .05), 'knik', 1)],
               vast=[vork('schnitzel', V['08'] + .3, dip + .28, draai=lijn((0, 0), (dip - .1, 0), (dip + .28, -118), (dip + 9, -118))), vork('leeg', weg + .05, None)], kijk=[(dip - .1, weg + .8, .5)])
resi = figuur('resi', P, Y1, HG, [[0, dict(basis='armen_wijd')], [T('06', 'Es', -.1), vertel()], [E('06', .1), vouw()], *F2, [V['09'], vouw(verr=1)], [weg + .05, dict(basis='schrik', L=[.30, -.32, 1.26], R=[-.30, -.32, 1.26])], [weg + .9, zij(mond=[0, .3, 1])], [V['11'] - .05, dict(basis='vertel', knip=0)], [T('11', 'du', -.1), dict(basis='knipoog', kijk=[-1, 0])]], ids, schaduw=False,
              acties=[*A2, (weg + .7, 'lach', .8)], vast=[vork('brood', T('07', 'muss'), V['09'])], kijk=[(weg, V['11'], 'onkel')])
wastl = figuur('wastl', P, Y2, HG, [[0, dict(JUBEL)], [.9, vouw(verr=1)], *F3, [V['09'] - .1, dict(basis='schrik', L=[.36, -.28, 1.24], R=[-.36, -.28, 1.24], kijk=[1, 0])], [T('09', 'Das', -.1), dict(basis='vertel', kijk=[1, 0])], [V['10'], zij()], [weg + .1, dict(JUBEL)], [weg + 1.0, vouw(mond=[0, .4, 1])]], ids, schaduw=False,
               acties=[(.05, 'hop', .10), *A3, (weg + .1, 'hop', .13), (weg + .8, 'lach', 1.3), (E('11'), 'lach', .8)], vast=[vork('brood', V['07'], V['08'] + .9), hoedje()])
poldi = figuur('poldi', P, Y2, HG, [[0, dict(JUBEL)], [1.0, vouw(verr=1)], [V['07'] - .1, dict(basis='pasop', frons=.3, mond=[0, .6, .6])], [E('07', .1), vouw()], *F4, [weg + .15, dict(JUBEL)], [weg + 1.0, zij(mond=[0, .4, 1])]], ids, schaduw=False,
               acties=[(.12, 'hop', .10), *A4, (weg + .15, 'hop', .14), (weg + .9, 'lach', 1.2)], vast=[vork('brood', V['08'], V['10'] + .6), hoedje()])
lagen = [resi, onkel, wastl, poldi, *TAFEL, *KAARS, *spatten('kaasspat', weg, .5, .555, 14, 7, (.018, .036), 1.0, .62), knal('PLOP!', weg, weg + .95, .5, .45, .13, 'rood', draai=6),
         bord('Käsefondue', 'met brood ... en iets beters', .15, V['07'] - .15), *ondertitels(ids, duur)]
scenes.append(schrijf('s04', ids, duur, achtergrond=STUBE, lagen=lagen, licht=BINNEN,
                      shots=[shot(0, V['07'] - .15, 1.0, .5, .5, 1.05), shot(V['07'] - .12, E('07', .2), 1.55, .80, .49, 1.65), shot(V['08'] - .2, V['09'] - .1, 1.50, .38, .48, 1.62), shot(V['09'] - .08, E('09', .1), 1.60, .17, .50, 1.70), shot(V['10'] - .15, dip - .1, 1.50, .38, .48, 1.58),
                             shot(dip - .08, weg + 1.35, 1.22, .5, .52, 1.32), shot(V['11'] - .15, duur, 1.42, .52, .48, 1.52)]))

# ================================================================ 4b. wie zijn schnitzel verliest, wast af
P = dict(onkel=.42, poldi=.83)
Y1, Y2, HG = .765, .765, .48
duur = 5.6
gaap = 3.3
K = []
for k in range(8):
    z = 1 if k % 2 else -1
    K.append([k * .40, dict(L=[.20 + .05 * z, -.44, 1.02 + .04 * z], R=[-.12 + .05 * z, -.44, 1.02 - .04 * z], romp=[11, 0, 5 * z], mond=[.3, 0, .5], kijk=[0, -1], hoofd=[5, 0, 5 * z])])
onkel = figuur('onkel', P, Y1, HG, [*K, [gaap, dict(L=[.16, -.36, 1.30], R=[-.24, -.42, 1.02], romp=[-4, 0, 0], hoofd=[-12, 4, 0], mond=[.5, .9, 0], knip=1)], [gaap + 1.3, dict(L=[.24, -.42, 1.04], R=[-.24, -.42, 1.04], mond=STIL, knip=.5)]], [], schaduw=False)
poldi = figuur('poldi', P, Y2, .44, [[0, vouw(mond=[0, .4, 1])], [1.4, dict(basis='geheim', kijk=[-1, 0], mond=LACH)], [2.4, vouw(mond=[0, .3, 1])], [gaap + .6, dict(basis='geheim', kijk=[-1, 0])]], [], schaduw=False, acties=[(.3, 'lach', 1.0), (1.45, 'hop', .12)], vast=[hoedje()], kijk=[(0, duur, 'onkel')])
SX, SY = .5, .575
r_ = random.Random(8)
berg = [ding('sneeuwbal', SX + dx, SY + dy, w, belicht=False) for dx, dy, w in ((-.085, .012, .075), (.085, .012, .078), (-.04, -.010, .088), (.045, -.012, .090), (0, -.030, .080), (0, .014, .085))]
bellen = []
for i in range(20):
    a, x, d = .2 + i * .24, SX + r_.uniform(-.16, .16), r_.uniform(1.3, 2.0)
    bellen.append(ding('sneeuwbal', lijn(*((a + d * j / 6, x + .02 * math.sin(j * 1.4 + i)) for j in range(7))), lijn(*((a + d * j / 6, SY - .03 - .030 * j) for j in range(7))), r_.uniform(.012, .028), a, a + d, belicht=False))
lagen = [onkel, poldi, ding('zintafel', .5, .720, 1.25, belicht=False), *berg, *bellen, ding('sneeuwbal', .435, [[0, .43], [9, .43]], .001), bord('Afwassen', 'want hij verloor zijn schnitzel', .1, gaap - .1)]
lagen = [l for l in lagen if l.get('breedte') != .001]
scenes.append(schrijf('s04w', [], duur, achtergrond=STUBE, lagen=lagen, licht=BINNEN, shots=[shot(0, gaap, 1.0, .5, .5, 1.05), shot(gaap - .05, duur, 1.55, .44, .46, 1.68)]))

# ================================================================ 5. geluksvarkentjes
ids = ['12', '13', '14']
P = dict(poldi=.13, resi=.375, wastl=.625, onkel=.865)
Y1, Y2, HG = .725, .770, .385
t = zin(.35, '12', .1)
t = zin(t, '13', .45)
t = zin(t, '14', .75)
duur = t + 1.3
VARK = dict(L=[.16, -.40, 1.12], R=[-.16, -.40, 1.12])
geef = T('12', 'Marzipan', -.2)
pig = lambda a=None, b=None: pak('glueckspig', 'L', .30, [.72, .62], a, b)
resi = figuur('resi', P, Y1, HG, [[0, {**VARK, 'mond': LACH, 'eigen_armen': 1}], [geef, dict(basis='armen_wijd')], [T('12', 'Das', -.1), vertel()], [E('12', .1), vouw()], [V['13'] + .3, zij()], [E('14', -.2), dict(basis='schrik', L=[.30, -.32, 1.26], R=[-.30, -.32, 1.26])], [E('14', .6), vouw(mond=[0, .4, 1])]], ids, acties=[(E('14', .6), 'lach', .8)], vast=[pig(None, geef)])
kind = lambda wie, d: [[0, los(verr=1)], [.5 + d, dict(JUBEL)], [geef + d - .1, {**VARK, 'mond': [0, .5, 1], 'verr': 1}], [geef + 1.2 + d, {**VARK, 'L': [.15, -.38, 1.18], 'R': [-.17, -.38, 1.16], 'mond': LACH, 'knip': .5, 'hoofd': [0, 8, 0]}]]
poldi = figuur('poldi', P, Y2, HG, [*kind('poldi', .1), [V['13'], {**VARK, 'mond': LACH}], [E('14', .1), {**VARK, 'mond': [0, .4, 1]}]], ids, acties=[(.6, 'hop', .11), (geef + .2, 'hop', .10), (E('14', .2), 'lach', 1.0)], vast=[pig(geef + .05), hoedje()])
wastl = figuur('wastl', P, Y2, HG, [*kind('wastl', .0), [V['13'] - .15, {**VARK, 'mond': [0, .4, .2], 'verr': 1, 'kijk': [1, 0]}], [E('13', .2), {**VARK, 'mond': STIL, 'verr': 1}], [E('14', .1), {**VARK, 'mond': [0, .4, 1]}]], ids, acties=[(.5, 'hop', .12), (geef + .1, 'hop', .09), (E('14', .25), 'lach', 1.0)], vast=[pig(geef), hoedje()])
onkel = figuur('onkel', P, Y1, HG, [[0, dict(L=[.10, -.38, 1.30], R=[-.12, -.36, 1.08], mond=[0, .2, .5], kijk=[-.3, 1])], [V['13'] + .5, dict(basis='schrik', L=[.24, -.34, 1.20], R=[-.24, -.34, 1.20], mond=[.3, 0, .2])], [V['14'] - .1, dict(basis='schouders')], [T('14', 'Das', -.1), dict(L=[.13, -.42, 1.02], R=[-.13, -.42, 1.02], mond=LACH, knip=.5, romp=[-5, 0, 0], buik=1)],
                                    [E('14', .1), dict(L=[.14, -.42, 1.00], R=[-.12, -.42, 1.06], mond=LACH, knip=1, romp=[-5, 0, 0], buik=1)]], ids, acties=[(.3, 'kauw', V['14'] - .6), (E('14', .4), 'hop', .05)])
lagen = [resi, onkel, poldi, wastl, *[z for i, x in enumerate((.13, .625)) for z in snippers(geef + .05, x, .52, 4 + i, 10)], bord('Glücksschwein', 'varkentje van marsepein: brengt geluk', T('12', 'Glücksschwein', -.1), V['13'] - .15), *ondertitels(ids, duur)]
scenes.append(schrijf('s05', ids, duur, achtergrond=STUBE, lagen=lagen, licht=BINNEN, shots=[shot(0, T('12', 'Das'), 1.0, .5, .5, 1.05), shot(T('12', 'Das', -.1), E('12', .1), 1.50, .15, .55, 1.62), shot(V['13'] - .3, E('13', .35), 1.30, .75, .52, 1.36), shot(V['14'] - .2, duur, 1.55, .84, .47, 1.70)]))

# ================================================================ 6. tin gieten
ids = ['15', '16', '17', '18', '19']
P = dict(resi=.13, poldi=.375, onkel=.625, wastl=.865)
Y1, Y2, HG = .760, .748, .42
t = zin(.3, '15', .1)
giet = T('15', 'Zinn', .15)
t = zin(t, '16', .75)
t = zin(t, '17', .55)
t = zin(t, '18', .65)
t = zin(t, '19', .75)
duur = t + 1.0
KF['s06'] = dict(giet=giet)
toon = dict(L=[.34, -.38, 1.14], R=[-.20, -.38, 1.04])
def stuk(w, a, b, x, br=.17):                                         # het tin springt uit de kom en staat dan groot op tafel
    return ding('tin_' + w, lijn((a, .5), (a + .5, x), (a + 9, x)), lijn((a, .575), (a + .22, .42), (a + .5, .575), (a + .62, .560), (a + .74, .573), (a + 9, .573)), lijn((a, .03), (a + .5, br), (a + 9, br)), a, b, belicht=False)
poldi = figuur('poldi', P, Y2, HG, [[0, dict(L=[.26, -.40, 1.12], R=[-.26, -.34, 1.02], mond=LACH, verr=1)], [giet - .1, dict(L=[.30, -.46, 1.10], R=[-.24, -.38, 1.0], romp=[10, 0, 6], mond=[.3, 0, .4], kijk=[.8, -1])], [T('15', 'Die', -.1), dict(basis='vertel')], [T('15', 'zeigt', -.1), dict(basis='geheim', kijk=[0, 0])], [V['16'], vouw()],
                                    [V['18'] + .4, zij(mond=STIL)], [V['19'] - .1, dict(basis='pasop', frons=.2, mond=[0, .5, .6])], [E('19', .05), dict(basis='schouders')]], ids, schaduw=False, acties=[(giet + .1, 'klap', .3), (V['18'] + .8, 'schud', .8), (V['19'] + .3, 'schud', .8)],
               vast=[pak('gietlepel', 'L', .30, [.85, .38], None, T('15', 'Die', -.05), draai=lijn((-1, 0), (giet - .1, 0), (giet + .2, 32), (giet + 9, 32)), spiegel=True), hoedje()], kijk=[(0, giet + .6, .5)])
resi = figuur('resi', P, Y1, HG, [[0, vouw()], [giet, dict(basis='schrik', L=[.28, -.32, 1.24], R=[-.28, -.32, 1.24])], [giet + .8, vouw()], [V['16'] - .3, {**toon, 'mond': [0, .5, .8], 'verr': 1}], [T('16', 'Das', -.1), {**toon, 'mond': LACH, 'knip': .5, 'hoofd': [0, 7, 0]}], [V['17'] + .4, {**toon, 'L': [.34, -.38, 1.08], 'mond': LACH}], [V['19'], vouw(mond=[0, .3, 1])]], ids, schaduw=False,
              acties=[(E('19', .1), 'lach', .8)])
wastl = figuur('wastl', P, Y2, HG, [[0, vouw(verr=1)], [giet, dict(basis='schrik', L=[.28, -.32, 1.22], R=[-.28, -.32, 1.22])], [giet + .9, vouw()], [V['17'] - .3, {**toon, 'mond': [0, .8, .4], 'verr': 1}], [E('17', .1), {**toon, 'L': [.30, -.38, 1.08], 'mond': LACH}], [V['19'], vouw(mond=[0, .3, 1])]], ids, schaduw=False,
               acties=[(giet + .05, 'hop', .10), (T('17', 'Ski'), 'hop', .10), (E('19', .1), 'lach', .9)], vast=[hoedje()])
onkel = figuur('onkel', P, Y1, HG, [[0, zij()], [giet, dict(basis='schrik', L=[.30, -.32, 1.24], R=[-.30, -.32, 1.24])], [giet + .9, vouw(verr=1)], [V['18'] - .35, {**toon, 'mond': LACH, 'verr': 1}], [T('18', 'Schnitzel', -.15), {**toon, 'L': [.38, -.34, 1.24], 'R': [-.24, -.36, 1.10], 'mond': [0, 1, .4], 'verr': 1}], [V['19'] + .3, {**toon, 'mond': [.2, 0, .3], 'frons': -1}],
                                    [E('19', .05), {**toon, 'mond': LACH, 'knip': 1, 'L': [.24, -.38, 1.10], 'R': [-.15, -.38, 1.10], 'hoofd': [3, 9, 0]}]], ids, schaduw=False, acties=[(T('18', 'Schnitzel'), 'hop', .09)])
lagen = [resi, onkel, poldi, wastl, ding('zintafel', .5, .720, 1.25, belicht=False), stuk('hart', V['16'] - .3, duur + 1, .13), stuk('berg', V['17'] - .3, duur + 1, .85), stuk('schnitzel', V['18'] - .35, duur + 1, .66, .19), *(dict(soort='lantaarn', x=x, y=.560, straal=.036, sterkte=.28) for x in (.258, .758)), *spatten('sneeuwbal', giet + .15, .5, .565, 14, 11, (.010, .022), .9, .60), knal('TSSSS!', giet + .12, giet + 1.0, .53, .455, .10, 'creme', draai=-5),
         bord('Zinngießen', 'tin gieten: wat brengt 2027?', .15, V['16'] - .3), *ondertitels(ids, duur)]
scenes.append(schrijf('s06', ids, duur, achtergrond=STUBE, lagen=lagen, licht=BINNEN, shots=[shot(0, giet - .35, 1.0, .5, .5, 1.04), shot(giet - .32, T('15', 'Die', -.05), 1.55, .46, .52, 1.68), shot(T('15', 'Die'), V['16'] - .35, 1.40, .38, .49, 1.48), shot(V['16'] - .32, V['17'] - .35, 1.72, .13, .50, 1.86), shot(V['17'] - .32, V['18'] - .4, 1.72, .87, .50, 1.86),
                             shot(V['18'] - .38, V['19'] - .15, 1.62, .625, .48, 1.75), shot(V['19'] - .12, duur, 1.0, .5, .5, 1.05)]))

# ================================================================ 6b. goede voornemens
ids = ['38', '39', '40', '41']
P = dict(resi=.165, onkel=.50, wastl=.84)
Y1, Y2, HG = .775, .80, .45
t = zin(.3, '38', .1)
t = zin(t, '39', .45)
t = zin(t, '40', .45)
t = zin(t, '41', .30)
duur = t + 1.3
eet = T('39', 'Nur', -.1)
onkel = figuur('onkel', P, Y1, HG, [[0, vouw()], [V['38'] + 1.0, dict(basis='denk')], [V['39'] - .1, dict(basis='trots', knip=0)], [T('39', 'Schnitzel', -.1), dict(basis='armen_wijd')], [eet, dict(L=[.24, -.40, 1.20], wL=1, tL=0, R=[-.20, -.36, 1.04], mond=[0, .6, .3], verr=1)], [T('39', 'zu', -.1), dict(L=[.24, -.36, 1.06], R=[-.24, -.40, 1.20], wR=1, tR=0, mond=[0, .6, .3], verr=1)],
                                    [T('39', 'am', -.1), dict(basis='vertel')], [E('39', .1), dict(basis='trots', knip=1)], [E('40', -.2), dict(basis='denk', knip=0)], [V['41'] - .1, dict(basis='verliefd', knip=.5)], [T('41', 'träume', -.1), dict(basis='verliefd')]], ids, acties=[(T('39', 'Schnitzel'), 'hop', .08), (E('39', .1), 'knik', 1)])
resi = figuur('resi', P, Y1, HG, [[0, vertel()], [E('38', .1), vouw(verr=1)], [T('39', 'Schnitzel', .3), dict(basis='schrik', L=[.28, -.32, 1.22], R=[-.28, -.32, 1.22])], [eet + .4, dict(basis='schouders', mond=STIL)], [E('39', .1), zij(mond=[0, .3, 1])], [V['41'] + .5, dict(basis='verliefd', knip=0)]], ids, acties=[(eet + .9, 'schud', .9), (E('39', .2), 'lach', .8)])
wastl = figuur('wastl', P, Y2, HG, [[0, los(verr=1)], [eet + .3, vouw(mond=[0, .3, 1])], [V['40'] - .15, dict(basis='geheim', kijk=[-1, 0])], [E('40', .15), vouw(verr=1)], [T('41', 'träume', .2), vouw(mond=[0, .8, .5], verr=1, kijk=[-.6, 1])]], ids, acties=[(eet + .6, 'lach', 1.1), (T('41', 'träume', .2), 'hop', .13)], vast=[hoedje()])
droom = [ding('schnitzel', lijn(*((T('41', 'träume') + d + .2 * q, x + .02 * math.sin(q + d * 4)) for q in range(9))), lijn(*((T('41', 'träume') + d + .2 * q, .36 - .020 * q) for q in range(9))), w, T('41', 'träume') + d, duur + 1, belicht=False) for d, x, w in ((0, .42, .12), (.3, .62, .10), (.65, .50, .14))]
lagen = [resi, onkel, wastl, *droom, bord('Goede voornemens', 'voor 2027', .1, V['39'] - .1), *ondertitels(ids, duur)]
scenes.append(schrijf('s06v', ids, duur, achtergrond=STUBE, lagen=lagen, licht=BINNEN, shots=[shot(0, V['39'] - .15, 1.0, .5, .5, 1.05), shot(V['39'] - .12, V['40'] - .2, 1.45, .5, .46, 1.60), shot(V['40'] - .17, V['41'] - .15, 1.55, .80, .53, 1.62), shot(V['41'] - .12, duur, 1.15, .5, .49, 1.05)]))

# ================================================================ 7. wachten
KLOKX, KLOKY, KLOKB = .80, .215, .34


def klok(U):
    """Klok met wijzers; U = [(tijd in de scene, minuten na 22 uur), ...]."""
    return [ding('klok', KLOKX, KLOKY, KLOKB, belicht=False), ding('wijzer_klein', KLOKX, KLOKY, KLOKB, draai=lijn(*((t, -(300 + m * .5)) for t, m in U)), belicht=False), ding('wijzer_groot', KLOKX, KLOKY, KLOKB, draai=lijn(*((t, -m * 6) for t, m in U)), belicht=False)]


ids = ['20', '21']
P = dict(onkel=.42, wastl=.80)
Y1, Y2, HG = .765, .765, .48
t = zin(.45, '20', .1)
dut = T('20', 'Augen', .1)
spin = E('20', .5)
zet = spin + 3.1
t = zin(zet, '21', .75)
duur = t + 1.0
KF['s07'] = dict(dut=dut, spin=spin, zet=zet)
onkel = figuur('onkel', P, Y1, HG, [[0, dict(basis='trots', knip=0)], [T('20', 'Ich', -.1), dict(basis='armen_wijd', knip=[.5, .5])], [T('20', 'müde', -.1), dict(L=[.13, -.37, 1.22], R=[-.24, -.38, 1.0], mond=[0, 1, 0], knip=1, hoofd=[-10, 0, 0])], [T('20', 'Ich', -.1, 1), dict(basis='vertel', knip=[.5, .5])], [dut, dict(L=[.24, -.40, 1.00], R=[-.24, -.40, 1.00], romp=[4, 0, 0], knip=1, mond=STIL)],
                                    [E('20', .15), slaap()], [spin + 1.0, slaap(rek=1.03)], [spin + 2.0, slaap()], [spin + 3.0, slaap(rek=1.03)], [spin + 4.0, slaap()]], ids, schaduw=False, vast=[pak('glueckspig', 'hoed', .26, [.52, .90], zet)], acties=[(zet, 'klap', .25)])
onkel['beweging']['aandacht'] = [[0, None]]
wastl = figuur('wastl', P, Y2, HG, [[0, los()], [zet - 1.3, {**VARK, 'mond': LACH, 'eigen_armen': 1}], [zet - .35, dict(L=[.18, -.34, 1.30], R=[-.34, -.38, 1.30], romp=[4, 0, -14], mond=LACH, kijk=[-1, .4])], [zet + .35, dict(basis='geheim', kijk=[-1, 0])], [V['21'] - .05, dict(basis='schouders')], [E('21', .1), vouw(mond=[0, .4, 1])]], ids, schaduw=False,
               x=lijn((-3, 1.45), (zet - 1.7, 1.30), (zet - .45, .70), (zet + .2, .70), (zet + .8, .80), (duur + 9, .80)), pas=.28, acties=[(E('21', .1), 'lach', .9)], vast=[pak('glueckspig', 'L', .26, [.80, .62], None, zet), hoedje()], kijk=[(0, V['21'], 'onkel')])
lagen = [*klok([(-1, 30), (spin, 30), (spin + 2.7, 110), (duur + 9, 110)]), onkel, wastl, *TAFEL, *KAARS, *zzz(E('20', .4), duur - .2, .55, .36), *ondertitels(ids, duur)]
scenes.append(schrijf('s07', ids, duur, achtergrond=STUBE, lagen=lagen, licht=BINNEN, shots=[shot(0, T('20', 'Ich', -.1, 1), 1.0, .5, .5, 1.05), shot(T('20', 'Ich', -.08, 1), E('20', .4), 1.65, .42, .44, 1.80), shot(spin - .08, spin + 2.0, 1.0, .5, .5), shot(zet - 1.2, V['21'] - .1, 1.12, .54, .48, 1.18), shot(V['21'] - .08, duur, 1.45, .62, .48, 1.55)]))

# ================================================================ 8. champagne!
ids = ['22', '23', '24']
P = dict(wastl=.115, onkel=.375, resi=.655, poldi=.885)
Y1, Y2, HG = .760, .748, .42
t = zin(.35, '22', .1)
plop = t + .35
raak = plop + .42
t = zin(raak, '23', .75)
t = zin(t, '24', .30)
hup = T('24', 'Schnell', -.1)
duur = t + .85
KF['s08'] = dict(plop=plop, raak=raak)
FLES = dict(L=[.31, -.40, 1.12], R=[.02, -.42, 1.06])
onkel = figuur('onkel', P, Y1, HG, [[0, slaap()], [1.0, slaap(rek=1.03)], [2.0, slaap()], [raak, dict(basis='schrik', vaart=1.5)], [V['23'] - .05, dict(basis='schrik', L=[.36, -.28, 1.22], R=[-.36, -.28, 1.22], kijk=[-1, 0], hoofd=[0, 0, -20])], [T('23', 'Wo', -.05), dict(basis='schrik', L=[.36, -.28, 1.22], R=[-.36, -.28, 1.22], kijk=[1, 0], hoofd=[0, 0, 20])],
                                    [T('23', 'Ist', -.1), dict(basis='denk', knip=[.5, 0])], [V['24'] + .3, dict(basis='schrik', L=[.36, -.28, 1.24], R=[-.36, -.28, 1.24])], [hup + .3, dict(JUBEL)]], ids, schaduw=False, acties=[(raak, 'klap', 1.), (raak + .02, 'hop', .16), (hup + .3, 'hop', .12)],
               vast=[pak('glueckspig', 'hoed', .26, [.52, .90], None, raak)], kijk=[(0, V['24'], None)])
resi = figuur('resi', P, Y1, HG, [[0, {**FLES, 'mond': LACH, 'verr': 1}], [T('22', 'Jetzt', -.1), {**FLES, 'mond': [0, .4, .8], 'knip': [0, 1]}], [plop - .35, dict(L=[.30, -.44, 1.06], R=[.04, -.44, 1.06], romp=[8, 0, 0], mond=[.4, 0, 0], frons=1, knip=.5)], [plop, dict(L=[.34, -.38, 1.20], R=[-.20, -.38, 1.12], romp=[-6, 0, 0], mond=[0, 1, .4], verr=1, vaart=1.4)],
                                  [raak + .4, {**FLES, 'mond': [0, .4, 1]}], [hup, {**FLES, 'mond': LACH}]], ids, schaduw=False, acties=[(raak + .5, 'lach', 1.4)], vast=[pak('sektfles', 'L', .15, [.5, .62], draai=-9)], kijk=[(0, raak, None), (raak, V['24'], 'onkel')])
wastl = figuur('wastl', P, Y2, HG, [[0, vouw(verr=1)], [plop, dict(basis='schrik', L=[.36, -.28, 1.24], R=[-.36, -.28, 1.24])], [raak + .1, dict(JUBEL)], [V['23'] + .6, vouw(mond=[0, .4, 1])], [hup + .2, dict(JUBEL)]], ids, schaduw=False, acties=[(raak + .1, 'hop', .12), (V['23'] + .5, 'lach', 1.3), (hup + .2, 'hop', .13)], vast=[hoedje()])
poldi = figuur('poldi', P, Y2, HG, [[0, vouw(verr=1)], [plop - .4, dict(L=[.17, -.33, 1.40], R=[-.17, -.33, 1.40], knip=1, mond=STIL)], [raak + .1, dict(JUBEL)], [V['23'] + .6, vouw(mond=[0, .4, 1])], [V['24'] - .1, dict(basis='vertel', kijk=[-1, 0])], [hup, dict(JUBEL)]], ids, schaduw=False, acties=[(raak + .15, 'hop', .12), (hup + .05, 'hop', .14), (V['23'] + .7, 'lach', 1.0)], vast=[hoedje()])
FX, FY = .765, .360                                                    # hals van de fles
kx, ky = boog(plop, raak, (FX, FY), (.385, .30), .10)
kx2, ky2 = boog(raak, raak + .75, (.385, .30), (.06, .50), .12)
vx, vy = boog(raak, raak + .85, (.385, .285), (.20, .60), .16)
schuim = [z for k in range(7) for z in spatten('sneeuwbal', plop + .02 + .10 * k, FX, FY, 5, 40 + k, (.014, .034), .55, .70)]
lagen = [*klok([(-1, 114.6), (0, 115), (duur + 9, 115.4)]), resi, onkel, wastl, poldi, *TAFEL, *KAARS, ding('kurk', kx, ky, .045, plop, raak, draai=lijn((plop, 0), (raak, 500)), belicht=False), ding('kurk', kx2, ky2, .045, raak, raak + .75, draai=lijn((raak, 0), (raak + .75, 500)), belicht=False),
         ding('glueckspig', vx, vy, .13, raak, raak + .85, draai=lijn((raak, 0), (raak + .85, 380)), belicht=False), *schuim, *zzz(.1, plop, .50, .36), knal('KNAL!', plop, plop + .9, .34, .20, .15, 'rood', draai=-7), *ondertitels(ids, duur)]
scenes.append(schrijf('s08', ids, duur, achtergrond=STUBE, lagen=lagen, licht=BINNEN, shots=[shot(0, T('22', 'Jetzt', -.1), 1.0, .5, .5, 1.03), shot(T('22', 'Jetzt', -.08), plop - .06, 1.50, .64, .47, 1.68), shot(plop - .04, raak + .7, 1.0, .5, .5), shot(V['23'] - .1, E('23', .1), 1.62, .375, .45, 1.75), shot(V['24'] - .15, duur, 1.0, .5, .5, 1.08)]))

# ================================================================ 9. het dorp uit
SJAAL = True
ids = ['25', '26', '27']
t = zin(.45, '25', .1)
t = zin(t, '26', .35)
duur = zin(t, '27', .30) + 1.0
P = dict(resi=.845, onkel=.605, wastl=.355, poldi=.135)
TEMPO, HG = .30, .385
grond = lijn((-3, -3 * TEMPO), (-1, -TEMPO), (duur + 1, (duur + 1) * TEMPO), (duur + 3, (duur + 3) * TEMPO))
mee = lambda f, x0: lijn((-3, x0 + 3 * f * TEMPO), (-1, x0 + f * TEMPO), (duur + 1, x0 - (duur + 1) * f * TEMPO), (duur + 3, x0 - (duur + 3) * f * TEMPO))
drijf = lambda wie, a, f: lijn(*((t, P[wie] + a * math.sin(f * t + a * 90)) for t in [i * .5 - 1 for i in range(int(duur * 2) + 6)]))
Y1, Y2 = .660, .710
HELM = dict(helm=1, bril=1)
DRAAG = dict(R=[-.40, -.26, 1.00], L=[.34, -.14, .95], eigen_armen=1)
resi = figuur('resi', P, Y1, HG, [[0, los()], [V['26'] - .1, dict(eigen_armen=1, L=[.36, -.12, .93], R=[-.34, -.34, 1.12], mond=[0, .4, .3], verr=1)], [E('26', .1), los()], [E('27', .1), los(knip=.5)]], ids, x=drijf('resi', .012, .9), pas=.43, wereld=grond, acties=[(E('27', .1), 'lach', .8)], kijk=[(V['26'] - .2, E('27', .5), 'onkel')])
onkel = figuur('onkel', P, Y1, HG, [[0, {**DRAAG, 'mond': LACH}], [V['25'], {**DRAAG, 'mond': [0, .5, .3]}], [T('25', 'Und', -.1), {**DRAAG, 'L': [.36, -.32, 1.14], 'mond': [0, .5, .3], 'verr': 1}], [E('25', .1), {**DRAAG, 'mond': LACH}], [V['27'] - .1, {**DRAAG, 'L': [.14, -.36, 1.20], 'mond': LACH, 'knip': .5}]], ids, x=drijf('onkel', .010, .7), pas=.46, wereld=grond, uitrusting='ski',
               vast=[pak('raketten', 'R', .20, [.5, .50], draai=16)], acties=[(V['27'] + .1, 'knik', 1)])
wastl = figuur('wastl', P, Y2, HG, [[0, los()], [V['26'] + .6, los(verr=1)]], ids, x=drijf('wastl', .022, 1.3), pas=.33, wereld=grond, acties=[(.9, 'hop', .10), (2.6, 'hop', .11), (5.2, 'hop', .10), (E('26'), 'lach', .9), (E('27', .1), 'hop', .10)])
poldi = figuur('poldi', P, Y2, HG, [[0, los()], [3.2, los(verr=1)]], ids, x=drijf('poldi', .020, 1.1), pas=.34, wereld=grond, acties=[(1.7, 'hop', .10), (4.0, 'hop', .11), (6.4, 'hop', .10), (E('26', .1), 'lach', .9)])
for l in (onkel,):
    for _, h in l['houding']:
        h.update(HELM)
        h.pop('sjaal', None)
lagen = [ding('dorpsstraat', mee(.42, 1.62), .430, 4.7, belicht=False), ding('sneeuwstrook', mee(1., 2.1), .780, 5.0, belicht=False), dict(soort='sneeuw', aantal=130), resi, onkel, wastl, poldi,
         dict(soort='voorgrond', naam='denneboom', x=mee(1.75, 2.1), y=1.06, breedte=.50, wazig=9, donker=.35), dict(soort='voorgrond', naam='denneboom', x=mee(1.75, 4.3), y=1.08, breedte=.56, wazig=11, donker=.35),
         {**bord('Vuurwerk', 'alleen buiten het dorp', T('25', 'Und', -.1), V['26'] - .15), 'y': .105}, *ondertitels(ids, duur)]
NACHT = dict(ramen_vanaf=.45)
scenes.append(schrijf('s09', ids, duur, achtergrond=dict(naam='kerstpad', zoom=1.5, x=lijn((0, .40), (duur, .52)), y=.40), lagen=lagen, licht=MAAN, nacht=NACHT,
                      shots=[shot(0, T('25', 'Und'), 1.12, .5, .55, 1.17), shot(T('25', 'Und', -.1), E('25', .1), 1.18, .57, .53, 1.24), shot(V['26'] - .2, V['27'] - .15, 1.45, .74, .55, 1.52), shot(V['27'] - .12, duur, 1.60, .605, .52, 1.75)]))

# ================================================================ 10. de lont
ids = ['28']
P = dict(onkel=.34)
VELD = dict(naam='feestveld', zoom=1.0)
HG = .44
POTX, POTY = .76, .735
aan = 1.55
t = zin(aan, '28', .55)
weg = T('28', 'Alle', -.05)
duur = E('28', 1.35)
KF['s10'] = dict(aan=aan, weg=weg)
steek = dict(L=[.40, -.42, .72], R=[-.20, -.34, .92], romp=[24, 0, 8], heup=[0, .06, -.12], mond=[.2, 0, .3], kijk=[1, -.8], hoofd=[0, 0, 12])
onkel = figuur('onkel', P, .800, HG, [[0, los()], [.55, dict(L=[.28, -.40, 1.0], R=[-.24, -.36, 1.0], mond=LACH, kijk=[1, -.5])], [aan - .65, steek], [aan + .35, dict(basis='schrik', L=[.34, -.30, 1.22], R=[-.34, -.30, 1.22])], [V['28'] + .5, dict(basis='pasop', frons=.4)], [weg, los(mond=[0, .8, .3], verr=1)]], ids, uitrusting='ski',
               x=lijn((-3, -.6), (-1, -.15), (.5, .34), (weg + .05, .34), (weg + .5, .27), (weg + 1.6, -.36), (weg + 9, -.37)), pas=.27, vast=[pak('lontstok', 'L', .25, [.88, .32], .35, aan + .35, spiegel=True, draai=-14)], acties=[(aan + .35, 'hop', .10)], kijk=[(0, V['28'], POTX)])
for _, h in onkel['houding']:
    h.update(HELM)
    h.pop('sjaal', None)
LONT = [(POTX - .150, POTY + .010), (POTX - .140, POTY - .012), (POTX - .115, POTY - .034), (POTX - .080, POTY - .046)]
vonk = dict(soort='lantaarn', x=lijn(*((aan + .1 + (duur - aan) * i / 3, p[0]) for i, p in enumerate(LONT))), y=lijn(*((aan + .1 + (duur - aan) * i / 3, p[1]) for i, p in enumerate(LONT))), straal=[[0, .012], [aan + .4, .026], [aan + .8, .016], [aan + 1.2, .026], [aan + 1.7, .016], [aan + 2.4, .028], [duur, .02]], sterkte=.95, van=round(aan + .1, 2))
lagen = [ding('vuurpot', POTX, POTY, .34, belicht=False, helder=True), onkel, vonk, dict(soort='sneeuw', aantal=70), *ondertitels(ids, duur)]
scenes.append(schrijf('s10', ids, duur, achtergrond=VELD, lagen=lagen, licht=MAAN, nacht=NACHT, shots=[shot(0, aan - .6, 1.0, .5, .5, 1.04), shot(aan - .55, V['28'] - .1, 1.42, .53, .60, 1.55), shot(V['28'] - .08, duur, 1.0, .5, .5)]))

# ================================================================ 11. aftellen ... en dan niets
ids = ['29', '30', '31']
P = dict(poldi=.105, resi=.305, onkel=.525, wastl=.725)
Y1, Y2, HG = .790, .815, .385
t = zin(.45, '29', .1)
nul = V['29'] + 5.0
t = zin(nul, '30', 1.25)
t = zin(t, '31', .35)
piep = t + .35
duur = piep + 1.35
KF['s11'] = dict(nul=nul, piep=piep)
KIJKPOT = [(0, V['30'], .93), (E('31', .1), duur, .93)]
tel = lambda d: [[0, vouw(verr=1)], [V['29'] - .1 + d, dict(basis='vertel', verr=1)], [V['29'] + 3.9 + d, dict(L=[.24, -.34, 1.24], R=[-.24, -.34, 1.24], mond=[0, .8, .5], verr=1)], [nul - .05 + d, dict(L=[.17, -.33, 1.38], R=[-.17, -.33, 1.38], knip=1, mond=STIL)], [nul + .85 + d, vouw(verr=1, mond=STIL)]]
hopjes = lambda d: [(V['29'] + k + d, 'hop', .05 + .012 * k) for k in range(5)]
onkel = figuur('onkel', P, Y1, HG, [*tel(0), [V['30'] + .3, dict(basis='denk')], [V['31'] - .1, dict(basis='pasop', frons=.6)], [T('31', 'Einfach', -.1), dict(basis='vertel')], [piep, dict(basis='schrik', kijk=[1, 1], L=[.34, -.30, 1.22], R=[-.34, -.30, 1.22])]], ids, uitrusting='ski', kijk=KIJKPOT, acties=[(V['31'] + .2, 'schud', .8)])
for _, h in onkel['houding']:
    h.update(HELM)
    h.pop('sjaal', None)
resi = figuur('resi', P, Y1, HG, [*tel(.06), [piep, dict(basis='schrik', kijk=[1, 1], L=[.30, -.32, 1.24], R=[-.30, -.32, 1.24])]], ids, kijk=KIJKPOT, acties=[(V['31'] + 1.2, 'knik', .8)])
wastl = figuur('wastl', P, Y2, HG, [*tel(.03), [V['30'] - .1, dict(basis='schouders')], [V['31'] + .3, vouw(mond=STIL)], [piep, dict(basis='schrik', kijk=[1, 1], L=[.34, -.30, 1.22], R=[-.34, -.30, 1.22])]], ids, kijk=KIJKPOT, acties=hopjes(.03))
poldi = figuur('poldi', P, Y2, HG, [*tel(.09), [piep, dict(basis='schrik', kijk=[1, 1], L=[.34, -.30, 1.22], R=[-.34, -.30, 1.22])]], ids, kijk=KIJKPOT, acties=hopjes(.08))
cijfers = [knal(c, V['29'] + k, V['29'] + k + .92, .5, .235, .34, 'rood') for k, c in enumerate('54321')]
lagen = [ding('vuurpot', .905, .715, .17, belicht=False, helder=True), resi, onkel, poldi, wastl, dict(soort='lantaarn', x=.835, y=.700, straal=[[0, .02], [1, .035], [2, .02], [3, .035], [4, .02], [nul, .03], [nul + .3, .001]], sterkte=.9, tot=round(nul + .3, 2)), dict(soort='sneeuw', aantal=80),
         *cijfers, knal('...', nul + .75, V['30'] - .1, .5, .25, .22, 'creme'), knal('FIEEEEUW!', piep, duur + 1, .55, .22, .11, 'creme', draai=9), *ondertitels(ids[1:], duur)]
scenes.append(schrijf('s11', ids, duur, achtergrond=VELD, lagen=lagen, licht=MAAN, nacht=NACHT, vuurwerk=[[piep + .75 + .6, .70, .10, .02, 'rond', [.905, .69]]],
                      shots=[shot(0, nul, 1.0, .5, .5, 1.06), shot(nul, V['30'] - .2, 1.0, .5, .5), shot(V['30'] - .18, E('30', .15), 1.70, .725, .56, 1.80), shot(V['31'] - .15, piep - .1, 1.60, .525, .52, 1.70), shot(piep - .08)]))

# ================================================================ 12. Prosit Neujahr!
ids = ['32', '33']
P = dict(poldi=.125, resi=.375, onkel=.61, wastl=.84)
Y1, Y2, HG = .800, .825, .385
boem = .55
t = zin(boem, '32', .35)
stuk2 = t + 1.7
t = zin(stuk2, '33', .1)
proosten = t + .35
duur = proosten + 3.2
KF['s12'] = dict(boem=boem, stuk2=stuk2, proosten=proosten)
VOL = dict(L=[.34, -.32, 1.22], R=[-.26, -.36, 1.0], mond=LACH, verr=1)
HEF = dict(L=[.32, -.32, 1.34], R=[-.26, -.36, 1.0], mond=[0, .6, 1], verr=1, hoofd=[-4, 0, 0])
SLOK = dict(L=[.12, -.38, 1.30], R=[-.24, -.38, 1.0], mond=[.4, 0, 0], knip=1, hoofd=[-7, 0, 0])
op_ = lambda d: [[0, dict(L=[.22, -.34, 1.26], R=[-.22, -.34, 1.26], mond=[.5, 0, 0], verr=1, kijk=[0, 1])], [boem + .1 + d, dict(basis='juich')], [boem + 1.0 + d, dict(basis='armen_wijd', kijk=[0, 1], hoofd=[-12, 0, 0])], [V['32'] - .1 + d, dict(basis='juich')], [E('32', .5) + d, dict(basis='armen_wijd', mond=[0, .4, 1])]]
klink = lambda d: [[proosten - .3 + d, VOL], [proosten + .55 + d * .5, HEF], [proosten + 1.45 + d, SLOK], [proosten + 2.4 + d, VOL]]
glas = lambda n: pak(n, 'L', .105 if n == 'sektglas' else .125, [.5, .72] if n == 'sektglas' else [.42, .55], proosten - .25)
onkel = figuur('onkel', P, Y1, HG, [*op_(0), [V['33'] - .1, dict(basis='juich')], [T('33', 'Ich', -.1, 1), dict(basis='trots', knip=0)], [T('33', 'Und', -.1), dict(basis='armen_wijd', kijk=[-.3, 1], hoofd=[-10, 0, 0])], *klink(0)], ids, uitrusting='ski', acties=[(boem + .1, 'hop', .16), (V['32'] + .3, 'hop', .16), (V['33'] + .4, 'hop', .14), (T('33', 'wach'), 'knik', 1)], vast=[glas('sektglas')])
for _, h in onkel['houding']:
    h.update(HELM)
    h.pop('sjaal', None)
resi = figuur('resi', P, Y1, HG, [*op_(.07), [V['33'] + .5, dict(basis='verliefd', knip=0)], *klink(.12)], ids, acties=[(boem + .15, 'hop', .11), (V['32'] + .35, 'hop', .12), (V['33'] + .8, 'lach', 1.0)], vast=[glas('sektglas')])
wastl = figuur('wastl', P, Y2, HG, [*op_(.03), [V['33'] + .4, vouw(mond=[0, .4, 1])], *klink(.20)], ids, acties=[(boem + .12, 'hop', .17), (V['32'] + .25, 'hop', .18), (E('32', .9), 'hop', .15), (stuk2 - .3, 'hop', .14)], vast=[glas('mok')])
poldi = figuur('poldi', P, Y2, HG, [*op_(.12), [V['33'] + .6, vouw(mond=[0, .4, 1])], *klink(.26)], ids, acties=[(boem + .2, 'hop', .17), (V['32'] + .32, 'hop', .18), (E('32', 1.0), 'hop', .15)], vast=[glas('mok')])
r = random.Random(27)
VW = [[boem, .5, .30, .20, 'dubbel'], [boem + .35, .18, .22, .19, 'rond'], [boem + .6, .84, .20, .19, 'wilg'], [E('32', -.1), .5, .205, .37, 'tekst:2027'], [E('32', .35), .14, .36, .13, 'rond'], [E('32', .6), .86, .37, .13, 'dubbel']]
q = E('32', 3.3)
while q < duur - .1:
    VW.append([round(q, 2), round(.12 + .76 * r.random(), 2), round(.12 + .20 * r.random(), 3), round(.14 + .09 * r.random(), 2), r.choice(['dubbel', 'rond', 'wilg', 'dubbel'])])
    q += r.uniform(.38, .75)
VW += [[proosten + .8, .5, .20, .20, 'hart']]
PAD = dict(naam='kerstpad', zoom=1.0)
lagen = [resi, onkel, poldi, wastl, dict(soort='sneeuw', aantal=60), *[{**z, 'helder': True} for i, (a, b) in enumerate(((.2, boem), (.8, boem + .2), (.5, V['32']), (.15, E('32')), (.85, E('32', .3)))) for z in snippers(b, a, .50, 60 + i, 14)], *ondertitels(ids, duur)]
scenes.append(schrijf('s12', ids, duur, achtergrond=VELD, lagen=lagen, licht=MAAN, nacht=NACHT, vuurwerk=VW, shots=[shot(0, stuk2 - .1, 1.0, .5, .5), shot(V['33'] - .12, T('33', 'Und', -.1), 1.55, .625, .54, 1.68), shot(T('33', 'Und', -.08), duur, 1.0, .5, .5, 1.05)]))

# ================================================================ 12b. het grote vuurwerk
ids = ['42']
P = dict(poldi=.36, wastl=.64)
Y1, Y2, HG = .800, .800, .40
t = zin(.25, '42', .1)
groot = t + .3
duur = groot + 9.6
KF['s12v'] = dict(groot=groot)
kijk_op = lambda d: [[groot + .2 + d, dict(basis='juich')], [groot + 1.4 + d, dict(basis='armen_wijd', kijk=[0, 1], hoofd=[-14, 0, 0])], [groot + 3.2 + d, dict(basis='juich')], [groot + 4.4 + d, vouw(kijk=[0, 1], hoofd=[-14, 0, 0], verr=1)], [groot + 5.6 + d, dict(basis='juich')], [groot + 7.0 + d, dict(basis='armen_wijd', kijk=[0, 1], hoofd=[-14, 0, 0])], [groot + 8.1 + d, dict(basis='juich')]]
hops = lambda d: [(groot + q + d, 'hop', .16) for q in (.25, 3.25, 5.65, 8.15, 8.9)]
poldi = figuur('poldi', P, Y2, HG, [[0, dict(L=[.20, -.32, 1.30], R=[-.34, -.10, .95], mond=[0, .6, .3], verr=1, kijk=[1, .5], hoofd=[0, -8, 0])], [T('42', 'In', -.1), dict(basis='vertel', verr=1)], *kijk_op(0)], ids, acties=hops(0))
wastl = figuur('wastl', P, Y2, HG, [[0, los(verr=1)], [T('42', 'das', .1), dict(L=[.34, -.10, .95], R=[-.20, -.32, 1.30], mond=STIL, verr=1, hoofd=[0, 8, 0])], [T('42', 'läutet'), dict(basis='schrik', L=[.32, -.30, 1.20], R=[-.32, -.30, 1.20])], *kijk_op(.12)], ids, acties=hops(.1))
VW = [[.8, .20, .20, .14, 'rond'], [1.7, .80, .16, .15, 'dubbel'], [groot + .5, .5, .17, .42, 'tekst:PROSIT']]
for i in range(15):
    q = groot + 1.1 + i * (.62 - .013 * i)
    VW.append([round(q, 2), round(.14 + .72 * ((i * .618) % 1), 2), round(.13 + .19 * ((i * .37 + .2) % 1), 3), round(.15 + .09 * r.random(), 2), ('dubbel', 'wilg', 'rond', 'dubbel', 'wilg')[i % 5]])
VW += [[groot + 3.7, .5, .20, .26, 'hart'], [groot + 8.0, .25, .19, .24, 'dubbel'], [groot + 8.15, .75, .19, .24, 'wilg'], [groot + 8.35, .5, .16, .30, 'dubbel']]
lagen = [poldi, wastl, dict(soort='sneeuw', aantal=60), *ondertitels(ids, duur)]
scenes.append(schrijf('s12v', ids, duur, achtergrond=VELD, lagen=lagen, licht=MAAN, nacht=NACHT, vuurwerk=VW, shots=[shot(0, groot - .1, 1.45, .5, .56, 1.55), shot(groot - .08, duur, 1.0, .5, .5)]))

# ================================================================ 13. de wals
ids = ['34', '35']
t = zin(.3, '34', .1)
dans = E('34', .25)
t = zin(t, '35', 2.6)
duur = E('35') + 4.6
KF['s13'] = dict(dans=dans)
P = dict(poldi=.10, onkel=.40, resi=.62, wastl=.90)
Y1, Y2, HG = .800, .825, .40
TEL = 2.6                                                              # seconden per rondje


def rond(wie):
    f = 0 if wie == 'onkel' else math.pi
    X, D, K = [(-3, P[wie]), (dans - .2, P[wie])], [], []
    n = int((duur - dans) / (TEL / 8)) + 6
    for i in range(1, n):
        a, q = dans + i * TEL / 8, 2 * math.pi * i / 8
        X.append((a, .51 - .105 * math.cos(q + f) + .05 * math.sin(.55 * (a - dans))))
    for i in range(n * 2):
        a, q = dans + i * TEL / 16, 360 * i / 16
        z = 1 if wie == 'onkel' else -1
        K.append([a, dict(L=[.20, -.42, 1.14], R=[-.20, -.42, 1.14], mond=LACH, knip=.5 if (i // 8) % 2 else 0, kantel=4 * math.sin(math.radians(q) * 3), draai=z * 55 * math.cos(math.radians(q)), eigen_armen=1)])
    return lijn(*X), K


xo, ko = rond('onkel')
xr, kr = rond('resi')
onkel = figuur('onkel', P, Y1, HG, [[0, vouw()], [T('34', 'Komm', -.2), dict(basis='verliefd', knip=0)], *ko], ids, x=xo, uitrusting='ski', pas=.29, kijk=[(dans, duur, None)])
for _, h in onkel['houding']:
    h.update(dict(helm=0, hoedaan=1, bril=None))
    h.pop('sjaal', None)
resi = figuur('resi', P, Y1, HG, [[0, vertel()], [T('34', 'Walzer', -.1), dict(basis='verliefd', knip=0)], [T('34', 'Komm', -.1), dict(L=[.24, -.38, 1.12], R=[-.32, -.38, 1.12], mond=LACH, draai=-20)], *kr], ids, x=xr, pas=.29, kijk=[(dans, duur, None)])
klapt = lambda t0, t1, d: [[t0 + k * .43 + d, dict(L=[.05 if k % 2 else .17, -.40, 1.20], R=[-.05 if k % 2 else -.17, -.40, 1.20], mond=[0, .3, 1], vaart=1.5)] for k in range(int((t1 - t0) / .43))]
poldi = figuur('poldi', P, Y2, HG, [[0, vouw()], *klapt(dans + .3, V['35'] - .3, 0), [V['35'] - .1, dict(basis='pasop', frons=0, mond=[0, .6, .6])], *klapt(E('35', .2), duur, 0)], ids, kijk=[(dans, duur, .51)], acties=[(E('35', .2), 'lach', .8)])
wastl = figuur('wastl', P, Y2, HG, [[0, vouw()], *klapt(dans + .5, duur, .1)], ids, kijk=[(dans, duur, .51)], acties=[(E('35', .2), 'lach', .9), (dans + 1.5, 'hop', .1)])
hartjes = [ding('hartje', lijn(*((dans + d + q * .2, x + .022 * math.sin(q * 1.1 + d * 5)) for q in range(11))), lijn(*((dans + d + q * .2, .44 - .022 * q) for q in range(11))), w, dans + d, dans + d + 1.9, belicht=False, helder=True) for d, x, w in ((.5, .45, .05), (1.4, .58, .04), (2.3, .50, .055), (3.3, .42, .04), (4.3, .57, .05), (5.3, .5, .045), (6.2, .45, .05)) if dans + d < duur - 1]
VW, q = [], .7
while q < duur - .2:
    VW.append([round(q, 2), round(.12 + .76 * r.random(), 2), round(.12 + .19 * r.random(), 3), round(.14 + .08 * r.random(), 2), r.choice(['dubbel', 'rond', 'wilg', 'rond'])])
    q += r.uniform(.6, 1.0)
VW += [[dans + 1.2, .5, .19, .20, 'hart'], [E('35', 1.0), .5, .19, .22, 'hart']]
lagen = [poldi, wastl, resi, onkel, *hartjes, dict(soort='sneeuw', aantal=60), bord('Middernacht', 'heel Oostenrijk danst de wals', .15, dans + .2), *ondertitels(ids, duur)]
scenes.append(schrijf('s13', ids, duur, achtergrond=PAD, lagen=lagen, licht=MAAN, nacht=NACHT, vuurwerk=VW, shots=[shot(0, dans - .1, 1.30, .52, .55, 1.38), shot(dans - .05, V['35'] - .15, 1.0, .5, .5, 1.12), shot(V['35'] - .12, E('35', .15), 1.70, .12, .57, 1.80), shot(E('35', .17), duur, 1.12, .5, .52, 1.0)]))

# ================================================================ 14. de wens, en dan toch ...
ids = ['36', '37']
t = zin(.35, '36', .1)
t = zin(t, '37', .35)
dut = t + .55
klik = dut + 2.35
duur = klik + 1.75
KF['s14'] = dict(dut=dut, klik=klik)
P = dict(onkel=.46, wastl=.80)
Y1, Y2, HG = .800, .815, .50
SL = dict(L=[.30, -.10, .94], R=[-.30, -.10, .94], romp=[7, 0, 0], hoofd=[20, 7, 0], knip=1, mond=[.25, 0, 0])
onkel = figuur('onkel', P, Y1, HG, [[0, dict(basis='armen_wijd')], [T('36', 'Gesundheit', -.1), vertel()], [T('36', 'viel', -.1), dict(basis='armen_wijd', kijk=[0, 1])], [T('36', 'jeden', -.1), dict(basis='verliefd', knip=0)], [E('36', .1), vouw()], [V['37'] - .05, dict(basis='wijs_omhoog', L=[.30, -.42, 1.12], wL=1, tL=0, R=[-.34, -.06, .97], hoofd=[2, 0, 0], verr=1)],
                                    [T('37', 'oder', -.1), dict(L=[.14, -.36, 1.30], R=[-.14, -.36, 1.26], knip=1, hoofd=[3, 14, 0], mond=[0, .3, .5])], [T('37', 'Schreib', -.1), vertel(verr=1)], [T('37', 'Ein', -.1), dict(basis='armen_wijd')], [T('37', 'Tsch', -.35), 'zwaai'], [dut, SL], [dut + 1.1, {**SL, 'rek': 1.03}], [dut + 2.2, SL], [dut + 3.2, {**SL, 'rek': 1.03}]], ids, uitrusting='ski', kijk=[(dut, duur, None)])
for _, h in onkel['houding']:
    h.update(dict(helm=0, hoedaan=1, bril=None))
    h.pop('sjaal', None)
wastl = figuur('wastl', P, Y2, .42, [[0, los()], [klik - .9, dict(L=[.13, -.42, 1.22], R=[-.13, -.42, 1.20], mond=LACH, knip=[0, 1], kijk=[-1, .2], eigen_armen=1)], [klik + .35, vouw(mond=[0, .4, 1])]], ids, x=lijn((-3, 1.5), (dut + .7, 1.36), (klik - .6, .83), (duur + 9, .83)), pas=.29, vast=[pak('telefoonfoto', 'L', .17, [.72, .45], None, None, spiegel=True)], acties=[(klik + .3, 'lach', 1.4)], kijk=[(0, duur, 'onkel')])
VW, q = [], .5
while q < duur - .1:
    VW.append([round(q, 2), round(.12 + .76 * r.random(), 2), round(.10 + .15 * r.random(), 3), round(.14 + .08 * r.random(), 2), r.choice(['dubbel', 'rond', 'wilg', 'dubbel'])])
    q += r.uniform(.6, 1.0)
VW += [[T('36', 'viel'), .82, .24, .16, 'hart'], [T('37', 'Ein', .5), .5, .13, .20, 'hart']]
lagen = [onkel, wastl, *zzz(dut + .5, duur - .2, .57, .37), knal('KLIK!', klik, klik + .8, .80, .43, .10, 'creme', draai=8), dict(soort='sneeuw', aantal=90), bord('Gelukkig nieuwjaar!', 'van de familie Wiener', T('37', 'Ein', -.1), duur + 1, tag='@de.ski.schnitzel'), *ondertitels(ids, duur)]
scenes.append(schrijf('s14', ids, duur, achtergrond=PAD, lagen=lagen, licht=MAAN, nacht=NACHT, vuurwerk=VW, shots=[shot(0, V['37'] - .15, 1.0, .5, .5, 1.12), shot(V['37'] - .1, T('37', 'Ein', -.15), 1.50, .46, .47, 1.62), shot(T('37', 'Ein', -.12), duur, 1.0, .5, .5)]))

D_ = [json.load(open(f"{M}/{s['bestand']}"))['duur'] for s in scenes]
B_ = [0.]
OV = .4
for d in D_:
    B_.append(round(B_[-1] + d - OV, 2))
KF['begin'] = {x['bestand'][:-5]: b for x, b in zip(scenes, B_)}
KF['duur'] = {x['bestand'][:-5]: d for x, d in zip(scenes, D_)}
KF['eind'] = B_[-1] + OV
KF['V'] = V
json.dump(KF, open('/tmp/oj/kf.json', 'w'))
if os.path.exists(f'{M}/muziek.json'):
    muziek = json.load(open(f'{M}/muziek.json'))
else:
    muziek = None
json.dump(dict(scenes=scenes, overgang=OV, **(dict(muziek=muziek) if muziek else {})), open(f'{M}/film.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('zonder opname:', [n for n in Z if not heeft(n)], D_, 'samen', round(sum(D_) - OV * (len(D_) - 1), 1), B_)
