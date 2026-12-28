"""Lange film: Onkel Wiener vertelt alles over Ramsau am Dachstein: geschiedenis, liften, langlaufen en hutten. Schrijft s01..sNN.json en film.json.
Tekst: maakzinnen.py. Posters: platen.py. Feiten en bronnen: script.md. Alle tijden volgen de woorden van de opname (stem/); zonder opname geschatte tijden.

  python maakzinnen.py && python platen.py && python bouw.py && python ../../animatie-studio/plak.py film.json uit.mp4
"""
import json
import math
import os
import subprocess
import sys

import wave

import numpy as np

M = os.path.dirname(os.path.abspath(__file__))
Z = {z['id']: z for z in json.load(open(f'{M}/zinnen.json', encoding='utf-8'))}
W, V, scenes = {}, {}, []


def woorden(n):
    p = f'{M}/stem/{n}.json'
    if os.path.exists(p):
        return json.load(open(p, encoding='utf-8'))
    uit, q = [], 0.
    for w in Z[n]['de'].split():
        uit.append([q, .055 * len(w) + .08, w.strip('.,!?:')])
        q += .06 * len(w) + .13 + (.35 if w[-1] in '.!?' else 0)
    return uit


for n_ in Z:
    W[n_] = woorden(n_)


def zin(t, n, rust=0.):
    V[n] = round(t + rust, 2)
    return E(n)


def T(n, woord, d=0., k=0):
    return round([x[0] for x in W[n] if x[2].lower().startswith(woord.lower())][k] + V[n] + d, 2)


def E(n, d=0.):
    return round(V[n] + W[n][-1][0] + W[n][-1][1] + d, 2)


def stemrij(wie, ids):
    return [dict(bestand=f'stem/{n}.mp3', van=V[n], woorden=f'stem/{n}.json') for n in ids if os.path.exists(f'{M}/stem/{n}.mp3') and Z[n]['wie'] == wie]


def lijn(*K):
    return dict(lijn=[[round(t, 2), round(x, 3)] for t, x in K])


def H(rij):
    uit = [[round(t, 2), dict(basis=h) if isinstance(h, str) else dict(h)] for t, h in sorted(rij, key=lambda x: x[0])]
    uit[0][0] = 0
    return uit


def figuur(wie, x, y, hoogte, houding, ids=(), kijk=(), acties=(), pas=.42, wereld=None, vast=(), zaad=1, uitrusting=None, **k):
    """Laag onkel met doorlopende beweging. kijk = [(tijd, x in beeld of None)]."""
    B = dict(zaad=zaad, pas=pas, aandacht=[[0, None]] + [[round(t, 2), q] for t, q in kijk], acties=[[round(t, 2), n, m] for t, n, m in acties])
    if wereld:
        B['wereld'] = wereld['lijn']
    l = dict(soort='onkel', x=x, y=y, hoogte=hoogte, houding=H(houding), beweging=B, **k)
    if uitrusting or wie != 'onkel':
        l['uitrusting'] = uitrusting or wie
    if vast:
        l['vast'] = list(vast)
    s = stemrij(wie, ids)
    if s:
        l['stem'] = s
    return l


def ondertitels(ids, duur):
    begin = []
    for n in ids:
        d, nl = Z[n]['de'].split(), Z[n]['nl']
        eerst = [0] + [i + 1 for i, x in enumerate(d[:-1]) if x[-1] in '.!?']
        assert len(eerst) == len(nl), (n, len(eerst), len(nl))
        begin += [(V[n] + W[n][min(i, len(W[n]) - 1)][0] - .05, E(n, .55), x) for i, x in zip(eerst, nl)]
    begin = [b for b in begin if b[2]]
    uit = []
    for i, (a, b, x) in enumerate(begin):
        b = min(b, begin[i + 1][0]) if i + 1 < len(begin) else min(b + .4, duur)
        uit.append(dict(soort='ondertitel', tekst=x, van=round(max(0, a), 2), tot=round(b, 2), y=.80))
    return uit


def bord(kop, tekst, van, tot, tag='', **k):
    return dict(soort='bord', kop=kop, tekst=tekst, **{**dict(x=.5, y=.140, breedte=.82, touw=True), **k}, van=round(van, 2), tot=round(tot, 2), **(dict(tag=tag) if tag else {}))


def shot(van, tot=None, zoom=1., x=.5, y=.5, naar=None):
    s = dict(van=round(max(0, van), 2), zoom=zoom, x=x, y=y)
    if naar:
        s.update(naar=naar, tot=round(tot, 2))
    return s


def ding(naam, x, y, breedte, **k):
    return dict(soort='ding', naam=naam, x=x, y=y, breedte=breedte, **k)


def schrijf(naam, ids, duur, geluid=(), **spec):
    spec = dict(formaat='reel', duur=round(duur, 2), stijl='jaren50', vloeiend=True, crf=14, maat=False, **spec)
    pad, tekst = f'{M}/{naam}.json', json.dumps(spec, indent=1, ensure_ascii=False)
    if not os.path.exists(pad) or open(pad, encoding='utf-8').read() != tekst:           # ongewijzigde scènes hoeven niet opnieuw getekend
        open(pad, 'w', encoding='utf-8').write(tekst)
    s = dict(bestand=f'{naam}.json', stem=f'stem/{naam}.wav')
    x = Kg.spoor(geluid, duur)                                            # klappen en zoefjes, met de stem erbovenop
    for g in stemrij('onkel', ids):
        y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{M}/{g['bestand']}", '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
        Kg._bij(x, y, g['van'])
    x = np.tanh(x * 1.05) * .95 if len(geluid) else x
    with wave.open(f'{M}/stem/{naam}.wav', 'wb') as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(48000)
        f.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    scenes.append(s)
    DUUR[naam] = duur


DUUR = {}
# ---------------------------------------------------------------- houdingen: armen altijd gebogen
LACH, STIL, ERNST = [0, 0, 1], [0, 0, .4], [.1, 0, 0]
LOS = dict(L=[.36, -.12, .93], R=[-.36, -.12, .93])
los = lambda **k: {**LOS, 'mond': LACH, **k}
praat = lambda **k: {**dict(L=[.38, -.34, 1.10], R=[-.36, -.30, 1.02], mond=[0, .5, .3]), **k}
wijd = lambda **k: {**dict(L=[.46, -.30, 1.04], R=[-.46, -.30, 1.04], mond=LACH), **k}
toonL = lambda **k: {**dict(L=[.50, -.28, 1.04], R=[-.34, -.08, .96], mond=[0, .4, .5], hoofd=[0, 0, 12]), **k}      # open hand naar rechts in beeld
toonR = lambda **k: {**dict(R=[-.50, -.28, 1.04], L=[.34, -.08, .96], mond=[0, .4, .5], hoofd=[0, 0, -12]), **k}
hart = lambda **k: {**dict(L=[.10, -.37, 1.14], R=[-.34, -.12, .95], mond=LACH), **k}
vinger = lambda **k: {**dict(L=[.36, -.34, 1.26], wL=1, tL=-60, R=[-.34, -.08, .96], mond=[0, .5, .2]), **k}
hoofdop = dict(hoofd=[-10, 0, 0], kijk=[0, 1])
DAG = dict(licht=dict(x=.80, y=.32, straal=.95, flakker=False, kleur=[255, 214, 165], diepte=.20, sterkte=.28))
GOUD = dict(licht=dict(x=.55, y=.42, straal=.95, flakker=False, kleur=[255, 196, 120], diepte=.24, sterkte=.36))
BINNEN = dict(licht=dict(x=.30, y=.62, straal=.85, kleur=[255, 190, 110], diepte=.35, sterkte=.45))
SNEEUW = dict(soort='sneeuw', aantal=60)
decor = lambda n, d, z0=1.0, z1=1.05, x=.5, y=.5: dict(naam=n, zoom=[[0, z0], [round(d, 2), z1]], x=x, y=y)
Y, HG = .722, .385                                                      # voeten en lengte: schoenen boven de ondertitel


def op(x0, x1, t0, t1, eind=60):
    return lijn((-2, x0), (t0, x0), (t1, x1), (t1 + eind, x1))

sys.path.insert(0, os.path.join(M, '..', '..', 'animatie-studio'))
import klapgeluid as Kg  # noqa: E402
import piste as Pi  # noqa: E402
import skien as Sk  # noqa: E402
import val as Vl  # noqa: E402

STEUN = Vl.steunhoogte
SKI = dict(ski=1)
KLAAR = dict(ski=1, L=[.40, -.34, 1.02], R=[-.40, -.34, 1.02])
ZIT = dict(ski=0, L=[.42, .02, .70], R=[-.42, .02, .70], vL=[.22, -.70, .60], vR=[-.22, -.70, .60], rL=[-28, 0, 12], rR=[-28, 0, -12])


