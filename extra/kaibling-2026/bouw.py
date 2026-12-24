"""Schrijft de scènes (s*.json) en film.json van de Hauser Kaibling-film (tweede kerstdag). Alle tijden volgen de woorden van de ingesproken zinnen.

  python bouw.py                 daarna: python ../../animatie-studio/plak.py film.json <uit.mp4>
Opzet als extra/reiteralm-2026/bouw.py: een zin kan over meer decors lopen, Deel knipt de stem op een pauze tussen twee woorden.
Zolang stem/ ontbreekt, rekent dit bestand met geschatte woordtijden en stilte (map proef/), om de beelden vast te bekijken.
"""
import json
import math
import os
import subprocess

M = os.path.dirname(os.path.abspath(__file__))
OV = .30                                   # overvloeien tussen twee scènes
TAG = '@de.ski.schnitzel'
Z = {z['id']: z for z in json.load(open(f'{M}/zinnen.json', encoding='utf-8'))['zinnen']}
STEM = 'stem' if all(os.path.exists(f'{M}/stem/{n}.json') for n in Z) else 'proef'
S = []

if STEM == 'proef':
    os.makedirs(f'{M}/proef', exist_ok=True)
    for n, z in Z.items():
        t, w = 0., []
        for x in z['de'].split():
            w.append([round(t, 3), round(.055 * len(x) + .08, 3), x.strip('.,!?:')])
            t += .06 * len(x) + .12 + (.35 if x[-1] in '.!?:' else .15 if x[-1] == ',' else 0)
        json.dump(w, open(f'{M}/proef/{n}.json', 'w', encoding='utf-8'), ensure_ascii=False)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', f'{t + 1:.2f}', f'{M}/proef/{n}.mp3'], check=True)


def woorden(n):
    return json.load(open(f'{M}/{STEM}/{n}.json', encoding='utf-8'))


def plek(n, woord, k=0):
    """Index van het k-de woord dat zo begint."""
    return [i for i, x in enumerate(woorden(n)) if x[2].startswith(woord)][k]


class Deel:
    """Stuk van een zin: stem uitgeknipt van woord a tot woord b (niet meegerekend), in de scène vanaf V seconden."""

    def __init__(s, naam, n, a=None, b=None, V=.35, staart=.35):
        w = woorden(n)
        zoek = lambda q: plek(n, *q) if isinstance(q, tuple) else plek(n, q)
        i, j = zoek(a) if a else 0, zoek(b) if b else len(w)
        begin = 0 if not i else max(w[i - 1][0] + w[i - 1][1], w[i][0] - .12)
        eind = w[-1][0] + w[-1][1] + .25 if j == len(w) else min(w[j][0] - .01, w[j - 1][0] + w[j - 1][1] + .15)
        s.naam, s.V = naam, V
        s.w = [[round(x[0] - begin, 3), x[1], x[2]] for x in w[i:j]]
        L = eind - begin
        os.makedirs(f'{M}/knip', exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{begin:.3f}', '-i', f'{M}/{STEM}/{n}.mp3', '-t', f'{L:.3f}', '-ac', '1', '-ar', '48000',
                        '-af', f'afade=t=in:d=0.01,afade=t=out:st={L - .03:.3f}:d=0.03', f'{M}/knip/{naam}.wav'], check=True)
        json.dump(s.w, open(f'{M}/knip/{naam}.json', 'w', encoding='utf-8'), ensure_ascii=False)
        s.duur = round(V + L + staart, 2)

    def t(s, woord, k=0, d=0.):
        return round([x[0] for x in s.w if x[2].startswith(woord)][k] + s.V + d, 2)

    def stem(s):
        return dict(bestand=f'knip/{s.naam}.wav', van=s.V, woorden=f'knip/{s.naam}.json')


def sub(d, *delen):
    """(beginwoord of tijd, tekst): elke ondertitel blijft staan tot de volgende begint."""
    T = [d.V - .1 if x is None else (x if isinstance(x, (int, float)) else d.t(*x) if isinstance(x, tuple) else d.t(x)) - .05 for x, _ in delen] + [d.duur]
    return [dict(soort='ondertitel', tekst=y, van=round(max(0, a), 2), tot=round(b, 2)) for (_, y), a, b in zip(delen, T, T[1:])]


def bord(kop, tekst='', van=.15, tag='', tot=None, y=.165, breedte=.84):
    return dict(soort='bord', kop=kop, tekst=tekst, x=.5, y=y, breedte=breedte, touw=True, van=round(van, 2), **(dict(tag=tag) if tag else {}), **(dict(tot=round(tot, 2)) if tot else {}))


