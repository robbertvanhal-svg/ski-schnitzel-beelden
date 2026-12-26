"""Reportage: Onkel Wiener leidt rond in Ramsau am Dachstein, langs de draaiplekken van de serie Die Bergretter. Schrijft s01..s20.json en film.json.
Alle tijden volgen de woorden van de ingesproken zinnen (stem/). Zonder opname werkt het ook, met geschatte tijden.

  python bouw.py && python ../../animatie-studio/plak.py film.json uit.mp4
Decors: animatie-studio/decors3d/ramsau.py. De figuren bewegen met beweging.py; met de telefoon staan ze in een laag "groep".
"""
import json
import math
import os
import subprocess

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


def schrijf(naam, ids, duur, **spec):
    spec = dict(formaat='reel', duur=round(duur, 2), stijl='jaren50', vloeiend=True, crf=14, maat=False, **spec)
    pad, tekst = f'{M}/{naam}.json', json.dumps(spec, indent=1, ensure_ascii=False)
    if not os.path.exists(pad) or open(pad, encoding='utf-8').read() != tekst:           # ongewijzigde scènes hoeven niet opnieuw getekend
        open(pad, 'w', encoding='utf-8').write(tekst)
    s = dict(bestand=f'{naam}.json')
    G = [z for w in ('onkel', 'resi') for z in stemrij(w, ids)]
    if G:                                                              # alle stemmen van deze scene in een wav, voor plak.py
        F = [f"[{i}:a]aresample=48000,adelay={int(g['van'] * 1000)}:all=1[a{i}]" for i, g in enumerate(G)]
        F.append(''.join(f'[a{i}]' for i in range(len(G))) + f'amix={len(G)}:normalize=0,apad[a]')
        c = ['ffmpeg', '-v', 'error', '-y']
        for g in G:
            c += ['-i', f"{M}/{g['bestand']}"]
        subprocess.run(c + ['-filter_complex', ';'.join(F), '-map', '[a]', '-t', f'{duur:.3f}', '-ac', '1', f'{M}/stem/{naam}.wav'], check=True)
        s['stem'] = f'stem/{naam}.wav'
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
decor = lambda n, d, z0=1.0, z1=1.06, x=.5, y=.5: dict(naam=f'ramsau_{n}', zoom=[[0, z0], [round(d, 2), z1]], x=x, y=y)
Y, HG = .722, .385                                                      # voeten en lengte: schoenen boven de ondertitel


def op(x0, x1, t0, t1, eind=60):
    return lijn((-2, x0), (t0, x0), (t1, x1), (t1 + eind, x1))


# ================================================================ 1. aankomst
ids = ['01']
t = zin(0, '01', 1.2)
duur = t + .55
serie, naam_, mee = T('01', 'Hier', -.1), T('01', 'Die', -.1, 1), T('01', 'Kommt', -.1)
on = figuur('onkel', lijn((-2, 1.55), (-.4, 1.10), (1.5, .60), (60, .60)), Y, HG,
            [[0, los(eigen_armen=1)], [V['01'] - .1, dict(basis='zwaai', eigen_armen=1)], [T('01', 'Ich', -.1), praat()], [T('01', 'Ramsau', -.1), toonR()], [serie, praat()], [naam_, wijd(verr=1, mond=[0, .8, .3])], [mee, hart(L=[.34, -.36, 1.14], verr=.6)]],
            ids, kijk=[(T('01', 'Ramsau', -.1), .25), (serie, None)], acties=[(naam_ + .1, 'hop', .05), (mee + .3, 'knik', .9)], pas=.40)
schrijf('s01', ids, duur, achtergrond=decor('dorp', duur, 1.12, 1.0), **DAG, lagen=[SNEEUW, on, bord('Op stap in Ramsau', 'waar Die Bergretter wordt opgenomen', .15, serie), bord('Die Bergretter', 'de serie over de bergredders', naam_, duur + 1, tag='@schladmingdachstein'), *ondertitels(ids, duur)],
        shots=[shot(0, naam_ - .1, 1., .5, .5, 1.06), shot(naam_ - .05, duur, 1.45, .58, .51, 1.55)])

# ================================================================ 2. sinds 2009, en de berg is echt
ids = ['02']
t = zin(0, '02', .25)
duur = t + .9
st, berg, echt = T('02', 'Achtzehn', -.1), T('02', 'Und', -.1), T('02', 'Ich', -.1)
on = figuur('onkel', .34, Y, HG, [[0, praat()], [st, wijd(verr=1)], [berg, toonL(**hoofdop)], [echt, dict(basis='denk', wL=1, kijk=[.6, .8], mond=[0, .3, .3])], [E('02', .05), dict(basis='knipoog')]], ids, kijk=[(berg, .75), (echt + .5, None)], acties=[(st + .1, 'knik', 1), (E('02', .05), 'lach', .6)], zaad=2)
schrijf('s02', ids, duur, achtergrond=dict(naam='loipe', zoom=[[0, 1.0], [duur, 1.06]], x=.5, y=.5), **DAG, lagen=[SNEEUW, on, bord('Sinds 2009', 'opgenomen in en rond Ramsau', V['02'], st), bord('18 seizoenen', '', st + .05, berg), bord('Dachstein', '2995 meter, gegarandeerd echt', berg + .1, duur + 1), *ondertitels(ids, duur)],
        shots=[shot(0, echt - .05, 1., .5, .5, 1.06), shot(echt, duur, 1.5, .40, .51, 1.58)])

