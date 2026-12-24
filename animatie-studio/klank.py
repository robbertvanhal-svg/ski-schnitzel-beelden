"""Haalt de digitale klank uit een ingesproken zin. Alleen numpy nodig.

Waarom: een computerstem heeft tussen de woorden doodse stilte (gemeten: 105 dB onder de stem; bij echte opnames van vertellers 24 tot
36 dB), klinkt niet in een kamer, en ademt niet. Daarom krijgt hij hier:
- een kleine houten kamer om zich heen: korte weerkaatsingen en een zachte uitloop
- een heel zacht ruisje van de kamer, dat ook in de rusten doorloopt
- af en toe een zachte ademteug in een lange rust, gemaakt van ruis met de klank van zijn eigen mond
- een beetje warmte in de lage tonen en iets rondere pieken
"""
import numpy as np

KAMER, KAMERRUIS, ADEM = -15., -50., -27.              # dB onder de stem
NAGALM = .28                                           # seconden tot de kamer stil is


def _vouw(x, h):
    n = len(x) + len(h) - 1
    m = 2 ** int(np.ceil(np.log2(n)))
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:n]


def _kleur(x, hz, punten):
    """Geeft x per toonhoogte een andere sterkte: punten = [(Hz, dB), ...]."""
    n = len(x)
    m = 2 ** int(np.ceil(np.log2(n + hz // 10)))
    f = np.fft.rfftfreq(m, 1 / hz)
    p = np.array(punten, float)
    return np.fft.irfft(np.fft.rfft(x, m) * 10 ** (np.interp(np.log2(np.maximum(f, 1)), np.log2(p[:, 0]), p[:, 1]) / 20), m)[:n]


def _kamer(hz):
    """Weerkaatsing van een kleine houten kamer; altijd dezelfde, want hij staat steeds in dezelfde ruimte."""
    g = np.random.default_rng(7)
    n = int(NAGALM * hz)
    t = np.arange(n) / hz
    h = g.standard_normal(n) * 10 ** (-3 * t / NAGALM) * np.clip((t - .008) / .02, 0, 1) * .05
    for ms, k in ((5.3, .55), (8.9, -.42), (13.1, .36), (17.6, .27), (24.3, -.2), (31.7, .15)):
        h[int(ms * hz / 1000)] += k
    h = _kleur(h, hz, [(60, -14), (180, -3), (400, 0), (2500, -2), (5000, -8), (12000, -20)])
    return h / np.sqrt((h ** 2).sum())


def _adem(x, hz, luid, rng, duur):
    """Een ademteug door de mond: ruis met de gemiddelde klank van zijn eigen stem, die aanzwelt en vlak voor het praten stopt."""
    n = int(duur * hz)
    N = 1024
    F = np.array([np.abs(np.fft.rfft(x[i:i + N] * np.hanning(N))) ** 2 for i in range(0, len(x) - N, N)])
    S = np.sqrt(F[F.sum(1) > np.median(F.sum(1))].mean(0))
    S = np.convolve(np.pad(S, 6, 'edge'), np.hanning(13) / 6, 'valid')                         # alleen de vorm van de mond, niet de toon
    f, m = np.fft.rfftfreq(N, 1 / hz), 2 ** int(np.ceil(np.log2(n + 1)))
    q = np.fft.rfftfreq(m, 1 / hz)
    vorm = np.interp(q, f, S) ** .6 * np.clip((q - 250) / 500, 0, 1) * np.clip((9000 - q) / 3500, 0, 1)
    y = np.fft.irfft(np.fft.rfft(rng.standard_normal(m)) * vorm, m)[:n]
    t = np.linspace(0, 1, n)
    y *= np.clip(t / .65, 0, 1) ** 1.3 * np.clip((1 - t) / .18, 0, 1) * (1 + .15 * np.sin(2 * np.pi * (1.7 * t + rng.random())))
    return y * luid * 10 ** (ADEM / 20) / np.sqrt((y ** 2).mean() + 1e-12)


def maak_echt(monsters, hz, rusten=(), staart=.12, zaad=0, vol=0.):
    """monsters: 16-bits getallen. rusten: (van, tot) in seconden; in een lange rust ademt hij, vlak voor het volgende stuk. Woordtijden blijven gelijk; vol = hoeveel warme borststem, 0 tot 1; er komt `staart` seconden bij."""
    x = np.array(monsters, np.float64) / 32768
    e = np.sqrt(np.convolve(x ** 2, np.ones(hz // 50) / (hz // 50), 'same'))
    if len(x) < hz // 5 or e.max() < 1e-3:
        return np.array(monsters, np.int16)
    luid = np.sqrt((x[e > .1 * e.max()] ** 2).mean())
    piek = np.abs(x).max()
    rng = np.random.default_rng(1000 + zaad)
    k = 1.2 + 1.6 * vol
    y = _kleur(x, hz, [(40, -10), (75, 0), (120, k), (280, k), (450, .6), (900, 0), (2600, .8 * vol), (3400, -1.2), (4600, 0), (7000, 1.5), (11000, 2), (13000, -6)])
    y = np.tanh(1.3 * y / piek) / np.tanh(1.3) * piek                                          # pieken ronder
    for a, b in rusten:
        if b - a >= .45:
            d = min(.34, b - a - .16)
            z = _adem(x, hz, luid, rng, d)
            p = int((b - .05) * hz) - len(z)
            y[p:p + len(z)] += z
    y = np.pad(y, (0, int(staart * hz)))
    k = _vouw(y, _kamer(hz))[:len(y)]
    y = y + k * 10 ** (KAMER / 20)
    r = _kleur(rng.standard_normal(len(y)), hz, [(40, -10), (120, 0), (400, -5), (1500, -12), (5000, -20), (12000, -30)])
    y += r * luid * 10 ** (KAMERRUIS / 20) / np.sqrt((r ** 2).mean())
    rand = int(.03 * hz)
    y[-rand:] *= np.linspace(1, 0, rand)
    y *= luid / np.sqrt((y[:len(x)][e > .1 * e.max()] ** 2).mean())
    return (np.clip(y * min(1., .97 / np.abs(y).max()), -1, 1) * 32767).astype(np.int16)
