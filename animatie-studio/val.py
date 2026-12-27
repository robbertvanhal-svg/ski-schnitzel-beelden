"""Vallen met gewicht: ledematen die nazwiepen, indrukken bij een klap, en over de sneeuw stuiteren en tuimelen.

Slingeren (in "dan" van een lid, zie groep.py):  "slap": 0..1 = hoe los zijn lijf hangt (.6 is een gewone val), "paniek": 0..1 = zwaaien en trappelen in de lucht.
  Beide mogen een lijn zijn. Handen, voeten, romp en hoofd hangen aan veren en krijgen de echte versnelling van het lijf te voelen: ze blijven
  achter bij een versnelling, zwiepen door bij een klap en komen dan pas tot rust. Het lijf rekt uit in de vaart en deukt in bij de klap.
tuimel(...) rekent een valpartij uit (stuiteren, rollen, afremmen) als lijnen voor "dan"; steunhoogte(...) zegt hoe hoog het draaipunt ligt
  als hij in die stand op de sneeuw rust, zodat hij nooit zweeft of wegzakt.
"""
import math

import numpy as np

FPS, SUB = 24, 12
SPIL = .75
LIJF = np.array([(0, .02, 1.52), (0, -.20, 1.45), (0, .20, 1.45), (.26, 0, 1.2), (-.26, 0, 1.2), (0, .26, .95), (0, -.32, .85), (0, .27, .62), (.2, 0, .6), (-.2, 0, .6),
                 (.18, -.22, .02), (-.18, -.22, .02), (.18, .14, .02), (-.18, .14, .02)])
# deel: (plek die nazwiept, keer per seconde, demping, hoogste uitslag in m)
DEEL = dict(L=(None, 1.9, .26, .34), R=(None, 1.7, .24, .34), vL=(None, 2.5, .30, .30), vR=(None, 2.3, .28, .30), romp=((0, 0, 1.15), 2.8, .34, .30), hoofd=((0, 0, 1.62), 3.1, .26, .22))
HEUP_, SCHOUDER_ = {'vL': (.10, 0, .56), 'vR': (-.10, 0, .56)}, {'L': (.24, 0, 1.24), 'R': (-.24, 0, 1.24)}


def _R(rx, ry, rz=0.):
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ X @ Y


def steunhoogte(rx, ry=0., spil=SPIL):
    """Hoogte van het draaipunt boven de sneeuw als hij in deze stand ligt, zit of staat."""
    return -float(((LIJF - (0, 0, spil)) @ _R(rx, ry).T)[:, 2].min())


def tuimel(piste, t0, x, y, z, vx, vy, vz, rx, draai, eind=360., g=9.8, stuit=.38, wrijving=.78, ry=0., rol=0., duur=4., zak=.05, spil=SPIL):
    """Valpartij vanaf t0. z = hoogte van het draaipunt in de wereld; draai = graden per seconde voorover.
    eind = stand (graden, wordt aangevuld tot een heel aantal rondjes) waarin hij blijft liggen. Geeft (lijnen, klappen, tijd dat hij stil ligt)."""
    h, t = 1 / 240, t0
    X, Y, Z, A, B, klap, rust = [], [], [], [], [], [], None
    stap, a, b, w, doel = 0, rx, ry, draai, None
    while t < t0 + duur:
        if stap % 10 == 0:
            for K, v in ((X, x), (Y, y), (Z, z), (A, a), (B, b)):
                K.append([round(t, 4), round(float(v), 4)])
        vz -= g * h
        x, y, z = x + vx * h, y + vy * h, z + vz * h
        a, b = a + w * h, b + rol * h
        grond = piste.hoogte(y) + steunhoogte(a, b, spil) - zak
        if z < grond:
            helling = (piste.hoogte(y + .05) - piste.hoogte(y - .05)) / .1
            hard = helling * vy - vz                                       # hoe hard hij de sneeuw raakt
            if hard > 1.3:
                klap.append((round(t, 3), round(float(hard), 2), round(float(x), 2), round(float(y), 2)))
                vy, vx = vy * wrijving, vx * wrijving
                w += (math.degrees(vy / .62) - w) * .55                    # de sneeuw geeft hem een zwiep, zoals bij een rollend wiel
                rol *= .6
            z = grond
            vz = max(vz, helling * vy + hard * stuit if hard > .8 else helling * vy)
            rem = 2.6 * h if doel is None else 6.5 * h
            vy -= math.copysign(min(abs(vy), rem), vy)
            vx -= math.copysign(min(abs(vx), rem), vx)
        if doel is None and (abs(vy) < 2.4 and klap):                      # bijna uitgerold: naar de eindstand toe
            doel = eind + 360 * math.ceil((a + max(0, w) * .22 - eind) / 360 - .35)
        if doel is not None:
            w += ((doel - a) * 42 - w * 9.) * h
            rol += (-b * 40 - rol * 9.) * h
            if rust is None and abs(doel - a) < 4 and abs(vy) < .15:
                rust = t
        t, stap = t + h, stap + 1
    f = lambda K: dict(lijn=K)
    return dict(x=f(X), y=f(Y), zspil=f(Z), rx=f(A), ry=f(B)), klap, rust or t