def scene(d, decor, onkel, lagen, voor=(), **extra):
    """onkel: een laag, of een lijst lagen (bv. een andere outfit vanaf een tijdstip)."""
    O = [dict(soort='onkel', **o) for o in (onkel if isinstance(onkel, list) else [onkel])]
    for o in O:
        o['stem'] = d.stem()
    a = decor if isinstance(decor, dict) else dict(naam=decor, zoom=[[0, 1.0], [d.duur, 1.05]])
    s = dict(formaat='reel', duur=d.duur, stijl='jaren50', vloeiend='licht', crf=16, achtergrond=a, lagen=[*voor, *O, *lagen], **extra)
    pad, tekst = f'{M}/{d.naam}.json', json.dumps(s, indent=1, ensure_ascii=False)
    if not os.path.exists(pad) or open(pad, encoding='utf-8').read() != tekst:      # ongewijzigde scènes hoeven niet opnieuw gerenderd
        open(pad, 'w', encoding='utf-8').write(tekst)
    S.append(dict(bestand=f'{d.naam}.json', stem=f'knip/{d.naam}.wav', stem_van=d.V))


DAG = dict(licht=dict(x=.86, y=.30, straal=.8, kleur=[255, 226, 160], schaduw=[.55, .62, .92], diepte=.32, flakker=False, sterkte=.45))
NACHT = lambda x, y, r=.8, k=(205, 218, 255), s=.3: dict(licht=dict(x=x, y=y, straal=r, kleur=list(k), sterkte=s, diepte=.3, flakker=False))
SNEEUW = dict(soort='sneeuw', aantal=70)
SKI = dict(uitrusting='ski')
BOD = dict(basis='armen_wijd', L=[.40, -.34, 1.10], R=[-.34, -.06, .97])               # iets in zijn linkerhand (rechts in beeld) aanbieden
BODR = dict(basis='armen_wijd', R=[-.40, -.34, 1.10], L=[.34, -.06, .97])              # en in zijn rechterhand
HUT = dict(x=.80, y=.86, hoogte=.36, **SKI)
LINKS = dict(HUT, x=.20)


def hut(naam, zoom=1.0):
    return dict(naam=f'kaibling_{naam}', x=.5, y=.6, zoom=zoom)


MAAT = dict(schaap=1030 / 940, schaap_bloot=1030 / 940, schaap_loop=1.01, schaap_ski=.96, schaap_kop=1040 / 760, schaap_zwem=1120 / 860, schaap_dans=1330 / 800)


def dier(naam, P, b, hop=0., tel=3.2, links=False, wieg=0., nacht=False, **kw):
    """Het schaap. P = [(t, x, onderkant), ...]; b = breedte (getal of [(t, breedte)]); hop = sprongetjes, tel = stappen per seconde, wieg = heen en weer (graden)."""
    lijn = lambda K, t: K[0][1] if t <= K[0][0] else next((a[1] + (c[1] - a[1]) * (t - a[0]) / max(1e-6, c[0] - a[0]) for a, c in zip(K, K[1:]) if t <= c[0]), K[-1][1])
    BB = b if isinstance(b, list) else [(0, b)]
    t0, t1 = P[0][0], max(P[-1][0], P[0][0] + .01)
    n = max(1, int(round((t1 - t0) * tel * 4))) if hop or wieg else 0
    T = [t0 + (t1 - t0) * i / n for i in range(n + 1)] if n else sorted({p[0] for p in P} | {q[0] for q in BB if t0 <= q[0] <= t1})
    px, py = [(t, x) for t, x, _ in P], [(t, y) for t, _, y in P]
    X, Y, B, D = [], [], [], []
    for t in T:
        w, f = lijn(BB, t), math.pi * tel * (t - t0)
        X.append([round(t, 2), round(lijn(px, t), 4)])
        Y.append([round(t, 2), round(lijn(py, t) - w * MAAT[naam] * .5625 / 2 - hop * abs(math.sin(f)), 4)])
        B.append([round(t, 2), round(w, 4)])
        D.append([round(t, 2), round(wieg * math.sin(f), 1)])
    return dict(soort='ding', naam=f'kaibling_{naam}' + ('_l' if links else ''), x=X, y=Y, breedte=B, **(dict(draai=D) if wieg else {}), belicht=False, **(dict(helder=True) if nacht else {}), **kw)


def bochten(d, x0=.62, h0=.10, h1=.46, y0=.47, y1=.86, tot=None, slag=.13, stap=.85, einde=()):
    """Slalom naar de kijker toe: steeds groter, van links naar rechts leunend."""
    tot = tot or d.duur
    X, Yy, H, K, t, i = [], [], [], [], 0., 0
    while True:
        u = min(1, t / tot)
        v = u ** 1.6
        s = 1 if i % 2 else -1
        X.append([round(t, 2), round(.5 + (x0 - .5) * (1 - u) + s * slag * (.25 + .75 * v) * (0 if u == 1 else 1), 3)])
        Yy.append([round(t, 2), round(y0 + (y1 - y0) * v, 3)])
        H.append([round(t, 2), round(h0 + (h1 - h0) * v, 3)])
        if u == 1:
            break
        K.append([round(t, 2), dict(basis='ski_daal', draai=-42 * s, kantel=9 * s)])
        t, i = min(tot, t + stap), i + 1
    return dict(x=X, y=Yy, hoogte=H, houding=K + [[round(tot - .1, 2), 'ski_juich'], *einde], **SKI)



KAAL = dict(hoedaan=0)                                                                 # zonder hoed, na de diefstal
DICHT = lambda q, e, x=.70, z=1.42: [dict(van=0, zoom=1., naar=1.05, tot=q), dict(van=q, zoom=z, x=x, y=.60, naar=z + .06, tot=e)]

