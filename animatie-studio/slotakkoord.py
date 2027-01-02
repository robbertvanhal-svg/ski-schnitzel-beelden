"""De muziek eindigt samen met de film: het echte slot van het liedje klinkt na "Tschüss!", in plaats van dat de muziek halverwege wegzakt.

Het liedje begint gewoon bij het begin en springt ergens op de maat naar een plek die bijna hetzelfde klinkt, zó dat het laatste
akkoord samenvalt met het eind van de film. Is er geen goede plek, dan wisselt ze onder het
woord "Tschüss!" naar het slot: daar bedekt de stem de las. Kan ook dat niet, dan vloeit de muziek uit zoals altijd.

    python slotakkoord.py lied.mp3 34 uit.wav        maakt het liedje 34 seconden lang, met het eigen slot, en zegt waar de sprong zit
"""
import os
import subprocess
import sys
import wave

import numpy as np

import doorlopen as Dl

HZ, STAP = Dl.HZ, Dl.STAP
MARGE = (-.3, .25)                        # zoveel seconden mag het liedje voor of na de film eindigen
REK = .02                                 # zoveel mag het hele liedje sneller of langzamer: dat valt niet op
GOED = .6                                 # slechter dan dit past de sprong niet: dan liever uitvloeien
BEGIN, SLOT = 5., 3.5                     # de sprong valt niet in de eerste 5 seconden en niet in het slot zelf
OP = 4.                                   # na de stem mag de muziek zoveel sterker: onder de stem is ze zo zacht dat je haar op een telefoon bijna niet hoort
ONDER, WISSEL = .4, .3                     # het vangnet: zoveel seconden voor het eind van de stem wisselt de muziek, in zoveel seconden
GALM = 1.3                                # zoveel seconden mag het laatste akkoord naklinken


