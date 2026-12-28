"""De skipiste als echte ruimte: glooiende, geprepareerde sneeuw waar de camera doorheen kan rijden.

Zet "piste": {...} in een laag "groep"; de achtergrond van de scène wordt dan vanzelf deze piste. y loopt naar het dal toe,
x naar rechts; de hoogte van de sneeuw hoort bij y, dus een lid op de piste hoeft geen z of grond te krijgen.

"piste":
  helling     hoe steil (standaard .24 = 24 meter dalen per 100 meter)      golf      hoogte van de glooiingen (standaard 1)
  breedte     halve breedte van de geprepareerde baan in meters (3.6)        kronkel   hoe sterk de piste slingert (1)
  bos         0..1.5 hoe dicht het bos langs de rand staat (1)               lift      stoeltjeslift langs de piste (true)
  dingen      [[naam, y, kant of x], ...] losse dingen uit beelden/piste: bord_blauw, bord_rood, bord_zwart, kanon, hooihut
  bord        borden langs de rand: blauw (nummer 3), rood (7) of zwart (9); standaard geen        zaad      ander bos, andere glooiing
  vrij        zoveel meter voor de camera staan er geen bomen in de weg (standaard 1.2)
  spoor       oude sporen van andere skiërs (0..1, standaard .5)
  strook      [binnen, buiten] zoveel meter zonder bomen links en rechts van de lift (2.4, 2.4)
  stoel_weg   [[kant, nummer], ...] stoeltjes die de laag zelf in 3D zet (kant -1 gaat omhoog; plek y = nummer * 14 + kant * 2.2 * t)
  schans      [[y, hoog, lang], ...] een sneeuwschans dwars over de piste     plas      [[x, y, rx, ry, [t, x, y]], ...] smeltwater (kringen vanaf t)
"camera" bij een piste mag ook meerijden:
  {"volg": naam, "kant": "voor" of "achter", "afstand": 6, "hoog": 2.3, "hoogte": 5.4, "mee": .8, "kijk": 1.05, "rust": .5}
  afstand meters van de skiër, hoog = boven de sneeuw, hoogte = meters die in beeld passen, mee = hoeveel hij zijwaarts volgt,
  kijk = hoe hoog hij kijkt (1.05, van achteren 1.75), rust = hoe traag hij reageert (seconden); "stil_vanaf": tijd waarop de camera stopt. Alles behalve volg/kant mag een lijn zijn.
  tril = uit de hand gefilmd (0..1), schok = [[t, kracht], ...] een klap
"""
import json
import math
import os

import cv2
import numpy as np

import beweging as Bw

MAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beelden', 'piste')
FPS = 24
ZON = (-.95, -.30)                         # schaduw valt naar rechts en van de kijker af: meters per meter hoogte
WIT, SCHADUW = np.array((216, 226, 234), np.float32), np.array((206, 168, 140), np.float32)          # BGR
NEVEL = np.array((226, 212, 196), np.float32)
_C = {}


def eens(k, maak):
    if k not in _C:
        _C[k] = maak()
    return _C[k]


def lijn(v, t):
    return Bw.lijn(v['lijn'], t) if isinstance(v, dict) else v


