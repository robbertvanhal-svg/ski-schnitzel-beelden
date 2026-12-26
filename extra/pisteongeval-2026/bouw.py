"""Film: wat doe je als je een ongeval op de piste ziet? Onkel Wiener helpt een gewonde skier en doet elke stap voor. Schrijft s01..s12.json en film.json.
Alle figuren staan in een laag "groep" (animatie-studio/groep.py): een echte ruimte in meters, zodat hij de gewonde aanraakt, omdraait en toedekt.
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
WIE = ('onkel', 'resi', 'skier')
W, V = {}, {}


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


def heeft(n):
    return os.path.exists(f'{M}/stem/{n}.mp3')


def stemrij(wie, ids):
    return [dict(bestand=f'stem/{n}.mp3', van=V[n], woorden=f'stem/{n}.json') for n in ids if heeft(n) and Z[n]['wie'] == wie]


def lijn(*K):
    return dict(lijn=[[round(t, 2), round(x, 3)] for t, x in K])


def H(rij):
    uit = [[round(t, 2), dict(basis=h) if isinstance(h, str) else dict(h)] for t, h in sorted(rij, key=lambda x: x[0])]
    uit[0][0] = 0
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


def bord(kop, tekst, van, tot, **k):
    return dict(soort='bord', kop=kop, tekst=tekst, **{**dict(x=.5, y=.125, breedte=.76, touw=True), **k}, van=round(van, 2), tot=round(tot, 2))


def shot(van, tot=None, zoom=1., x=.5, y=.5, naar=None):
    s = dict(van=round(max(0, van), 2), zoom=zoom, x=x, y=y)
    if naar:
        s.update(naar=naar, tot=round(tot, 2))
    return s


def laag(van, tot=None, zoom=1.1, x=.5, naar=None, bodem=.73):
    """Shot van iemand in de sneeuw: de onderkant van de gewonde blijft net boven de ondertitel."""
    return shot(van, tot, zoom, x, round(.735 - (bodem - .5) / max(zoom, naar or 0), 3), naar)


def schrijf(naam, ids, duur, **spec):
    spec = dict(formaat='reel', duur=round(duur, 2), stijl='jaren50', vloeiend=True, crf=14, maat=False, **spec)
    json.dump(spec, open(f'{M}/{naam}.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    s = dict(bestand=f'{naam}.json')
    G = [z for w in WIE for z in stemrij(w, ids)]
    if G:                                                              # alle stemmen van deze scene in een wav, voor plak.py
        F = [f"[{i}:a]aresample=48000,adelay={int(g['van'] * 1000)}:all=1[a{i}]" for i, g in enumerate(G)]
        F.append(''.join(f'[a{i}]' for i in range(len(G))) + f'amix={len(G)}:normalize=0,apad[a]')
        c = ['ffmpeg', '-v', 'error', '-y']
        for g in G:
            c += ['-i', f"{M}/{g['bestand']}"]
        subprocess.run(c + ['-filter_complex', ';'.join(F), '-map', '[a]', '-t', f'{duur:.3f}', '-ac', '1', f'{M}/stem/{naam}.wav'], check=True)
        s['stem'] = f'stem/{naam}.wav'
    scenes.append(s)


# ---------------------------------------------------------------- de ruimte: meters, x naar rechts, y naar de kijker, z omhoog
OOG, KIJK_Z, HOOGTE = (0, 9, 2.7), 1.05, 4.9


def cam(hoogte=HOOGTE, z=KIJK_Z, oog=OOG):
    return dict(oog=list(oog), doel=[0, 0, z], hoogte=hoogte)


def grond(y):
    """Hoogte van de sneeuw ver achter: zo ingezakt dat de figuren op de getekende piste staan."""
    a, b = (3, 0), (12, -1.02)
    return 0. if y > -a[0] else b[1] * (((-y - a[0]) / (b[0] - a[0])) ** 1.25)


def scherm(x, y, z, c=None):
    """Punt in de ruimte -> plek in beeld (0..1)."""
    c = c or cam()
    ex, ey, ez = c['oog']
    d = [0 - ex, 0 - ey, c['doel'][2] - ez]
    n = math.hypot(d[1], d[2])
    fy, fz = d[1] / n, d[2] / n
    py, pz = y - ey, z - ez
    diep, op = py * fy + pz * fz, pz * -fy + py * fz
    f = n / c['hoogte']
    return .5 + (x - ex) / diep * f * 1920 / 1080, .5 - op / diep * f


def groep(leden, van=None, tot=None, c=None):
    g = dict(soort='groep', camera=c or cam(), leden={n: l for n, l in leden.items() if l})
    if van is not None:
        g['van'] = round(van, 2)
    if tot is not None:
        g['tot'] = round(tot, 2)
    return g


def lid(uitrusting, houding, x=0., y=0., ids=(), wie=None, kijk=(), acties=(), raak=(), zaad=1, pas=.42, sim=True, **k):
    """Een figuur. kijk = [(tijd, x in meters of None)]; raak = [(van, tot, hand, doel)]."""
    l = dict(uitrusting=uitrusting, x=x, y=y, houding=H(houding), **k)
    if sim:
        l['beweging'] = dict(zaad=zaad, pas=pas, aandacht=[[0, None]] + [[round(t, 2), None if q is None else round(q / 3.2, 3)] for t, q in kijk],
                             acties=[[round(t, 2), n, m] for t, n, m in acties])
    if raak:
        l['raak'] = [[round(a, 2), round(b, 2), h, d] for a, b, h, d in raak]
    if wie:
        s = stemrij(wie, ids)
        if s:
            l['stem'] = s
    return l


onkel = lambda houding, *a, **k: lid('ski', houding, *a, wie='onkel', **k)
resi = lambda houding, *a, **k: lid('resi', [[t, {**(dict(basis=h) if isinstance(h, str) else h), 'sjaal': 1}] for t, h in houding], *a, wie='resi', zaad=2, **k)
aan = lambda wie, *punt: dict(lid=wie, punt=list(punt))


def ski(kant, **k):
    """Losse ski. rx = -90 zet hem met de punt omhoog."""
    return dict(uitrusting='ski', alleen=[f'P ski.{kant}'], vorm=dict(ski=1), **k)


def ding3(toon, vorm=None, **k):
    return dict(uitrusting='ding', vorm=dict(toon=toon, **(vorm or {})), **k)


# ---------------------------------------------------------------- houdingen
LACH, ERNST, ZORG = [0, 0, 1], [.12, 0, 0], dict(frons=-1, mond=[.15, 0, 0])
LOS = dict(L=[.36, -.12, .93], R=[-.36, -.12, .93])
los = lambda **k: {**LOS, 'mond': ERNST, **k}
praat = lambda **k: {**dict(L=[.36, -.36, 1.10], R=[-.36, -.34, 1.04], mond=[0, .5, 0]), **k}
SKIET = dict(ski=1, heup=[0, .02, -.12], romp=[22, 0, 0], L=[.42, -.34, .95], R=[-.42, -.34, .95], hoofd=[-14, 0, 0])
HURK = dict(heup=[0, .10, -.42], romp=[26, 0, 0], hoofd=[-14, 0, 0], vL=[.24, .05, .2], vR=[-.24, .05, .2], L=[.30, -.36, .86], R=[-.30, -.36, .86], mond=ERNST, kijk=[0, -.7])
hurk = lambda romp=26, hoofd=-14, zij=0, **k: {**HURK, 'romp': [romp, 0, 0], 'hoofd': [hoofd, 0, zij], **k}
naarvoor = lambda **k: hurk(20, -12, kijk=[0, 0], **k)                 # gehurkt, maar hij praat tegen de kijker
LIGT = dict(L=[.36, -.02, .80], R=[-.36, -.02, .80])                    # plat op de rug
BEWUSTELOOS = dict(LIGT, knip=1, mond=[.2, 0, 0])
WENK = [dict(L=[.36, -.36, 1.34], R=[-.36, -.36, 1.34], frons=-.5, mond=[0, .3, .2]), dict(L=[.33, -.42, 1.14], R=[-.33, -.42, 1.14], frons=-.5, mond=[0, .3, .2])]


def wenken(t0, t1, stap=.62):
    """Langzaam! Met twee gebogen armen op en neer."""
    return [[t0 + i * stap, WENK[i % 2]] for i in range(int((t1 - t0) / stap) + 1)]


def gewonde(houding, x=.85, y=.12, z=.21, rol=0, richting=0, helm=0, **k):
    h = [[t, dict(q, **(dict(helm=1, bril=1) if helm else {}))] for t, q in houding]
    k.setdefault('adem', 1)
    return dict(uitrusting='skier', x=x, y=y, z=z, houding=H(h), lig=dict(rol=rol, richting=richting), **k)


def kruis(x, y):
    """De twee gekruiste ski's in de sneeuw, boven de plek van het ongeval."""
    z = grond(y)
    return dict(kruis1=ski('L', x=x - .08, y=y, z=round(z + .52, 3), rx=-90, ry=20, grond=round(z, 3)), kruis2=ski('R', x=x + .08, y=round(y - .05, 2), z=round(z + .52, 3), rx=-90, ry=-20, grond=round(z, 3)))