# ================================================================ 3. Bergretter-Welt
ids = ['03']
t = zin(0, '03', .35)
duur = t + .7
tor, heli, zelf, vraag = T('03', 'Ein', -.1), T('03', 'Hubschrauber', -.25), T('03', 'Selber', -.1), T('03', 'Ich', -.1)
on = figuur('onkel', lijn((-2, -.25), (-.5, -.05), (1.0, .155), (60, .155)), Y, .345,
            [[0, los()], [V['03'] - .1, praat()], [tor, toonL(**hoofdop)], [heli, toonL(verr=1)], [zelf, dict(L=[.34, -.36, 1.12], R=[-.34, -.36, 1.12], frons=-1, mond=[.2, .2, 0])], [vraag, dict(basis='schouders', mond=[0, .3, .4])]],
            ids, kijk=[(tor, .5), (zelf, None)], acties=[(T('03', 'leider'), 'schud', .8), (vraag + .3, 'knik', .8)], zaad=3)
schrijf('s03', ids, duur, achtergrond=decor('welt', duur, 1.0, 1.05), **DAG, lagen=[SNEEUW, on, bord('Bergretter-Welt', 'dag en nacht open, hele jaar door', V['03'] + .2, heli), bord('Fotoplek', 'met gele helikopter', heli + .1, duur + 1, tag='@schladmingdachstein'), *ondertitels(ids, duur)],
        shots=[shot(0, heli - .05, 1., .5, .5, 1.05), shot(heli, zelf - .05, 1.5, .34, .52, 1.6), shot(zelf, duur, 1.65, .30, .52, 1.75)])

# ================================================================ 4. de centrale; de telefoon gaat
ids = ['04']
t = zin(0, '04', .30)
duur = t + .45
tel = T('04', 'Wenn', -.1)
on = figuur('onkel', .74, Y, HG, [[0, wijd(verr=1)], [T('04', 'Bergretter', -.1), toonR(**hoofdop)], [tel, praat(frons=.4)], [T('04', 'Telefon', -.1), dict(L=[.27, -.33, 1.38], R=[-.34, -.10, .95], mond=[0, .5, 0], hoofd=[0, 6, 0])], [T('04', 'dann', -.1), praat(L=[.38, -.34, 1.04], frons=.5)]],
            ids, kijk=[(T('04', 'Bergretter', -.1), .3), (tel, None)], acties=[(T('04', 'Not'), 'knik', 1)], zaad=4)
schrijf('s04', ids, duur, achtergrond=decor('zentrale', duur, 1.0, 1.06, .46), **DAG, lagen=[SNEEUW, on, bord('Bergretter-Zentrale', 'het bekendste huis uit de serie', V['04'] + .5, duur + 1, tag='@hotelpehab'), *ondertitels(ids, duur)],
        shots=[shot(0, tel - .05, 1., .5, .5, 1.05), shot(tel, duur, 1.35, .62, .51, 1.45)])

# ---------------------------------------------------------------- telefoongesprek: echte ruimte (groep), telefoon vast aan zijn hand
CAM = dict(oog=[0, 9, 1.9], doel=[0, 0, 1.15], hoogte=3.6)


def beller(wie, uitrusting, houding, ids, pakt, weg=None, x=0., acties=(), zaad=1, **k):
    """Haalt de telefoon uit zijn zak en houdt hem naast zijn oor. weg = tijdstip waarop hij hem weer wegstopt."""
    s = {'resi': .93}.get(wie, 1.)
    zak, oor = (x + .30, -.02, .86), (x + .29 * s, .20, 1.36 * s)
    e = weg or 98
    P = [lijn((-1, zak[i]), (pakt + .25, zak[i]), (pakt + .95, oor[i]), (e, oor[i]), (e + .7, zak[i]), (99, zak[i])) for i in range(3)]
    R = [lijn((-1, a), (pakt + .25, a), (pakt + .95, b), (e, b), (e + .7, a), (99, a)) for a, b in ((-.1, -.30), (.05, -.10), (-.95, .92))]
    l = dict(uitrusting=uitrusting, x=x, y=0, houding=H(houding), beweging=dict(zaad=zaad, pas=.42, aandacht=[[0, None]], acties=[[round(a, 2), b, c] for a, b, c in acties]),
             raak=[[round(max(-1, pakt - .1), 2), round(e + .8, 2), 'L', dict(plek=P, wijst=R)]], draagt=[[round(pakt + .3, 2), round(e + .55, 2), 'L', TELSTAND]], **k)
    q = stemrij(wie, ids)
    if q:
        l['stem'] = q
    return l


