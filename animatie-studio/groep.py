"""Laag "groep": een paar figuren en dingen samen in één 3D-ruimte, zodat ze elkaar echt kunnen aanraken (knielen naast iemand,
een helm afnemen, iemand omdraaien, een deken over iemand trekken). Elk lid wordt apart getekend met dezelfde camera; per beeldpunt
staat voorop wat het dichtst bij de camera is, en de schaduwen op de sneeuw volgen de echte vormen.

laag:  {"soort": "groep", "camera": {"oog": [0, 9, 3], "doel": [0, 0, 1], "hoogte": 5.1}, "leden": {naam: lid, ...}}
  camera   in meters: x naar rechts, y naar de kijker toe, z omhoog; hoogte = hoeveel meter er op de plek van het doel in beeld past
lid:
  uitrusting   ski, pak, dracht, resi, poldi, wastl, skier, redder, loper_rood, loper_blauw of ding (losse dingen, zie onkel3d_model/dingen3d.py)
  x, y, z      plek in meters (y naar de kijker toe), getal of {"lijn": [[t, v], ...]}
  houding      [[t, houding], ...]; met "beweging" gaat het via beweging.py, anders glijdt hij zacht over ("in": seconden, standaard .7)
  lig          plat op de rug, hoofd naar links: {"rol": graden (- = naar de kijker), "op": bovenkant optillen, "richting": graden}, elk ook een lijn
  matrix       alleen voor dingen: "rx", "ry", "rz" in graden (lijn mag), eerst rx, dan ry, dan rz
  met          {"lid": naam}: zit vast aan dat lid (zelfde ruimte)
  raak         [[van, tot, "L" of "R", {"lid": naam, "punt": [x, y, z] of "L"/"R"} of [x, y, z]], ...]: de hand volgt dat punt, in- en uitglijdend
               op een liggend lid komt de hand vanzelf plat bovenop ("plat": false zet dat uit); {"plek": [x, y, z], "wijst": [x, y, z]} zet de pols
               op een plek in de ruimte met de hand in die richting. Een punt mag een lijn per getal zijn
  draagt       [[van, tot, "L" of "R", {"rx", "ry", "rz"}], ...]: hij heeft de telefoon in die hand, rechtop en vast aan de want. Laat een hand nooit
               achter een los ding aan lopen; leg het pas als los ding neer als de hand het op die plek heeft gebracht
  maat         vergroting van een ding
  grond        hoogte van de sneeuw onder dit lid (getal of lijn), voor de schaduw en het afsnijden; standaard 0
  voor         zoveel meter eerder tekenen dan de echte plek, bijvoorbeeld een deken die overal over de armen moet liggen
  vloer        false = niet afsnijden onder de sneeuw
  skien        echt skiën over de piste, zie skien.py; dan zijn houding, x, y en z niet nodig. Met "stijl": langlaufen, zie langlaufen.py
  dan          vallen, vliegen en rollen na "skien": {"van": t, "x", "y", "z", "rz", "rx", "ry", "spil": .9, "houding": [[t, h], ...]}. x en y op de
               piste, z boven de sneeuw ("zvast": hoogte in de wereld in plaats van z); rx = voorover, ry = opzij, rz = draaien, om een punt op
               heuphoogte (spil). Alles mag een lijn zijn; geef "skien" dezelfde tijd als "los"
               "slap": 0..1 laat armen, benen, romp en hoofd nazwiepen, "paniek": 0..1 laat hem molenwieken; "zspil" = hoogte van het draaipunt (val.tuimel). Zie val.py
  wit          0..1 hoeveel sneeuw er op hem plakt (getal of lijn); 1 = een sneeuwpop
stuif:         in de laag: [{"t": 1.2, "duur": .3, "plek": [x, y, z], "v": [vx, vy, vz], "sprei": 1, "maat": 1, "n": 40, "volg": naam}, ...] sneeuw die opspat;
               "water": true = opspattend smeltwater; "wolk_over": true laat de wolk ook over het gezicht gaan
piste:         {...} maakt van de achtergrond een echte skipiste waar de camera doorheen kan rijden, zie piste.py
"""
import hashlib
import json
import math
import os

import cv2
import numpy as np

import beweging as Bw
import houdingen as Hd
import langlaufen as Ll
import piste as Pi
import skien as Sk
import val as Vl

