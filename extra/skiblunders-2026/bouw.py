"""Film: de mooiste skiblunders van Onkel Wiener, gefilmd door Resi. Eigen verhaaltjes in de trant van een compilatie met skiblunders.
Schrijft s0..s7.json en film.json. Vallen, vliegen en rollen: "dan" en "stuif" in animatie-studio/groep.py; schans en plas in piste.py.

  python bouw.py && python ../../animatie-studio/plak.py film.json uit.mp4
"""
import json
import math
import os
import subprocess
import sys

M = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(M, '..', '..', 'animatie-studio'))
import piste as Pi  # noqa: E402
import skien as Sk  # noqa: E402

Z = {z['id']: z for z in json.load(open(f'{M}/zinnen.json', encoding='utf-8'))}
W, V, scenes, duren = {}, {}, [], []
for n_, z_ in Z.items():
    p_ = f'{M}/stem/{n_}.json'
    if os.path.exists(p_):
        W[n_] = json.load(open(p_, encoding='utf-8'))
    else:                                                                  # nog geen opname: geschatte tijden
        W[n_], q_ = [], 0.
        for w_ in z_['de'].split():
            W[n_].append([q_, .055 * len(w_) + .08, w_.strip('.,!?:')])
            q_ += .06 * len(w_) + .13 + (.3 if w_[-1] in '.!?' else 0)


def zin(t, n):
    V[n] = round(t, 2)
    return E(n)


def T(n, woord, d=0.):
    return round(next(x[0] for x in W[n] if x[2].lower().startswith(woord.lower())) + V[n] + d, 2)


def E(n, d=0.):
    return round(V[n] + W[n][-1][0] + W[n][-1][1] + d, 2)


def L(*K):
    return dict(lijn=[[round(t, 3), round(float(x), 4)] for t, x in K])


def stemrij(wie, ids):
    return [dict(bestand=f'stem/{n}.mp3', van=V[n], woorden=f'stem/{n}.json') for n in ids if Z[n]['wie'] == wie and os.path.exists(f'{M}/stem/{n}.mp3')]


def ondertitels(ids, duur, y=.80):
    b = []
    for n in ids:
        d = Z[n]['de'].split()
        eerst = [0] + [i + 1 for i, x in enumerate(d[:-1]) if x[-1] in '.!?']
        b += [(V[n] + W[n][min(i, len(W[n]) - 1)][0] - .05, E(n, .6), x) for i, x in zip(eerst, Z[n]['nl'])]
    b.sort()
    return [dict(soort='ondertitel', tekst=x, van=round(max(0, a), 2), tot=round(min(e, b[i + 1][0] if i + 1 < len(b) else duur), 2), y=y) for i, (a, e, x) in enumerate(b)]


def bord(kop, tekst, van, tot, **k):
    return dict(soort='bord', kop=kop, tekst=tekst, **{**dict(x=.5, y=.115 if tekst else .085, breedte=.76, touw=True), **k}, van=round(van, 2), tot=round(tot, 2))


def schrijf(naam, ids, duur, **spec):
    spec = dict(formaat='reel', duur=round(duur, 2), stijl='jaren50', vloeiend=True, crf=14, maat=False, **spec)
    nieuw, p = json.dumps(spec, indent=1, ensure_ascii=False), f'{M}/{naam}.json'
    if not os.path.exists(p) or open(p, encoding='utf-8').read() != nieuw:
        open(p, 'w', encoding='utf-8').write(nieuw)
    s = dict(bestand=f'{naam}.json')
    G = [z for w in ('onkel', 'resi') for z in stemrij(w, ids)]
    if G:
        F = [f"[{i}:a]aresample=48000,adelay={int(g['van'] * 1000)}:all=1[a{i}]" for i, g in enumerate(G)]
        F.append(''.join(f'[a{i}]' for i in range(len(G))) + f'amix={len(G)}:normalize=0,apad[a]')
        c = ['ffmpeg', '-v', 'error', '-y']
        for g in G:
            c += ['-i', f"{M}/{g['bestand']}"]
        subprocess.run(c + ['-filter_complex', ';'.join(F), '-map', '[a]', '-t', f'{duur:.3f}', '-ac', '1', f'{M}/stem/{naam}.wav'], check=True)
        s['stem'] = f'stem/{naam}.wav'
    scenes.append(s)
    duren.append(duur)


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


