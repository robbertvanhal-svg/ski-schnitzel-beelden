"""Echt skiën voor een lid van een laag "groep": het lid krijgt "skien": {...} in plaats van een houding, x, y en z.

De baan wordt 96 keer per seconde nagerekend, zoals een skiër echt beweegt:
  - bochten zijn bogen: het lijf leunt naar binnen, hoe harder en krapper hoe verder, en de ski's kantelen mee op hun kant;
  - de heup schuift naar binnen: het buitenbeen wordt lang, het binnenbeen buigt, en de benen zwaaien onder een rustig lijf door;
  - tussen twee bochten staat hij lang boven zijn ski's, daarna zakt hij; het diepst is hij als de bocht voor twee derde om is;
  - de romp en het hoofd blijven rechtop en naar het dal kijken; handen breed en voor het lijf, de binnenste stok prikt bij elke nieuwe bocht;
  - hoofd, romp, armen en veer hangen aan veren en komen dus iets later.
De ski's laten sporen achter en in elke bocht spuit er een wolk sneeuw weg (tekent piste.py).

"skien":
  van        [x, y]: x = hoe ver zijn slalom naast het midden van de piste ligt, y = waar hij is op tijd 0, naar het dal toe (zie piste.py)
  snelheid   meter per seconde, getal of {"lijn": [[t, v], ...]} (standaard 6)
  bocht      seconden per bocht (standaard 1.5), hoek = hoe ver hij uit de vallijn draait in graden (standaard 44)
  eerste     "L" of "R": de eerste bocht gaat naar links of rechts in beeld
  fase       deel van een bocht waarmee hij begint (0..1)
  volgt      hoe ver het midden van zijn slalom de pistelijn volgt (0..1, standaard 1)
  stop       tijd waarop hij dwars gaat staan en remt met een grote sneeuwwolk; "stopkant": "L" of "R"
  diep       hoe diep hij door de knieën gaat (standaard 1)
  wolk       hoeveel sneeuw er opspat (standaard 1)
  sprong     tijd van een afzet: vlak ervoor gaat hij rechtdoor, zakt diep in en strekt zich weer (samen met "los" en "dan")
  los        tijd waarop hij de controle verliest: daarna geldt "dan" van het lid (groep.py), geen sporen en stuif meer
  pad        [[t, x, y], ...]: een gemeten lijn, bv. naast een echte skiër in een filmpje. Richting, leunen en snelheid
             volgen dan uit de lijn; "van", "snelheid", "bocht", "hoek", "stop" en "sprong" tellen niet mee
  gezicht    houding-sleutels voor het gezicht of de armen, bv. {"mond": [0, 0, 1]}, of [[t, {...}], ...]
Na het remmen veert hij overeind en blijft staan; "gezicht" mag dan ook "L" en "R" geven.
"""
import math

import numpy as np

import beweging as Bw
import houdingen as Hd

FPS, SUB, VOOR = 24, 4, 2.5                 # beelden per seconde, rekenstappen per beeld, seconden aanloop voor tijd 0
G = 9.8
LEUN = math.radians(39)                      # verder leunt hij niet
SCHUIF, STOKUIT = 1., 14.                    # heup naar binnen; stokken iets naar buiten (graden)
BREED = .135                                # halve afstand tussen de ski's (m)


def _v(x, t):
    return Bw.lijn(x['lijn'], t) if isinstance(x, dict) else x


def _veer(x, v, doel, hz, demp, dt):
    w = 2 * math.pi * hz
    v = v + dt * (w * w * (doel - x) - 2 * demp * w * v)
    return x + dt * v, v


def _norm(a):
    return a / np.linalg.norm(a)