TELSTAND = dict(rz=-110, rx=0)
# 5. Onkel neemt op
ids = ['05']
t = zin(0, '05', .95)
duur = t + .25
pakt = T('05', 'Es', -.1)
on = beller('onkel', 'dracht', [[0, praat()], [.45, dict(L=[.34, -.12, .95], R=[-.40, -.32, 1.20], mond=[.7, 0, 0], verr=1, hoedop=.05)], [pakt, dict(R=[-.36, -.30, 1.0], mond=[0, .5, 0], verr=1)], [T('05', 'Bergretter', -.15), dict(R=[-.20, -.34, 1.06], mond=[0, .5, .2], romp=[-4, 0, 0], frons=.3)]], ids, pakt, acties=[(.45, 'hop', .08), (T('05', 'Apparat'), 'knik', .9)], zaad=5)
groepje = lambda leden: dict(soort='groep', camera=CAM, leden=leden)
schrijf('s05', ids, duur, achtergrond=decor('zentrale', duur, 1.55, 1.62, .56, .50), **DAG, lagen=[SNEEUW, groepje(dict(onkel=on)), *ondertitels(ids, duur)])

# 6. Resi belt van thuis
ids = ['06']
t = zin(0, '06', .35)
duur = t + .4
re_ = beller('resi', 'resi', [[0, dict(R=[-.33, -.08, .97], mond=[0, .4, .3])], [T('06', 'Bring', -.1), dict(R=[-.34, -.36, 1.10], mond=[0, .5, .3], verr=.5)]], ids, -3, acties=[(V['06'] + .3, 'knik', .7), (T('06', 'Brot'), 'knik', 1)], zaad=6)
schrijf('s06', ids, duur, achtergrond=dict(naam='skihut_binnen', zoom=[[0, 1.18], [duur, 1.25]], x=.5, y=.5), **BINNEN, lagen=[groepje(dict(resi=re_)), bord('Resi', 'thuis, met lege broodtrommel', .2, duur + 1), *ondertitels(ids, duur)])

# 7. brood meebrengen; het huis is decor
ids = ['07']
t = zin(0, '07', .30)
duur = t + .55
gut, echt = T('07', 'Na', -.1), T('07', 'Die', -.1)
on = beller('onkel', 'dracht', [[0, dict(R=[-.12, -.36, 1.05], mond=[.2, 0, .2], frons=-1)], [T('07', 'Ein', -.1), dict(R=[-.34, -.30, 1.0], mond=[0, .3, 0], kijk=[0, 1], knip=.3)], [gut, praat(verr=.5)], [T('07', 'Haus', -.1), toonR()], [echt, praat(mond=[0, .5, .4])]], ids, -3, gut - .3, acties=[(V['07'] + .2, 'knik', 1), (T('07', 'Brot'), 'knik', .8), (echt + .2, 'knik', .8)], zaad=5)
schrijf('s07', ids, duur, achtergrond=decor('zentrale', duur, 1.55, 1.62, .56, .50), **DAG, lagen=[SNEEUW, groepje(dict(onkel=on)), bord('Alleen decor', 'niet voor echte noodgevallen', T('07', 'Haus'), echt), bord('Echte bergredding', 'een andere plek in het dorp', echt + .05, duur + 1), *ondertitels(ids, duur)])

# ================================================================ 8. de kerk
ids = ['08']
t = zin(0, '08', .30)
duur = t + 1.2
toren = T('08', 'Der', -.1)
on = figuur('onkel', .79, Y + .01, .34, [[0, toonR()], [T('08', 'Die', -.1, 1), praat()], [toren, toonR(R=[-.44, -.32, 1.22], **hoofdop, mond=[.4, .3, 0], verr=1)], [E('08', .05), dict(L=[.10, -.36, 1.02], R=[-.10, -.36, 1.02], hoofd=[-12, 0, -8], kijk=[-.4, 1], mond=[.5, 0, .2], verr=1)]],
            ids, kijk=[(V['08'], .3), (T('08', 'Die', -.1, 1), None), (toren, .3)], zaad=7)
schrijf('s08', ids, duur, achtergrond=decor('kerk', duur, 1.0, 1.06, .45, .45), **DAG, lagen=[SNEEUW, on, bord('Toren van 42 meter', '', toren + .1, duur + 1, y=.085), *ondertitels(ids, duur)], shots=[shot(0, duur, 1., .5, .5, 1.06)])

