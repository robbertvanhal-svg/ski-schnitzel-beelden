"""Langlaufen voor een lid van een laag "groep": zet "stijl" in "skien": {...}. Het lid gaat rechtuit door de loipe (y = naar het dal).

"skien":
  stijl      "klassiek" (diagonaalpas), "dubbel" (met twee stokken tegelijk duwen) of "skating" (schaatspas)
  van        [x, y]: x = plek naast het midden van de piste (getal of lijn), y = plek op tijd 0
  snelheid   meter per seconde, getal of lijn (0 = hij staat stil)
  pas        seconden voor links en rechts samen (standaard 1.5)      fase   deel van een pas waarmee hij begint
  lenen      extra graden voorover, getal of lijn; bijvoorbeeld de eindsprint
  gezicht    houding-sleutels, of [[t, {...}], ...]; "L" en "R" tellen alleen als hij stilstaat
  loipe      false = geen spoor tekenen (het spoor ligt er anders al voor hij komt)
De armen blijven altijd gebogen en onder schouderhoogte.
"""
import math

import numpy as np

import houdingen as Hd
from skien import BREED, FPS, SUB, VOOR, Baan, _norm, _v


def _golf(u):
    """0..1..0: snel naar voren, langzamer terug."""
    return .5 - .5 * math.cos(2 * math.pi * u)


