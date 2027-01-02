"""Tekenwerk in de stijl van de films: lagen plakken, letters, borden, sneeuw, zon en de look van oud filmmateriaal.

Kleuren zijn BGR (OpenCV), plekken zijn beeldpunten. Alle tekenfuncties werken direct op `fr`.
"""
import json
import math
import os
import re

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
BEELDEN = os.path.join(HIER, 'beelden')
FONTS = os.environ.get('STUDIO_FONTS') or os.path.join(HIER, '..', 'onkel-wiener', 'fonts')
SLAB, GOTISCH, TEKST = 'AlfaSlabOne-Regular.ttf', 'GrenzeGotisch.ttf', 'Alegreya.ttf'
INKT = (20, 24, 44)
KLEUR = dict(rood=(238, 62, 44), geel=(250, 206, 70), creme=(255, 246, 222), groen=(52, 130, 70), blauw=(60, 110, 190),
             inkt=(60, 48, 44), wit=(255, 252, 244))     # letterkleuren in RGB
_cache = {}


def onthoud(sleutel, maak):
    if sleutel not in _cache:
        _cache[sleutel] = maak()
    return _cache[sleutel]


def lees(pad):
    """Beeld als BGR, of als voorvermenigvuldigd BGRA wanneer het doorzichtig is."""
    im = cv2.imread(pad, -1)
    if im is None:
        raise SystemExit(f'Beeld niet gevonden of niet leesbaar: {pad}')
    if im.ndim == 2:
        im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    if im.shape[2] == 4:
        im = im.astype(np.float32)
        im[..., :3] *= im[..., 3:] / 255
        im = im.astype(np.uint8)
    return im


def over(fr, laag, M, op=1.):
    """Voorvermenigvuldigde BGRA-laag met matrix M (2x3) op fr leggen; alleen het geraakte vak wordt berekend."""
    H, W = fr.shape[:2]
    h, w = laag.shape[:2]
    q = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], float) @ M.T
    x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0)
    x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int), (W, H))
    if x1 <= x0 or y1 <= y0:
        return
    K = M.astype(float).copy()
    K[0, 2] -= x0
    K[1, 2] -= y0
    klein = abs(np.linalg.det(M[:, :2])) < .5
    if klein:      # eerst halveren, anders gaan de inktlijnen kartelen
        k = max(.05, math.sqrt(abs(np.linalg.det(M[:, :2]))))
        laag = cv2.resize(laag, (max(1, int(w * k)), max(1, int(h * k))), interpolation=cv2.INTER_AREA)
        K[:, 0] *= w / laag.shape[1]
        K[:, 1] *= h / laag.shape[0]
    g = cv2.warpAffine(laag, K, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)
    if op < 1:
        g = (g * max(0, op)).astype(np.uint8)
    r = fr[y0:y1, x0:x1]
    a = 255 - g[..., 3]
    r[:] = cv2.add(cv2.multiply(r, cv2.merge([a, a, a]), scale=1 / 255), cv2.cvtColor(g, cv2.COLOR_BGRA2BGR))


def leg(fr, laag, anker, x, y, z=1., draai=0., spiegel=False, op=1., pers=0.):
    """Laag met ankerpunt (in de laag) op (x, y); z = schaal, draai in graden tegen de klok in."""
    a = math.radians(draai)
    c, s = math.cos(a) * z, math.sin(a) * z
    R = np.array([[c, s], [-s, c]]) @ np.diag([-1 if spiegel else 1, 1])
    if pers:                     # ingedrukt (> 0) of uitgerekt (< 0), de voeten blijven staan
        R = np.diag([1 + .55 * pers, 1 - pers]) @ R
    over(fr, laag, np.hstack([R, (np.array([x, y]) - R @ np.array(anker, float))[:, None]]), op)


def plak(fr, laag, x, y, z=1., draai=0., op=1.):
    leg(fr, laag, (laag.shape[1] / 2, laag.shape[0] / 2), x, y, z, draai, op=op)