def L(*K):
    return dict(lijn=[[round(t, 3), round(float(x), 4)] for t, x in K])


class Rit:
    """Waar iemand is op de tijd dat hij de controle verliest, om de val daar precies op te laten aansluiten."""

    def __init__(self, piste, skien, duur, maat=1.):
        self.P = Pi.Piste(piste)
        self.B = Sk.Baan({k: v for k, v in skien.items() if k not in ('gezicht', 'los')}, duur, self.P, maat)

    def op(self, t):
        i = self.B._i(int(round(t * 24)))
        A, K = self.B.matrix(i), self.B.K
        y = -A[1, 3]
        return dict(x=A[0, 3], y=y, z=A[2, 3], v=K['v'][i], rz=math.degrees(K['ski'][i]), rx=math.degrees(math.atan(-self.P.schuin(y))), ry=math.degrees(K['leun'][i]),
                    vx=K['v'][i] * math.sin(K['rit'][i]), vy=K['v'][i] * math.cos(K['rit'][i]))

    def tijd(self, y):
        """Wanneer hij voorbij y komt."""
        return next(t / 24 for t in range(0, 400) if self.op(t / 24)['y'] >= y)


def camera(P, oog, doel, hoogte, **k):
    """Vaste (of met lijnen bewegende) camera: z is steeds de hoogte boven de sneeuw op die plek."""
    def pt(q):
        x, y, z = q
        if isinstance(y, dict) or isinstance(z, dict):
            tijden = sorted({t for v in (y, z) if isinstance(v, dict) for t, _ in v['lijn']})
            tijden = [tijden[0] + .1 * i for i in range(int((tijden[-1] - tijden[0]) / .1) + 2)]
            return [x, y, L(*[(t, P.hoogte(Pi.lijn(y, t)) + Pi.lijn(z, t)) for t in tijden])]
        return [x, y, round(P.hoogte(y) + z, 3)]
    return dict(oog=pt(oog), doel=pt(doel), hoogte=hoogte, tril=.7, **k)



def poster(naam, van, tot, x=.340, y=.395, breedte=.63, in_=False, uit=False):
    """Getekende poster die van boven in beeld zakt (in_) en aan het eind weer omhoog gaat (uit)."""
    K = [(van, -.35), (van + .45, y + .012), (van + .62, y)] if in_ else [(van, y)]
    K += [(tot - .35, y), (tot, -.35)] if uit else []
    return dict(soort='foto', bestand=f'platen/{naam}.png', x=x, y=L(*K) if len(K) > 1 else y, breedte=breedte, van=round(van, 2), tot=round(tot, 2))


def prent(soort, van, tot, waarde=None, bij='', **k):
    return dict(soort='prent', prent=soort, van=round(van, 2), tot=round(tot, 2), **({} if waarde is None else dict(waarde=waarde)), **(dict(bij=bij) if bij else {}), **k)


def kabelbaan(duur, ids, extra, onkel_x=0., zaad=1, J=2):
    """Onkel in de stoeltjeslift, naar skibeelden/liftclip.py (28 december 2026). extra: [[t, houding-sleutels], ...]"""
    P = dict(zaad=zaad, strook=[6., 1.3], bos=.85, liftkant=1, helling=.24, dingen=[['hooihut', 58, 'links']], stoel_weg=[[-1, J]])
    B = Pi.Piste(P)
    tt = [round(i / 8, 3) for i in range(-8, int(duur * 8) + 9)]

    def plek(t):
        y = J * 14. - 2.2 * t
        x, z = B.kabel(y, -1)
        return x, y, z
    li = lambda f: L(*[(t, f(t)) for t in tt])
    stoel = dict(uitrusting='ding', vorm=dict(toon='stoel'), x=li(lambda t: plek(t)[0]), y=li(lambda t: plek(t)[1]), z=li(lambda t: plek(t)[2] - B.hoogte(plek(t)[1])), rz=180,
                 rx=li(lambda t: 2.2 * math.sin(2 * math.pi * t / 3.1) + .8 * math.sin(2 * math.pi * t / 1.9 + 1)), vloer=False)
    dij, sch = .277 * 1.35, .345

    def been(sg, f, op):
        a, b = math.radians(op), math.radians(f)
        return [sg * .195, round(-dij * math.cos(a) - sch * math.sin(b), 4), round(.82 + dij * math.sin(a) - sch * math.cos(b), 4)], [-f * .8, 0, sg]

    def h(b, **k):
        (vL, rL), (vR, rR) = been(1, 13 + 7 * b, 2), been(-1, 11 - 5 * b, 2)
        return {**dict(ski=1, vL=vL, vR=vR, rL=rL, rR=rR, zit=1, L=[.36, -.50, 1.12], R=[-.36, -.50, 1.12], mond=[0, .1, .9], romp=[-3, 0, 0], bril=1, schacht=.6), **k}
    sinds = lambda t: next((dict(k) for a, k in reversed(extra) if a <= t + .01), {})
    H_, t, b = [[0, h(1, **sinds(0))]], .4, -1
    tijden = sorted({round(.4 + i, 2) for i in range(int(duur) + 1)} | {round(a, 2) for a, _ in extra if a > 0})
    for t in tijden:
        k = sinds(t)
        k.pop('los', None)
        H_.append([t, dict(h(math.cos(math.pi * (t - .4 + 1)), **k), **{'in': .6})])
    G = lambda x: dict(lid='stoel', punt=[x, -.505, -2.215], wijst=[0, -.95, -.3])
    vrij, van = [], None                                                      # wanneer de linkerhand van de beugel af is
    for (a, k), z in zip(extra, [*[q[0] for q in extra[1:]], duur + 2]):
        if k.get('los'):
            vrij.append((a, z))
    vast, t = [], -2
    for a, z in vrij:
        vast.append([t, round(a, 2), 'L', G(.42)])
        t = round(z, 2)
    vast.append([t, 99, 'L', G(.42)])
    onkel = dict(uitrusting='ski', met=dict(lid='stoel'), x=onkel_x, y=.22, z=-2.62 - .82 + .15, houding=H_, vloer=False, raak=[[-2, 99, 'R', G(-.42)], *vast], stem=stemrij('onkel', ids))
    cam = dict(oog=[li(lambda t: plek(t)[0] - 2.5 - .10 * t), li(lambda t: plek(t)[1] - 4.3), li(lambda t: plek(t)[2] - 1.4)],
               doel=[li(lambda t: plek(t)[0] + .05), li(lambda t: plek(t)[1]), li(lambda t: plek(t)[2] - 2.15)], hoogte=4.6)
    return dict(soort='groep', piste=P, camera=cam, leden=dict(stoel=stoel, onkel=onkel))


def rit(duur, ids, zaad=1, van=(.2, 0), snelheid=7.4, bocht=1.4, hoek=36, fase=.35, gezicht=None, afstand=6.4, hoog=2.2, hoogte=6.2, kijk=.85, kant='voor', piste=(), camera_=(), **k):
    p = {**dict(zaad=zaad, dingen=[['kanon', 27, 'links'], ['hooihut', 58, 'links'], ['kanon', 74, 'rechts']]), **dict(piste)}
    sk = dict(van=list(van), snelheid=snelheid, bocht=bocht, hoek=hoek, fase=fase, gezicht=gezicht or dict(mond=[0, .1, .9]), **k)
    return dict(soort='groep', piste=p, camera={**dict(volg='onkel', kant=kant, afstand=afstand, hoog=hoog, hoogte=hoogte, kijk=kijk), **dict(camera_)}, leden=dict(onkel=dict(uitrusting='ski', skien=sk, stem=stemrij('onkel', ids))))


ZW = dict(L=[.40, -.24, 1.00], R=[-.40, -.24, 1.00])
WUIF = dict(L=[.45, -.26, 1.42], golf=1, R=[-.40, -.24, 1.0], mond=[0, .1, .9], hoofd=[0, 5, 0])
HAND = dict(L=[.48, -.32, 1.10], R=[-.44, -.30, 1.06])
BUIK = dict(L=[.20, -.40, 1.02], R=[-.20, -.40, 1.02])
SCH = dict(L=[.46, -.30, 1.12], R=[-.46, -.30, 1.12], verr=1, frons=-1, hoofd=[-2, 8, 0])

