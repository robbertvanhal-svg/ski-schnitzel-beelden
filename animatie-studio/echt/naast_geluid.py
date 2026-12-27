"""Geluid bij naast.py: eigen stemregels, juchzer, ski's en wind. Schrijft ruw.wav en zeg.json (tekst, tijd, mondstanden) in ECHT_MAP.
regels.json: {"duur": s, "zeg": [{"t": 1.9, "wav": "tts/g1.wav", "nl": "ondertitel"}, ...], "juch": [t, ...], "start": s in de opname}"""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from scipy.ndimage import gaussian_filter1d as glad
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
os.chdir(os.environ.get('ECHT_MAP', '.'))
from jodel import jodel, B, JUCH
HZ = 48000
R = json.load(open('regels.json'))
n = int(R['duur'] * HZ)
t = np.arange(n) / HZ
g = np.random.default_rng(3)
rms = lambda x: np.sqrt((x[abs(x) > .02] ** 2).mean())
zacht = lambda f, x, k='low': sosfilt(butter(2, f / (HZ / 2), k, output='sos'), x)
afst = np.interp(t, *zip(*R['afstand']))
droog, zeg = np.zeros(n), []


def leg(x, t0, sterk):
    x = resample_poly(x, 2, 1) * sterk
    i = int(t0 * HZ)
    x = x[:max(0, n - i)]
    droog[i:i + len(x)] += x


for z in R['zeg']:
    x, h = sf.read(z['wav'])
    assert h == HZ // 2
    leg(x, z['t'], .20 / rms(x))
    k = int(.04 * h)
    e = np.array([np.sqrt((x[i:i + k] ** 2).mean()) for i in range(0, len(x) - k, k)])
    zc = np.array([(np.diff(np.sign(x[i:i + k])) != 0).mean() for i in range(0, len(x) - k, k)])
    e = np.clip(e / np.percentile(e, 92), 0, 1)
    zeg.append(dict(t=z['t'], duur=len(x) / h, nl=z['nl'], mond=[(round(float(.35 * (1 - min(1, c * 5)) * a), 2), round(float(a), 2), round(float(.25 + .4 * min(1, c * 4)), 2)) for a, c in zip(e, zc)]))
for t0 in R['juch']:
    x, M = jodel(JUCH[:-1])
    leg(x, t0, .15 / rms(x))
    d = len(x) / (HZ // 2)
    mond = [next(m[1] for m in reversed(M) if m[0] <= max(q, M[0][0])) or (0, .1, .8) for q in np.arange(0, d, .04)]
    zeg.append(dict(t=t0, duur=d, nl='', mond=[tuple(map(float, m)) for m in mond]))
json.dump(zeg, open('zeg.json', 'w'), ensure_ascii=False)
ver = np.clip((afst - 4) / 22, 0, 1)
stem = (droog * (1 - ver) + zacht(3800, droog) * ver) * 10 ** (-4 * ver / 20)
wind = zacht(420, g.standard_normal(n + HZ))[HZ:]
wind *= (.7 + .3 * np.sin(2 * np.pi * .13 * t + 1) + .2 * np.sin(2 * np.pi * .31 * t)) / wind.std()
vaart = np.interp(t, *zip(*R['vaart']))
ski = zacht(1400, zacht(7000, g.standard_normal(n)), 'high')
druk = np.interp(t, *zip(*R['druk']))
ski = ski / ski.std() * (.35 + .65 * druk) * np.clip(vaart / 11, 0, 1) ** .7
tot = stem + wind * (.006 + .010 * vaart / 11) + ski * .040
tot *= np.clip(t / .15, 0, 1) * np.clip((R['duur'] - t) / .6, 0, 1)
sf.write('ruw.wav', tot / max(1, np.abs(tot).max() * 1.02), HZ)