# ================================================================ 9. te voet door het dorp
ids = ['09']
duur = zin(0, '09', .45) + .8
TEMPO = .30                                                            # beeldbreedtes per seconde
grond = lijn((-3, -3 * TEMPO), (-1, -TEMPO), (duur + 1, (duur + 1) * TEMPO), (duur + 3, (duur + 3) * TEMPO))
mee_ = lambda f, x0: lijn((-3, x0 + 3 * f * TEMPO), (-1, x0 + f * TEMPO), (duur + 1, x0 - (duur + 1) * f * TEMPO), (duur + 3, x0 - (duur + 3) * f * TEMPO))
drijf = lijn(*((i * .5 - 1, .47 + .03 * math.sin(.8 * (i * .5 - 1))) for i in range(int(duur * 2) + 8)))
nicht, knie = T('09', 'Nicht', -.1), T('09', 'Das', -.1)
on = figuur('onkel', drijf, .705, .39, [[0, los()], [V['09'] - .1, praat(eigen_armen=1)], [T('09', 'Ein', -.1), los(mond=[0, .4, .4])], [nicht, vinger(eigen_armen=1)], [knie, dict(L=[.34, -.30, .98], R=[-.34, -.30, .98], eigen_armen=1, mond=[0, .4, .5], hoofd=[8, 0, 0])], [E('09', .1), los()]], ids, pas=.45, wereld=grond, zaad=8, acties=[(knie + .3, 'knik', .8)])
schrijf('s09', ids, duur, achtergrond=dict(naam='winterpad_brandalm', zoom=1.7, x=lijn((0, .45), (duur, .55)), y=.36), **DAG,
        lagen=[ding('dorpsstraat', mee_(.42, 1.5), .455, 4.7, belicht=False), ding('sneeuwstrook', mee_(1., 2.1), .805, 5.0, belicht=False), dict(SNEEUW, aantal=110), on,
               dict(soort='voorgrond', naam='denneboom', x=mee_(1.75, 2.1), y=1.06, breedte=.50, wazig=9, donker=.35), dict(soort='voorgrond', naam='denneboom', x=mee_(1.75, 5.2), y=1.08, breedte=.56, wazig=11, donker=.35),
               bord('Wandelroute', 'in het spoor van de bergredders', T('09', 'Ein'), nicht), bord('4,6 kilometer', 'ongeveer 1 uur en 45 minuten', nicht + .05, duur + 1), *ondertitels(ids, duur)], shots=[shot(0, duur, 1.0, .5, .5, 1.05)])

# ================================================================ 10. Emilies Hof
ids = ['10']
t = zin(0, '10', .30)
duur = t + 1.1
wirk, win, priv = T('10', 'In', -.1), T('10', 'Im', -.1), T('10', 'Das', -.1)
on = figuur('onkel', op(.80, .76, .0, 1.), Y, .37, [[0, wijd(verr=1, mond=[0, .8, .3])], [T('10', 'Emilies', -.1), toonR()], [wirk, praat()], [T('10', 'vierhundert', -.15), wijd(verr=1)], [win, vinger()], [priv, dict(L=[.13, -.36, 1.30], wL=1, R=[-.34, -.10, .96], mond=[.4, .1, .2], frons=.2)]],
            ids, kijk=[(V['10'], .35), (wirk, None)], acties=[(T('10', 'gell'), 'knik', 1), (priv + .2, 'knik', .7)], zaad=9)
schrijf('s10', ids, duur, achtergrond=decor('hof', duur, 1.0, 1.06), **DAG, lagen=[SNEEUW, on, bord('Emilies Hof', 'de boerderij uit de serie', V['10'] + .4, wirk), bord('Pernerhof', 'meer dan 400 jaar oud', wirk + .05, win), bord('Alleen van buiten kijken', 'privéterrein, auto beneden laten', win + .05, duur + 1), *ondertitels(ids, duur)],
        shots=[shot(0, win - .05, 1., .5, .5, 1.05), shot(win, duur, 1.5, .70, .51, 1.6)])

# ================================================================ 11. Hotel Petershof = Hotel Lindenhof
ids = ['11']
t = zin(0, '11', .30)
duur = t + .9
wahr, wirt, film = T('11', 'ist', -.35), T('11', 'Und', -.1), T('11', 'Er', -.1)
on = figuur('onkel', .165, Y, .345, [[0, dict(basis='denk', wL=1, mond=[0, .4, .2])], [wahr, toonL()], [wirt, dict(basis='schrik', L=[.42, -.32, 1.24], R=[-.42, -.32, 1.24], mond=[0, .7, .2])], [film, praat(L=[.38, -.34, 1.14])], [E('11', .05), dict(basis='trots', knip=0)]],
            ids, kijk=[(wahr, .7), (wirt, None)], acties=[(wirt + .1, 'hop', .05), (film + .3, 'knik', .8)], zaad=10)