FPS = 24
MAAT = dict(resi=.93, poldi=.87, wastl=.80, skier=.95, loper_rood=.97, loper_blauw=.97)
VERSIE = dict(stoel=13, ski=10, pak=10, skier=8, redder=8, telefoon=7)                                  # ophogen als het model verandert, dan tekent hij opnieuw
BREED = 3.2                                                                    # beweging.py rekent in delen van het beeld; hier 3,2 m


def wrd(v, t):
    return Bw.lijn(v['lijn'], t) if isinstance(v, dict) and 'lijn' in v else v


def rot(as_, graden):
    c, s = math.cos(math.radians(graden)), math.sin(math.radians(graden))
    M = np.eye(4)
    i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[as_]
    M[i, i], M[i, j], M[j, i], M[j, j] = c, -s, s, c
    return M


def zet(x, y, z):
    M = np.eye(4)
    M[:3, 3] = x, y, z
    return M


def glij(K, t):
    """Houding op tijd t: van sleutel naar sleutel, zacht op gang en zacht tot stilstand."""
    p = {**Hd.RUST, **Hd.houding({k: v for k, v in K[0][1].items() if k != 'in'} if isinstance(K[0][1], dict) else K[0][1])}
    for s, h in K[1:]:
        if t < s:
            break
        h = dict(basis=h) if isinstance(h, str) else dict(h)
        u = Hd.zacht((t - s) / h.pop('in', .7))
        q = {**Hd.RUST, **Hd.houding(h)}
        p = {k: Hd._meng(p.get(k, q[k]), q[k], u) if not isinstance(q[k], (str, type(None))) and not isinstance(p.get(k), (str, type(None))) else q[k] for k in q}
    return p


