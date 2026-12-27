"""Geluidjes bij valpartijen, helemaal uitgerekend (geen opnames): python klapgeluid.py naam uit.wav om er een te horen.

spoor([[t, naam, sterkte, duur], ...], lengte) geeft één mono-spoor op 48 kHz; sterkte 1 = ongeveer even hard als de stem, duur mag weg.
"""
import sys

import numpy as np

HZ = 48000
G = np.random.default_rng(5)


def _t(d):
    return np.arange(int(d * HZ)) / HZ


def _band(n, laag, hoog, scherp=1.):
    """Ruis tussen twee toonhoogtes."""
    f = np.fft.rfftfreq(n, 1 / HZ)
    a = 1 / (1 + (laag / np.maximum(f, 1)) ** (4 * scherp)) / (1 + (f / hoog) ** (4 * scherp))
    x = np.fft.irfft(np.fft.rfft(G.standard_normal(n)) * a / np.maximum(np.sqrt(np.maximum(f, 20) / 400), .3), n)
    return x / max(1e-9, np.abs(x).max())


def _toon(f):
    return np.sin(2 * np.pi * np.cumsum(f) / HZ)


def _uit(x, d=.02):
    k = min(len(x), int(d * HZ))
    x[-k:] *= np.linspace(1, 0, k)
    return x


def zoef(d=.45):
    t = _t(d)
    u = t / d
    a, b = _band(len(t), 250, 900), _band(len(t), 900, 3200)
    h = np.sin(np.pi * u) ** 1.6
    return (a * (1 - h) + b * h) * h


def plof(d=.7):
    t = _t(d)
    bas = _toon(48 + 75 * np.exp(-t / .035)) * np.exp(-t / .11)
    return np.tanh(1.7 * (bas + .55 * _band(len(t), 150, 1500) * np.exp(-t / .07) + .16 * _band(len(t), 1500, 6000) * np.exp(-t / .22)))


def dof(d=.35):
    t = _t(d)
    return .8 * _toon(60 + 60 * np.exp(-t / .03)) * np.exp(-t / .07) + .4 * _band(len(t), 200, 1800) * np.exp(-t / .05)


def plons(d=1.3):
    t = _t(d)
    x = .8 * _band(len(t), 400, 5000) * np.minimum(1, t / .015) * np.exp(-t / .28) + .5 * _toon(70 + 60 * np.exp(-t / .05)) * np.exp(-t / .12)
    for _ in range(16):
        x = _bij(x, _druppel(G.uniform(500, 1500)), G.uniform(.18, d - .15), G.uniform(.08, .2))
    return x


def _bij(x, y, t, v=1.):
    i = int(t * HZ)
    n = min(len(y), len(x) - i)
    if n > 0:
        x[i:i + n] += y[:n] * v
    return x


def _druppel(f, d=.07):
    t = _t(d)
    return _uit(_toon(f * (1 + 1.3 * t / d)) * np.exp(-t / .02))


def blub(d=1.):
    x = np.zeros(int(d * HZ))
    tt = 0.
    while tt < d - .12:
        t = _t(.11)
        x = _bij(x, _uit(_toon(170 + 190 * (t / .11) ** 1.5) * np.sin(np.pi * t / .11)), tt, G.uniform(.6, 1))
        tt += G.uniform(.09, .20)
    return x


def fluit_op(d=.6, a=520, b=1500):
    t = _t(d)
    f = a * (b / a) ** ((t / d) ** .8) * (1 + .012 * np.sin(2 * np.pi * 6.5 * t))
    x = _toon(f) + .12 * _toon(2 * f) + .05 * _band(len(t), 900, 3000)
    return _uit(x * np.minimum(1, t / .03) * .55, .06)


def fluit_neer(d=.8):
    return fluit_op(d, 1550, 430)


def boing(d=.8):
    t = _t(d)
    f = 150 + 70 * np.sin(2 * np.pi * 11 * t) * np.exp(-t / .3) + 60 * t
    return _uit(np.tanh(1.5 * (_toon(f) + .5 * _toon(2.01 * f) + .25 * _toon(3.02 * f))) * np.exp(-t / .26) * .8)


def skier(d=1.):
    t = _t(d)
    return _uit(_band(len(t), 1600, 6500) * (.55 + .45 * np.sin(np.pi * t / d)) * np.minimum(1, t / .08) * .8, .12)


def kanon(d=1.6):
    t = _t(d)
    x = _band(len(t), 180, 2600) * (.8 + .2 * np.sin(2 * np.pi * 17 * t)) * np.minimum(1, t / .05)
    return _uit(_bij(x * .75, plof(.5), 0, .8), .3)


def klak(d=.16):
    t = _t(d)
    return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / k) for f, a, k in ((820, .7, .022), (1370, .45, .014), (2210, .3, .009))) + .3 * _band(len(t), 1000, 5000) * np.exp(-t / .006)


def bibber(d=1.):
    x = np.zeros(int(d * HZ))
    for i in range(int(d * 15)):
        x = _bij(x, klak(.05), i / 15 + G.uniform(0, .012), G.uniform(.5, .9))
    return x


def tring(d=.9):
    t = _t(d)
    x = np.zeros(len(t))
    for s, f in ((0, 1046.5), (.10, 1568.)):
        q = _t(d - s)
        x = _bij(x, (np.sin(2 * np.pi * f * q) + .35 * np.sin(2 * np.pi * 2.76 * f * q) * np.exp(-q / .06)) * np.exp(-q / .22), s, .6)
    return _uit(x)


def pop(d=.12):
    t = _t(d)
    return _uit(_toon(380 + 900 * (t / d)) * np.exp(-t / .03))


def vogels(d=1.6):
    """Duizelig: getjilp in een kringetje."""
    x = np.zeros(int(d * HZ))
    for i in range(int(d / .19)):
        t = _t(.10)
        f = 2300 + 500 * np.sin(i * 1.9) + 900 * np.sin(np.pi * t / .10)
        x = _bij(x, _uit(_toon(f) * np.sin(np.pi * t / .10)), i * .19, .5)
    return x


def spoor(lijst, lengte):
    x = np.zeros(int(lengte * HZ))
    for t, naam, sterkte, *d in lijst:
        y = globals()[naam](*d)
        _bij(x, np.asarray(y), max(0, t), .42 * sterkte)
    return x


if __name__ == '__main__':
    import wave
    y = np.clip(globals()[sys.argv[1]]() * .8, -1, 1)
    with wave.open(sys.argv[2], 'wb') as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(HZ)
        w.writeframes((y * 32767).astype('<i2').tobytes())