class Baan:
    """De hele rit van een skiër: per rekenstap plek, richting, kanteling; daaruit houdingen, sporen en sneeuw."""

    def __init__(self, s, duur, piste, maat=1., zaad=1):
        self.s, self.piste, self.maat = s, piste, maat
        n = int((duur + VOOR + .6) * FPS * SUB)
        dt = self.dt = 1 / FPS / SUB
        T, hoekmax = s.get('bocht', 1.5), math.radians(s.get('hoek', 44))
        teken = 1 if s.get('eerste', 'R') == 'R' else -1
        fase = s.get('fase', 0.)
        stop = s.get('stop')
        kant = {'L': -1, 'R': 1}.get(s.get('stopkant'))
        K = {k: np.zeros(n) for k in ('t', 'x', 'y', 'v', 'rit', 'ski', 'leun', 'hef', 'slip', 'rem', 'ver', 'pop', 'dal')}
        x = y = 0.
        v, leun, lv, hef, hv, ski, sv, rem = _v(s.get('snelheid', 6.), -VOOR), 0., 0., 0., 0., 0., 0., 0.
        i0 = int(VOOR * FPS * SUB)
        rit = 0.
        sprong = s.get('sprong')
        pad = s.get('pad')
        if pad is not None:
            stop = sprong = None
            lijn = self._volg(pad, np.arange(n) * dt - VOOR)
            K['dal'] = lijn['dal']
        for i in range(n):
            t = i * dt - VOOR
            p = math.pi * (t / T + fase)
            if pad is not None:
                x, y, v, rit, ver = (lijn[k][i] for k in ('x', 'y', 'v', 'rit', 'ver'))
                drit = lijn['drit'][i]
                doel_leun = LEUN * math.tanh(1.02 * math.atan(1.15 * v * drit / G) / LEUN)
                doel_ski = rit + .13 * math.tanh(drit) * min(1., v / 4)
                doel_hef = min(1.15, abs(leun) / math.radians(30)) * (.22 + .90 * math.sin(math.pi * min(1., ver ** 1.5)))
                K['ver'][i] = ver
            elif stop is None or t < stop:
                v = _v(s.get('snelheid', 6.), t)
                rit = teken * hoekmax * math.sin(p)
                drit = teken * hoekmax * math.cos(p) * math.pi / T
                doel_leun = 1.02 * math.atan(1.15 * v * drit / G)
                doel_leun = LEUN * math.tanh(doel_leun / LEUN)
                doel_ski = rit + .13 * math.tanh(drit)                      # het achterste stuk van de ski glijdt een beetje weg
                ver = (p / math.pi + .5) % 1                               # hoe ver de bocht om is
                doel_hef = min(1.15, abs(leun) / math.radians(30)) * (.22 + .90 * math.sin(math.pi * min(1., ver ** 1.5)))
                if sprong is not None and t > sprong - 1.:
                    recht = Hd.zacht((t - sprong + .85) / .45)
                    rit, doel_ski, doel_leun = rit * (1 - recht), doel_ski * (1 - recht), doel_leun * (1 - recht)
                    doel_hef = doel_hef * (1 - recht)
                    K['pop'][i] = Hd.zacht((t - sprong + .72) / .26) * (1 - Hd.zacht((t - sprong + .24) / .12)) - .08 * Hd.zacht((t - sprong + .24) / .12)      # inzakken en dan afzetten
                K['ver'][i] = ver
            else:                                                          # dwars zetten en remmen
                if kant is None:
                    kant = 1 if teken * math.cos(p) >= 0 else -1
                u = t - stop
                if not rem:
                    v0, rit0, rem = v, rit, 1.
                druk = Hd.zacht(u / .30)
                v = max(0., v - dt * 7.6 * druk)
                rit += dt * (0. - rit) * 3
                doel_ski = kant * math.radians(82) * Hd.zacht(u / .38)
                rust = Hd.zacht((1.2 - v) / 1.2) if v < 1.2 else 0.
                doel_leun = kant * math.radians(27) * druk * (1 - rust)
                doel_hef = 1.05 * druk * (1 - rust)
                rem = 1. + druk
            leun, lv = _veer(leun, lv, doel_leun, 2.6, .85, dt)
            hef, hv = _veer(hef, hv, doel_hef, 2.6, .68, dt)
            ski, sv = _veer(ski, sv, doel_ski, 4.2, .9, dt)
            if pad is None:
                x += dt * v * math.sin(rit)
                y += dt * v * math.cos(rit)
            slip = abs(ski - rit)
            for k, w in zip(('t', 'x', 'y', 'v', 'rit', 'ski', 'leun', 'hef', 'slip', 'rem'), (t, x, y, v, rit, ski, leun, hef, slip, max(0, rem - 1))):
                K[k][i] = w
        if pad is None:
            vx, vy = s.get('van', (0, 0))
            K['y'] += vy - K['y'][i0]
            mee = s.get('volgt', 1.)
            mid = np.array([piste.midden(q) for q in K['y']]) * mee
            voor = max(2, n if stop is None else i0 + int(stop * FPS * SUB))
            K['x'] += mid - (K['x'][:voor].max() + K['x'][:voor].min()) / 2 + vx
        self.K, self.n, self.i0 = K, n, i0
        self._houdingen()
        self._sneeuw(zaad)
        self.los = s.get('los')                                             # vanaf hier skiet hij niet meer (zie "dan" in groep.py)
        if self.los is not None:
            self.D = self.D[self.D[:, 0] <= self.los]

    def _volg(self, pad, t):
        """Uit een gemeten lijn: plek, snelheid, richting, draaiing, hoe ver elke bocht om is, en de richting van het dal."""
        from scipy.ndimage import gaussian_filter1d as glad
        P, hz = np.array(pad, float), FPS * SUB
        x, y = (np.where(t < P[0, 0], P[0, k] + (t - P[0, 0]) * (P[1, k] - P[0, k]) / (P[1, 0] - P[0, 0]), np.interp(t, P[:, 0], P[:, k])) for k in (1, 2))
        x, y = glad(x, .10 * hz, mode='nearest'), glad(y, .10 * hz, mode='nearest')
        vx, vy = np.gradient(x) * hz, np.gradient(y) * hz
        rit = np.unwrap(np.arctan2(vx, np.maximum(vy, .25)))
        drit = glad(np.gradient(rit) * hz, .06 * hz)
        ver, k = np.zeros(len(t)), np.r_[0, np.where(np.diff(np.sign(drit)))[0], len(t)]
        for a, b in zip(k[:-1], k[1:]):
            ver[a:b] = np.linspace(0, 1, b - a, endpoint=False)
        return dict(x=x, y=y, v=np.hypot(vx, vy), rit=rit, drit=drit, ver=ver, dal=glad(rit, 1.6 * hz, mode='nearest'))

    # ---- waar staat hij in de ruimte (assen van het model: x = zijn linkerhand, y = achteruit, z = omhoog)
    def frame(self, i):
        K = self.K
        y = K['y'][i]
        n = _norm(np.array([0., self.piste.schuin(y), 1.]))                # haaks op de helling
        r = K['ski'][i]
        f = np.array([math.sin(r), -math.cos(r), 0.])
        f = _norm(f - n * (f @ n))
        X = np.cross(-f, n)
        c, s = math.cos(K['leun'][i]), math.sin(K['leun'][i])
        return f, X, n, X * c - n * s, n * c + X * s

    def matrix(self, i, k=None):
        """4x4 van figuur naar wereld; de buitenste ski draagt."""
        f, X, n, X2, n2 = self.frame(i)
        M = np.eye(4)
        uit_ = -1 if self.K['leun'][i] > 0 else 1
        b = BREED * self.maat * uit_
        P = np.array([self.K['x'][i], -self.K['y'][i], self.piste.hoogte(self.K['y'][i])])
        M[:3, 0], M[:3, 1], M[:3, 2] = X2, -f, n2
        M[:3, 3] = P + X * b - X2 * b
        return M

    def plek(self, i):
        return self.K['x'][i], self.K['y'][i], self.piste.hoogte(self.K['y'][i])

    def _i(self, beeld):
        return max(0, min(self.n - 1, self.i0 + beeld * SUB))

    # ---- houding per beeld
    def _houdingen(self):
        K, s, dt = self.K, self.s, self.dt
        diep = s.get('diep', 1.)
        G_ = s.get('gezicht', {'mond': [0, .1, .9]})
        G_ = G_ if isinstance(G_, list) else [[0, G_]]
        st = dict(rompv=[16., 0], rompz=[0., 0], rompd=[0., 0], hv=[-12., 0], hz=[0., 0], hd=[0., 0], Lx=[.54, 0], Ly=[-.40, 0], Lz=[.98, 0], Rx=[-.54, 0], Ry=[-.40, 0], Rz=[.98, 0], sL=[40., 0], sR=[40., 0], veer=[14., 0], hx=[0., 0], hy=[-.04, 0], hzak=[-.05, 0])
        HZ = dict(rompv=(2.2, .7), rompz=(3., .8), rompd=(2.6, .8), hv=(2.4, .6), hz=(2.4, .65), hd=(2.4, .7), veer=(2.6, .22), sL=(3.2, .65), sR=(3.2, .65), hx=(4., .9), hy=(3., .8), hzak=(4., .9))
        self.P = []
        T = s.get('bocht', 1.5)
        for i in range(self.n):
            t = K['t'][i]
            L, H, v = K['leun'][i], K['hef'][i], K['v'][i]
            druk = min(1.15, max(0., H))
            staat = K['rem'][i] * max(0., 1 - v / 1.2)                     # staat stil na het remmen
            gang = min(1., v / 4.)
            binnen = 1 if L > 0 else -1                                    # +1: zijn linkerkant is de binnenkant
            g = math.degrees(L)
            twist = -math.degrees(K['ski'][i] - K['dal'][i]) * (.62 if K['rem'][i] else .72)
            # stokinzet: kort voor de lichamen naar de andere kant vallen
            prik = {'L': 0., 'R': 0.}
            if not K['rem'][i]:
                j = min(self.n - 1, i + int(.16 * FPS * SUB))
                nieuw = 'L' if K['leun'][min(self.n - 1, j + int(.12 * FPS * SUB))] > 0 else 'R'
                if K['leun'][i] * K['leun'][j] < 0 or abs(K['leun'][i]) < .10:
                    prik[nieuw] = min(1., v / 3.)
            zij = L / LEUN * (1 - staat)                                    # -1..1: hoe ver hij in de bocht hangt
            d = dict(rompv=4 + 5 * gang + 9 * druk * diep, rompz=.62 * g, rompd=twist,
                     hv=-8 - 14 * gang - 7 * druk, hz=.28 * g, hd=twist * .25, veer=10 + 2.6 * v,
                     hx=.13 * zij * SCHUIF, hy=-.05 * gang * (1 - staat), hzak=(.012 - .128 * max(-.1, H) * diep) * (1 - .75 * staat))
            for k, sg in (('L', 1), ('R', -1)):
                in_ = binnen == sg
                d[k + 'x'] = sg * (.55 + .03 * druk)
                d[k + 'y'] = -.36 - .06 * gang - .12 * prik[k]
                d[k + 'z'] = 1.0 - .10 * druk * diep + (.15 if in_ else -.09) * abs(zij) - .05 * prik[k]
                d['s' + k] = 16 + 30 * gang - 44 * prik[k] + 8 * druk
            if staat:
                for k, sg in (('L', 1), ('R', -1)):
                    d[k + 'x'], d[k + 'y'], d[k + 'z'] = (a + (b - a) * staat for a, b in zip((d[k + 'x'], d[k + 'y'], d[k + 'z']), (sg * .44, -.22, .98)))
                    d['s' + k] = d['s' + k] * (1 - staat) + 12 * staat
            pop = K['pop'][i]
            if pop:                                                        # diep inzakken met de armen naar achteren, dan strekken en de armen naar voren
                d['hzak'] -= .23 * pop
                d['hy'] += .05 * max(0, pop)
                d['rompv'] += 22 * pop
                d['hv'] -= 12 * pop
                for k in 'LR':
                    d[k + 'y'] += .22 * pop
                    d[k + 'z'] -= .06 * pop
                    d['s' + k] += 18 * pop
            for k, doel in d.items():
                hz, demp = HZ.get(k, (2.6, .62)) if not pop else (4.2, .8)
                st[k][0], st[k][1] = _veer(st[k][0], st[k][1], doel, hz, demp, dt)
            if (i - self.i0) % SUB:
                continue
            q = {k: w[0] for k, w in st.items()}
            hobbel = .010 * gang * math.sin(2 * math.pi * 3.1 * t) + .006 * gang * math.sin(2 * math.pi * 5.3 * t + 1)
            tan = math.tan(abs(L))
            p = {**Hd.RUST, 'ski': 1, 'draai': 0., 'kantel': 0., 'schacht': .55, 'knie': 1}      # skischoen tot onder de knie, ronde knie erboven
            for k, sg in (('L', 1), ('R', -1)):
                op = 2 * BREED * tan if (binnen == sg) else 0.             # binnenste ski ligt hoger in het schuine lijf
                p['v' + k] = (sg * BREED, -.09 * min(1, abs(L) * 2.5) * (1 if binnen == sg else -.3), .2 + op)
                p['r' + k] = (0, 0, 0)
                p[k] = (q[k + 'x'] + .9 * q['hx'], q[k + 'y'] + .5 * q['hy'], q[k + 'z'] + .75 * q['hzak'] + hobbel)
                p['s' + k] = (q['s' + k], sg * STOKUIT * gang * (1 - staat), 0)
            p['heup'] = (q['hx'], q['hy'], q['hzak'] + hobbel)
            p['romp'], p['hoofd'] = (q['rompv'], q['rompz'], q['rompd']), (q['hv'], q['hz'], q['hd'])
            p['veer'] = q['veer'] + 5 * gang * math.sin(2 * math.pi * 3.7 * t) + 3 * gang * math.sin(2 * math.pi * 6.1 * t + .7)
            p['rek'] = 1 + .035 * (1 - druk) * gang - .02 * druk
            for ts, h in reversed(G_):
                if t >= ts:
                    p.update({k: tuple(w) if isinstance(w, list) else w for k, w in h.items() if k not in ('L', 'R') or staat > .6})
                    break
            if abs(t % 3.3 - 1.1) < .05:
                p['knip'] = 1
            self.P.append(p)
        self.eerste = -(self.i0 // SUB)

    def houding(self, beeld):
        return dict(self.P[max(0, min(len(self.P) - 1, beeld - self.eerste))])

    # ---- sporen: [(x, y, diepte van de afdruk, breedte), ...] per ski
    def sporen(self, tot):
        """Lijnen die de ski's tot tijd `tot` in de sneeuw hebben gezet."""
        K, uit = self.K, []
        tot = tot if self.los is None else min(tot, self.los)
        e = max(2, min(self.n, self.i0 + int(tot * FPS * SUB)))
        k = slice(0, e, 3)
        for sg in (1, -1):
            r = K['ski'][k]
            px, py = K['x'][k] + np.cos(r) * BREED * self.maat * sg, K['y'][k] - np.sin(r) * BREED * self.maat * sg
            buiten = (K['leun'][k] * sg) < 0
            uit.append((px, py, (.35 + .65 * np.minimum(1, np.abs(K['leun'][k]) * 2.2)) * np.where(buiten, 1., .6), .035 + 1.15 * np.minimum(.5, K['slip'][k]) * np.where(buiten, 1, .8), r))
        return uit

    # ---- opspattende sneeuw
    def _sneeuw(self, zaad):
        """Alle sneeuwvlokken en wolkjes van de hele rit; piste.py vraagt per tijd waar ze zijn."""
        rng, K = np.random.default_rng(zaad), self.K
        W = self.s.get('wolk', 1.)
        R = []
        for i in range(0, self.n, 2):
            v, L = K['v'][i], K['leun'][i]
            kr = max(0., abs(L) - .16) / .45 * min(1.4, v / 6) * Hd.zacht((K['ver'][i] - .12) / .35)      # de meeste sneeuw als hij druk zet
            rem = K['rem'][i] * min(1., v / 2.5)
            kracht = W * (2.0 * kr * (1 - rem) + 1.25 * rem)
            if kracht < .03:
                continue
            f, X, n, _, _ = self.frame(i)
            naar = -X * (1 if L > 0 else -1)                               # van de bocht af
            uit_ = -1 if L > 0 else 1
            rijd = np.array([math.sin(K['rit'][i]), -math.cos(K['rit'][i]), self.piste.schuin(K['y'][i])])
            basis = np.array(self.plek(i)) * (1, -1, 1) + X * BREED * uit_
            for soort, aantal in ((0, 1.3), (1, 4.5)):                     # 0 = wolkje, 1 = vlok
                for _ in range(rng.poisson(aantal * kracht)):
                    langs = rng.uniform(-.75, .55 if rem > .2 else .15)
                    p = basis + f * langs + n * .03
                    sn = rijd * v * rng.uniform(.40, .85) + naar * rng.gamma(4 if rem < .2 else 2.2, .46 + .20 * min(1.6, kracht)) + n * rng.gamma(3., .50 + .12 * min(1.6, kracht)) * (.55 if rem > .2 else 1)
                    if soort:
                        sn = sn * 1.25 + rng.normal(0, .35, 3)
                    R.append((K['t'][i], *p, *sn, soort, rng.uniform(.75, 1.45) if soort == 0 else rng.uniform(.5, .95),
                              rng.uniform(.10, .19) * (1 + .35 * rem) if soort == 0 else rng.uniform(.010, .028), float(rem > .2 and rng.random() > .5)))
        self.D = np.array(R, np.float32).reshape(-1, 11)

    def sneeuw(self, t):
        """[(x, y, z, straal, dekking, soort), ...] op tijd t, in de assen van het model."""
        D = self.D
        a = t - D[:, 0]
        D, a = D[(a >= 0) & (a < D[:, 8])], a[(a >= 0) & (a < D[:, 8])]
        if not len(D):
            return np.zeros((0, 6), np.float32)
        wolk = D[:, 7] == 0
        rem = np.where(wolk, 2.7, 1.1)                                      # poeder wordt snel door de lucht geremd
        w = (1 - np.exp(-rem * a)) / rem
        P = D[:, 1:4] + D[:, 4:7] * w[:, None]
        P[:, 2] -= np.where(wolk, .55, 3.6) * a * a
        grond = np.array([self.piste.hoogte(-q) for q in P[:, 1]], np.float32)
        P[:, 2] = np.maximum(P[:, 2], grond + .01)
        u = a / D[:, 8]
        r = np.where(wolk, D[:, 9] * (.45 + 1.9 * np.sqrt(u)), D[:, 9])
        # een deel van de remwolk (kolom 10) waait sneller uit, zodat hij geen dicht blok wordt
        dek = np.where(wolk, np.minimum(1, u * 9) * (1 - u) ** 1.25 * np.where(D[:, 10] > 0, 1 - u, 1), np.minimum(1, (1 - u) * 4))
        return np.column_stack([P, r, dek, D[:, 7]])