class Groep:
    """Rekent per beeld uit waar iedereen is. Tijd in stappen van 1/24 s."""

    def __init__(self, laag, duur, accent, mond):
        self.l, self.duur, self.mond, self.C = laag['leden'], duur, mond, {}
        self.sim, self.baan = {}, {}
        self.piste = Pi.Piste(laag['piste']) if 'piste' in laag else None
        for k, (n, m) in enumerate(self.l.items()):
            if m.get('skien'):
                self.baan[n] = (Ll.Loop if m['skien'].get('stijl') else Sk.Baan)(m['skien'], duur, self.piste, MAAT.get(m.get('uitrusting'), 1.), zaad=k + 1)
        self.stuif, self.water = (Stuif(S, self) if S and self.piste else None for S in ([s for s in laag.get('stuif', []) if not s.get('water')], [s for s in laag.get('stuif', []) if s.get('water')]))
        for n, m in self.l.items():
            if m.get('beweging'):
                x = m.get('x', 0)
                x = [[t, v / BREED] for t, v in x['lijn']] if isinstance(x, dict) else x / BREED
                acc, praat = accent(m)
                self.sim[n] = Bw.simuleer({**m, 'x': x}, duur, BREED, acc, praat)

    def ruw(self, n, i):
        m, t = self.l[n], i / FPS
        if 'dan' in m and t >= m['dan'].get('van', 0) and 'houding' in m['dan']:
            u = Hd.zacht((t - m['dan'].get('van', 0)) / .22) if n in self.baan else 1.
            p = glij(m['dan']['houding'], t)
            if u < 1:
                b = self.baan[n].houding(i)
                p = {k: Hd._meng(b.get(k, v), v, u) if not isinstance(v, (str, type(None))) and not isinstance(b.get(k), (str, type(None))) else v for k, v in p.items()}
            return p
        if n in self.baan:
            return self.baan[n].houding(i)
        if n in self.sim:
            S = self.sim[n]
            return dict(S[min(len(S) - 1, i)])
        if m.get('uitrusting') == 'ding' or 'houding' not in m:
            p = {k: wrd(v, t) for k, v in m.get('vorm', {}).items()}
            return {**({} if m.get('uitrusting') == 'ding' else Hd.RUST), **p}
        p = glij(m['houding'], t)
        if m.get('adem'):                                                      # de borst gaat rustig op en neer
            p['buik'] = round(wrd(m['adem'], t) * .5 * (1 - math.cos(2 * math.pi * t / 3.4)) * 8) / 8 * .10
        return p

    def plek(self, n, i):
        k = ('plek', n, i)
        if k not in self.C:
            m, t = self.l[n], i / FPS
            if 'dan' in m and t >= m['dan'].get('van', 0):
                d = m['dan']
                g = lambda a, s=0: wrd(d.get(a, s), t)
                y, sp = g('y'), d.get('spil', .9)
                z = g('zspil') - sp if 'zspil' in d else g('zvast') if 'zvast' in d else self.piste.hoogte(y) + g('z')        # zspil: hoogte van het draaipunt zelf (val.tuimel)
                self.C[k] = zet(g('x'), -y, z + sp) @ rot('z', g('rz')) @ rot('x', g('rx')) @ rot('y', g('ry')) @ zet(0, 0, -sp)
                if 'maat' in m:
                    self.C[k] = self.C[k] @ np.diag([wrd(m['maat'], t)] * 3 + [1.])
                return self.C[k]
            if n in self.baan:
                self.C[k] = self.baan[n].matrix(self.baan[n]._i(i))
                return self.C[k]
            y = wrd(m.get('y', 0), t)
            M = zet(wrd(m.get('x', 0), t), -y, wrd(m.get('z', 0), t) + (self.piste.hoogte(y) if self.piste and 'met' not in m else 0))
            if 'lig' in m:
                g = {k_: wrd(v, t) for k_, v in m['lig'].items()}
                M = M @ rot('z', g.get('richting', 0)) @ rot('z', 90) @ rot('x', -90 + g.get('op', 0)) @ zet(0, 0, g.get('schuif', 0)) @ rot('z', g.get('rol', 0))
            for a in 'zyx':
                if 'r' + a in m:
                    M = M @ rot(a, wrd(m['r' + a], t))
            if 'maat' in m:
                M = M @ np.diag([wrd(m['maat'], t)] * 3 + [1.])
            if 'met' in m:
                M = self.plek(m['met']['lid'], i) @ M
            self.C[k] = M
        return self.C[k]

    def wereldpunt(self, doel, i):
        if isinstance(doel, dict) and 'plek' in doel:
            doel = [wrd(v, i / FPS) for v in doel['plek']]
        if isinstance(doel, (list, tuple)):
            return np.array([doel[0], -doel[1], doel[2]], float)
        n, q = doel['lid'], doel['punt']
        if isinstance(q, str):
            p = self.houding(n, i)
            q, k = np.array(p[q], float) + np.array(doel.get('bij', (0, 0, 0)), float), MAAT.get(self.l[n].get('uitrusting'), 1.)
            q = (rot('z', p['draai']) @ np.array([*(q * k), 1]))[:3] + np.array(p['pos'])
        else:
            q = [wrd(v, i / FPS) for v in q]
        return (self.plek(n, i) @ np.array([*q, 1.]))[:3]

    def houding(self, n, i):
        k = ('houding', n, i)
        if k in self.C:
            return self.C[k]
        m, t = self.l[n], i / FPS
        p = self.ruw(n, i)
        if 'slap' in m.get('dan', {}) and t >= m['dan'].get('van', 0):
            if ('slap', n) not in self.C:
                self.C['slap', n] = Vl.Slap(self, n, wrd)
            p = self.C['slap', n].houding(i)
        if 'L' in p:
            for van, tot, hand, doel in m.get('raak', []):
                rand = .32
                w = Hd.zacht((t - van + rand) / rand) * Hd.zacht((tot + rand - t) / rand)
                if w > 0:
                    k_ = MAAT.get(m.get('uitrusting'), 1.)
                    P, wijst = self.wereldpunt(doel, i), None
                    if isinstance(doel, dict):
                        wijst = doel.get('wijst')
                        if 'lid' in doel and 'lig' in self.l[doel['lid']] and not isinstance(doel['punt'], str) and doel.get('plat', True):
                            wijst = wijst or (0, 1, -.22)                      # plat erop: de pols iets hoger en verder terug dan het punt zelf
                            P = P + np.array([0, .10, .035])
                    eigen = np.linalg.inv(self.plek(n, i) @ zet(*p['pos']) @ rot('z', p['draai']))
                    q = eigen @ np.array([*P, 1.])
                    if wijst:
                        wijst = [wrd(x, i / FPS) for x in wijst]
                        d = eigen[:3, :3] @ np.array([wijst[0], -wijst[1], wijst[2]], float)
                        p['h' + hand] = (*(d / np.linalg.norm(d)), w)
                    q = q[:3] / k_ / np.array([p['rek'] ** -.5, p['rek'] ** -.5, p['rek']])
                    p[hand] = tuple(a + (b - a) * w for a, b in zip(p[hand], q))
            for van, tot, hand, r in m.get('draagt', []):
                if van <= t < tot:
                    p['gsm'], p['grot'] = hand, tuple(wrd(r.get('r' + a, 0), t) for a in 'xyz')
            p = self.mond(m, Hd.veilige_armen(p) if not m.get('lig') else p, t)
            p.pop('golf', None)
        self.C[k] = p
        return p

    def camera(self, laag, t):
        c = laag['camera']
        if not self.piste:
            return c
        k = ('camera', round(t * FPS))
        if k not in self.C:
            self.C[k] = {a: _rond(b) for a, b in self.piste.camera(c, self, t).items()}
        return self.C[k]