def _paniek(p, t, k):
    """Molenwieken en trappelen; de ellebogen blijven gebogen."""
    p = dict(p)
    for s, kant, f in (('L', 1, 0.), ('R', -1, 2.4)):
        a = 2 * math.pi * 2.7 * t + f
        q = (kant * (.43 + .05 * math.sin(a * .5)), -.10 - .20 * math.cos(a), 1.10 + .17 * math.sin(a))
        p[s] = tuple(u + (v - u) * k for u, v in zip(p[s], q))
        a = 2 * math.pi * 2.2 * t + f * 1.3
        v = p['v' + s]
        q = (v[0] + kant * .05, v[1] - .20 * math.sin(a), v[2] + .10 + .12 * math.cos(a))
        p['v' + s] = tuple(u + (w - u) * k * .8 for u, w in zip(v, q))
    return p


class Slap:
    """Rekent voor één lid alle beelden vanaf het begin van de val na."""

    def __init__(self, G, n, waarde):
        m, self.van = G.l[n], None
        self.i0 = int(math.ceil(m['dan'].get('van', 0) * FPS - 1e-6))
        self.tot = int(G.duur * FPS) + 4
        slap, paniek = m['dan'].get('slap', 0.), m['dan'].get('paniek', 0.)
        self.P, self.n = {}, n
        M = [G.plek(n, i) for i in range(self.i0 - 3, self.tot)]
        H = []
        for j, i in enumerate(range(self.i0 - 3, self.tot)):
            p = G.ruw(n, i)
            k = waarde(paniek, i / FPS) if i >= self.i0 else 0
            H.append(_paniek(p, i / FPS, k) if k > .01 else p)
        D = {k: (np.zeros(3), np.zeros(3)) for k in DEEL}
        rek = [0., 0.]
        pt = lambda k, j: (M[j] @ np.array([*(DEEL[k][0] or H[j][k]), 1.]))[:3]
        for j in range(3, len(M) - 1):
            i, t = j + self.i0 - 3, (j + self.i0 - 3) / FPS
            s = waarde(slap, t)
            R = M[j][:3, :3] / np.linalg.norm(M[j][:3, 0])
            p = dict(H[j])
            lok = {}
            for k, (_, hz, dmp, mx) in DEEL.items():
                a = (pt(k, j + 1) - 2 * pt(k, j) + pt(k, j - 1)) * FPS * FPS
                a = np.array([0, 0, -9.8 * .45]) - a
                q = np.linalg.norm(a)
                a = a * min(1, 150 / max(q, 1e-6))
                d, v = D[k]
                w = 2 * math.pi * hz
                for _ in range(SUB):
                    v = v + (a - w * w * d - 2 * dmp * w * v) / FPS / SUB
                    d = d + v / FPS / SUB
                    r = np.linalg.norm(d)
                    if r > mx:
                        d = d * mx / r
                        v = v - d * max(0, d @ v) / (mx * mx)
                D[k] = d, v
                lok[k] = R.T @ d * s
            g, r = math.degrees, lok['romp']
            p['romp'] = (p['romp'][0] + max(-40, min(48, g(-r[1] / .55))), p['romp'][1] + max(-30, min(30, g(r[0] / .55))), p['romp'][2])
            K = _R(p['romp'][0], p['romp'][1])                             # de schouders draaien mee met de romp
            for k in ('L', 'R', 'vL', 'vR'):
                q = np.array(p[k], float) + lok[k] + (lok['romp'] * (.8, .8, 0) if k in 'LR' else 0)
                b, lang = np.array(SCHOUDER_.get(k, HEUP_.get(k)), float), .50 if k in 'LR' else .60
                if k in 'LR':
                    b = K @ (b - (0, 0, .95)) + (0, 0, .95)
                r = np.linalg.norm(q - b)
                if k in 'LR':                                              # vaste regel: een arm die opzij of omhoog wijst, is altijd sterk gebogen
                    op = (R @ (q - b))[2] / max(r, 1e-6)
                    w = min(1, max(0, (op + .66) / .28))
                    lang, kant = .50 - .22 * w, 1 if k == 'L' else -1
                    uit = kant * (q - b)[0]                                # en hij gaat dan voor de borst langs, niet naar buiten
                    q = q + np.array((-kant * max(0, uit - .02) * w, -.20 * w, 0))
                    r = np.linalg.norm(q - b)
                p[k] = tuple(b + (q - b) * min(1, lang / max(r, 1e-6)))
            for kr, k in (('rL', 'vL'), ('rR', 'vR')):                     # de voet (en de ski) kantelt mee met het zwiepende been
                p[kr] = (p[kr][0] - 95 * lok[k][1], p[kr][1], p[kr][2] + 60 * lok[k][0])
            h = lok['hoofd'] - lok['romp'] * 1.2
            p['hoofd'] = (p['hoofd'][0] + max(-30, min(30, g(-h[1] / .34))), p['hoofd'][1] + max(-28, min(28, g(h[0] / .34))), p['hoofd'][2])
            p['rek'] = p['rek'] * max(.74, min(1.16, 1 + 1.15 * lok['hoofd'][2]))
            p['veer'] = p.get('veer', 0) + max(-50, min(50, 170 * lok['hoofd'][0] - 120 * lok['hoofd'][1]))
            self.P[i] = p

    def houding(self, i):
        return dict(self.P[max(self.i0, min(max(self.P), i))])
