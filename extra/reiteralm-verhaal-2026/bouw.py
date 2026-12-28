"""Lange film: Onkel Wiener vertelt alles over de Reiteralm: geschiedenis, liften, pistes en hutten. Schrijft s01..sNN.json en film.json.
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

# ================================================================ 1. hij skiet het beeld in, remt en groet
ids = ['01']
t = zin(.20, '01')
duur = t + .35
q = T('01', 'Kennst', -.1)
schrijf('s01', ids, duur, lagen=[rit(duur, ids, van=(.2, 0), snelheid=7.0, fase=.35, stop=1.15, stopkant='R', wolk=1.3, afstand=L((0, 7.4), (1.8, 5.6), (duur, 5.0)), hoogte=L((0, 6.4), (1.9, 5.0), (duur, 4.7)), kijk=1.0,
        gezicht=[[0, dict(mond=[0, .2, .9])], [2.0, dict(HAND, mond=[0, .5, .4], verr=.6)], [T('01', 'zwei', -.1), dict(ZW, mond=[0, .5, .3], verr=1)], [T('01', 'Geld', -.2), dict(BUIK, mond=[0, .4, .5])]]),
        bord('De berg van 92 mensen', '', max(1.6, q), duur + 1, y=.105), *ondertitels(ids, duur)])

# ================================================================ 2. de Reiteralm: vier hoofdstukken
ids = ['02']
t = zin(.30, '02')
duur = t + .45
h_ = [T('02', w, -.1) for w in ('Geschichte', 'Lifte', 'Pisten', 'Hütten')]
on = figuur('onkel', .34, Y + .03, .41, [[0, wijd(verr=1, ski=1)], [T('02', 'Heute', -.1), praat(ski=1)], [h_[0], toonL(ski=1)], [h_[1], toonL(ski=1, L=[.48, -.32, 1.14])], [h_[2], toonL(ski=1)], [h_[3], wijd(ski=1, verr=1)]], ids, acties=[(T('02', 'Reiteralm'), 'knik', 1), (h_[3] + .2, 'hop', .06)], zaad=2, uitrusting='ski')
lijst = [bord(k, '', a, duur + 1, x=.735, y=.300 + .085 * i, breedte=.42, touw=False) for i, (k, a) in enumerate(zip(('1. Geschiedenis', '2. Liften', '3. Pistes', '4. Hutten'), h_))]
schrijf('s02', ids, duur, achtergrond=decor('bergtop', duur, 1.0, 1.07, .5, .5), **DAG, lagen=[SNEEUW, on, bord('De Reiteralm', 'bij Schladming, Oostenrijk', V['02'], duur + 1, tag='@reiteralm', y=.120), *lijst, *ondertitels(ids, duur)])

# ================================================================ 3. de belofte: 80 procent
ids = ['03']
t = zin(.25, '03')
duur = t + .6
p80, bang, hon = T('03', 'Achtzig', -.1), T('03', 'Ich', -.1, 1), T('03', 'Nur', -.1)
on = figuur('onkel', .30, Y + .03, .41, [[0, praat(ski=1)], [p80, toonL(ski=1, verr=1, mond=[0, .8, .2])], [bang, dict(basis='trots', ski=1)], [hon, dict(BUIK, ski=1, mond=[.2, .2, .5], kijk=[0, -1], hoofd=[8, 0, 0])]], ids, acties=[(p80 + .1, 'knik', 1), (bang + .3, 'schud', .8), (hon + .35, 'knik', .7)], zaad=3, uitrusting='ski')
schrijf('s03', ids, duur, achtergrond=decor('reiter_finale', duur, 1.35, 1.42, .78, .36), **DAG, lagen=[SNEEUW, on, prent('helling', p80, duur + 1, 80, 'de steilste piste', x=.765, y=.40), *ondertitels(ids, duur)],
        shots=[shot(0, bang - .05, 1., .5, .5, 1.05), shot(bang, duur, 1.45, .36, .53, 1.52)])

# ================================================================ 4. 1928 (in zwart-wit)
ids = ['04']
t = zin(.45, '04')
duur = t + .4
j, hut_, r_ = T('04', 'neunzehn', -.1), T('04', 'steht', -.1), T('04', 'und', -.1)
on = figuur('onkel', lijn((-2, 1.2), (-.2, 1.1), (1.3, .74), (60, .74)), Y + .02, .38, [[0, los()], [1.2, praat()], [j, dict(basis='vertel', verr=1)], [hut_, toonR(**hoofdop)], [r_, wijd(verr=1, mond=[0, .7, .4])]], ids, kijk=[(hut_, .3), (r_, None)], acties=[(r_ + .2, 'hop', .06)], zaad=4)
schrijf('s04', ids, duur, achtergrond=decor('skihut_buiten_leeg', duur, 1.0, 1.06, .5, .5), **DAG, lagen=[SNEEUW, on, bord('1928', 'de eerste skihut op de Reiteralm', j, duur + 1, y=.120), *ondertitels(ids, duur)])

# ================================================================ 5. te voet naar boven
ids = ['05']
t = zin(.25, '05')
duur = t + .5
moe, win = T('05', 'Danach', -.1), T('05', 'Und', -.1)
on = figuur('onkel', lijn((-2, -.12), (0, .12), (moe - .1, .56), (60, .56)), lijn((-2, .80), (0, .79), (moe - .1, .745), (60, .745)), .37,
            [[0, los(eigen_armen=0, mond=[0, .2, .7])], [T('05', 'zuerst', -.1), dict(romp=[14, 0, 0], frons=.4, mond=[0, .4, .2])], [moe, dict(L=[.36, -.38, 1.0], R=[-.36, -.38, 1.0], romp=[20, 0, 0], hoofd=[10, 6, 0], knip=.5, mond=[.2, .5, 0])], [win, dict(basis='schouders', mond=[0, .6, .2])]],
            ids, acties=[(moe + .4, 'schud', .5), (win + .4, 'knik', .9)], pas=.38, zaad=5)
schrijf('s05', ids, duur, achtergrond=decor('bergtop', duur, 1.12, 1.18, .5, .6), **DAG, lagen=[SNEEUW, on, bord('Nog geen lift', 'eerst lopen, dan racen', V['05'] + .1, moe, y=.130), prent('ski', moe, duur + 1, '1928', 'je eigen lift', x=.78, y=.33), *ondertitels(ids, duur)],
        shots=[shot(0, moe - .05, 1., .5, .5, 1.03), shot(moe, duur, 1.35, .60, .53, 1.42)])

# ================================================================ 6. 1971: de oprichting
ids = ['06']
t = zin(.35, '06')
duur = t + .35
ho, tw = T('06', 'In', -.1), T('06', 'zweiund', -.1)
ZAAL = dict(licht=dict(x=.5, y=.30, straal=.85, kleur=[255, 200, 120], diepte=.30, sterkte=.40, flakker=False))
on = figuur('onkel', .5, Y + .03, .40, [[0, praat()], [ho, toonL()], [tw, wijd(verr=1)]], ids, acties=[(tw + .2, 'knik', 1)], zaad=6)
re = figuur('resi', .17, Y - .035, .34, [[0, los()], [tw, dict(basis='verliefd', knip=0)]], (), kijk=[(0, .5)], acties=[(tw + .3, 'klap', .8), (tw + 1.2, 'klap', .8)], zaad=16)
wa = figuur('wastl', .83, Y - .035, .32, [[0, los()], [tw, los(verr=1)]], (), kijk=[(0, .5)], acties=[(ho + .6, 'knik', .8), (tw + .4, 'hop', .05)], zaad=17)
schrijf('s06', ids, duur, achtergrond=decor('berghut_bar', duur, 1.0, 1.06, .5, .45), **ZAAL, lagen=[re, wa, on, bord('21 maart 1971', 'Hotel Pichlmayrgut, Pichl', V['06'] + .2, tw, y=.130), bord('92 aandeelhouders', 'samen één liftmaatschappij', tw + .1, duur + 1, y=.130), *ondertitels(ids, duur)])

# ================================================================ 7. 4,5 miljoen schilling
ids = ['07']
t = zin(.25, '07')
duur = t + .45
kr = T('07', 'Manche', -.1)
on = figuur('onkel', .34, Y + .03, .41, [[0, wijd(verr=1, mond=[0, .8, .3])], [T('07', 'Schilling', -.1), toonL()], [kr, dict(basis='geheim')], [T('07', 'Kredit', -.1), dict(basis='schouders', mond=[0, .5, .2])]], ids, acties=[(V['07'] + .4, 'knik', 1), (T('07', 'Kredit') + .2, 'knik', .8)], zaad=7)
schrijf('s07', ids, duur, achtergrond=decor('berghut_bar', duur, 1.12, 1.18, .42, .45), **ZAAL, lagen=[on, prent('getal', V['07'] + .3, kr, '4,5 miljoen', 'schilling', y=.40), prent('mensen', kr, duur + 1, '92', 'sommigen met een lening', y=.40), *ondertitels(ids, duur)])

# ================================================================ 8. de eerste stoeltjeslift
ids = ['08']
t = zin(.30, '08')
duur = t + .7
zw, ei, ja = T('08', 'Zwei', -.1), T('08', 'Einer', -.1), T('08', 'und', -.1, 1) if len([x for x in W['08'] if x[2].lower() == 'und']) > 1 else T('08', 'einer', -.1, 1)
g8 = kabelbaan(duur, ids, [[0, dict(hoofd=[0, 0, 10], kijk=[.6, .1])], [T('08', 'fährt', -.1), dict(hoofd=[-4, 0, -6], verr=1)], [zw, dict(los=1, L=[.40, -.34, 1.22], hoofd=[0, 4, 0])], [ei, dict(los=1, L=[.12, -.38, 1.14], hoofd=[2, 0, 0])], [ja, dict(los=1, L=[.24, -.38, 1.02], hoofd=[8, 4, 0], kijk=[0, -.8])], [E('08', .1), dict(knip=[1, 0], hoofd=[0, 6, 0])]])
schrijf('s08', ids, duur, lagen=[g8, bord('21 december 1971', 'de eerste stoeltjeslift draait', V['08'] + .2, zw, y=.125), bord('Reiteralm I', 'twee plaatsen', zw + .1, duur + 1, y=.125), *ondertitels(ids, duur)])

# ================================================================ 9. 1980 en 2006
ids = ['09']
t = zin(.25, '09')
duur = t + .3
g80, w06 = T('09', 'Neunzehn', -.1), T('09', 'Und', -.1)
gon = ding('gondel', lijn((g80 - .3, 1.25), (w06, .60), (duur + 1, .28)), lijn((g80 - .3, .24), (w06, .335), (duur + 1, .39)), .34, van=round(g80 - .3, 2), tot=round(w06, 2), belicht=False)
on = figuur('onkel', .32, Y + .03, .40, [[0, praat(ski=1)], [g80, toonL(ski=1, **hoofdop)], [w06, wijd(ski=1, verr=1, mond=[0, .8, .4])]], ids, kijk=[(g80, .8), (w06, None)], acties=[(w06 + .3, 'hop', .07)], zaad=9, uitrusting='ski')
schrijf('s09', ids, duur, achtergrond=decor('dalstation_leeg', duur, 1.0, 1.06, .5, .5), **DAG, lagen=[SNEEUW, gon, on, bord('1980', 'de eerste gondel, vanuit Gleiming', g80, w06, y=.125), bord('December 2006', 'de wereldbeker komt!', w06 + .1, duur + 1, y=.125), prent('beker', w06 + .2, duur + 1, '2006', 'wereldbeker skiën', y=.42), *ondertitels(ids, duur)])

# ================================================================ 10. drie wereldbekerwedstrijden
ids = ['10']
t = zin(.25, '10')
duur = t + .55
ab, dr, zm = T('10', 'Aber', -.1), T('10', 'Drei', -.1), T('10', 'und', -.1)
on = figuur('onkel', .36, Y + .04, .41, [[0, dict(basis='schouders', ski=1, mond=[0, .5, .2])], [ab, toonL(ski=1, verr=1)], [dr, praat(ski=1, L=[.40, -.34, 1.24])], [zm, wijd(ski=1, verr=1, mond=[0, .8, .5])]], ids, acties=[(ab + .2, 'knik', 1), (zm + .3, 'hop', .08), (zm + 1.2, 'hop', .06)], zaad=10, uitrusting='ski')
schrijf('s10', ids, duur, achtergrond=decor('reiter_piste1', duur, 1.0, 1.07, .5, .55), **DAG, lagen=[SNEEUW, on, bord('Sneeuw genoeg!', 'de wereldbeker rijdt hier', ab, dr, y=.125), bord('3 wedstrijden in 1 week', '10, 15 en 16 december 2006', dr + .1, zm, y=.125), bord('Winst voor Oostenrijk', 'Marlies Schild en Renate Götschl', zm + .1, duur + 1, y=.125), *ondertitels(ids, duur)])

# ================================================================ 11. vier bergen
ids = ['11']
t = zin(.25, '11')
duur = t + .5
B4 = [T('11', w, -.15, k) for w, k in (('Reiteralm', 1), ('Hochwurzen', 0), ('Planai', 0), ('Hauser', 0))]
on = figuur('onkel', .5, Y + .035, .30, [[0, praat(ski=1)], [T('11', 'Heute', -.1, 1), wijd(ski=1)], [B4[0], toonR(ski=1, **hoofdop)], [B4[2], toonL(ski=1, **hoofdop)], [E('11', .05), wijd(ski=1, verr=1)]], ids, kijk=[(B4[0], .2), (B4[1], .4), (B4[2], .65), (B4[3], .85), (E('11', .1), None)], zaad=11, uitrusting='ski')
van_ = V['11'] + .1
K = [van_, *B4[1:], duur + 1]
schrijf('s11', ids, duur, achtergrond=decor('bergtop', duur, 1.0, 1.05, .5, .55), **DAG, lagen=[SNEEUW, *[poster(f'bergen_{i + 1}', a, b, .5, .275, .90, in_=i == 0) for i, (a, b) in enumerate(zip(K, K[1:]))], on, *ondertitels(ids, duur)])

# ================================================================ 12. Silver Jet
ids = ['12a']
t = zin(.35, '12a')
duur = t + .25
sj = T('12a', 'Von', -.15)
on = figuur('onkel', .815, Y + .03, .385, [[0, wijd(ski=1, verr=1)], [sj, toonR(ski=1)], [T('12a', 'hinauf', -.1), toonR(ski=1, R=[-.50, -.28, 1.16], **hoofdop)], [T('12a', 'fünf', -.1), praat(ski=1)]], ids, kijk=[(sj, .3), (T('12a', 'ungefähr'), None)], acties=[(T('12a', 'fünf'), 'knik', 1)], zaad=12, uitrusting='ski')
schrijf('s12', ids, duur, achtergrond=decor('reiter_muehlstodl', duur, 1.0, 1.04, .5, .6), **DAG, lagen=[SNEEUW, poster('liften_0', .05, duur + 1, in_=True), on, *ondertitels(ids, duur)])

ids = ['12b']
t = zin(.25, '12b')
duur = t + .5
od = T('12b', 'Oder', -.1)


def cabine(duur, y=.875):
    f = lambda t_: y + .015 - .03 * t_ / duur + .004 * math.sin(2.1 * t_)
    return lijn(*[(i / 4, f(i / 4)) for i in range(int(duur * 4) + 3)]), lijn(*[(i / 4, f(i / 4) - .305) for i in range(int(duur * 4) + 3)])


yo_, yc_ = cabine(duur)
on = figuur('onkel', .5, yo_, .42, [[0, wijd(ski=0, verr=1)], [od, dict(basis='trots')], [T('12b', 'Jause', -.15), dict(basis='verliefd', knip=.2)]], ids, acties=[(od + .3, 'knik', 1)], zaad=13, uitrusting='ski', schaduw=False)
schrijf('s13', ids, duur, achtergrond=dict(naam='bergtop', zoom=1.35, x=[[0, .40], [duur, .58]], y=[[0, .58], [duur, .42]]), **DAG, lagen=[on, ding('reiter_silverjet', .5, yc_, .80, belicht=False), bord('Silver Jet', 'acht mensen per gondel', V['12b'], duur + 1, y=.125), *ondertitels(ids, duur)])

# ================================================================ 13. Preunegg Jet
ids = ['13a']
t = zin(.25, '13a')
duur = t + .25
z7 = T('13a', 'Sieben', -.1)
on = figuur('onkel', .815, Y + .03, .385, [[0, toonR(ski=1)], [z7, praat(ski=1, verr=1)], [T('13a', 'höher', -.1), toonR(ski=1, R=[-.50, -.28, 1.16], **hoofdop)]], ids, kijk=[(.2, .4), (z7, None)], acties=[(z7 + .2, 'knik', 1)], zaad=14, uitrusting='ski')
schrijf('s14', ids, duur, achtergrond=decor('reiter_bankwirt', duur, 1.0, 1.04, .5, .6), **DAG, lagen=[SNEEUW, poster('liften_1', -1, duur + 1), on, *ondertitels(ids, duur)])

ids = ['13b']
t = zin(.25, '13b')
duur = t + .9
po = T('13b', 'Mein', -.1)
yo_, yc_ = cabine(duur)
on = figuur('onkel', .5, yo_, .42, [[0, praat(verr=1, mond=[0, .7, .3])], [po, dict(basis='verliefd', knip=1, romp=[0, 5, 0])], [E('13b', .05), dict(basis='knipoog')]], ids, acties=[(po + .2, 'hop', .05), (E('13b', .1), 'lach', .8)], zaad=15, uitrusting='ski', schaduw=False)
schrijf('s15', ids, duur, achtergrond=dict(naam='bergtop', zoom=1.5, x=[[0, .62], [duur, .42]], y=[[0, .56], [duur, .42]]), **DAG, lagen=[SNEEUW, on, ding('reiter_silverjet', .5, yc_, .80, belicht=False), bord('Preunegg Jet', 'met stoelverwarming', V['13b'], duur + 1, y=.125), *ondertitels(ids, duur)])

# ================================================================ 14. de stoeltjesliften
ids = ['14']
t = zin(.25, '14')
duur = t + .3
ga = T('14', 'und', -.12, 1)
on = figuur('onkel', .815, Y + .03, .385, [[0, toonR(ski=1)], [T('14', 'Schober', -.1), toonR(ski=1, verr=1)], [T('14', 'zweitausend', -.1), praat(ski=1)], [ga, toonR(ski=1, R=[-.50, -.28, 1.18], verr=1, **hoofdop)]], ids, kijk=[(.2, .4), (T('14', 'zweitausend'), None), (ga, .3)], acties=[(ga + .5, 'hop', .05)], zaad=18, uitrusting='ski')
schrijf('s16', ids, duur, achtergrond=decor('reiter_steireralm', duur, 1.0, 1.04, .5, .6), **DAG, lagen=[SNEEUW, poster('liften_23', -1, ga), poster('liften_4', ga, duur + 1), on, *ondertitels(ids, duur)])

# ================================================================ 15. Steirerherz
ids = ['15']
t = zin(.25, '15')
duur = t + .6
da, wa_ = T('15', 'Da', -.1), T('15', 'Da', -.1, 3)
on = figuur('onkel', .77, Y + .05, .385, [[0, wijd(ski=1, verr=1, mond=[0, .8, .3])], [da, toonR(ski=1)], [T('15', 'Dachstein', -.1), toonR(ski=1, verr=1, **hoofdop)], [wa_, dict(basis='verliefd', ski=1)]], ids, kijk=[(da, .3), (wa_, None)], acties=[(V['15'] + .4, 'hop', .06), (E('15', -.2), 'lach', .6)], zaad=19, uitrusting='ski')
schrijf('s17', ids, duur, achtergrond=dict(naam='reiter_herz', zoom=[[0, 1.14], [2.2, 1.0], [duur, 1.05]], x=.5, y=.5), **DAG, lagen=[SNEEUW, on, bord('Gasselhöhe', '1860 meter hoog', V['15'], da, y=.125), bord('Steirerherz', 'recht voor de Dachstein', da + .1, duur + 1, y=.125), *ondertitels(ids, duur)],
        shots=[shot(0, wa_ - .05, 1., .5, .5, 1.04), shot(wa_, duur, 1.35, .64, .52, 1.45)])

# ================================================================ 16. 32 kilometer piste
ids = ['16']
t = zin(.25, '16')
duur = t + .5
k0, k1, k2, k3 = T('16', 'Zwei', -.1), T('16', 'Elf', -.15), T('16', 'achtzehn', -.15), T('16', 'und', -.15, 1)
on = figuur('onkel', .815, Y + .03, .385, [[0, wijd(ski=1, verr=1)], [k0, praat(ski=1, verr=1)], [k1, toonR(ski=1)], [k3, toonR(ski=1, frons=.6, mond=[0, .5, .1])], [E('16', .05), dict(SCH, ski=1, mond=[.3, 0, .2])]], ids, kijk=[(k1, .25), (k2, .35), (k3, .5), (E('16'), None)], acties=[(k0 + .2, 'knik', 1)], zaad=20, uitrusting='ski')
schrijf('s18', ids, duur, achtergrond=decor('reiter_mulde', duur, 1.0, 1.04, .5, .6), **DAG, lagen=[SNEEUW, poster('km_0', k0 - .5, k1, in_=True), poster('km_1', k1, k2), poster('km_2', k2, k3), poster('km_3', k3, duur + 1), on, *ondertitels(ids, duur)])

# ================================================================ 17. de Weltcupstrecke
ids = ['17']
t = zin(.35, '17')
duur = t + .5
ma, tr, ma2 = T('17', 'Hier', -.1), T('17', 'Ich', -.1), T('17', 'Man', -.1)
schrijf('s19', ids, duur, lagen=[rit(duur, ids, zaad=5, van=(.1, 4), snelheid=8.6, bocht=1.3, fase=.1, stop=round(tr - 1.0, 2), stopkant='L', wolk=1.4, afstand=L((0, 8.2), (tr - 1, 6.2), (tr + .5, 5.2), (duur, 4.8)), hoog=2.5, hoogte=L((0, 6.8), (tr - 1, 6.2), (tr + .6, 4.9), (duur, 4.6)), kijk=.95, piste=dict(helling=.28, lift=False, bos=.9),
        gezicht=[[0, dict(mond=[0, .1, .9])], [tr, dict(BUIK, mond=[0, .4, .4], hoofd=[-6, 0, 0], knip=.4)], [ma2, dict(SCH, mond=[0, .4, .3])], [E('17', .05), dict(ZW, mond=[0, .1, .9], knip=[1, 0], hoofd=[0, 6, 0])]]),
        bord('Piste 1', 'de Weltcupstrecke', V['17'], ma, y=.125), bord('Marcel Hirscher', 'trainde op de Reiteralm', ma + .1, tr, y=.125), bord('Onkel Wiener', 'traint ook', tr + .1, duur + 1, y=.125), *ondertitels(ids, duur)])

# ================================================================ 18. het Black Quartett
ids = ['18']
t = zin(.25, '18')
duur = t + 1.0
N = [V['18'] - .1, *[T('18', 'Black', -.12, i) for i in range(4)]]
zu, ro = T('18', 'Zusammen', -.1), T('18', 'Klingt', -.1)
gitaar = lambda k: dict(L=[.44, -.32, 1.26], R=[-.06 - .05 * k, -.40, .98 + .07 * k], tL=-40, hoofd=[12 * k, 0, 0], knip=1 if k else 0, mond=[0, .7, .7], verr=1)
slaan = [[round(ro + .2 + .24 * i, 2), dict(gitaar(i % 2), vaart=2.)] for i in range(int((duur - ro - .2) / .24))]
on = figuur('onkel', .815, Y + .03, .385, [[0, toonR(frons=.5)], [N[4], toonR(verr=1, frons=0)], [zu, praat(verr=.6)], [ro, gitaar(0)], *slaan], ids, kijk=[(.2, .35), (zu, None)], acties=[(N[i] + .1, 'knik', .7) for i in range(1, 5)], zaad=21)
K = [0, *N[1:], zu, duur + 1]
schrijf('s20', ids, duur, achtergrond=decor('berghut_bar', duur, 1.0, 1.05, .5, .45), **ZAAL, lagen=[*[poster(f'band_{i}' + ('k' if i == 5 else ''), a, b, in_=i == 0) if i < 5 else poster('band_4k', a, b) for i, (a, b) in enumerate(zip(K, K[1:]))], on, *ondertitels(ids, duur)])

# ================================================================ 19. de Black Rose: zo meteen
ids = ['19']
t = zin(.25, '19')
duur = t + .75
al, ich, gl, na = T('19', 'Also', -.1), T('19', 'Ich', -.1), T('19', 'Gleich', -.1), T('19', 'Nach', -.1)
on = figuur('onkel', lijn((-2, .34), (na + .3, .34), (na + 1.6, 1.0), (60, 1.6)), Y + .03, .41, [[0, toonL(ski=1, frons=.4)], [al, dict(basis='trots', ski=1)], [ich, praat(ski=1, frons=.6)], [gl, dict(SCH, ski=1, mond=[.4, .1, 0], kijk=[1, 0])], [na, dict(BUIK, ski=0, verr=1, mond=[0, .8, .6])]], ids, acties=[(ich + .2, 'knik', 1), (gl + .1, 'schud', .5), (na + .1, 'hop', .07)], zaad=22, uitrusting='ski', pas=.30)
schrijf('s21', ids, duur, achtergrond=decor('reiter_finale', duur, 1.35, 1.42, .78, .36), **DAG, lagen=[SNEEUW, prent('helling', V['19'], gl, 80, 'Black Rose', y=.40), on, bord('Black Rose', "piste 2, Hahn'l Steilhang", V['19'], ich, y=.125), *ondertitels(ids, duur)])

# ================================================================ 20 tot 23. de hutten, en een buik die meegroeit
def eet(naam, id_, hut_, van, dik, kop, sub_, hapje, wanneer, breedte, houd2, slot=.45, zaad=1, tag='', anker=(.5, .72), fx=.745, zoom=1.32):
    ids = [id_]
    t = zin(.25, id_)
    duur = t + slot
    w = wanneer()
    h = lambda **k: dict(ski=0, **k)
    groei = houd2()[0][0] + .15 if hapje else w + .3
    draag = h(L=[.40, -.40, 1.10], R=[-.36, -.24, 1.0], mond=[0, .3, .8], kijk=[.3, -.8], hoofd=[6, 0, 8])
    basis = dict(ids=ids, zaad=zaad, uitrusting='ski', dik=lijn((0, van), (groei, van), (groei + .14, dik + .18), (groei + .30, dik - .06), (groei + .44, dik)))
    on = figuur('onkel', fx, Y + .05, .385, [[0, h(L=[.36, -.30, 1.02], R=[-.50, -.28, 1.06], mond=[0, .4, .5], hoofd=[0, 0, -12])], [w, draag], *[(a, h(**k)) for a, k in houd2()]], kijk=[(.2, .3), (w, None)], acties=[(w + .6, 'kauw', 1), (E(id_, .05), 'lach', .5)], vast=[dict(naam=hapje, hand='L', breedte=breedte, anker=list(anker), van=round(w - .05, 2))] if hapje else (), **basis)
    schrijf(naam, ids, duur, achtergrond=decor(hut_, duur, 1.0, 1.05, .5, .6), **DAG, lagen=[SNEEUW, on, bord(kop, sub_, V[id_], duur + 1, y=.125, tag=tag), *ondertitels(ids, duur)],
            shots=[shot(0, w - .05, 1., .5, .5, 1.04), shot(w, duur, zoom, .66, .53, zoom + .07)])


DR = dict(L=[.40, -.40, 1.10], R=[-.36, -.24, 1.0])
eet('s22', '20', 'reiter_gasselhoeh', 0, .35, 'Gasselhöh Hütte', 'een van de 16 winterhutten', 'strudel', lambda: T('20', 'Apfel', -.1), .30, lambda: [(T('20', 'Ein', -.1), dict(DR, mond=[0, .3, .6], knip=[1, 0]))], zaad=23)
eet('s23', '21', 'reiter_steireralm', .35, .75, 'Steireralm', 'Kaiserschmarrn', 'schmarrn', lambda: T('21', 'Kaiser', -.1), .31, lambda: [(T('21', 'Auch', -.1), dict(DR, mond=[0, .3, .6], knip=[1, 0]))], zaad=24)
eet('s24', '22', 'reiter_eiskar', .75, 1.15, 'Eiskarhütte', 'begonnen in 1971, met drie tafels', None, lambda: T('22', 'Heute', -.1), .3, lambda: [(T('22', 'Heute', -.08), dict(L=[.46, -.40, 1.06], R=[-.46, -.40, 1.06], mond=[0, .6, .5], verr=1))], zaad=25)
eet('s25', '23', 'reiter_bankwirt', 1.15, 1.55, 'Bankwirt', 'Schaumrollen sinds 1949', 'reiter_schaumrol', lambda: T('23', 'Schaum', -.1), .32, lambda: [(T('23', 'Jetzt', -.1), dict(DR, mond=[0, .5, .4], frons=-1, kijk=[0, -1], hoofd=[8, 0, 0]))], slot=.7, zaad=26, fx=.68, zoom=1.14)

# ================================================================ 24. bovenaan de Black Rose
DIK = 1.4
ids = ['24']
t = zin(.25, '24')
br, oh, st_ = T('24', 'Black', -.1), T('24', 'Oh', -.12), T('24', 'Das', -.1)
duur = t + .55
ps = dict(zaad=5, helling=.55, lift=False, bos=.6, vrij=6.5, spoor=.2)
P = Pi.Piste(ps)
staan = dict(uitrusting='ski', dan=dict(van=0, x=0, y=6, z=.08, rx=29, ry=0, rz=L((0, -14), (br, 0), (oh, 0), (oh + .3, -10)), slap=.3,
             houding=[[0, dict(SKI, dik=DIK, **ZW, mond=[0, .4, .4], frons=.5)], [br, dict(SKI, dik=DIK, L=[.46, -.36, 1.10], R=[-.46, -.36, 1.10], mond=[0, .7, .5], verr=1, frons=0)],
                      [oh, dict(SKI, dik=DIK, L=[.44, -.36, 1.16], R=[-.44, -.36, 1.16], mond=[1, 0, 0], verr=1, frons=-1, kijk=[0, -1], hoofd=[16, 0, 0], **{'in': .15})], [st_, dict(SKI, dik=DIK, L=[.40, -.40, 1.14], R=[-.40, -.40, 1.14], mond=[.3, .3, 0], verr=1, frons=-1, kijk=[0, 0], hoofd=[0, 6, 0], **{'in': .2})]]),
             houding=[[0, dict(SKI, dik=DIK)]], stem=stemrij('onkel', ids))
schrijf('s26', ids, duur, lagen=[dict(soort='groep', piste=ps, camera=camera(P, [L((0, 1.6), (oh, 1.6), (oh + .01, 3.0), (duur, 2.8)), L((0, 11.6), (oh, 11.6), (oh + .01, 10.4)), L((0, 1.7), (oh, 1.7), (oh + .01, .5))], [0, L((0, 6), (oh, 6), (oh + .01, 6.0)), L((0, 1.25), (oh, 1.25), (oh + .01, 1.45))], L((0, 4.4), (oh, 4.0), (oh + .01, 4.3), (duur, 4.7))), leden=dict(onkel=staan)),
        bord('Black Rose', 'tot 80 procent steil', br, oh, y=.125), prent('helling', oh + .1, duur + 1, 80, 'Black Rose', x=.76, y=.20), *ondertitels(ids, duur)])

# ================================================================ 25. het gaat goed ... en dan de sneeuwbal
ids = ['25']
zin(.30, '25')
los = round(T('25', 'oh', -.05), 2)
pats = round(max(E('25', .35), los + 3.0), 2)
duur = round(pats + 1.7, 2)
ps = dict(zaad=5, helling=.44, golf=.7, vrij=6.5, lift=False, bos=.8, spoor=.4)
sk = dict(van=[0, 0], snelheid=7.8, bocht=1.2, hoek=36, fase=.1, wolk=1.3)
R = Rit(ps, sk, 18)
q = R.op(los)
Rb = lambda t: .28 + .36 * min(1, max(0, (t - los - .35) / 2.2)) ** .7
n = int((pats - los) * 24)
tt = [los + (pats - los) * i / n for i in range(n + 1)]
hk, h, yb, y_ = [], q['rx'], [], q['y']
for a, b in zip(tt, tt[1:] + [pats]):
    hk.append(h), yb.append(y_)
    w_ = 40 + 430 * min(1, max(0, a - los - .10) / .22) * (1 - .22 * min(1, max(0, a - los - .4) / 1.5))
    h += w_ * (b - a)
    y_ += (b - a) * (6.4 - 1.2 * min(1, (a - los) / 1.))
eind = 360 * math.ceil((hk[-1] - 60) / 360) - 6                                # hij landt zittend
xb = [q['x'] + (float(R.P.midden(y)) - q['x']) * min(1, (t_ - los) / 1.6) + .45 * math.sin((t_ - los) * 1.7) * min(1, (t_ - los) / 1.6) for t_, y in zip(tt, yb)]
hup = [.0 + (.34 * abs(math.sin((t_ - los - .5) * 5.2)) * max(0, 1 - (t_ - los) / 2.6) if t_ > los + .5 else 0) for t_ in tt]
steun = [max(Rb(t_), STEUN(a) * max(0, 1 - max(0, t_ - los - .15) / .55)) for t_, a in zip(tt, hk)]
zb = [R.P.hoogte(y) + s_ + hh - .04 for y, s_, hh in zip(yb, steun, hup)]
ze = yb[-1] + 1.5
grond = R.P.hoogte(ze)
cirkel = lambda k, fa: [(pats + .55 + i / 24, k * math.sin(2 * math.pi * 1.15 * i / 24 + fa) * min(1, i / 10)) for i in range(int((duur - pats - .5) * 24))]
dan = dict(van=los, spil=.75, slap=L((los, 1), (los + .6, .8), (pats, 1)), paniek=L((los, 0), (los + .12, .9), (los + .6, .5), (los + 1., .15), (pats - .1, .1), (pats, .9), (pats + .4, 0)), x=L(*zip(tt, xb), (pats + .45, xb[-1] + .05)), y=L(*zip(tt, yb), (pats + .2, yb[-1] + .9), (pats + .45, ze)),
           zspil=L(*zip(tt, zb), (pats + .2, R.P.hoogte(yb[-1] + .9) + 1.15), (pats + .42, grond + .22), (pats + .54, grond + .46), (pats + .68, grond + .25), (pats + .8, grond + .29)),
           rz=L((los, q['rz']), (los + .4, 0), (pats, 10), (pats + .45, 0), *cirkel(13, 0)), rx=L(*zip(tt, hk), (pats + .42, eind), (pats + .55, eind + 12), (pats + .7, eind - 6)), ry=L((los, -q['ry']), (los + .4, 0), (pats + .5, 0), *cirkel(6, 1.6)),
           houding=[[los, dict(KLAAR, mond=[1, 0, 0], verr=1)], [los + .3, dict(SKI, L=[.52, -.30, 1.12], R=[-.52, -.30, 1.12], vL=[.26, -.06, .24], vR=[-.26, -.06, .24], rL=[0, 0, 16], rR=[0, 0, -16], romp=[10, 0, 0], mond=[0, .8, 0], verr=1, **{'in': .2})],
                    [pats + .02, dict(ZIT, ski=1, mond=[0, 1, 0], knip=1, **{'in': .25})], *[[round(pats + .55 + .22 * i, 2), dict(ZIT, ski=1, rL=[-8, 0, 14], rR=[-8, 0, -14], verr=.8, frons=-1, mond=[.3, 0, .2], kijk=[round(math.sin(i * 1.55), 2), round(math.cos(i * 1.55), 2)], hoofd=[round(11 * math.cos(i * 1.55)), round(16 * math.sin(i * 1.55)), 0], **{'in': .24})] for i in range(int((duur - pats - .5) / .22))]])
dan['houding'][0][1]['dik'] = DIK                                         # zijn buik rolt hij er onderweg af
on = dict(uitrusting='ski', skien=dict(sk, los=los, gezicht=[[0, dict(dik=DIK, mond=[0, .1, .9])], [T('25', 'Ich', -.1), dict(dik=DIK, mond=[0, .3, .9], verr=1)]]), dan=dan, stem=stemrij('onkel', ids), wit=L((los + .3, 0), (los + 1.6, .40), (pats, .45)))
balk = dict(uitrusting='ding', vorm=dict(toon='bal'), dan=dict(van=0, spil=0, x=dan['x'], y=dan['y'], rx=dan['rx'], rz=0, zspil=L(*zip(tt, zb))), van=round(los + .42, 2), tot=round(pats, 2), maat=L((los + .42, .10), (los + .60, Rb(los + .6)), *[(t_, Rb(t_)) for t_ in tt if t_ > los + .7]))
brok = {}
for i, (vx, vz_, r_) in enumerate(((-2.2, 3.4, .20), (2.4, 3.1, .22), (-1.1, 4.3, .15), (1.0, 4.7, .16), (-3.2, 2.2, .13), (3.3, 2.0, .12))):
    K = [i_ / 12 for i_ in range(14)]
    zz = [max(-.45 * r_, Rb(pats) + vz_ * a - 4.9 * a * a) for a in K]
    stop_ = next((a for a, z_ in zip(K, zz) if z_ < 0), 1.)
    brok[f'brok{i}'] = dict(uitrusting='ding', vorm=dict(toon='bal'), van=round(pats, 2), maat=r_, x=L(*[(pats + a, xb[-1] + vx * min(a, stop_)) for a in K]), y=L(*[(pats + a, yb[-1] + (2.2 + .3 * i) * min(a, stop_)) for a in K]), z=L(*[(pats + a, z_) for a, z_ in zip(K, zz)]), rz=30 * i)
schrijf('s27', ids, duur, lagen=[dict(soort='groep', piste=ps, leden=dict(onkel=on, bal=balk, **brok),
                    camera=dict(volg='onkel', kant='voor', afstand=L((0, 7.6), (los, 6.8), (pats, 6.4), (duur, 5.6)), hoog=2.0, hoogte=L((0, 5.2), (los, 5.0), (pats, 4.6), (pats + .8, 3.6)), kijk=L((0, 1.0), (pats + .3, .95)), rust=.5, tril=.8, schok=[[los + .45, 3], [pats, 6], [pats + .42, 2]]),
                    stuif=[dict(t=los + .05, duur=.35, volg='onkel', punt=.1, v=[0, 1.8, 2.8], maat=1.0, n=60, sprei=1.4, leven=.7), dict(t=los + .5, duur=pats - los - .5, volg='onkel', punt=.75, plek=[0, -.3, -.55], v=[0, 1.6, 1.4], maat=.6, n=int(34 * (pats - los - .5)), sprei=.9, leven=.7), dict(t=pats - .02, duur=.08, volg='onkel', punt=.75, v=[0, 1.5, 2.2], sprei=2.8, maat=1.1, n=110, leven=.7)]),
        bord('Daar gaat hij!', '', .1, los, y=.105), *ondertitels(ids, duur)],
        geluid=[[.05, 'skier', .5, .8], [.9, 'skier', .5, .8], [los + .02, 'boing', .7], [los + .45, 'dof', .9], *[[los + .5 + .604 * k, 'dof', .8 - .1 * k] for k in range(1, 6) if los + .5 + .604 * k < pats], [pats, 'plof', 1.7], [pats + .42, 'dof', 1.], [pats + .7, 'vogels', .45, .9]])

# ================================================================ 26. gerold is ook beneden
ids = ['26']
t = zin(.55, '26')
duur = t + .5
nj, gr, sn = T('26', 'Na', -.1), T('26', 'Gerollt', -.1), T('26', 'Aber', -.1)
ps = dict(zaad=4, helling=.20, vrij=6.5, lift=True, bos=1., spoor=.6)
P = Pi.Piste(ps)
schud = L((0, 0), (.05, 0), *[(.05 + i / 24, 26 * math.sin(i / 24 * 2 * math.pi * 4.2) * math.sin(math.pi * i / 24 / .57)) for i in range(1, 13)], (.62, 0))
staan = dict(uitrusting='ski', dan=dict(van=0, slap=.8, x=0, y=6, z=.05, rx=11.3, rz=schud, ry=0,
             houding=[[0, dict(SKI, L=[.40, -.34, 1.02], R=[-.40, -.34, 1.02], mond=[0, .1, .7], knip=1)], [.60, dict(SKI, L=[.46, -.38, 1.14], R=[-.46, -.38, 1.14], mond=[0, .6, .8], verr=1, knip=0, **{'in': .15})],
                      [nj, dict(SKI, L=[.44, -.38, 1.08], R=[-.44, -.38, 1.08], mond=[.2, .2, .2], verr=.6, kijk=[.8, .5], hoofd=[0, 8, 6], **{'in': .2})], [gr, dict(SKI, L=[.24, -.44, 1.16], R=[-.24, -.44, .98], mond=[0, .6, .5], verr=1, kijk=[0, 0], **{'in': .2})],
                      [sn, dict(SKI, L=[.20, -.46, 1.10], R=[-.20, -.46, 1.10], mond=[0, .4, .7], knip=.4, hoofd=[-7, 0, 0], **{'in': .2})], [E('26', .05), dict(SKI, L=[.40, -.34, 1.0], R=[-.40, -.34, 1.0], mond=[0, .2, 1], knip=[1, 0], hoofd=[3, -7, 0], **{'in': .2})]]),
             houding=[[0, dict(SKI)]], stem=stemrij('onkel', ids), wit=L((0, .95), (.2, .9), (.60, .25)))
schrijf('s28', ids, duur, lagen=[dict(soort='groep', piste=ps, camera=camera(P, [0, 12.5, 1.5], [0, 6, 1.25], L((0, 4.6), (duur, 4.0))), leden=dict(onkel=staan), stuif=[dict(t=.08, duur=.5, plek=[0, 6, 1.1], v=[0, .5, 1.2], sprei=2.4, maat=.8, n=110, leven=.7)]),
        bord('Black Rose: gehaald', '', V['26'], nj, y=.105), bord('Nieuw record rollen', '', gr, duur + 1, y=.105), *ondertitels(ids, duur)], geluid=[[.05, 'bibber', .35, .55], [.35, 'dof', .6], [E('26', .05), 'tring', .5]])

# ================================================================ 27. terug in de oude stoeltjeslift
ids = ['27']
t = zin(.30, '27')
duur = t + .6
an, un = T('27', 'angefangen', -.1), T('27', 'Und', -.1, 1)
g27 = kabelbaan(duur, ids, [[0, dict(hoofd=[0, 0, 10], kijk=[.6, .1])], [an, dict(los=1, L=[.40, -.34, 1.20], hoofd=[0, 0, 4])], [un, dict(hoofd=[-5, 0, 0], verr=1)], [E('27', .05), dict(knip=[1, 0], hoofd=[0, 6, 0])]], zaad=14, J=3)
schrijf('s29', ids, duur, lagen=[g27, bord('Van 92 mensen', 'naar 32 kilometer piste', an, un, y=.125), bord('Reiteralm I', 'stoeltjeslift uit 1971', un + .1, duur + 1, y=.125), *ondertitels(ids, duur)])

# ================================================================ 28. avond: Black Rose of apfelstrudel?
ids = ['28']
t = zin(.35, '28')
duur = t + 1.9
ne, od, sb, be, pf = T('28', 'Nimmst', -.1), T('28', 'oder', -.1), T('28', 'Schreib', -.1), T('28', 'Ich', -.1), T('28', 'Pfiat', -.1)
AVOND = dict(nacht=dict(ramen_vanaf=.40), licht=dict(x=.45, y=.62, straal=.6, kleur=[255, 214, 150], sterkte=.22, diepte=.3, flakker=False))
on = figuur('onkel', .72, Y + .05, .40, [[0, praat()], [ne, praat(frons=.4, R=[-.44, -.32, 1.16])], [od, dict(L=[.40, -.38, 1.14], R=[-.34, -.12, .95], mond=[0, .3, .9], hoofd=[2, 0, 8])], [sb, dict(L=[.40, -.38, 1.10], R=[-.44, -.30, 1.06], mond=[0, .6, .4])], [be, dict(L=[.36, -.40, 1.16], R=[-.20, -.38, 1.06], mond=[0, .2, .9], knip=[1, 0])], [pf, 'zwaai']], ids, acties=[(be + .3, 'lach', .7), (E('28', .1), 'knik', .8)], zaad=29,
            vast=[dict(naam='strudel', hand='L', breedte=.30, anker=[.5, .72], van=round(od - .05, 2), tot=round(pf, 2))])
schrijf('s30', ids, duur, achtergrond=decor('reiter_muehlstodl', duur, 1.0, 1.06, .5, .6), **AVOND, lagen=[on, dict(soort='sneeuw', aantal=130), bord('Black Rose of apfelstrudel?', 'Schrijf het in de reacties', ne, pf, y=.130), bord('Tschüss!', '@de.ski.schnitzel', pf + .05, duur + 1, y=.130, breedte=.70), *ondertitels(ids, duur)])

# ================================================================ film
OV, t, BG = .20, 0., {}
for s in scenes:
    BG[s['bestand'][:-5]] = round(t, 2)
    t += DUUR[s['bestand'][:-5]] - OV
eind = round(t + OV, 2)
lied = lambda naam, a, b, v=.17, uit=1.6: dict(bestand=f'../../muziek/{naam}.mp3', volume=v, van=round(a, 2), tot=round(b, 2), invloeien=.3 if a < 1 else 1.2, uitvloeien=uit)
muziek = [lied('die-berge-leuchten', 0, BG['s04'] + 1), lied('stubenlichtlied', BG['s04'], BG['s09'] + 1, .22), lied('onkel-wiener-hollare', BG['s09'], BG['s18'] + 1), lied('schni-schna-schnitzel', BG['s18'], BG['s22'] + 1), lied('kimm-eina-in-dhuettn', BG['s22'], BG['s26'] + 1),
          lied('onkel-wiener-hollare', BG['s26'], BG['s29'] + 1), lied('oesterreich-ausm-bilderbuch', BG['s29'], eind, .18, 2.4)]
json.dump(dict(scenes=scenes, overgang=OV, muziek=muziek), open(f'{M}/film.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(scenes), 'scènes', eind, 's', {k: (v, round(DUUR[k], 1)) for k, v in BG.items()})
