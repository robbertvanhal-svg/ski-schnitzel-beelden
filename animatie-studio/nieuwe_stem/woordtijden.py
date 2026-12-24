"""Zoekt op wanneer elk woord klinkt in een opname zonder woordtijden.

Een tweede opname van dezelfde tekst, waarvan de woordtijden wel bekend zijn (edge-tts), wordt er elastisch naast gelegd.
Alleen numpy nodig."""
import numpy as np

STAP = .01


def kenmerken(x, hz):
    """Klankvorm per honderdste seconde: 12 getallen voor de klank en 1 voor de sterkte, los van wie er spreekt."""
    x = np.asarray(x, np.float64)
    x = np.append(x[0], x[1:] - .95 * x[:-1])
    n, stap = 1024 if hz > 30000 else 512, hz * STAP
    m = max(1, int(len(x) / stap))
    x = np.pad(x, (n // 2, n))
    F = np.array([np.abs(np.fft.rfft(x[int(i * stap):int(i * stap) + n] * np.hanning(n))) ** 2 for i in range(m)])
    f = np.fft.rfftfreq(n, 1 / hz)
    mel = lambda q: 2595 * np.log10(1 + q / 700)
    p = 700 * (10 ** (np.linspace(mel(120), mel(7500), 28) / 2595) - 1)
    B = np.array([np.interp(f, p[i:i + 3], [0, 1, 0], 0, 0) for i in range(26)])
    B /= B.sum(1, keepdims=True) + 1e-9
    L = np.log(F @ B.T + 1e-9 * F.max() + 1e-12)
    C = L @ np.cos(np.pi * np.outer(np.arange(26) + .5, np.arange(1, 13)) / 26)
    e = L.max(1)
    luid = e > np.percentile(e, 95) - 7
    C = (C - C[luid].mean(0)) / (C[luid].std(0) + 1e-6)
    C[~luid] *= .3                                                          # in stiltes telt vooral dat het stil is
    return np.column_stack([C, 3.5 * np.clip((e - np.percentile(e, 95)) / 7, -1.5, .3)]), luid


def leg_naast(A, B, straf=.6):
    """Elastisch naast elkaar leggen (DTW). Geeft per stapje van A de plek in B, en hoe goed het past (lager is beter)."""
    n, m = len(A), len(B)
    D = np.sqrt(np.maximum((A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None] - 2 * A @ B.T, 0))
    K, R = np.full((n + 1, m + 1), np.inf), np.zeros((n + 1, m + 1), np.int8)
    K[0, 0] = 0
    for d in range(2, n + m + 1):                                           # per schuine lijn, dan kan het zonder trage lussen
        i = np.arange(max(1, d - m), min(n, d - 1) + 1)
        j = d - i
        c = D[i - 1, j - 1]
        keus = np.array([K[i - 1, j - 1] + 2 * c, K[i - 1, j] + c + straf, K[i, j - 1] + c + straf])
        b = keus.argmin(0)
        K[i, j], R[i, j] = keus[b, np.arange(len(i))], b
    i, j, pad = n, m, []
    while i > 0 and j > 0:
        pad.append((i - 1, j - 1))
        r = R[i, j]
        i, j = i - (r != 2), j - (r != 1)
    P = np.array(pad[::-1])
    return np.array([P[P[:, 0] == q, 1].mean() for q in range(n)]), K[n, m] / (n + m)


def zet_over(bekend, hz_a, W, nieuw, hz_b):
    """W = [[begin, duur, woord], ...] bij `bekend`. Geeft dezelfde woorden met hun tijden in `nieuw`, en hoe goed het past."""
    A, _ = kenmerken(bekend, hz_a)
    B, luid = kenmerken(nieuw, hz_b)
    T, past = leg_naast(A, B)
    plek = lambda t: float(np.interp(t / STAP, np.arange(len(T)), T)) * STAP
    uit, vorig = [], 0.
    for t, d, w in W:
        a, b = max(vorig, plek(t)), plek(t + d)
        i, j = int(a / STAP), int(b / STAP)
        while i < j - 4 and not luid[min(i, len(luid) - 1)]:                # begint en eindigt waar er echt geluid is
            i += 1
        while j > i + 4 and not luid[min(j, len(luid)) - 1]:
            j -= 1
        a, b = max(a, i * STAP), max(i * STAP + .04, min(b, j * STAP))
        uit.append([a, b - a, w])
        vorig = b
    return uit, past
