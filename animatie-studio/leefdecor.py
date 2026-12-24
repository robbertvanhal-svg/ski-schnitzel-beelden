"""Laat het decor leven: rook uit de schoorsteen, echt vuur in de kachel en een ademwolkje in de kou.

Getekend zoals effectentekenaars het doen: rook gaat snel omhoog, remt dan af en krult aan beide kanten anders; vuur bestaat uit
spitse vlammen die elkaar voeden en af en toe een stukje loslaten; stoom is meteen weer weg. Niets loopt gelijk op.
Alles volgt uit de tijd t, dus elk beeld kan los en in elke volgorde worden gemaakt. Uitzetten: "leefdecor": false in het json-bestand."""
import math
import os

import cv2
import numpy as np

import teken as T

# plek in het decor (deel van de breedte en hoogte van de tekening)
ROOK = {'berghut_buiten': [dict(x=.392, y=.484, maat=1.)], 'bergdorp': [dict(x=.105, y=.535, maat=.55, pijp=True), dict(x=.655, y=.532, maat=.62, pijp=True)]}
VUUR = {'berghut_kachel': dict(x0=.424, x1=.634, boven=.561, onder=.5925)}
BOMEN = {'bergdorp': [dict(x0=.176, x1=.298, top=.5075, voet=.6305), dict(x0=.798, x1=.935, top=.5025, voet=.6405)]}      # omtrek in achtergronden/<naam>_bomen.png
# grote bomen voor sneeuw of bergen: daar buigt een zachte strook van de tekening mee, dus geen omtrek nodig (x = stam bij de top)
BOMEN_ZACHT = {'piste': [dict(x=.104, b=.180, top=.300, voet=.540)],
               'loipe': [dict(x=.089, b=.155, top=.337, voet=.566), dict(x=.283, b=.160, top=.323, voet=.562), dict(x=.430, b=.183, top=.297, voet=.567),
                         dict(x=.636, b=.189, top=.320, voet=.570), dict(x=.876, b=.180, top=.332, voet=.572)]}
BUITEN = ('bergdorp', 'berghut_avond', 'berghut_buiten', 'berghut_deur', 'berghut_deur_open', 'bergtop', 'dalstation', 'dalstation_leeg', 'loipe',
          'piste', 'skihut_buiten', 'skihut_buiten_leeg', 'skihut_deur', 'skihut_deur_leeg')


def toeval(n, k=0):
    """Vast 'toevallig' getal van 0 tot 1 bij n en k."""
    return math.sin(n * 127.1 + k * 311.7 + 1.3) * 43758.5453 % 1