# ---------- achtergrond
def achtergrond(W, H, naam, zoom=1., x=.5, y=.5, wazig=0.):
    """Decor vult het hele beeld; (x, y) is het punt van het decor dat in het midden komt."""
    pad = os.path.join(BEELDEN, 'achtergronden', naam + '.jpg')
    if not os.path.exists(pad):
        pad = naam     # eigen beeld
    l = onthoud(('bg', naam), lambda: lees(pad)[..., :3])
    if wazig:
        l = onthoud(('bgw', naam, wazig), lambda: cv2.GaussianBlur(l, (0, 0), wazig * l.shape[1] / W))
    h, w = l.shape[:2]
    k = max(W / w, H / h) * max(1., zoom)
    bx, by = min(max(x * w * k, W / 2), w * k - W / 2), min(max(y * h * k, H / 2), h * k - H / 2)
    M = np.array([[k, 0, W / 2 - bx], [0, k, H / 2 - by]])
    return cv2.warpAffine(l, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def decor_plek(W, H, naam, zoom=1., x=.5, y=.5):
    """Functie die een punt van de decortekening (0-1) omrekent naar het beeld van achtergrond(); .k = breedte van het decor in beeldpunten."""
    h, w = onthoud(('bg', naam), lambda: None).shape[:2]
    k = max(W / w, H / h) * max(1., zoom)
    bx, by = min(max(x * w * k, W / 2), w * k - W / 2), min(max(y * h * k, H / 2), h * k - H / 2)
    def plek(px, py):
        return px * w * k + W / 2 - bx, py * h * k + H / 2 - by
    plek.k = w * k
    return plek


def stralen(W, H, t=0., A=(34, 30, 150), B=(44, 60, 205)):
    """Draaiende stralenkrans als achtergrond."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    a, r = np.arctan2(y - H * .44, x - W / 2) + math.floor(t * 12) / 12 * .22, np.hypot(y - H * .44, x - W / 2) / H * 1.75
    w = np.clip(np.sin(a * 12) * 42 * np.maximum(r, .05) + .5, 0, 1)[..., None]
    c = np.array(A, np.float32) * (1 - w) + np.array(B, np.float32) * w
    return np.clip(c * (1.12 - .38 * r[..., None]), 0, 255).astype(np.uint8)


# ---------- letters en borden
def _voorvermenigvuldig(im):
    a = np.array(im).astype(np.float32)
    a[..., :3] *= a[..., 3:] / 255
    return a[..., [2, 1, 0, 3]].astype(np.uint8)


def letters(t, font, sz, kleur, rand=10, diep=12, golf=0):
    """Woorden met dikke inktrand en slagschaduw; kleur in RGB."""
    def maak():
        f = ImageFont.truetype(os.path.join(FONTS, font), sz)
        d = ImageDraw.Draw(Image.new('L', (8, 8)))
        plek = [d.textlength(t[:i], font=f) for i in range(len(t) + 1)]
        B = Image.new('L', (int(plek[-1] + 2 * sz), int(sz * 3)), 0)
        for i, c in enumerate(t):
            g = Image.new('L', B.size, 0)
            ImageDraw.Draw(g).text((sz + plek[i], sz * .7 + golf * math.sin(i * 1.7)), c, font=f, fill=255)
            B.paste(255, (0, 0), g)
        m = np.array(B)
        o = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rand + 1,) * 2)) if rand else m
        schaduw = o.copy()
        for i in range(1, diep + 1):
            schaduw = np.maximum(schaduw, np.roll(np.roll(o, i, 0), i // 2, 1))
        h, w = m.shape
        a = m[..., None] / 255.
        verloop = np.linspace(1.06, .86, h)[:, None, None] * np.array(kleur, np.float32)
        uit = np.dstack([np.array((44, 24, 20)) * (1 - a) + np.clip(verloop, 0, 255) * a, schaduw])
        ys, xs = np.where(schaduw > 0)
        uit = uit[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        return _voorvermenigvuldig(Image.fromarray(np.clip(uit, 0, 255).astype(np.uint8), 'RGBA'))
    return onthoud(('letters', t, font, sz, tuple(kleur), rand, diep, golf), maak)


_EENHEID = re.compile(r'(\d[\d.,]*)\s+(m²|m2|m³|m|km²|km|cm|mm|uur|u|min|s|°C|°|%|€|euro|liften|lift|pistes?|km/u|januari|februari|maart|april|mei|juni|juli|augustus|september|oktober|november|december|jan|feb|mrt|apr|aug|sep|okt|nov|dec)(?=\W|$)')


def _breek(stukken, f, breed):
    uit, r = [], ''
    for w in stukken:
        if r and f.getlength((r + ' ' + w).replace('\u00a0', ' ')) > breed:
            uit.append(r)
            r = w
        else:
            r = (r + ' ' + w).strip()
    uit.append(r)
    return uit


def regels(t, font, sz, breed):
    """Breekt tekst af op breedte; een \\n in de tekst blijft een nieuwe regel.
    Een getal blijft bij zijn eenheid ("2.426 m"), "·" blijft achter het woord ervoor, en regels worden zo gelijk
    mogelijk verdeeld (geen los woord op de laatste regel)."""
    f = ImageFont.truetype(os.path.join(FONTS, font), sz)
    uit = []
    for stuk in t.split('\n'):
        stuk = _EENHEID.sub(lambda m: m.group(1) + '\u00a0' + m.group(2), stuk)
        stuk = re.sub(r'\s+·\s*', '\u00a0· ', stuk)
        w = stuk.split(' ')
        w = [x for x in w if x]
        R = _breek(w, f, breed)
        if len(R) > 1:                       # gelijkmatiger: zo smal mogelijk met hetzelfde aantal regels
            b = breed
            while b > breed * .5:
                P = _breek(w, f, b * .96)
                if len(P) > len(R):
                    break
                R, b = P, b * .96
        uit += [re.sub(r'\s*·$', '', r.replace('\u00a0', ' ')) for r in R]      # geen losse · aan het eind
    return uit


GETAL = re.compile(r"(?<![\w.,:@#-])(\d{1,3}(?:[.,]\d{1,3})*) ((?!(?:en|of|tot|van|op|in|met|bij|om|is|zijn|was|de|het|een|naar|voor|dan|ook|aan|uit)\b)[a-zà-ÿ][\wà-ÿ-]{2,13})")


def bijeen(tekst, sz, breed):
    """Houdt in een ondertitel een getal en het woord erachter op één regel ("45 stappen", "2 dalafdalingen"), als dat past."""
    f = ImageFont.truetype(os.path.join(FONTS, TEKST), sz)
    return GETAL.sub(lambda m: m.group(1) + ('\u00a0' if f.getlength(m.group(0)) <= breed * .9 else ' ') + m.group(2), tekst)


def ondertitel_deel(tekst, sz, breed, voortgang, max_regels=2):
    """Een lange zin wordt na elkaar getoond, in stukken van hooguit max_regels regels; voortgang 0..1 kiest het stuk."""
    def maak():
        from itertools import combinations
        w = tekst.split()
        past = lambda s: len(regels(bijeen(s, sz, breed), TEKST, sz, breed)) <= max_regels
        if past(tekst):
            return [tekst]
        for n in range(2, 6):
            beste = None
            for c in combinations(range(2, len(w) - 1), n - 1) if len(w) < 40 else ():
                S = [' '.join(w[a:b]) for a, b in zip((0,) + c, c + (len(w),))]
                L = [len(x) for x in S]
                straf = max(L) / len(tekst) - .24 * sum(x[-1] in '.!?' for x in S[:-1]) - .10 * sum(x[-1] in ',:;' for x in S[:-1])
                straf += .12 * sum(x.split()[-1].lower() in KLEEF or x.split()[-1][0].isdigit() for x in S[:-1])
                straf += .14 * sum(bool(GETAL.search(a.split()[-1] + ' ' + b.split()[0])) for a, b in zip(S, S[1:]))      # "45 | stappen"
                straf += .18 * sum(a.split()[-1][:1].isupper() and a[-1].isalnum() and b[:1].isupper() for a, b in zip(S, S[1:]))     # namen heel laten
                straf += .25 * sum(x[-1] == '-' for x in S[:-1])      # een woord met een koppelteken niet over twee ondertitels
                if (beste is None or straf < beste[0]) and all(past(x) for x in S):
                    beste = (straf, S)
            if beste:
                return beste[1]
        return [tekst]
    S = onthoud(('ondertiteldelen', tekst, sz, int(breed), max_regels), maak)
    v, tot = max(0., min(.9999, voortgang)) * sum(len(x) for x in S), 0
    for x in S:
        tot += len(x)
        if v < tot:
            return x
    return S[-1]


# na deze woorden niet afbreken
KLEEF = {'de', 'het', 'een', 'en', 'of', 'in', 'op', 'van', 'bij', 'naar', 'met', 'te', 'uit', 'aan', 'zonder', 'voor', 'je', 'jouw', 'dus',
         'vanaf', 'tot', 'om', 'tussen', 'door', 'over', 'onder', 'boven', 'per', 'der', 'den', 'am', 'im', 'sankt', 'st.', 'is', 'zijn', 'zo', 'heel', 'half', 'dit', 'dat', 'die', 'deze', 'ook', 'nog', 'maar'}


def ondertitel(fr, tekst, sz, y, breed, x=None):
    """Ondertitel met een zachte donkere band erachter; y = onderkant van de laatste regel, x = midden."""
    x = fr.shape[1] / 2 if x is None else x
    R = regels(bijeen(tekst, sz, breed), TEKST, sz, breed)
    G = [letters(r, TEKST, sz, KLEUR['creme'], max(3, sz // 9), 3) for r in R]
    stap = sz * 1.22
    h, w = int(len(R) * stap + sz * .5), int(max(g.shape[1] for g in G) + sz * 1.1)
    def band():
        m = np.zeros((h + 2 * sz, w + 2 * sz), np.uint8)
        cv2.rectangle(m, (sz, sz), (sz + w, sz + h), 150, -1)
        m = cv2.GaussianBlur(m, (0, 0), sz * .3)
        return np.dstack([(m * (c / 255.)).astype(np.uint8) for c in (34, 20, 30)] + [m])
    b = onthoud(('band', h, w, sz), band)
    plak(fr, b, x, y - h / 2)
    for i, g in enumerate(G):
        plak(fr, g, x, y - h + sz * .25 + (i + .5) * stap)


def tekstballon(fr, tekst, sz, y, breed, x=None, punt=True, pop=1., hoogste=0):
    """De ondertitel op een papieren tekstballon, met dezelfde inktlijn als de kaartjes; punt = het puntje wijst naar Onkels mond (links boven).
    hoogste: zoveel regels passen er hooguit; een kortere zin hangt dan even hoog als een lange, dicht bij zijn mond, in plaats van bij zijn knieën."""
    x = fr.shape[1] / 2 if x is None else x
    R = regels(bijeen(tekst, sz, breed), TEKST, sz, breed)
    stap, f = sz * 1.16, ImageFont.truetype(os.path.join(FONTS, TEKST), sz)
    w, h = int(max(f.getlength(r) for r in R) + sz * 1.05), int(len(R) * stap + sz * .62)
    w = max(w, int(sz * 4.6))
    y -= max(0, hoogste - len(R)) * stap
    def maak():
        k, m = 2, int(sz * 1.3)                                        # dubbel zo groot getekend, dan zijn de lijnen glad
        W, H, l, r = w + 2 * m, h + 2 * m, max(5, sz // 11), int(sz * .55)
        def vlak(dik, dx=0, dy=0):
            im = Image.new('L', (W * k, H * k), 0)
            d = ImageDraw.Draw(im)
            o = np.array((m + dx, m + dy))
            d.rounded_rectangle([int(c * k) for c in (*(o - dik), *(o + (w + dik, h + dik)))], int((r + dik) * k), fill=255)
            if punt:
                q = np.array([(.10 * w, 2), (.10 * w + sz * .85, 2), (-.12 * sz, -sz * .86)]) + o
                c = q.mean(0)
                d.polygon([tuple(float(z) * k for z in p) for p in q], fill=255)
                if dik:                                                 # de inktlijn om het puntje
                    d.line([tuple(float(z) * k for z in p) for p in (q[0], q[2], q[1])], fill=255, width=int(2 * dik * k), joint='curve')
                    d.ellipse([float(z) * k for z in (q[2][0] - dik, q[2][1] - dik, q[2][0] + dik, q[2][1] + dik)], fill=255)
            return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255.
        schaduw = cv2.GaussianBlur(vlak(l, 5, 8), (0, 0), 5) * .38
        ink, wit = vlak(l), vlak(0)
        g = np.zeros((H, W, 3), np.float32)
        al = ink + (1 - ink) * schaduw
        g[:] = np.array(INKT, np.float32)
        g = g * ink[..., None]
        g = g * (1 - wit[..., None]) + np.array((226, 244, 250), np.float32) * wit[..., None]
        im = Image.new('L', (W * k, H * k), 0)
        d, F = ImageDraw.Draw(im), ImageFont.truetype(os.path.join(FONTS, TEKST), sz * k)
        for i, z in enumerate(R):
            d.text((W * k / 2, (m + sz * .31 + (i + .5) * stap) * k), z, font=F, fill=255, anchor='mm', stroke_width=1, stroke_fill=255)
        t = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)[..., None] / 255.
        g = g * (1 - t) + np.array((34, 38, 58), np.float32) * t
        return np.dstack([g, al * 255]).clip(0, 255).astype(np.uint8)
    g = onthoud(('ballon', tuple(R), w, h, sz, punt), maak)
    plak(fr, g, x, y - h / 2, pop)


def bord_regels(tekst, breed):
    """De regels waarin de tekst op een bord van deze breedte valt."""
    return regels(tekst, TEKST, int(breed * .062), breed - 2 * int(breed * .07)) if tekst else []


def op_een_regel(tekst, font, sz, breed, kleinst=.74):
    """Lettermaat waarbij de tekst net op één regel past; past dat pas onder kleinst x sz, dan gewoon sz (en dus twee regels)."""
    if not tekst or '\n' in tekst:
        return sz
    for k in range(sz, int(sz * kleinst) - 1, -1):
        if len(regels(tekst, font, k, breed)) == 1:
            return k
    return sz


def bord(kop, tekst, breed, stijl='papier', tag='', plat=False, klein=''):
    """Papieren of houten bord met kop en tekst; hoogte volgt uit de tekst. tag: een @naam, in het rood onderaan. plat: kop en tekst liever iets kleiner dan op
    twee regels, en altijd even hoog als een bord met gewone letters. klein: een kleine grijze regel onderaan, voor de bron. Geeft een laag terug."""
    def maak():
        sk, st, rand = int(breed * .098), int(breed * .062), int(breed * .07)
        hk, ht, sk0 = int(sk * 1.12), int(st * 1.32), sk
        if plat:
            sk, st = op_een_regel(kop, GOTISCH, sk, breed - 2.0 * rand), op_een_regel(tekst, TEKST, st, breed - 1.6 * rand)
        K = regels(kop, GOTISCH, sk, breed - (2.0 if plat else 2.6) * rand) if kop else []
        T = (regels(tekst, TEKST, st, breed - 1.6 * rand) if plat and tekst else bord_regels(tekst, breed)) + ([tag] if tag else [])
        balk = len(K) * hk + int(sk0 * .5) if K else 0
        ruit_h = int(breed * .04)
        hb = int(ht * .72) if klein and not plat else 0           # een plat bord blijft even hoog: de twee regels schuiven dan dichter bij elkaar
        h = balk + (len(T) * ht + hb + int(int(breed * .062) * 1.05) if T else 0) + ruit_h + 12
        g = np.zeros((h, breed, 3), np.float32)
        rng = np.random.default_rng(5)
        if stijl == 'hout':
            g[:] = (96, 150, 200)
            nerf = cv2.resize(rng.standard_normal((h // 5 + 2, 5)).astype(np.float32), (breed, h), interpolation=cv2.INTER_CUBIC)
            g += nerf[..., None] * np.array((9, 12, 14))
        else:
            g[:] = (226, 244, 250)
            vlek = cv2.resize(rng.standard_normal((h // 60 + 2, breed // 60 + 2)).astype(np.float32), (breed, h), interpolation=cv2.INTER_CUBIC)
            g += vlek[..., None] * np.array((3, 2.5, 2))
        g = np.clip(g, 0, 255).astype(np.uint8)
        if K:
            g[:balk] = (74, 112, 48) if stijl == 'papier' else (52, 84, 128)
            cv2.line(g, (0, balk), (breed, balk), INKT, 8)
        n = max(9, breed // max(1, ruit_h // 2) // 2 * 2 + 1)
        ruit = np.indices((2, n)).sum(0) % 2
        ruit = cv2.resize(ruit.astype(np.uint8), (breed, ruit_h), interpolation=cv2.INTER_NEAREST)[..., None]
        g[-ruit_h:] = np.where(ruit, (52, 48, 214), (240, 248, 252))
        cv2.line(g, (0, h - ruit_h), (breed, h - ruit_h), INKT, 6)
        y = int(sk0 * .25)
        for r in K:
            l = letters(r, GOTISCH, sk, KLEUR['creme'], 5, 5)
            plak(g, l, breed / 2, y + hk / 2, min(1., (breed - rand) / l.shape[1]))
            y += hk
        y = balk + int(int(breed * .062) * .45) - (int(ht * .27) if klein and plat else 0)
        im = Image.fromarray(g[..., ::-1])
        d, f = ImageDraw.Draw(im), ImageFont.truetype(os.path.join(FONTS, TEKST), st)
        for i, r in enumerate(T):
            kl = (168, 38, 40) if tag and i == len(T) - 1 else (52, 44, 44)
            d.text((breed / 2, y + ht / 2), r, font=f, fill=kl, anchor='mm', stroke_width=max(1, st // 40), stroke_fill=kl)
            y += ht
        if klein:
            f = ImageFont.truetype(os.path.join(FONTS, TEKST), op_een_regel(klein, TEKST, int(st * .66), breed - 1.6 * rand, .6))
            d.text((breed / 2, y + (hb * .62 if hb else ht * .30)), klein, font=f, fill=(112, 98, 90), anchor='mm')
        g = np.array(im)[..., ::-1].copy()
        cv2.rectangle(g, (0, 0), (breed - 1, h - 1), INKT, 14)
        return np.dstack([g, np.full(g.shape[:2], 255, np.uint8)])
    return onthoud(('bord', kop, tekst, breed, stijl, tag, plat, klein), maak)


def foto(pad, breed, hoog=None):
    """Eigen foto als ingelijste prent met witte rand."""
    def maak():
        im = lees(pad)[..., :3]
        h, w = im.shape[:2]
        hh = int(breed * h / w) if hoog is None else hoog
        k = max(breed / w, hh / h)
        im = cv2.resize(im, (math.ceil(w * k), math.ceil(h * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        y, x = (im.shape[0] - hh) // 2, (im.shape[1] - breed) // 2
        im = im[y:y + hh, x:x + breed]
        r = int(breed * .025)
        im = cv2.copyMakeBorder(im, r, r, r, r, cv2.BORDER_CONSTANT, value=(228, 244, 250))
        im = cv2.copyMakeBorder(im, 7, 7, 7, 7, cv2.BORDER_CONSTANT, value=INKT)
        return np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    return onthoud(('foto', pad, breed, hoog), maak)


# ---------- losse dingen
def ding(naam):
    return onthoud(('ding', naam), lambda: lees(os.path.join(BEELDEN, 'dingen', naam + '.png')))


def kraai(fr, pose, x, y, hoogte, spiegel=False, draai=0.):
    """Alpenkauw; (x, y) = poten (zit*) of midden van het lijf (v*); hoogte in beeldpunten."""
    A = onthoud('kraai-ankers', lambda: json.load(open(os.path.join(BEELDEN, 'kraai', 'ankers.json'))))
    if pose not in A:
        raise SystemExit(f"Onbekende kraai '{pose}'. Keuze: {', '.join(A)} of vlieg")
    l = onthoud(('kraai', pose), lambda: lees(os.path.join(BEELDEN, 'kraai', pose + '.png')))
    leg(fr, l, A[pose], x, y, hoogte / 285, draai, spiegel)


def schaduw(fr, x, y, r, sterkte=.5):
    H, W = fr.shape[:2]
    y0, y1 = max(0, int(y - r * .5)), min(H, int(y + r * .5))
    if y1 <= y0 or r < 4:
        return
    l = np.zeros((H // 4 + 1, W // 4 + 1), np.float32)
    cv2.ellipse(l, (int(x / 4), int(y / 4)), (max(1, int(r / 4)), max(1, int(r / 15))), 0, 0, 360, sterkte, -1, cv2.LINE_AA)
    l = cv2.resize(cv2.GaussianBlur(l, (0, 0), 2.2), (W, H))[y0:y1, :, None]
    fr[y0:y1] = (fr[y0:y1] * (1 - l * np.array([.8, .9, 1.], np.float32))).astype(np.uint8)


def zon(fr, x, y, r, t=0.):
    c = np.array([x, y])
    for i in range(12):
        a = t * .35 + i * math.pi / 6
        d = np.array([math.cos(a), math.sin(a)])
        n = np.array([-d[1], d[0]]) * r * .2
        T = np.array([c + d * r * 1.08 + n, c + d * r * 1.08 - n, c + d * r * (1.62 if i % 2 else 1.42)], np.int32)
        cv2.fillPoly(fr, [T], (60, 180, 250), cv2.LINE_AA)
        cv2.polylines(fr, [T], True, INKT, 5, cv2.LINE_AA)
    cv2.circle(fr, (int(x), int(y)), int(r), (80, 212, 254), -1, cv2.LINE_AA)
    cv2.circle(fr, (int(x), int(y)), int(r), INKT, 6, cv2.LINE_AA)
    for s in (-1, 1):
        cv2.ellipse(fr, (int(x + s * r * .32), int(y - r * .12)), (int(r * .1), int(r * .2)), 0, 0, 360, INKT, -1, cv2.LINE_AA)
        cv2.circle(fr, (int(x + s * r * .6), int(y + r * .22)), int(r * .13), (90, 140, 246), -1, cv2.LINE_AA)
    cv2.ellipse(fr, (int(x), int(y + r * .12)), (int(r * .42), int(r * .38)), 0, 15, 165, INKT, 5, cv2.LINE_AA)


def wolk(fr, x, y, z, kleur=(250, 250, 248)):
    for e, k in ((7 / z, INKT), (0, kleur)):
        for a, b, r in ((-95, 12, 52), (-35, -26, 68), (42, -18, 62), (100, 16, 48), (0, 22, 60)):
            cv2.circle(fr, (int(x + a * z), int(y + b * z)), int((r + e) * z), k, -1, cv2.LINE_AA)


def wimpels(fr, y, n=9, t=0.):
    W = fr.shape[1]
    s = W / 1080
    f = lambda u: np.array([-20 + (W + 40) * u + 8 * s * math.sin(t * 2 + u * 5), y + 4 * 70 * s * u * (1 - u)])
    cv2.polylines(fr, [np.array([f(u) for u in np.linspace(0, 1, 30)], np.int32)], False, INKT, max(2, int(6 * s)), cv2.LINE_AA)
    for i in range(n):
        a, e = f((i + .12) / n), f((i + .88) / n)
        T = np.array([a, e, (a + e) / 2 + np.array([10 * s * math.sin(t * 2.6 + i), 62 * s])], np.int32)
        cv2.fillPoly(fr, [T], [(48, 52, 214), (244, 250, 252), (70, 150, 60), (70, 200, 250)][i % 4], cv2.LINE_AA)
        cv2.polylines(fr, [T], True, INKT, max(2, int(6 * s)), cv2.LINE_AA)


_VLOKKEN = np.random.default_rng(8).random((900, 4))


def sneeuw(fr, t, n=200, per_seconde=12, vloeiend=None):
    """vloeiend: een aantal met komma; de laatste vlokken zijn dan kleiner, zodat een bui rustig dichter wordt."""
    H, W = fr.shape[:2]
    t = math.floor(t * per_seconde + 1e-6) / per_seconde
    for i, (x, y, z, p) in enumerate(_VLOKKEN[:n]):
        k = 1. if vloeiend is None else min(1., (vloeiend - i) / 40)
        X = ((x + .03 * math.sin(t * 1.2 + p * 6) + t * .035 * z) % 1.04 - .02) * W
        Y = ((y + t * (.07 + .16 * z)) % 1.04 - .02) * H
        cv2.circle(fr, (int(X * 8), int(Y * 8)), int(8 * k * (2.2 + 9 * z ** 3) * W / 1080), (236, 246, 252), -1, cv2.LINE_AA, 3)


# ---------- oude filmkopie
_r = np.arange(256) / 255.
_LUT = np.stack([np.clip(255 * (.055 + .83 * _r), 0, 255), np.clip(255 * (.040 + .92 * _r ** .98), 0, 255),
                 np.clip(255 * (.050 + .955 * _r ** .95), 0, 255)], -1).astype(np.uint8)[None]


def oude_film(fr, i, krassen=True, rustig=False):
    """Warme kleuren, donkere hoeken en korrel. Met krassen=True ook trilling, stof en krassen (voor film).
    rustig=True (bij "vloeiend"): het beeld zweeft zacht in plaats van 12 keer per seconde te verspringen, met minder korrel en geen geflikker."""
    H, W = fr.shape[:2]
    g = np.random.default_rng(i // 2 + 900)
    t = i / 24
    if krassen:
        dx, dy = 1.6 * math.sin(t * 2.3) + g.normal() * (0 if rustig else .7), 1.8 * math.sin(t * 1.7 + 1) + g.normal() * (0 if rustig else .9)
        fr = cv2.warpAffine(fr, np.array([[1.012, 0, dx - W * .006], [0, 1.012, dy - H * .006]]), (W, H), borderMode=cv2.BORDER_REPLICATE)

    def hoeken():
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
        v = np.clip(np.hypot((xx / (W / 4) - .5) * 1.05, (yy / (H / 4) - .5) * .98) - .36, 0, 1)
        return cv2.merge([cv2.resize((255 * np.clip(1.03 - .84 * v ** 1.25, 0, 1)).astype(np.uint8), (W, H))] * 3)

    def korrel():
        k = np.random.default_rng(i % 6).standard_normal((H * 2 // 3, W * 2 // 3)).astype(np.float32)
        return np.clip(cv2.resize(k, (W, H)) * 5 + 128, 0, 255).astype(np.uint8)
    fr = cv2.LUT(fr, _LUT)
    fr = cv2.multiply(fr, onthoud(('hoeken', W, H), hoeken), scale=1 / 255 * (1 + (g.normal() * .009 if krassen and not rustig else 0)))
    if rustig:                                              # nieuwe korrel op elk beeld, niet om en om
        g2 = np.random.default_rng(i + 5000)
    else:
        g2 = g
    k = np.roll(onthoud(('korrel', W, H, i % 6), korrel), (int(g2.integers(0, H)), int(g2.integers(0, W))), (0, 1))
    a = .5 if rustig else 1
    fr = cv2.addWeighted(fr, 1, cv2.merge([k] * 3), a, -128 * a)
    if krassen:
        for _ in range(g.poisson(.5 if rustig else 1.6)):
            x, y, r = int(g.integers(0, W)), int(g.integers(0, H)), int(g.integers(2, 6))
            kl = (225, 238, 244) if g.random() < .4 else (22, 24, 34)
            cv2.ellipse(fr, (x, y), (r, int(r * g.uniform(.4, 1.4)) + 1), g.uniform(0, 180), 0, 360, kl, -1, cv2.LINE_AA)
        h = np.random.default_rng(i // 20 + 77)
        if h.random() < .35:
            x = int(h.integers(60, W - 60) + 2 * math.sin(i / (9 if rustig else 1)))
            fr[:, x:x + 2] = np.clip(fr[:, x:x + 2].astype(np.int16) + 26, 0, 255)
    return fr
