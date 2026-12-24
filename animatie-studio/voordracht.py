"""Maakt van een ingesproken stukje zin een voordracht: de melodie loopt door naar het volgende stukje, het belangrijkste woord
krijgt nadruk en alleen het echte einde zakt diep weg. Alleen numpy nodig.

Waarom: elk stukje zin wordt apart ingesproken. De computerstem denkt dan steeds dat het verhaal klaar is en zakt aan het eind van
elk stukje ongeveer 8 halve tonen weg. Een verteller doet dat pas aan het eind van zijn gedachte.
Hoe: de stem wordt in losse trillingen geknipt en die worden iets dichter op of verder van elkaar teruggezet (PSOLA). De klank van
de stem blijft daardoor dezelfde. De maten voor nadruk komen uit onderzoek naar vertellers (Theune e.a. 2006, zie BRONNEN.md), voorzichtig gekozen.
"""
import numpy as np

STAP = .01                                             # seconden tussen twee metingen van de toonhoogte
LAAG, HOOG = 62., 400.                                 # hier zoeken we de toon van Onkel, in Hz
# beweeglijkheid per gevoel: zoveel keer de melodie van de computerstem
REK = {'groet': 1.1, 'blij': 1.22, 'trots': 1.1, 'feit': .95, 'vraag': 1.08, 'gezellig': .92, 'spanning': .85, 'terzijde': .85, 'citaat': 1.25,
       'pasop': 1., 'afscheid': 1.12}
# hoe laag het eind van een stukje mag komen als er nog iets volgt, naar het laatste leesteken, in halve tonen vanaf zijn gewone toon
OPEN = {'…': -.5, ':': -2., ',': -2., '!': -4., '.': -5., ')': -6.}
NADRUK = dict(toon=2.6, duur=1.18, kracht=2.)          # halve tonen, keer zo lang, dB