MUTS = dict(helm=0, hoedaan=1, bril=None)                                 # langlaufen doet hij met zijn hoed op
ZAAL = dict(licht=dict(x=.5, y=.30, straal=.85, kleur=[255, 200, 120], diepte=.30, sterkte=.40, flakker=False))
AVOND = dict(nacht=dict(ramen_vanaf=.40), licht=dict(x=.45, y=.62, straal=.6, kleur=[255, 214, 150], sterkte=.22, diepte=.3, flakker=False))
VLAK = dict(helling=.03, golf=.25, kronkel=.25, lift=False, bos=.9, spoor=0, breedte=4.6)


def loper(x, y, wie='onkel', ids=(), gezicht=None, **k):
    """Langlaufer in een groep; gezicht = [[t, {...}], ...]."""
    G = gezicht or [[0, dict(mond=[0, .1, .9])]]
    if wie == 'onkel':
        G = [[a, {**MUTS, **h}] for a, h in G]
    sk = {**dict(stijl='klassiek', van=[x, y], snelheid=3.6, gezicht=G), **k}
    l = dict(uitrusting='ski' if wie == 'onkel' else wie, skien=sk)
    s = stemrij(wie, ids)
    return {**l, 'stem': s} if s else l


def loipe(camera, piste=None, stuif=None, **leden):
    l = dict(soort='groep', piste={**VLAK, **(piste or {})}, camera=camera, leden=leden)
    return {**l, 'stuif': stuif} if stuif else l


def wiener(x, y, hoogte, houding, *a, **k):
    """Onkel in zijn skipak met zijn hoed op, zonder ski's."""
    return figuur('onkel', x, y, hoogte, [[t, dict(MUTS, **(dict(basis=h) if isinstance(h, str) else h))] for t, h in houding], *a, uitrusting='ski', **k)


# ================================================================ 1. hij komt aanlopen, stopt en stelt de vraag
ids = ['01']
t = zin(.20, '01')
duur = t + .4
q = T('01', 'zwei', -.1)
schrijf('s01', ids, duur, lagen=[loipe(dict(volg='onkel', kant='voor', afstand=L((0, 7.6), (2.0, 5.8), (duur, 5.0)), hoog=2.0, hoogte=L((0, 6.2), (2.1, 5.4), (duur, 5.0)), kijk=.68),
        onkel=loper(0, 0, ids=ids, snelheid=L((0, 3.9), (1.3, 3.3), (2.1, 0)), gezicht=[[0, dict(mond=[0, .2, .9])], [2.0, dict(HAND, mond=[0, .5, .4], verr=.6)], [q, dict(L=[.24, -.44, 1.16], R=[-.36, -.24, 1.0], mond=[0, .4, .2], verr=1)], [T('01', 'alles', -.1), dict(HAND, mond=[0, .5, .4])]])),
        bord('0,2 seconde', 'wat kun je ermee winnen?', max(1.6, q), duur + 1, y=.115), *ondertitels(ids, duur)])

# ================================================================ 2. Ramsau: vier hoofdstukken
ids = ['02']
t = zin(.25, '02')
duur = t + .45
h_ = [T('02', w, -.1) for w in ('Geschichte', 'Lifte', 'Langlaufen', 'Hütten')]
on = wiener(.34, Y + .03, .41, [[0, wijd(verr=1)], [T('02', 'Und', -.1), praat()], [T('02', 'Ich', -.1), hart()], [h_[0], toonL()], [h_[1], toonL(L=[.48, -.32, 1.14])], [h_[2], toonL()], [h_[3], wijd(verr=1)]], ids, acties=[(V['02'] + .2, 'hop', .06), (T('02', 'Ramsau'), 'knik', 1), (h_[3] + .2, 'hop', .06)], zaad=2)
lijst = [bord(k, '', a, duur + 1, x=.715, y=.295 + .092 * i, breedte=.54, touw=False) for i, (k, a) in enumerate(zip(('1. Geschiedenis', '2. Liften', '3. Langlaufen', '4. Hutten'), h_))]
schrijf('s02', ids, duur, achtergrond=decor('ramsau_dorp', duur, 1.0, 1.07, .5, .5), **DAG, lagen=[SNEEUW, on, prent('beker', V['02'], h_[0], None, 'goud!', y=.40, x=.75), bord('Ramsau am Dachstein', 'Stiermarken, Oostenrijk', T('02', 'Und', -.1), duur + 1, y=.120), *lijst, *ondertitels(ids, duur)], geluid=[[V['02'] + .1, 'tring', .5]])

# ================================================================ 3. de weddenschap met Resi
ids = ['03']
t = zin(.20, '03')
duur = t + .5
re_, wer = T('03', 'gegen', -.1), T('03', 'Wer', -.1)
on = wiener(.34, Y + .04, .41, [[0, praat()], [T('03', 'laufe', -.1), hart(verr=.6)], [re_, toonL(verr=1)], [wer, praat(frons=.3)], [T('03', 'zahlt', -.1), dict(basis='knipoog')]], ids, kijk=[(re_, .75), (wer, None)], acties=[(re_ + .3, 'knik', 1)], zaad=3)
re = figuur('resi', .76, Y + .02, .37, [[0, los()], [re_, dict(L=[.24, -.36, 1.02], R=[-.24, -.36, 1.02], mond=LACH, verr=1)], [wer, los(mond=[0, 0, 1], knip=0)]], (), kijk=[(0, .3), (re_ + .5, None)], acties=[(re_ + .3, 'hop', .05), (T('03', 'zahlt'), 'lach', .8)], zaad=16)
schrijf('s03', ids, duur, achtergrond=decor('loipe', duur, 1.0, 1.05, .5, .5), **DAG, lagen=[SNEEUW, re, on, bord('Onkel tegen Resi', 'wie verliest, trakteert', re_, duur + 1, y=.125), ding('schmarrn', .55, L((wer, -.2), (wer + .4, .315), (wer + .55, .30)), .30, van=round(wer, 2)), *ondertitels(ids, duur)], geluid=[[wer + .35, 'pop', .6]])

# ================================================================ 4. negenhonderd jaar geleden
ids = ['04']
t = zin(.35, '04')
duur = t + .3
ja, no, sch, arm = T('04', 'neunhundert', -.1), T('04', 'Da', -.1), T('04', 'Und', -.1), T('04', 'Arme', -.1)
on = figuur('onkel', lijn((-2, 1.2), (-.2, 1.1), (1.3, .34), (60, .34)), Y + .02, .40, [[0, los()], [1.2, praat()], [ja, toonL(verr=1)], [no, dict(basis='schouders', mond=[0, .5, .2])], [sch, dict(BUIK, mond=[.3, .3, 0], verr=1, frons=-1)], [arm, dict(BUIK, frons=-1, hoofd=[6, 0, 8], mond=[.2, .3, 0])]], ids, acties=[(ja + .2, 'knik', 1), (sch + .3, 'schud', .8), (arm + .2, 'schud', .5)], zaad=4)
schrijf('s04', ids, duur, achtergrond=decor('bergtop', duur, 1.12, 1.18, .5, .6), **DAG, lagen=[SNEEUW, on, bord('1. Geschiedenis', 'rond het jaar 1120: „Ramsowe“', V['04'], no, y=.125), bord('Geen loipe', '', no, sch, y=.125), bord('Geen schnitzel!', '', sch, duur + 1, y=.125),
        prent('kalender', ja, no, '900', 'jaar geleden', y=.40), prent('ding', sch, duur + 1, 'schnitzel', 'bestond nog niet', y=.40), *ondertitels(ids, duur)], geluid=[[sch + .1, 'fluit_neer', .5]])

# ================================================================ 5. loden sinds 1434
ids = ['05']
t = zin(.25, '05')
duur = t + .7
al, kl, so = T('05', 'Die', -.1), T('05', 'Da', -.1), T('05', 'So', -.1)
kneed = [[round(kl + .30 * i, 2), dict(L=[.22, -.44, 1.10 - .12 * (i % 2)], R=[-.22, -.44, .98 + .12 * (i % 2)], hoofd=[8, 0, 0], kijk=[0, -.8], mond=[0, .4, .3], vaart=1.8)] for i in range(int((so - kl) / .30))]
on = figuur('onkel', .32, Y + .03, .41, [[0, praat()], [T('05', 'Loden', -.1), dict(L=[.16, -.36, 1.14], R=[-.20, -.36, 1.02], mond=[0, .4, .5], kijk=[0, -1], hoofd=[8, 0, 0])], [al, toonL(verr=1)], *kneed, [so, dict(BUIK, mond=[0, .3, .9], hoofd=[-5, 0, 0])], [E('05', .05), dict(BUIK, mond=[0, .1, 1], knip=[1, 0])]], ids, kijk=[(al, .7), (kl, None)], acties=[(so + .3, 'lach', 1.)], zaad=5)
schrijf('s05', ids, duur, achtergrond=decor('ramsau_walke', duur, 1.0, 1.06, .55, .5), **DAG, lagen=[SNEEUW, on, bord('Loden sinds 1434', 'warme stof van gekneed wol', V['05'] + .2, al, y=.125), bord('Lodenwalkerei', 'geldt als de oudste ter wereld', al, so, y=.125), bord('Dik en warm', 'net als Onkel', so, duur + 1, y=.125), *ondertitels(ids, duur)],
        shots=[shot(0, so - .05, 1., .5, .5, 1.05), shot(so, duur, 1.42, .34, .53, 1.50)], geluid=[[round(kl + .30 * i, 2), 'dof', .45, .25] for i in range(int((so - kl) / .30))])

