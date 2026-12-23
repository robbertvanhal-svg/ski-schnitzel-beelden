"""Beoordeelt na elke film de stem, het gevoel en de mimiek, zodat de volgende film beter kan.

  python rapport.py film.json              kort verslag op het scherm
  python rapport.py film.json logboek.jsonl  bewaart de cijfers ook, één regel per film

Per zin: tempo, melodie (hoe ver de toon op en neer gaat), kracht en pauzes, vergeleken met wat bij het gevoel past.
Voor de mimiek: hoe lang een houding blijft staan, hoeveel verschillende er zijn, knipperen, blik en veilige armen.
De meting is een hulpmiddel: of het goed klinkt, bepaalt een mens.
"""
import datetime
import json
import math
import os
import sys
import wave

import numpy as np

import houdingen as Hd
import maak
import stem
from melodie import DOEL

TEMPO = {'groet': 5.0, 'blij': 5.2, 'trots': 4.6, 'feit': 4.9, 'vraag': 4.7, 'gezellig': 4.2, 'spanning': 3.9, 'pasop': 4.2, 'afscheid': 4.4,
         'terzijde': 4.6, 'citaat': 5.1}                      # lettergrepen per seconde


def toonhoogte(x, hz):
    """Toonhoogte per 10 ms (0 = geen stemklank), met de verschoven vergelijking van een stukje geluid met zichzelf."""
    n = max(1, int(hz / 11025))
    x = np.convolve(x, np.ones(n) / n, 'same')[::n]
    hz = hz / n
    L, stap = int(.045 * hz), int(.01 * hz)
    lo, hi = int(hz / 330), int(hz / 75)
    ven, uit = np.hanning(L), []
    hard = np.sqrt((x ** 2).mean()) * .25
    av = np.fft.irfft(abs(np.fft.rfft(ven, 2 * L)) ** 2)[:L]
    for i in range(0, len(x) - L, stap):
        f = x[i:i + L]
        if np.sqrt((f ** 2).mean()) < hard:
            uit.append(0.)
            continue
        a = np.fft.irfft(abs(np.fft.rfft((f - f.mean()) * ven, 2 * L)) ** 2)[:L]
        a = a / (a[0] + 1e-12) / (av / av[0] + 1e-3)
        s = a[lo:hi] - .06 * np.log2(np.arange(lo, hi) / lo)      # liever de hoogste goede toon: geen sprong naar een octaaf lager
        j = int(s.argmax())
        uit.append(hz / (lo + j) if a[lo + j] > .5 else 0.)
    return np.array(uit)


def lettergrepen(woorden):
    klinker = 'aeiouyäöü'
    return sum(max(1, sum(1 for i, c in enumerate(w) if c in klinker and (i == 0 or w[i - 1] not in klinker))) for w in map(str.lower, woorden))


def zin(pad, woorden, gevoel):
    with wave.open(pad) as w:
        hz, k = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, k).mean(1) / 32768
    f = toonhoogte(x, hz)
    v = f[f > 0]
    if len(v) < 15:
        return None
    mid = np.median(v)
    st = 12 * np.log2(v / mid)
    st = st[abs(st) < 11]
    E = np.array([np.sqrt((x[i:i + 441] ** 2).mean()) for i in range(0, len(x) - 441, 441)])
    db = 20 * np.log10(E[E > E.max() * .03] + 1e-9)
    uit = dict(gevoel=gevoel, toon=round(float(mid)), melodie=round(float(st.std()), 2), doel=DOEL.get(gevoel, DOEL['feit'])[0], kracht=round(float(db.std()), 1))
    if woorden:
        spreek = sum(d for _, d, _ in woorden)
        gaten = [b[0] - a[0] - a[1] for a, b in zip(woorden, woorden[1:])]
        uit.update(tempo=round(lettergrepen([w for *_, w in woorden]) / max(.1, spreek), 1), doeltempo=TEMPO.get(gevoel, 4.9),
                   pauzes=sum(g > .15 for g in gaten), langste_pauze=round(max(gaten, default=0), 2))
    return uit