LACH, OPEN, OO = dict(mond=[0, .1, .9]), dict(mond=[0, 1, .2], verr=1), dict(mond=[1, .2, 0], verr=1)
SKI = dict(ski=1)
BASIS = dict(lift=True, bos=1., spoor=.6)
piep = lambda **k: dict(ski=1, L=[.50, -.30, 1.22], R=[-.50, -.30, 1.22], sL=[35, 0, 20], sR=[35, 0, -20], **k)      # armen gebogen en wijd: evenwicht zoeken

# ================================================================ 1. remmen vergeten: recht op Resi's telefoon af
ps = dict(zaad=1, helling=.22, **BASIS)
ids = ['01', '02']
zin(.55, '01')
los = round(max(E('01', -.10), 2.6), 2)
sk = dict(van=[.1, 0], snelheid=6.2, bocht=1.35, hoek=38, fase=.3)
R = Rit(ps, sk, 9)
q = R.op(los)
zin(los + .25, '02')
klap = round(E('02', -.15), 2)
ye = q['y'] + 5.2 * (klap - los)
cy = ye + 1.5
duur = klap + .75
xm = float(R.P.midden(cy))
wieb = [(los + .16 * i, 9 * math.sin(i * 1.9) * min(1, i / 3)) for i in range(int((klap - los) / .16) + 1)]
dan = dict(van=los, x=L((los, q['x']), (los + .9, q['x'] * .5 + xm * .5), (klap, xm)), y=L((los, q['y']), (los + .4, q['y'] + .4 * q['vy']), (klap, ye), (duur, ye + .3)), z=0,
           rz=L((los, q['rz']), (los + .5, 0)), rx=L((los, q['rx']), (los + .7, q['rx'] - 14), (klap - .15, q['rx'] - 10), (klap, q['rx'] + 8)), ry=L((los, -q['ry']), *[(a + .1, b) for a, b in wieb[1:]]),
           houding=[[los, piep(mond=[.9, .2, 0], verr=1)], [los + .5, piep(romp=[-10, 0, 0], mond=[0, 1, 0], verr=1, vL=[.26, 0, .2], vR=[-.20, 0, .2])],
                    [los + 1.0, dict(piep(romp=[-6, 0, 0], mond=[1, .3, 0], verr=1, vL=[.20, 0, .2], vR=[-.28, 0, .2]), L=[.44, -.34, 1.32], R=[-.52, -.28, 1.10])],
                    [klap - .55, dict(piep(mond=[0, 1, .1], verr=1, knip=1), L=[.40, -.40, 1.30], R=[-.40, -.40, 1.30])]])
on = dict(uitrusting='ski', skien=dict(sk, los=los, gezicht=[[0, LACH], [T('01', 'Schau', -.1), dict(mond=[0, .2, .9], knip=.5)]]), dan=dan, stem=stemrij('onkel', ids))
schrijf('s1', ids, duur, lagen=[dict(soort='groep', piste=ps, camera=camera(R.P, [xm, cy, 1.45], [L(*[(a / 4, R.op(a / 4)['x'] * .9 + xm * .1) for a in range(int(los * 4))], *[(a, b * .9 + xm * .1) for a, b in dan['x']['lijn']]), L((0, 6), (los, q['y'] + 1), (klap - .3, ye - .6)), 1.05], L((0, 3.7), (los, 3.3), (klap, 3.0)), schok=[[klap, 6]]),
                                     leden=dict(onkel=on), wolk_over=True,
                                     stuif=[dict(t=klap - .35, duur=.45, plek=[xm, ye + .2, .2], v=[0, 2.6, 2.6], sprei=1.3, maat=2.2, n=70), dict(t=klap - .08, duur=.35, plek=[xm, cy - .95, .9], v=[0, .6, .6], sprei=.5, maat=1.7, n=70, leven=1.3)]),
                                *ondertitels(ids, duur)])