# ================================================================ 6. in het geheim protestants (geen grapje)
ids = ['06']
t = zin(.25, '06')
duur = t + .45
fa, bi = T('06', 'Fast', -.1), T('06', 'Ihre', -.1, 1)
on = figuur('onkel', .72, Y + .03, .40, [[0, praat()], [T('06', 'eigenen', -.1), dict(basis='trots')], [fa, toonR(mond=[0, .4, .2])], [bi, hart(mond=[0, .4, .2])]], ids, kijk=[(fa, .3), (bi, None)], acties=[(T('06', 'Kopf'), 'knik', .8), (bi + .5, 'knik', .6)], zaad=6)
schrijf('s06', ids, duur, achtergrond=decor('ramsau_kerk', duur, 1.0, 1.06, .4, .5), **DAG, lagen=[SNEEUW, on, bord('De mensen van Ramsau', 'een eigen wil', V['06'] + .1, fa, y=.125), bord('Protestants in het geheim', '1599 tot 1781', fa, bi, y=.125), bord('Verstopte bijbels', 'over de bergen gedragen', bi, duur + 1, y=.125), *ondertitels(ids, duur)])

# ================================================================ 7 en 8. de bergbeklimmers (7 als oude film)
ids = ['07']
t = zin(.35, '07')
duur = t + .4
au, st_, ku = T('07', 'Acht', -.1), T('07', 'Und', -.1), T('07', 'gerade', -.1)
on = figuur('onkel', .815, Y + .03, .385, [[0, praat()], [au, toonR()], [st_, toonR(verr=1)], [ku, toonR(R=[-.48, -.32, 1.16], verr=1, **hoofdop)]], ids, kijk=[(au, .3)], acties=[(au + .2, 'knik', .8), (ku + .3, 'hop', .04)], zaad=7)
schrijf('s07', ids, duur, achtergrond=decor('winterpad_brandalm', duur, 1.0, 1.06, .5, .5), **DAG, lagen=[SNEEUW, prent('huis', au, st_, '1880', 'Austriahütte, 1638 m', x=.34, y=.40), poster('wand_0', st_, ku, in_=True), poster('wand_1', ku, duur + 1), on, bord('De bergbeklimmers', '', V['07'], st_ - .05, y=.125), *ondertitels(ids, duur)])
ids = ['08']
t = zin(.20, '08')
duur = t + .7
mi = T('08', 'Mir', -.1)
zwaai_ = [[round(mi + .1 + .42 * i, 2), dict(L=[.42, -.32, 1.06], R=[-.42, -.32, 1.06], kantel=(-5, 5)[i % 2], hoofd=[4, 0, (10, -10)[i % 2]], kijk=[round(math.cos(i * 1.57), 2), round(math.sin(i * 1.57), 2)], frons=-1, mond=[.3, .3, 0])] for i in range(int((duur - mi) / .42))]
on = figuur('onkel', .815, Y + .03, .385, [[0, toonR(verr=1, mond=[0, .8, .1], **hoofdop)], *zwaai_], ids, kijk=[(.1, .4), (mi, None)], zaad=8)
schrijf('s08', ids, duur, achtergrond=decor('ramsau_kerk', duur, 1.35, 1.42, .75, .4), **DAG, lagen=[SNEEUW, poster('wand_2', -1, duur + 1), on, *ondertitels(ids, duur)], geluid=[[mi + .2, 'fluit_neer', .45]])

# ================================================================ 9. de eerste lift
ids = ['09']
t = zin(.20, '09')
duur = t + .35
er, ve, au = T('09', 'Der', -.1), T('09', 'Und', -.1), T('09', 'Auf', -.1, 1)
on = wiener(.34, Y + .03, .41, [[0, dict(BUIK, mond=[0, .3, .6])], [er, toonL()], [ve, praat(verr=1, frons=-.4)], [au, toonL(L=[.48, -.34, 1.18], verr=1, mond=[0, .8, .2], **hoofdop)]], ids, kijk=[(er, .7), (ve, None), (au + .3, .7)], acties=[(er + .2, 'knik', 1), (au + .2, 'hop', .06)], zaad=9)
schrijf('s09', ids, duur, achtergrond=decor('ramsau_top', duur, 1.0, 1.08, .5, .4), **DAG, lagen=[SNEEUW, on, bord('2. Liften', '', V['09'], er, y=.125), prent('lift', er, ve, '1953', 'eerste lift, op de Kulm', x=.75, y=.40), bord('Kabelbaan?', 'naar 2700 meter hoogte', au, duur + 1, y=.125), *ondertitels(ids, duur)])

# ================================================================ 10. de kabelbaan zonder masten
ids = ['10']
t = zin(.20, '10')
duur = t + .5
kn, ju, ta, da = T('10', 'Sprengstoff', -.05), T('10', 'Und', -.1), T('10', 'Tausend', -.1), T('10', 'und', -.1, 1)
schrik = dict(L=[.24, -.44, 1.18], R=[-.24, -.44, 1.18], mond=[.3, .3, 0], verr=1, frons=-1)
on = wiener(.815, Y + .03, .385, [[0, toonR()], [kn, dict(schrik, knip=1)], [ju, wijd(verr=1)], [ta, toonR(R=[-.48, -.32, 1.16], **hoofdop)], [da, dict(basis='schouders', verr=1, mond=[0, .6, .2])]], ids, kijk=[(.2, .3), (kn, None), (ta, .3)], acties=[(kn + .05, 'hop', .06), (ju + .4, 'knik', 1)], zaad=10)
schrijf('s10', ids, duur, achtergrond=decor('dalstation_leeg', duur, 1.0, 1.05, .5, .6), **DAG, lagen=[SNEEUW, poster('kabel_0', V['10'] - .2, ju, in_=True), poster('kabel_1', ju, ta), poster('kabel_2', ta, da), poster('kabel_3', da, duur + 1), on, *ondertitels(ids, duur)], geluid=[[kn + .05, 'kanon', 1.1], [ju, 'tring', .5]])

# ================================================================ 11. op het balkon van de cabine: zijn hoed waait weg
ids = ['11']
t = zin(.30, '11')
duur = t + 1.0
ba, au, ho, wo = T('11', 'auf', -.1), T('11', 'Was', -.1), T('11', 'Mein', -.15), T('11', 'Wo', -.1)
BAAN = lambda q: (q + 1) / (duur + 2)                                   # 0..1; de kabel loopt in beeld van (.73, .27) naar (.563, .300)


def cabine(t):
    d = 31.7 + (41. - 31.7) * BAAN(t)                                  # afstand tot de kijker, dus hoe groot hij is
    b = .62 * 31.7 / d
    u = (1 / 31.7 - 1 / d) / (1 / 31.7 - 1 / 44.)
    return .73 + (.563 - .73) * u - .198 * b, .270 + .030 * u + .355 * b, b


TT = [-1 + (duur + 2) * i / 14 for i in range(15)]
lijn3 = lambda f: dict(lijn=[[round(t, 2), round(f(*cabine(t)), 4)] for t in TT])
cx, cy, B_ = lijn3(lambda x, y, b: x), lijn3(lambda x, y, b: y), lijn3(lambda x, y, b: b)
HOOG = lambda t: cabine(t)[2] * .345
kaal = dict(hoedaan=0)
on = figuur('onkel', lijn3(lambda x, y, b: x - .17 * b), lijn3(lambda x, y, b: y + .075 * b), lijn3(lambda x, y, b: b * .345),
            [[0, wijd(verr=1)], [ba, praat(L=[.36, -.36, 1.12], R=[-.40, -.32, 1.06])], [au, wijd(verr=1, mond=[0, .8, .4], hoofd=[-6, 0, 0])], [ho, dict(kaal, L=[.24, -.40, 1.24], R=[-.24, -.40, 1.24], mond=[.3, .5, 0], verr=1, frons=-1, vaart=2.)], [wo, dict(kaal, L=[.40, -.34, 1.06], R=[-.40, -.34, 1.06], mond=[.2, .4, 0], frons=-1, kijk=[-1, .4])], [wo + .7, dict(kaal, L=[.40, -.34, 1.06], R=[-.40, -.34, 1.06], mond=[.2, .4, 0], frons=-1, kijk=[1, .4])]], ids, kijk=[(wo, .1), (wo + .6, .95), (wo + 1.2, .1)], zaad=11, schaduw=False)
