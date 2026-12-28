"""Laat een liedje dat korter is dan de film netjes doorlopen: het springt terug naar een plek die bijna hetzelfde klinkt, midden in de maat door.

    python doorlopen.py lied.mp3 40 uit.wav        maakt het liedje 40 seconden lang en zegt waar de lassen zitten
"""
import os
import subprocess
import sys
import wave

import numpy as np

HZ, STAP, BANDEN = 44100, 512, 40
KORTST = 7.                                                          # seconden: een korter rondje hoor je terugkomen
VOOR, NA = .7, 1.4                                                   # zoveel seconden rond de las moeten op elkaar lijken
LAS = .06                                                            # seconden overvloeien


def _lees(pad):
    ruw = subprocess.run(['ffmpeg', '-v', 'error', '-i', pad, '-ac', '2', '-ar', str(HZ), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(ruw, np.int16).reshape(-1, 2).astype(np.float32)


def _klank(x):
    """Per 12 ms: de sterkte in 40 toonhoogtebanden."""
    m, N = x.mean(1) / 32768, 4096
    v = np.lib.stride_tricks.sliding_window_view(np.pad(m, N // 2), N)[::STAP]
    ram, g = np.hanning(N).astype(np.float32), np.unique(np.geomspace(60 * N / HZ, 8000 * N / HZ, BANDEN + 1).astype(int))
    uit = []
    for i in range(0, len(v), 512):
        S = np.abs(np.fft.rfft(v[i:i + 512] * ram, axis=1))
        uit.append(np.stack([S[:, a:b].mean(1) for a, b in zip(g, g[1:])], 1))
    return np.log1p(20 * np.concatenate(uit)).astype(np.float32)


def las(x, lengte):
    """(van, naar, verschil): op sample van springt het liedje terug naar sample naar. None = geen goede plek."""
    F, r = _klank(x), HZ / STAP
    sterk = np.convolve(F.mean(1), np.ones(int(r)) / int(r), 'same')
    leeft = np.nonzero(sterk > .55 * np.median(sterk))[0]             # zonder de stilte of het uitvloeien aan het eind
    if not len(leeft):
        return None
    b0, eind, v, n = max(leeft[0], int(VOOR * r) + 1), leeft[-1], int(VOOR * r), int(NA * r)
    F = (F - F.mean(0)) / (F.std() + 1e-6)
    beste = None
    for D in range(int(KORTST * r), eind - b0 - n):
        d = ((F[b0 - v + D:eind] - F[b0 - v:eind - D]) ** 2).mean(1)
        c = np.concatenate([[0], np.cumsum(d)])
        w = (c[v + n:] - c[:-v - n]) / (v + n)                        # gemiddeld verschil in het venster rond elke las
        keer = np.ceil(np.maximum(1, (lengte * r - b0 - np.arange(len(w)) - D) / D))      # zoveel lassen zijn er dan nodig
        s = w * (1 + .4 * (keer - 1))                                 # liever één las die iets minder past dan vijf keer hetzelfde stukje
        i = int(np.argmin(s))
        if beste is None or s[i] < beste[0]:
            beste = s[i], w[i], b0 + i, b0 + i + D
    if beste is None:
        return None
    _, ver, b, a = beste
    b, a, m, h = b * STAP, a * STAP, x.mean(1), int(.012 * HZ)        # op de golf nauwkeurig: hoogstens 12 ms schuiven
    q = m[b:b + 4096]
    k = [float(np.dot(q, m[a + j:a + j + 4096])) / (np.linalg.norm(m[a + j:a + j + 4096]) + 1) for j in range(-h, h, 2)]
    return a - h + 2 * int(np.argmax(k)), b, float(ver)


def doorlopen(pad, lengte, uit):
    """Schrijft het liedje met de gevraagde lengte (s) naar uit (wav). Geeft de tijden van de lassen terug, of None als het liedje geen goede plek heeft."""
    x = _lees(pad)
    p = las(x, lengte)
    if not p:
        return None
    van, naar, ver = p
    n, l = int(lengte * HZ), int(LAS * HZ)
    y, plekken = x[:van + l].copy(), []
    f = np.linspace(0, 1, l, dtype=np.float32)[:, None]
    while len(y) < n:
        plekken.append(round((len(y) - l) / HZ, 2))
        y[-l:] = y[-l:] * (1 - f) + x[naar:naar + l] * f
        y = np.concatenate([y, x[naar + l:van + l]])
    tijdelijk = f'{uit}.{os.getpid()}.deel'
    with wave.open(tijdelijk, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(HZ)
        w.writeframes(np.clip(y[:n], -32768, 32767).astype('<i2').tobytes())
    os.replace(tijdelijk, uit)
    return plekken, round(ver, 3)


if __name__ == '__main__':
    print(doorlopen(sys.argv[1], float(sys.argv[2]), sys.argv[3]))