# ================================================================ titel
ids = ['03']
zin(.35, '03')
duur = max(2.9, E('03', .55))
xm = 0.
ps = dict(zaad=4, helling=.20, **BASIS)
P = Pi.Piste(ps)
staan = dict(uitrusting='ski', x=0, y=6, z=0, houding=[[0, dict(SKI, L=[.40, -.26, 1.02], R=[-.40, -.26, 1.02], mond=[0, .3, .9], bril=1)], [1.2, dict(SKI, L=[.46, -.32, 1.14], R=[-.40, -.26, 1.0], mond=[0, .3, .9], bril=1, hoofd=[0, 6, 0])]],
             stem=stemrij('onkel', ids), wit=.42)
schrijf('s0', ids, duur, lagen=[dict(soort='groep', piste=ps, camera=camera(P, [0, 12.5, 1.5], [0, 6, 1.35], L((0, 3.7), (duur, 3.3))), leden=dict(onkel=staan)),
                                bord('Skiblunders', 'met Onkel Wiener|gefilmd door Resi'.replace('|', '\n'), -1, duur + 1, y=.15, breedte=.84), *ondertitels(ids, duur)])

# ================================================================ 2. de schans: salto, en dan met het hoofd in de sneeuw
ps = dict(zaad=2, helling=.22, golf=.6, schans=[[20, 1.35, 5.5]], **BASIS)
ids = ['04', '05']
sk = dict(van=[0, 3], snelheid=dict(lijn=[[0, 7.2], [2.2, 7.8]]), bocht=2.2, hoek=9, fase=.5, wolk=.6)
R = Rit(ps, sk, 9)
los = round(R.tijd(19.85), 2)
q = R.op(los)
G, vz, neer = 6.6, 6.1, -.80
vy, t = 5.2, 0.
while q['z'] + vz * t - G * t * t / 2 > R.P.hoogte(q['y'] + vy * t) + neer or t < .5:
    t += .01
land = round(los + t, 2)
yl = q['y'] + vy * t
zin(los + .15, '04')
zin(land + 1.15, '05')
duur = E('05', 1.0)
N = 16
xl = q['x'] * .7
bal = [(los + t * i / N, q['z'] + vz * t * i / N - G * (t * i / N) ** 2 / 2) for i in range(N + 1)]
mee = [(a, q['y'] + vy * (a - los)) for a, _ in bal]
hoger = [(a, max(.8, (z + .95 - R.P.hoogte(y)) * .88)) for (a, z), (_, y) in zip(bal, mee)]
spart = [[round(land + .35 + .21 * i, 2), dict(SKI, vL=[.24, -.04 - .10 * (i % 2), .22 + .12 * (i % 2)], vR=[-.22, .02 - .10 * ((i + 1) % 2), .22 + .12 * ((i + 1) % 2)], rL=[8 - 26 * (i % 2), 0, 10], rR=[8 - 26 * ((i + 1) % 2), 0, -8], L=[.45, -.2, 1.1], R=[-.45, -.2, 1.1], **{'in': .2})]
         for i in range(int((duur - land - .3) / .21))]
dan = dict(van=los, x=L((los, q['x']), (land, xl + .1)), y=L(*[(los + t * i / N, q['y'] + vy * t * i / N) for i in range(N + 1)]), zvast=L(*bal, (land + .10, bal[-1][1] - .10), (land + .3, bal[-1][1])),
           rz=L((los, q['rz']), (land, 18)), rx=L((los, q['rx']), (los + .25, q['rx'] - 6), (los + .55 * t, 185), (land, 541)), ry=L((los, -q['ry']), (los + .3, 0), (land, 6), (land + .5, -5), (land + 1.2, 4), (land + 2, -3)),
           houding=[[los, dict(piep(mond=[0, 1, .6], verr=1), vL=[.18, -.05, .26], vR=[-.18, -.05, .26])], [los + .45, dict(SKI, L=[.36, -.42, .86], R=[-.36, -.42, .86], vL=[.17, -.22, .44], vR=[-.17, -.22, .44], heup=[0, .06, -.12], romp=[26, 0, 0], mond=[.4, .9, .2], verr=1)],
                    [land - .35, dict(SKI, L=[.45, -.2, 1.15], R=[-.45, -.2, 1.15], vL=[.22, 0, .2], vR=[-.22, 0, .2], mond=[1, 0, 0], verr=1)], *spart])