def boven(duur, x=.95, y=-6.4):
    """Verderop: Resi waarschuwt bij de gekruiste ski's."""
    z = round(grond(y - .5), 3)
    return dict(**kruis(x, y), resi=dict(resi(wenken(0, duur, .7), x + .80, y - .5, pas=.5), z=z, grond=z))


def spat(t, x, y, z, richting, n=16, zaad=1):
    """Opspattende sneeuw bij het remmen."""
    r, uit = random.Random(zaad), []
    for _ in range(n):
        vx, vz, d, t0 = richting * r.uniform(.3, 1.7), r.uniform(.8, 2.4), r.uniform(.45, .75), t + r.uniform(0, .38)
        P = [scherm(x + vx * q, y, z + max(0, vz * q - 4.4 * q * q)) for q in [d * i / 6 for i in range(7)]]
        uit.append(dict(soort='ding', naam='sneeuwbal', x=lijn(*((t0 + d * i / 6, p[0]) for i, p in enumerate(P))), y=lijn(*((t0 + d * i / 6, p[1]) for i, p in enumerate(P))),
                        breedte=round(r.uniform(.012, .034), 3), van=round(t0, 2), tot=round(t0 + d, 2), belicht=False))
    return uit


LICHT = dict(x=.72, y=.35, straal=.95, flakker=False, kleur=[255, 214, 165], diepte=.16, sterkte=.24)
PISTE, BOS = dict(naam='ongeval_piste', zoom=1.), dict(naam='ongeval_bos', zoom=1.)
scenes, KF = [], {}

# ================================================================ 1. een mooie dag, en dan ligt er iemand
ids = ['01', '02']
t = zin(0, '01', .70)
halt = zin(t, '02', .55) and V['02']
snij = T('02', 'Da', -.12)
duur = E('02') + 1.1
# de afdaling: echt skiën op de nieuwe piste (piste.py en skien.py); bij "Halt!" zet hij zijn ski's dwars
SCHREEUW = dict(mond=[.5, .3, 0], verr=1)
op_piste = lambda wie, wanneer, **k: dict(uitrusting=dict(onkel='ski').get(wie, wie), stem=stemrij(wie, ids), skien=dict(dict(snelheid=6.4, bocht=1.5, stop=round(wanneer, 2), gezicht=[[0, dict(mond=LACH)], [round(halt - .05, 2), SCHREEUW]]), **k))
g1 = groep(dict(resi=op_piste('resi', halt + .02, van=[-1.0, -3.3], hoek=41, fase=.45, wolk=.8, diep=.7, stopkant='R',
                             gezicht=[[0, dict(mond=[0, .2, .8], sjaal=1)], [round(halt + .1, 2), dict(SCHREEUW, sjaal=1)]]),
                onkel=op_piste('onkel', halt - .08, van=[.25, 0], hoek=43, fase=.55, stopkant='R')),
           None, snij, dict(volg='onkel', kant='voor', afstand=lijn((0, 8.6), (3.4, 6.0), (snij, 5.4)), hoog=2.2, hoogte=5.9, kijk=.58))
g1['piste'] = dict(zaad=1)
SCHRIKT = dict(ski=1, heup=[0, .02, -.10], romp=[20, 0, 0], hoofd=[-4, 0, 0], L=[.34, -.42, 1.06], R=[-.36, -.24, .98], mond=[.5, .3, 0], verr=1, kijk=[0, -.6])
yo, yre = -4.4, -5.0
o2 = onkel([[0, SCHRIKT], [E('02', -.5), dict(SCHRIKT, frons=-1, mond=ERNST)]], -.50, yo, ids, z=grond(yo), grond=grond(yo), kijk=[(snij, None)])
r2 = dict(resi([[0, dict(L=[.13, -.36, 1.30], R=[-.13, -.36, 1.30], mond=[.6, 0, 0], verr=1, romp=[10, 0, 0], kijk=[0, -.6])]], .52, yre, ids), z=grond(yre), grond=grond(yre))
g2 = groep(dict(onkel=o2, resi=r2, rski=dict(uitrusting='ski', alleen=['P ski.L', 'P ski.R'], houding=[[0, dict(ski=1)]], met=dict(lid='resi'), grond=grond(yre)),
                skier=gewonde([[0, BEWUSTELOOS]], .95, -.45, helm=1), los1=ski('L', x=-.55, y=.05, z=.03, rz=62), los2=ski('R', x=1.05, y=-1.3, z=.40, rx=-62, ry=16)), snij, None)
schrijf('s01', ids, duur, achtergrond=PISTE, licht=LICHT, lagen=[g1, g2, *ondertitels(ids, duur)],
         shots=[shot(0), shot(snij, duur, 1.0, .5, .56, 1.12)])

