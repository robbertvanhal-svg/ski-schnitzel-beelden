"""Laat een hele film klinken als één en dezelfde man: trekt alle stukken van de opnames naar één middentoon en ongeveer één sterkte.

  python een_stem.py zinnen.json stem/ stem-gelijk/        (stem/ = NN.mp3 + NN.json met woordtijden)
Waarom: stem.py spreekt elk stuk los in. Een kort stuk met een uitroepteken begint dan vanzelf veel hoger (258 Hz naast 140 Hz),
en dat klinkt alsof er iemand anders praat (Robbert, 24 dec 2026, over de Planai-film).
De melodie binnen een stuk blijft, alleen de ligging schuift. De timing verandert niet, dus mond en ondertitels blijven kloppen.
Nodig: numpy, praat-parselmouth, ffmpeg.
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys

import numpy as np
import parselmouth
from parselmouth.praat import call

import melodie
import stem

HZ = 44100
OVER = .22                 # zoveel van het oude hoogteverschil blijft over, zodat gevoel hoorbaar blijft
MAX = 1.3                  # halve tonen boven of onder het midden
MAX_DB = 2.                # zoveel mag een stuk harder of zachter zijn dan het midden


def lees(pad):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', pad, '-ac', '1', '-ar', str(HZ), '-f', 's16le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.int16) / 32768


def verdeel(zin, W, lengte):
    """Grenzen van de stukken in monsters: midden in de rust tussen twee stukken."""
    G, i = [0], 0
    for s in stem.stukken(zin)[:-1]:
        i += len(re.findall(r"[\wäöüßÄÖÜ'’-]+", stem.steirisch(s)))
        if i >= len(W):
            break
        eind, begin = W[i - 1][0] + W[i - 1][1], W[i][0]
        G.append(int(HZ * (min(eind, begin) + begin) / 2))
    return G + [lengte]


def verschuif(y, st):
    s = parselmouth.Sound(y, sampling_frequency=HZ)
    m = melodie.spreiding(s)
    if m is None or abs(st) < .1:
        return y
    man = call(s, 'To Manipulation', .01, m[2], m[3])
    toon = call(man, 'Extract pitch tier')
    call(toon, 'Multiply frequencies', 0, s.duration, 2 ** (st / 12))
    call([toon, man], 'Replace pitch tier')
    z = call(man, 'Get resynthesis (overlap-add)').values[0]
    return np.pad(z, (0, max(0, len(y) - len(z))))[:len(y)]


def main(zinnen, van, naar):
    os.makedirs(naar, exist_ok=True)
    D = []
    for z in json.load(open(zinnen, encoding='utf-8'))['zinnen']:
        n = z['id']
        x, W = lees(f'{van}/{n}.mp3'), json.load(open(f'{van}/{n}.json', encoding='utf-8'))
        g = verdeel(z['de'], W, len(x))
        for a, b in zip(g, g[1:]):
            y = x[a:b]
            m = melodie.spreiding(parselmouth.Sound(y, sampling_frequency=HZ))
            luid = y[abs(y) > .01]
            D.append(dict(n=n, y=y, f=m[0] if m else None, db=20 * math.log10(float(np.sqrt((luid ** 2).mean())) if len(luid) else 1e-3)))
    f0, db0 = np.average([d['f'] for d in D if d['f']]), np.median([d['db'] for d in D])
    gewicht = sorted((d['f'], len(d['y'])) for d in D if d['f'])                     # midden naar spreektijd: de rustige verteltoon telt het meest
    c = np.cumsum([w for _, w in gewicht])
    f0 = gewicht[int(np.searchsorted(c, c[-1] / 2))][0]
    for d in D:
        if d['f']:
            nu = 12 * math.log2(d['f'] / f0)
            d['y'] = verschuif(d['y'], max(-MAX, min(MAX, nu * OVER)) - nu)
        afw = d['db'] - db0
        d['y'] = d['y'] * 10 ** ((max(-MAX_DB, min(MAX_DB, afw)) - afw) / 20)
    top = max(abs(d['y']).max() for d in D)
    for n in dict.fromkeys(d['n'] for d in D):
        delen = []
        for d in (d for d in D if d['n'] == n):                                      # randen zacht maken: ze liggen in de stilte
            y, k = d['y'].copy(), min(200, len(d['y']) // 4)
            y[:k] *= np.linspace(0, 1, k)
            y[-k:] *= np.linspace(1, 0, k)
            delen.append(y)
        y = (np.concatenate(delen) * min(1, .97 / top) * 32767).astype(np.int16)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(HZ), '-ac', '1', '-i', '-', '-b:a', '192k', f'{naar}/{n}.mp3'], input=y.tobytes(), check=True)
        shutil.copy(f'{van}/{n}.json', f'{naar}/{n}.json')
    print(f'middentoon {f0:.0f} Hz, {len(D)} stukken')


if __name__ == '__main__':
    main(*sys.argv[1:4])