on = dict(uitrusting='ski', skien=dict(sk, los=los, gezicht=dict(mond=[0, .5, .9])), dan=dan, stem=stemrij('onkel', ids[:1]))
schrijf('s2', ids, duur, lagen=[dict(soort='groep', piste=ps, wolk_over=False,
                                     leden=dict(onkel=on, **{f'hoop{i}': dict(uitrusting='ding', vorm=dict(toon='bal'), van=round(land + .08, 2), x=round(xl + .1 + a, 2), y=round(yl + b, 2), z=round(-.62 * r, 2), maat=r, rz=40 * i) for i, (a, b, r) in enumerate(((-.42, .22, .34), (.40, .20, .38), (.02, .38, .36), (-.62, -.1, .25), (.66, -.12, .22)))}),
                                     camera=camera(R.P, [xl + .5, yl + 8.2, 1.7], [xl, L((0, 18), (los, 19.5), *mee[2:]), L((0, 1.5), (los, 1.9), *hoger[2:], (land + .6, .75))], L((0, 5.4), (los, 5.6), (los + t * .5, 6.6), (land, 5.0), (land + 1, 3.7)), schok=[[land, 3]]),
                                     stuif=[dict(t=los - .10, duur=.18, plek=[q['x'], q['y'], .1], v=[0, 2.5, 2.4], maat=1.1, n=30), dict(t=land - .04, duur=.12, plek=[xl + .1, yl + .3, .1], v=[0, .8, 3.6], sprei=2.1, maat=2.0, n=130, leven=1.2)]),
                                bord('Blunder 1', 'de schans', .1, los + .2), bord('Resi geeft een 9', '', E('05', -.3), duur + 1), *ondertitels(ids, duur)])

# ================================================================ 3. het sneeuwkanon
ids = ['06', '07']
yk = 24.
ps = dict(zaad=3, helling=.20, golf=.7, dingen=[['kanon', yk, 'links']], **BASIS)
zin(.45, '06')
sk = dict(van=[-.1, yk - 5.6 * (E('06') + .55)], snelheid=5.6, bocht=1.5, hoek=26, fase=.2, wolk=.8)
R = Rit(ps, sk, 14)
tk = round(R.tijd(yk), 2)
sk['stop'] = round(tk + .85, 2)
sk['stopkant'] = 'R'
R = Rit(ps, sk, 14)
zin(sk['stop'] + 1.75, '07')
duur = E('07', 1.1)
q = R.op(duur - .1)
kou = dict(mond=[.1, 0, .55], ijs=1, verr=.7, L=[.17, -.36, 1.16], R=[-.17, -.36, 1.16], hoofd=[4, 0, 0])
on = dict(uitrusting='ski', skien=dict(sk, gezicht=[[0, LACH], [tk - .35, dict(mond=[1, 0, 0], verr=1, knip=0)], [tk, dict(knip=1, mond=[.3, 0, 0], ijs=1)], [sk['stop'] + 1.35, dict(kou, knip=0)], [sk['stop'] + 1.6, dict(kou, knip=1)], [sk['stop'] + 1.72, dict(kou, knip=0)]]),
          stem=stemrij('onkel', ids), wit=L((0, 0), (tk - .28, 0), (tk + .35, .97)))
xk = float(R.P.midden(yk)) - 1.75
ps['dingen'][0][2] = round(xk, 2)
xs = q['x']
schrijf('s3', ids, duur, lagen=[dict(soort='groep', piste=ps, leden=dict(onkel=on), wolk_over=True,
                                     camera=camera(R.P, [xs, q['y'] + 7.6, 1.9], [L(*[(tk * a / 12, R.op(tk * a / 12)['x'] * (1 - a / 12) + (xk + 1.45) * a / 12) for a in range(13)], *[(tk + .2 * a, R.op(tk + .2 * a)['x']) for a in (2, 3, 4)], (sk['stop'] + .8, xs)), L((0, yk - 3), (tk, yk), (sk['stop'], q['y'])), L((0, 1.5), (tk, 1.5), (sk['stop'] + .8, 1.12))],
                                                   L((0, 7.0), (tk, 6.3), (sk['stop'] + 1.2, 4.0), (duur, 3.6))),
                                     stuif=[dict(t=tk - .42, duur=1.5, plek=[xk + .75, yk + .1, 1.75], v=[6.5, .5, .4], sprei=.40, maat=1.0, n=230, leven=.75)]),
                                bord('Blunder 2', 'het sneeuwkanon', .1, tk - .6), bord('Resi geeft een 8', '', E('07', -.2), duur + 1), *ondertitels(ids, duur)])