def _wolk(fr, bollen, licht, donker, dekking, zacht):
    """Tekent bollen [(x, y, straal, sterkte)] als één zachte wolk met een lichte bovenkant en een koelere onderkant."""
    H, W = fr.shape[:2]
    bollen = [b for b in bollen if b[2] > .5 and b[3] > .01]
    if not bollen:
        return
    r = max(b[2] for b in bollen) + 3 * zacht
    x0, x1 = max(0, int(min(b[0] for b in bollen) - r)), min(W, int(max(b[0] for b in bollen) + r))
    y0, y1 = max(0, int(min(b[1] for b in bollen) - r)), min(H, int(max(b[1] for b in bollen) + r))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    k = .5
    m = np.zeros((int((y1 - y0) * k) + 1, int((x1 - x0) * k) + 1), np.uint8)
    schaduw = m.copy()
    for x, y, s, a in sorted(bollen, key=lambda b: b[3]):
        c, straal = ((x - x0) * k, (y - y0) * k), s * k
        cv2.circle(m, (int(c[0] * 8), int(c[1] * 8)), int(straal * 8), int(255 * a), -1, cv2.LINE_AA, 3)
        cv2.circle(schaduw, (int(c[0] * 8), int(c[1] * 8)), int(straal * 8), 255, -1, cv2.LINE_AA, 3)
        cv2.circle(schaduw, (int((c[0] - .22 * straal) * 8), int((c[1] - .30 * straal) * 8)), int(straal * .86 * 8), 0, -1, cv2.LINE_AA, 3)
    af = lambda g, z: cv2.resize(cv2.GaussianBlur(g, (0, 0), max(.6, z * k)), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    m, schaduw = af(m, zacht) * dekking, af(schaduw, 1.6 * zacht) * .8
    kleur = np.array(licht, np.float32) * (1 - schaduw) + np.array(donker, np.float32) * schaduw
    s = fr[y0:y1, x0:x1]
    s[:] = np.clip(s * (1 - m) + kleur * m, 0, 255).astype(np.uint8)


def rook(fr, x, y, t, maat):
    """Rookpluim vanaf (x, y); maat = grootte van een bol aan het begin, in beeldpunten."""
    om_de, leven = .17, 5.2
    bollen = []
    for n in range(int((t - leven) // om_de), int(t // om_de) + 1):
        a = t - n * om_de - .10 * toeval(n)
        if not 0 < a < leven:
            continue
        u = a / leven
        hoog = maat * (9.5 * (1 - math.exp(-a / 2.2)) + 1.2 * a)                         # eerst snel, dan steeds trager
        wind = maat * (.55 * a ** 1.55 + .8 * math.sin(a * 1.5 + n * .9) * u)
        s = maat * (.62 + 2.3 * u ** .75) * (.8 + .4 * toeval(n, 1))
        dek = min(1, a / .10) * (1 - u) ** 1.25
        for j, kant in enumerate((-1, 1, 0)):                                            # links en rechts krullen tegen elkaar in
            h = kant * (1.6 * a + 6.28 * toeval(n, 2 + j))
            bollen.append((x + wind + .55 * s * math.cos(h) * abs(kant), y - hoog + .42 * s * math.sin(h), s * (.72 + .3 * toeval(n, 5 + j)), dek))
    _wolk(fr, bollen, (244, 246, 248), (206, 186, 176), .80, maat * .28)


def adem(fr, x, y, a, maat, kant=1):
    """Ademwolkje dat a seconden geleden uit de mond kwam; binnen een seconde is het weg."""
    u = a / .95
    if not 0 < u < 1:
        return
    bollen = []
    for j in range(5):
        v = max(0, u - .05 * j)
        w = kant * maat * (1.9 * (1 - math.exp(-3 * v)) + .16 * j * v * 4)
        bollen.append((x + w, y - maat * (.15 + .8 * v ** 1.3 + .22 * math.sin(2.4 * j) * v), maat * (.12 + .42 * v) * (.75 + .5 * toeval(j, 9)), min(1, u / .12) * (1 - u) ** .8))
    _wolk(fr, bollen, (255, 254, 252), (232, 214, 200), .88, maat * .09)


def vuur(fr, x0, x1, boven, onder, t):
    """Vlammen in de kachelopening."""
    b, h = x1 - x0, onder - boven
    X0, X1, Y0, Y1 = (int(round(v)) for v in (x0, x1, boven, onder))
    H, W = fr.shape[:2]
    if X1 <= 0 or X0 >= W or Y1 <= 0 or Y0 >= H or X1 - X0 < 8 or Y1 - Y0 < 8:
        return
    S = np.zeros((Y1 - Y0, X1 - X0, 3), np.uint8)
    S[:] = (22, 26, 44)
    g = np.linspace(0, 1, S.shape[0], dtype=np.float32)[:, None, None]
    S = np.clip(S * (1 - g) + np.array((26, 62, 148), np.float32) * g * (.85 + .1 * math.sin(t * 7.3)), 0, 255).astype(np.uint8)       # gloed op de achterwand
    hh = S.shape[0]
    P = lambda pts: np.round(np.array(pts) * 8).astype(np.int32)
    for laag, (kleur, groot) in enumerate((((28, 86, 226), 1.), ((40, 158, 250), .70), ((130, 228, 255), .40))):       # oranje, geel, bijna wit
        for i in range(6):
            f = 6.1 + 3.2 * toeval(i, 1)
            top = (.62 + .30 * toeval(i, 2)) * (1 + .20 * math.sin(t * f + 6 * toeval(i, 3)) + .10 * math.sin(t * f * 2.3 + i)) * groot * (1 - .25 * abs(i - 2.5) / 2.5)
            cx = b * (.10 + .16 * i) + b * .012 * math.sin(t * 5 + 2 * i)
            br = b * .105 * (.8 + .4 * toeval(i, 4)) * (.45 + .55 * groot)
            L, R = [], []
            for q in np.linspace(0, 1, 11):                     # q = 0 onder, 1 de punt; de golf loopt naar boven door de vlam
                zw = b * .030 * q ** 1.3 * math.sin(t * f * 1.15 - 3.4 * q + 5 * toeval(i, 5))
                d = br * (1 - q) ** .8 * (1 + .55 * math.sin(math.pi * min(1, q * 1.5)))
                yy = hh * (1.04 - top * q)
                L.append((cx + zw - d, yy))
                R.append((cx + zw + d, yy))
            cv2.fillPoly(S, [P(L + R[::-1])], kleur, cv2.LINE_AA, 3)
            if laag == 0:                                        # een los vlampje dat even mee omhoog gaat
                c = (t * (1.1 + .5 * toeval(i, 6)) + toeval(i, 7)) % 1
                if c < .45:
                    s = br * .22 * (1 - c / .45)
                    yy = hh * (1.02 - top - .55 * c)
                    xx = cx + b * .05 * math.sin(6 * c + i)
                    cv2.fillPoly(S, [P([(xx, yy - 2.2 * s), (xx + s, yy), (xx, yy + s), (xx - s, yy)])], kleur, cv2.LINE_AA, 3)
    cv2.rectangle(S, (0, hh - max(2, hh // 11)), (S.shape[1], hh), (24, 34, 58), -1)          # houtblokken
    a0, a1, c0, c1 = max(0, X0), min(W, X1), max(0, Y0), min(H, Y1)
    fr[c0:c1, a0:a1] = S[c0 - Y0:c1 - Y0, a0 - X0:a1 - X0]
    lijn = max(2, int(b * .012))
    cv2.rectangle(fr, (X0, Y0), (X1, Y1), T.INKT, lijn, cv2.LINE_AA)


def schoorsteen(fr, x, y, m):
    b, h = m * 1.15, m * 1.7
    p = lambda *q: tuple(int(round(v)) for v in q)
    cv2.rectangle(fr, p(x - b / 2, y), p(x + b / 2, y + h), (70, 96, 142), -1)
    cv2.rectangle(fr, p(x - b / 2, y), p(x + b / 2, y + h), T.INKT, max(2, int(m * .12)), cv2.LINE_AA)
    cv2.rectangle(fr, p(x - b * .66, y - m * .32), p(x + b * .66, y + m * .06), (246, 244, 240), -1)
    cv2.rectangle(fr, p(x - b * .66, y - m * .32), p(x + b * .66, y + m * .06), T.INKT, max(2, int(m * .12)), cv2.LINE_AA)


def _boom(naam, i, k):
    """Boom i los van het decor, op de maat van het beeld: (boom met dekking, decor zonder boom, dekking van het lapje)."""
    l = T.onthoud(('bg', naam), lambda: None)
    a = T.onthoud(('bomen', naam), lambda: cv2.imread(os.path.join(T.BEELDEN, 'achtergronden', naam + '_bomen.png'), 0))
    h, w = l.shape[:2]
    b = BOMEN[naam][i]
    x0, x1, y0, y1 = int(b['x0'] * w), int(b['x1'] * w), int(b['top'] * h) - 8, int(b['voet'] * h)
    p, m = l[y0:y1, x0:x1], a[y0:y1, x0:x1]
    _, nr, deel, _ = cv2.connectedComponentsWithStats((m > 90).astype(np.uint8))                 # alleen deze boom, niet een tak van de buurman
    m = np.where(cv2.dilate((nr == 1 + np.argmax(deel[1:, 4])).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, m, 0).astype(np.uint8)
    leeg = cv2.inpaint(p, cv2.dilate(m, np.ones((7, 7), np.uint8)), 5, cv2.INPAINT_TELEA)        # wat er achter de boom zit
    d = cv2.dilate(m, np.ones((9, 9), np.uint8))
    maat = (max(2, round((x1 - x0) * k / w)), max(2, round((y1 - y0) * k / w)))
    g = lambda q: cv2.resize(q, maat, interpolation=cv2.INTER_LINEAR)
    return g(np.dstack([p, m])), g(leeg), g(d), x0 / w, y0 / h


def _wind(t, x, h, i):
    """Uitwijking van de top in beeldpunten: vlagen die van links komen, met daarin twee slingers die nooit samenvallen."""
    s = t - 1.1 * x
    vlaag = .55 + .45 * math.sin(2 * math.pi * .11 * s) * math.sin(2 * math.pi * .067 * s + 1)
    return .020 * h * vlaag * (.45 + .75 * math.sin(2 * math.pi * .375 * s) + .25 * math.sin(2 * math.pi * .793 * s + 2 * i)), vlaag


def bomen_zacht(fr, naam, t, plek):
    """Buigt de bomen samen met een smalle, zachte rand van de achtergrond eromheen."""
    H, W = fr.shape[:2]
    Y0, Y1 = (min(max(int(round(plek(0, y)[1])), 0), H) for y in (min(b['top'] for b in BOMEN_ZACHT[naam]) - .02, max(b['voet'] for b in BOMEN_ZACHT[naam])))
    if Y1 - Y0 < 8:
        return
    y, x = np.arange(Y0, Y1, dtype=np.float32)[:, None], np.arange(W, dtype=np.float32)[None]
    dx, gewicht = np.zeros((Y1 - Y0, W), np.float32), np.full((Y1 - Y0, W), 1e-6, np.float32)
    rand = .035 * plek.k
    for i, b in enumerate(BOMEN_ZACHT[naam]):
        (X, top), (_, voet) = plek(b['x'], b['top']), plek(b['x'], b['voet'])
        h = voet - top
        hoog = np.clip((voet - y) / h, 0, 1.08)
        half = b['b'] * plek.k * .5 * np.clip(1.08 - hoog, .06, 1)                       # zo breed is de boom op deze hoogte
        g = np.clip(1 - (abs(x - X) - half) / rand, 0, 1)
        g = g * g * (3 - 2 * g)
        dx += g * g * _wind(t, b['x'], h, i)[0] * hoog ** 1.8
        gewicht += g
    dx /= np.maximum(1, gewicht)
    fr[Y0:Y1] = cv2.remap(fr[Y0:Y1], x - dx, np.repeat(y - Y0, W, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def bomen(fr, naam, t, plek):
    """De bomen wiegen in de wind: de stam buigt als geheel (de top het meest, de voet niet), met windvlagen die van links naar rechts komen."""
    H, W = fr.shape[:2]
    for i, b in enumerate(BOMEN[naam]):
        laag, leeg, d, x, y = T.onthoud(('boom', naam, i, round(plek.k)), lambda: _boom(naam, i, plek.k))
        X, Y = plek(x, y)
        h, w = laag.shape[:2]
        gx, gy = math.floor(X), math.floor(Y)
        l0, r0, b0, o0 = max(0, -gx), min(w, W - gx), max(0, -gy), min(h, H - gy)                 # het deel dat in beeld is
        if r0 - l0 < 2 or o0 - b0 < 2:
            continue
        buig, vlaag = _wind(t, b['x0'], h, i)
        hoog = np.linspace(1, 0, h, dtype=np.float32)[:, None]
        tril = .0022 * h * vlaag * np.sin(2 * math.pi * 1.1 * t + 9 * hoog) * hoog              # de takken iets later dan de stam
        mx = np.repeat(np.arange(w, dtype=np.float32)[None], h, 0) - buig * hoog ** 1.8 - tril - (X - gx)
        my = np.repeat(np.arange(h, dtype=np.float32)[:, None], w, 1) - (Y - gy)
        q = cv2.remap(laag, mx.astype(np.float32), my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        hier, stuk = np.s_[gy + b0:gy + o0, gx + l0:gx + r0], np.s_[b0:o0, l0:r0]
        vlak = fr[hier].astype(np.float32)
        vlak += (leeg[stuk] - vlak) * (d[stuk][..., None].astype(np.float32) / 255)
        vlak += (q[stuk][..., :3] - vlak) * (q[stuk][..., 3:].astype(np.float32) / 255)
        fr[hier] = vlak.astype(np.uint8)


def decor(fr, naam, t, plek):
    """Rook en vuur op het decor. plek(x, y) rekent een punt van de tekening om naar het beeld; plek.k = beeldpunten per tekeningbreedte."""
    if naam in BOMEN_ZACHT:
        bomen_zacht(fr, naam, t, plek)
    if naam in BOMEN:
        bomen(fr, naam, t, plek)
    if naam in VUUR:
        v = VUUR[naam]
        (x0, y0), (x1, y1) = plek(v['x0'], v['boven']), plek(v['x1'], v['onder'])
        vuur(fr, x0, x1, y0, y1, t)
    for r in ROOK.get(naam, []):
        x, y = plek(r['x'], r['y'])
        m = .021 * r['maat'] * plek.k
        if r.get('pijp'):
            schoorsteen(fr, x, y, m)
        rook(fr, x, y - .3 * m, t + 40 * r['x'], m)