def toonhoogte(x, hz):
    """Toon in Hz per 10 ms; 0 waar geen stemklank is. Kiest de route met de minste sprongen, zodat hij niet per ongeluk een octaaf mis zit."""
    k = max(1, hz // 11025)
    y = x[:len(x) // k * k].reshape(-1, k).mean(1)
    h, n, s = hz / k, int(.045 * hz / k), STAP * hz / k
    N = max(1, int((len(y) - n) / s) + 1)
    if len(y) < n + 2:
        return np.zeros(N)
    F = y[(np.arange(N) * s).astype(int)[:, None] + np.arange(n)]
    F = (F - F.mean(1, keepdims=True)) * np.hanning(n)
    m = 2 ** int(np.ceil(np.log2(2 * n)))
    ac = lambda a: np.fft.irfft(np.abs(np.fft.rfft(a, m)) ** 2)
    R, w = ac(F), ac(np.hanning(n))
    lo, hi = int(h / HOOG), int(h / LAAG) + 1
    lag = np.arange(lo, hi)
    C = R[:, lo:hi] / np.maximum(R[:, :1], 1e-9) / (w[lo:hi] / w[0])
    top = np.zeros_like(C, bool)
    top[:, 1:-1] = (C[:, 1:-1] >= C[:, :-2]) & (C[:, 1:-1] > C[:, 2:])
    sterk = np.sqrt((F ** 2).mean(1))
    stil = sterk < .02 * np.percentile(sterk, 95)
    M = 6                                              # hooguit zes kandidaten per moment, plus 'geen stem'
    K = np.argsort(np.where(top, C - .07 * np.log2(lag / lo), -9), 1)[:, ::-1][:, :M]
    waarde = np.take_along_axis(np.where(top, C - .07 * np.log2(lag / lo), -9), K, 1)
    f = h / lag[K]
    kost = np.hstack([-np.where(waarde > 0, waarde, -5), np.where(stil, -2., -.32)[:, None]])
    spoor, D = np.zeros((N, M + 1), int), kost[0]
    for i in range(1, N):
        T = np.full((M + 1, M + 1), .14)
        T[:M, :M] = .3 * np.abs(np.log2(f[i][:, None] / f[i - 1][None]))
        T[M, M] = 0
        S = T + D[None]
        spoor[i] = S.argmin(1)
        D = S.min(1) + kost[i]
    uit, j = np.zeros(N), int(D.argmin())
    for i in range(N - 1, -1, -1):
        if j < M:                                      # fijner dan een heel monster: parabool door de top
            l = K[i, j]
            a, b, c = C[i, max(l - 1, 0)], C[i, l], C[i, min(l + 1, C.shape[1] - 1)]
            uit[i] = h / (lag[l] + (.5 * (a - c) / (a - 2 * b + c) if a - 2 * b + c < 0 else 0))
        j = spoor[i, j]
    return uit


def trillingen(x, hz, f):
    """Plek van elke trilling van de stembanden, en vaste stapjes van 5 ms waar geen stem is. Geeft (plek, lengte, stem ja/nee)."""
    t = lambda i: int((i * STAP + .0225) * hz)
    P, i, N = [], 0, len(f)
    while i < N:
        j = i
        while j < N and (f[j] > 0) == (f[i] > 0):
            j += 1
        a, b = (0 if i == 0 else t(i)), (len(x) if j == N else t(j))
        if f[i] > 0 and j - i >= 3:
            per = lambda q: hz / np.interp(q / hz - .0225, np.arange(i, j) * STAP, f[i:j])
            m = a + int(np.argmax(np.abs(x[a:b])))
            punten = [m]
            for kant in (1, -1):
                p = m
                while True:
                    T = per(p)
                    q = p + kant * T
                    if not a <= q <= b:
                        break
                    T_, z = int(T / 2), int(.18 * T)   # de volgende trilling is waar de golf het best op de vorige lijkt
                    q = int(q)
                    if p - T_ >= 0 and p + T_ < len(x) and q - T_ - z >= 0 and q + T_ + z < len(x):
                        q += int(np.argmax(np.correlate(x[q - T_ - z:q + T_ + z], x[p - T_:p + T_], 'valid'))) - z
                    if abs(q - p) < .4 * T:
                        break
                    punten.append(q)
                    p = q
            punten = sorted(punten)
            P += [(q, per(q), True) for q in punten]
        else:
            P += [(q, .005 * hz, False) for q in range(a, b, int(.005 * hz))]
        i = j
    P.sort()
    return np.array([p[0] for p in P], float), np.array([p[1] for p in P]), np.array([p[2] for p in P])


def zet(x, hz, verhouding, rek):
    """Nieuwe klank met de toon `verhouding(t)` keer zo hoog en de tijd `rek(t)` keer zo lang. Geeft (klank, tijden): tijden(t) rekent oude om naar nieuwe tijd."""
    f = toonhoogte(x, hz)
    P, T, V = trillingen(x, hz, f)
    raster = np.arange(0, len(x) / hz + .005, .005)
    nieuw = np.concatenate([[0], np.cumsum(rek(raster[:-1] + .0025) * .005)])
    heen, terug = (lambda t: np.interp(t, raster, nieuw)), (lambda t: np.interp(t, nieuw, raster))
    n = int(heen(len(x) / hz) * hz) + 1
    marge = int(.03 * hz)
    uit, som = np.zeros(n + 2 * marge), np.zeros(n + 2 * marge)
    X = np.pad(x, marge)
    ts = 0.
    while ts < n:
        ta = terug(ts / hz) * hz
        k = int(np.clip(np.searchsorted(P, ta), 1, len(P) - 1)) if len(P) > 1 else 0
        k = k - 1 if k and abs(P[k - 1] - ta) <= abs(P[k] - ta) else k
        L = int(T[k])
        g = np.hanning(2 * L + 1)
        m, s = int(P[k]) + marge, int(round(ts)) + marge
        a = min(L, m, s)
        b = min(L, len(X) - 1 - m, len(uit) - 1 - s)
        uit[s - a:s + b + 1] += X[m - a:m + b + 1] * g[L - a:L + b + 1]
        som[s - a:s + b + 1] += g[L - a:L + b + 1]
        ts += T[k] / float(verhouding(ta / hz)) if V[k] else T[k]
    uit = uit / np.maximum(som, .45)
    return uit[marge:marge + n], heen


def zacht_op(t, van, tot, rand=.06):
    """1 tussen van en tot, met zachte randen."""
    return np.clip(np.minimum((t - van) / rand + 1, (tot - t) / rand + 1), 0, 1)


def lager_inzetten(t, toon, stem, boven=.5, diep=3.5, duur=.6, rust=.25):
    """Zoveel halve tonen moet het begin van elke zinsnede omlaag: een verteller valt in rond zijn gewone toon. Na een rust begint een nieuwe zinsnede."""
    ts = t[stem]
    begin = ts[np.concatenate([[True], np.diff(ts) > rust])]
    w = np.clip(1 - (t - begin[np.maximum(0, np.searchsorted(begin, t, 'right') - 1)]) / duur, 0, 1)
    return np.clip(toon - boven, 0, diep) * w * w * (3 - 2 * w)


def lettergrepen_uit_elkaar(x, hz, sterkte=.5, meest=3.):
    """Harde lettergrepen iets harder en zwakke iets zachter, hooguit `meest` dB. Scherpe medeklinkers (s, f, t) blijven zoals ze zijn, anders klinkt hij dof."""
    n = int(.01 * hz)
    if len(x) < 20 * n:
        return x
    som = np.cumsum(np.pad(x ** 2, (3 * n + 1, 3 * n)))                                         # lopend gemiddelde over 70 ms
    d = 10 * np.log10(np.maximum(som[6 * n:][:len(x)] - som[:len(x)], 0) / (6 * n) + 1e-12)
    g = np.clip(sterkte * (d - np.median(d[d > d.max() - 25])), -meest, meest)
    dx = np.cumsum(np.pad(np.diff(x, prepend=x[:1]) ** 2, (3 * n + 1, 3 * n)))
    scherp = (dx[6 * n:][:len(x)] - dx[:len(x)]) / np.maximum(som[6 * n:][:len(x)] - som[:len(x)], 1e-9)
    g = np.where(scherp > (2 * np.pi * 2500 / hz) ** 2, np.maximum(g, 0), g)                    # veel hoge tonen: medeklinker
    h = np.hanning(4 * n)
    return x * 10 ** (np.convolve(np.pad(g, 2 * n, 'edge'), h / h.sum(), 'same')[2 * n:-2 * n] / 20)


def draag_voor(monsters, hz, gevoel, woorden, slot='', plek=0., nadruk=(), groot=1., anker=0., kleur=0., rekken=1., vuur=0.):
    """monsters: 16-bits getallen van één stukje zin. slot: het laatste leesteken als er in dezelfde gedachte nog een stukje volgt, anders leeg. plek: 0 = begin van de gedachte, 1 = eind.
    nadruk: nummers van woorden die moeten landen. groot: kleiner dan 1 geeft een grotere, diepere borst en keel.
    anker: zijn vaste middentoon in Hz. De computerstem kiest per stukje een andere hoogte, soms 9 halve tonen hoger, en dan lijkt er iemand anders te praten; hier komt elk stukje terug bij zijn eigen toon.
    kleur: halve tonen hoger of lager voor het gevoel. rekken: keer zo lang. vuur: 0 is rustig, 1 is enthousiast: een beweeglijkere melodie en meer nadruk. Geeft (monsters, woorden) terug; de woordtijden schuiven mee."""
    x = np.array(monsters, np.float64) / 32768
    if groot != 1 and len(x) > hz // 5:                # langzamer afspelen maakt borst en keel groter; `rek` hieronder maakt hem weer even snel
        x = np.interp(np.arange(0, len(x) - 1, groot), np.arange(len(x)), x)
        woorden = [[a / groot, d / groot, w] for a, d, w in woorden]
        monsters = np.clip(x * 32768, -32768, 32767)
    else:
        groot = 1.
    f = toonhoogte(x, hz)
    if (f > 0).sum() < 12:
        return np.array(monsters, np.int16), [list(w) for w in woorden]
    t = np.arange(len(f)) * STAP + .0225
    stem = f > 0
    mid = np.median(f[stem])
    st = 12 * np.log2(np.interp(t, t[stem], f[stem]) / mid)
    r = REK.get(gevoel, 1.)
    omhoog, omlaag = r + .38 * vuur, r + .12 * vuur    # enthousiasme zit in de uitschieters omhoog
    doel = np.where(st > 0, 9 * np.tanh(st * omhoog / 9), st * omlaag)
    doel += (1 - 2 * plek) * .9                        # een gedachte begint iets hoger en komt langzaam tot rust
    if gevoel != 'groet':                              # alleen de groet mag hoog beginnen
        doel -= lager_inzetten(t, doel, stem)
    onder = OPEN.get(slot)
    if onder is None and gevoel != 'afscheid':         # einde van een zin: wel omlaag, maar niet steeds even diep; alleen het afscheid mag helemaal wegzakken
        onder = (-3., -6., -4.5)[sum(len(w[2]) for w in woorden) % 3]
    if onder is not None:                    # er komt nog iets: niet helemaal wegzakken, maar blijven hangen
        eind = t[stem][-1]
        w = np.clip(1 - (eind - t) / .55, 0, 1)
        w = w * w * (3 - 2 * w)
        zacht = onder + np.minimum(0, doel - onder) * .25
        doel = np.where(doel < onder, doel + w * (zacht - doel), doel)
    N = [(woorden[i][0], woorden[i][0] + woorden[i][1]) for i in nadruk if i < len(woorden)]
    for a, b in N:                                     # het belangrijkste woord: een boog omhoog
        u = np.clip((t - a) / max(.08, b - a), 0, 1)
        doel += (NADRUK['toon'] + 1.2 * vuur) * np.sin(np.pi * u)
    doel = np.clip(doel, -11, 12.5)
    if anker:
        weg = 12 * np.log2(mid / anker)
        doel += np.clip(.2 * weg, -1., 1.) + kleur - weg
    glad = np.convolve(np.pad(doel - st, 3, 'edge'), np.ones(7) / 7, 'valid')
    groot *= rekken
    rek = lambda q: groot * (1 + sum((NADRUK['duur'] - 1) * zacht_op(q, a, b) for a, b in N)) if N else groot * np.ones_like(q)
    y, tijd = zet(x, hz, lambda q: 2 ** (np.interp(q, t, glad) / 12), rek)
    y = lettergrepen_uit_elkaar(y, hz, .5 + .12 * vuur, 3. + vuur)
    y *= np.sqrt((x ** 2).mean() / max(1e-12, (y ** 2).mean()))                                 # even luid als eerst
    if N:
        q = np.arange(len(y)) / hz
        y *= 10 ** (sum((NADRUK['kracht'] + 1. * vuur) * zacht_op(q, float(tijd(a)), float(tijd(b))) for a, b in N) / 20)
    top = np.abs(y).max()
    y *= min(1., .97 / max(top, 1e-9))
    W = [[round(float(tijd(a)), 4), round(float(tijd(a + d) - tijd(a)), 4), w] for a, d, w in woorden]
    return (y * 32767).astype(np.int16), W