# ================================================================ 2. stoppen, kijken, helpen is een plicht
ids = ['03', '04']
t = zin(0, '03', .30)
t = zin(t, '04', .45)
duur = t + .6
S = lambda **k: dict(ski=1, **k)
een = V['04'] - .1
on = onkel([[0, S(**praat(frons=.6))], [T('03', 'Schau', -.1), S(L=[.30, -.40, 1.22], R=[-.36, -.16, .95], mond=[0, .5, 0], wL=1, tL=-60)], [een, S(L=[.36, -.38, .98], R=[-.36, -.38, .98], mond=[0, .5, 0], pos=[0, 0, 0])],
            [T('04', 'schauen', -.1), S(**los(verr=.6))], [T('04', 'Bin', -.1), S(L=[.15, -.36, 1.30], R=[-.10, -.32, 1.02], mond=[0, .3, 0], verr=.5)], [T('04', 'Gut', -.1), S(**los(mond=[0, .3, .5]))],
            [T('04', 'helfen', -.15), S(L=[.09, -.37, 1.14], R=[-.36, -.30, 1.02], mond=[0, .5, .2])], [T('04', 'jeden', -.1), S(L=[.38, -.34, 1.06], R=[-.38, -.34, 1.06], mond=[0, .5, .3])]], -.22, .1, ids,
           kijk=[(0, None), (T('04', 'schauen', -.05), 2.2), (T('04', 'schauen', .55), -2.4), (T('04', 'Bin'), None)], acties=[(T('04', 'Gut'), 'knik', 1), (T('04', 'Pflicht'), 'knik', .9)])
re_ = resi([[0, los(frons=-1, L=[.12, -.36, 1.08], R=[-.12, -.36, 1.06])], [een + .3, los(frons=-.6)]], .72, -1.1, ids, kijk=[(.2, -.2), (T('04', 'schauen', .2), 2.2), (T('04', 'Bin', .2), -.2)], acties=[(T('04', 'Gut', .2), 'knik', .8)])
schrijf('s02', ids, duur, achtergrond=dict(PISTE, zoom=1.12, y=.55), licht=LICHT,
        lagen=[groep(dict(onkel=on, resi=re_, rski=dict(uitrusting='ski', alleen=['P ski.L', 'P ski.R'], houding=[[0, dict(ski=1)]], met=dict(lid='resi')))), bord('1. Stop en kijk', 'Ben je zelf veilig?', een + .1, T('04', 'helfen')), bord('Helpen is verplicht', 'voor iedereen op de piste', T('04', 'helfen', .15), duur + 1), *ondertitels(ids, duur)],
        shots=[shot(0, een - .1, 1.55, .47, .50, 1.66), shot(een, duur, 1.10, .52, .49, 1.20)])

# ================================================================ 3. ski's gekruist in de sneeuw, Resi waarschuwt
ids = ['05', '06']
t = zin(0, '05', .35)
t = zin(t, '06', .30)
duur = t + .75
p1, p2 = T('05', 'stecke', .25), T('05', 'gekreuzt', .30)
kom, weg = T('05', 'gutes', .1), T('06', 'Geh', .35)
X0 = -.42


def prik(t, x, ry, kant, yy):
    """Een ski: rechtop in zijn hand, dan met een stevige duw schuin in de sneeuw."""
    return ski(kant, x=lijn((-1, 2 * X0 - x + (X0 - x)), (t - .5, 2 * X0 - x + (X0 - x)), (t, x), (t + 30, x)), y=yy, z=lijn((-1, .86), (t - .55, .86), (t - .22, 1.02), (t, .55), (t + .25, .52), (t + 30, .52)), rx=-90,
               ry=lijn((-1, -ry * .25), (t - .6, -ry * .25), (t - .1, ry), (t + 30, ry)))


sk1, sk2 = prik(p1, X0 + .08, -20, 'R', .02), prik(p2, X0 - .08, 20, 'L', .08)
DUW = praat(romp=[14, 0, 0], frons=.4)
on = onkel([[0, praat()], [p1 - .4, DUW], [p2 + .5, praat(L=[.38, -.34, 1.06], R=[-.38, -.34, 1.06])], [T('05', 'Resi', -.15), praat(draai=26, frons=-.3)], [T('05', 'warn', -.1), praat(draai=22, L=[.36, -.38, 1.22])], [E('05', .1), los(draai=14)], [weg - .1, los(eigen_armen=0)]],
           lijn((-2, X0), (weg, X0), (weg + 1.5, X0 - 2.6), (weg + 4, X0 - 6)), lijn((-2, -.40), (p2 + .4, -.40), (p2 + 1.6, -.58), (duur + 9, -.58)), ids, pas=.32,
           raak=[(-1, p2 + .35, 'L', dict(aan('sk2', .23, -.22, -.05), wijst=[-.92, .25, .25])), (-1, p1 + .35, 'R', dict(aan('sk1', -.23, -.22, -.05), wijst=[.92, .25, .25]))], kijk=[(T('05', 'Resi', -.2), 1.0), (weg, None)], acties=[(p1 - .02, 'knik', .8), (p2 - .02, 'knik', .8), (V['06'] + .3, 'knik', .8)])
re_ = resi([[0, los()], [T('05', 'Resi', .2), los(L=[.14, -.36, 1.06], R=[-.14, -.36, 1.04])], [V['06'] - .1, praat(mond=[0, .5, .3])], [T('06', 'Geh', -.1), praat(L=[.34, -.36, 1.02], R=[-.30, -.42, 1.10], draai=-22)], *wenken(E('06', .05), duur + .5, .5)],
           lijn((kom - 9, 2.1), (kom, 2.0), (kom + 1.7, .62), (kom + 30, .62)), -.35, ids, kijk=[(kom, -.4), (E('06'), None)], acties=[(V['06'] + .05, 'knik', 1)], pas=.40)
schrijf('s03', ids, duur, achtergrond=PISTE, licht=LICHT, lagen=[groep(dict(onkel=on, resi=re_, sk1=sk1, sk2=sk2)), *spat(p1 - .05, X0 - .15, .05, .02, -1, 7, 3), *spat(p2 - .05, X0 + .15, .1, .02, 1, 7, 4),
         bord('2. Beveilig de plek', "Ski's gekruist, een stuk hogerop", V['05'], T('05', 'Resi')), *ondertitels(ids, duur)],
        shots=[shot(0, p2 + .8, 1.12, .40, .49, 1.22), shot(T('05', 'Resi', -.25), duur, 1.10, .5, .50, 1.0)])