schrijf('s11', ids, duur, achtergrond=decor('petershof', duur, 1.0, 1.06), **DAG, lagen=[SNEEUW, on, bord('Hotel Petershof', 'zo heet het in de serie', V['11'], wahr), bord('Hotel Lindenhof', 'zo heet het echt', wahr + .05, wirt, tag='@lindenhof_ramsau'), bord('De baas is bergredder', 'en adviseur van de serie', wirt + .1, duur + 1), *ondertitels(ids, duur)],
        shots=[shot(0, wirt - .05, 1., .5, .5, 1.05), shot(wirt, duur, 1.6, .30, .51, 1.6)])

# ================================================================ 12. Brandalm: honger, en Kasnocken aan tafel
def knip(naam, n, i, j, V0, staart):
    """Knipt woorden i..j uit zin n tot een eigen zin 'naam', begint op V0. Geeft de duur."""
    w = W[n]
    a = 0. if i == 0 else max(w[i - 1][0] + w[i - 1][1], w[i][0] - .12)
    b = w[-1][0] + w[-1][1] + .25 if j == len(w) else min(w[j][0] - .02, w[j - 1][0] + w[j - 1][1] + .20)
    W[naam], V[naam] = [[round(x[0] - a, 3), x[1], x[2]] for x in w[i:j]], V0
    Z[naam] = dict(id=naam, wie=Z[n]['wie'])
    if os.path.exists(f'{M}/stem/{n}.mp3'):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-i', f'{M}/stem/{n}.mp3', '-t', f'{b - a:.3f}', '-af', f'afade=t=in:d=0.01,afade=t=out:st={b - a - .03:.3f}:d=0.03', '-b:a', '192k', f'{M}/stem/{naam}.mp3'], check=True)
        json.dump(W[naam], open(f'{M}/stem/{naam}.json', 'w', encoding='utf-8'), ensure_ascii=False)
    return round(V0 + b - a + staart, 2)


w12 = W['12']
ik = next(i for i, x in enumerate(w12) if x[2].startswith('Und'))      # de zin loopt over twee beelden: buiten en aan tafel
EET = dict(R=[-.30, -.34, 1.00], mond=[0, .3, .5])
MOND_, KOM = dict(EET, L=[.24, -.44, 1.235], mond=[0, .9, 0], verr=.4), dict(EET, L=[.16, -.46, 1.06])
d12, n12 = Z['12']['de'].split(), Z['12']['nl']
duur = knip('12a', '12', 0, ik, .30, .30)
Z['12a'].update(de=' '.join(d12[:ik]), nl=n12[:2])
ids, alm = ['12a'], T('12a', 'Auf', -.1)
on = figuur('onkel', lijn((-2, 1.2), (-.6, 1.02), (.9, .775), (60, .775)), Y, .345, [[0, los()], [V['12a'] - .1, dict(L=[.13, -.36, .98], R=[-.13, -.36, .96], mond=[0, .4, 0], frons=-1, romp=[6, 0, 0])], [alm, toonR()]], ids, kijk=[(alm, .4)], zaad=11)
schrijf('s12a', ids, duur, achtergrond=decor('brandalm', duur), **DAG, lagen=[SNEEUW, on, bord('Brandalm', '1600 meter, ook een filmplek', alm, duur + 1, tag='@brandalm_am_dachstein'), *ondertitels(ids, duur)], shots=[shot(0, duur, 1., .5, .5, 1.06)])
duur = knip('12b', '12', ik, len(w12), .55, .75)
Z['12b'].update(de=' '.join(d12[ik:]), nl=n12[2:])
ids, mm, nog = ['12b'], T('12b', 'M', -.05), T('12b', 'Diese', -.1)
K = [[0, dict(EET, L=[.32, -.38, 1.04])], [mm - .95, KOM], [mm - .45, MOND_], [mm - .02, dict(EET, L=[.34, -.38, 1.10], knip=1, mond=[0, 0, .8], hoofd=[-6, 6, 0])], [nog, dict(EET, L=[.36, -.36, 1.16], mond=[0, .5, .5], verr=.6)], [E('12b', .1), dict(KOM, mond=[0, .2, .9])]]
on = figuur('onkel', .5, .80, .50, K, ids, acties=[(mm, 'kauw', max(.7, nog - mm - .1)), (nog + .3, 'knik', .8)], zaad=12,
            vast=[dict(naam='planai_kasnockerl', hand='R', breedte=.40, anker=[.12, .50]), dict(naam='lepel', hand='L', breedte=.052, anker=[.5, .30], draai=[[0, -15], [mm - .80, -15], [mm - .35, -138], [mm + .02, -138], [mm + .45, -15], [E('12b', -.2), -15]])])
schrijf('s12b', ids, duur, achtergrond=dict(naam='brandalm_binnen', zoom=[[0, 1.25], [duur, 1.32]], x=.5, y=.50), **BINNEN, lagen=[on, bord('Kasnocken', 'deegknoedeltjes met Stiermarkse kaas', .2, nog), *ondertitels(ids, duur)])