def stap(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def tegel(n, korrels, zaad, rek=1):
    """Naadloos vlekkenpatroon, gemiddeld 0, ongeveer -1..1."""
    g, uit = np.random.default_rng(zaad), np.zeros((n, n), np.float32)
    for k, a in korrels:
        r = g.standard_normal((max(2, k), max(2, k * rek))).astype(np.float32)
        r = np.tile(r, (3, 3))
        r = cv2.resize(r, (3 * n, 3 * n), interpolation=cv2.INTER_CUBIC)[n:2 * n, n:2 * n]
        uit += a * r
    return uit / uit.std() * .5


def bult():
    """Zacht hoopje sneeuw, 3 meter breed: breekt de rechte rand van de piste."""
    h, w = 130, 480
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (xx / w - .5) * 2, 1 - yy / h
    vorm = np.clip(1 - np.abs(u) ** 2.2, 0, 1) ** 1.1 * (.80 + .10 * np.sin(u * 5 + 1) + .06 * np.sin(u * 11)) * .92
    a = np.clip((vorm - v) * h / 2.5, 0, 1) * np.clip((1 - np.abs(u)) * 9, 0, 1) * np.clip(v * 3.2, 0, 1)
    q = np.clip(.95 - .75 * np.clip(u + .15, 0, 1) - .30 * np.clip(vorm - v, 0, 1) * (u > -.3), 0, 1)[..., None]
    kl = SCHADUW * 1.03 + (WIT * 1.03 - SCHADUW * 1.03) * q
    return np.dstack([kl * a[..., None], a * 255]).astype(np.float32), dict(voet=[w / 2, h * .97], schaal=w / 3.)


def ding(naam):
    """Plaatje (voorvermenigvuldigd), met verkleiningen, voetpunt en beeldpunten per meter."""
    def maak():
        if naam == 'bult':
            im, info = bult()
        else:
            im = cv2.imread(os.path.join(MAP, naam + '.png'), cv2.IMREAD_UNCHANGED).astype(np.float32)
            im[..., :3] *= im[..., 3:] / 255
            info = json.load(open(os.path.join(MAP, naam + '.json')))
        P = [im]
        while min(P[-1].shape[:2]) > 24:
            P.append(cv2.resize(P[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
        return P, info['voet'], info['schaal']
    return eens(('ding', naam), maak)


class Beeldvlak:
    """Van meters naar beeldpunten, met de zoom van het shot erin."""

    def __init__(self, c, W, H, shot=(1., .5, .5)):
        oog, doel = np.array([c['oog'][0], -c['oog'][1], c['oog'][2]], float), np.array([c['doel'][0], -c['doel'][1], c['doel'][2]], float)
        z = doel - oog
        d = np.linalg.norm(z)
        z /= d
        x = np.cross(z, (0, 0, 1.))
        x /= np.linalg.norm(x)
        self.B, self.oog, self.W, self.H = np.stack([x, np.cross(z, x), z]), oog, W, H
        zs, cx, cy = shot
        self.f = H * d / c['hoogte'] * zs
        self.mx, self.my = W * (.5 + (.5 - cx) * zs), H * (.5 + (.5 - cy) * zs)

    def punt(self, x, y, z):
        """x, y (naar het dal), z in meters, ook rijen; geeft kolom, rij en diepte."""
        v = np.stack([np.asarray(x, float) - self.oog[0], -np.asarray(y, float) - self.oog[1], np.asarray(z, float) - self.oog[2]])
        c = np.tensordot(self.B, v, 1)
        d = np.maximum(c[2], 1e-3)
        return c[0] / d * self.f + self.mx, c[1] / d * self.f + self.my, c[2]


class Piste:
    def __init__(self, s):
        self.s = s
        g = np.random.default_rng(s.get('zaad', 1))
        self.helling, self.golf, self.hb = s.get('helling', .24), s.get('golf', 1.), s.get('breedte', 3.6)
        self.F = [(a * self.golf, 2 * math.pi / L, g.uniform(0, 6.28)) for a, L in ((.42, 43.), (.17, 23.), (.05, 11.))]
        self.Kr = [(a * s.get('kronkel', 1.), 2 * math.pi / L, g.uniform(0, 6.28)) for a, L in ((1.7, 74.), (.8, 39.))]

    def hoogte(self, y):
        h = -self.helling * y + sum(a * np.sin(w * y + p) for a, w, p in self.F)
        for q in self.s.get('schans', ()):
            h = h + self._schans(y, *q)
        return h

    @staticmethod
    def _schans(y, y0, hoog, lang):
        """Schans dwars over de piste: loopt `lang` meter op tot `hoog` bij y0 en valt daarna steil af."""
        u = np.clip((np.asarray(y, float) - (y0 - lang)) / lang, 0, 1)
        v = np.clip((np.asarray(y, float) - y0) / .9, 0, 1)
        r = hoog * np.where(np.asarray(y) <= y0, u * u * (1.6 - .6 * u), 1 - v * v * (3 - 2 * v))
        return r if np.ndim(y) else float(r)

    def schuin(self, y):
        """Hoeveel de sneeuw daalt per meter naar het dal (negatief = omlaag)."""
        s = -self.helling + sum(a * w * np.cos(w * y + p) for a, w, p in self.F)
        for q in self.s.get('schans', ()):
            s = s + (self._schans(y + .02, *q) - self._schans(y - .02, *q)) / .04
        return s

    def midden(self, y):
        return sum(a * np.sin(w * y + p) for a, w, p in self.Kr)

    # ---- camera
    def camera(self, c, G, t):
        """Maakt van een meerijdende camera een vaste stand op tijd t."""
        if 'volg' not in c:
            return self._tril(c, t, {k: ([lijn(q, t) for q in v] if isinstance(v, list) else lijn(v, t)) for k, v in c.items() if k not in ('tril', 'schok')})
        t0, t = t, min(t, c.get('stil_vanaf', 1e9))
        rust = c.get('rust', .5)
        naam = c['volg']
        Q, w = np.zeros(2), 0.
        for k in range(-8, 9):                                                # vooruit en achteruit gemiddeld: rustig, zonder achterlopen
            g = math.exp(-(k / 4.) ** 2)
            i = int(round((t + k / 8 * rust * 1.6) * FPS))
            M = G.plek(naam, i)
            Q += g * np.array([M[0, 3], -M[1, 3]])
            w += g
        x, y = Q / w
        kant = 1 if c.get('kant', 'voor') == 'voor' else -1
        l = lambda k, s: lijn(c.get(k, s), t)
        mid = self.midden(y)
        cx = mid + (x - mid) * l('mee', .8) + l('opzij', 0.)
        oy = y + kant * l('afstand', 6.)
        kijk = l('kijk', 1.05 if kant > 0 else 1.75)
        zg = sum(self.hoogte(oy + q) for q in (-2., -1., 0, 1., 2.)) / 5     # de camera hobbelt niet met elk bultje mee
        zs = sum(self.hoogte(y + q) for q in (-1.5, 0, 1.5)) / 3
        return self._tril(c, t0, dict(oog=[cx, oy, max(zg + l('hoog', 2.3), self.hoogte(oy) + .5)], doel=[cx, y, zs + kijk], hoogte=l('hoogte', 5.4)))

    @staticmethod
    def _tril(c, t, uit):
        """Uit de hand gefilmd: het doel zwaait een beetje, bij een schok (\"schok\": [[t, kracht], ...]) meer."""
        k = c.get('tril', 0.) + sum(s * math.exp(-(t - q) * 4.) for q, s in c.get('schok', ()) if t >= q)
        if k:
            uit['doel'] = [a + k * sum(b * math.sin(2 * math.pi * f * t + p) for b, f, p in S) for a, S in zip(uit['doel'], (((.050, .43, 0), (.030, 1.1, 2), (.016, 3.3, 1)), (), ((.035, .57, 1), (.028, 1.4, 0), (.018, 4.1, 3))))]
        return uit

    # ---- achtergrond
    def lucht(self, V):
        W, H = V.W, V.H

        def maak():
            h, w = 1500, 1400
            y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
            boven, midden, onder = (np.array(k, np.float32) for k in ((168, 118, 62), (214, 182, 128), (214, 228, 244)))
            im = boven + (midden - boven) * stap(y, 0, .62) + (onder - midden) * stap(y, .50, 1.)
            im = np.repeat(im, w, 1)
            wolk = cv2.resize(tegel(512, ((3, 1.), (7, .55), (15, .28), (31, .12)), 21, 1), (w, h), interpolation=cv2.INTER_CUBIC)
            wolk = cv2.resize(wolk[: h // 3], (w, h), interpolation=cv2.INTER_CUBIC)
            a = stap(wolk, .30, .95)[..., None] * stap(y, .12, .45) * .72                    # langgerekte sluierwolken met een lichte bovenrand
            rand = np.clip(wolk - np.roll(wolk, -26, 0), -1, 1)[..., None]
            im = im * (1 - a) + (np.array((236, 240, 250), np.float32) + rand * np.array((-10, 6, 18), np.float32)) * a
            g = np.random.default_rng(5)
            streek = cv2.resize(g.standard_normal((h // 5, w // 40)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
            return np.clip(im * (1 + .012 * streek[..., None]), 0, 255).astype(np.uint8)
        L = eens('lucht', maak)
        # onderkant van de lucht op de horizon
        vlak = V.my - V.f * V.B[2][2] / max(.2, math.hypot(V.B[2][0], V.B[2][1]))
        s = max(W * 1.12 / L.shape[1], (vlak + .22 * H) / L.shape[0], .35)
        M = np.array([[s, 0, W / 2 - L.shape[1] * s / 2 - 1.2 * (V.oog[0] % 20)], [0, s, vlak + .10 * H - L.shape[0] * s]], np.float32)
        return cv2.warpAffine(L, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def bergen(self, fr, V):
        def maak():
            im = cv2.imread(os.path.join(MAP, 'bergen.png'), cv2.IMREAD_UNCHANGED).astype(np.float32)
            h = im.shape[0]
            n = (.16 + .50 * stap(np.linspace(0, 1, h, dtype=np.float32), .45, 1.))[:, None, None]      # onderin hangt nevel in het dal
            im[..., :3] = im[..., :3] * (1 - n) + np.array((238, 222, 204), np.float32) * n
            im[..., :3] *= im[..., 3:] / 255
            return im.astype(np.uint8)
        P = eens('bergen', maak)
        op = V.B[2][1] > 0                                                      # kijkt hij naar boven (de berg op) of het dal in?
        voet = math.atan(self.helling) * .92 if op else -math.atan(self.helling) * .95
        D = 420.
        breed = 350. if op else 330.
        s = breed / P.shape[1] / D * V.f
        k, r, _ = V.punt(V.oog[0] * .985 + self.s.get('berg_x', 0.), -(V.oog[1] + (D if op else -D)), V.oog[2] + D * math.tan(voet))
        M = np.array([[s, 0, k - P.shape[1] * s * (.505 if op else .43)], [0, s, r - P.shape[0] * s]], np.float32)
        B = cv2.warpAffine(P, M, (V.W, V.H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR).astype(np.float32)
        onder = int(np.clip(r - 2, 0, V.H))
        fr[:] = np.clip(B[..., :3] + fr * (1 - B[..., 3:] / 255), 0, 255).astype(np.uint8)
        if onder < V.H:
            fr[onder:] = np.array((238, 226, 212), np.uint8)

    def rijen(self, V):
        """Per beeldrij: welke y er te zien is (nan = lucht), en de diepte. Een kuil achter een bult blijft verborgen."""
        ri = 1 if V.B[2][1] < 0 else -1                                          # +1: hij kijkt het dal in
        oy = -V.oog[1]
        d = np.concatenate([np.linspace(.4, 12, 900), np.geomspace(12, 190, 1700)[1:]])
        y = oy + ri * d
        _, r, z = V.punt(np.full_like(y, V.oog[0]), y, self.hoogte(y))
        r = np.where(z > .15, r, 1e9)
        laagst = np.minimum.accumulate(r)
        ziet = np.concatenate([[True], r[1:] < laagst[:-1] - 1e-6])
        yy, rr, zz = y[ziet][::-1], r[ziet][::-1], z[ziet][::-1]
        R = np.arange(V.H, dtype=np.float32)
        Y, Z = np.interp(R, rr, yy, left=np.nan), np.interp(R, rr, zz, left=np.nan)
        self._kam = d, laagst
        return Y, Z

    def sneeuw(self, fr, V, sporen, t):
        Y, Z = self.rijen(V)
        r0 = int(np.argmax(~np.isnan(Y))) if (~np.isnan(Y)).any() else V.H
        self.r0, self.Z = r0, np.where(np.isnan(Z), 1e6, Z)
        if r0 >= V.H:
            return
        Y, Z = Y[r0:].astype(np.float32), Z[r0:].astype(np.float32)
        n, W = len(Y), V.W
        teken = 1. if V.B[0][0] > 0 else -1.
        X = (V.oog[0] + teken * (np.arange(W, dtype=np.float32) - V.mx)[None] * (Z / V.f)[:, None]).astype(np.float32)
        YY = np.repeat(Y[:, None], W, 1)
        U = X - self.midden(Y)[:, None].astype(np.float32)
        ppm = (V.f / Z)[:, None]                                                  # beeldpunten per meter
        T1 = eens('t1', lambda: tegel(1024, ((4, 1.), (9, .7), (21, .4)), 3))
        T2 = eens('t2', lambda: tegel(1024, ((14, 1.), (40, .6), (110, .35)), 4, 1))
        T3 = eens('t3', lambda: tegel(1024, ((60, .6), (190, 1.)), 6))
        k = lambda T, m, sx=1.: cv2.remap(T, X * (1024 / m) * sx % 1024, YY * (1024 / m) % 1024, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        groot, fijn = k(T1, 34.), k(T2, 9.)
        korrel = k(T3, 2.6) * np.clip((ppm - 60) / 160, 0, 1)
        rand = np.abs(U) - (self.hb + .22 * fijn + .15 * groot)
        baan = stap(-rand, -.12, .22)
        # licht: glooiingen die van de zon af liggen worden blauw
        s = (self.schuin(Y) + self.helling)[:, None].astype(np.float32)
        ri = 1 if V.B[2][1] < 0 else -1
        zon = -ri * 1.7 * s
        zon = np.where(zon > 0, .09 * np.tanh(zon / .09), zon)                    # ook in de volle zon blijven de ribbels zichtbaar
        L = .74 + zon + .075 * groot + .05 * fijn * (1.6 - baan) + .035 * korrel
        # ribbels van de pistenbully: smalle geulen, met om de 3,3 m een naad
        golf = U + .010 * fijn
        for steek, sterk in ((.105, .20), (.42, .09)):
            zicht = np.clip((ppm * steek - 3.2) / 9, 0, 1)
            c = .5 + .5 * np.cos(golf * (2 * math.pi / steek))
            L -= baan * sterk * zicht * (c ** 3 - .22) * (.75 + .5 * groot)
        naad = np.abs((U + 1.65) % 3.3 - 1.65)
        L += baan * (.10 * np.exp(-((naad - .10) / .06) ** 2) - .16 * np.exp(-((naad + .02) / .07) ** 2)) * np.clip(ppm / 60, .25, 1)
        # opgewaaide rand en losse sneeuw ernaast
        wal = np.exp(-((rand - .10) / .13) ** 2)
        L += .10 * wal * (U < 0) - .30 * np.exp(-((rand - .30) / .20) ** 2) * np.clip(ppm / 40, .3, 1)
        L += (1 - baan) * .055
        S = self.schaduwen(V, r0, n)
        L = L - .62 * S
        if sporen is not None:
            donker, licht = self.trek_sporen(V, r0, n, sporen, t)
            L = L - .50 * donker + .26 * licht
        L = np.clip(L, 0, 1.12)[..., None]
        u = np.clip((L - .20) / .74, 0, 1.06)
        kl = SCHADUW + (WIT - SCHADUW) * u
        kl += (L - .74) * np.array((-60, -8, 14), np.float32)                      # warmer in de zon, koeler in de schaduw
        nevel = (.62 * (1 - np.exp(-np.maximum(0, Z - 14) / 62)))[:, None, None].astype(np.float32)
        kl = kl * (1 - nevel) + NEVEL * nevel
        for x_, y_, rx, ry, *wanneer in self.s.get('plas', ()):                              # smeltwater: turquoise met een donkere rand en rimpels
            a = 1 - np.sqrt(((X - x_) / rx) ** 2 + ((YY - y_) / ry) ** 2) + .10 * groot + .05 * fijn
            m = stap(a, .0, .05)[..., None]
            rimpel = np.sin(YY * 7. + 1.6 * np.sin(X * 1.3 + t * 1.1) + t * 2.2) * .5 + np.sin(YY * 15. - X * 2.1 - t * 3.) * .3
            for tr, xr, yr in wanneer:                                             # kringen rond wie erin staat, vanaf tijd tr
                rd = np.sqrt((X - xr) ** 2 + (YY - yr) ** 2)
                rimpel = rimpel + 1.5 * np.sin(rd * 15. - t * 7.) * np.exp(-np.abs(rd - .75) / .5) * min(1, max(0, t - tr) * 1.5)
            w = np.array((196, 168, 74), np.float32) + (np.array((232, 220, 150), np.float32) - np.array((196, 168, 74), np.float32)) * np.clip(.45 + .32 * rimpel + .5 * stap(-a, -.35, .0), 0, 1)[..., None]
            zoom = np.exp(-((a - .02) / .035) ** 2)[..., None] * .55
            kl = kl * (1 - m) + w * m
            kl = kl * (1 - zoom) + np.array((150, 112, 60), np.float32) * zoom
        for y0, hoog, lang in self.s.get('schans', ()):                            # voorkant van de schans: gestapelde sneeuwblokken met een rode rand
            h = self._schans(Y, y0, hoog, lang)[:, None]
            m = (stap(YY, y0 - .02, y0 + .02) * stap(-YY, -y0 - .88, -y0 - .80))[..., None]
            r = np.floor(h / .27)
            u, v = np.abs(((X + .33 * (r % 2) + .05 * groot) / .66) % 1 - .5), np.abs((h / .27) % 1 - .5)
            voeg = np.maximum(stap(u, .455, .49), stap(np.broadcast_to(v, u.shape), .40, .48))
            blok = np.sin(np.floor((X + .33 * (r % 2)) / .66) * 12.9 + r * 78.2)
            w = np.array((246, 226, 204), np.float32) + (7 * blok + 9 * groot + 5 * fijn)[..., None] - voeg[..., None] * np.array((34, 44, 60), np.float32)
            rood = np.broadcast_to(stap(h, hoog - .20, hoog - .17), u.shape)[..., None]
            strook = np.where((np.floor(X / .5) % 2 == 0)[..., None], np.array((62, 58, 208), np.float32), np.array((238, 246, 250), np.float32))
            kl = kl * (1 - m) + (w * (1 - rood) + strook * rood) * m
        q = self.kam_lijn(V, Y)                                                   # zachte inktlijn waar een bult de rest afdekt
        kl *= (1 - .26 * q[:, None, None])
        g = np.zeros((n, 1, 1), np.float32) + 1
        g[:2] = .5
        fr[r0:] = np.clip(fr[r0:] * (1 - g) + kl * g, 0, 255).astype(np.uint8)

    def kam_lijn(self, V, Y):
        sprong = np.abs(np.diff(Y, prepend=Y[:1])) - np.abs(np.diff(Y, append=Y[-1:])) * 3 - .8
        return np.minimum(1, cv2.GaussianBlur((sprong > 0).astype(np.float32)[:, None], (1, 5), 1.)[:, 0] * 1.8)

    # ---- bos en andere dingen
    def dingen(self, V, ver=120.):
        """Alles wat langs de piste staat, van ver naar dichtbij: (diepte, naam, x, y, z, hoogte in m of None, gespiegeld)."""
        ri = 1 if V.B[2][1] < 0 else -1
        oy, uit, zaad = -V.oog[1], [], self.s.get('zaad', 1)
        a, b = sorted((oy + ri * self.s.get('vrij', 1.2), oy + ri * ver))
        cel, dicht = 1.35, self.s.get('bos', 1.)
        for j in range(int(a // cel), int(b // cel) + 1):
            g = np.random.default_rng((zaad * 7919 + j * 31 + 100000) % (2 ** 32))
            for kant in (-1, 1):
                for rij_, kans in ((0, .62), (1, .85), (2, .9)):
                    q = g.random(7)
                    if q[0] > kans * dicht:
                        continue
                    y = (j + q[1]) * cel
                    x = self.midden(y) + kant * (self.hb + 1.25 + 2.3 * rij_ + 2.0 * q[2] ** 1.5)
                    if kant == self.s.get('liftkant', 1) and self.s.get('lift', True) and -self.s.get('strook', (2.4, 2.4))[0] < abs(x - self.midden(y)) - self.hb - 4.4 < self.s.get('strook', (2.4, 2.4))[1]:
                        continue                                                      # strook vrij onder de lift
                    if any(abs(y - w[1]) < 5 and kant == (1 if w[2] in ('rechts', 1) else -1) and w[0] == 'hooihut' for w in self.s.get('dingen', [])):
                        continue
                    uit.append(('bult', x + .5 * (q[6] - .5), y + .35, 0., 5. + 5 * q[5], q[4] > .5))
                    uit.append((f'spar{int(q[3] * 6)}', x, y, 0., (3.6 if q[4] < .22 else 6.2) + 3.6 * q[5], q[6] > .5))
        for j in range(int(a // 7), int(b // 7) + 1):                                     # pistepalen, om de 7 meter
            for kant in (-1, 1):
                y = j * 7. + (1.6 if kant > 0 else 0)
                uit.append(('paal_links' if kant < 0 else 'paal_rechts', self.midden(y) + kant * (self.hb + .30), y, 0., None, False))
        for j in range(int(a // 35), int(b // 35) + 1) if self.s.get('bord') else ():
            y = j * 35. + 9
            uit.append(('bord_' + self.s['bord'], self.midden(y) - (self.hb + .75), y, 0., None, False))
        for w in self.s.get('dingen', []):
            y = w[1]
            x = self.midden(y) + (-1 if w[2] == 'links' else 1) * (self.hb + dict(hooihut=4.6, kanon=1.5).get(w[0], .9)) if isinstance(w[2], str) else w[2]
            if a <= y <= b:
                uit.append((w[0], x, y, 0., None, w[2] == 'rechts' and w[0] == 'kanon'))
        if self.s.get('lift', True):
            for j in range(int(a // 27), int(b // 27) + 1):
                uit.append(('mast', self.liftx(j * 27.), j * 27., 0., None, False))
        return uit

    def liftx(self, y):
        k = self.s.get('liftkant', 1)
        return k * (self.hb + 4.4) + self.midden(y) * .0 + self.midden(np.round(y / 27.) * 27.) * 1.

    def kabel(self, y, s):
        """Plek van de liftkabel boven y, kant s (-1 of 1)."""
        j = math.floor(y / 27.)
        u = y / 27. - j
        p, q = ((self.liftx(k * 27.), self.hoogte(k * 27.) + 8.5) for k in (j, j + 1))
        return p[0] + (q[0] - p[0]) * u + s * 1.7, p[1] + (q[1] - p[1]) * u - 1.5 * 4 * u * (1 - u) * .5

    def schaduwen(self, V, r0, n):
        """Schaduw van het bos en de palen op de sneeuw (0..1)."""
        q = 2
        M = np.zeros((n // q + 1, V.W // q + 1), np.uint8)
        for naam, x, y, z, h, _ in self.dingen(V, 75.):
            if naam.startswith('spar'):
                b = h * .20
                P = [(x - b * .5, y, 0), (x + b * .3, y + b * .5, 0)] + [(x - ZON[0] * h * u + s * b * (1.05 - u) * (.8 + .2 * ((i % 2) * 2 - 1)), y + ZON[1] * h * u + s * b * .75 * (1.05 - u), 0)
                                                               for s, us in ((1, np.linspace(.12, 1, 8)), (-1, np.linspace(1, .12, 8))) for i, u in enumerate(us)]
            elif naam in ('kanon', 'hooihut') or naam.startswith(('paal', 'bord', 'mast')):
                h, b = dict(kanon=(2.2, .5), hooihut=(3.6, 2.2), mast=(8.5, .2)).get(naam, (1.8, .05))
                P = [(x - b, y, 0), (x + b, y, 0), (x + b - ZON[0] * h, y + ZON[1] * h, 0), (x - b - ZON[0] * h, y + ZON[1] * h, 0)]
            else:
                continue
            P = np.array(P, float)
            k, r, d = V.punt(P[:, 0], P[:, 1], self.hoogte(P[:, 1]))
            if d.min() < .4 or k.max() < 0 or k.min() > V.W or not np.isfinite(r).all():
                continue
            if self.achter_kam(V, y, r.max()):
                continue
            cv2.fillPoly(M, [np.round(np.stack([k, r - r0], 1) / q * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        M = cv2.GaussianBlur(M, (0, 0), 2.2)
        return cv2.resize(M, (V.W + q, n + q))[:n, :V.W].astype(np.float32) / 255 * .80

    def achter_kam(self, V, y, rij):
        d, laagst = self._kam
        i = min(len(d) - 1, int(np.searchsorted(d, abs(y + V.oog[1]))))
        return rij > laagst[i] + 14 * V.f / 3000

    def zet_dingen(self, fr, V, t, ver, dichtbij):
        """Zet alles met een diepte tussen dichtbij en ver neer, het verste eerst."""
        L = []
        for naam, x, y, z, h, om in self.dingen(V):
            k, r, d = V.punt(x, y, self.hoogte(y) + z)
            L.append((float(d), naam, float(k), float(r), h, om, y))
        if self.s.get('lift', True):
            self.zet_kabels(fr, V, t, ver, dichtbij, L)
        for d, naam, k, r, h, om, y in sorted(L, key=lambda q: -q[0]):
            if not dichtbij <= d < ver or d < 3.:
                continue
            P, voet, schaal = ding(naam)
            f = V.f / d / schaal * ((h / 8.) if h else 1.)
            b, hh = P[0].shape[1] * f, P[0].shape[0] * f
            if k + b < 0 or k - b > V.W or hh < 3:
                continue
            i = 0
            while i + 1 < len(P) and f * 2 ** (i + 1) <= .75:
                i += 1
            im = P[i]
            fs = f * P[0].shape[0] / im.shape[0]
            x0, y0 = k - (P[0].shape[1] - voet[0] if om else voet[0]) * f, r - voet[1] * f
            kam = None
            if naam != 'stoeltje':
                dd, laagst = self._kam
                kam = laagst[min(len(dd) - 1, int(np.searchsorted(dd, abs(y + V.oog[1]) - .05)))] + 1.5
            a, bb, c, e = int(max(0, math.floor(x0))), int(max(0, math.floor(y0))), int(min(V.W, x0 + b + 1)), int(min(V.H, y0 + hh + 1, *([kam] if kam is not None else [])))
            if c <= a or e <= bb:
                continue
            M = np.array([[-fs if om else fs, 0, (x0 + b if om else x0) - a], [0, fs, y0 - bb]], np.float32)
            q = cv2.warpAffine(im, M, (c - a, e - bb), flags=cv2.INTER_LINEAR)
            al = q[..., 3:] / 255
            nevel = .66 * (1 - math.exp(-max(0, d - 12) / 58))
            kl = q[..., :3] * (1 - nevel) + NEVEL * .97 * nevel * al
            if naam.startswith(('spar', 'mast', 'hooi')) and kam is not None:             # de voet zakt zacht in de sneeuw
                laag = np.clip((r - .02 * V.f / d - np.arange(bb, e, dtype=np.float32)) / (.10 * V.f / d + 1), 0, 1)[:, None, None]
                al, kl = al * laag, kl * laag
            s = fr[bb:e, a:c]
            s[:] = np.clip(kl + s * (1 - al), 0, 255).astype(np.uint8)

    def zet_kabels(self, fr, V, t, ver, dichtbij, L):
        ri = 1 if V.B[2][1] < 0 else -1
        oy = -V.oog[1]
        for s in (-1, 1):
            ys = oy + ri * np.geomspace(2.5, 118, 60)
            Q = [self.kabel(y, s) for y in ys]
            k, r, d = V.punt([q[0] for q in Q], ys, [q[1] + .15 for q in Q])
            m = (d > max(1., dichtbij)) & (d < ver)
            P = np.stack([k, r], 1)[m]
            if len(P) > 1 and np.abs(P).max() < 3e4:
                cv2.polylines(fr, [np.round(P * 8).astype(np.int32)], False, (120, 104, 92), max(1, int(round(.0015 * V.H))), cv2.LINE_AA, 3)
            loop = 2.2 * t * s                                                            # stoeltjes: de ene kant omhoog, de andere omlaag
            a, b = sorted((oy + ri * 2.5, oy + ri * 100))
            for j in range(int((a - loop) // 14.) + 1, int((b - loop) // 14.) + 1):
                if [s, j] in self.s.get('stoel_weg', ()):                              # deze stoel is een echt 3D-ding in de groep
                    continue
                y = j * 14. + loop
                x, z = self.kabel(y, s)
                k, r, d = V.punt(x, y, z + .15)
                L.append((float(d), 'stoeltje', float(k), float(r), None, False, y))

    # ---- sporen
    def oude_sporen(self):
        """Sporen van wie hier eerder skiede."""
        def maak():
            g, uit = np.random.default_rng(self.s.get('zaad', 1) + 50), []
            for i in range(int(round(9 * self.s.get('spoor', .5)))):
                y = np.arange(-170, 330, .30)
                a, w, p = g.uniform(.7, 2.1), 2 * math.pi / g.uniform(13, 24), g.uniform(0, 6.28)
                x0 = g.uniform(-1, 1) * (self.hb - 1.1)
                x = x0 * .55 + a * np.sin(w * y + p) + .3 * np.sin(y * .05 + i)
                x = np.clip(x, -self.hb + .25, self.hb - .25) + self.midden(y)
                r = np.arctan(np.gradient(x, y))
                diep = .30 + .25 * np.abs(np.sin(w * y + p))
                for sg in (-1, 1):
                    uit.append((x + sg * .13 * np.cos(r), y - sg * .13 * np.sin(r), diep, .035 + .05 * np.abs(np.sin(w * y + p)), r))
            return uit
        return eens(('oud', self.s.get('zaad', 1), self.hb, self.s.get('spoor', .5), self.s.get('kronkel', 1.)), maak)

    def trek_sporen(self, V, r0, n, sporen, t):
        donker, licht = np.zeros((n, V.W), np.float32), np.zeros((n, V.W), np.float32)
        for groep_, sterk in ((self.oude_sporen(), .55), (sporen, 1.)):
            D, Li = np.zeros((n, V.W), np.uint8), np.zeros((n, V.W), np.uint8)
            for x, y, diep, br, r in groep_:
                k, rij, d = V.punt(x, y, self.hoogte(y))
                m = (d > .5) & (d < 60)
                for schuif, doel, bb in ((0., D, br), (.5, Li, np.minimum(br, .05) * .8)):          # geul, en aan de lichtkant een opgeworpen randje
                    dx = br * .5 * np.cos(r)
                    dy = -br * .5 * np.sin(r)
                    sx = schuif * (br + .035)
                    h = self.hoogte(y)
                    kx = (k + (sx - bb * .5) * V.f / np.maximum(d, .3) * (1 if V.B[0][0] > 0 else -1)) if schuif else V.punt(x - dx, y - dy, h)[0]
                    ky = (k + (sx + bb * .5) * V.f / np.maximum(d, .3) * (1 if V.B[0][0] > 0 else -1)) if schuif else V.punt(x + dx, y + dy, h)[0]
                    ra = rij if schuif else V.punt(x - dx, y - dy, h)[1]
                    rb = rij if schuif else V.punt(x + dx, y + dy, h)[1]
                    for i in np.nonzero(m[:-1] & m[1:])[0]:
                        if self.achter_kam(V, y[i], rij[i]) or max(kx[i], ky[i]) < -50 or min(kx[i], ky[i]) > V.W + 50 or rij[i] < r0 - 20 or rij[i] > V.H + 400:
                            continue
                        P = np.array([(kx[i], ra[i]), (ky[i], rb[i]), (ky[i + 1], rb[i + 1]), (kx[i + 1], ra[i + 1])]) - (0, r0)
                        cv2.fillPoly(doel, [np.round(P * 16).astype(np.int32)], int(255 * min(1, diep[i])), cv2.LINE_AA, 4)
            donker = np.maximum(donker, cv2.GaussianBlur(D, (0, 0), 1.1).astype(np.float32) / 255 * sterk)
            licht = np.maximum(licht, cv2.GaussianBlur(Li, (0, 0), 1.0).astype(np.float32) / 255 * sterk)
        return donker, licht

    # ---- opspattende sneeuw
    def lijf_vrij(self, diep):
        """Hoeveel wolk er voor een figuur mag hangen: 1 bij de ski's, bijna niets voor romp, armen en gezicht."""
        vrij = np.ones(diep.shape, np.float32)
        n, lab, st, _ = cv2.connectedComponentsWithStats((diep < 1e5).astype(np.uint8), connectivity=8)
        for i in range(1, n):
            x, y, b, h, opp = st[i]
            if opp < 200:
                continue
            hoog = 1 - (np.arange(y, y + h, dtype=np.float32) - y) / h                # 0 = onderkant, 1 = kruin
            deel = np.repeat((1 - .92 * stap(hoog, .16, .40))[:, None], b, 1)
            sl = (slice(y, y + h), slice(x, x + b))
            vrij[sl] = np.where(lab[sl] == i, deel, vrij[sl])
        return cv2.GaussianBlur(vrij, (0, 0), 3.)

    def stuif(self, fr, V, D, diep, zaad=0, over=False, water=False):
        """D = [(x, y, z, straal, dekking, soort)] in de assen van het model; diep = diepte van de figuren per beeldpunt (halve maat)."""
        if not len(D):
            return
        k, r, d = V.punt(D[:, 0], -D[:, 1], D[:, 2])
        ok = d > .6
        k, r, d, D = k[ok], r[ok], d[ok], D[ok]
        h, w = V.H // 2, V.W // 2
        A = np.zeros((h, w), np.float32)
        for i in np.nonzero(D[:, 5] == 0)[0]:
            R = D[i, 3] * V.f / d[i] / 2
            x, y = k[i] / 2, r[i] / 2
            m = 1.9 * R
            a, b, c, e = int(max(0, x - m)), int(max(0, y - m)), int(min(w, x + m + 1)), int(min(h, y + m + 1))
            if c <= a or e <= b or R < .5:
                continue
            q = ((np.arange(a, c) - x) / R) ** 2 + (((np.arange(b, e) - y) / R) ** 2)[:, None]
            v = D[i, 4] * np.exp(-1.5 * q) * .85
            if diep is not None:
                v = v * np.clip((diep[b:e, a:c] + .15 - d[i]) / .5, 0, 1)      # achter de skier is niets te zien, vlak voor hem maar een beetje
            A[b:e, a:c] += v
        if A.max() > .02:
            A = cv2.GaussianBlur(A, (0, 0), 1.6)
            # wolk met een geschilderde rand: vorm uit de dichtheid, licht van linksboven, blauw aan de onderkant
            rafel = eens(('rafel', h, w), lambda: cv2.resize(tegel(512, ((16, 1.), (44, .6)), 9), (w, h), interpolation=cv2.INTER_CUBIC))
            B = A * (1 + .62 * rafel)
            vorm = .66 * stap(B, .18, .62) + .26 * stap(B, .02, .5) + .08 * stap(B, .7, 1.9)
            s = max(3, int(.011 * h))
            schuin = cv2.GaussianBlur(A, (0, 0), s * .7)
            lt = np.clip((schuin - np.roll(np.roll(schuin, s, 0), s, 1)) / (.12 + schuin), -1, 1)
            u = np.clip(.64 + 1.25 * lt - .10 * stap(A, 1.2, 3.2), 0, 1)[..., None]
            kl = np.array((226, 190, 160), np.float32) * (1 - u) + np.array((250, 253, 255), np.float32) * u
            if water:                                                                    # opspattend smeltwater: turquoise
                kl = np.array((190, 158, 70), np.float32) * (1 - u) + np.array((250, 240, 196), np.float32) * u
            zoom = np.exp(-((B - .30) / .10) ** 2)[..., None] * .70                     # dunne blauwe schilderrand om de wolk
            kl = kl * (1 - zoom) + np.array((172, 134, 62) if water else (214, 170, 134), np.float32) * zoom
            if diep is not None and not over:
                vorm = vorm * self.lijf_vrij(diep)
            al = cv2.resize(vorm, (V.W, V.H))[..., None] * .96
            kl = cv2.resize(kl, (V.W, V.H))
            fr[:] = np.clip(fr * (1 - al) + kl * al, 0, 255).astype(np.uint8)
        for i in np.nonzero(D[:, 5] == 1)[0]:
            R = D[i, 3] * V.f / d[i]
            x, y = k[i], r[i]
            if not (0 <= x < V.W and 0 <= y < V.H) or R < .4 or (diep is not None and d[i] > diep[min(h - 1, int(y / 2)), min(w - 1, int(x / 2))] + .1):
                continue
            p, q = (int(round(x * 16)), int(round(y * 16))), int(round(R * 16))
            if R > 2.5:
                cv2.circle(fr, (p[0] + int(R * 4), p[1] + int(R * 5)), q, (176, 140, 66) if water else (222, 190, 168), -1, cv2.LINE_AA, 4)
            cv2.circle(fr, p, q, (244, 226, 160) if water else (252, 254, 255), -1, cv2.LINE_AA, 4)