# ================================================================ 4. aanspreken: hij reageert niet, dus bellen
ids = ['07', '08']
bij = 1.45                                                             # Onkel is bij hem
t = zin(0, '07', .75)
t = zin(t, '08', .85)
duur = t + .7
h1, h2 = T('07', 'Hallo', -.1), E('07', .15)
bel = T('08', 'Dann', -.1)
XO = -.30
schud = [(h1, 0)] + [(h1 + .19 * i, (-1) ** i * 5) for i in range(1, int((h2 - h1) / .19))] + [(h2 + .1, 0), (h2 + 40, 0)]
sk = gewonde([[0, BEWUSTELOOS]], rol=lijn((-1, 0), *schud), helm=1)
uit_, vast_ = bel + .15, bel + .80
tik = [T('08', 'eins'), T('08', 'vier'), T('08', 'null')]
# de telefoon hoort bij zijn linkerhand ("draagt"): uit zijn zak, rechtop voor zijn borst; de rechterhand tikt tegen het scherm aan zijn kant
HOUDT = [XO + .20, -.18, .64]
pak = dict(plek=[lijn((-1, XO + .36), (uit_, XO + .36), (vast_, HOUDT[0]), (duur + 9, HOUDT[0])), lijn((-1, -.50), (uit_, -.50), (vast_, HOUDT[1]), (duur + 9, HOUDT[1])),
                 lijn((-1, .46), (uit_, .46), (vast_, HOUDT[2]), (duur + 9, HOUDT[2]))],
           wijst=[lijn((-1, -.1), (uit_ + .1, -.1), (vast_, -.45), (99, -.45)), lijn((-1, .05), (uit_ + .1, .05), ((uit_ + vast_) / 2, .7), (vast_, .10), (99, .10)), lijn((-1, -.95), (uit_ + .1, -.95), (vast_, .9), (99, .9))])      # hand naar beneden in zijn zak, dan omhoog
VAST = dict(rz=158, rx=-12)
tikp = dict(plek=[lijn((-1, XO - .06), (tik[0], XO - .04), (tik[1], XO - .08), (tik[2], XO - .06), (duur + 5, XO - .06)), lijn((-1, -.40), *((q + d, y) for q in tik for d, y in ((-.12, -.40), (0, -.33), (.12, -.40))), (duur + 5, -.40)), .78], wijst=[.86, .42, .1])
on = onkel([[0, los(frons=-1)], [bij - .25, hurk()], [h1 - .1, hurk(42, -26, mond=[0, .8, 0], frons=-1, kijk=[0, -1])], [h2 + .15, hurk(24, -10, frons=-1)], [V['08'] + .3, naarvoor(frons=-1)], [bel, naarvoor()], [vast_ - .1, hurk(16, -2, kijk=[0, -.8])], [T('08', 'Das', -.1), naarvoor(mond=[0, .5, 0])]],
           lijn((-2, 3.6), (0, 1.75), (bij, XO), (bij + 60, XO)), -.60, ids, pas=.30,
           raak=[(bij + .55, bel, 'R', aan('skier', .10, -.20, 1.20)), (bij + .45, bel - .1, 'L', aan('skier', .20, -.14, 1.02)), (uit_, duur + 9, 'L', pak), (tik[0] - .3, tik[2] + .3, 'R', tikp)], draagt=[[round(uit_, 2), 99, 'L', VAST]], acties=[(V['08'] + .25, 'schud', 1.0)])
schrijf('s04', ids, duur, achtergrond=PISTE, licht=LICHT, lagen=[groep(dict(**boven(duur), onkel=on, skier=sk)), bord('3. Spreek hem aan', 'Luid en duidelijk', V['07'], h2 + .2), bord('Bel 140', 'Bergrettung, noodnummer in de bergen', T('08', 'eins', -.2), duur + 1), *ondertitels(ids, duur)],
        shots=[laag(0), laag(h1 - .15, V['08'] - .1, 1.45, .42, naar=1.6), laag(V['08'] + .02, bel, 1.35, .42), laag(bel + .02, duur, 1.35, .44, naar=1.50)])

# ================================================================ 5. de telefoon op luidspreker: waar, wat, wie
ids = ['09', '10']
t = zin(0, '09', .30)
t = zin(t, '10', .55)
duur = t + .6
leg = T('09', 'laut', .10)
neer = leg + .75                                                       # hij zet hem op de jas van de gewonde, schuin tegen zijn eigen knie, en laat dan pas los
PX, PY, PZ, SCHUIN = -.06, .02, .550, -24
zet_neer = dict(plek=[lijn((-1, HOUDT[0]), (leg - .1, HOUDT[0]), (neer - .05, PX), (neer + .02, PX), (neer + .2, PX + .26), (duur + 9, PX + .26)), lijn((-1, HOUDT[1]), (leg - .1, HOUDT[1]), (neer - .05, PY - .075), (duur + 9, PY - .075)),
                      lijn((-1, HOUDT[2]), (leg - .1, HOUDT[2]), (leg + .35, .70), (neer - .05, PZ - .069), (duur + 9, PZ - .069))], wijst=[-.45, .10, .9])
plat_neer = dict(zet_neer, wijst=[0, 1, 0])
tel = dict(ding3('telefoon', x=PX, y=PY, z=PZ, rx=SCHUIN), van=round(neer, 2))
draagt = [[-1, round(neer, 2), 'L', dict(rz=lijn((-1, 158), (leg, 158), (neer - .1, 0), (99, 0)), rx=lijn((-1, -12), (leg, -12), (neer - .1, SCHUIN), (99, SCHUIN)))]]
on = onkel([[0, hurk(16, -2)], [T('09', 'Ich', .25), naarvoor(mond=[0, .5, 0])], [leg - .15, hurk(34, -14)], [leg + .9, naarvoor(L=[.36, -.42, 0.98], R=[-.36, -.42, 0.98])], [T('09', 'Skiunfall', -.1), hurk(36, -20, mond=[0, .6, 0])], [T('09', 'Mittel', -.2), hurk(30, -16, mond=[0, .6, 0], L=[.36, -.40, .92])],
            [T('09', 'Ein', -.1), hurk(38, -22, mond=[0, .6, 0], frons=-1)], [V['10'] - .1, naarvoor(L=[.34, -.42, 1.04])], [T('10', 'zur', -.1), naarvoor(L=[.27, -.38, 1.14], R=[-.30, -.42, 0.92])], [T('10', 'was', -.1), naarvoor(L=[.36, -.42, 1.02], R=[-.36, -.42, 0.98])],
            [T('10', 'Und', -.1, 1), naarvoor(L=[.36, -.40, 1.06], R=[-.36, -.40, 1.06], verr=.7)]], XO, -.60, ids,
           draagt=draagt, raak=[(-1, leg + .05, 'L', zet_neer), (leg + .15, neer + .3, 'L', plat_neer), (T('09', 'Skiunfall', -.2), V['10'] - .2, 'R', aan('skier', .10, -.20, 1.22)), (T('09', 'Ein', -.1), V['10'] - .3, 'L', aan('skier', .06, -.13, .60))], acties=[(T('09', 'Mann'), 'knik', .6), (T('10', 'probier'), 'knik', .8)])
schrijf('s05', ids, duur, achtergrond=PISTE, licht=LICHT, lagen=[groep(dict(**boven(duur), onkel=on, skier=gewonde([[0, BEWUSTELOOS]], helm=1), tel=tel)),
         bord('Telefoon op luidspreker', 'dan heb je twee handen vrij', V['09'], T('09', 'Skiunfall', -.1)), bord('Zeg altijd', 'waar je bent, je nummer en wat er gebeurd is', V['10'], T('10', 'Und', -.1, 1)), bord('Geen bereik?', 'Probeer 112', T('10', 'Und', .05, 1), duur + 1), *ondertitels(ids, duur)],
        shots=[laag(0, T('09', 'Skiunfall', -.2), 1.45, .42, naar=1.55), laag(T('09', 'Skiunfall', -.15), V['10'] - .15, 1.7, .40, naar=1.95), laag(V['10'] - .1, duur, 1.2, .46, naar=1.32)])