def mimiek(spec):
    l = next(l for l in spec['lagen'] if l['soort'] == 'onkel')
    h = l.get('houding', 'sta')
    S = h if isinstance(h, list) else [[0, h]]
    n, f = int(spec['duur'] * 12), 12
    P = [maak.onkel_houding(spec, l, i / f, True) for i in range(n)]
    T = [t for t, _ in S] + [spec['duur']]
    dicht = [max(p['knip']) if isinstance(p['knip'], tuple) else p['knip'] for p in P]
    arm = 0
    for p in P:                                                    # hand boven schouderhoogte én bijna gestrekt mag nooit
        for k, kant in (('L', 1), ('R', -1)):
            d = math.dist(p[k], (kant * Hd.SCHOUDER[0], *Hd.SCHOUDER[1:]))
            arm += p[k][2] > 1.16 and d > Hd.JUICHEN + .01
    naam = lambda q: q if isinstance(q, str) else q.get('basis', 'eigen')
    return dict(houdingen=len({naam(q) for _, q in S}), langst_zelfde=round(max(b - a for a, b in zip(T, T[1:])), 1),
                knippert=sum(1 for a, b in zip(dicht, dicht[1:]) if a <= .5 < b), blikken=sum(1 for a, b in zip(P, P[1:]) if math.dist(a['kijk'], b['kijk']) > .25),
                wenkbrauwen=round(float(np.mean([p['verr'] > .3 or abs(p['frons']) > .3 for p in P])), 2), onveilige_armen=arm)


def beoordeel(spec):
    l = next(l for l in spec['lagen'] if l['soort'] == 'onkel')
    Z = []
    for z in maak.stemmen(spec, l):
        g = z.get('gevoel') or (stem.raad(stem.stukken(z['tekst'])[0]) if z.get('tekst') else 'feit')
        r = zin(z['bestand'], maak.woordtijden(z), g)
        if r:
            Z.append(r)
    M, tips = mimiek(spec), []
    for i, r in enumerate(Z, 1):
        if r['melodie'] < r['doel'] - .8:
            tips.append(f"zin {i} ({r['gevoel']}) klinkt vlak: melodie {r['melodie']} waar {r['doel']} past; knip hem in twee stukken of geef een sprekender gevoel")
        if r['melodie'] > r['doel'] + 1.6:
            tips.append(f"zin {i} ({r['gevoel']}) gaat wild op en neer: {r['melodie']} waar {r['doel']} past")
        if r.get('tempo') and abs(r['tempo'] - r['doeltempo']) > 1.1:
            tips.append(f"zin {i} ({r['gevoel']}) is te {'snel' if r['tempo'] > r['doeltempo'] else 'traag'}: {r['tempo']} lettergrepen per seconde, {r['doeltempo']} past beter")
    if len({r['gevoel'] for r in Z}) < min(3, len(Z)):
        tips.append('te weinig verschil in gevoel tussen de zinnen')
    if M['langst_zelfde'] > 5:
        tips.append(f"een houding blijft {M['langst_zelfde']} s staan; zet \"houding\": \"auto\" of voeg er een toe")
    if M['houdingen'] < max(2, spec['duur'] / 8):
        tips.append(f"maar {M['houdingen']} verschillende houdingen")
    if not 2 <= M['knippert'] / spec['duur'] * 10 <= 9:
        tips.append(f"knippert {M['knippert']} keer in {spec['duur']} s")
    if M['onveilige_armen']:
        tips.insert(0, f"LET OP: {M['onveilige_armen']} beelden met een te gestrekte geheven arm")
    return dict(zinnen=Z, mimiek=M, tips=tips)


if __name__ == '__main__':
    sp = maak.lees_spec(sys.argv[1])
    R = beoordeel(sp)
    for i, r in enumerate(R['zinnen'], 1):
        print(i, r)
    print('mimiek', R['mimiek'])
    print('\n'.join('- ' + t for t in R['tips']) or 'geen opmerkingen')
    if len(sys.argv) > 2:
        with open(sys.argv[2], 'a', encoding='utf-8') as f:
            f.write(json.dumps(dict(film=os.path.basename(sys.argv[1]), op=datetime.date.today().isoformat(), **R), ensure_ascii=False) + '\n')