class Loop(Baan):
    def __init__(self, s, duur, piste, maat=1., zaad=1):
        self.s, self.piste, self.maat = s, piste, maat
        n = self.n = int((duur + VOOR + .6) * FPS * SUB)
        dt = self.dt = 1 / FPS / SUB
        self.i0 = int(VOOR * FPS * SUB)
        K = {k: np.zeros(n) for k in ('t', 'x', 'y', 'v', 'ski', 'leun', 'slip', 'rem', 'rit', 'ver', 'gang')}
        T = s.get('pas', 1.5)
        y, f = 0., s.get('fase', 0.) - VOOR / T
        stijl = s.get('stijl', 'klassiek')
        vx, vy = s.get('van', (0, 0))
        self.F = np.zeros(n)
        for i in range(n):
            t = i * dt - VOOR
            v = max(0., _v(s.get('snelheid', 3.6), t))
            gang = min(1., v / 2.)
            f += dt / T * gang                                             # staat hij stil, dan staan ook de benen stil
            duw = .16 * math.cos(4 * math.pi * f) if stijl != 'dubbel' else .22 * math.cos(2 * math.pi * f)
            y += dt * v * (1 + duw)
            zwaai = .16 * math.sin(2 * math.pi * f) * gang if stijl == 'skating' else 0.
            K['t'][i], K['y'][i], K['v'][i], K['gang'][i], self.F[i] = t, y, v, gang, f
            K['x'][i] = _v(vx, t) + zwaai
        K['y'] += vy - K['y'][self.i0]
        K['x'] += np.array([piste.midden(q) for q in K['y']]) * s.get('volgt', 1.)
        self.K, self.los = K, s.get('los')
        self.stijl = stijl
        self._houdingen()
        self._sneeuw(zaad)

    def matrix(self, i, k=None):
        f, X, n, _, _ = self.frame(i)
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2] = X, -f, n
        M[:3, 3] = self.K['x'][i], -self.K['y'][i], self.piste.hoogte(self.K['y'][i])
        return M

    def _houdingen(self):
        s, K = self.s, self.K
        G_ = s.get('gezicht', {'mond': [0, .1, .9]})
        G_ = G_ if isinstance(G_, list) else [[0, G_]]
        self.P = []
        for i in range(0, self.n):
            if (i - self.i0) % SUB:
                continue
            t, f, g = K['t'][i], self.F[i], K['gang'][i]
            extra = _v(s.get('lenen', 0.), t)
            p = {**Hd.RUST, 'ski': 1, 'draai': 0., 'kantel': 0., 'schacht': .55, 'knie': 1}
            c, si = math.cos(2 * math.pi * f), math.sin(2 * math.pi * f)
            if self.stijl == 'klassiek':
                zak = -.05 - .035 * math.cos(4 * math.pi * f)               # diep in de knie bij de afzet, lang in het glijden
                romp, rz, rd, hx = 20. - 3 * math.cos(4 * math.pi * f), 0., 9 * c, .035 * c
                ski = []
                for k, sg in (('L', 1), ('R', -1)):
                    a = c * sg                                             # 1 = dit been voor, -1 = achter
                    vy = -.31 * a
                    hiel = max(0., -a) ** 1.6                              # achterste voet rolt over de bal, de hiel komt los
                    p['v' + k] = (sg * BREED, vy * g, .2 + .055 * hiel * g)
                    p['r' + k] = (24 * hiel * g, 0, 0)
                    ski.append((sg * BREED, vy * g))
                    b = -a                                                 # de arm gaat tegengesteld aan het been
                    p[k] = (sg * (.43 - .03 * b), -.16 - .30 * b, 1.02 + .13 * max(0., b) - .05 * max(0., -b))
                    p['s' + k] = (8 + 30 * (1 - b) / 2 + 20 * max(0., -b), 0, 0)
                p['skivast'] = tuple(ski)
            elif self.stijl == 'dubbel':
                u = f % 1.
                b = .5 + .5 * math.cos(2 * math.pi * u)                     # 1 = armen voor, 0 = armen achter
                zak, romp, rz, rd, hx = -.03 - .10 * (1 - b), 12. + 30 * (1 - b), 0., 0., 0.
                for k, sg in (('L', 1), ('R', -1)):
                    p['v' + k] = (sg * BREED, 0, .2)
                    p['r' + k] = (0, 0, 0)
                    p[k] = (sg * (.40 + .06 * (1 - b)), -.44 * b - .02, .86 + .30 * b)
                    p['s' + k] = (10 + 42 * (1 - b), 0, 0)
            else:                                                          # skating: van het ene been op het andere, ski's in een V
                hx, zak = .17 * si, -.07 - .035 * math.cos(4 * math.pi * f)
                romp, rz, rd = 18 - 5 * math.cos(4 * math.pi * f), 7 * si, 6 * si
                b = .5 + .5 * math.cos(4 * math.pi * f + .6)
                for k, sg in (('L', 1), ('R', -1)):
                    los_ = max(0., -si * sg)                               # dit been is los en komt bij
                    p['v' + k] = (sg * (BREED + .04 + .17 * max(0., -math.cos(2 * math.pi * f + (.6 if sg > 0 else math.pi + .6))) * g), .10 * los_ * g, .2 + .10 * los_ * g)
                    p['r' + k] = (0, 0, sg * 15 * g)
                    p[k] = (sg * .46, -.12 - .30 * b, .92 + .22 * b)
                    p['s' + k] = (12 + 38 * (1 - b), 0, 0)
            rust = 1 - g
            for k, sg in (('L', 1), ('R', -1)):                            # stil: rechtop, handen laag voor zich
                p[k] = tuple(q + (w - q) * rust for q, w in zip(p[k], (sg * .42, -.24, 1.0)))
                p['s' + k] = (p['s' + k][0] * g + 12 * rust, 0, 0)
                p[k] = (p[k][0] + .5 * hx * g, p[k][1] - .004 * extra, p[k][2] + .6 * zak * g - .004 * extra)
            p['heup'] = (hx * g, -.04 * g, zak * g)
            p['romp'] = ((romp + extra) * g + 3 * rust, rz * g, rd * g)
            p['hoofd'] = (-(romp * .75 + extra * .8) * g - 2 * rust, -.5 * rz * g, -.5 * rd * g)
            p['veer'] = 8 + 14 * g + 7 * g * math.sin(4 * math.pi * f + .8)
            p['rek'] = 1 + .02 * g * math.cos(4 * math.pi * f)
            for ts, h in reversed(G_):
                if t >= ts:
                    p.update({k: tuple(w) if isinstance(w, list) else w for k, w in h.items() if k not in ('L', 'R') or g < .15})
                    break
            if abs(t % 3.3 - 1.1) < .05:
                p['knip'] = 1
            self.P.append(p)
        self.eerste = -(self.i0 // SUB)

    def sporen(self, tot):
        """Klassieke loipe: twee diepe, rechte groeven die er al liggen. Skating laat een visgraat achter hem."""
        if self.s.get('loipe', True) is False:
            return []
        K = self.K
        if self.stijl == 'skating':
            return []
        y = np.arange(K['y'][0] - 10, K['y'][-1] + 60, .25)
        x0 = K['x'][self.i0] - self.piste.midden(K['y'][self.i0])
        x = np.array([self.piste.midden(q) for q in y]) * self.s.get('volgt', 1.) + x0
        r = np.zeros(len(y))
        return [(x + sg * BREED * self.maat, y, np.full(len(y), 1.), np.full(len(y), .07), r) for sg in (1, -1)]

    def _sneeuw(self, zaad):
        """Een beetje poeder bij elke stokafzet."""
        rng, K, R = np.random.default_rng(zaad), self.K, []
        for i in range(0, self.n, 2):
            fase = (self.F[i] * (1 if self.stijl == 'dubbel' else 2)) % 1
            if not .20 < fase < .42 or K['v'][i] < .8:
                continue
            kant = [1, -1] if self.stijl != 'klassiek' else [1 if (self.F[i] % 1) > .5 else -1]
            for sg in kant:
                for soort, aantal in ((0, .30), (1, 1.6)):
                    for _ in range(rng.poisson(aantal * self.s.get('wolk', 1.))):
                        q = np.array([K['x'][i] + sg * .42 * self.maat, -K['y'][i] + rng.uniform(.0, .35), self.piste.hoogte(K['y'][i]) + .03])
                        v = np.array([rng.normal(0, .25), -K['v'][i] * .35 + rng.normal(0, .3), rng.gamma(3., .30)])
                        R.append((K['t'][i], *q, *v, soort, rng.uniform(.4, .8), rng.uniform(.05, .10) if soort == 0 else rng.uniform(.008, .020), 0.))
        self.D = np.array(R, np.float32).reshape(-1, 11)