# ================================================================ 6. helm af, hoofd naar achteren, tien seconden kijken, luisteren, voelen
ids = ['11', '12']
t = zin(0, '11', .35)
luister = T('11', 'zehn', -.2)
t = zin(max(t, luister + 4.6), '12', .70)
duur = t + .9
af = T('11', 'herunter', -.45)
kop = T('11', 'Kopf', -.1)
KX, KY, KZ = .85, .12, .21                                             # zelfde plek als de gewonde
helm = dict(uitrusting='skier', alleen=['X helm', 'X bril'], vorm=dict(helm=1, bril=1, hoofd=[0, 0, 0]), lig=dict(rol=lijn((-1, 0), (af + 1.5, 0), (af + 2.4, 70), (duur + 9, 70))),
            x=lijn((-1, KX), (af, KX), (af + 1.4, KX - .36), (af + 2.4, KX - .30), (duur + 9, KX - .30)), y=lijn((-1, KY), (af + 1.4, KY), (af + 2.4, KY - .52), (duur + 9, KY - .52)), z=lijn((-1, KZ), (af + 1.3, KZ), (af + 1.8, KZ + .12), (af + 2.4, KZ - .02), (duur + 9, KZ - .02)))
sk = gewonde([[0, BEWUSTELOOS], [kop + .1, dict(BEWUSTELOOS, hoofd=[-16, 0, 0], mond=[.1, .15, 0], **{'in': 1.0})]])
XH = -.52
on = onkel([[0, naarvoor(L=[.34, -.42, 1.04])], [af - .6, hurk(38, -20, kijk=[-.4, -1])], [af + 2.6, hurk(34, -18)], [kop, hurk(42, -22, kijk=[-.4, -1])], [luister, hurk(62, -14, 14, kijk=[1, -.4], draai=-14)], [V['12'] - .35, hurk(30, -16, verr=1, mond=[0, .3, .4])], [V['12'] + .15, naarvoor(verr=.6, mond=[0, .4, .9])], [T('12', 'Gott', -.1), naarvoor(L=[.09, -.37, 1.12], mond=[0, .3, 1], knip=.6)]],
           lijn((-1, -.74), (af + 2.3, -.74), (kop + .5, XH), (duur + 9, XH)), lijn((-1, -.58), (af + 2.3, -.58), (kop + .5, -.44), (V['12'] - .3, -.44), (V['12'] + .3, -.52), (duur + 9, -.52)), ids, raak=[(af - .35, af + 2.45, 'R', aan('helm', .02, -.10, 1.80)), (af - .35, af + 2.45, 'L', aan('helm', -.12, -.24, 1.56)), (kop, V['12'] - .3, 'L', aan('skier', -.10, -.17, 1.60)), (kop + .1, V['12'] - .3, 'R', aan('skier', -.12, -.17, 1.34))],
           acties=[(V['12'] + .05, 'knik', 1)])
schrijf('s06', ids, duur, achtergrond=PISTE, licht=LICHT, lagen=[groep(dict(**boven(duur), onkel=on, skier=sk, helm=helm)), bord('4. Ademt hij?', 'Eerst de helm voorzichtig af', .2, kop - .1), bord('Hoofd naar achteren', '', kop + .1, luister), bord('10 seconden', 'kijken, luisteren en voelen', luister + .1, V['12'] - .1), bord('Hij ademt!', '', V['12'] + .05, duur + 1), *ondertitels(ids, duur)],
        shots=[laag(0, kop - .1, 1.45, .36, naar=1.55), laag(kop - .05, V['12'] - .45, 1.55, .36, naar=1.8), laag(V['12'] - .4, duur, 1.4, .42, naar=1.5)])

# ================================================================ 7. stabiele zijligging: naar zich toe draaien
ids = ['13']
t = zin(0, '13', .35)
duur = t + .7
arm, knie, draai = T('13', 'Arm', -.1), T('13', 'Knie', -.1), T('13', 'langsam', -.05)
rond = draai + 2.3
ARM = dict(BEWUSTELOOS, L=[.60, -.02, 1.30])
WANG = dict(ARM, R=[.08, -.27, 1.34])
KNIE = dict(WANG, vR=[-.16, .04, .62])
sk = gewonde([[0, BEWUSTELOOS], [arm + .15, dict(ARM, **{'in': .9})], [knie - .45, dict(WANG, **{'in': .7})], [knie + .15, dict(KNIE, **{'in': .8})]], rol=lijn((-1, 0), (draai, 0), (rond, 78), (rond + 30, 78)), z=lijn((-1, .21), (draai, .21), (rond, .27), (rond + 30, .27)))
on = onkel([[0, naarvoor(L=[.34, -.42, 1.04])], [T('13', 'der', -.1), naarvoor(L=[.36, -.42, 1.02], R=[-.36, -.42, 1.02])], [arm - .1, hurk(38, -22)], [knie - .1, hurk(48, -30)], [draai - .1, hurk(48, -30, mond=[0, .4, 0])], [rond - .4, hurk(30, -18)], [T('13', 'So', -.1), naarvoor(mond=[0, .4, .6])]],
           -.05, -.62, ids, raak=[(arm + .05, arm + 1.1, 'R', aan('skier', .40, -.08, 1.22)), (knie - .55, knie + .1, 'R', dict(lid='skier', punt='R')), (knie + .05, knie + 1.0, 'L', aan('skier', -.14, -.30, .60)), (draai - .35, rond + .35, 'R', aan('skier', -.23, -.08, 1.2)), (knie + 1.0, rond + .35, 'L', aan('skier', -.16, -.30, .60)), (rond + .6, duur + 9, 'R', aan('skier', -.22, .05, 1.18))],
           acties=[(rond + .2, 'knik', .7)])
schrijf('s07', ids, duur, achtergrond=PISTE, licht=LICHT, lagen=[groep(dict(**boven(duur), onkel=on, skier=sk)), bord('5. Stabiele zijligging', 'bewusteloos, maar hij ademt', V['13'], T('13', 'So')), bord('De luchtweg blijft vrij', '', T('13', 'So', .1), duur + 1), *ondertitels(ids, duur)],
        shots=[laag(0, arm - .15, 1.22, .48, naar=1.3), laag(arm - .1, duur, 1.42, .5, naar=1.5)])

