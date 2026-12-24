"""Meet de maat van de muziek, zodat Onkel op de tel meeveert. Zo werkten de oude studio's ook: eerst de maat, dan de beweging.

    python maatslag.py lied.mp3 ...        laat tempo, eerste tel en zekerheid zien
"""
import subprocess
import sys

import numpy as np

HZ, STAP = 11025, 128                     # 86 metingen per seconde
RUSTIG = (.75, 1.5)                       # zoveel keer per seconde veert hij; snellere muziek telt hij per twee


def aanslagen(pad, van=0., duur=60.):
    ruw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(van), '-t', str(duur), '-i', pad, '-ac', '1', '-ar', str(HZ), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(ruw, np.float32)
    n = (len(x) - 512) // STAP
    if n < 5 * HZ // STAP:
        return None
    S = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, 512)[::STAP][:n] * np.hanning(512), axis=1))
    S = np.log1p(30 * S)
    a = np.maximum(0, np.diff(S, axis=0)).sum(1)                     # hoeveel er opeens bij komt = aanslag
    glad = np.convolve(a, np.ones(43) / 43, 'same')
    a = np.maximum(0, a - glad)
    return a / (a.std() + 1e-9)


def tellen(pad, van=0., duur=60.):
    """Tijden (s) van de tellen waarop hij meeveert, of None als de maat niet duidelijk is. Loopt mee als de muziek iets versnelt of vertraagt."""
    a = aanslagen(pad, van, duur)
    if a is None:
        return None
    r = HZ / STAP
    s = a - a.mean()                                                 # tempo: bij welke afstand herhalen de aanslagen zich
    ac = np.correlate(s, s, 'full')[len(s) - 1:]
    lag = np.arange(len(ac))
    ac = ac / (len(s) - lag).clip(1) / (s ** 2).mean()
    L = np.arange(int(r / 3.6), int(r / .9))                         # 54 tot 216 tellen per minuut
    kam = ac[L] + .5 * ac[2 * L] + .33 * ac[3 * L]
    P = int(L[np.argmax(kam * np.exp(-.5 * (np.log2(r / L / 2.) / .8) ** 2))])
    # beste rij tellen: sterke aanslagen op ongeveer gelijke afstand (Ellis 2007)
    D = np.arange(int(P * .7), int(P * 1.4) + 1)
    straf = -60. * np.log(D / P) ** 2
    C, vorige = a.copy(), np.full(len(a), -1)
    for i in range(D[-1], len(a)):
        k = C[i - D] + straf
        j = int(np.argmax(k))
        C[i], vorige[i] = a[i] + k[j], i - D[j]
    i = len(a) - 1 - int(np.argmax(C[::-1][:P]))
    rij = []
    while i >= 0:
        rij.append(i)
        i = vorige[i]
    rij = np.array(rij[::-1])
    if len(rij) < 8:
        return None
    top = np.array([a[max(0, i - 2):i + 3].max() for i in rij])
    midden = np.array([a[max(0, i - P // 2 - 2):max(1, i - P // 2 + 3)].max() for i in rij[1:]])
    gelijk = np.std(np.diff(rij)) / P                                # hoe ongelijk de tellen vallen
    if ac[P] < .12 or gelijk > .12 or top.mean() < a.mean() * 1.8:
        return None
    stap = 1
    if r / P > RUSTIG[1]:
        drie = ac[3 * P] > max(ac[2 * P], ac[4 * P]) + .04 and r / P / 3 > .6  # driekwartsmaat of twee- en vierkwartsmaat
        stap = 3 if drie else 2 if r / P / 2 <= RUSTIG[1] else 4
    if stap > 1:                                                     # snelle muziek: alleen op de zwaarste tel
        rij = rij[int(np.argmax([top[k::stap].mean() for k in range(stap)]))::stap]
    return [round(float(i / r + .045 + van), 3) for i in rij]


if __name__ == '__main__':
    for p in sys.argv[1:]:
        m = tellen(p)
        print(p.split('/')[-1], '->', f'{60 / np.median(np.diff(m)):.0f} keer per minuut meeveren, eerste tellen {m[:4]}, ongelijkheid {np.std(np.diff(m)):.3f} s' if m else 'geen duidelijke maat')
