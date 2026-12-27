"""Film: de mooiste skiblunders van Onkel Wiener, gefilmd door Resi. Eigen verhaaltjes in de trant van een compilatie met skiblunders.
Schrijft s0..s7.json en film.json. Vallen, vliegen en rollen: "dan" en "stuif" in animatie-studio/groep.py; schans en plas in piste.py.

  python bouw.py && python ../../animatie-studio/plak.py film.json uit.mp4
"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np

M = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(M, '..', '..', 'animatie-studio'))
import piste as Pi  # noqa: E402
import klapgeluid as Kg  # noqa: E402
import skien as Sk  # noqa: E402
import val as Vl  # noqa: E402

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


def schrijf(naam, ids, duur, geluid=(), **spec):
    spec = dict(formaat='reel', duur=round(duur, 2), stijl='jaren50', vloeiend=True, crf=14, maat=False, **spec)
    nieuw, p = json.dumps(spec, indent=1, ensure_ascii=False), f'{M}/{naam}.json'
    if not os.path.exists(p) or open(p, encoding='utf-8').read() != nieuw:
        open(p, 'w', encoding='utf-8').write(nieuw)
    s = dict(bestand=f'{naam}.json', stem=f'stem/{naam}.wav')
    x = Kg.spoor(geluid, duur)
    for w in ('onkel', 'resi'):
        for g in stemrij(w, ids):
            y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{M}/{g['bestand']}", '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
            Kg._bij(x, y, g['van'])
    x = np.tanh(x * 1.05) * .95
    with wave.open(f'{M}/stem/{naam}.wav', 'wb') as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(48000)
        f.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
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
BASIS = dict(vrij=6.5, lift=True, bos=1., spoor=.6)
piep = lambda **k: dict(ski=1, L=[.50, -.30, 1.22], R=[-.50, -.30, 1.22], sL=[35, 0, 20], sR=[35, 0, -20], **k)      # armen gebogen en wijd: evenwicht zoeken


STEUN = Vl.steunhoogte
ZIT = dict(ski=0, L=[.42, .02, .70], R=[-.42, .02, .70], vL=[.22, -.70, .60], vR=[-.22, -.70, .60], rL=[-28, 0, 12], rR=[-28, 0, -12])
KLAAR = dict(ski=1, L=[.40, -.34, 1.02], R=[-.40, -.34, 1.02])


def tussen(t0, t1, f, n=14):
    """Sleutels van t0 tot t1 van een functie van 0..1."""
    return [(t0 + (t1 - t0) * i / n, f(i / n)) for i in range(n + 1)]


zacht = lambda u: u * u * (3 - 2 * u)

# ================================================================ 1. remmen vergeten: recht op Resi's telefoon af
ps = dict(zaad=1, helling=.22, **BASIS)
ids = ['01', '02']
zin(.30, '01')
los = round(E('01', -.25), 2)
sk = dict(van=[.1, 0], snelheid=6.6, bocht=1.25, hoek=40, fase=.3)
R = Rit(ps, sk, 9)
q = R.op(los)
zin(los + .15, '02')
klap = round(E('02', -.25), 2)
ye = q['y'] + 5.6 * (klap - los)
cy = ye + 1.5
duur = klap + .8
xm = float(R.P.midden(cy))
wieb = [(los + .16 * i, 15 * math.sin(i * 1.7) * min(1, i / 3)) for i in range(int((klap - los) / .16) + 1)]
dan = dict(van=los, slap=.8, paniek=L((los, 0), (los + .35, .8), (klap - .3, 1), (klap, .4)), x=L((los, q['x']), (los + .9, q['x'] * .5 + xm * .5), (klap, xm)), y=L((los, q['y']), (los + .4, q['y'] + .4 * q['vy']), (klap, ye), (duur, ye + .3)), z=0,
           rz=L((los, q['rz']), (los + .4, 14), (los + .9, -14), (klap - .2, 6), (klap, 0)), rx=L((los, q['rx']), (los + .5, q['rx'] - 20), (los + 1., q['rx'] - 6), (klap - .15, q['rx'] - 16), (klap, q['rx'] + 12)), ry=L((los, -q['ry']), *[(a + .1, b) for a, b in wieb[1:]]),
           houding=[[los, dict(KLAAR, mond=[.9, .2, 0], verr=1)], [los + .4, dict(KLAAR, mond=[0, 1, 0], verr=1, **{'in': .2})], [klap - .55, dict(KLAAR, mond=[0, 1, .1], verr=1, knip=1, **{'in': .2})]])
on = dict(uitrusting='ski', skien=dict(sk, los=los, gezicht=[[0, LACH], [T('01', 'Schau', -.1), dict(mond=[0, .2, .9], knip=.5)]]), dan=dan, stem=stemrij('onkel', ids))
schrijf('s1', ids, duur, geluid=[[.1, 'skier', .5, .9], [1.0, 'skier', .5, .9], [los, 'fluit_neer', .35, klap - los - .1], [klap - .25, 'zoef', .8], [klap - .02, 'plof', 1.5]],
        lagen=[dict(soort='groep', piste=ps, camera=camera(R.P, [xm, cy, 1.45], [L(*[(a / 4, R.op(a / 4)['x'] * .9 + xm * .1) for a in range(int(los * 4))], *[(a, b * .9 + xm * .1) for a, b in dan['x']['lijn']]), L((0, 6), (los, q['y'] + 1), (klap - .3, ye - .6)), 1.05], L((0, 3.7), (los, 3.4), (klap, 3.0)), schok=[[klap, 9]]),
                    leden=dict(onkel=on), wolk_over=True,
                    stuif=[dict(t=klap - .30, duur=.40, plek=[xm, ye + .2, .2], v=[0, 2.6, 2.6], sprei=1.3, maat=2.2, n=70), dict(t=klap - .05, duur=.32, plek=[xm, cy - .95, .9], v=[0, .6, .6], sprei=.5, maat=1.7, n=70, leven=1.3)]),
               *ondertitels(ids, duur)])

# ================================================================ titel: hij schudt de sneeuw van zich af
ids = ['03']
zin(.55, '03')
duur = max(2.7, E('03', .40))
ps = dict(zaad=4, helling=.20, **BASIS)
P = Pi.Piste(ps)
schud = lambda k, f, van, tot: L((0, 0), (van, 0), *[(van + i / 24, k * math.sin(i / 24 * 2 * math.pi * f) * math.sin(math.pi * i / 24 / (tot - van))) for i in range(1, int((tot - van) * 24))], (tot, 0))
staan = dict(uitrusting='ski', dan=dict(van=0, slap=.8, x=0, y=6, z=0, rx=8, rz=schud(26, 4.2, .05, .62), ry=0,
             houding=[[0, dict(SKI, L=[.40, -.26, 1.02], R=[-.40, -.26, 1.02], mond=[0, .1, .7], knip=1)], [.60, dict(SKI, L=[.40, -.30, 1.02], R=[-.40, -.26, 1.02], mond=[0, .5, .9], verr=.5, **{'in': .15})],
                      [T('03', 'Pannen', -.1), dict(SKI, L=[.46, -.34, 1.16], R=[-.46, -.34, 1.16], mond=[0, .5, .9], verr=1, hoofd=[-4, 5, 0], **{'in': .2})], [E('03', .05), dict(SKI, L=[.36, -.16, .96], R=[-.36, -.16, .96], mond=[0, .2, 1], knip=[1, 0], hoofd=[3, -7, 0], **{'in': .2})]]),
             houding=[[0, dict(SKI)]], stem=stemrij('onkel', ids), wit=L((0, .95), (.2, .9), (.60, .20)))
schrijf('s0', ids, duur, geluid=[[.05, 'bibber', .35, .55], [.35, 'dof', .6]], lagen=[dict(soort='groep', piste=ps, camera=camera(P, [0, 12.5, 1.5], [0, 6, 1.35], L((0, 3.9), (duur, 3.4))), leden=dict(onkel=staan),
                                stuif=[dict(t=.08, duur=.5, plek=[0, 6, 1.1], v=[0, .5, 1.2], sprei=2.4, maat=.8, n=110, leven=.7)]),
                                bord('Skiblunders', 'met Onkel Wiener\ngefilmd door Resi', -1, duur + 1, y=.15, breedte=.84), *ondertitels(ids, duur)])

# ================================================================ 2. de schans: hij hangt even stil, beseft het, en dan met het hoofd in de sneeuw
ps = dict(zaad=2, helling=.22, golf=.6, schans=[[20, 1.35, 5.5]], **BASIS)
ids = ['04', '17', '05', '18']
sk = dict(van=[0, 6.5], snelheid=dict(lijn=[[0, 7.6], [1.7, 8.2]]), bocht=2.2, hoek=9, fase=.5, wolk=.6)
R = Rit(ps, sk, 9)
los = round(R.tijd(19.85), 2)
q = R.op(los)
G, vz, vy = 6.6, 6.3, 5.0
top = vz / G * .92
f = lambda u: (q['y'] + vy * u, q['z'] + vz * u - G * u * u / 2)
u = top
while f(u)[1] > R.P.hoogte(f(u)[0]) - .55 - (STEUN(180) - .75):
    u += .01
val_ = u - top                                                              # seconden van het hoogste punt tot de klap
zin(los + .12, '04')
stil = [los + top, max(los + top + 1.0, E('04', .05))]                       # zolang hangt hij stil in de lucht
zin(stil[1] - .05, '17')
stil[1] = E('17', .05)
TR = .82                                                                    # naar beneden gaat het sneller dan omhoog
land = round(stil[1] + val_ * TR, 2)
yl = f(top + val_)[0]
xl = q['x'] * .7
baan = tussen(los, stil[0], lambda a: a * top) + tussen(stil[0] + .02, stil[1], lambda a: top + .10 * a) + tussen(stil[1] + .03, land, lambda a: top + .10 + (val_ - .10) * a ** 1.25)
klem = R.P.hoogte(yl)
uit = land + 1.75                                                            # hier wipt hij uit de sneeuw
zin(land + .55, '05')
uit = max(uit, T('05', 'Nichts', -.25))
zit = uit + .55
zin(max(zit + .3, E('05', .1)), '18')
duur = E('18', .25)
zp = [(a, f(b)[1] + .75) for a, b in baan]
staz = klem + STEUN(180) - .62
rxk = [(los, q['rx']), (los + .3, q['rx'] - 16), (stil[0], -6), (stil[1], 4), (stil[1] + .12, -4), (land - .02, 540), (land + .10, 546), (land + .3, 540), (uit, 540), (uit + .16, 530), (uit + .42, 690), (zit, 722), (zit + .15, 711), (zit + .4, 714)]
spart = [[round(land + .45 + .17 * i, 2), dict(SKI, vL=[.24, -.04 - .22 * (i % 2), .20 + .14 * (i % 2)], vR=[-.22, .02 - .22 * ((i + 1) % 2), .20 + .14 * ((i + 1) % 2)], L=[.45, -.2, 1.1], R=[-.45, -.2, 1.1], **{'in': .16})] for i in range(max(1, int((uit - land - .55) / .17)))]
dan = dict(van=los, spil=.75, slap=L((los, .7), (stil[0], .35), (stil[1], .5), (land - .1, 1), (zit + .4, .9)), paniek=L((los, 0), (los + .2, .9), (stil[0] - .1, .7), (stil[0] + .1, 0), (stil[1] - .05, 0), (stil[1] + .15, 1), (land - .1, 1), (land, 0)),
           x=L((los, q['x']), (land, xl)), y=L(*[(a, f(b)[0]) for a, b in baan], (land + .2, yl + .05), (uit, yl + .05), (zit, yl + .75), (zit + .3, yl + .82)),
           zspil=L(*zp[:-1], (land, staz + .02), (land + .08, staz - .16), (land + .25, staz + .03), (uit, staz), (uit + .2, klem + .95), (zit - .05, klem - .22 * .75 + .30), (zit + .10, klem - .22 * .8 + .20), (zit + .3, klem - .22 * .82 + .27)),
           rz=L((los, q['rz']), (stil[0], 0), (land, 10), (uit, 14), (zit, -6)), rx=L(*rxk), ry=L((los, -q['ry']), (los + .3, 0), (land, 4), (land + .3, -6), (land + .7, 5), (land + 1.2, -4), (uit, 0)),
           houding=[[los, dict(KLAAR, mond=[0, 1, .6], verr=1)], [stil[0] - .1, dict(SKI, L=[.46, -.26, 1.10], R=[-.46, -.26, 1.10], vL=[.16, -.05, .10], vR=[-.16, -.05, .10], mond=[0, .3, 1], verr=.5, kijk=[0, 0], **{'in': .2})],
                    [V['17'] - .40, dict(SKI, L=[.46, -.26, 1.10], R=[-.46, -.26, 1.10], vL=[.16, -.05, .10], vR=[-.16, -.05, .10], mond=[.2, 0, .1], verr=1, kijk=[0, -1], hoofd=[16, 0, 0], **{'in': .14})],
                    [V['17'] - .08, dict(SKI, L=[.40, -.36, 1.12], R=[-.40, -.36, 1.12], vL=[.16, -.05, .10], vR=[-.16, -.05, .10], mond=[.8, .2, 0], verr=1, frons=-1, kijk=[0, .1], hoofd=[-3, 0, 0], **{'in': .10})],
                    [stil[1] + .02, dict(SKI, L=[.42, -.3, 1.1], R=[-.42, -.3, 1.1], mond=[0, 1, 0], verr=1, frons=-1, **{'in': .12})], *spart,
                    [round(uit + .05, 2), dict(ZIT, ski=1, mond=[0, 0, .2], knip=1, **{'in': .3})], [round(zit + .1, 2), dict(ZIT, ski=1, rL=[-8, 0, 14], rR=[-8, 0, -14], mond=[0, .1, .9], verr=.6, knip=0, hoofd=[-4, 0, 0], **{'in': .12})]])
on = dict(uitrusting='ski', skien=dict(sk, los=los, gezicht=dict(mond=[0, .5, .9])), dan=dan, stem=stemrij('onkel', ids), wit=L((land, 0), (land + .1, .34)))
hoger = [(a, max(.8, (z_ + .25 - R.P.hoogte(f(b)[0])) * .92)) for (a, z_), (_, b) in zip(zp, baan)]
schrijf('s2', ids, duur, geluid=[[.05, 'skier', .5, los - .1], [los - .12, 'boing', .8], [los + .1, 'zoef', .6], [stil[1] + .02, 'fluit_neer', .7, land - stil[1] - .05], [land, 'plof', 1.7], [land + .02, 'dof', 1.], [uit + .08, 'pop', .8], [zit, 'dof', .9], [zit + .25, 'tring', .5]],
        lagen=[dict(soort='groep', piste=ps, wolk_over=False,
                    leden=dict(onkel=on, **{f'hoop{i}': dict(uitrusting='ding', vorm=dict(toon='bal'), van=round(land + .08, 2), x=round(xl + a, 2), y=round(yl + b, 2), z=round(-.62 * r, 2), maat=r, rz=40 * i) for i, (a, b, r) in enumerate(((-.46, .02, .34), (.44, .0, .38), (.02, -.30, .36), (-.66, -.2, .25), (.70, -.22, .22)))}),
                    camera=camera(R.P, [xl + .5, yl + 8.4, 1.7], [L((0, R.op(0)['x']), (los, q['x']), (land, xl)), L((0, 18), (los, 19.5), *[(a, f(b)[0]) for a, b in baan[2:]], (zit, yl + .4)), L((0, 1.5), (los, 1.9), *hoger[2:], (land + .5, .80))],
                                  L((0, 5.2), (los, 5.4), (stil[0], 5.2), (stil[0] + .35, 3.3), (stil[1], 3.1), (land - .1, 5.0), (land + .8, 3.8), (duur, 3.5)), schok=[[land, 8], [zit, 1.5]]),
                    stuif=[dict(t=los - .10, duur=.18, plek=[q['x'], q['y'], .1], v=[0, 2.5, 2.4], maat=1.1, n=30), dict(t=land - .04, duur=.10, plek=[xl, yl + .3, .1], v=[0, .8, 4.2], sprei=2.3, maat=1.5, n=120, leven=.8), dict(t=uit + .05, duur=.15, plek=[xl, yl + .1, .3], v=[0, 1.5, 3.4], sprei=1.6, maat=.8, n=45, leven=.7)]),
               bord('Blunder 1', 'de schans', .05, los + .1), bord('Resi geeft een 9', '', zit + .25, duur + 1), *ondertitels(ids, duur)])

# ================================================================ 3. het sneeuwkanon blaast hem opzij, hij bevriest, en de sneeuw valt van hem af
ids = ['06', '07']
yk = 22.
ps = dict(zaad=3, helling=.20, golf=.7, dingen=[['kanon', yk, 'links']], **BASIS)
zin(.30, '06')
sk = dict(van=[-.1, yk - 6.0 * (E('06') + .25)], snelheid=6.0, bocht=1.4, hoek=26, fase=.2, wolk=.8)
R = Rit(ps, sk, 14)
tk = round(R.tijd(yk - .1), 2)
q = R.op(tk)
xk = q['x'] - 1.75
ps['dingen'][0][2] = round(xk, 2)
st = tk + 1.15
zin(st + 1.15, '07')
af = E('07', .30)
duur = af + 1.55
ye, xe = q['y'] + 4.0, q['x'] + .75
ril = lambda t: 1 if st + .5 < t < af - .05 else 0
beef = [(st + .45 + i / 24, (1.6 if i % 2 else -1.6) * ril(st + .45 + i / 24)) for i in range(int((af - st - .4) * 24))]
kou = dict(SKI, mond=[.1, 0, .55], verr=.7, L=[.17, -.36, 1.14], R=[-.17, -.36, 1.14], hoofd=[4, 0, 0])
dan = dict(van=tk, slap=L((tk, 1), (st, .9), (st + .6, .3), (af, .7)), paniek=L((tk, 0), (tk + .12, 1), (st - .35, .9), (st - .05, 0)), x=L((tk, q['x']), (tk + .25, q['x'] + .45), (st, xe)), y=L((tk, q['y']), (tk + .3, q['y'] + 1.6), (st - .3, ye - .5), (st, ye)), z=L((tk, 0), (tk + .15, .28), (tk + .32, 0)),
           rz=L((tk, q['rz']), (tk + .3, 40), (tk + .65, -25), (st, 0), *beef, (af, 0)), rx=L((tk, q['rx']), (tk + .3, -8), (tk + .7, 18), (st, 0), (st + .2, 11)), ry=L((tk, -q['ry']), (tk + .18, 34), (tk + .5, -24), (tk + .85, 14), (st, -4), (st + .2, 0)),
           houding=[[tk, dict(KLAAR, mond=[1, 0, 0], verr=1, knip=1)], [st - .1, dict(kou, knip=1, **{'in': .25})], [st + .75, dict(kou, knip=0, **{'in': .06})], [st + .95, dict(kou, knip=1, **{'in': .05})], [st + 1.05, dict(kou, knip=0, **{'in': .05})],
                    [af + .02, dict(kou, knip=1, mond=[.9, 0, 0], **{'in': .06})], [af + .40, dict(SKI, L=[.40, -.24, 1.0], R=[-.40, -.24, 1.0], mond=[0, .1, .9], verr=1, knip=0, hoofd=[2, 6, 0], **{'in': .2})]])
on = dict(uitrusting='ski', skien=dict(sk, los=tk, gezicht=[[0, LACH], [tk - .22, dict(mond=[1, 0, 0], verr=1, knip=0)]]), dan=dan, stem=stemrij('onkel', ids), wit=L((0, 0), (tk - .05, 0), (tk + .28, .97), (af + .18, .97), (af + .34, .22)))
schrijf('s3', ids, duur, geluid=[[.05, 'skier', .4, 1.2], [tk - .30, 'klak', .7], [tk - .22, 'kanon', 1.3, 1.5], [st - .3, 'skier', .6, .5], [st + .5, 'bibber', .55, af - st - .55], [af, 'dof', 1.3], [af + .06, 'plof', .7], [af + .45, 'tring', .5]],
        lagen=[dict(soort='groep', piste=ps, leden=dict(onkel=on), wolk_over=True,
                    camera=camera(R.P, [xe, ye + 7.6, 1.9], [L(*[(tk * a / 12, R.op(tk * a / 12)['x'] * (1 - a / 12) + (xk + 1.45) * a / 12) for a in range(13)], (tk + .5, xk + 2.0), (st, xe)), L((0, yk - 3), (tk, yk), (st, ye)), L((0, 1.5), (tk, 1.5), (st + .5, 1.12))],
                                  L((0, 6.8), (tk, 6.0), (st + .5, 4.2), (af, 3.5), (duur, 3.4)), schok=[[tk - .1, 3], [af + .05, 1.5]]),
                    stuif=[dict(t=tk - .25, duur=1.3, plek=[xk + .75, yk + .1, 1.75], v=[8.5, .8, -.6], sprei=.45, maat=.95, n=230, leven=.6), dict(t=st - .35, duur=.4, plek=[xe, ye + .1, .1], v=[1.4, 1.6, 1.6], maat=.8, n=40, leven=.7),
                           dict(t=af, duur=.12, plek=[xe, ye + .1, 1.0], v=[0, .5, .4], sprei=1.3, maat=.9, n=90, leven=.7)]),
               bord('Blunder 2', 'het sneeuwkanon', .05, tk - .35), bord('Resi geeft een 8', '', af + .45, duur + 1), *ondertitels(ids, duur)])

# ================================================================ 4. de plas: het lijkt te lukken ... en dan zakt hij in stapjes weg
ids = ['08', '09']
yp = 26.
ps = dict(zaad=6, helling=.13, golf=.35, plas=[[0, yp + .3, 2.9, 4.2]], **BASIS)
P = Pi.Piste(ps)
ps['plas'][0][0] = round(float(P.midden(yp)), 2)
zin(.25, '08')
rand = yp - 3.6
sk = dict(van=[0, rand - 6.6 * (E('08') + .25)], snelheid=6.6, bocht=1.6, hoek=12, fase=.1, wolk=.5, diep=1.3)
R = Rit(ps, sk, 12)
los = round(R.tijd(rand), 2)
q = R.op(los)
stil = round(los + .95, 2)
xp = ps['plas'][0][0]
ps['plas'][0].append([stil, xp, yp])
g1, g2, g3 = stil + 1.0, stil + 1.42, stil + 1.84
zin(g3 + .55, '09')
weg = E('09', .28)
duur = weg + 1.35
dan = dict(van=los, slap=L((los, 1), (stil + .5, 1), (g1, .8)), paniek=L((los, 0), (los + .15, .8), (stil - .2, .7), (stil + .1, 0)), x=L((los, q['x']), (stil, xp)), y=L((los, q['y']), (los + .2, q['y'] + 1.3), (los + .5, q['y'] + 2.7), (stil - .1, yp), (stil + .12, yp + .03)),
           z=L((los, 0), (los + .12, .22), (los + .30, -.06), (los + .48, .10), (los + .66, -.08), (stil, -.10), (g1, -.10), (g1 + .16, -.40), (g1 + .30, -.36), (g2, -.37), (g2 + .16, -.66), (g2 + .30, -.62), (g3, -.63), (g3 + .18, -.99), (g3 + .34, -.94), (weg, -.96), (weg + .30, -1.50), (weg + .5, -1.45), (duur, -1.47)),
           rz=L((los, q['rz']), (los + .4, -12), (stil, 0)), rx=L((los, q['rx']), (los + .25, -14), (stil - .15, 26), (stil + .15, -7), (stil + .4, 2), (g1, 0)), ry=L((los, -q['ry']), (los + .3, 16), (los + .6, -13), (stil, 5), (g1, 0), (g1 + .3, 5), (g2 + .3, -5), (g3 + .3, 0)),
           houding=[[los, dict(KLAAR, mond=[0, .8, .7], verr=1)], [stil - .1, dict(SKI, L=[.46, -.30, 1.06], R=[-.46, -.30, 1.06], mond=[.5, 0, .2], verr=1, kijk=[0, 0], **{'in': .15})], [stil + .35, dict(SKI, L=[.42, -.34, 1.10], R=[-.42, -.34, 1.10], mond=[0, .3, 1], verr=.4, kijk=[0, 0], hoofd=[-5, 5, 0], **{'in': .15})],
                    [g1 + .02, dict(SKI, L=[.46, -.36, 1.20], R=[-.46, -.36, 1.20], mond=[1, .1, 0], verr=1, kijk=[0, -1], hoofd=[14, 0, 0], **{'in': .10})], [g2 + .02, dict(SKI, L=[.46, -.36, 1.24], R=[-.46, -.36, 1.24], mond=[.6, .5, 0], verr=1, frons=-1, kijk=[0, 0], hoofd=[-4, 0, 0], **{'in': .10})],
                    [g3 + .05, dict(SKI, L=[.40, -.40, 1.26], R=[-.40, -.40, 1.26], mond=[0, 0, 0], verr=0, knip=.45, kijk=[0, 0], hoofd=[-6, 0, 0], **{'in': .10})], [weg + .02, dict(SKI, L=[.40, -.40, 1.26], R=[-.40, -.40, 1.26], mond=[1, 0, 0], verr=1, knip=0, kijk=[0, 0], **{'in': .06})],
                    [weg + .62, dict(SKI, L=[.40, -.40, 1.26], R=[-.40, -.40, 1.26], mond=[1, 0, 0], verr=1, knip=0, kijk=[-1, .2], **{'in': .1})], [weg + .95, dict(SKI, L=[.40, -.40, 1.26], R=[-.40, -.40, 1.26], mond=[1, 0, 0], verr=1, knip=0, kijk=[1, .2], **{'in': .1})]])
on = dict(uitrusting='ski', skien=dict(sk, los=los, gezicht=dict(mond=[0, .3, .9])), dan=dan, stem=stemrij('onkel', ids))
spat = [dict(t=los, duur=.75, volg='onkel', punt=.05, plek=[.45 * k, .3, 0], v=[2.6 * k, 1.6, 3.2], maat=.55, n=85, sprei=.9, leven=.75, water=True) for k in (-1, 1)] + [dict(t=g + .02, duur=.10, plek=[xp, yp + .1, .05], v=[0, .4, 1.9], maat=.35, n=26, sprei=1.1, leven=.6, water=True) for g in (g1, g2, g3, weg)]
schrijf('s4', ids, duur, geluid=[[.05, 'skier', .5, los - .1], [los - .02, 'plons', 1.3], [los + .45, 'zoef', .5], *[[g, 'blub', .8, .32] for g in (g1, g2, g3)], [weg, 'blub', 1., 1.2], [weg + .3, 'tring', .5]],
        lagen=[dict(soort='groep', piste=ps, leden=dict(onkel=on),
                    camera=camera(P, [xp + .4, yp + 9.4, 2.3], [L(*[(a / 4, R.op(a / 4)['x'] * .85 + xp * .15) for a in range(int(los * 4))], (stil, xp)), L((0, yp - 11), (los, yp - 2), (stil, yp)), L((0, .9), (stil + .5, .9), (g3 + .3, .55), (weg + .4, .25))], L((0, 5.0), (los, 5.0), (stil, 4.4), (g3 + .4, 3.0), (weg, 2.8), (weg + .6, 2.3)), schok=[[los + .05, 4]]), stuif=spat),
               bord('Blunder 3', 'de smeltwaterplas', .05, los - .05), bord('Resi geeft een 7', '', weg + .3, duur + 1), *ondertitels(ids, duur, y=.84)])

# ================================================================ 5. de ski's gaan alleen verder, en hij glijdt erachteraan
ids = ['10', '11']
ps = dict(zaad=8, helling=.20, golf=.6, **BASIS)
sk = dict(van=[-.3, 2.5], snelheid=6.8, bocht=1.25, hoek=40, fase=.4, stop=1.7, stopkant='R')
R = Rit(ps, sk, 14)
zin(2.75, '10')
los = E('10', .15)
q = R.op(los)
wip = los + .75                                                              # zolang staat hij te zwaaien
zit = round(wip + .36, 2)
zin(zit + .45, '11')
glij = max(E('11', -.35), zit + 1.2)
duur = glij + 1.35
xo, yo = q['x'], q['y']
rz_ = q['rz']
helt = math.degrees(math.atan(.20))
dan = dict(van=los, slap=L((los, .5), (wip, 1), (zit + .6, 1), (glij, .8)), paniek=L((los, 0), (los + .15, .7), (wip, 1), (zit - .05, .8), (zit + .05, 0), (glij, 0), (glij + .3, .9)), x=L((los, xo), (zit, xo - .20)), y=L((los, yo), (wip, yo), (zit, yo - .20), (glij, yo - .15), *[(glij + .1 * i, yo - .15 + .5 * 9.5 * (.1 * i) ** 2) for i in range(1, 15)]),
           z=L((los, 0), (wip, .02), (wip + .15, .10), (zit - .02, -.50), (zit + .13, -.20), (zit + .28, -.49), (zit + .38, -.40), (zit + .48, -.46)),
           rz=L((los, rz_), (wip - .2, rz_), (zit, 10), (glij, 0)), rx=L((los, 0), (los + .2, 9), (los + .42, -11), (los + .62, 7), (wip, -10), (zit, -26), (zit + .14, 8), (zit + .35, -8), (zit + .6, -4), (glij, -2), (glij + .3, -14)), ry=L((los, 0), (los + .3, 5), (los + .55, -6), (wip, 3), (zit, 0)),
           houding=[[los, dict(KLAAR, mond=[1, 0, 0], verr=1)], [wip, dict(ZIT, ski=1, mond=[0, 1, 0], verr=1, frons=-1, **{'in': .3})], [zit, dict(ZIT, mond=[0, .3, 0], knip=1, **{'in': .05})], [zit + .30, dict(ZIT, mond=[1, 0, 0], verr=1, knip=0, kijk=[.2, -.8], hoofd=[10, 0, 0], **{'in': .1})],
                    [V['11'] - .05, dict(ZIT, L=[.44, -.34, 1.10], mond=[0, .5, 0], verr=1, frons=-1, kijk=[.1, -.2], **{'in': .15})], [glij, dict(ZIT, L=[.42, -.30, 1.05], R=[-.42, -.30, 1.05], mond=[0, 1, 0], verr=1, frons=-1, kijk=[0, 0], **{'in': .15})]])


def losse(kant, vx, wacht):
    t0, y0 = zit - .02, yo + .1
    K = [(t0, y0)] + [(t0 + .10 * i, y0 + .5 * 2.6 * max(0, .1 * i - wacht) ** 2 + .9 * (.1 * i)) for i in range(1, 32)]
    return dict(uitrusting='ding', vorm=dict(toon='ski'), van=round(t0, 2), x=L((t0, xo + kant * .16), (t0 + .3, xo + kant * .34), (t0 + 3.1, xo + kant * .34 + vx * 1.8)), y=L(*K), z=L((t0, .20), (t0 + .10, .42 + .08 * kant), (t0 + .27, .03), (t0 + .36, .12), (t0 + .46, .03)),
                rz=L((t0, 0), (t0 + .15, 24 * kant), (t0 + .5, -6 * kant), (t0 + 3., math.degrees(math.atan(vx * .2)))), rx=L((t0, -25), (t0 + .15, 20 * kant), (t0 + .3, helt)))


on = dict(uitrusting='ski', skien=dict(sk, los=los, gezicht=[[0, LACH], [2.5, dict(mond=[0, .2, .9], hoofd=[-6, 0, 0], knip=.5)]]), dan=dan, stem=stemrij('onkel', ids))
yv = L(*[(a, b) for a, b in dan['y']['lijn']])
schrijf('s5', ids, duur, geluid=[[.05, 'skier', .5, .8], [.85, 'skier', .5, .8], [1.65, 'skier', 1., .8], [los + .05, 'zoef', .4, .35], [los + .42, 'zoef', .4, .35], [wip - .02, 'fluit_neer', .6, .40], [zit, 'plof', 1.4], [zit + .02, 'klak', 1.], [zit + .22, 'klak', .7], [zit + .28, 'dof', .7], [glij, 'fluit_op', .5, .9], [glij + .15, 'skier', .8, 1.], [zit + 1.0, 'tring', .4]],
        lagen=[dict(soort='groep', piste=ps, leden=dict(onkel=on, skil=losse(1, .5, .15), skir=losse(-1, -.25, .40)),
                    camera=camera(R.P, [xo + 1.5, yo + 7.6, 2.0], [L(*[(a / 4, R.op(a / 4)['x']) for a in range(8)], (2.2, xo)), L((0, yo - 8), (2.0, yo), (zit + .5, yo + .3), (duur, yo + .6)), L((0, 1.1), (2.5, 1.05), (zit, .85))], L((0, 5.2), (2.2, 4.4), (los, 3.9), (zit + .4, 3.9)), schok=[[zit, 5]]),
                    stuif=[dict(t=zit - .04, duur=.10, plek=[xo - .2, yo - .2, .08], v=[0, .6, 2.6], sprei=1.8, maat=.9, n=60, leven=.7), dict(t=glij + .1, duur=1., volg='onkel', punt=.45, v=[0, -.6, 1.4], maat=.6, n=70, sprei=1., leven=.6)]),
               bord('Blunder 4', 'zo remt een prof', .05, 2.6), bord('De ski\'s krijgen een 10', '', zit + 1.0, duur + 1), *ondertitels(ids, duur)])

# ================================================================ 6. de sneeuwbal: struikelen, rollen, uit elkaar spatten, en dan draait alles
ids = ['16', '12', '13']
ps = dict(zaad=11, helling=.24, golf=.7, **BASIS)
sk = dict(van=[0, 0], snelheid=6.6, bocht=1.25, hoek=38, fase=.1)
R = Rit(ps, sk, 16)
los = 1.55
q = R.op(los)
zin(los - .05, '16')
zin(E('16', .30), '12')
zin(E('12', .10), '13')
pats = T('13', 'Mir', -.10)
duur = E('13', .75)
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
on = dict(uitrusting='ski', skien=dict(sk, los=los, gezicht=LACH), dan=dan, stem=stemrij('onkel', ids), wit=L((los + .3, 0), (los + 1.6, .40), (pats, .45)))
balk = dict(uitrusting='ding', vorm=dict(toon='bal'), dan=dict(van=0, spil=0, x=dan['x'], y=dan['y'], rx=dan['rx'], rz=0, zspil=L(*zip(tt, zb))), van=round(los + .42, 2), tot=round(pats, 2), maat=L((los + .42, .10), (los + .60, Rb(los + .6)), *[(t_, Rb(t_)) for t_ in tt if t_ > los + .7]))
brok = {}
for i, (vx, vz_, r_) in enumerate(((-2.2, 3.4, .20), (2.4, 3.1, .22), (-1.1, 4.3, .15), (1.0, 4.7, .16), (-3.2, 2.2, .13), (3.3, 2.0, .12))):
    K = [i_ / 12 for i_ in range(14)]
    zz = [max(-.45 * r_, Rb(pats) + vz_ * a - 4.9 * a * a) for a in K]
    stop_ = next((a for a, z_ in zip(K, zz) if z_ < 0), 1.)
    brok[f'brok{i}'] = dict(uitrusting='ding', vorm=dict(toon='bal'), van=round(pats, 2), maat=r_, x=L(*[(pats + a, xb[-1] + vx * min(a, stop_)) for a in K]), y=L(*[(pats + a, yb[-1] + (2.2 + .3 * i) * min(a, stop_)) for a in K]), z=L(*[(pats + a, z_) for a, z_ in zip(K, zz)]), rz=30 * i)
schrijf('s6', ids, duur, geluid=[[.05, 'skier', .5, .75], [.8, 'skier', .5, .75], [los + .05, 'boing', .7], [los + .45, 'dof', .9], *[[los + .5 + .604 * k, 'dof', .8 - .12 * k] for k in range(1, 4) if los + .5 + .604 * k < pats], [pats, 'plof', 1.7], [pats + .42, 'dof', 1.], [pats + .7, 'vogels', .45, duur - pats - .75], [E('13', .15), 'tring', .5]],
        lagen=[dict(soort='groep', piste=ps, leden=dict(onkel=on, bal=balk, **brok),
                    camera=dict(volg='onkel', kant='voor', afstand=L((0, 7.6), (los, 6.8), (pats, 6.4), (duur, 5.6)), hoog=2.0, hoogte=L((0, 5.0), (los, 4.8), (pats, 4.5), (pats + .8, 3.5)), kijk=L((0, 1.0), (pats + .3, .95)), rust=.5, tril=.8, schok=[[los + .45, 3], [pats, 6], [pats + .42, 2]]),
                    stuif=[dict(t=los + .05, duur=.35, volg='onkel', punt=.1, v=[0, 1.8, 2.8], maat=1.0, n=60, sprei=1.4, leven=.7), dict(t=los + .5, duur=pats - los - .5, volg='onkel', punt=.75, plek=[0, -.3, -.55], v=[0, 1.6, 1.4], maat=.6, n=int(34 * (pats - los - .5)), sprei=.9, leven=.7), dict(t=pats - .02, duur=.08, volg='onkel', punt=.75, v=[0, 1.5, 2.2], sprei=2.8, maat=1.1, n=110, leven=.7)]),
               bord('Blunder 5', 'de sneeuwbal', .05, los + .2), bord('Resi geeft een 9,5', '', E('13', .15), duur + 1), *ondertitels(ids, duur)])

# ================================================================ 7. Resi kan het wel, en Onkel valt om terwijl hij stilstaat
ids = ['14', '15a', '15b']
ps = dict(zaad=1, helling=.17, golf=.5, **BASIS)
yr = 24.
sk = dict(van=[-.75, yr - 11.2], snelheid=5.4, bocht=.95, hoek=30, fase=.75, stop=1.40, stopkant='R', wolk=.9, gezicht=[[0, dict(mond=[0, .3, .9], sjaal=1)], [2.4, dict(mond=[0, .3, .9], sjaal=1, L=[.36, -.14, .98], R=[-.36, -.14, .98])]])
R = Rit(ps, sk, 14, .93)
q = R.op(3.4)
zin(.35, '14')
zin(max(E('14', .25), 2.4), '15a')
om = E('15a', .30)                                                          # hier begint hij te wankelen
plof = om + 1.30
zin(plof + .62, '15b')
duur = E('15b', 1.5)
xo, yo = q['x'] + 1.30, q['y'] - 1.25
sk['gezicht'].append([round(om + .2, 2), dict(mond=[.8, 0, 0], verr=1, sjaal=1, hoofd=[0, 0, 14], kijk=[1, 0])])
for i in range(5):
    sk['gezicht'].append([round(plof + .25 + .16 * i, 2), dict(mond=[0, 1, .9], knip=1, sjaal=1, rek=1.03 if i % 2 else .96, hoofd=[-10 if i % 2 else 5, 0, 0], L=[.14, -.34, 1.02], R=[-.14, -.34, 1.02])])
re = dict(uitrusting='resi', skien=sk, stem=stemrij('resi', ids))
staat = lambda **k: dict(ski=1, L=[.40, -.24, 1.00], R=[-.40, -.24, 1.00], sL=[10, 0, 0], sR=[10, 0, 0], **k)
rug = round(math.degrees(math.atan(.17)), 1)
g0 = R.P.hoogte(yo)
val7 = [(0, rug), (om, rug), (om + .16, -10), (om + .38, 15), (om + .56, -3), (om + .74, 20), (om + .92, 32), (om + 1.10, 55), (plof, 96), (plof + .13, 86), (plof + .26, 94), (plof + .5, 92)]      # hij valt voorover als een boom
rx7 = lambda t: float(Pi.lijn(L(*val7), t))
tv = [i / 24 for i in range(int(om * 24), int((plof + .7) * 24))]
hup7 = lambda t: .20 * max(0, math.sin((t - plof) / .26 * math.pi)) if plof < t < plof + .26 else 0
y7 = lambda t: yo + .75 * (math.sin(math.radians(max(rug, rx7(t)))) - math.sin(math.radians(rug)))
hoog7 = lambda t: R.P.hoogte(y7(t)) + max(STEUN(rx7(t)) - .08 * min(1, max(0, (rx7(t) - 60) / 30)), .20) + hup7(t)
voet = lambda a: dict(rL=[-a, 0, 6], rR=[-a, 0, -6])
OPKIJK = dict(ski=1, L=[.40, -.30, 1.42], R=[-.40, -.30, 1.42], hoofd=[-52, 0, 0], romp=[-16, 0, 0], **voet(82))
dan = dict(van=0, spil=.75, slap=L((0, .5), (om, .7), (plof - .2, .5), (plof, 1), (plof + .8, .35)), paniek=L((om, 0), (om + .1, .9), (om + .85, .9), (om + 1.05, 0)), x=xo, y=L((0, yo), *[(t_, y7(t_)) for t_ in tv]), zspil=L((0, hoog7(0)), *[(t_, hoog7(t_)) for t_ in tv]),
           rz=L((0, -8), (V['15a'], 6), (om, 0)), rx=L(*val7), ry=L((0, 0), (om, 0), (om + .2, 7), (om + .45, -8), (om + .8, 4), (plof, 0)),
           houding=[[0, staat(mond=[.2, 0, .5], hoofd=[0, 0, -16], kijk=[-.8, 0])], [V['15a'] - .15, staat(mond=[0, .4, .8], hoofd=[-5, 0, 0], kijk=[0, 0], verr=.4)], [om + .02, dict(staat(mond=[1, 0, 0], verr=1, kijk=[0, -.6]), **{'in': .12})],
                    [om + .84, dict(SKI, L=[.34, -.06, .92], R=[-.34, -.06, .92], mond=[.5, 0, 0], verr=1, knip=0, kijk=[0, 0], hoofd=[-14, 0, 0], **voet(40), **{'in': .2})], [plof - .16, dict(SKI, L=[.42, -.20, 1.05], R=[-.42, -.20, 1.05], mond=[0, 1, 0], verr=1, knip=1, **voet(85), **{'in': .15})],
                    [plof + .34, dict(OPKIJK, mond=[0, 0, .3], knip=1, **{'in': .22})], [plof + .54, dict(OPKIJK, mond=[0, .3, .9], verr=.6, knip=0, **{'in': .08})]]
           + [[round(plof + .75 + .20 * i, 2), dict(OPKIJK, L=[.40 + (.08 if i % 2 else -.04), -.36, 1.44], mond=[0, .3, .9], verr=.6, knip=[1, 0] if i > 5 else 0, **{'in': .2})] for i in range(9)])
on = dict(uitrusting='ski', dan=dan, houding=dan['houding'], stem=stemrij('onkel', ids), wit=L((0, .22), (plof - .05, .22), (plof + .1, .42)))
xc = (q['x'] + xo) / 2 + .15
schrijf('s7', ids, duur, geluid=[[.0, 'skier', .4, .7], [.7, 'skier', .4, .6], [1.4, 'skier', .8, .6], [om + .05, 'zoef', .4, .35], [om + .35, 'zoef', .4, .3], [om + .80, 'fluit_neer', .55, .46], [plof, 'plof', 1.7], [plof + .26, 'dof', .7], [plof + .34, 'pop', .5]],
        lagen=[dict(soort='groep', piste=ps, leden=dict(resi=re, onkel=on),
                    camera=camera(R.P, [xc, yo + 9.0, 1.9], [L((0, xc), (om, xc - .05), (plof, xc + .10)), L((0, yo - 1), (2.2, yo)), L((om, 1.05), (plof, .80))], L((0, 5.5), (2.4, 5.2), (om, 5.0), (plof, 4.7), (duur, 4.4)), schok=[[plof, 6]]),
                    stuif=[dict(t=plof - .04, duur=.10, plek=[xo, yo + .9, .1], v=[0, .6, 3.0], sprei=2.0, maat=1.0, n=80, leven=.75)]),
               bord('Welke blunder wint?', 'Schrijf het in de reacties', E('15b', .1), duur + 1), *ondertitels(ids, duur)])

start, s_ = [], 0.
for d_ in duren:
    start.append(s_)
    s_ += d_ - .06
json.dump(dict(scenes=scenes, overgang=.06, muziek=dict(bestand='../../muziek/stubenlichtlied.mp3', volume=.17, uitvloeien=1.2), wind=[]), open(f'{M}/film.json', 'w'), indent=1)
print(f'{len(scenes)} scenes, {s_:.1f} s', {s['bestand'][:-5]: round(d, 1) for s, d in zip(scenes, duren)})