# ================================================================ 13. Gletscherbahn: Onkel op het dakbalkon van de cabine
ids = ['13']
t = zin(0, '13', .40)
duur = t + 1.4
stut, kijk_ = T('13', 'ohne', -.1), T('13', 'Bitte', -.1)
BAAN = lambda q: (q + 1) / (duur + 2)                                   # 0..1; de kabel loopt in beeld van (.73, .27) naar (.563, .300)
def cabine(t):
    d = 31.7 + (44. - 31.7) * BAAN(t)                                  # afstand tot de kijker, dus hoe groot hij is
    b = .56 * 31.7 / d
    u = (1 / 31.7 - 1 / d) / (1 / 31.7 - 1 / 44.)
    return .73 + (.563 - .73) * u - .198 * b, .270 + .030 * u + .355 * b, b


TT = [-1 + (duur + 2) * i / 14 for i in range(15)]
lijn3 = lambda f: dict(lijn=[[round(t, 2), round(f(*cabine(t)), 4)] for t in TT])
cx, cy, B_ = lijn3(lambda x, y, b: x), lijn3(lambda x, y, b: y), lijn3(lambda x, y, b: b)
on = figuur('onkel', lijn3(lambda x, y, b: x - .17 * b), lijn3(lambda x, y, b: y + .075 * b), lijn3(lambda x, y, b: b * .335),
            [[0, wijd(verr=1)], [T('13', 'Tausend', -.1), praat(**hoofdop)], [T('13', 'acht', -.1), vinger()], [stut, dict(L=[.34, -.36, 1.10], R=[-.34, -.36, 1.10], mond=[0, .4, 0], verr=1)], [kijk_, dict(L=[.16, -.36, 1.28], R=[-.16, -.36, 1.28], mond=[.3, .2, 0], frons=-1, verr=1, knip=1)]], ids, zaad=13, schaduw=False)
schrijf('s13', ids, duur, achtergrond=dict(naam='ramsau_baan', zoom=1.0), **DAG, lagen=[SNEEUW, on, ding('ramsau_cabine', cx, cy, B_, belicht=False), bord('Dachstein-Gletscherbahn', '1000 meter omhoog in 8 minuten', .25, stut, tag='@dachstein_gletscher'), bord('Geen enkele mast', '', stut + .05, duur + 1), *ondertitels(ids, duur)])

# ================================================================ 14. de hangbrug: eerst van ver, dan van dichtbij
w14 = W['14']
ig = next(i for i, x in enumerate(w14) if x[2].startswith('Ganz'))
d14, n14 = Z['14']['de'].split(), Z['14']['nl']
duur = knip('14a', '14', 0, ig, .35, .25)
Z['14a'].update(de=' '.join(d14[:ig]), nl=n14[:3])
ids = ['14a']
on = figuur('onkel', lijn((-1, .16), (.4, .20), (duur + 1, .52)), lijn((-1, .404), (.4, .407), (duur + 1, .428)), .125, [[0, los(L=[.30, -.24, 1.0], R=[-.30, -.24, 1.0], mond=[0, .4, .3])], [T('14a', 'Und', -.1), dict(L=[.34, -.30, 1.08], R=[-.34, -.30, 1.08], mond=[.3, .3, 0], verr=1, eigen_armen=1)]], ids, zaad=14, pas=.50, schaduw=False)
schrijf('s14a', ids, duur, achtergrond=dict(naam='ramsau_brugzij', zoom=1.0), **DAG, lagen=[on, ding('ramsau_brughek', .5, .5, 1.0, belicht=False), SNEEUW, bord('Hängebrücke', '100 meter lang, 1 meter breed', .3, T('14a', 'Und')), bord('400 meter diep', 'de hoogste hangbrug van Oostenrijk', T('14a', 'Und', .1), duur + 1, tag='@dachstein_gletscher'), *ondertitels(ids, duur)],
        shots=[shot(0, duur, 1.35, .40, .48, 1.0)])
duur = knip('14b', '14', ig, len(w14), .35, .9)
Z['14b'].update(de=' '.join(d14[ig:]), nl=n14[3:])
ids = ['14b']
een, nog = T('14b', 'Ein', -.15), T('14b', 'noch', -.15)
RAND = dict(L=[.44, -.22, 1.02], R=[-.44, -.22, 1.02], eigen_armen=1)
tril = [[een + q, dict(RAND, vL=[.17, -.10 if q < .7 else 0, .10 if q < .4 else 0], mond=[.4, 0, 0], frons=-1, kijk=[0, -1], hoofd=[10, 0, 0])] for q in (0., .45)]
on = figuur('onkel', .5, lijn((-1, .770), (een, .770), (een + .7, .785), (nog + .2, .785), (nog + .9, .800), (60, .800)), lijn((-1, .40), (een, .40), (een + .7, .425), (nog + .2, .425), (nog + .9, .45), (60, .45)),
            [[0, dict(RAND, mond=[.2, .2, 0], frons=-1, knip=1)], [een, dict(RAND, mond=[.3, .3, 0], frons=-1, kijk=[0, -1], hoofd=[10, 0, 0], heup=[.05, 0, -.03])], [nog, dict(RAND, mond=[.3, .3, 0], frons=-.6, verr=1, heup=[-.05, 0, -.03])], [E('14b', .1), dict(RAND, mond=LACH, verr=1)]], ids, zaad=15, schaduw=False)