# ---------- 1 in het dal: hoed af, helm op, hoed weg
d = Deel('s01a', '01', None, 'Also')
g, h = d.t('Schafe') - .1, d.t('Hauser') - .1
scene(d, dict(hut('dal'), zoom=[[0, 1.10], [d.duur, 1.0]]),
      dict(x=.40, y=.86, hoogte=.42, houding=[[0, 'zwaai'], [d.t('Heute') - .1, 'armen_wijd'], [g, 'vertel'], [d.t('acht') - .1, 'trots']]),
      [bord('Hauser Kaibling', '15 hutten · 1 hoed · 1 schaap', van=.1, tot=g, tag='@hauserkaibling'), bord('De berg van de schapen', 'meer dan 800 in de zomer', van=g + .05), SNEEUW,
       *sub(d, (None, 'Hallo op tweede kerstdag!'), ('Heute', 'Vandaag gaan we naar de Hauser Kaibling, de berg van de schapen.'), ('Im', 'In de zomer grazen er hier meer dan achthonderd!'))],
      voor=[dier('schaap_kop', [(g + .5, 1.12, .80), (g + 1.2, .90, .80), (d.duur, .88, .80)], .24, links=True, van=g + .5)], **DAG)
d = Deel('s01b', '01', 'Also', V=.2, staart=.9)
a, h, q = d.t('ab') - .15, d.t('Helm') - .05, d.t('He', 1) - .12
O = dict(x=.44, y=.86, hoogte=.42)
scene(d, hut('dal'),
      [dict(O, tot=a, houding=[[0, 'juich']]),
       dict(O, van=a, tot=h, houding=[[0, dict(BODR, hoedaan=0)]], vast=dict(naam='hoed', hand='R', breedte=.24, anker=[.5, .8])),
       dict(O, van=h, tot=q, **SKI, houding=[[0, dict(BODR, kijk=[1, 0], hoofd=[0, 0, 12])]], vast=dict(naam='hoed', hand='R', breedte=.24, anker=[.5, .8])),
       dict(O, van=q, **SKI, houding=[[0, dict(basis='schrik', kijk=[-1, 0])], [d.t('Mein') - .1, dict(basis='wijs_links', mond=[0, 1, 0], verr=1)]])],
      [SNEEUW, *sub(d, (None, 'Dus snel: hoed af,'), ('Helm', 'helm op...'), (('He', 1), 'Hé! Mijn hoed!'))],
      voor=[dier('schaap_bloot', [(a, -.25, .82), (q - .25, .13, .83), (q, .15, .83)], .34, hop=.012, tel=2.6, van=a, tot=q),
            dier('schaap_loop', [(q, .15, .83), (q + .5, .13, .83), (d.duur + .3, -.32, .80)], .34, hop=.03, tel=3.4, links=True, van=q)], **DAG)
# ---------- 2 Tauern-Seilbahn
d = Deel('s02a', '02', None, 'Fünfzehn', staart=.2)
g, e = d.t('jetzt') - .2, d.duur
cx, cy, cb = [[0, .68], [g, .68], [e, .70]], [[0, .485], [g, .485], [e, .375]], [[0, .50], [g, .50], [e, .30]]
scene(d, dict(naam='bergtop', zoom=1.15, x=[[0, .45], [e, .55]], y=[[0, .60], [e, .45]]),
      dict(x=.27, y=.88, hoogte=.36, **SKI, houding=[[0, dict(basis='schouders', kijk=[1, .6])], [g, dict(basis='schrik', kijk=[1, 1])], [d.t('Na') - .1, dict(basis='pasop', kijk=[1, 1])]]),
      [bord('Tauern-Seilbahn', '810 → 1840 meter', van=g), SNEEUW,
       *sub(d, (None, 'Een schaap heeft mijn hoed gestolen,'), ('und', 'en nu gaat het er met de Tauern-Seilbahn vandoor!'), ('Na', 'Wacht maar, jou krijg ik wel!'))],
      voor=[dict(soort='ding', naam='kaibling_schaap_kop_l', x=cx, y=[[t, round(y + .02 * b, 3)] for (t, y), (_, b) in zip(cy, cb)], breedte=[[t, round(.42 * b, 3)] for t, b in cb], belicht=False),
            dict(soort='ding', naam='kaibling_cabine', x=cx, y=cy, breedte=cb, belicht=False)])
d = Deel('s02b', '02', 'Fünfzehn', V=.15)
e = d.duur
Y = lambda y: [[0, y + .05], [e, y - .015]]
scene(d, dict(naam='bergtop', zoom=1.35, x=[[0, .40], [e, .60]], y=[[0, .62], [e, .40]]),
      dict(x=.5, y=Y(.855), hoogte=.42, **SKI, schaduw=False, houding=[[0, 'armen_wijd'], [d.t('und') - .1, dict(basis='denk', kijk=[.8, -.4])]]),
      [dict(soort='ding', naam='kaibling_cabine', x=.5, y=Y(.548), breedte=.86, belicht=False), bord('15 hutten', 'waar zit dat schaap?', van=.1),
       *sub(d, (None, 'Er zijn hier vijftien hutten,'), ('und', 'en ik kijk in elke hut binnen.'))])