# ================================================================ 8. toedekken; van de andere kant gezien
ids = ['14']
t = zin(0, '14', .30)
duur = t + 1.1
dek = V['14'] + .05
klaar = dek + 2.6
ZIJ = dict(KNIE, hoofd=[-12, 0, 0])
RX, RY, RZ = -.85, .12, .27                                            # zelfde man, hoofd nu rechts
omgekeerd = lambda houding, **k: gewonde(houding, RX, RY, RZ, rol=78, richting=180, **k)
over = lijn((-1, 0), (dek, 0), (klaar, .92), (klaar + 60, .92))
rand = lambda y: dict(lid='deken', punt=[lijn((-1, .71), (dek, .71), (klaar, .71 - 1.42 * .90), (klaar + 60, -.57)), y, lijn((-1, .26), (dek, .26), (dek + 1.1, .60), (klaar, .47), (klaar + 60, .47))])
deken = ding3('deken', vloer=False, vorm=dict(over=over, zij=1, hoog=lijn((-1, 0), (dek + .1, 0), (dek + 1.1, .16), (klaar, 0), (klaar + 60, 0))), x=-.10, y=.10, z=0, rz=180, voor=.24)
XD = lijn((-1, -.72), (dek, -.72), (klaar, .25), (klaar + 60, .25))
kijkt = T('14', 'immer', -.1)
on = onkel([[0, hurk(34, -18)], [klaar - .2, hurk(28, -14)], [T('14', 'Eine', -.1), naarvoor(L=[.36, -.42, 1.02], R=[-.36, -.42, 1.02])], [T('14', 'alles', -.1), naarvoor(L=[.38, -.40, 0.98], R=[-.38, -.40, 0.98], mond=[0, .4, .5])], [kijkt, hurk(50, -14, -10, kijk=[.6, -1])], [E('14', .1), naarvoor(mond=[0, .1, .4])]],
           XD, -.62, ids, pas=.45, raak=[(-1, klaar + .1, 'L', rand(.12)), (-1, klaar + .1, 'R', rand(-.22)), (klaar + .5, T('14', 'Eine', -.2), 'L', [.42, -.05, .56]), (kijkt, E('14'), 'L', [.52, -.10, .58])], acties=[(E('14', .1), 'knik', .8)])
schrijf('s08', ids, duur, achtergrond=BOS, licht=LICHT, lagen=[groep(dict(onkel=on, skier=omgekeerd([[0, dict(ZIJ, mond=[.2, .1, 0])]]), deken=deken)), bord('6. Houd hem warm', 'Reddingsdeken of jas', V['14'], kijkt - .1), bord('Blijf kijken', 'ademt hij nog?', kijkt + .1, duur + 1), *ondertitels(ids, duur)],
        shots=[laag(0, T('14', 'Eine', -.15), 1.30, .5, naar=1.40), laag(T('14', 'Eine', -.1), kijkt - .1, 1.42, .56, naar=1.48), laag(kijkt - .05, duur, 1.55, .60, naar=1.70)])

# ================================================================ 9. en als hij niet normaal ademt: drukken
ids = ['15', '16']
t = zin(0, '15', .40)
t = zin(t, '16', .60)
duur = t + .8
pomp = T('15', 'drücken', -.35)
TEL = 60 / 110                                                         # 110 keer per minuut
K_ = [[0, naarvoor(frons=-1, L=[.34, -.42, .94], verr=.5)], [pomp - .45, hurk(52, -34)]]
i = 0
while pomp + i * TEL < duur + .5:                                      # hard naar beneden, los weer omhoog
    q = pomp + i * TEL
    praat_ = T('16', 'Und') - .2 < q
    K_ += [[q, dict(hurk(57, -36 if not praat_ else -44, kijk=[0, 0] if praat_ else [0, -1]), heup=[0, .02, -.31], **{'in': .24})], [q + TEL / 2, dict(hurk(52, -34 if not praat_ else -42, kijk=[0, 0] if praat_ else [0, -1]), heup=[0, .02, -.25], **{'in': .26})]]
    i += 1
diepte = lijn((-1, -.235), (pomp - .02, -.235), *((pomp + k * TEL + d, v) for k in range(i) for d, v in ((.20, -.175), (.46, -.235))), (duur + 20, -.235))
BX = -.13
on = onkel(K_, BX, -.50, ids, sim=False, raak=[(pomp - .3, duur + 9, 'R', dict(lid='skier', punt=[-.01, diepte, 1.03])), (pomp - .3, duur + 9, 'L', dict(lid='skier', punt=[.03, dict(lijn=[[a, b - .045] for a, b in diepte['lijn']]), 1.01]))])
schrijf('s09', ids, duur, achtergrond=PISTE, licht=LICHT, lagen=[groep(dict(**boven(duur), onkel=on, skier=gewonde([[0, dict(BEWUSTELOOS, hoofd=[-8, 0, 0])]], adem=0))),
         bord('En als hij niet ademt?', 'Dan meteen drukken', V['15'], T('15', 'In')), bord('100 tot 120 per minuut', 'midden op de borstkas', T('15', 'In', .1), V['16'] - .1), bord('Niet stoppen', 'tot de hulpdiensten het overnemen', V['16'], T('16', 'Und', -.1)), bord('Defibrillator (AED)', 'laat iemand hem halen', T('16', 'Und', .05), duur + 1), *ondertitels(ids, duur)],
        shots=[laag(0, pomp - .3, 1.35, .42), laag(pomp - .25, V['16'] - .15, 1.62, .42, naar=1.75), laag(V['16'] - .1, duur, 1.3, .45, naar=1.42)])

# ================================================================ 10. hij wordt wakker
ids = ['17', '18', '19']
oog = .5
t = zin(0, '17', 1.05)
t = zin(t, '18', .45)
t = zin(t, '19', .60)
duur = t + .6
WAKKER = dict(ZIJ, knip=0, kijk=[.4, .3], mond=[.2, .1, 0])
sk = dict(omgekeerd([[0, ZIJ], [oog, dict(ZIJ, knip=.5, **{'in': .3})], [V['17'] - .1, dict(WAKKER, verr=.7, frons=-1)], [T('17', 'Au', -.05), dict(WAKKER, knip=.8, frons=-1, mond=[0, .3, 0], hoofd=[4, 0, 0], **{'in': .3})], [V['18'] + .2, dict(WAKKER, frons=-.6)], [T('18', 'Hilfe'), dict(WAKKER, mond=[0, 0, .5])]]))
s17 = stemrij('skier', ids)
if s17:
    sk['stem'] = s17
dk = lambda **k: ding3('deken', vloer=False, vorm=dict(over=.92, zij=1), x=-.10, y=.10, rz=180, voor=.24, **k)
rust_ = T('19', 'nicht', -.15)
on = onkel([[0, hurk(28, -14, kijk=[.5, -1])], [oog + .3, hurk(34, -20, verr=1, kijk=[.5, -1])], [V['18'] - .1, hurk(40, -24, mond=[0, .3, .6], kijk=[.5, -1])], [V['19'] - .1, naarvoor(L=[.34, -.42, 1.0], R=[-.36, -.42, 1.02])], [T('19', 'Bei', -.1), naarvoor(L=[.34, -.42, 1.04], R=[-.36, -.30, 0.96], frons=-.6)],
            [rust_, naarvoor(L=[.34, -.46, 1.08], R=[-.34, -.46, 1.08], frons=.7)], [T('19', 'Und', -.1), naarvoor(L=[.27, -.38, 1.16], R=[-.36, -.42, 0.96])], [T('19', 'schon', -.1), naarvoor(L=[.36, -.42, 1.04], R=[-.36, -.42, 1.04], frons=.5)]],
           .22, -.62, ids, raak=[(-1, V['19'] - .2, 'L', [.44, -.05, .60]), (V['18'] - .1, V['19'] - .2, 'R', [.12, -.06, .56])], acties=[(T('18', 'Hilfe'), 'knik', .7), (rust_ + .05, 'schud', .9), (T('19', 'Alkohol', -.5), 'schud', 1.0)])
