"""Kleine tekenfilmgeluidjes op de beweging, zoals in oude tekenfilms: de hoed wipt op, een bord valt op zijn plek, de vogel fladdert,
de ski's ruisen door de bocht.

Helemaal uitgerekend, dus geen opnames van anderen en geen muziek. Aan met "geluidjes": true (of een getal: 1 = gewoon, .5 = half zo hard).
Ze blijven onder de stem en onder een woord nog iets zachter. In een film over gevaar of een ongeval klinkt er niets.
"""
import re
import wave

import numpy as np

import maatje
import opkomst

HZ = 44100


def _t(d):
    return np.arange(int(d * HZ)) / HZ


def _toon(f):
    return np.sin(2 * np.pi * np.cumsum(f) / HZ)


def _ruis(n, laag, hoog, g):
    f = np.fft.rfftfreq(n, 1 / HZ)
    x = np.fft.irfft(np.fft.rfft(g.standard_normal(n)) / (1 + (laag / np.maximum(f, 1)) ** 4) / (1 + (f / hoog) ** 4), n)
    return x / (abs(x).max() + 1e-9)


def _rand(x, op=.004, af=.02):
    a, b = max(1, int(op * HZ)), max(1, int(af * HZ))
    x = x.copy()
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b)
    return x


def wip(g, d=.26):
    """De hoed gaat omhoog: een kort, zacht fluitje naar boven."""
    t = _t(d)
    f = 480 * 2.1 ** ((t / d) ** .8)
    return _rand((_toon(f) + .18 * _toon(2 * f)) * np.sin(np.pi * t / d) ** .7, .012, .05) * .55


def plof(g, d=.16):
    """De hoed landt: zacht vilt."""
    t = _t(d)
    return _rand(_toon(105 + 120 * np.exp(-t / .018)) * np.exp(-t / .035) + .35 * _ruis(len(t), 200, 1400, g) * np.exp(-t / .025))


def hout(g, d=.13, hoog=1.):
    """Een houten bord tikt op zijn plek."""
    t = _t(d)
    x = sum(a * np.sin(2 * np.pi * f * hoog * t) * np.exp(-t / s) for f, a, s in ((420, 1., .028), (1010, .5, .016), (1730, .25, .009)))
    return _rand(x + .25 * _ruis(len(t), 500, 4000, g) * np.exp(-t / .006), .001)


def plop(g, d=.10, hoog=1.):
    """Een prent springt in beeld: een kurkje."""
    t = _t(d)
    return _rand(_toon(hoog * (330 + 620 * (t / d) ** 1.4)) * np.exp(-t / .035), .003)


def fladder(g, d=.8, slagen=9.):
    """Vleugeltjes."""
    t = _t(d)
    return _rand(_ruis(len(t), 350, 2600, g) * np.maximum(0, np.sin(2 * np.pi * slagen * t)) ** 1.6, .05, .1)


def tjiep(g, d=.12, hoog=1.):
    """De vogel zegt iets terug."""
    t = _t(d)
    f = hoog * (2300 + 900 * np.sin(np.pi * t / d))
    return _rand((_toon(f) + .15 * _toon(1.5 * f)) * np.sin(np.pi * t / d), .01, .04) * .5


def bocht(g, d=.9, deel=None, top=.62):
    """Ski's in een bocht: zachte ruis die aanzwelt tot de bocht op zijn diepst is en daarna wegsterft. deel = (van, tot): alleen dat stuk."""
    t = _t(d)
    u = t / d
    vorm = np.where(u < top, np.sin(np.pi / 2 * u / top) ** 2, np.cos(np.pi / 2 * (u - top) / (1 - top)) ** 2)
    n = len(t)
    x = (_ruis(n, 500, 2200, g) * (1 - .5 * vorm) + _ruis(n, 1200, 5200, g) * .8 * vorm) * vorm
    return _rand(x[slice(*(int(q * HZ) for q in deel))] if deel else x, .06, .08)


def pof(g, d=.42):
    """Onkel springt uit de sneeuwhoop: een zachte, volle plof en sneeuw die wegstuift."""
    t = _t(d)
    x = .8 * _toon(70 + 130 * np.exp(-t / .03)) * np.exp(-t / .06) + _ruis(len(t), 250, 1800, g) * np.exp(-t / .07) * .8
    return _rand(x + _ruis(len(t), 900, 4500, g) * np.minimum(1, t / .06) * np.exp(-t / .13) * .35, .006, .08)


# De bochten in de clipjes: (duur van het clipje, seconden per bocht, waar hij in een bocht begint, moment van remmen, sterkte).
# Zo zijn ze getekend (skien.py): het diepst is hij als een bocht voor twee derde om is.
BOCHTEN = dict(ski_voor=(6., 1.4, .55, None, 1.), ski_achter=(6., 1.35, .2, None, 1.), ski_stop=(110 / 24, 1.35, .35, 2.3, 1.), ski_steil=(6., 1.15, .1, None, 1.15),
               ski_bos=(6., 1.4, .7, None, 1.), ski_rustig=(6., 1.8, .3, None, .75), ski_nacht=(6., 1.45, .0, None, 1.))


