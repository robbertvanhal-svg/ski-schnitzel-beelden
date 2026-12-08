"""Onkel Wiener als geanimeerd figuur (gedeeld door weerbericht.py en vertelt.py).

- Mond: klankvormen (visemen) per letter, getimed op de woordtijden van de stem en afgeremd door het volume.
  Vier getekende monden (dicht, oo, open, lach) worden vrij gemengd, dus ook tussenvormen.
- Hoofd: kantelt los van de romp, wisselt per zin van houding en beweegt mee op klemtonen.
- Veer op de hoed wiegt, ogen knipperen (soms dubbel), adem, opkomst met doorvering, sprongetje bij Tschüss.
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ORDER = ['dicht', 'oo', 'open', 'lach']
#            dicht  oo   open  lach
VIS = {'M': (1.0, 0.0, 0.0, 0.0), 'F': (0.8, 0.2, 0.0, 0.0), 'O': (0.1, 0.8, 0.1, 0.0), 'U': (0.45, 0.55, 0.0, 0.0),
       'A': (0.0, 0.0, 0.85, 0.15), 'E': (0.1, 0.0, 0.55, 0.35), 'I': (0.2, 0.0, 0.2, 0.6), 'C': (0.5, 0.0, 0.3, 0.2)}
KLINKER = set('AEIO')
MEER = [('tsch', 'U'), ('sch', 'U'), ('eu', 'OI'), ('äu', 'OI'), ('ei', 'AI'), ('ai', 'AI'), ('ij', 'AI'), ('ie', 'I'),
        ('au', 'AO'), ('ou', 'AO'), ('oe', 'O'), ('ui', 'AO'), ('aa', 'A'), ('ee', 'E'), ('oo', 'O'), ('uu', 'O'),
        ('ch', 'C'), ('ck', 'C'), ('pf', 'MF'), ('ph', 'F'), ('qu', 'CU')]
LOS = {**{c: 'M' for c in 'mbp'}, **{c: 'F' for c in 'fv'}, **{c: 'O' for c in 'oöuü'}, 'w': 'U', 'a': 'A', 'ä': 'E',
       'e': 'E', 'é': 'E', 'è': 'E', 'ë': 'E', 'i': 'I', 'ï': 'I', 'j': 'I', 'y': 'I'}

def visemen(woord):
    """'Schnee' -> ['U', 'C', 'E']"""
    w = woord.lower(); uit = []; i = 0
    while i < len(w):
        for k, v in MEER:
            if w.startswith(k, i): uit += list(v); i += len(k); break
        else:
            c = w[i]; i += 1
            if c in LOS: uit.append(LOS[c])
            elif c.isalpha() or c == 'ß': uit.append('C')
            elif c.isdigit(): uit += ['C', 'A']
    out = []
    for v in uit:                                              # dubbele medeklinkers samenvoegen
        if not (out and out[-1] == v and v not in KLINKER): out.append(v)
    return out or ['C', 'A']

def woorden_uit_tekst(tekst, duur):
    """Zonder stem: verdeel de woorden gelijkmatig over de spreektijd."""
    ws = [w for w in tekst.replace('-', ' ').split() if any(ch.isalnum() for ch in w)]
    tot = sum(len(w) + 2 for w in ws) or 1; t = 0.0; uit = []
    for w in ws:
        d = duur * (len(w) + 2) / tot; uit.append((t, d * 0.9, w)); t += d
    return uit

def ease_back(u):
    if u >= 1: return 1.0
    if u <= 0: return 0.0
    c = 1.7; u -= 1
    return 1 + (c + 1) * u ** 3 + c * u ** 2

class Onkel:
    def __init__(self, parts, fps, starts, talk, teksten, env=None, woorden=None, sc=0.97, seed=11):
        """starts/talk: begin en spreekduur per scene; env: volume per frame per scene (0-1) of None;
        woorden: per scene [(start, duur, woord)] vanaf het begin van de (ingekorte) stem, of None."""
        self.fps, self.starts, self.talk, self.sc = fps, starts, talk, sc
        self.env = env; self.ns = len(starts)
        kop = {n: Image.open(os.path.join(parts, f'kop_{n}.png')).convert('RGBA') for n in ORDER}
        fm = Image.new('L', kop['dicht'].size, 0)
        ImageDraw.Draw(fm).ellipse([395 - 130, 205 - 130, 395 + 130, 205 + 150], fill=255)
        fm = fm.filter(ImageFilter.GaussianBlur(18))
        self.faces = []
        for n in ORDER:
            b = kop['dicht'].copy()
            b.paste(kop[n], (0, 0), Image.composite(fm, Image.new('L', fm.size, 0), kop[n].getchannel('A')))
            self.faces.append(np.array(b, dtype=np.float32))
        self.faces = np.stack(self.faces)
        mm = Image.new('L', kop['dicht'].size, 0)                       # alleen mond en kin volgen de klanken
        ImageDraw.Draw(mm).ellipse([395 - 82, 226, 395 + 82, 318], fill=255)
        self.mondmasker = np.array(mm.filter(ImageFilter.GaussianBlur(11)), dtype=np.float32)[:, :, None] / 255.0
        self.expr = np.array([1, 0, 0, 0], dtype=np.float32)            # ogen en wenkbrauwen: trage uitdrukking
        self.FH, self.FW = self.faces.shape[1:3]
        self.neck = (395 * sc, 330 * sc)
        self.eyes = []
        for (x0, y0, x1, y1) in [(322, 148, 382, 186), (416, 148, 482, 188)]:
            m = Image.new('L', (x1 - x0, y1 - y0), 0)
            ImageDraw.Draw(m).ellipse([3, 3, x1 - x0 - 4, y1 - y0 - 4], fill=255)
            self.eyes.append(((x0, y0, x1, y1), np.array(m.filter(ImageFilter.GaussianBlur(5)), dtype=np.float32)[:, :, None] / 255.0))
        self._cache = {}
        # klanktijdlijn per scene: [(t0, t1, gewichten, is_klinker)]
        self.lijn = []
        for k in range(self.ns):
            ws = (woorden[k] if woorden and woorden[k] else None) or woorden_uit_tekst(teksten[k], talk[k])
            seg = []
            for (t0, d, w) in ws:
                vs = visemen(w); gew = [2.2 if v in KLINKER else (1.0 if v in 'MFU' else 0.6) for v in vs]; tot = sum(gew); t = t0
                for v, g in zip(vs, gew):
                    dd = d * g / tot; seg.append((t, t + dd, np.array(VIS[v], dtype=np.float32), v in KLINKER)); t += dd
            self.lijn.append(seg)
        self.w = np.array([1, 0, 0, 0], dtype=np.float32); self.amp = 0.0
        rng = random.Random(seed); self.blinks = []; t = 1.4; eind = starts[-1] + talk[-1] + 5
        while t < eind:
            self.blinks.append(t)
            if rng.random() < 0.25: self.blinks.append(t + 0.24)       # dubbel knipperen
            t += rng.uniform(2.4, 5.0)
        self.pose = [0.0] + [rng.choice([-1, 1]) * rng.uniform(1.2, 2.4) for _ in range(self.ns)]
        for k in range(2, len(self.pose)):                              # elke zin een andere kant op
            if self.pose[k] * self.pose[k - 1] > 0: self.pose[k] = -self.pose[k]

    # ---------- mond
    def _mond(self, seg, ts, lach_in_rust):
        pratend = ts < self.talk[seg]
        if self.env is not None:
            fi = int((ts - 0.02) * self.fps); e = self.env[seg]
            ruw = e[fi] if 0 <= fi < len(e) else 0.0
        else:
            ruw = 0.7 if pratend else 0.0
        self.amp = ruw if ruw > self.amp else self.amp * 0.6 + ruw * 0.4
        rust = np.array([0.15, 0, 0, 0.85] if (lach_in_rust and not pratend) else [1, 0, 0, 0], dtype=np.float32)
        doel = rust
        tl = ts + 0.045                                                 # mond loopt een fractie voor op het geluid
        for (t0, t1, vw, klinker) in self.lijn[seg]:
            if t0 <= tl < t1:
                a = min(1.0, self.amp * 1.9)
                g = (0.6 + 0.4 * a) if klinker else 1.0                # zachte klinker = minder ver open
                doel = np.array([1, 0, 0, 0], dtype=np.float32) * (1 - g) + vw * g
                break
        else:
            if pratend and self.amp > 0.25:                             # geluid buiten de woordtijden: volg het volume
                a = min(1.0, self.amp * 1.5); doel = np.array([1 - a, 0, a * 0.7, a * 0.3], dtype=np.float32)
        self.w += (doel - self.w) * (0.78 if pratend else 0.3)
        return self.w

    def _meng(self, w, stap):
        key = (stap,) + tuple(int(round(float(x) * stap)) for x in w)
        arr = self._cache.get(key)
        if arr is None:
            ww = np.array(key[1:], dtype=np.float32); ww = ww / max(1e-6, ww.sum())
            arr = np.tensordot(ww, self.faces, axes=1)
            if len(self._cache) > 160: self._cache.clear()
            self._cache[key] = arr
        return arr

    def _gezicht(self, w, knipper):
        self.expr += (w - self.expr) * 0.07
        m = self.mondmasker
        arr = self._meng(self.expr, 10) * (1 - m) + self._meng(w, 12) * m
        if knipper > 0.02:
            kk = min(0.8, knipper)
            for (x0, y0, x1, y1), msk in self.eyes:
                band = arr[y0:y1, x0:x1]; h = band.shape[0]
                sy = np.clip(np.arange(h, dtype=np.float32) * (1 - 0.8 * kk) + 4 * kk, 0, h - 1)
                lo = np.floor(sy).astype(int); hi = np.clip(lo + 1, 0, h - 1); f = (sy - lo)[:, None, None]
                a_ = msk * kk
                arr[y0:y1, x0:x1] = band * (1 - a_) + (band[lo] * (1 - f) + band[hi] * f) * a_
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')

    # ---------- vervorming: hoofd kantelt boven de kraag, veer wiegt
    def _vervorm(self, im, kantel, veer):
        W, H = im.size; mesh = []
        NY, stap = 318, 14; tg = math.tan(math.radians(kantel))
        def s(y):                                                       # verschuiving van rij y (zacht rond de kraag)
            if y >= NY: return 0.0
            d = NY - y; return tg * d * min(1.0, d / 60.0)
        for y0 in range(0, H, stap):
            y1 = min(H, y0 + stap)
            mesh.append(((0, y0, W, y1), (-s(y0), y0, -s(y1), y1, W - s(y1), y1, W - s(y0), y0)))
        im = im.transform((W, H), Image.MESH, mesh, Image.BICUBIC)
        if abs(veer) > 0.05:
            bx0, by0, bx1, by1 = 120, 0, 340, 130; px, py = 332, 102; nx, ny = 11, 7
            sn, cs = math.sin(math.radians(veer)), math.cos(math.radians(veer))
            def bron(x, y):
                wgt = max(0.0, min(1.0, (328 - x) / 70.0)) * max(0.0, min(1.0, math.hypot(x - px, y - py) / 130.0))
                if x <= bx0 or y >= by1 or x >= bx1: wgt = 0.0
                dx, dy = x - px, y - py
                rx, ry = px + dx * cs + dy * sn, py - dx * sn + dy * cs     # omgekeerde draaiing
                return x + (rx - x) * wgt, y + (ry - y) * wgt
            box = im.crop((bx0, by0, bx1, by1)); m2 = []
            for i in range(nx):
                for j in range(ny):
                    xa, xb = bx0 + (bx1 - bx0) * i / nx, bx0 + (bx1 - bx0) * (i + 1) / nx
                    ya, yb = by0 + (by1 - by0) * j / ny, by0 + (by1 - by0) * (j + 1) / ny
                    q = []
                    for (x, y) in ((xa, ya), (xa, yb), (xb, yb), (xb, ya)):
                        sx, sy = bron(x, y); q += [sx - bx0, sy - by0]
                    m2.append(((int(xa - bx0), int(ya - by0), int(xb - bx0), int(yb - by0)), tuple(q)))
            im.paste(box.transform(box.size, Image.MESH, m2, Image.BICUBIC), (bx0, by0))
        return im

    # ---------- een frame
    def teken(self, t, seg, ts, lach_in_rust=False, kijk=0.0):
        """Geeft (RGBA-beeld, dx, dy). kijk: extra kanteling richting de kaart (graden)."""
        w = self._mond(seg, ts, lach_in_rust)
        bk = 0.0
        for b in self.blinks:
            if 0 <= t - b < 0.15: bk = math.sin((t - b) / 0.15 * math.pi)
        laatste = seg == self.ns - 1
        u = min(1.0, ts / 0.55); u = u * u * (3 - 2 * u)
        kantel = self.pose[seg] * (1 - u) + self.pose[seg + 1] * u       # per zin een andere houding
        kantel += 0.7 * math.sin(t * 0.53 + 1.0) + 1.3 * self.amp * math.sin(t * 3.1) + kijk
        veer = 3.0 * math.sin(t * 1.7) + 1.6 * math.sin(t * 4.1 + 1.0) + 5.0 * math.exp(-3 * ts) * math.sin(12 * ts)
        im = self._vervorm(self._gezicht(w, bk), kantel, veer)
        im = im.resize((int(self.FW * self.sc), int(self.FH * self.sc)), Image.LANCZOS)
        zwaai = 0.8 * math.sin(t * 0.72) + 0.3 * math.sin(t * 1.9 + 2.1) + kantel * 0.25
        im = im.rotate(zwaai, resample=Image.BICUBIC, center=self.neck)
        dy = 3.2 * math.sin(t * 1.15) + 1.4 * math.sin(t * 2.6 + 1.2) - 5.0 * self.amp
        if t < 0.9: dy += 520 * (1 - ease_back(t / 0.9))                # opkomst met doorvering
        if seg > 0 and ts < 0.6: dy += 7 * math.sin(ts / 0.6 * math.pi)  # knikje bij een nieuwe zin
        if laatste and ts > self.talk[seg] * 0.55:                       # vrolijk sprongetje bij Tschüss
            tj = ts - self.talk[seg] * 0.55; dy -= 16 * abs(math.sin(tj * 7)) * math.exp(-tj * 1.2)
        dx = 5 * math.sin(t * 0.47 + 0.6)
        return im, dx, dy


# ---------- volledig lichaam (stand "hut"): karakterblad vooraanzicht + pratend gezicht + wapperende sjaal
LICHAAM_UITLIJNING = dict(s=0.725, ox=265.5, oy=46.75)   # plaats van kop_*.png op lichaam_voor.png (template matching)
SJ = [(47, 82, 51, 255), (47, 82, 51, 255), (244, 231, 203, 255), (179, 38, 43, 255), (244, 231, 203, 255)]
SJ_DONKER = (34, 60, 38, 255)

def teken_sjaal(L, t, wind, s, ox, oy):
    """Groene sjaal met rode en crème strepen om de nek; de slip wappert naar rechts in de wind.
    Coördinaten in kop-pixels (zoals kop_*.png), via schaal s en offset ox/oy naar laag L."""
    S2 = 2
    big = Image.new('RGBA', (L.width * S2, L.height * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(big)
    def P(x, y): return ((ox + x * s) * S2, (oy + y * s) * S2)
    top = [P(300 + i * 10, 300 + 20 * math.sin(i / 19 * math.pi)) for i in range(20)]
    bot = [P(300 + i * 10, 350 + 26 * math.sin(i / 19 * math.pi)) for i in range(20)]
    g.polygon(top + bot[::-1], fill=SJ[0])
    g.line(bot, fill=SJ_DONKER, width=5 * S2, joint='curve'); g.line(top, fill=(78, 120, 82, 255), width=3 * S2, joint='curve')
    for k in range(1, 19): g.line([top[k], bot[k]], fill=(40, 70, 44, 255), width=2 * S2)
    for f in (0.33, 0.66):
        g.line([(a[0], a[1] + (b[1] - a[1]) * f) for a, b in zip(top, bot)], fill=SJ[3], width=4 * S2, joint='curve')
    kx, ky = 452, 356
    sw = 6 * math.sin(t * 3.1)
    hang = [P(kx - 4, ky + 6), P(kx + 26, ky + 2), P(kx + 40 + sw, ky + 66), P(kx + 14 + sw, ky + 72)]
    g.polygon(hang, fill=SJ[0]); g.line(hang + [hang[0]], fill=SJ_DONKER, width=3 * S2)
    g.line([P(kx + 8 + sw * 0.7, ky + 48), P(kx + 34 + sw * 0.7, ky + 44)], fill=SJ[3], width=7 * S2)
    n = 44; lengte = 330 * (0.85 + 0.15 * wind)
    mid, wid = [], []
    for i in range(n + 1):
        u = i / n
        mid.append((kx + 8 + u * lengte, ky - 6 - 40 * u + (4 + 30 * u) * math.sin(u * 5.5 - t * 8.5 * wind) + 5 * math.sin(t * 3.7 + u * 2)))
        wid.append(22 - 4 * u + 3 * math.sin(u * 5.5 - t * 8.5 * wind + 1.2))
    up, dn = [], []
    for i in range(n + 1):
        x0, y0 = mid[max(0, i - 1)]; x1, y1 = mid[min(n, i + 1)]
        dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy) or 1; nx, ny = -dy / l, dx / l
        up.append((mid[i][0] + nx * wid[i], mid[i][1] + ny * wid[i])); dn.append((mid[i][0] - nx * wid[i], mid[i][1] - ny * wid[i]))
    g.polygon([P(*q) for q in up + dn[::-1]], fill=SJ[0])
    for i in range(1, n):
        if math.sin(i / n * 5.5 - t * 8.5 * wind) < -0.4: g.line([P(*up[i]), P(*dn[i])], fill=(40, 70, 44, 255), width=4 * S2)
    for i in (13, 16, 27, 30, 40):
        g.line([P(*up[i]), P(*dn[i])], fill=SJ[3] if i in (16, 30) else SJ[2], width=9 * S2)
    g.line([P(*q) for q in up], fill=SJ_DONKER, width=3 * S2, joint='curve'); g.line([P(*q) for q in dn], fill=SJ_DONKER, width=3 * S2, joint='curve')
    g.ellipse([*P(kx - 30, ky - 26), *P(kx + 28, ky + 28)], fill=(40, 72, 45, 255), outline=SJ_DONKER, width=3 * S2)
    for f in range(6):
        x0_ = up[-1][0] + (dn[-1][0] - up[-1][0]) * (f + 0.5) / 6; y0 = up[-1][1] + (dn[-1][1] - up[-1][1]) * (f + 0.5) / 6
        g.line([P(x0_, y0), P(x0_ + 20 + 5 * math.sin(t * 12 + f), y0 + 7 * math.sin(t * 10 + f * 1.7))], fill=SJ[3], width=3 * S2)
    L.alpha_composite(big.resize(L.size, Image.LANCZOS))

class OnkelLichaam(Onkel):
    """Onkel Wiener van top tot teen. Zelfde mond, ogen en timing als Onkel; het gezicht wordt op het lichaam gezet."""
    def __init__(self, parts, fps, starts, talk, teksten, hoogte=1150, sjaal=True, **kw):
        super().__init__(parts, fps, starts, talk, teksten, sc=1.0, **kw)
        body = Image.open(os.path.join(parts, 'lichaam_voor.png')).convert('RGBA')
        bb = body.getbbox(); pad = 420                                   # ruimte rechts voor de wapperende sjaal
        self.body = body.crop((bb[0] - 30, 0, bb[2] + pad, bb[3] + 4))
        al = LICHAAM_UITLIJNING; self.al = dict(s=al['s'], ox=al['ox'] - (bb[0] - 30), oy=al['oy'])
        self.bsc = hoogte / self.body.height; self.sjaal = sjaal
        self.voet_x = (30 + (bb[2] - bb[0]) / 2) * self.bsc               # voeten-midden, in schermpixels vanaf links van het beeld
        fm = Image.new('L', (self.FW, self.FH), 0)
        ImageDraw.Draw(fm).ellipse([395 - 118, 205 - 112, 395 + 118, 205 + 140], fill=255)
        self.gezichtmasker = fm.filter(ImageFilter.GaussianBlur(16))

    def teken(self, t, seg, ts, lach_in_rust=False, wind=1.0):
        """Geeft (RGBA-beeld, voet_x, onderkant) : plak het beeld zo dat (voet_x, beeldhoogte) op de grond staat."""
        w = self._mond(seg, ts, lach_in_rust)
        bk = 0.0
        for b in self.blinks:
            if 0 <= t - b < 0.15: bk = math.sin((t - b) / 0.15 * math.pi)
        gz = self._gezicht(w, bk)
        gz.putalpha(Image.composite(self.gezichtmasker, Image.new('L', gz.size, 0), gz.getchannel('A')))
        s = self.al['s']
        body = self.body.copy()
        body.alpha_composite(gz.resize((int(gz.width * s), int(gz.height * s)), Image.LANCZOS), (int(round(self.al['ox'])), int(round(self.al['oy']))))
        if self.sjaal: teken_sjaal(body, t, wind, s, self.al['ox'], self.al['oy'])
        bw, bh = int(body.width * self.bsc), int(body.height * self.bsc * (1 + 0.006 * math.sin(t * 1.2)))
        im = body.resize((bw, bh), Image.BILINEAR)
        # leunt tegen de wind in, wiegt mee met de zinnen, sprongetje bij Tschüss
        laatste = seg == self.ns - 1
        u = min(1.0, ts / 0.55); u = u * u * (3 - 2 * u)
        hoek = -1.0 - 0.8 * (wind - 1) + 0.35 * (self.pose[seg] * (1 - u) + self.pose[seg + 1] * u) + 0.5 * math.sin(t * 0.8) + 0.6 * self.amp * math.sin(t * 3.1)
        im = im.rotate(hoek, resample=Image.BICUBIC, center=(self.voet_x, bh))
        dy = 0.0
        if t < 0.9: dy += 160 * (1 - ease_back(t / 0.9))
        if laatste and ts > self.talk[seg] * 0.55:
            tj = ts - self.talk[seg] * 0.55; dy -= 22 * abs(math.sin(tj * 7)) * math.exp(-tj * 1.2)
        return im, self.voet_x, dy