class Stuif:
    """Losse sneeuw die op afgesproken momenten opspat; vliegt net als de sneeuw van de ski's (skien.py)."""
    sneeuw = Sk.Baan.sneeuw

    def __init__(self, L, G):
        self.piste, R = G.piste, []
        for k, s in enumerate(L):
            g = np.random.default_rng(700 + k)
            sp, mt, n = s.get('sprei', 1.), s.get('maat', 1.), int(s.get('n', 40))
            for j in range(n):
                t = s['t'] + s.get('duur', 0.) * (j + g.random()) / n
                p = [wrd(q, t) for q in s.get('plek', (0, 0, 0))]
                if 'volg' in s:
                    M = G.plek(s['volg'], int(t * FPS))
                    b = M @ np.array([0, 0, s.get('punt', .9), 1.])
                    p = [p[0] + b[0], p[1] - b[1], max(p[2] + b[2], G.piste.hoogte(-b[1])) - G.piste.hoogte(p[1] - b[1])]
                v = np.array([wrd(q, t) for q in s.get('v', (0, 0, 2.))], float) * (1, -1, 1) * g.uniform(.5, 1.15) + g.normal(0, .9 * sp, 3)
                p = np.array([p[0], -p[1], p[2] + G.piste.hoogte(p[1])]) + g.normal(0, .10 * sp, 3)
                for soort in ((0, 1) if s.get('vlok', True) else (0,)):
                    w = v * (1.3 if soort else 1.) + (g.normal(0, .5 * sp, 3) if soort else 0)
                    R.append((t, *p, *w, soort, g.uniform(.8, 1.7) * s.get('leven', 1.), g.uniform(.12, .24) * mt if soort == 0 else g.uniform(.012, .034), float(g.random() > .6)))
        self.D = np.array(R, np.float32).reshape(-1, 11)


def besneeuw(a, w, zaad=3):
    """Plakt sneeuw op een getekende figuur (BGRA): bij een kleine w vlekken, bij 1 bijna alles; ogen, mond en inktlijnen blijven te zien."""
    if w <= .01:
        return a
    h, b = a.shape[:2]
    g = np.random.default_rng(zaad)
    r = cv2.resize(g.standard_normal((26, 26)).astype(np.float32), (b, h), interpolation=cv2.INTER_CUBIC)
    r2 = cv2.resize(g.standard_normal((90, 90)).astype(np.float32), (b, h), interpolation=cv2.INTER_CUBIC)
    m = np.clip((r * .5 + r2 * .22 - (1.15 - 2.6 * w)) * 5, 0, 1) * min(1, w * 1.6)
    c = a[..., :3]
    L = c @ np.array((.114, .587, .299), np.float32) / 255
    if w < .8:                                                                                    # zijn gezicht blijft herkenbaar: op huid plakt bijna niets
        b_, g_, r_ = c[..., 0], c[..., 1], c[..., 2]
        huid = np.clip((r_ - 120) / 40, 0, 1) * np.clip((r_ - g_ - 28) / 16, 0, 1) * np.clip((g_ - b_ - 4) / 14, 0, 1) * np.clip((b_ - 52) / 24, 0, 1)
        m = m * (1 - .92 * np.clip(cv2.GaussianBlur(huid, (0, 0), max(1., .008 * h)) * 1.5, 0, 1))
    m = m * np.clip((L - .10) / .10, 0, 1) * np.clip((.93 - L) / .06, .55, 1) * .95                 # inkt en oogwit blijven staan
    zacht_ = cv2.GaussianBlur(L, (0, 0), max(1., .004 * h))
    u = np.clip(.50 + .75 * zacht_, 0, 1)[..., None]
    sn = np.array((222, 186, 158), np.float32) * (1 - u) + np.array((252, 252, 252), np.float32) * u
    uit = a.copy()
    uit[..., :3] = c * (1 - m[..., None]) + sn * m[..., None]
    return uit