x0, y0, h0 = cabine(ho)[0] - .17 * cabine(ho)[2], cabine(ho)[1] + .075 * cabine(ho)[2] - .93 * HOOG(ho) * 1., HOOG(ho)
vl = [i / 12 for i in range(int((duur - ho) * 12) + 2)]
hoed = ding('hoed', L(*[(ho + a, x0 - .23 * a + .05 * math.sin(3.2 * a)) for a in vl]), L(*[(ho + a, y0 - .10 * math.sin(min(a, 1.4) * 1.5) + .055 * a * a) for a in vl]), round(h0 * .50, 3), draai=L(*[(ho + a, 190 * a) for a in vl]), van=round(ho, 2), tot=round(duur + 1, 2))
schrijf('s11', ids, duur, achtergrond=dict(naam='ramsau_baan', zoom=1.0), **DAG, lagen=[SNEEUW, on, ding('ramsau_cabine', cx, cy, B_, belicht=False), hoed, bord('Gletscherbahn', 'met een balkon op het dak', V['11'], ho, tag='@dachstein_gletscher', y=.125), *ondertitels(ids, duur)],
        shots=[shot(0, ho - .15, 1., .5, .5, 1.0), shot(ho - .15, wo + .55, 1.7, .42, .335, 1.75), shot(wo + .55, duur, 1., .5, .5, 1.0)], geluid=[[ho - .1, 'zoef', .9], [ho + .2, 'fluit_neer', .6]])

# ================================================================ 12. de Rittisberg
ids = ['12']
t = zin(.20, '12')
duur = t + .35
se, dr = T('12', 'Da', -.1), T('12', 'Drei', -.1)
on = figuur('onkel', .815, Y + .03, .385, [[0, praat(ski=1)], [se, toonR(ski=1, verr=1)], [dr, wijd(ski=1, verr=1)]], ids, kijk=[(se, .3), (dr, None)], acties=[(se + .4, 'knik', 1), (E('12', -.3), 'hop', .06)], zaad=12, uitrusting='ski')
schrijf('s12', ids, duur, achtergrond=decor('ramsau_rittisstadl', duur, 1.30, 1.36, .82, .45), **DAG, lagen=[SNEEUW, poster('kombi', -1, duur + 1), on, *ondertitels(ids, duur)])

# ================================================================ 13. kinderen halen hem in
ids = ['13']
t = zin(.25, '13')
duur = t + .6
le, un, je = T('13', 'Hier', -.1), T('13', 'Und', -.1, 1), T('13', 'Jedes', -.1)
kind = lambda x, y, v, f: dict(van=[x, y], snelheid=v, bocht=1.0, hoek=20, fase=f, gezicht=[[0, dict(mond=[0, .3, 1], verr=1)]], wolk=.8)
g13 = rit(duur, ids, zaad=6, van=(.1, 4), snelheid=4.6, bocht=1.9, hoek=26, fase=.1, wolk=.7, afstand=L((0, 7.6), (un, 7.4), (duur, 6.6)), hoog=2.4, hoogte=L((0, 6.0), (un, 6.0), (duur, 5.4)), kijk=.95, piste=dict(helling=.17, lift=True, bos=.9, dingen=[['bord_blauw', 22, 'links'], ['hooihut', 60, 'rechts']]),
          gezicht=[[0, dict(mond=[0, .1, .9])], [un, dict(mond=[.3, .2, 0], verr=1, frons=-1)], [je, dict(mond=[.3, .3, 0], frons=.7, hoofd=[0, 8, 0])]])
on13 = Rit(g13['piste'], g13['leden']['onkel']['skien'], duur)


def naast(x, v, f, t_, maat):
    """Kind dat op tijd t_ precies naast Onkel is."""
    weg = Rit(g13['piste'], kind(x, 0, v, f), duur, maat).op(t_)['y']
    return kind(x, round(on13.op(t_)['y'] - weg, 2), v, f)


g13['leden'].update(poldi=dict(uitrusting='poldi', skien=naast(-1.7, 7.2, .2, un + .6, .87)), wastl=dict(uitrusting='wastl', skien=naast(1.8, 7.4, .6, je + .3, .80)))
schrijf('s13', ids, duur, lagen=[g13, bord('Rittisberg', 'bijna 13 km piste, vooral makkelijk', V['13'], le, y=.125), *ondertitels(ids, duur)], geluid=[[un + .3, 'zoef', .6], [je + .1, 'zoef', .6]])

# ================================================================ 14. 220 kilometer loipe
ids = ['14']
t = zin(.20, '14')
duur = t + .4
bi, da = T('14', 'Bis', -.1), T('14', 'Das', -.1)
on = wiener(.815, Y + .03, .385, [[0, hart()], [bi, wijd(verr=1, mond=[0, .8, .3])], [da, toonR(verr=1)]], ids, kijk=[(bi, .3), (T('14', 'Wien'), None)], acties=[(bi + .3, 'knik', 1)], zaad=14)
schrijf('s14', ids, duur, achtergrond=decor('loipe', duur, 1.0, 1.05, .5, .6), **DAG, lagen=[SNEEUW, poster('ver_0', V['14'] - .1, bi, in_=True), poster('ver_1', bi, da), poster('ver_2', da, duur + 1), on, *ondertitels(ids, duur)])

# ================================================================ 15. klassiek en skating
ids = ['15a']
t = zin(.25, '15a')
duur = t + .15
kl = T('15a', 'Klassisch', -.1)
schrijf('s15', ids, duur, lagen=[loipe(dict(volg='onkel', kant='voor', afstand=6.2, hoog=1.7, hoogte=L((0, 5.8), (duur, 5.4)), kijk=.62), piste=dict(zaad=3),
        onkel=loper(0, 0, ids=ids, snelheid=3.4, gezicht=[[0, dict(mond=[0, .4, .6])], [kl, dict(mond=[0, .2, .9])]])), bord('3. Langlaufen', '', V['15a'], kl, y=.115), bord('Klassiek', 'netjes in het spoor', kl, duur + 1, y=.115), *ondertitels(ids, duur)])
ids = ['15b']
t = zin(.05, '15b')
duur = t + .9
sn = T('15b', 'nur', -.1)
schrijf('s16', ids, duur, lagen=[loipe(dict(volg='onkel', kant='voor', afstand=6.2, hoog=1.7, hoogte=L((0, 6.0), (duur, 5.2)), kijk=.62), piste=dict(zaad=5),
        onkel=loper(0, 0, ids=ids, stijl='skating', pas=1.6, snelheid=4.2, gezicht=[[0, dict(mond=[0, .3, .8])], [sn, dict(mond=[.2, .7, 0], frons=-1, knip=.4)], [E('15b', .1), dict(mond=[0, .9, 0], frons=-1, knip=.6)]])), bord('Skating', 'schaatsen op de sneeuw', V['15b'], duur + 1, y=.115), *ondertitels(ids, duur)])

# ================================================================ 16. loipes op drie hoogtes, en hij valt om
ids = ['16']
t = zin(.20, '16')
duur = t + .9
gl, im, ds, um = T('16', 'Am', -.1, 1), T('16', 'Und', -.1), T('16', 'Da', -.1), T('16', 'umfalle', -.15)
on = wiener(.815, lijn((-2, Y + .03), (um + .20, Y + .03), (um + .46, .635), (60, .635)), .385, [[0, toonR()], [gl, toonR(R=[-.48, -.32, 1.16], verr=1, **hoofdop)], [im, toonR()], [ds, praat()], [um, dict(L=[.44, -.34, 1.10], R=[-.44, -.34, 1.10], mond=[.2, .8, 0], verr=1, kantel=-12, vaart=1.5)], [um + .30, dict(L=[.44, -.34, 1.10], R=[-.44, -.34, 1.10], mond=[.2, .8, 0], verr=1, kantel=-84, vaart=2.2)]], ids, kijk=[(.2, .3), (ds, None)], acties=[(gl + .3, 'hop', .04)], zaad=17)
schrijf('s17', ids, duur, achtergrond=decor('loipe', duur, 1.10, 1.16, .5, .6), **DAG, lagen=[SNEEUW, poster('hoog_1', V['16'] - .1, gl, in_=True), poster('hoog_2', gl, im), poster('hoog_3', im, duur + 1), on, *ondertitels(ids, duur)], geluid=[[um + .1, 'fluit_neer', .4], [um + .75, 'plof', 1.2]])