# ================================================================ 4. de plas smeltwater
ids = ['08', '09']
yp = 26.
ps = dict(zaad=6, helling=.13, golf=.35, plas=[[0, yp + .3, 2.9, 4.2]], **BASIS)
P = Pi.Piste(ps)
ps['plas'][0][0] = round(float(P.midden(yp)), 2)
zin(.4, '08')
rand = yp - 3.6
sk = dict(van=[0, rand - 6.0 * (E('08') + .35)], snelheid=6.0, bocht=1.6, hoek=12, fase=.1, wolk=.5, diep=1.3)
R = Rit(ps, sk, 12)
los = round(R.tijd(rand), 2)
q = R.op(los)
stil = round(los + 1.25, 2)
zak = round(stil + 1.25, 2)
zin(zak + .55, '09')
duur = E('09', 1.2)
xp = ps['plas'][0][0]
ps['plas'][0].append([stil, xp, yp])
dan = dict(van=los, x=L((los, q['x']), (stil, xp)), y=L((los, q['y']), (los + .3, q['y'] + 1.6), (los + .7, q['y'] + 2.9), (stil, yp)), z=L((los, 0), (los + .6, -.03), (stil, -.10), (zak, -.86), (zak + .35, -.80), (duur, -.83)),
           rz=L((los, q['rz']), (stil, 0)), rx=L((los, q['rx']), (los + .35, q['rx'] + 12), (stil, 3), (zak, 0)), ry=L((los, -q['ry']), (los + .5, 7), (stil, -5), (zak, 2), (zak + .8, -1.5), (duur, 1)),
           houding=[[los, piep(mond=[0, .8, .7], verr=1)], [stil - .15, dict(SKI, L=[.46, -.30, 1.06], R=[-.46, -.30, 1.06], mond=[.6, 0, 0], verr=1, kijk=[0, -1], hoofd=[12, 0, 0])],
                    [stil + .55, dict(SKI, L=[.48, -.34, 1.18], R=[-.48, -.34, 1.18], mond=[.8, 0, 0], verr=1, kijk=[0, 0])], [zak + .1, dict(SKI, L=[.46, -.36, 1.20], R=[-.46, -.36, 1.20], mond=[.3, 0, .1], verr=1, frons=-1, kijk=[.6, .5], hoofd=[-2, 9, 0])],
                    [E('09', .1), dict(SKI, L=[.46, -.36, 1.20], R=[-.46, -.36, 1.20], mond=[.2, 0, .5], frons=-1, kijk=[0, 0], hoofd=[3, -6, 0])]])
on = dict(uitrusting='ski', skien=dict(sk, los=los, gezicht=dict(mond=[0, .3, .9])), dan=dan, stem=stemrij('onkel', ids))
schrijf('s4', ids, duur, lagen=[dict(soort='groep', piste=ps, leden=dict(onkel=on),
                                     camera=camera(P, [xp + .4, yp + 9.4, 2.3], [L(*[(a / 4, R.op(a / 4)['x'] * .85 + xp * .15) for a in range(int(los * 4))], (stil, xp)), L((0, yp - 11), (los, yp - 2), (stil, yp)), L((0, .9), (los, .9), (zak, .7))], L((0, 5.2), (los, 5.4), (stil, 4.6), (zak + .4, 3.1), (duur, 2.9)), schok=[[los + .1, 1]]),
                                     stuif=[dict(t=los, duur=.85, volg='onkel', punt=.05, plek=[-.45, .3, 0], v=[-2.3, 1.2, 2.3], maat=.9, n=55, sprei=.7), dict(t=los, duur=.85, volg='onkel', punt=.05, plek=[.45, .3, 0], v=[2.3, 1.2, 2.3], maat=.9, n=55, sprei=.7)]),
                                bord('Blunder 3', 'de smeltwaterplas', .1, los - .1), bord('Resi geeft een 7', '', E('09', -.1), duur + 1), *ondertitels(ids, duur)])