schrijf('s14b', ids, duur, achtergrond=decor('brug', duur, 1.0, 1.10, .5, .5), **DAG, lagen=[SNEEUW, on, *ondertitels(ids, duur)])

# ================================================================ 15. Treppe ins Nichts
ids = ['15']
t = zin(0, '15', .35)
duur = t + .9
glas, knie = T('15', 'am', -.1), T('15', 'Meine', -.1)
BIB = [[knie + .13 * i, dict(L=[.30, -.30, .92], R=[-.30, -.30, .92], mond=[0, .4, .3], frons=-1, heup=[.030 * (-1) ** i, 0, -.07], kijk=[0, -1 if i < 9 else 0], vaart=2.2)] for i in range(int((duur - knie) / .13) + 1)]
on = figuur('onkel', .635, .735, .43, [[0, toonR(verr=1)], [T('15', 'Vierzehn', -.1), praat()], [glas, dict(L=[.36, -.34, 1.02], R=[-.36, -.34, 1.02], mond=[.4, .3, 0], verr=1, kijk=[0, -1], hoofd=[10, 0, 0])], *BIB], ids, kijk=[(V['15'], .3), (T('15', 'Vierzehn'), None)], zaad=16, schaduw=False)
schrijf('s15', ids, duur, achtergrond=decor('treppe', duur, 1.0, 1.05), **DAG, lagen=[SNEEUW, on, bord('Trap naar het Niets', '14 treden, dan alleen nog glas', V['15'] + .3, knie, tag='@dachstein_gletscher'), *ondertitels(ids, duur)],
        shots=[shot(0, knie - .05, 1., .5, .5, 1.05), shot(knie, duur, 1.35, .60, .60, 1.45)])

# ================================================================ 16. de Hoher Dachstein
ids = ['16']
t = zin(0, '16', .35)
duur = t + 1.9
hoch, best = T('16', 'Der', -.1), T('16', 'So', -.1)
on = figuur('onkel', .27, Y, HG, [[0, toonL(verr=1, mond=[0, .8, .3])], [hoch, toonL(**hoofdop)], [T('16', 'Der', -.1, 1), wijd()], [best, hart(knip=.4)], [E('16', .1), hart(hoofd=[-6, 0, 14], kijk=[.8, .6])]], ids, kijk=[(hoch, .55), (best, None), (E('16', .1), .7)], zaad=17)
schrijf('s16', ids, duur, achtergrond=decor('top', duur, 1.30, 1.05, .5, .48), licht=dict(DAG['licht'], sterkte=.16), lagen=[on, dict(SNEEUW, aantal=30), bord('Hoher Dachstein', '2995 meter', hoch, T('16', 'Der', -.1, 1), tag='@dachstein_gletscher'), bord('De hoogste berg', 'van Stiermarken', T('16', 'Der', 0, 1), best), *ondertitels(ids, duur)])

# ================================================================ 17. de echte redders
ids = ['17']
t = zin(0, '17', .55)
duur = t + 1.1
held, twee, vrij, dank = T('17', 'Die', -.1), T('17', 'Zwei', -.1), T('17', 'Alle', -.1), T('17', 'Danke', -.15)
HOED = dict(L=[.13, -.40, 1.13], R=[-.32, -.12, .95], hoedaan=0)
on = figuur('onkel', .215, Y, HG, [[0, dict(HOED, mond=ERNST)], [held, dict(HOED, mond=ERNST, R=[-.36, -.32, 1.02])], [twee, dict(HOED, R=[-.44, -.28, 1.04], mond=STIL, draai=14)], [vrij, dict(HOED, mond=STIL)], [dank, dict(HOED, mond=[0, .3, .7], romp=[14, 0, 0], hoofd=[10, 0, 0])], [E('17', .1), dict(HOED, mond=LACH)]], ids,
            kijk=[(twee, .7), (vrij, None), (dank, .7)], zaad=18, vast=[dict(naam='hoed', hand='L', breedte=.23, anker=[.5, .62])])