def _rond(v):
    if isinstance(v, (tuple, list)):
        return [_rond(x) for x in v]
    return round(float(v), 3) if isinstance(v, (int, float, np.floating)) and not isinstance(v, bool) else v


def opdrachten(G, laag, t, schaal, W, H, cache, samples):
    """Welke tekeningen er op tijd t nodig zijn: [(naam, opdracht), ...]."""
    i, uit = int(t * FPS + 1e-6), []
    c = G.camera(laag, t)
    for n, m in laag['leden'].items():
        if t < m.get('van', 0) or t >= m.get('tot', 1e9):
            continue
        p = {k: _rond(v) for k, v in sorted(G.houding(n, i).items())}
        o = dict(houding=p, uitrusting=m['uitrusting'], M=[[round(float(x), 4) for x in r] for r in G.plek(n, i)], oog=c['oog'], doel=c['doel'], hoogte=c['hoogte'],
                 W=int(round(W * schaal)), H=int(round(H * schaal)), lijn=round(schaal * c.get('lijn', .95), 3), samples=samples, v=VERSIE.get((m.get('vorm') or {}).get('toon') or m['uitrusting'], 6))
        if m.get('alleen'):
            o['alleen'] = m['alleen']
        o['uit'] = os.path.join(cache, 'g' + hashlib.sha1(json.dumps(o, sort_keys=True).encode()).hexdigest()[:20])
        uit.append((n, o))
    return uit


def camera(o):
    """Wereld naar beeldpunten: (basis 3x3, oog, brandpunt in beeldpunten)."""
    oog, doel = np.array([o['oog'][0], -o['oog'][1], o['oog'][2]], float), np.array([o['doel'][0], -o['doel'][1], o['doel'][2]], float)
    z = doel - oog
    d = np.linalg.norm(z)
    z /= d
    x = np.cross(z, (0, 0, 1.))
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z]), oog, o['H'] * d / o['hoogte']