# ================================================================ 5. de ski's gaan alleen verder
ids = ['10', '11']
ps = dict(zaad=8, helling=.20, golf=.6, **BASIS)
sk = dict(van=[-.3, 0], snelheid=6.6, bocht=1.35, hoek=40, fase=.4, stop=2.1, stopkant='R')
R = Rit(ps, sk, 14)
zin(3.45, '10')
los = E('10', .35)
q = R.op(los)
zit = round(los + .45, 2)
zin(zit + .55, '11')
duur = E('11', 1.5)
dan = dict(van=los, x=L((los, q['x']), (zit, q['x'] - .25)), y=L((los, q['y']), (zit, q['y'] - .25)), z=L((los, 0), (zit - .08, -.50), (zit + .1, -.44), (zit + .25, -.46)), rz=L((los, q['rz']), (zit, 12)), rx=L((los, 0), (zit, -9), (zit + .4, -4)), ry=0,
           houding=[[los, dict(piep(mond=[1, 0, 0], verr=1), ski=0)], [los + .08, dict(ski=0, L=[.46, .16, .62], R=[-.46, .16, .62], vL=[.24, -.72, .62], vR=[-.24, -.72, .62], rL=[-28, 0, 12], rR=[-28, 0, -12], romp=[-8, 0, 0], mond=[1, .2, 0], verr=1, **{'in': .4})],
                    [V['11'] - .1, dict(ski=0, L=[.42, -.42, 1.12], R=[-.46, .16, .62], vL=[.24, -.72, .62], vR=[-.24, -.72, .62], rL=[-28, 0, 12], rR=[-28, 0, -12], romp=[8, 0, 0], verr=1, kijk=[.3, -.2])],
                    [E('11', .15), dict(ski=0, L=[.36, -.36, .84], R=[-.46, .16, .62], vL=[.24, -.72, .62], vR=[-.24, -.72, .62], rL=[-28, 0, 12], rR=[-28, 0, -12], romp=[4, 0, 0], mond=[.3, 0, 0], frons=-1, verr=.6, kijk=[0, -.6], hoofd=[8, 7, 0])]])


def losse(kant, vx, wacht):
    t0, y0 = los + .11, q['y'] + .1
    K = [(t0, y0)] + [(t0 + wacht + .25 * i, y0 + .5 * 1.5 * (.25 * i) ** 2 + .5 * .25 * i) for i in range(1, 16)]
    return dict(uitrusting='ding', vorm=dict(toon='ski'), van=round(t0, 2), x=L((t0, q['x'] + kant * .16), (t0 + wacht + 1, q['x'] + kant * .30 + vx * .4), (t0 + wacht + 3.7, q['x'] + kant * .30 + vx * 2.2)), y=L(*K), z=.03,
                rz=L((t0, q['rz']), (t0 + .7, 0), (t0 + wacht + 3.7, math.degrees(math.atan(vx * .2)))), rx=round(math.degrees(math.atan(.20)), 1))


on = dict(uitrusting='ski', skien=dict(sk, los=los, gezicht=[[0, LACH], [3.2, dict(mond=[0, .2, .9], hoofd=[-6, 0, 0], knip=.5)]]), dan=dan, stem=stemrij('onkel', ids))
xo, yo = q['x'], q['y']
schrijf('s5', ids, duur, lagen=[dict(soort='groep', piste=ps, leden=dict(onkel=on, skil=losse(1, .5, 0.), skir=losse(-1, -.25, .25)),
                                     camera=camera(R.P, [xo + 1.5, yo + 7.6, 2.0], [L(*[(a / 4, R.op(a / 4)['x']) for a in range(9)], (2.6, xo)), L((0, yo - 9), (2.4, yo), (zit + .5, yo + .3)), L((0, 1.1), (3, 1.05), (zit, .85))], L((0, 5.4), (2.6, 4.6), (los, 4.0), (zit + .4, 3.9)), schok=[[zit, 1.5]]),
                                     stuif=[dict(t=zit - .1, duur=.12, plek=[q['x'] - .25, q['y'] - .3, .08], v=[0, .2, 1.6], sprei=1.1, maat=.9, n=30)]),
                                bord('Blunder 4', 'zo remt een prof', .1, 3.2), bord('De ski\'s krijgen een 10', '', E('11', .1), duur + 1), *ondertitels(ids, duur)])