# ================================================================ 17. sneeuw onder houtsnippers
ids = ['17']
t = zin(.20, '17')
duur = t + .6
im, un, sc, le = T('17', 'Im', -.1), T('17', 'Unter', -.1), T('17', 'Schnitzel', -.1), T('17', 'Leider', -.1)
on = wiener(.815, Y + .03, .385, [[0, dict(basis='geheim')], [im, toonR(verr=1)], [un, toonR()], [sc, dict(L=[.20, -.44, 1.12], R=[-.20, -.44, 1.12], basis='verliefd')], [le, dict(BUIK, frons=-1, mond=[.3, .1, 0], hoofd=[8, 0, 8], kijk=[0, -1])]], ids, kijk=[(im, .3), (sc, None)], acties=[(sc + .1, 'hop', .08), (le + .4, 'schud', .7)], zaad=18)
schrijf('s18', ids, duur, achtergrond=decor('ramsau_stadion', duur, 1.0, 1.05, .5, .6), **DAG, lagen=[SNEEUW, poster('depot_0', im, un, in_=True), poster('depot_1', un, duur + 1), on, ding('schnitzel', .34, .43, L((sc, .05), (sc + .22, .62), (sc + .34, .55), (le, .55), (le + .3, .02)), van=round(sc, 2), tot=round(le + .3, 2)), *ondertitels(ids, duur)], geluid=[[sc + .05, 'tring', .7], [le, 'fluit_neer', .5]])

# ================================================================ 18 en 19. WK 1999: de estafette
ids = ['18']
t = zin(.25, '18')
duur = t + .3
st_, oe = T('18', 'Die', -.1, 1), T('18', 'Österreich', -.1)
on = wiener(.5, Y + .04, .41, [[0, praat(verr=.6)], [st_, dict(L=[.36, -.34, 1.26], wL=1, tL=-60, R=[-.34, -.08, .96], mond=[0, .5, .2])], [oe, dict(L=[.24, -.42, 1.14], R=[-.24, -.42, 1.14], mond=[0, .6, .2], verr=1)]], ids, acties=[(st_ + .2, 'knik', 1), (oe + .5, 'hop', .05)], zaad=19)
schrijf('s19', ids, duur, achtergrond=decor('ramsau_stadion', duur, 1.0, 1.08, .5, .4), **DAG, lagen=[SNEEUW, on, bord('WK in Ramsau', '19 tot 28 februari 1999', V['18'], st_, y=.125), bord('Estafette', 'vier keer tien kilometer', st_, oe, y=.125), bord('Oostenrijk - Noorwegen', '', oe, duur + 1, y=.125), *ondertitels(ids, duur)])
FIN = 40.                                                                   # plek van de finish op de piste
vanaf = lambda t_, v, extra=0.: FIN + extra - v * t_                          # zo is hij op tijd t_ bij de finish
ids = ['19a']
t = zin(.10, '19a')
duur = t + .9
P = Pi.Piste({**VLAK, 'zaad': 8})
vast_ = camera(P, [L((0, 1.2), (duur, .7)), FIN + 9.0, 1.7], [0, FIN, 1.35], L((0, 7.9), (duur, 7.3)))
schrijf('s20', ids, duur, lagen=[loipe(vast_, piste=dict(zaad=8, dingen=[['poort_ziel', FIN, 0.]], vrij=2.),
        rood=loper(-.75, vanaf(duur - .45, 4.3, .55), 'loper_rood', stijl='dubbel', pas=.80, snelheid=4.3, lenen=6, gezicht=[[0, dict(mond=[.2, .5, 0], frons=.6)]]),
        blauw=loper(.80, vanaf(duur - .45, 4.35, .05), 'loper_blauw', stijl='dubbel', pas=.78, fase=.4, snelheid=4.35, lenen=6, gezicht=[[0, dict(mond=[.2, .5, 0], frons=.6)]])),
        bord('Na 40 kilometer', '', V['19a'], duur + 1, y=.100), *ondertitels(ids, duur)])
ids = ['19b']
t = zin(.05, '19b')
duur = t + .8
um = T('19b', 'Um', -.1)
juich = lambda k: dict(L=[.36, -.36, 1.20 + .08 * k], R=[-.36, -.36, 1.20 + .08 * k], mond=[0, .8, .6], verr=1, vaart=1.6)
on = wiener(.815, Y + .03, .385, [[0, juich(0)], *[[round(.25 * i, 2), juich(i % 2)] for i in range(1, int(um / .25))], [um, toonR(verr=1)], [E('19b', .05), dict(basis='trots')]], ids, kijk=[(um, .3), (E('19b'), None)], acties=[(.3, 'hop', .08), (.9, 'hop', .08), (um + .3, 'knik', 1)], zaad=21)
schrijf('s21', ids, duur, achtergrond=decor('ramsau_stadion', duur, 1.05, 1.10, .5, .5), **DAG, lagen=[SNEEUW, poster('finish', -1, duur + 1), on, *ondertitels(ids, duur)], geluid=[[.05, 'tring', .7], [.4, 'tring', .5]])

# ================================================================ 20. zo snel is de schnitzel op
ids = ['20']
t = zin(.15, '20')
duur = t + .9
DR = dict(L=[.36, -.42, 1.12], R=[-.36, -.24, 1.0])
so, weg = T('20', 'So', -.1), T('20', 'weg', -.05)
on = wiener(.5, Y + .05, .43, [[0, vinger(verr=1)], [so, dict(DR, mond=[0, .4, .5], kijk=[.4, -.8])], [weg - .22, dict(L=[.14, -.46, 1.36], R=[-.36, -.24, 1.0], mond=[0, 1, 0], verr=1, vaart=2.2)], [weg + .06, dict(DR, mond=[0, 0, .7], knip=1, vaart=1.6)], [weg + .55, dict(BUIK, mond=[0, .1, 1], knip=[1, 0])]], ids, acties=[(weg + .1, 'kauw', .7)], zaad=22, vast=[dict(naam='schnitzel', hand='L', breedte=.34, anker=[.5, .72], van=round(so - .05, 2), tot=round(weg + .04, 2))])
schrijf('s22', ids, duur, achtergrond=decor('ramsau_stadion', duur, 1.30, 1.36, .5, .6), **DAG, lagen=[SNEEUW, on, *ondertitels(ids, duur)], shots=[shot(0, so - .05, 1., .5, .5, 1.03), shot(so, duur, 1.40, .5, .55, 1.48)], geluid=[[weg - .10, 'zoef', .8], [weg + .06, 'pop', .8]])


# ================================================================ 21 tot 23. de hutten, en een buik die meegroeit
def eet(naam, id_, hut_, van, dik, kop, sub_, hapje, wanneer, breedte, houd2, slot=.45, zaad=1, tag='', anker=(.5, .72), fx=.69, zoom=1.32, vlam=None, extra=(), geluid=(), eerst=None):
    ids = [id_]
    t = zin(.20, id_)
    duur = t + slot
    w = wanneer()
    groei = houd2()[-1][0] + .15
    draag = dict(L=[.40, -.40, 1.10], R=[-.36, -.24, 1.0], mond=[0, .3, .8], kijk=[.3, -.8], hoofd=[6, 0, 8])
    vast = [dict(naam=hapje, hand='L', breedte=breedte, anker=list(anker), van=round(w - .05, 2), **({} if vlam is None else dict(tot=round(vlam, 2))))]
    if vlam is not None:
        k = 0
        while vlam < duur + .3:
            vast.append(dict(naam=f'{hapje}_vlam{k % 2}', hand='L', breedte=breedte, anker=[.5, .83], van=round(vlam, 2), tot=round(vlam + .125, 2)))
            vlam, k = vlam + .125, k + 1
    on = wiener(fx, Y + .05, .385, [[0, dict(L=[.36, -.30, 1.02], R=[-.50, -.28, 1.06], mond=[0, .4, .5], hoofd=[0, 0, -12])], [w, draag], *houd2()], ids, kijk=[(.2, .3), (w, None)], acties=[*(() if vlam else [(w + .6, 'kauw', 1)]), (E(id_, .05), 'lach', .5)], vast=vast, zaad=zaad,
                dik=lijn((0, van), (groei, van), (groei + .14, dik + .18), (groei + .30, dik - .06), (groei + .44, dik)))
    schrijf(naam, ids, duur, achtergrond=decor(hut_, duur, 1.0, 1.05, .5, .6), **DAG, lagen=[SNEEUW, on, *extra, *([bord(eerst[0], '', V[id_], eerst[1](), y=.125)] if eerst else []), bord(kop, sub_, eerst[1]() if eerst else V[id_], duur + 1, y=.125, tag=tag), *ondertitels(ids, duur)],
            shots=[shot(0, w - .05, 1., .5, .5, 1.04), shot(w, duur, zoom, .65, .53, zoom + .07)], geluid=geluid)