def raakschaduw(al, z, achter, sch):
    """Zachte schaduw van een figuur op wat vlak erachter ligt (0..1): zo rust een hand of een ding echt op iets. sch = beeldhoogte."""
    h, w = al.shape
    k = 4
    a = cv2.resize(al, (max(1, w // k), max(1, h // k)), interpolation=cv2.INTER_AREA)
    zz = cv2.resize(np.where(z < 1e5, z, 0) * al, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
    s, d = .0085 * sch / k, .006 * sch / k
    M = np.float32([[1, 0, .6 * d], [0, 1, d]])
    a, zz = (cv2.warpAffine(cv2.GaussianBlur(q, (0, 0), s), M, (q.shape[1], q.shape[0])) for q in (a, zz))
    a, zz = (cv2.resize(q, (w, h)) for q in (a, zz))
    gat = achter - zz / np.maximum(a, 1e-3)
    return np.clip(a * 1.5, 0, 1) * np.clip(1 - (gat - .06) / .24, 0, 1) * (gat > -.12) * (achter < 1e5)


def beeld(leden, t=0., zon=(-.55, -.18), piste=None):
    """Alle leden in één plaatje (voorvermenigvuldigd BGRA, float32) met de schaduw op de grond (0..1) en de linkerbovenhoek."""
    L = []
    for m, o in leden:
        with open(o['uit'] + '.json') as f:
            info = json.load(f)
        if not info:
            continue
        a = cv2.imread(o['uit'] + '.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
        z = cv2.imread(o['uit'] + '.z.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 2000.
        B_, oog_, _ = camera(o)
        ver = float(B_[2] @ (np.array(o['M'], float)[:3, 3] - oog_))
        if ver > 28:                                                                            # het dieptebeeld loopt tot 30 m: verder weg telt de plek van de figuur zelf
            z[(z == 0) & (a[..., 3] > 128)] = ver
        z[z == 0] = 1e6
        if 'wit' in m:
            a = besneeuw(a, wrd(m['wit'], t))
        L.append((m, o, info['x0'], info['y0'], a, z))
    if not L:
        return None
    W, H = L[0][1]['W'], L[0][1]['H']
    kleur, diep, schaduw = np.zeros((H, W, 4), np.float32), np.full((H, W), 1e6, np.float32), np.zeros((H // 4 + 1, W // 4 + 1), np.float32)
    B, oog, f = camera(L[0][1])
    x0, y0, x1, y1 = W, H, 0, 0
    for m, o, x, y, a, z in L:
        h, w = z.shape
        echt = z < 1e5
        zz = np.where(echt, z, 0)
        yy, xx = np.mgrid[y:y + h, x:x + w].astype(np.float32)
        P = oog[:, None, None] + zz * ((xx - W / 2) / f * B[0][:, None, None] + (yy - H / 2) / f * B[1][:, None, None] + B[2][:, None, None])
        al = a[..., 3:] / 255
        grond = wrd(m.get('grond', 0), t) if piste is None else piste.hoogte(-P[1])      # op de piste volgt de grond de helling
        if m.get('vloer', True):                                               # wat onder de sneeuw zit, zie je niet
            weg = echt & (P[2] < grond + .004)
            for y0, _, _ in (piste.s.get('schans', ()) if piste is not None else ()):         # wie nog achter de schans zit, verdwijnt achter de rand
                if -oog[1] > y0:
                    q = (y0 + oog[1]) / np.minimum(-P[1] + oog[1], -1e-3)
                    weg |= echt & (-P[1] < y0 - .05) & (oog[2] + q * (P[2] - oog[2]) < piste.hoogte(y0))
            if weg.any():
                weg |= (cv2.dilate(weg.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0) & ~echt
                al = al * (1 - cv2.GaussianBlur(cv2.dilate(weg.astype(np.float32), np.ones((3, 3))), (0, 0), .8))[..., None]
        if m.get('schaduw', True):
            q = echt & (P[2] > grond - .02)
            s = 3
            gx, gy, gz = (P[k][::s, ::s][q[::s, ::s]] for k in range(3))
            g_ = grond if piste is None else grond[::s, ::s][q[::s, ::s]]
            gx, gy = gx - zon[0] * (gz - g_), gy - zon[1] * (gz - g_)                              # langs de zonnestraal naar de grond
            v = np.stack([gx, gy, np.full_like(gx, grond) if piste is None else piste.hoogte(-gy)]) - oog[:, None]
            c = B @ v
            u_, v_ = ((c[0] / c[2] * f + W / 2) / 4).astype(int), ((c[1] / c[2] * f + H / 2) / 4).astype(int)
            g = (u_ >= 0) & (v_ >= 0) & (u_ < schaduw.shape[1]) & (v_ < schaduw.shape[0])
            schaduw[v_[g], u_[g]] = 1
        z = z - m.get('voor', 0)
        rand = np.where(echt, z, 1e6)
        rand = np.where(echt, z, cv2.erode(rand, np.ones((9, 9), np.uint8)))   # de inktrand hoort bij de figuur
        s_ = np.s_[y:y + h, x:x + w]
        k, d = kleur[s_], diep[s_]
        v = np.concatenate([a[..., :3] * al, al * 255], 2)
        voor = (rand <= d)[..., None]
        ka = k[..., 3:] / 255
        if (d < 1e5).any():                                                    # schaduw op elkaar, waar ze elkaar bijna raken
            kleurtje = np.array((.62, .74, .78), np.float32)                   # sterkte per kleur (BGR): donkerder en iets blauwer
            k = k.copy()
            k[..., :3] *= 1 - .52 * kleurtje * raakschaduw(np.where(voor[..., 0], al[..., 0], 0), rand, d, H)[..., None]
            v[..., :3] *= 1 - .52 * kleurtje * raakschaduw(np.where(voor[..., 0], 0, ka[..., 0]), d, rand, H)[..., None]
        kleur[s_] = np.where(voor, v + k * (1 - al), k + v * (1 - ka))
        diep[s_] = np.where((al[..., 0] > .5) & (rand < d), rand, d)
        x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x + w), max(y1, y + h)
    schaduw = cv2.GaussianBlur(cv2.morphologyEx(schaduw, cv2.MORPH_CLOSE, np.ones((5, 5))), (0, 0), 3.2 * W / 1080)
    return kleur, cv2.resize(schaduw, (W, H)), (x0, y0, x1, y1), diep