# ================================================================ 6. de sneeuwbal
ids = ['12', '13']
ps = dict(zaad=11, helling=.24, golf=.7, **BASIS)
sk = dict(van=[0, 0], snelheid=6.4, bocht=1.3, hoek=36, fase=.1)
R = Rit(ps, sk, 14)
los = 1.75
q = R.op(los)
rol = los + .55
zin(rol + .75, '12')
zin(E('12', .30), '13')
duur = E('13', 1.0)
Rb = lambda t: .30 + .31 * min(1, max(0, (t - los - .2) / 2.6)) ** .7
n = int((duur + .3 - los) / .12)
tt = [los + .12 * i for i in range(n + 1)]
hoek, h = [q['rx']], q['rx']
for a, b in zip(tt, tt[1:]):
    snel = min(1, (a - los) / .5)
    h += (30 + 330 * snel) * (b - a)                                        # bijna een rondje per seconde: snel genoeg om te rollen, langzaam genoeg om hem te herkennen
    hoek.append(h)
yb = [q['y']]
for a, b in zip(tt, tt[1:]):
    yb.append(yb[-1] + (b - a) * (6.0 - 1.4 * min(1, (a - los) / 1.)))
xb = [q['x'] + (float(R.P.midden(y)) - q['x']) * min(1, (t_ - los) / 1.6) + .5 * math.sin((t_ - los) * 1.5) * min(1, (t_ - los) / 1.6) for t_, y in zip(tt, yb)]
bol = lambda t: -.90 + max(Rb(t) + .10, .90 - .55 * min(1, max(0, (t - los) / .5)))
dan = dict(van=los, x=L(*zip(tt, xb)), y=L(*zip(tt, yb)), z=L(*[(t_, bol(t_)) for t_ in tt]), rz=L((los, q['rz']), (rol, 0), (duur, 14)), rx=L(*zip(tt, hoek)), ry=L((los, -q['ry']), (rol, 0)),
           houding=[[los, piep(mond=[1, 0, 0], verr=1)], [los + .5, dict(SKI, L=[.52, -.30, 1.12], R=[-.52, -.30, 1.12], vL=[.26, -.06, .24], vR=[-.26, -.06, .24], rL=[0, 0, 16], rR=[0, 0, -16], romp=[10, 0, 0], verr=1)]])
on = dict(uitrusting='ski', skien=dict(sk, los=los, gezicht=LACH), dan=dan, stem=stemrij('onkel', ids), wit=L((los + .3, 0), (rol + 1.6, .40)))
balk = dict(uitrusting='ding', vorm=dict(toon='bal'), dan=dict(van=0, spil=0, **{k: dan[k] for k in ('x', 'y', 'rx', 'rz')}, z=L(*[(t_, bol(t_) + .90) for t_ in tt])), van=round(los + .22, 2),
            maat=L(*[(t_, Rb(t_)) for t_ in tt]), schaduw=True)
schrijf('s6', ids, duur, lagen=[dict(soort='groep', piste=ps, leden=dict(onkel=on, bal=balk),
                                     camera=dict(volg='onkel', kant='voor', afstand=L((0, 7.6), (los, 6.8), (duur, 5.6)), hoog=2.0, hoogte=L((0, 5.2), (los, 5.0), (duur, 3.9)), kijk=1.0, rust=.7, tril=.8),
                                     stuif=[dict(t=los + .1, duur=.35, volg='onkel', punt=.2, v=[0, 1.5, 2.4], maat=1.1, n=50, sprei=1.2), dict(t=rol, duur=duur - rol, volg='onkel', punt=.9, plek=[0, -.3, -.7], v=[0, 1.6, 1.2], maat=.7, n=int(26 * (duur - rol)), sprei=.8)]),
                                bord('Blunder 5', 'de sneeuwbal', .1, los + .3), bord('Resi geeft een 9,5', '', E('13', -.3), duur + 1), *ondertitels(ids, duur)])