eet('s23', '21', 'ramsau_rittisstadl', 0, .30, 'Rittisstadl', 'zonneterras aan de hoge loipe', 'soep', lambda: T('21', 'Beim', .55), .30, lambda: [(T('21', 'gleich', -.1), dict(DR, mond=[0, .3, .6], knip=[1, 0]))], zaad=23, eerst=('4. Hutten', lambda: T('21', 'Beim', -.1)))
zin(.20, '22')
an_ = T('22', 'angezündet', -.05)
eet('s24', '22', 'ramsau_halseralm', .30, .65, 'Halseralm', 'varkensgebraad uit de houtoven', 'schmarrn', lambda: T('22', 'Und', -.1), .34, lambda: [(an_, dict(L=[.44, -.44, 1.06], R=[-.36, -.34, 1.10], mond=[.2, .7, 0], verr=1, frons=-1, hoofd=[-6, 0, -8], kijk=[.5, -.7])), (T('22', 'Mit', -.1), dict(DR, L=[.44, -.44, 1.06], mond=[0, .3, .9], knip=[1, 0]))], zaad=24, vlam=an_ + .05, slot=.7, geluid=[[an_ + .02, 'zoef', 1.], [an_ + .1, 'plof', .4]])
eet('s25', '23', 'ramsau_brandalm', .65, 1.0, 'Brandalm', 'Kasnocken met Steirerkas', 'planai_kasnockerl', lambda: T('23', 'gibt', -.1), .32, lambda: [(T('23', 'Den', -.1), dict(DR, mond=[.2, .2, 0], frons=-1, knip=.6, hoofd=[-8, 0, -10])), (T('23', 'Gipfel', -.1), dict(DR, mond=[0, .3, .9], knip=[1, 0]))], zaad=25, tag='@brandalm_am_dachstein')

# ================================================================ 24. tachtig plekken om te eten
ids = ['24']
t = zin(.20, '24')
duur = t + .55
ac, ich = T('24', 'Achtzig', -.1, 1), T('24', 'Ich', -.1)
on = wiener(.34, Y + .05, .41, [[0, toonL()], [ac, wijd(verr=1, mond=[0, .8, .3])], [ich, dict(BUIK, mond=[0, .4, .3])], [E('24', -.1), dict(BUIK, mond=[.2, 0, .3], kijk=[0, -1], hoofd=[8, 0, 0])]], ids, kijk=[(.2, .7), (ac, None)], acties=[(ac + .1, 'hop', .05), (ich + .5, 'knik', .8)], zaad=26, dik=1.0)
schrijf('s26', ids, duur, achtergrond=decor('ramsau_dorp', duur, 1.10, 1.16, .5, .55), **DAG, lagen=[SNEEUW, on, prent('getal', V['24'] + .3, ich, '80', 'plekken om te eten', x=.75, y=.40), prent('getal', ich, duur + 1, '3', 'vandaag gehaald', x=.75, y=.40), bord('Eten langs de loipes', '', V['24'], duur + 1, y=.125), *ondertitels(ids, duur)])

# ================================================================ 25. de start
ids = ['25']
t = zin(.25, '25')
duur = t + 1.1
jt, af_, fe, lo = T('25', 'Jetzt', -.1), T('25', 'Auf', -.1), T('25', 'fertig', -.1), T('25', 'los', .02)
P = Pi.Piste({**VLAK, 'zaad': 11})
klaar_ = dict(L=[.40, -.40, 1.06], R=[-.40, -.40, 1.06])
DIKO = dict(dik=.6)
gas = L((0, 0), (lo, 0), (lo + .8, 3.6), (duur + 1, 4.2))
schrijf('s27', ids, duur, lagen=[loipe(camera(P, [L((0, .5), (duur, 0)), 14.5, 1.7], [0, 5.2, L((0, 1.45), (af_, .95))], L((0, 7.8), (jt, 7.6), (af_ + .2, 6.5), (duur, 6.3))), piste=dict(zaad=11, dingen=[['poort_start', 4.6, 0.]], vrij=2.),
        onkel=loper(.68, 5.4, ids=ids, snelheid=gas, pas=1.1, gezicht=[[0, dict(DIKO, L=[.42, -.34, 1.06], R=[-.42, -.34, 1.06], mond=[0, .4, .5], hoofd=[0, 0, -14], kijk=[-.8, 0])], [af_, dict(DIKO, **klaar_, mond=[0, .3, .2], frons=.6)], [lo, dict(DIKO, mond=[0, .7, .4], verr=1)]]),
        resi=loper(-.68, 5.4, 'resi', snelheid=gas, pas=1.0, fase=.5, gezicht=[[0, dict(mond=[0, 0, 1])], [af_, dict(**klaar_, mond=[0, 0, .5])], [lo, dict(mond=[0, .2, .9])]])),
        bord('Onkel tegen Resi', '', V['25'], af_, y=.100), *ondertitels(ids, duur)], geluid=[[af_, 'klak', .6], [fe, 'klak', .6], [lo, 'tring', 1.]])

# ================================================================ 26. als een zwaan, en Resi is al ver weg
ids = ['26a']
t = zin(.15, '26a')
duur = t + .55
wi = T('26a', 'Wie', -.1, 1)
schrijf('s28', ids, duur, lagen=[loipe(dict(volg='onkel', kant='voor', afstand=6.0, hoog=1.7, hoogte=L((0, 6.0), (duur, 5.4)), kijk=.62), piste=dict(zaad=12),
        onkel=loper(.75, 0, ids=ids, snelheid=2.8, pas=2.0, gezicht=[[0, dict(DIKO, mond=[0, .3, .9])], [wi, dict(DIKO, mond=[0, .1, 1], knip=1)]]),
        resi=loper(-.95, -4.2, 'resi', snelheid=5.4, pas=1.0, gezicht=[[0, dict(mond=[0, 0, 1])]])), bord('Als een zwaan', '', wi, duur + 1, y=.115), *ondertitels(ids, duur)], geluid=[[1.0, 'zoef', .5]])
ids = ['26b']
t = zin(.25, '26b')
duur = t + .5
ac = T('26b', 'Ach', -.1)
schrijf('s29', ids, duur, lagen=[loipe(dict(volg='onkel', kant='achter', afstand=L((0, 4.4), (ac, 4.4), (duur, 5.0)), hoog=2.3, hoogte=L((0, 5.4), (ac, 5.4), (duur, 5.8)), kijk=1.0), piste=dict(zaad=12, dingen=[['hooihut', 46, 'links']]),
        onkel=loper(.75, 6, ids=ids, snelheid=2.8, pas=1.7, gezicht=[[0, dict(DIKO, hoofd=[0, 0, 28], mond=[0, .3, 0], verr=1)], [T('26b', 'Wo', -.1), dict(DIKO, hoofd=[0, 0, -28], mond=[0, .3, 0], verr=1)], [ac, dict(DIKO, mond=[.2, .3, 0], frons=-1)]]),
        resi=loper(-.9, 16, 'resi', snelheid=4.4, pas=1.0)), *ondertitels(ids, duur)])

# ================================================================ 27. de eindsprint
ids = ['27a']
t = zin(.10, '27a')
duur = t + .3
sn = T('27a', 'Schneller', -.1)
schrijf('s30', ids, duur, lagen=[loipe(dict(volg='onkel', kant='voor', afstand=L((0, 5.6), (duur, 4.6)), hoog=1.6, hoogte=L((0, 5.8), (duur, 4.8)), kijk=L((0, .62), (duur, .8)), tril=1.), piste=dict(zaad=13),
        onkel=loper(.75, 0, ids=ids, stijl='dubbel', pas=.80, snelheid=L((0, 3.6), (duur, 5.6)), lenen=L((0, 0), (duur, 8)), gezicht=[[0, dict(DIKO, mond=[.3, .3, 0], frons=1)], [sn, dict(DIKO, mond=[.2, .7, 0], frons=1)]], wolk=1.8)), *ondertitels(ids, duur)], geluid=[[round(.3 + .8 * i, 2), 'zoef', .35] for i in range(int(duur / .8))])