def _eind(x):
    """Seconden tot het liedje mag ophouden: het laatste akkoord met nog een stukje galm."""
    k = int(.05 * HZ)
    e = np.sqrt((x[:len(x) // k * k].mean(1).reshape(-1, k) ** 2).mean(1))
    hard = np.nonzero(e > .03 * np.percentile(e, 80))[0]
    eind = (hard[-1] + 1) * k / HZ if len(hard) else len(x) / HZ
    a = np.maximum(0, np.diff(Dl._klank(x[-10 * HZ:]), axis=0)).sum(1)            # hoeveel er opeens bij komt = aanslag
    a = np.convolve(a, np.ones(3), 'same')
    klap = np.nonzero(a > .4 * np.percentile(a, 98))[0]
    return min(eind, len(x) / HZ - min(10, len(x) / HZ) + klap[-1] * STAP / HZ + GALM) if len(klap) else eind


def _vlak(F):
    return (F - F.mean(0)) / (F.std() + 1e-6)


def sprong(x, lengte, y=None):
    """y = het doorlopende liedje waar de film mee begint (anders x zelf). (rek, van, naar, verschil): speel tot sample van, ga verder op sample naar. Van is None als het liedje al precies past."""
    F, r, eind = _vlak(Dl._klank(x)), HZ / STAP, _eind(x)
    G, y = (F, x) if y is None else (_vlak(Dl._klank(y)), y)
    v, n, beste = int(Dl.VOOR * r), int(Dl.NA * r), None
    laag, hoog = (lengte + MARGE[0]) / (1 + REK), (lengte + MARGE[1]) / (1 - REK)
    for D in range(int((laag - eind) * r), int((hoog - eind) * r) + 1):           # zoveel stappen later dan in het liedje valt het slot
        duur = eind + D / r
        rek = float(np.clip(lengte / duur, 1 - REK, 1 + REK))                     # > 1: langzamer spelen
        straf = .15 * abs(rek - 1) / REK + .1 * abs(duur * rek - lengte)
        if abs(D) < 3 and y is x:
            s, w, b = straf, 0., None
        else:
            a0, a1 = max(int(BEGIN * r), v, v + D), min(len(G) - n, int((duur - SLOT) * r), len(F) + D - n)   # plekken in de film waar de sprong mag vallen
            if a1 - a0 < 10:
                continue
            i = np.arange(a0 - v, a1 + n)
            d = ((G[i] - F[i - D]) ** 2).mean(1)
            c = np.concatenate([[0], np.cumsum(d)])
            W = (c[v + n:] - c[:-v - n]) / (v + n)
            j = int(np.argmin(W))
            w, b = float(W[j]), a0 + j
            s = w + straf + (.1 if 0 < D < 4 * r else 0)                          # liever geen kort stukje dubbel
        if beste is None or s < beste[0]:
            beste = s, rek, b, D, w
    if beste is None:
        return None
    _, rek, b, D, w = beste
    if b is None:
        return rek, None, None, 0.
    van, naar, m, h = b * STAP, (b - D) * STAP, x.mean(1), int(.012 * HZ)
    q = y[van:van + 4096].mean(1)
    k = [float(np.dot(q, m[naar + j:naar + j + 4096])) / (np.linalg.norm(m[naar + j:naar + j + 4096]) + 1) for j in range(-h, h, 2)]
    return rek, van, max(0, naar - h + 2 * int(np.argmax(k))), w


def maak(pad, lengte, uit, stil=None):
    """Schrijft het liedje met eigen slot, precies lengte seconden, naar uit (wav). stil = vanaf deze seconde is de stem klaar en zwelt de muziek aan.
    Geeft (sprong in de film, rek, verschil, sterkte) terug, of None als er geen goede plek is. Sterkte: zoveel zachter staat het bestand."""
    x = Dl._lees(pad)
    if len(x) / HZ < 8 or lengte < 10:
        return None
    p, y = sprong(x, lengte), x
    if (not p or p[3] > GOED) and lengte > _eind(x):                              # een kort liedje: eerst laten doorlopen, dan pas het slot
        lus = f'{uit}.{os.getpid()}.lus.wav'
        try:
            if Dl.doorlopen(pad, lengte * (1 + REK) + 2, lus):
                y = Dl._lees(lus)
                p = sprong(x, lengte, y)
        finally:
            if os.path.exists(lus):
                os.remove(lus)
    l = int(Dl.LAS * HZ)
    if not p or p[3] > GOED:                                                      # past nergens op de maat: dan wisselen onder het laatste woord, waar de stem de las bedekt
        van, naar = (int((stil - ONDER) * HZ), int((_eind(x) - lengte + stil - ONDER) * HZ)) if stil else (0, 0)
        if not stil or not 1.2 < lengte - stil < 4 or naar < 0 or van + WISSEL * HZ > len(y):
            return None
        p, l = (1., van, naar, 9.), int(WISSEL * HZ)
    rek, van, naar, w = p
    if van is not None:
        f = np.linspace(0, 1, l, dtype=np.float32)[:, None]
        x = np.concatenate([y[:van], y[van:van + l] * (1 - f) + x[naar:naar + l] * f, x[naar + l:]])
    if abs(rek - 1) > .002:
        ruw = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', str(HZ), '-ac', '2', '-i', '-', '-af', f'atempo={1 / rek:.5f}', '-f', 's16le', '-'],
                             input=np.clip(x, -32768, 32767).astype('<i2').tobytes(), capture_output=True, check=True).stdout
        x = np.frombuffer(ruw, np.int16).reshape(-1, 2).astype(np.float32)
    n = int(lengte * HZ)
    x = np.concatenate([x[:n], np.zeros((max(0, n - len(x)), 2), np.float32)])
    t, g = np.arange(n) / HZ, np.ones(n)
    if stil is not None and stil < lengte - .8:
        g += (OP - 1) * np.clip((t - stil) / .35, 0, 1)
    g *= np.sin(np.pi / 2 * np.clip((lengte - t) / .7, 0, 1))                                         # het laatste stukje galm netjes naar nul
    x = x * (g / OP)[:, None].astype(np.float32)
    tijdelijk = f'{uit}.{os.getpid()}.deel'
    with wave.open(tijdelijk, 'wb') as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(HZ)
        f.writeframes(np.clip(x, -32768, 32767).astype('<i2').tobytes())
    os.replace(tijdelijk, uit)
    return None if van is None else round(van / HZ * rek, 2), round(rek, 3), round(w, 3), OP


if __name__ == '__main__':
    print(maak(sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[2]) - 2.3))