# ================================================================ 7. Resi kan het wel, en Onkel valt om terwijl hij stilstaat
ids = ['14', '15']
ps = dict(zaad=1, helling=.17, golf=.5, **BASIS)
yr, xr = 24., None
sk = dict(van=[-.75, yr - 14.2], snelheid=5.4, bocht=.95, hoek=30, fase=.2, stop=1.95, stopkant='R', wolk=.9, gezicht=[[0, dict(mond=[0, .3, .9], sjaal=1)], [3.0, dict(mond=[0, .3, .9], sjaal=1, L=[.36, -.14, .98], R=[-.36, -.14, .98])]])
R = Rit(ps, sk, 14, .93)
q = R.op(4.)
zin(.7, '14')
zin(max(E('14', .45), 3.3), '15')
om = E('15', -.10)
plof = om + .85
duur = plof + 1.9
xo, yo = q['x'] + 1.30, q['y'] - 1.25
sk['gezicht'].append([round(plof + .2, 2), dict(mond=[0, 1, .9], knip=1, sjaal=1, hoofd=[-8, 0, 0], L=[.14, -.34, 1.02], R=[-.14, -.34, 1.02])])
re = dict(uitrusting='resi', skien=sk, stem=stemrij('resi', ids))
staat = lambda **k: dict(ski=1, L=[.40, -.24, 1.00], R=[-.40, -.24, 1.00], sL=[10, 0, 0], sR=[10, 0, 0], **k)
dan = dict(van=0, spil=.05, x=L((0, xo), (om, xo), (plof, xo + .10)), y=yo, z=L((om, 0), (plof, .16)), rz=L((0, -8), (V['15'], 6)), rx=round(math.degrees(math.atan(.17)), 1),
           ry=L((0, 0), (om - .25, 0), (om, 3), (om + .22, 9), (om + .45, 24), (om + .68, 55), (plof, 86), (plof + .10, 80), (plof + .22, 84)),
           houding=[[0, staat(mond=[.2, 0, .5], hoofd=[0, 0, -16], kijk=[-.8, 0])], [V['15'] - .15, staat(mond=[0, .4, .8], hoofd=[-5, 0, 0], kijk=[0, 0], verr=.4)], [T('15', 'Tschüss', -.15), staat(mond=[0, .5, .9], kijk=[0, 0])],
                    [om + .15, staat(mond=[1, 0, 0], verr=1, kijk=[1, -.4])], [plof + .45, staat(mond=[.3, 0, .2], verr=.8, frons=-1, kijk=[0, 0])]])
on = dict(uitrusting='ski', dan=dan, houding=dan['houding'], stem=stemrij('onkel', ids), wit=L((0, .22), (plof - .1, .22), (plof + .3, .36)))
xc = (q['x'] + xo) / 2 + .15
schrijf('s7', ids, duur, lagen=[dict(soort='groep', piste=ps, leden=dict(resi=re, onkel=on),
                                     camera=camera(R.P, [xc, yo + 9.0, 1.9], [L((0, xc), (om, xc - .05), (plof, xc + .72)), L((0, yo - 1), (2.6, yo)), L((om, 1.05), (plof, 1.0))], L((0, 5.7), (2.8, 5.4), (om, 5.4), (plof, 7.0)), schok=[[plof, 1.8]]),
                                     stuif=[dict(t=plof - .08, duur=.12, plek=[xo + .9, yo, .1], v=[.4, .3, 2.1], sprei=1.4, maat=1.1, n=55)]),
                                bord('Welke blunder wint?', 'Schrijf het in de reacties', plof + .35, duur + 1), *ondertitels(ids, duur)])

scenes = [scenes[i] for i in (0, 1, 2, 3, 4, 5, 6, 7)]
start, s_ = [], 0.
for d_ in duren:
    start.append(s_)
    s_ += d_ - .12
json.dump(dict(scenes=scenes, overgang=.12, muziek=dict(bestand='../../muziek/stubenlichtlied.mp3', volume=.20, uitvloeien=1.5), wind=[]), open(f'{M}/film.json', 'w'), indent=1)
print(f'{len(scenes)} scenes, {s_:.1f} s', {s['bestand'][:-5]: round(d, 1) for s, d in zip(scenes, duren)})