ids = ['27b']
t = zin(.10, '27b')
duur = t + .7
bu = T('27b', 'Bauch', .1)
P = Pi.Piste({**VLAK, 'zaad': 14})
schrijf('s31', ids, duur, lagen=[loipe(camera(P, [L((0, 1.0), (duur, .5)), FIN + 9.0, 1.7], [0, FIN, L((0, 1.35), (bu, 1.35), (duur, 1.0))], L((0, 7.9), (bu, 7.4), (duur, 7.0))), piste=dict(zaad=14, dingen=[['poort_ziel', FIN, 0.]], vrij=2.),
        onkel=loper(.75, vanaf(bu, 4.6, -.10), ids=ids, stijl='dubbel', pas=.76, snelheid=L((0, 4.6), (bu + .1, 4.6), (bu + 1.0, 1.0), (duur + 1, .5)), lenen=8, gezicht=[[0, dict(DIKO, mond=[.2, .6, 0], frons=1)], [T('27b', 'Der', -.1), dict(DIKO, mond=[0, .8, .5], verr=1)]], wolk=1.6),
        resi=loper(-.75, vanaf(bu, 4.25, .20), 'resi', stijl='dubbel', pas=.84, fase=.3, snelheid=L((0, 4.25), (bu + .1, 4.25), (bu + 1.0, 1.0), (duur + 1, .5)), gezicht=[[0, dict(mond=[0, .1, .9])]])), *ondertitels(ids, duur)], geluid=[[bu, 'tring', .9]])

# ================================================================ 28. de finishfoto
ids = ['28']
t = zin(.15, '28')
duur = t + .8
wb, es, vl_, um = T('28', 'Wie', -.1), T('28', 'Es', -.1), T('28', 'Verloren', -.1), T('28', 'Um', -.1)
on = wiener(.815, Y + .04, .385, [[0, juich(0)], [.25, juich(1)], [.5, juich(0)], [.75, juich(1)], [wb, praat(frons=.6, hoofd=[0, 0, -10])], [es, toonR(frons=.6)], [T('28', 'Bauch', -.1), dict(BUIK, verr=1, mond=[0, .5, 0], kijk=[0, -1], hoofd=[8, 0, 0])], [vl_, dict(BUIK, frons=-1, mond=[.4, 0, 0], hoofd=[10, 0, 6], knip=.4)], [um, dict(SCH, mond=[.2, .4, 0])]], ids, kijk=[(wb, .3), (vl_, None)], acties=[(.35, 'hop', .08), (.9, 'hop', .08), (vl_ + .2, 'schud', .8)], zaad=32, dik=1.0)
schrijf('s32', ids, duur, achtergrond=decor('ramsau_stadion', duur, 1.05, 1.10, .5, .5), **DAG, lagen=[SNEEUW, poster('finish_onkel', wb, duur + 1, in_=True), on, *ondertitels(ids, duur)], geluid=[[.05, 'tring', .6], [vl_, 'fluit_neer', .6]])

# ================================================================ 29. drie keer Kaiserschmarrn
ids = ['29']
t = zin(.25, '29')
duur = t + .8
za, ei, zw = T('29', 'Ich', -.1), T('29', 'Einen', -.1), T('29', 'Und', -.1)
on = wiener(.64, Y + .05, .41, [[0, dict(basis='schouders', mond=[.2, .2, .1])], [za, hart(mond=[0, .4, .2])], [ei, toonR()], [zw, dict(L=[.40, -.42, 1.08], R=[-.40, -.42, 1.08], mond=[0, .5, .9], verr=1)], [E('29', .05), dict(L=[.40, -.42, 1.08], R=[-.40, -.42, 1.08], mond=[0, .2, 1], knip=[1, 0])]], ids, kijk=[(ei, .25), (zw, None)], acties=[(za + .2, 'knik', .8), (E('29', .05), 'lach', .7)], zaad=33, dik=1.0,
            vast=[dict(naam='schmarrn', hand=h, breedte=.27, anker=[.5, .72], van=round(zw - .05, 2)) for h in 'LR'])
re = figuur('resi', .22, Y + .01, .37, [[0, los()], [ei, dict(L=[.10, -.44, 1.08], R=[-.30, -.24, 1.0], mond=LACH, verr=1)], [zw, dict(L=[.10, -.44, 1.08], R=[-.30, -.24, 1.0], mond=[0, .1, 1])]], (), kijk=[(0, .7), (zw + .3, .7)], acties=[(ei + .2, 'hop', .05), (E('29'), 'lach', .8)], zaad=34, vast=[dict(naam='schmarrn', hand='L', breedte=.25, anker=[.5, .72], van=round(ei - .05, 2))])
schrijf('s33', ids, duur, achtergrond=decor('berghut_kachel', duur, 1.0, 1.05, .5, .5), **ZAAL, lagen=[re, on, bord('Onkel trakteert', '', za, duur + 1, y=.125), *ondertitels(ids, duur)], geluid=[[ei, 'pop', .6], [zw, 'pop', .6], [zw + .15, 'pop', .6]])

# ================================================================ 30. samenvatting
ids = ['30']
t = zin(.20, '30')
duur = t + .4
a_, b_, c_ = T('30', 'neunhundert', -.1), T('30', 'zweihundert', -.1), T('30', 'achtzig', -.1)
on = wiener(.34, Y + .04, .41, [[0, wijd()], [a_, toonL()], [b_, toonL(L=[.48, -.32, 1.14])], [c_, dict(BUIK, mond=[0, .4, .9])]], ids, acties=[(a_ + .1, 'knik', .8), (b_ + .1, 'knik', .8), (c_ + .4, 'lach', .8)], zaad=35)
schrijf('s34', ids, duur, achtergrond=decor('ramsau_dorp', duur, 1.0, 1.06, .5, .5), **DAG, lagen=[SNEEUW, on, bord('Ramsau am Dachstein', '', V['30'], duur + 1, y=.120), prent('getal', a_, b_, '900', 'jaar geschiedenis', x=.75, y=.40), prent('getal', b_, c_, '220', 'kilometer loipe', x=.75, y=.40), prent('getal', c_, duur + 1, '80x', 'lunch', x=.75, y=.40), *ondertitels(ids, duur)])

# ================================================================ 31. avond: klassiek, skating of de hut?
ids = ['31']
t = zin(.30, '31')
duur = t + 1.9
kl, od, sb, pf = T('31', 'Klassisch', -.1), T('31', 'oder', -.1), T('31', 'Schreib', -.1), T('31', 'Pfiat', -.1)
on = wiener(.70, Y + .05, .40, [[0, praat()], [kl, praat(R=[-.44, -.32, 1.16])], [od, dict(L=[.40, -.38, 1.14], R=[-.34, -.12, .95], mond=[0, .3, .9], hoofd=[2, 0, 8])], [sb, dict(L=[.40, -.38, 1.10], R=[-.44, -.30, 1.06], mond=[0, .6, .4])], [pf, 'zwaai']], ids, acties=[(od + .3, 'lach', .7), (E('31', .1), 'knik', .8)], zaad=36, vast=[dict(naam='schmarrn', hand='L', breedte=.30, anker=[.5, .72], van=round(od - .05, 2), tot=round(pf, 2))])
schrijf('s35', ids, duur, achtergrond=decor('ramsau_brandalm', duur, 1.0, 1.06, .5, .6), **AVOND, lagen=[on, dict(soort='sneeuw', aantal=130), bord('Klassiek, skating of de hut?', 'Schrijf het in de reacties', kl, pf, y=.130), bord('Tschüss!', '@de.ski.schnitzel', pf + .05, duur + 1, y=.130, breedte=.70), *ondertitels(ids, duur)])

# ================================================================ film
OV, t, BG = .20, 0., {}
for s in scenes:
    BG[s['bestand'][:-5]] = round(t, 2)
    t += DUUR[s['bestand'][:-5]] - OV
eind = round(t + OV, 2)
lied = lambda naam, a, b, v=.17, uit=1.6: dict(bestand=f'../../muziek/{naam}.mp3', volume=v, van=round(a, 2), tot=round(b, 2), invloeien=.3 if a < 1 else 1.2, uitvloeien=uit)
muziek = [lied('die-berge-leuchten', 0, BG['s04'] + 1), lied('stubenlichtlied', BG['s04'], BG['s09'] + 1, .22), lied('onkel-wiener-hollare', BG['s09'], BG['s20'] + 1), lied('schni-schna-schnitzel', BG['s20'], BG['s23'] + 1), lied('kimm-eina-in-dhuettn', BG['s23'], BG['s27'] + 1),
          lied('onkel-wiener-hollare', BG['s27'], BG['s33'] + 1), lied('oesterreich-ausm-bilderbuch', BG['s33'], eind, .18, 2.4)]
json.dump(dict(scenes=scenes, overgang=OV, muziek=muziek), open(f'{M}/film.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(scenes), 'scènes', eind, 's', {k: (v, round(DUUR[k], 1)) for k, v in BG.items()})