rust = dict(L=[.34, -.10, .93], R=[-.34, -.10, .93], mond=[0, 0, .35], draai=-10)
red = [figuur('redder', q, y_, h_, [[0, rust], [dank + .5 + .15 * i, dict(rust, mond=[0, 0, .9])]], (), kijk=[(held + .2 * i, .25), (vrij, None), (dank, .25)], acties=[(dank + .8 + .2 * i, 'knik', .8)], zaad=30 + i) for i, (q, y_, h_) in enumerate(((.850, .705, .340), (.500, .705, .340), (.675, .728, .360)))]
schrijf('s17', ids, duur, achtergrond=decor('dorp', duur, 1.0, 1.05, .55), **GOUD, lagen=[dict(SNEEUW, aantal=40), *red, on, bord('De echte helden', '', held, twee), bord('62 bergredders', 'vrijwillig, in hun vrije tijd', twee + .05, dank, tag='@bergrettung_ramsaudachstein'), bord('Noodnummer 140', 'in de bergen van Oostenrijk', dank + .05, duur + 1), *ondertitels(ids, duur)], shots=[shot(0, duur, 1., .5, .5, 1.05)])

# ================================================================ 18-20. avond in het dorp, en het brood
ids = ['18', '19', '20']
t = zin(0, '18', .40)
t = zin(t, '19', .75)
t = zin(t, '20', .45)
duur = t + .9
kom, schrik, weg = E('18', -.6), V['20'] - .1, T('20', 'Ich', -.05)
on = figuur('onkel', lijn((-2, .40), (weg, .40), (weg + .9, .05), (weg + 1.6, -.35), (60, -.60)), Y, HG,
            [[0, wijd()], [T('18', 'Welchen', -.1), praat()], [T('18', 'Schreibt', -.1), hart(L=[.36, -.36, 1.16])], [V['19'], los(mond=[.2, 0, 0], verr=1)], [schrik, dict(basis='schrik', L=[.42, -.30, 1.30], R=[-.42, -.30, 1.30], mond=[.8, 0, 0], verr=1)], [weg, dict(L=[.36, -.36, 1.10], R=[-.36, -.36, 1.10], mond=[0, .6, .2], romp=[8, 0, 0], eigen_armen=1)]],
            ids, kijk=[(V['19'] - .05, .85), (T('20', 'Tsch', -.05), None)], acties=[(T('18', 'Schreibt', .2), 'knik', .8), (schrik, 'hop', .10)], zaad=19, pas=.24)
re_ = figuur('resi', lijn((-2, 1.40), (kom - .2, 1.35), (kom + 1.3, .80), (60, .80)), Y, HG * .95, [[0, los(sjaal=1)], [V['19'] - .1, dict(L=[.33, -.08, .98], R=[-.36, -.36, 1.10], mond=[0, .5, .1], frons=.5, verr=.4, sjaal=1)], [schrik + .2, dict(L=[.33, -.08, .98], R=[-.33, -.08, .98], mond=[0, 0, .3], frons=.4, sjaal=1)], [weg + .7, dict(L=[.33, -.08, .98], R=[-.33, -.08, .98], mond=LACH, sjaal=1)]],
             ids, kijk=[(0, .4), (weg + .8, .1)], acties=[(weg + .7, 'schud', .9)], zaad=20, pas=.36)
schrijf('s18', ids, duur, achtergrond=decor('dorp', duur, 1.05, 1.0), nacht=dict(ramen_vanaf=0), licht=dict(x=.62, y=.52, straal=.85, kleur=[255, 205, 140], sterkte=.35, diepte=.34, flakker=False), lagen=[dict(SNEEUW, aantal=120), on, re_, bord('Welke plek eerst?', 'Schrijf het in de reacties', T('18', 'Welchen'), E('18', .5)), bord('Tot de volgende keer!', '@de.ski.schnitzel', T('20', 'Tsch', -.3), duur + 1), *ondertitels(ids, duur)],
        shots=[shot(0, V['19'] - .2, 1., .5, .5, 1.06)])

# ================================================================ film
OV = .30
start, t = {}, 0.
for s in scenes:
    n = s['bestand'][:-5]
    start[n] = t
    t += DUUR[n] - OV
tot = t + OV
MUZ = lambda b, v, a, e, i=1.2, u=1.6: dict(bestand=f'../../muziek/{b}.mp3', volume=v, van=round(a, 2), tot=round(e, 2), invloeien=i, uitvloeien=u)
muziek = [MUZ('stubenlichtlied', .22, 0, start['s09'] + .5, .3), MUZ('oesterreich-ausm-bilderbuch', .16, start['s09'] - .5, start['s13'] + .5), MUZ('die-berge-leuchten', .16, start['s13'] - .5, start['s17'] + .4), MUZ('stubenlichtlied', .20, start['s17'] - .5, tot, 1.5, 2.2)]
wind = [[round(start['s13'], 2), round(start['s17'], 2), 1.0]]
json.dump(dict(scenes=scenes, overgang=OV, muziek=muziek, wind=wind), open(f'{M}/film.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(f'{len(scenes)} scenes, {tot:.1f} s', {k: round(v, 1) for k, v in DUUR.items()})