def in_bochten(l):
    """[(tijd waarop het ruisen begint, sterkte, {d, deel})] in filmtijd bij een laag "clip"; leeg als hij niet skiet (de lift)."""
    if l['naam'] not in BOCHTEN:
        return []
    lang, T, fase, rem, sterk = BOCHTEN[l['naam']]
    van, begin = l.get('van', 0), l.get('begin', 0)
    tot = l.get('tot') or van + lang - begin
    k = (lang - begin) / max(.1, tot - van)
    k = k if .85 <= k < 1 else 1.                                         # zoals maak.clip_tempo: soms speelt het clipje iets rustiger
    tot, uit = min(tot, van + (lang - begin) / k), []
    for n in range(-1, int(lang / T) + 3):
        top = T * (2 / 3 - .5 - fase + n)                                 # hier is de bocht op zijn diepst
        if rem is None or top < rem - .1:
            uit.append((top - .62 * .8 * T, .8 * T, sterk))
    if rem is not None:
        uit.append((rem - .15, 1.1, 1.3 * sterk))
    uit = [(van + (a - begin) / k, d / k, s) for a, d, s in uit]
    # begint of eindigt het clipje midden in een bocht, dan klinkt alleen dat stuk; een staartje zonder het diepste punt valt weg
    return [(max(a, van), s, dict(d=d, deel=(max(0., van - a), min(d, tot - a)))) for a, d, s in uit if van + .1 < a + .62 * d < tot - .1]


# sterkte van elk geluidje; 1 = piek even hoog als die van de stem
STERK = dict(wip=.17, plof=.42, hout=.34, plop=.30, fladder=.34, tjiep=.19, bocht=.32, pof=.55)


def momenten(spec, groet=None):
    """[(tijd, geluid, sterkte, extra)] in filmtijd. groet = (tijdstip, rustig) van de hoedgroet, of None."""
    lagen, uit = spec.get('lagen', []), []
    if re.search(maatje.ERNST, maatje._tekst(lagen), re.I):
        return []
    clips = [(l.get('van', 0), l.get('tot') or 1e9) for l in lagen if l['soort'] == 'clip']
    in_clip = lambda t: any(a <= t < b for a, b in clips)
    if groet and not groet[1] and not in_clip(groet[0] + .4):
        uit += [(groet[0] + .14, wip, 1., {}), (groet[0] + .74, plof, 1., {})]
    if spec.get('_opkomst') == 'sneeuw':
        uit += [(opkomst.OMHOOG[0] + .02, pof, 1., {}), (opkomst.OMHOOG[1] + .15, plof, .5, {})]
    elif spec.get('_opkomst') == 'hup':
        uit += [(opkomst.HUP[1], plof, .7, {}), (opkomst.HUP[2], plof, 1., {})]
    uit += [(s + opkomst.WIP['neer'], plof, .8, {}) for s in spec.get('_wissels', ())]
    met_prent = lambda t: any(p['soort'] == 'prent' and abs(p.get('van', 0) - t) < .3 for p in lagen)
    for i, l in enumerate(lagen):
        t = l.get('van', 0)
        if l['soort'] == 'bord' and t > .5:
            h = (1., .94, 1.06, .97)[i % 4]                               # niet elk bord klinkt precies gelijk
            uit += [(t + .02, hout, 1., dict(hoog=h))] + [(t + .19, hout, .4, dict(hoog=1.12 * h))] * (not met_prent(t))
        elif l['soort'] == 'prent':
            uit.append((t + .20 if any(b['soort'] == 'bord' and abs(b.get('van', 0) - t) < .3 for b in lagen) else t + .06, plop, 1., {}))
        elif l['soort'] == 'keuze':
            uit.append((t + .06, plop, 1., dict(hoog=.9 if l['letter'] == 'A' else 1.12)))      # B net iets hoger dan A
        elif l['soort'] == 'clip':
            uit += [(a, bocht, s, extra) for a, s, extra in in_bochten(l)]
        elif l['soort'] == 'maatje':
            uit += [(t + .05, fladder, 1., {}), (t + maatje.VLUCHT, plof, .45, {})]
            for b, act in maatje.verloop(l):
                if act == 'buiging':
                    uit += [(t + b + .10, tjiep, 1., {}), (t + b + .26, tjiep, 1., dict(hoog=1.15))]
                elif act == 'opstijgen':
                    uit.append((t + b + .10, fladder, .9, dict(d=.7)))
                elif act == 'rond':
                    uit.append((t + b + .25, tjiep, .8, {}))
    return sorted(uit, key=lambda m: m[0])


def _stempiek(stemmen):
    """Hoe hard de stem is: het niveau waar 1 op de 200 metingen boven komt."""
    X = []
    for z in stemmen:
        with wave.open(z['bestand']) as w:
            if w.getsampwidth() == 2:
                X.append(np.abs(np.frombuffer(w.readframes(w.getnframes()), np.int16)[::7] / 32768.))
    return float(np.percentile(np.concatenate(X), 99.5)) if X else .4


def maak_spoor(spec, stemmen, pad, duur, begin=0., groet=None):
    """Schrijft de geluidjes als één wav, of geeft None als er niets te horen is. stemmen: met "van" in filmtijd."""
    M = momenten(spec, groet)
    if not M:
        return None
    g, maat = np.random.default_rng(11), _stempiek(stemmen) * float(spec.get('geluidjes') or 1)
    s = np.zeros(int(duur * HZ))
    praat = [(z['van'] + a, z['van'] + a + d) for z in stemmen for a, d, _ in z.get('woorden') or [] if isinstance(z.get('woorden'), list)]
    for t, maak, sterk, extra in M:
        x = maak(g, **extra)
        x = x / (abs(x).max() + 1e-9) * STERK[maak.__name__] * sterk * maat
        if any(a < t + len(x) / HZ and b > t for a, b in praat):          # onder een woord iets zachter
            x = x * .75
        i = int((t + begin) * HZ)
        x = x[:max(0, len(s) - i)]
        s[i:i + len(x)] += x
    with wave.open(pad, 'w') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(HZ)
        w.writeframes((np.clip(s, -1, 1) * 32767).astype(np.int16).tobytes())
    return pad