schrijf('s10', ids, duur, achtergrond=BOS, licht=LICHT, lagen=[groep(dict(onkel=on, skier=sk, deken=dk())), bord('Hij is wakker!', 'Stel hem gerust en blijf erbij', T('17', 'Au', .2), V['19'] - .15), bord('Pijn in rug of nek?', 'Niet bewegen', T('19', 'Bei'), T('19', 'Und', -.1)), bord('Niets te drinken geven', 'en zeker geen alcohol', T('19', 'Und', .05), duur + 1), *ondertitels(ids, duur)],
        shots=[laag(0, T('17', 'Au', .15), 1.70, .66, naar=1.8), laag(T('17', 'Au', .17), V['19'] - .15, 1.45, .58, naar=1.6), laag(V['19'] - .12, duur, 1.25, .55, naar=1.40)])

# ================================================================ 11. de bergredding neemt het over
ids = ['20', '21', '22']
t = zin(0, '20', .55)
wissel = t + 1.25
t = zin(wissel, '21', .35)
t = zin(t, '22', .60)
duur = t + .7
# a. ze komen de piste af met de slee
komt = lijn((-1, -12.5), (0, -11.5), (wissel - .1, -2.6), (wissel + 9, -2.5))
zk = lijn(*((q, grond(-12.5 + 10 * (q + 1) / (wissel + .9))) for q in [-1 + (wissel + .9) * j / 12 for j in range(13)]))
SLEEP = dict(SKIET, L=[.30, -.12, .92], R=[-.30, -.12, .92], mond=ERNST)
red1 = dict(uitrusting='redder', x=-.80, y=komt, z=zk, grond=zk, houding=[[0, SLEEP]] + [[q * .6, dict(SLEEP, draai=(-1) ** q * 9, kantel=(-1) ** q * 3, **{'in': .6})] for q in range(1, int(wissel / .6) + 1)])
slee1 = ding3('akja', maat=.92, x=-.80, y=dict(lijn=[[a, b - 1.55] for a, b in komt['lijn']]), z=zk, grond=zk, rz=90)
on1 = onkel([[0, hurk(28, -14)], [T('20', 'da', .1), hurk(16, -10, verr=1, mond=[0, .2, .9], draai=0)]], .22, -.62, ids, raak=[(-1, duur, 'L', [.44, -.05, .60])], kijk=[(.5, .95), (T('20', 'da', .3), -1.6)])
re1 = resi([[0, los(verr=1, L=[.34, -.36, 1.10], R=[-.34, -.30, 1.02], mond=[0, .5, .6], draai=-18)], [E('20', .1), los(L=[.10, -.36, 1.12], R=[-.10, -.36, 1.10], mond=LACH, draai=-24)]], 1.02, -.95, ids, kijk=[(.2, -1.4)], acties=[(V['20'] + .05, 'hop', .07)])
ga = groep(dict(onkel=on1, resi=re1, skier=omgekeerd([[0, dict(WAKKER, mond=[0, 0, .6])]]), deken=dk(), red1=red1, slee=slee1), None, wissel)
# b. hij ligt warm ingepakt in de slee
weg = V['22'] - .1
c2 = cam(5.6, 1.12)
sx = lijn((-1, .12), (weg, .12), (weg + 2.6, -4.6), (weg + 30, -9))
slee2 = ding3('akja', x=sx, y=.30)
WARM = dict(L=[.22, -.03, .67], R=[-.22, -.03, .67], mond=[0, 0, .8])
sk2 = dict(uitrusting='skier', x=.80, y=0, z=.27, houding=H([[0, WARM]]), lig=dict(rol=0, op=5), adem=.6, met=dict(lid='slee'))
dk2 = ding3('deken', vloer=False, vorm=dict(over=.97, dik=.10, rand=.20), x=.10, y=0, z=.09, voor=.34, met=dict(lid='slee'))
loop = lambda x0: dict(lijn=[[a, round(b + x0, 3)] for a, b in sx['lijn']])
VAST = dict(L=[.24, -.36, .90], R=[-.24, -.36, .90], mond=ERNST, eigen_armen=1)
r_a = lid('redder', [[0, dict(VAST, draai=48)], [weg, dict(VAST)]], loop(-1.42), .22, zaad=5, pas=.30, raak=[(-1, 99, 'L', aan('slee', -1.62, .20, .78)), (-1, 99, 'R', aan('slee', -1.62, -.20, .78))])
r_b = lid('redder', [[0, dict(VAST, draai=-48)], [weg, dict(VAST)]], loop(1.42), .22, zaad=6, pas=.30, raak=[(-1, 99, 'R', aan('slee', 1.62, .20, .78)), (-1, 99, 'L', aan('slee', 1.62, -.20, .78))])
heli = T('21', 'Hub', -.15)
HELM = dict(L=[.36, -.20, 1.66], R=[-.36, -.20, 1.66])                 # handen aan de helm: alles goed vasthouden
on2 = onkel([[0, los(mond=[0, .3, .6])], [V['21'] - .1, praat(mond=[0, .4, .4])], [heli, praat(verr=.8, kijk=[.3, 1], hoofd=[-6, 0, 0])], [T('21', 'halt', -.1), praat(L=[.36, -.42, 1.06], R=[-.36, -.42, 1.06])], [T('21', 'halt', -.1, 1), dict(HELM, mond=[0, .4, .3])], [E('21', .3), los(mond=[0, 0, .6])],
             [V['22'] + .25, praat()], [T('22', 'auch', -.1), praat(L=[.27, -.38, 1.22], R=[-.36, -.16, .95])], [T('22', 'niemals', -.15), praat(L=[.36, -.42, 1.08], R=[-.36, -.42, 1.08], frons=.7)]],
            -.36, lijn((-1, -.75), (duur + 9, -.75)), ids, kijk=[(.2, -.2), (V['21'] + 1.2, None), (weg, -2.2), (weg + .9, None)], acties=[(T('22', 'niemals'), 'schud', .9), (V['21'] + .3, 'knik', .6)])