# ---------- 3 TOMiziel, Krummholzhütte
d = Deel('s03a', '03', None, 'Daneben', staart=.25)
q = d.t('Kein') - .1
scene(d, hut('tomiziel'), dict(LINKS, x=.24, houding=[[0, 'wijs_rechts'], [d.t('rund') - .1, 'armen_wijd'], [q, dict(basis='schouders', kijk=[-1, .3])]]),
      [bord('TOMiziel', '1870 meter, bij de kabelbaan', van=d.t('Tomi') - .1), SNEEUW,
       *sub(d, (None, 'Helemaal boven staat het TOMiziel, rondom van glas en hout.'), ('Kein', 'Geen schaap.'))],
      voor=[dier('schaap', [(0, .72, .507), (d.duur, .72, .507)], .17, wieg=3, tel=1.4)], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
d = Deel('s03b', '03', 'Daneben', V=.15)
q, z = d.t('Auch') - .1, d.t('Aber') - .1
scene(d, hut('krummholz'), dict(HUT, houding=[[0, 'wijs_links'], [q, dict(basis='schouders', kijk=[1, .5])], [z, 'verliefd']]),
      [bord('Krummholzhütte', 'de oudste hut op de berg', van=.1, tag='@krummholzhuette'), SNEEUW,
       *sub(d, (None, 'Daarnaast de Krummholzhütte, de oudste hut op de berg.'), ('Auch', 'Ook geen schaap!'), ('Aber', 'Maar ze hebben wel Kaiserschmarrn.'))],
      voor=[dier('schaap_loop', [(q - .3, 1.15, .745), (z + 1.0, -.20, .745)], .22, hop=.02, links=True, van=q - .3, tot=z + 1.0)], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
# ---------- 4 de top
d = Deel('s04', '04', staart=.5)
g, q, z = d.t('Hab') - .1, d.t('Ach') - .12, d.t('Ent') - .1
scene(d, dict(hut('gipfel'), zoom=[[0, 1.12], [d.duur, 1.0]]),
      dict(x=[[0, 1.15], [1.0, .74], [g - .1, .74], [g + .35, .52]], y=.86, hoogte=.38, **SKI, houding=[[0, dict(basis='ski_sta', kijk=[-1, 0])], [g - .1, dict(basis='ski_juich', kijk=[-1, 0])], [q, dict(basis='schouders', ski=1)], [z, dict(basis='verliefd', ski=1, knip=0, verr=1)]]),
      [bord('Top van de Hauser Kaibling', '2015 meter', van=.2, tot=q), bord('Het blauwe schaap', 'staat echt naast het topkruis', van=q + .05), SNEEUW,
       *sub(d, (None, 'Op de top, op 2015 meter...'), ('Hab', 'Hebbes!'), ('Ach', 'Ach zo. Dat is het blauwe schaap van het topkruis.'), ('Ent', 'Excuseer!'))],
      voor=[dier('schaap_kop', [(q + .4, 1.12, .73), (q + 1.0, .87, .73), (d.duur - .3, .87, .73), (d.duur, 1.0, .73)], .20, links=True, van=q + .4)], **DAG)
# ---------- 5 Kaiblingalm, Genussalm, Lärchenpavillon
d = Deel('s05a', '05', None, ('in', 0), staart=.5)
scene(d, hut('kaiblingalm'), dict(HUT, houding=[[0, 'wijs_links'], [d.t('Spinat') - .1, 'verliefd']]),
      [bord('Kaiblingalm', 'op 1778 meter', van=.1), SNEEUW, *sub(d, (None, 'In de Kaiblingalm hebben ze spinazieknoedels,'))],
      voor=[dier('schaap', [(0, .62, .50), (d.duur, .62, .50)], .15, wieg=3, tel=1.4, links=True)], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
d = Deel('s05b', '05', ('in', 0), 'und', V=.35, staart=.5)
scene(d, hut('genuss'), dict(HUT, houding=[[0, 'wijs_links'], [d.t('Blick') - .1, dict(basis='armen_wijd', kijk=[.6, .9])]]),
      [bord("d'Genussalm", 'langs de Skiweg 6A', van=.1, tag='@alpinegenusswelten'), SNEEUW, *sub(d, (None, 'in de Genussalm uitzicht op de Dachstein,'))],
      voor=[dier('schaap_kop', [(0, .30, .555), (d.duur, .30, .555)], .13, wieg=4, tel=1.2)], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
d = Deel('s05c', '05', 'und', V=.35)
q = d.t('Und') - .12
scene(d, hut('laerchen'), dict(HUT, houding=[[0, 'wijs_links'], [d.t('haus') - .1, 'verliefd'], [q, dict(basis='denk')], [d.t('Nir') - .1, 'schouders']]),
      [bord("s'Lärchenpavillon", 'huisgemaakte pizza', van=.1, tag='@alpinegenusswelten', tot=q), SNEEUW,
       *sub(d, (None, 'en in het Lärchenpavillon huisgemaakte pizza.'), ('Und', 'En mijn hoed? Nergens!'))],
      voor=[dier('schaap_kop', [(0, .58, .655), (d.duur, .58, .655)], .17, wieg=4, tel=1.2)], shots=DICHT(q, d.duur, .66, 1.32), **DAG)
# ---------- 6 Weltcup-Abfahrt
d = Deel('s06a', '06', None, 'Am', V=.3, staart=.2)
scene(d, 'kaibling_weltcup', bochten(d, x0=.60, h0=.12, stap=.65), [bord('Weltcup-Abfahrt', 'piste 4', van=.3), SNEEUW, *sub(d, (None, 'En nu vlug, de Weltcup-Abfahrt naar beneden!'))], **DAG)
d = Deel('s06b', '06', 'Am', V=.15, staart=.5)
q, e = d.t('Und') - .1, d.duur
scene(d, hut('weltcup', 1.05), dict(x=.70, y=.87, hoogte=.42, **SKI, houding=[[0, 'ski_sta'], [d.t('besten') - .1, dict(basis='trots', ski=1)], [q, dict(basis='schrik', ski=1, kijk=[-1, 0])]]),
      [bord('Wereldbeker', 'hier skieden de beste vrouwen ter wereld', van=d.t('besten') - .1, tot=q), SNEEUW,
       *sub(d, (None, 'Op de Hauser Kaibling hebben de beste skiesters van de wereld al geskied.'), ('Und', 'En vandaag skiet er een schaap.'))],
      voor=[dier('schaap_ski', [(q, .62, .50), (q + (e - q) * .35, .40, .60), (q + (e - q) * .7, .42, .76), (e, .02, 1.02)], [(q, .07), (q + (e - q) * .7, .34), (e, .62)], wieg=5, tel=1.6, links=True, van=q)], **DAG)
# ---------- 7 Schoarlhütte, Stoni's Rauchkuchl
d = Deel('s07a', '07', None, 'und', staart=.5)
scene(d, hut('schoarl'), dict(HUT, houding=[[0, 'wijs_links'], [d.t('Schwein') - .1, 'verliefd']]),
      [bord('Schoarlhütte', 'langs de Weltcup-Abfahrt', van=.1), SNEEUW, *sub(d, (None, 'Bij de Schoarlhütte hebben ze varkensgebraad,'))],
      voor=[dier('schaap_kop', [(0, .48, .66), (d.duur, .48, .66)], .17, wieg=5, tel=1.4)], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
d = Deel('s07b', '07', 'und', V=.35, staart=.5)
q, z = d.t('Moment') - .12, d.t('Und') - .1
scene(d, hut('rauchkuchl'), [dict(HUT, tot=q, houding=[[0, 'wijs_links'], [d.t('haus') - .1, 'verliefd']]),
                             dict(HUT, van=q, houding=[[0, dict(BODR, verr=1, kijk=[-1, -.5], mond=[.8, 0, 0])], [z, dict(BODR, kijk=[-1, -1], hoofd=[8, 0, -12], verr=1)]], vast=dict(naam='kaibling_krapfen', hand='R', breedte=.36, anker=[.5, .70]))],
      [bord("Stoni's Rauchkuchl", 'huisgemaakte krapfen', van=.1, tot=q), SNEEUW, dict(soort='ding', naam='kaibling_wol', x=.44, y=.835, breedte=.12, van=q, belicht=False),
       *sub(d, (None, "en in Stoni's Rauchkuchl huisgemaakte krapfen."), ('Moment', 'Wacht eens! Er ontbreekt een krapfen.'), ('Und', 'En daar ligt wol!'))],
      voor=[dier('schaap_kop', [(0, .24, .665), (d.t('haus'), .24, .665), (q, -.12, .665)], .17, hop=.012, tel=2.4, tot=q)], shots=DICHT(q, d.duur, .62, 1.30), **DAG)
# ---------- 8 Senderbahn
d = Deel('s08a', '08', None, 'Zehn', staart=.15)
scene(d, dict(hut('senderbahn'), zoom=[[0, 1.10], [d.duur, 1.0]]), dict(HUT, x=.62, houding=[[0, 'wijs_links'], [d.t('hinauf') - .1, 'juich']]),
      [bord('Senderbahn', 'nieuw sinds vorige winter', van=.2), SNEEUW, *sub(d, (None, 'Met de nieuwe Senderbahn gaan we weer omhoog.'))], **DAG)
d = Deel('s08b', '08', 'Zehn', V=.15, staart=.6)
q, e = d.t('Oder') - .1, d.duur
Y = lambda y: [[0, y + .03], [e, y - .015]]
gx, gy = [[q - .5, 1.18], [e, .70]], [[q - .5, .20], [e, .335]]
scene(d, dict(naam='bergtop', zoom=1.35, x=[[0, .40], [e, .60]], y=[[0, .60], [e, .42]]),
      dict(x=.36, y=Y(.842), hoogte=.31, **SKI, schaduw=False, houding=[[0, 'vertel'], [q, dict(basis='vertel', kijk=[1, 1], verr=1)], [d.t('Schaf') - .1, dict(basis='schrik', kijk=[1, 1])]]),
      [dict(soort='ding', naam='kaibling_gondel10', x=.36, y=Y(.608), breedte=.66, belicht=False), bord('10 plaatsen', 'verbinding met de Planai', van=.1, tot=q),
       *sub(d, (None, 'In één gondel passen tien mensen.'), ('Oder', 'Of negen mensen en een schaap.'))],
      voor=[dict(soort='ding', naam='kaibling_schaap_kop_l', x=gx, y=[[t, round(y + .004, 3)] for t, y in gy], breedte=.21, belicht=False, van=q - .5),
            dict(soort='ding', naam='kaibling_gondel10', x=gx, y=gy, breedte=.42, belicht=False, van=q - .5)])
# ---------- 9 Bergschlössl, Knapplhütte, Gumpenbar
d = Deel('s09a', '09', None, ('in', 0), staart=.5)
scene(d, hut('bergschloessl'), dict(HUT, houding=[[0, 'wijs_links'], [d.t('Back') - .1, 'verliefd']]),
      [bord('Bergschlössl', 'op 1820 meter · Backhendl', van=.1, tag='@hotelhoeflehner'), SNEEUW, *sub(d, (None, 'In het Bergschlössl bestel ik een Backhendl, gebakken kip,'))],
      voor=[dier('schaap', [(0, .50, .400), (d.duur, .50, .400)], .17, wieg=4, tel=1.5)], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
d = Deel('s09b', '09', ('in', 0), 'und', V=.35, staart=.5)
scene(d, hut('knappl'), dict(LINKS, x=.22, houding=[[0, 'wijs_rechts'], [d.t('warm') - .1 if any(x[2].startswith('warm') for x in d.w) else d.t('wärm') - .1, dict(basis='verliefd', kijk=[-1, 0], knip=0)]]),
      [bord('Knapplhütte', 'langs de Höfi-Abfahrt', van=.1, tag='@hotelhoeflehner'), SNEEUW, *sub(d, (None, 'in de Knapplhütte warm ik mij aan het open vuur,'))],
      voor=[dier('schaap', [(0, .87, .745), (d.duur, .87, .745)], .22, wieg=3, tel=1.6, links=True)], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
d = Deel('s09c', '09', 'und', V=.35)
q = d.t('Aber') - .12
scene(d, hut('gumpen'), dict(HUT, houding=[[0, 'wijs_links'], [d.t('Après') - .1 if any(x[2].startswith('Après') for x in d.w) else d.t('schon') - .1, 'armen_wijd'], [q, dict(basis='kou', ijs=0)]]),
      [bord('Gumpenbar', 'après-ski op het terras', van=.1, tag='@hotelhoeflehner', tot=q), SNEEUW,
       *sub(d, (None, 'en bij de Gumpenbar begint de après-ski al.'), ('Aber', 'Maar mijn hoofd heeft het koud!'))],
      voor=[dier('schaap_dans', [(0, .40, .705), (d.duur, .40, .705)], .15, hop=.02, tel=2.1, wieg=9)], shots=DICHT(q, d.duur, .66, 1.30), **DAG)
# ---------- 10 Höflehner
d = Deel('s10', '10', staart=.6)
q, z = d.t('Moment') - .12, d.t('Seit') - .1
e = d.duur
scene(d, hut('hoeflehner'), dict(x=.82, y=.90, hoogte=.34, **SKI, houding=[[0, 'wijs_links'], [d.t('Schön') - .1, 'verliefd'], [q, 'denk'], [z, dict(basis='schouders', kijk=[-1, -.3], mond=[.8, 0, 0])]]),
      [bord('Höflehner', 'zwembad naast de piste', van=.1, tag='@hotelhoeflehner', tot=q), SNEEUW,
       *sub(d, (None, 'Bij Höflehner ligt het zwembad vlak naast de piste.'), ('Schön', 'Mooi, hè?'), ('Moment', 'Wacht eens...'), ('Seit', 'Sinds wanneer zwemt daar een schaap?'))],
      voor=[dier('schaap_zwem', [(0, -.2, .775), (d.t('Schön'), .16, .775), (e, .50, .775)], .21, hop=.006, tel=1.0, wieg=3)], shots=[dict(van=0, zoom=1., naar=1.04, tot=z), dict(van=z, zoom=1.22, x=.52, y=.70, naar=1.30, tot=e)], **DAG)
# ---------- 11 Schmiedhütte, Du & I Alm
d = Deel('s11a', '11', None, 'und', staart=.5)
scene(d, hut('schmied'), dict(HUT, houding=[[0, 'wijs_links'], [d.t('Hirsch') - .1, 'verliefd']]),
      [bord('Schmiedhütte', 'langs de Ennslingalm-Abfahrt', van=.1), SNEEUW, *sub(d, (None, 'Bij de Schmiedhütte hebben ze hertengoulash,'))],
      voor=[dier('schaap_kop', [(0, .40, .655), (d.duur, .40, .655)], .17, wieg=5, tel=1.2)], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
d = Deel('s11b', '11', 'und', 'Von', V=.35, staart=.15)
scene(d, hut('duundi'), dict(HUT, houding=[[0, 'wijs_links'], [d.t('Hoch') - .1, dict(basis='armen_wijd', kijk=[-1, 1])]]),
      [bord('Du & I Alm', 'met een Hochsitz', van=.1, tag='@du_und_i_alm'), SNEEUW, *sub(d, (None, 'en de Du & I Alm heeft een Hochsitz, een uitkijkpost.'))],
      voor=[dier('schaap_kop', [(0, .285, .515), (d.duur, .285, .515)], .11, wieg=5, tel=1.4)], shots=[dict(van=0, zoom=1., naar=1.05, tot=d.duur)], **DAG)
d = Deel('s11c', '11', 'Von', V=.15, staart=.4)
q, e = d.t('Da!') - .1 if any(x[2] == 'Da!' for x in d.w) else d.t('Da') - .1, d.duur
scene(d, hut('fis', 1.1), dict(x=.74, y=1.02, hoogte=.56, schaduw=False, **SKI, houding=[[0, dict(basis='denk', kijk=[-1, 0])], [q, dict(basis='schouders', kijk=[-1, 0], mond=[.8, 0, 0])], [d.t('unten') - .1, dict(basis='wijs_links', verr=1, mond=[0, 1, 0])]]),
      [bord('Op de Hochsitz', 'zie je alles', van=.1, tot=q), SNEEUW, *sub(d, (None, 'Van daarboven zie ik alles.'), (q + .1, 'Daar! Daar beneden loopt het!'))],
      voor=[dier('schaap_loop', [(q - .8, .26, .60), (e, .42, .62)], .11, hop=.012, van=q - .8)], **DAG)
# ---------- 12 Stöcklhütte, FIS-Abfahrt
d = Deel('s12a', '12', None, 'und', staart=.5)
e = d.duur
scene(d, hut('stoeckl'), dict(x=[[0, -.25], [e * .45, .30], [e, .92]], y=.87, hoogte=.36, **SKI, houding=[[0, dict(basis='ski_daal', draai=48)]]),
      [bord('Stöcklhütte', 'reusachtige kaasknoedels', van=.1), SNEEUW, *sub(d, (None, 'Erachteraan!'), ('Vorbei', 'Voorbij de Stöcklhütte met haar reusachtige kaasknoedels,'))],
      voor=[dier('schaap_ski', [(0, .12, .80), (e * .62, .80, .80), (e, 1.30, .80)], .30, hop=.008, tel=2.4, wieg=3)], **DAG)
d = Deel('s12b', '12', 'und', V=.30, staart=.5)
B = bochten(d, x0=.45, h0=.09, h1=.36, y1=.80, stap=.6)
e = d.duur
B['houding'] = [[t, h] for t, h in B['houding'] if h != 'ski_juich']
scene(d, dict(hut('fis'), zoom=[[0, 1.0], [e, 1.06]]), B,
      [dier('schaap_ski', [(0, .40, .60), (e * .3, .62, .68), (e * .6, .34, .80), (e * .85, .56, .93), (e, .45, 1.05)], [(0, .14), (e * .6, .34), (e, .60)], wieg=6, tel=1.4),
       bord('FIS-Abfahrt', 'piste 1, tot in het dal', van=.2), SNEEUW, *sub(d, (None, 'en over de FIS-Abfahrt naar beneden, tot in het dal!'))], **DAG)
# ---------- 13 AlmArenA
AVOND = dict(nacht=dict(ramen_vanaf=.40))
d = Deel('s13a', '13', None, 'Aber', staart=.15)
e = d.duur
scene(d, hut('almarena'), dict(HUT, houding=[[0, 'wijs_links'], [d.t('gefei') - .1, 'armen_wijd']]),
      [bord('AlmArenA', 'bij de 8er-Gondelbahn', van=.15), dict(soort='sneeuw', aantal=130), *sub(d, (None, 'In het dal staat de AlmArenA,'), ('und', 'en daar is het al feest.'))],
      voor=[dier('schaap_loop', [(.2, -.10, .80), (e * .8, .40, .715), (e, .43, .705)], [(.2, .24), (e, .13)], hop=.015, nacht=True, van=.2)], shots=[dict(van=0, zoom=1., naar=1.06, tot=e)], **AVOND, **NACHT(.45, .58, .6, (255, 200, 170), .28))
ZAAL = dict(licht=dict(x=.5, y=.34, straal=.85, kleur=[255, 190, 150], diepte=.30, sterkte=.40))
d = Deel('s13b', '13', 'Aber', V=.15, staart=.4)
e = d.duur
scene(d, dict(naam='kaibling_almarena_binnen', zoom=[[0, 1.0], [e, 1.10]], x=.5, y=.6),
      dict(x=[[0, 1.1], [.7, .80]], y=.90, hoogte=.42, houding=[[0, dict(basis='schouders', kijk=[-1, 0], hoedaan=0)], [d.t('mitten') - .1, dict(basis='armen_wijd', kijk=[-1, 0], hoedaan=0, verr=1, mond=[.8, 0, 0])]]),
      [*sub(d, (None, 'Maar wie danst daar, midden op de dansvloer?'))],
      voor=[dier('schaap_dans', [(0, .40, .80), (e * .5, .46, .80), (e, .38, .80)], .28, hop=.035, tel=2.1, wieg=10)], **ZAAL)
# ---------- 14 de hoed
d = Deel('s14', '14', staart=1.6)
q, w, z, e = d.t('Hm') - .1, d.t('Weißt') - .1, d.t('Komm') - .1, d.duur
P = dict(x=.72, y=.90, hoogte=.42)
K = lambda b, **k: dict(basis=b, hoedaan=0, **k)
scene(d, hut('almarena_binnen'),
      dict(P, houding=[[0, K('juich', kijk=[-1, 0])], [q - .35, K('denk', kijk=[-1, 0])], [d.t('Eigent') - .1, K('verliefd', knip=0, kijk=[-1, 0])], [w, K('vertel', kijk=[-1, 0])], [d.t('Heute') - .1, K('verliefd')], [z, K('juich')],
                       *[[round(z + .55 + .48 * i, 2), K('dans', **(dict(kantel=-5, draai=-12) if i % 2 else {}))] for i in range(max(1, int((e - z - .6) / .48)))]]),
      [bord('Hoed terecht!', '', van=.1, tot=q), *sub(d, (None, 'Mijn hoed!'), ('Hm', 'Hm. Eigenlijk staat hij jou veel beter dan mij.'), ('Weißt', 'Weet je wat?'), ('Heute', 'Vandaag mag je hem houden.'), ('Komm', 'Kom, we dansen!'))],
      voor=[dier('schaap_dans', [(0, .32, .83), (z, .32, .83)], .30, wieg=3, tel=1.0, tot=z), dier('schaap_dans', [(z, .32, .83), (e, .36, .83)], .30, hop=.04, tel=2.1, wieg=11, van=z)],
      shots=[dict(van=0, zoom=1., tot=q), dict(van=q, zoom=1.22, x=.52, y=.68, naar=1.30, tot=z), dict(van=z, zoom=1., naar=1.05, tot=e)], **ZAAL)
# ---------- 15 slot
d = Deel('s15', '15', staart=2.6)
q, p, e = d.t('Wie') - .12, d.t('Pfiat') - .1, d.duur
scene(d, dict(hut('almarena'), zoom=[[0, 1.0], [e, 1.06]]),
      dict(x=.70, y=.87, hoogte=.40, houding=[[0, K('armen_wijd')], [d.t('Hut') - .1, K('wijs_links')], [q, K('denk')], [d.t('Schreib') - .1, K('wijs_links')], [p, K('zwaai')]]),
      [bord('Alle 15 hutten', "TOMiziel · Krummholzhütte · Kaiblingalm · d'Genussalm · s'Lärchenpavillon · Schoarlhütte · Stoni's\u00a0Rauchkuchl · Bergschlössl · Knapplhütte · Gumpenbar · Höflehner · Schmiedhütte · Du\u00a0&\u00a0I\u00a0Alm · Stöcklhütte · AlmArenA",
            van=.1, tot=q, y=.235, breedte=.92),
       bord('Hoe vaak zag jij het schaap?', 'Schrijf het in de reacties', van=q + .05, tot=p), bord('Tschüss!', TAG, van=p + .05, breedte=.74), dict(soort='sneeuw', aantal=170),
       *sub(d, (None, 'Vijftien hutten, één hoed en één brutaal schaap.'), ('Wie', 'Hoe vaak heb jij het gezien?'), ('Schreib', 'Schrijf het me!'), ('Pfiat', 'Het ga jullie goed, en tschüss!'))],
      voor=[dier('schaap_dans', [(0, .30, .855), (e, .30, .855)], .27, hop=.012, tel=1.4, wieg=6, nacht=True)], **AVOND, **NACHT(.45, .58, .6, (255, 200, 170), .28))

t, B = 0, {}
for s in S:
    q = json.load(open(f"{M}/{s['bestand']}", encoding='utf-8'))
    B[s['bestand'][:-5]] = round(t, 2)
    t += q['duur'] - OV
print(B)
print('samen', round(t + OV, 1), 's met', len(S), 'scènes; stem:', STEM)
# Robberts eigen muziek
lied = lambda naam, van, tot, v=.17, uit=1.8, map='muziek': dict(bestand=f'../../{map}/{naam}.mp3', volume=v, van=van, tot=tot, invloeien=.4 if not van else 1.4, uitvloeien=uit)
muziek = [lied('oesterreich-ausm-bilderbuch', 0, B['s03a'] + 1, .19), lied('die-berge-leuchten', B['s03a'], B['s06a'] + 1), lied('apres-ski-jawoi', B['s06a'], B['s07a'] + 1),
          lied('almhuettn-liacht', B['s07a'], B['s09a'] + 1), lied('die-berge-leuchten', B['s09a'], B['s12a'] + 1), lied('apres-ski-jawoi', B['s12a'], round(t + OV, 2), .20, 2.6)]
json.dump(dict(scenes=S, overgang=OV, muziek=muziek), open(f'{M}/film.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
