"""Zachte omgevingsgeluiden, zelf gemaakt met rekenwerk: wind buiten, knapperend vuur binnen, een sneeuwvlaag en het tikken van een bord.

Geen opnames van anderen en geen muziek. Aan met "geluiden": true in het json-bestand; alles blijft ver onder de stem.
"""
import wave

import numpy as np

HZ = 44100
VUUR = ('berghut_kachel', 'skihut_binnen')
BINNEN = VUUR + ('berghut_bar', 'slaapkamer')


def _ruis(n, laag, hoog, g):
    """Ruis tussen twee toonhoogtes."""
    F = np.fft.rfft(g.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / HZ)
    F *= 1 / (1 + (laag / np.maximum(f, 1)) ** 4) / (1 + (f / hoog) ** 4)
    x = np.fft.irfft(F, n)
    return x / (abs(x).max() + 1e-9)


def _golf(n, traag, g):
    p = g.random(int(n / HZ / traag) + 3)
    return np.interp(np.arange(n) / HZ / traag, np.arange(len(p)), p)


def wind(duur, g):
    n = int(duur * HZ)
    return (_ruis(n, 180, 650, g) * (.35 + .65 * _golf(n, 1.7, g)) + .25 * _ruis(n, 700, 1500, g) * _golf(n, 1.1, g) ** 2) * .5


def vuur(duur, g):
    n = int(duur * HZ)
    x = _ruis(n, 60, 260, g) * .22 * (.6 + .4 * _golf(n, .5, g))
    for t in np.cumsum(g.exponential(.16, int(duur / .16) + 1)):          # knappertjes
        i, m = int(t * HZ), int(HZ * g.uniform(.004, .018))
        if i + m < n:
            x[i:i + m] += g.standard_normal(m) * np.exp(-np.arange(m) / m * 6) * g.uniform(.05, .5) ** 1.6
    return x


def vlaag(g, duur=1.1):
    n = int(duur * HZ)
    u = np.linspace(0, 1, n)
    boog = np.sin(np.pi * u) ** 2
    return (_ruis(n, 300, 1400, g) * (1 - u) + _ruis(n, 900, 3800, g) * u * .8) * boog


def tik(g):
    """Houten bord dat aan zijn touwen tot stilstand komt."""
    t = np.arange(int(.22 * HZ)) / HZ
    return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((410, .6, 38), (690, .35, 55), (1130, .18, 80)))


def maak_spoor(spec, pad, duur, begin=0.):
    """Schrijft een stereo wav met de omgeving bij het decor. begin = lengte van de openingstitel."""
    g = np.random.default_rng(7)
    n = int(duur * HZ)
    s = np.zeros((n, 2))
    a = spec.get('achtergrond', '')
    D = sorted(((d.get('van', 0), d['naam']) for d in spec.get('decors') or []), key=lambda d: d[0]) or [(0, a if isinstance(a, str) else a.get('naam', ''))]

    def leg(x, t, sterkte, plek=0.):
        i = int((t + begin) * HZ)
        x = x[:max(0, n - i)]
        s[i:i + len(x), 0] += x * sterkte * (1 - plek * .5)
        s[i:i + len(x), 1] += x * sterkte * (1 + plek * .5)
    for k, (van, naam) in enumerate(D):
        tot = D[k + 1][0] if k + 1 < len(D) else duur - begin
        d = tot - van + .5
        bed = wind(d, g) * .9 if naam not in BINNEN else vuur(d, g) if naam in VUUR else None
        if bed is not None:
            r = np.minimum(1, np.minimum(np.arange(len(bed)), np.arange(len(bed))[::-1]) / (.4 * HZ))       # in- en uitvloeien
            for kant in (0, 1):
                i = int((van + begin) * HZ)
                y = np.roll(bed, kant * 700)[:max(0, n - i)] * r[:max(0, n - i)]
                s[i:i + len(y), kant] += y * .10
        if k:
            leg(vlaag(g), van - .5, .22)
    for l in spec.get('lagen', []):
        if l['soort'] == 'bord' and l.get('touw') and l.get('van', 0) > 0:
            leg(tik(g), l['van'] + .42, .09, .3)
    with wave.open(pad, 'w') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(HZ)
        w.writeframes((np.clip(s, -1, 1) * 32767).astype(np.int16).tobytes())
    return pad