re2 = resi([[0, los(mond=[0, 0, .7], L=[.10, -.36, 1.08], R=[-.10, -.36, 1.06])], [weg + .1, dict(L=[.33, -.32, 1.36], R=[-.36, -.12, .95], mond=LACH, golf=1)], [weg + 2.2, los(mond=[0, 0, .7])]], .52, -.80, ids, kijk=[(.2, .1), (weg, -2.4), (weg + 2.3, -.3)], acties=[(T('22', 'niemals', .2), 'schud', .7)])
gb = groep(dict(onkel=on2, resi=re2, slee=slee2, skier=sk2, deken=dk2, r_a=r_a, r_b=r_b), wissel, None, c2)
schrijf('s11', ids, duur, achtergrond=PISTE, licht=LICHT, lagen=[ga, gb, bord('De bergredding is er', 'Zij nemen het nu over', V['21'], heli - .1), bord('Komt er een helikopter?', 'Afstand houden, spullen vasthouden', heli + .1, V['22'] - .2), bord('Geef je naam en adres', 'ook als getuige, en ski nooit zomaar door', V['22'] + .1, duur + 1), *ondertitels(ids, duur)],
        shots=[laag(0, wissel, 1.1, .5, naar=1.2), shot(wissel, V['22'] - .1, 1.0, .5, .5, 1.10), shot(V['22'] + 1.6, duur, 1.35, .46, .53, 1.45)])

# ================================================================ 12. een paar dagen later
ids = ['23', '24', '25']
t = zin(0, '23', .60)
t = zin(t, '24', .55)
t = zin(t, '25', .50)
duur = t + 1.5
c3 = cam(4.3, .98, (0, 9, 1.9))
XS, XO3, XR = -.74, .13, .84
KR = dict(L=[.32, -.20, .92], R=[-.32, -.20, .92], vL=[.20, -.10, .30])
kr = lambda s, **k: ding3('kruk', maat=.96, x=XS + s * .33, y=.22, z=.86, ry=s * -4, **k)
sk = lid('skier', [[0, dict(KR, mond=LACH)], [E('23', .1), dict(KR, mond=LACH, knip=[0, 0])], [T('25', 'Komm', -.1), dict(KR, mond=LACH, knip=.6)]], XS, 0, ids, wie='skier', zaad=7, raak=[(-1, 99, 'L', aan('kr1', 0, -.03, 0)), (-1, 99, 'R', aan('kr2', 0, -.03, 0))],
         kijk=[(.1, XO3), (E('23', .4), None), (T('24', 'dableiben'), XO3), (V['25'], None)], acties=[(T('23', 'Knie'), 'knik', .8), (E('25', -.3), 'knik', 1)])
stap = ['absichern', 'ansprechen', 'anrufen', 'Atmung', 'warm', 'dableiben']
tel_ = []
for j, w in enumerate(stap):                                           # bij elke stap een handslag, om en om
    tel_.append([T('24', w, -.12), praat(L=[.36, -.40, 1.18 if j % 2 else .98], R=[-.36, -.40, .98 if j % 2 else 1.18], mond=[0, .5, .2])])
on = onkel([[0, los(mond=LACH)], [E('23', -.6), los(mond=LACH, L=[.10, -.37, 1.10])], [V['24'] - .1, praat(wL=1, tL=-60, L=[.30, -.40, 1.24])], *tel_, [T('24', 'Falsch', -.15), praat(frons=.6, L=[.30, -.40, 1.22], wL=1, tL=-60)], [T('24', 'nichts', -.1), praat(L=[.40, -.36, 1.04], R=[-.40, -.36, 1.04])],
            [V['25'] - .05, praat(mond=[0, .5, .5], L=[.27, -.38, 1.26])], [T('25', 'Komm', -.1), dict(L=[.09, -.37, 1.14], R=[-.36, -.14, .95], mond=LACH)], [T('25', 'tsch', -.35), dict(L=[.34, -.30, 1.42], R=[-.36, -.12, .95], golf=1, mond=LACH)]], XO3, .05, ids,
           kijk=[(.1, XS), (V['24'] - .1, None)], acties=[*((T('24', w), 'knik', .5) for w in stap), (T('24', 'nichts'), 'schud', .7), (T('25', 'eins'), 'knik', .7)])
re_ = resi([[0, los(mond=LACH, L=[.10, -.36, 1.08], R=[-.10, -.36, 1.06])], [V['24'] + .5, los(mond=[0, 0, .8])], [T('24', 'nichts', .1), los(mond=[0, 0, .6], L=[.10, -.36, 1.08], R=[-.10, -.36, 1.06])], [T('25', 'tsch', -.2), dict(L=[.36, -.12, .95], R=[-.32, -.30, 1.38], golf=1, mond=LACH)]], XR, -.12, ids,
           kijk=[(.1, XS), (V['24'], XO3), (V['25'], None)], acties=[(T('24', 'dableiben', .2), 'knik', .8)])
fal = T('24', 'Falsch', -.1)
schrijf('s12', ids, duur, achtergrond=dict(naam='berghut_buiten', zoom=1.), lagen=[groep(dict(onkel=on, resi=re_, skier=sk, kr1=kr(1), kr2=kr(-1)), c=c3), bord('Een paar dagen later', '', .2, V['24'] - .1),
         bord('Onthoud', 'beveiligen · aanspreken · bellen · ademhaling controleren · warm houden · erbij blijven', V['24'], fal), bord('Eén ding is fout', 'niets doen', fal + .1, V['25'] - .05),
         bord('Zet 140 in je telefoon', 'Bergrettung in Oostenrijk, geen bereik: 112', V['25'] + .05, T('25', 'tsch', -.2)), bord('Tschüss!', 'Stuur dit naar je skimaatje', T('25', 'tsch', -.1), duur + 1, tag='@de.ski.schnitzel'), *ondertitels(ids, duur)],
        shots=[shot(0, V['24'] - .15, 1.0, .5, .5, 1.08), shot(V['24'] - .1, fal - .05, 1.18, .53, .46, 1.26), shot(fal, V['25'] - .1, 1.45, .54, .47, 1.55), shot(V['25'] - .05, duur, 1.12, .5, .5, 1.0)])

OV = .30
D_ = [json.load(open(f"{M}/{s['bestand']}"))['duur'] for s in scenes]
B = [round(sum(D_[:i]) - OV * i, 2) for i in range(len(D_) + 1)]
lied = lambda naam, van, tot, v, uit, in_=.4: dict(bestand=os.path.relpath(f'{M}/../../muziek/{naam}.mp3', M), volume=v, van=round(van, 2), tot=round(tot, 2), invloeien=in_, uitvloeien=uit)
muziek = [lied('oesterreich-ausm-bilderbuch', 0, KF.get('halt', halt) + .25, .24, .25), lied('stubenlichtlied', B[2], B[11] + .8, .075, 2., 2.5), lied('oesterreich-ausm-bilderbuch', B[11] - .3, B[12] + OV, .19, 2.4, 1.)]
json.dump(dict(scenes=scenes, overgang=OV, muziek=muziek, wind=[[4.2, 21.5, 3.2], [19.5, B[11], 1.1]]), open(f'{M}/film.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('zonder opname:', [n for n in Z if not heeft(n)], dict(zip([s['bestand'][:-5] for s in scenes], D_)), 'samen', round(B[-1] + OV, 1))
json.dump(dict(V=V, B=B), open('/tmp/kf.json', 'w'))
