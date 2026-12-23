#!/usr/bin/env python3
"""Maakt een beeld of filmpje in de tekenfilmstijl van Onkel Wiener.

  python maak.py voorbeelden/nieuws-post.json uit.png              stilstaand beeld
  python maak.py voorbeelden/nieuws-post.json uit.png --moment 2   het beeld op 2 seconden
  python maak.py voorbeelden/nieuws-reel.json uit.mp4              filmpje (het json-bestand heeft dan 'duur')
  python maak.py --lijst                                           alle decors, dingen, houdingen en kraaien
Opties: --snel (kleiner en grover, om te proberen) en --werkers N (aantal Blenders tegelijk).
De uitleg van het json-bestand staat in README.md.
"""
import argparse
import hashlib
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np

import houdingen as Hd
import teken as T

HIER = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get('STUDIO_CACHE') or os.path.join(HIER, '.cache')
FORMATEN = dict(post=(1080, 1350), vierkant=(1080, 1080), story=(1080, 1920), reel=(1080, 1920))
FPS, TEKENINGEN = 24, 12          # Onkel krijgt 12 tekeningen per seconde, zoals oude tekenfilms
LENGTE = 2.1                      # meter, van zool tot hoed
KRAAI_VLUCHT = ('vl0', 'vl1', 'vl2', 'vl3', 'vl2', 'vl1')


def nu(v, t):
    """Vast getal, of [[seconde, waarde], ...] dat vloeiend verloopt."""
    if not isinstance(v, list):
        return v
    for (a, x), (b, y) in zip(v, v[1:]):
        if t < b:
            return x + (y - x) * Hd.zacht((t - a) / (b - a))
    return v[-1][1]


def hoogste(v):
    return max(x for _, x in v) if isinstance(v, list) else v


def pad_van(spec, p):
    return p if os.path.isabs(p) else os.path.join(spec['_map'], p)


# ---------- stem en mond
def mond_uit_stem(pad):
    """Mondstanden per 1/24 seconde uit het volume van een ingesproken zin (elk bestand dat ffmpeg leest)."""
    ruw = subprocess.run(['ffmpeg', '-v', 'error', '-i', pad, '-ac', '1', '-ar', '12000', '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(ruw, '<i2').astype(float)
    n = 12000 // FPS
    v = np.array([math.sqrt((a[i:i + n] ** 2).mean()) for i in range(0, len(a), n)])
    v = np.clip(v / (np.percentile(v, 95) + 1e-6), 0, 1)
    uit = []
    for i, x in enumerate(v):
        rond = .5 + .5 * math.sin(i * .9)          # afwisselend ronde en open klanken
        uit.append((0., 0., .25) if x < .12 else (.55 * x * rond, x * (1 - .45 * rond), .2 * (1 - x)))
    return uit


def stemmen(spec, laag):
    s = laag.get('stem') or []
    return [{'van': 0, **z, 'bestand': pad_van(spec, z['bestand'])} for z in (s if isinstance(s, list) else [s])]


# ---------- Onkel: verzamelen welke tekeningen nodig zijn, renderen, terugvinden
def onkel_houding(spec, laag, t, film):
    h = laag.get('houding', 'sta')
    if isinstance(h, list):
        p = Hd.op_moment(h, t)
    else:
        p = {**Hd.RUST, **Hd.houding(h)}
    if film and laag.get('leven', True):
        p = Hd.leven(p, t, laag.get('tempo', 1.0), laag.get('veerkracht', 2.2 if spec.get('stijl') == 'jaren50' else 1.0))
    p = Hd.veilige_armen(Hd.wuif(p, t))      # nooit een gestrekte arm omhoog/opzij, ook niet in een overgang
    for z in stemmen(spec, laag):
        M = T.onthoud(('mond', z['bestand']), lambda: mond_uit_stem(z['bestand']))
        i = int((t - z['van']) * FPS) + 1
        if 0 < i < len(M):
            p['mond'] = M[i]
    return p


def onkel_opdracht(spec, laag, t, film, kwaliteit):
    H = spec['_maat'][1]
    per_meter = hoogste(laag.get('hoogte', .62)) * H / LENGTE
    p = onkel_houding(spec, laag, int(t * TEKENINGEN + 1e-6) / TEKENINGEN, film)
    p = {k: [round(float(x), 3) for x in v] if isinstance(v, (tuple, list)) else round(float(v), 3)
         if isinstance(v, (int, float)) else v for k, v in sorted(p.items())}
    o = dict(houding=p, uitrusting=laag.get('uitrusting', 'dracht'), maat=int(round(4 * per_meter * kwaliteit['schaal'])),
             lijn=round(kwaliteit['schaal'] * max(.7, min(1.2, per_meter / 480)), 3), samples=kwaliteit['samples'])
    if o['uitrusting'] not in ('dracht', 'pak', 'ski'):
        raise SystemExit(f"Onbekende uitrusting '{o['uitrusting']}'. Keuze: dracht, pak, ski")
    o['uit'] = os.path.join(CACHE, hashlib.sha1(json.dumps(o, sort_keys=True).encode()).hexdigest()[:20])
    return o


def render_onkel(opdrachten, werkers):
    todo = list({o['uit']: o for o in opdrachten if not os.path.exists(o['uit'] + '.json')}.values())
    if not todo:
        return
    os.makedirs(CACHE, exist_ok=True)
    n = min(werkers, len(todo))
    print(f'{len(todo)} tekening(en) van Onkel renderen met {n} Blender(s)', flush=True)
    lijst = os.path.join(CACHE, f'opdrachten-{os.getpid()}.json')
    with open(lijst, 'w') as f:
        json.dump(todo, f)
    env = {**os.environ, 'STUDIO_DRADEN': str(max(1, (os.cpu_count() or 2) // n))}
    P = [subprocess.Popen([sys.executable, os.path.join(HIER, 'onkel_teken.py'), lijst, str(i), str(n)], env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for i in range(n)]
    uitvoer = [p.communicate()[0] for p in P]
    os.remove(lijst)
    if any(p.returncode for p in P) or not all(os.path.exists(o['uit'] + '.json') for o in todo):
        raise SystemExit('Renderen van Onkel mislukt:\n' + '\n'.join(u[-2500:] for u in uitvoer))


def teken_onkel(fr, spec, laag, t, film, kwaliteit):
    W, H = spec['_maat']
    o = onkel_opdracht(spec, laag, t, film, kwaliteit)
    if T._cache.get('onkel', (None,))[0] != o['uit']:       # alleen de laatste tekening onthouden
        with open(o['uit'] + '.json') as f:
            T._cache['onkel'] = (o['uit'], T.lees(o['uit'] + '.png'), json.load(f))
    _, l, info = T._cache['onkel']
    hoogte = nu(laag.get('hoogte', .62), t)
    z = hoogte / hoogste(laag.get('hoogte', .62)) / kwaliteit['schaal']
    x, y, m = nu(laag.get('x', .5), t) * W, nu(laag.get('y', .95), t) * H, hoogte * H / LENGTE
    lucht = min(1, max(0, info['sprong']))
    if laag.get('schaduw', True):
        T.schaduw(fr, x, y + .015 * m, m * .42 * (1 - .7 * lucht), .5 * (1 - .8 * lucht))
    T.leg(fr, l, info['voet'], x, y, z)
    if laag.get('vast'):           # ding in de hand, bv. {"naam": "pint", "hand": "L", "breedte": .2}
        v = laag['vast']
        px, py = (np.array(info[v.get('hand', 'L')]) - info['voet']) * z + (x, y)
        d = T.ding(v['naam'])
        b = v.get('breedte', .2) * hoogte * H
        ax, ay = v.get('anker', (.5, .7))
        T.leg(fr, d, (ax * d.shape[1], ay * d.shape[0]), px, py, b / d.shape[1], v.get('draai', 0), v.get('spiegel', False))


# ---------- andere lagen
LICHTKLEUR = [(60, 60, 235), (60, 215, 255), (90, 200, 90), (235, 160, 70), (200, 120, 235)]   # BGR


BALKLEUR = [(40, 40, 205), (40, 175, 235), (190, 90, 40), (60, 150, 60), (150, 60, 170)]   # BGR


def boomversiering(fr, x, top, onder, hb, t, ballen, slinger, fonkel):
    """Gouden slingers, grote glanzende ballen en fonkelende sterretjes in een driehoek."""
    rng = np.random.default_rng(21)
    dik = max(3, int(hb * .035))
    for k in range(slinger):                       # slingers hangen in bogen van links naar rechts
        v0 = .25 + k * .62 / max(1, slinger)
        pts = []
        for i in range(25):
            u = i / 24
            v = v0 + .07 * u + .05 * math.sin(u * math.pi)
            yy = top + v * (onder - top)
            pts.append((x + (u * 2 - 1) * hb * v * .9, yy))
        pts = np.array(pts, np.int32)
        cv2.polylines(fr, [pts], False, T.INKT, dik + 4, cv2.LINE_AA)
        cv2.polylines(fr, [pts], False, (70, 200, 245), dik, cv2.LINE_AA)
    r = max(6, int(hb * .085))
    for i in range(ballen):
        v = .2 + .72 * (i + .5) / ballen
        xx = x + (rng.random() * 1.6 - .8) * hb * v * .8
        yy = top + v * (onder - top) + rng.normal() * r * .4
        kl = BALKLEUR[i % len(BALKLEUR)]
        cv2.line(fr, (int(xx), int(yy - r * 1.6)), (int(xx), int(yy - r)), T.INKT, max(1, r // 6), cv2.LINE_AA)
        cv2.circle(fr, (int(xx), int(yy)), r, kl, -1, cv2.LINE_AA)
        cv2.circle(fr, (int(xx - r * .35), int(yy - r * .35)), max(2, r // 3), (235, 245, 255), -1, cv2.LINE_AA)
        cv2.circle(fr, (int(xx), int(yy)), r, T.INKT, max(2, r // 5), cv2.LINE_AA)
    for i in range(fonkel):                        # sterretjes die aan en uit fonkelen
        v = .1 + .85 * rng.random()
        xx = x + (rng.random() * 2 - 1) * hb * v * .85
        yy = top + v * (onder - top)
        a = max(0., math.sin(t * 2.4 + i * 2.1)) ** 3
        if a < .05:
            continue
        L = r * (.6 + 1.4 * a)
        for dx_, dy_ in ((1, 0), (0, 1), (.6, .6), (.6, -.6)):
            f = .55 if dx_ and dy_ else 1
            cv2.line(fr, (int(xx - dx_ * L * f), int(yy - dy_ * L * f)), (int(xx + dx_ * L * f), int(yy + dy_ * L * f)),
                     (200, 250, 255), max(1, r // 5), cv2.LINE_AA)
        cv2.circle(fr, (int(xx), int(yy)), max(2, r // 3), (240, 255, 255), -1, cv2.LINE_AA)


def pakjes(fr, x, y, breedte):
    """Kerstpakjes met lint onder de boom; x, y = midden onderkant."""
    rng = np.random.default_rng(5)
    kleur = [(40, 50, 200), (60, 140, 60), (170, 90, 40), (60, 180, 230)]
    lint = [(70, 200, 245), (230, 240, 250), (40, 40, 190), (60, 120, 60)]
    plek = x - breedte / 2
    for i in range(4):
        w = breedte * (.2 + .1 * rng.random())
        h = w * (.6 + .5 * rng.random())
        x0, y0 = int(plek), int(y - h)
        cv2.rectangle(fr, (x0, y0), (int(x0 + w), int(y)), kleur[i], -1, cv2.LINE_AA)
        cv2.rectangle(fr, (int(x0 + w * .42), y0), (int(x0 + w * .58), int(y)), lint[i], -1, cv2.LINE_AA)
        cv2.rectangle(fr, (x0, int(y0 + h * .4)), (int(x0 + w), int(y0 + h * .52)), lint[i], -1, cv2.LINE_AA)
        for k in (-1, 1):
            cv2.ellipse(fr, (int(x0 + w / 2 + k * w * .13), y0 - int(w * .06)), (int(w * .14), int(w * .08)), k * 20, 0, 360, lint[i], -1, cv2.LINE_AA)
            cv2.ellipse(fr, (int(x0 + w / 2 + k * w * .13), y0 - int(w * .06)), (int(w * .14), int(w * .08)), k * 20, 0, 360, T.INKT, 3, cv2.LINE_AA)
        cv2.rectangle(fr, (x0, y0), (int(x0 + w), int(y)), T.INKT, max(3, int(w * .03)), cv2.LINE_AA)
        plek += w * (.85 + .2 * rng.random())


def gloedvlek(fr, x, y, straal, kleur, sterkte):
    """Zachte gloed die je bij het beeld optelt (vuur, lantaarn)."""
    H, W = fr.shape[:2]
    r = int(straal)
    x0, y0, x1, y1 = max(0, int(x - 3 * r)), max(0, int(y - 3 * r)), min(W, int(x + 3 * r)), min(H, int(y + 3 * r))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r))[..., None] * np.array(kleur, np.float32) * sterkte
    fr[y0:y1, x0:x1] = np.clip(fr[y0:y1, x0:x1].astype(np.float32) + g, 0, 255).astype(np.uint8)


def lichtjes(fr, x, top, onder, halve_breedte, aantal, t, ster, ballen=0, slinger=0, fonkel=0):
    """Twinkelende lampjes binnen een driehoek (top -> onderrand), vaste plekken, en een gele ster op de top."""
    if ballen or slinger or fonkel:
        boomversiering(fr, x, top, onder, halve_breedte, t, ballen, slinger, 0)
    rng = np.random.default_rng(7)
    glow = np.zeros_like(fr)
    r = max(4, int(halve_breedte * .07))
    for i in range(aantal):
        v = (i + .5) / aantal * .92 + .06                     # verdeeld van boven naar onder
        yy = top + v * (onder - top)
        xx = x + (rng.random() * 2 - 1) * halve_breedte * v * .85
        aan = .55 + .45 * math.sin(t * 3.1 + i * 1.7)
        kl = tuple(int(c * aan) for c in LICHTKLEUR[i % len(LICHTKLEUR)])
        cv2.circle(glow, (int(xx), int(yy)), r * 3, kl, -1, cv2.LINE_AA)
        cv2.circle(fr, (int(xx), int(yy)), r, (230, 245, 255) if aan > .85 else kl, -1, cv2.LINE_AA)
        cv2.circle(fr, (int(xx), int(yy)), r, T.INKT, max(1, r // 4), cv2.LINE_AA)
    glow = cv2.GaussianBlur(glow, (0, 0), r * 2)
    np.copyto(fr, np.clip(fr.astype(np.int16) + (glow.astype(np.int16) * .8).astype(np.int16), 0, 255).astype(np.uint8))
    if ster:
        R = halve_breedte * .3
        p = [(x + (R if k % 2 == 0 else R * .45) * math.sin(k * math.pi / 5),
              top - (R if k % 2 == 0 else R * .45) * math.cos(k * math.pi / 5)) for k in range(10)]
        p = np.array(p, np.int32)
        cv2.fillPoly(fr, [p], (60, 210, 255), cv2.LINE_AA)
        cv2.polylines(fr, [p], True, T.INKT, max(2, int(R * .08)), cv2.LINE_AA)
    if fonkel:
        boomversiering(fr, x, top, onder, halve_breedte, t, 0, 0, fonkel)


def teken_laag(fr, spec, l, t, film, kwaliteit):
    W, H = spec['_maat']
    van, tot, pop = l.get('van', 0), l.get('tot'), 1.
    if film or spec.get('_moment') is not None:
        if t < van or (tot is not None and t >= tot):
            return
        if van > 0 and l['soort'] not in ('onkel', 'sneeuw', 'schaduw'):      # springt in beeld
            pop = max(.02, Hd.terug((t - van) / .3))
    x, y, r = nu(l.get('x', .5), t) * W, nu(l.get('y', .5), t) * H, nu(l.get('draai', 0), t)
    s = l['soort']
    if s == 'onkel':
        teken_onkel(fr, spec, l, t, film, kwaliteit)
    elif s == 'kraai':
        p = l.get('pose', 'zit0')
        p = KRAAI_VLUCHT[int(t * 12 + 1e-6) % 6] if p == 'vlieg' else p
        T.kraai(fr, p, x, y, nu(l.get('hoogte', .12), t) * H * pop, l.get('spiegel', False), r)
    elif s == 'ding':
        d = T.ding(l['naam'])
        T.plak(fr, d, x, y, nu(l.get('breedte', .3), t) * W * pop / d.shape[1], r)
    elif s == 'tekst':
        sz = int(l.get('grootte', .1) * W)
        f = dict(slab=T.SLAB, gotisch=T.GOTISCH, gewoon=T.TEKST)[l.get('letter', 'slab')]
        kl = T.KLEUR.get(l.get('kleur', 'rood'), l.get('kleur'))
        R = T.regels(l['tekst'], f, sz, l.get('breedte', .88) * W)
        for i, regel in enumerate(R):
            g = T.letters(regel, f, sz, tuple(kl), max(2, sz // 11), max(2, sz // 9), sz // 14 if l.get('golf') else 0)
            T.plak(fr, g, x, y + (i - (len(R) - 1) / 2) * sz * 1.28, min(1., .95 * W / g.shape[1]) * pop, r)
    elif s == 'ondertitel':
        sz = int(l.get('grootte', .062) * W)
        R = T.regels(l['tekst'], T.TEKST, sz, .86 * W)
        yb = l.get('y', .90) * H
        for i, regel in enumerate(R):
            T.plak(fr, T.letters(regel, T.TEKST, sz, T.KLEUR['creme'], max(3, sz // 9), 3), W / 2, yb - (len(R) - 1 - i) * sz * 1.25)
    elif s == 'bord':
        g = T.bord(l.get('kop', ''), l.get('tekst', ''), int(l.get('breedte', .8) * W), l.get('stijl', 'papier'))
        if l.get('touw'):          # hangt aan twee touwen vanaf de bovenrand
            for k in (-1, 1):
                a = (int(x + k * g.shape[1] * .36), -20), (int(x + k * g.shape[1] * .40), int(y - g.shape[0] / 2 + 12))
                cv2.line(fr, *a, T.INKT, 20, cv2.LINE_AA)
                cv2.line(fr, *a, (96, 150, 190), 10, cv2.LINE_AA)
        T.plak(fr, g, x, y, pop, r)
    elif s == 'foto':
        hoog = int(l['hoogte'] * H) if 'hoogte' in l else None
        T.plak(fr, T.foto(pad_van(spec, l['bestand']), int(l.get('breedte', .7) * W), hoog), x, y, pop, r)
    elif s == 'zon':
        T.zon(fr, x, y, l.get('straal', .09) * W * pop, t)
    elif s == 'wolk':
        T.wolk(fr, x, y, l.get('grootte', 1.) * W / 1080 * pop)
    elif s == 'wimpels':
        T.wimpels(fr, l.get('y', .02) * H, l.get('aantal', 9), t)
    elif s == 'sneeuw':
        T.sneeuw(fr, t, l.get('aantal', 200))
    elif s == 'schaduw':
        T.schaduw(fr, x, y, l.get('breedte', .3) * W / 2)
    elif s == 'raam':             # raam met nachtlucht en vallende sneeuw: x, y (midden), breedte, hoogte
        raam(fr, x, y, l.get('breedte', .18) * W, l.get('hoogte', .16) * H, t)
    elif s == 'lichtjes':          # kerstlichtjes + ster in een driehoek (bv. over een denneboom): x = midden, y = top
        lichtjes(fr, x, y, l.get('onder', .9) * H, l.get('breedte', .3) * W / 2, l.get('aantal', 24), t, l.get('ster', True),
                 l.get('ballen', 0), l.get('slinger', 0), l.get('fonkel', 0))
    elif s == 'pakjes':           # kerstpakjes: x, y = midden onderkant, breedte
        pakjes(fr, x, y, l.get('breedte', .25) * W)
    elif s == 'vuurgloed':        # flakkerende oranje gloed (bv. bij de kachel): x, y, straal
        f = .75 + .15 * math.sin(t * 9.3) + .1 * math.sin(t * 23.7 + 1)
        gloedvlek(fr, x, y, l.get('straal', .08) * W, (40, 120, 255), l.get('sterkte', .55) * f)
    elif s == 'lantaarn':         # warme lantaarngloed: x, y, straal
        gloedvlek(fr, x, y, l.get('straal', .05) * W, (80, 190, 255), l.get('sterkte', .8) * (.95 + .05 * math.sin(t * 5)))
        cv2.circle(fr, (int(x), int(y)), max(3, int(l.get('straal', .05) * W * .18)), (200, 245, 255), -1, cv2.LINE_AA)
    elif s == 'kaart':            # kaart van Oostenrijk met weer-pins: x, y (midden), breedte, pins, licht
        kaart(fr, l, t, x, y, nu(l.get('breedte', .86), t) * W * pop)
    else:
        raise SystemExit(f"Onbekende soort laag '{s}'")


# ---------- kaart van Oostenrijk (weerbericht, sinds 23 dec 2026)
KAART_GRENS = (9.45, 17.25, 46.3, 49.1)          # lon0, lon1, lat0, lat1 (zelfde uitsnede als concept-studio/weerbericht)


def _kaart_proj(bw):
    lon0, lon1, lat0, lat1 = KAART_GRENS
    rand = bw * .045
    mw = bw - 2 * rand
    mh = mw * (lat1 - lat0) / ((lon1 - lon0) * math.cos(math.radians(47.6)))
    return (lambda lon, lat: (rand + (lon - lon0) / (lon1 - lon0) * mw, rand + (lat1 - lat) / (lat1 - lat0) * mh)), int(mh + 2 * rand)


def _kaart_basis(bw):
    """Geschilderde kaart op crème papier: Oostenrijk groen met inktrand, wat bergjes; geen plaatsnamen."""
    def maak():
        proj, bh = _kaart_proj(bw)
        omtrek = json.load(open(os.path.join(HIER, '..', 'onkel-wiener', 'aut_outline.json')))
        g = np.zeros((bh, bw, 3), np.float32)
        g[:] = (214, 238, 248)
        rng = np.random.default_rng(11)
        vlek = cv2.resize(rng.standard_normal((bh // 50 + 2, bw // 50 + 2)).astype(np.float32), (bw, bh), interpolation=cv2.INTER_CUBIC)
        g += vlek[..., None] * np.array((4, 3.5, 3))
        g = np.clip(g, 0, 255).astype(np.uint8)
        pts = np.array([proj(*q) for q in omtrek], np.int32)
        land = np.zeros((bh, bw), np.uint8)
        cv2.fillPoly(land, [pts], 255, cv2.LINE_AA)
        verloop = np.linspace(1.04, .9, bh)[:, None, None] * np.array((118, 178, 132), np.float32)
        vul = np.clip(verloop + vlek[..., None] * np.array((5, 6, 5)), 0, 255)
        a = land[..., None] / 255.
        g = (g * (1 - a) + vul * a).astype(np.uint8)
        for lon, lat, r in ((10.3, 47.05, 1.), (11.0, 46.95, 1.1), (12.4, 47.1, 1.2), (13.0, 47.05, 1.0),   # bergjes in de Alpen
                            (13.7, 47.3, .9), (14.6, 47.45, .8), (11.7, 47.15, .9), (9.9, 47.15, .8)):
            px, py = proj(lon, lat)
            k = bw / 1000 * 26 * r
            T_ = np.array([[px - k, py + k * .55], [px, py - k * .6], [px + k, py + k * .55]], np.int32)
            cv2.fillPoly(g, [T_], (150, 196, 168), cv2.LINE_AA)
            cv2.fillPoly(g, [np.array([[px - k * .32, py - k * .25], [px, py - k * .6], [px + k * .32, py - k * .25]], np.int32)],
                         (250, 252, 252), cv2.LINE_AA)
            cv2.polylines(g, [T_], True, (60, 80, 70), max(2, int(k / 9)), cv2.LINE_AA)
        cv2.polylines(g, [pts], True, T.INKT, max(4, bw // 160), cv2.LINE_AA)
        cv2.rectangle(g, (0, 0), (bw - 1, bh - 1), T.INKT, max(8, bw // 80))
        return np.dstack([g, np.full((bh, bw), 255, np.uint8)])
    return T.onthoud(('kaart', bw), maak)


def _weer_icoon(fr, soort, x, y, r):
    if soort in ('zon', 'zonwolk'):
        cv2.circle(fr, (int(x - r * .25), int(y - r * .2)), int(r * .62), (80, 212, 254), -1, cv2.LINE_AA)
        cv2.circle(fr, (int(x - r * .25), int(y - r * .2)), int(r * .62), T.INKT, max(2, int(r / 9)), cv2.LINE_AA)
    if soort != 'zon':
        T.wolk(fr, x + r * .1, y + r * .1, r / 120, (250, 250, 248) if soort != 'regen' else (215, 215, 220))
    if soort == 'sneeuw':
        for k in (-1, 0, 1):
            cx, cy = x + k * r * .55, y + r * 1.05
            for a in (0, 60, 120):
                d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * r * .2
                cv2.line(fr, (int(cx - d[0]), int(cy - d[1])), (int(cx + d[0]), int(cy + d[1])), (190, 120, 60), max(2, int(r / 10)), cv2.LINE_AA)


def kaart(fr, l, t, x, y, bw):
    """Kaart met pins. pins: [{naam, lat, lon, icoon, temp}]; licht: [[t, i]] = vanaf t licht pin i op
    (-1 = overzicht: alle pins met naam). De labels wisselen boven/onder, zodat buren elkaar niet raken."""
    bw = int(bw)
    if bw < 40:
        return
    basis = _kaart_basis(bw)
    bh = basis.shape[0]
    x0, y0 = x - bw / 2, y - bh / 2
    T.plak(fr, basis, x, y)
    proj, _ = _kaart_proj(bw)
    licht = -1
    for tt, i in l.get('licht', []):
        if t >= tt:
            licht = i
    pins = l.get('pins', [])
    sz = int(bw * .046)
    pos = [(x0 + proj(p['lon'], p['lat'])[0], y0 + proj(p['lon'], p['lat'])[1]) for p in pins]
    bezet = [(px - bw * .02, py - bw * .02, px + bw * .02, py + bw * .02) for px, py in pos]     # de pins zelf
    plaats = {}
    for i in sorted(range(len(pins)), key=lambda i: (i != licht, pins[i]['lon'])):   # oplichtende pin kiest eerst
        p, (px, py) = pins[i], pos[i]
        aan = i == licht
        if not aan and licht != -1:          # bij één oplichtende pin: de andere alleen als stip (rustiger op de telefoon)
            continue
        tekst = f"{p['naam']} {p['temp']}°"
        g = T.letters(tekst, T.TEKST, int(sz * (1.3 if aan else 1.0)),
                      T.KLEUR['geel' if aan else 'creme'], max(3, sz // 9), max(2, sz // 12))
        ir = bw * .032 if aan and p.get('icoon') else 0
        w, h = g.shape[1] + ir * 2.6, g.shape[0]
        r = bw * (.03 if aan else .016)
        keuzes = [(0, -(r + h / 2)), (0, r + h / 2), (r + w / 2, 0), (-(r + w / 2), 0),
                  (r + w / 2, -(r + h / 2)), (-(r + w / 2), -(r + h / 2)), (r + w / 2, r + h / 2), (-(r + w / 2), r + h / 2)]
        beste, straf = None, None
        for dx, dy in keuzes:
            cx = min(max(px + dx, x0 + w / 2 + 6), x0 + bw - w / 2 - 6)
            cy = min(max(py + dy, y0 + h / 2 + 6), y0 + bh - h / 2 - 6)
            R = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
            o = sum(max(0, min(R[2], b[2]) - max(R[0], b[0])) * max(0, min(R[3], b[3]) - max(R[1], b[1])) for b in bezet)
            if straf is None or o < straf - 1:
                beste, straf = (cx, cy, R), o
        cx, cy, R = beste
        bezet.append(R)
        plaats[i] = (g, cx - ir * 1.3, cy, ir, cx + w / 2 - ir * 1.3)
    for fase in (0, 1):                      # eerst de gewone pins, dan de oplichtende erbovenop
        for i, p in enumerate(pins):
            aan = i == licht
            if (fase == 1) != aan:
                continue
            px, py = pos[i]
            r = bw * (.022 if aan else .014)
            if aan:
                puls = .5 + .5 * math.sin(t * 6)
                cv2.circle(fr, (int(px), int(py)), int(r * (2.1 + .5 * puls)), (80, 212, 254), max(3, int(r / 4)), cv2.LINE_AA)
            cv2.circle(fr, (int(px), int(py)), int(r), (52, 48, 214), -1, cv2.LINE_AA)
            cv2.circle(fr, (int(px), int(py)), int(r), T.INKT, max(2, int(r / 4)), cv2.LINE_AA)
        for i, p in enumerate(pins):
            if (fase == 1) != (i == licht) or i not in plaats:
                continue
            g, lx, ly, ir, rx = plaats[i]
            T.plak(fr, g, lx, ly)
            if ir:
                _weer_icoon(fr, p['icoon'], rx, ly - ir * .25, ir)


# ---------- stijl "jaren50": oude kersttekenfilm. Onkel zelf wordt niet anders getekend.
SCHERM = ('ondertitel', 'bord', 'tekst', 'kaart')          # liggen op het filmbeeld, bewegen niet mee met de camera


def raam(fr, x, y, w, h, t):
    """Raam in de muur: nachtlucht, vallende sneeuw, houten kozijn met kruis en sneeuw op de vensterbank."""
    x0, y0, w, h = int(x - w / 2), int(y - h / 2), int(w), int(h)
    rng = np.random.default_rng(11)
    lucht = np.zeros((h, w, 3), np.float32)
    v = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    lucht[:] = np.array((70, 38, 22), np.float32) * (1 - v) + np.array((150, 110, 78), np.float32) * v
    lucht = lucht.astype(np.uint8)
    cv2.circle(lucht, (int(w * .72), int(h * .24)), max(3, w // 11), (205, 240, 250), -1, cv2.LINE_AA)
    for i in range(90):                            # sneeuw achter het glas, drie dieptes
        z = rng.random()
        X = (rng.random() + .04 * math.sin(t * 1.3 + i) + t * .02 * z) % 1 * w
        Y = (rng.random() + t * (.10 + .22 * z)) % 1 * h
        cv2.circle(lucht, (int(X), int(Y)), max(1, int((1 + 3 * z ** 2) * w / 220)), (240, 248, 252), -1, cv2.LINE_AA)
    sub = fr[y0:y0 + h, x0:x0 + w]
    sub[:] = lucht[:sub.shape[0], :sub.shape[1]]
    b = max(6, w // 14)
    hout, donker = (40, 90, 150), (26, 58, 104)
    cv2.rectangle(fr, (x0, y0), (x0 + w, y0 + h), hout, b, cv2.LINE_AA)
    cv2.line(fr, (x0 + w // 2, y0), (x0 + w // 2, y0 + h), hout, b // 2 + 2, cv2.LINE_AA)
    cv2.line(fr, (x0, y0 + h // 2), (x0 + w, y0 + h // 2), hout, b // 2 + 2, cv2.LINE_AA)
    for r in ((x0 - b // 2, y0 - b // 2, x0 + w + b // 2, y0 + h + b // 2), (x0 + b // 2, y0 + b // 2, x0 + w - b // 2, y0 + h - b // 2)):
        cv2.rectangle(fr, r[:2], r[2:], T.INKT, max(2, b // 4), cv2.LINE_AA)
    bank = (x0 - b, y0 + h + b // 2 - 2, x0 + w + b, y0 + h + b * 2)
    cv2.rectangle(fr, bank[:2], bank[2:], donker, -1, cv2.LINE_AA)
    cv2.ellipse(fr, (x0 + w // 2, bank[1]), (w // 2 + b // 2, b), 0, 180, 360, (245, 250, 252), -1, cv2.LINE_AA)
    cv2.rectangle(fr, bank[:2], bank[2:], T.INKT, max(2, b // 4), cv2.LINE_AA)


def kamera(t, duur):
    """Trage camerabeweging: (dx, dy) in beeldpunten en zoom."""
    return (16 * math.sin(2 * math.pi * t / 11), 7 * math.sin(2 * math.pi * t / 15 + 1), 1.04 + .035 * Hd.zacht(t / max(duur, 1)))


def technicolor(fr):
    """Verzadigder, warmer decor en de gloed van lichtbronnen (vuur, lampjes, lamp)."""
    hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
    hsv[..., 1] = np.clip(hsv[..., 1].astype(np.uint16) * 125 // 100, 0, 255).astype(np.uint8)
    fr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    H, W = fr.shape[:2]
    k = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
    helder = np.clip((k.max(axis=2, keepdims=True) - 200) / 55, 0, 1) * k
    gloed = cv2.resize(cv2.GaussianBlur(helder, (0, 0), 9), (W, H)) * np.array((.55, .8, 1.05), np.float32) * .7
    return fr, gloed


def nacht(fr, ramen_vanaf=.45):
    """Blauwe nacht: alles koud blauw-paars, behalve warme heldere ramen (onder ramen_vanaf); hun licht valt op de sneeuw."""
    f = fr.astype(np.float32) / 255
    B, G, R = f[..., 0], f[..., 1], f[..., 2]
    lum = .3 * R + .59 * G + .11 * B
    raam = np.clip((lum - .62) / .15, 0, 1) * np.clip((R - B - .12) / .12, 0, 1)
    raam[:int(ramen_vanaf * fr.shape[0])] = 0           # geen gele avondlucht
    blauw = (lum[..., None] ** 1.15) * np.array((1.0, .62, .5), np.float32) * 1.05 + np.array((.06, .02, .03), np.float32)
    uit = blauw * (1 - raam[..., None]) + f * np.array((.75, 1.0, 1.1), np.float32) * raam[..., None]
    H, W = fr.shape[:2]
    k = cv2.resize(raam, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    spil = cv2.resize(cv2.GaussianBlur(k, (0, 0), 7), (W, H))[..., None] * np.array((.25, .62, .95), np.float32) * .55
    return np.clip((uit + spil) * 255, 0, 255).astype(np.uint8)


def hoeken_en_raster(fr):
    """Donkere hoeken en een heel fijn raster, zoals een oude afdruk."""
    H, W = fr.shape[:2]
    def maak():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        v = np.clip(np.hypot((xx / W - .5) * 1.1, (yy / H - .5) * .9) - .28, 0, 1)
        m = 1 - .9 * v ** 1.4
        m *= 1 - .035 * (((xx.astype(np.int32) + yy.astype(np.int32)) % 3) == 0)
        return m[..., None].astype(np.float32)
    return (fr * T.onthoud(('j50hoeken', W, H), maak)).astype(np.uint8)


def schuif(fr, dx, dy, z=1.):
    H, W = fr.shape[:2]
    M = np.array([[z, 0, W / 2 * (1 - z) + dx], [0, z, H / 2 * (1 - z) + dy]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def beeld_jaren50(fr, spec, t, film, kwaliteit):
    lagen = spec.get('lagen', [])
    ACHTER, LICHT = ('raam', 'vuurgloed'), ('lantaarn', 'sneeuw')
    for l in lagen:                                # achterste vlak: decor + ramen + vuurgloed
        if l['soort'] in ACHTER:
            teken_laag(fr, spec, l, t, film, kwaliteit)
    dx, dy, z = kamera(t, spec.get('duur', 10))
    fr = schuif(fr, -.55 * dx, -.55 * dy, 1.0)    # het decor beweegt minder dan de voorgrond (multiplane)
    gloed = None
    for l in lagen:
        if l['soort'] in SCHERM or l['soort'] in ACHTER or (spec.get('nacht') and l['soort'] in LICHT):
            continue
        if l['soort'] == 'onkel' and gloed is None:
            fr, gloed = technicolor(fr)            # kleuren van het decor, Onkel zelf blijft zoals hij is
            fr = np.clip(fr.astype(np.float32) + gloed, 0, 255).astype(np.uint8)   # gloed achter Onkel, niet over hem
            gloed = 0
        teken_laag(fr, spec, l, t, film, kwaliteit)
    if spec.get('nacht'):                          # buitenshot in de blauwe nacht; lantaarn en sneeuw daarna
        n_ = spec['nacht']
        fr = nacht(fr, n_.get('ramen_vanaf', .45) if isinstance(n_, dict) else .45)
        for l in lagen:
            if l['soort'] in LICHT:
                teken_laag(fr, spec, l, t, film, kwaliteit)
    if gloed is None:
        fr, gloed = technicolor(fr)
    g = np.random.default_rng(int(t * FPS + 1e-6) + 313)
    flikker = 1 + (.022 * g.normal() if film else 0)
    fr = np.clip((fr.astype(np.float32) + gloed) * flikker, 0, 255).astype(np.uint8)
    fr = hoeken_en_raster(schuif(fr, dx, dy, z))
    for l in lagen:
        if l['soort'] in SCHERM:
            teken_laag(fr, spec, l, t, film, kwaliteit)
    return fr


def titelkaart(spec, t):
    """Openingstitel in oude letters op een donkerrood doek met gouden rand en vallende sneeuw."""
    W, H = spec['_maat']
    c = spec['titel']
    def doek():
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.hypot((x - W / 2) / W, (y - H * .45) / H)
        b = np.clip(1.15 - 1.3 * r, .25, 1)[..., None]
        f = (np.array((30, 24, 120), np.float32) * b).astype(np.uint8)
        for i, d in enumerate((.05, .065)):
            cv2.rectangle(f, (int(W * d), int(H * d * .75)), (int(W * (1 - d)), int(H * (1 - d * .75))), (60, 170, 225), 9 - 4 * i, cv2.LINE_AA)
        return f
    fr = T.onthoud(('titeldoek', W, H), doek).copy()
    T.sneeuw(fr, t, 90)
    regels = c.get('regels', [['De Ski-Schnitzel', .13, 'gotisch'], ['presenteert', .06, 'gewoon']])
    tot = sum(r[1] for r in regels) * W * 1.5
    y = H * .44 - tot / 2
    for tekst, grootte, letter in regels:
        sz = int(grootte * W)
        f = dict(slab=T.SLAB, gotisch=T.GOTISCH, gewoon=T.TEKST)[letter]
        u = Hd.terug(t / .5)
        g = T.letters(tekst, f, sz, T.KLEUR['creme'] if letter != 'gotisch' else (250, 214, 120), max(3, sz // 10), max(3, sz // 8))
        y += sz * .75
        T.plak(fr, g, W / 2, y, min(1., .9 * W / g.shape[1]) * max(.02, u))
        y += sz * .75
    return fr


def voorduur(spec):
    """Seconden vóór de hoofdscène: openingstitel + voorshots."""
    return (spec['titel'].get('duur', 2.4) if spec.get('titel') else 0) + sum(v['duur'] for v in spec.get('voorshots', []))


def voorshot_spec(spec, v):
    return {**{k: w for k, w in spec.items() if k not in ('titel', 'voorshots', 'geluid')}, **v}


def eerste_beeld(spec, t, film, kwaliteit):
    """Na de titel: eerst de voorshots (met overvloei naar het volgende), dan de hoofdscène."""
    for i, v in enumerate(spec.get('voorshots', [])):
        if t < v['duur']:
            fr = beeld(voorshot_spec(spec, v), t, film, kwaliteit)
            ov = v.get('overvloei', .7)
            if t > v['duur'] - ov:
                volgende = spec['voorshots'][i + 1:]
                nb = beeld(voorshot_spec(spec, volgende[0]), 0, film, kwaliteit) if volgende else beeld(spec, 0, film, kwaliteit)
                u = Hd.zacht((t - (v['duur'] - ov)) / ov)
                fr = cv2.addWeighted(fr, 1 - u, nb, u, 0)
            return fr
        t -= v['duur']
    return beeld(spec, t, film, kwaliteit)


def met_titel(spec, t, film, kwaliteit):
    """Beeld op tijd t van de hele film, inclusief openingstitel en iris naar de eerste scène."""
    td = spec['titel'].get('duur', 2.4) if spec.get('titel') else 0
    if t >= td:
        return eerste_beeld(spec, t - td, film, kwaliteit)
    fr = titelkaart(spec, t)
    iris = .6
    if t > td - iris:                              # iris gaat open naar de eerste scène
        W, H = spec['_maat']
        u = Hd.zacht((t - (td - iris)) / iris)
        m = np.zeros((H, W), np.uint8)
        cv2.circle(m, (W // 2, int(H * .45)), int(u * math.hypot(W, H) * .62), 255, -1, cv2.LINE_AA)
        a = (m.astype(np.float32) / 255)[..., None]
        fr = (eerste_beeld(spec, 0, film, kwaliteit) * a + fr * (1 - a)).astype(np.uint8)
        return fr
    return T.oude_film(fr, int(t * FPS + 1e-6), krassen=film)


def beeld(spec, t, film, kwaliteit):
    W, H = spec['_maat']
    a = spec.get('achtergrond', 'berghut_buiten')
    a = {'naam': a} if isinstance(a, str) else a
    if a['naam'] == 'stralen':
        fr = T.stralen(W, H, t)
    else:
        naam = a['naam'] if os.path.exists(os.path.join(T.BEELDEN, 'achtergronden', a['naam'] + '.jpg')) else pad_van(spec, a['naam'])
        fr = T.achtergrond(W, H, naam, nu(a.get('zoom', 1.), t), nu(a.get('x', .5), t), nu(a.get('y', .5), t), a.get('wazig', 0))
    if spec.get('stijl') == 'jaren50':
        fr = beeld_jaren50(fr, spec, t, film, kwaliteit)
    else:
        for l in spec.get('lagen', []):
            teken_laag(fr, spec, l, t, film, kwaliteit)
    if spec.get('oude_film', True):
        fr = T.oude_film(fr, int(t * FPS + 1e-6), krassen=film)
    return fr


def lees_spec(pad):
    with open(pad, encoding='utf-8') as f:
        spec = json.load(f)
    spec['_map'] = os.path.dirname(os.path.abspath(pad))
    f = spec.get('formaat', 'post')
    if isinstance(f, str) and f not in FORMATEN:
        raise SystemExit(f"Onbekend formaat '{f}'. Keuze: {', '.join(FORMATEN)} of [breedte, hoogte]")
    spec['_maat'] = FORMATEN[f] if isinstance(f, str) else tuple(f)
    return spec


def maak_beeld(spec, uit, moment, kwaliteit, werkers):
    spec['_moment'] = moment
    t = moment or 0.
    render_onkel([onkel_opdracht(spec, l, t, False, kwaliteit) for l in spec.get('lagen', []) if l['soort'] == 'onkel'], werkers)
    opties = [cv2.IMWRITE_JPEG_QUALITY, 94] if uit.lower().endswith(('.jpg', '.jpeg')) else []
    if not cv2.imwrite(uit, beeld(spec, t, False, kwaliteit), opties):
        raise SystemExit('Kon niet schrijven: ' + uit)


def maak_film(spec, uit, kwaliteit, werkers):
    if 'duur' not in spec:
        raise SystemExit("Voor een filmpje moet 'duur' (seconden) in het json-bestand staan.")
    td = voorduur(spec)                     # openingstitel en voorshots schuiven alles op
    n, (W, H) = int(round((spec['duur'] + td) * FPS)), spec['_maat']
    zin = lambda l, t: l.get('van', 0) <= t and (l.get('tot') is None or t < l['tot'])
    onkels = [l for l in spec.get('lagen', []) if l['soort'] == 'onkel']
    render_onkel([onkel_opdracht(spec, l, i / FPS, True, kwaliteit) for l in onkels for i in range(n - int(round(td * FPS))) if zin(l, i / FPS)], werkers)
    geluid = [{**z, 'van': z['van'] + td} for l in onkels for z in stemmen(spec, l)]   # stemmen na de titel
    geluid += [{'van': 0, **g, 'bestand': pad_van(spec, g['bestand'])} for g in spec.get('geluid', [])]   # alleen stemmen schuiven; muziek ('geluid') loopt vanaf de titel
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if geluid:
        # Eerst het geluid apart mengen tot één wav van precies de filmduur. Alle stemmen als losse ingangen naast de
        # beeldpijp liet ffmpeg op Windows soms vastlopen (22 dec 2026).
        mix = os.path.splitext(uit)[0] + '.mix.wav'
        A = ['ffmpeg', '-v', 'error', '-y']
        for g in geluid:
            A += ['-i', g['bestand']]
        uit_ = lambda g: f",afade=t=out:st={n / FPS - g['uitvloeien']:.2f}:d={g['uitvloeien']}" if g.get('uitvloeien') else ''   # muziek vloeit uit
        F = [f"[{i}:a]aresample=48000,adelay={int(g['van'] * 1000)}:all=1,volume={g.get('volume', 1)}{uit_(g)}[a{i}]" for i, g in enumerate(geluid)]
        F.append(''.join(f'[a{i}]' for i in range(len(geluid))) + f'amix={len(geluid)}:normalize=0,alimiter=limit=0.89,apad[a]')
        subprocess.run(A + ['-filter_complex', ';'.join(F), '-map', '[a]', '-t', f'{n / FPS:.3f}', '-ac', '2', mix], check=True)
        cmd += ['-i', mix, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
    else:
        mix = None
    cmd += ['-t', f'{n / FPS:.3f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', uit]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(met_titel(spec, i / FPS, True, kwaliteit).tobytes())
        if i % 48 == 0:
            print(f'montage {i}/{n}', flush=True)
    p.stdin.close()
    if p.wait():
        raise SystemExit('ffmpeg gaf een fout')
    if mix and os.path.exists(mix):
        os.remove(mix)


def lijst():
    namen = lambda m: ', '.join(sorted(os.path.splitext(f)[0] for f in os.listdir(os.path.join(T.BEELDEN, m)) if not f.endswith('.json')))
    print('Achtergronden:', namen('achtergronden') + ', stralen')
    print('Dingen:       ', namen('dingen'))
    print('Houdingen:    ', ', '.join(Hd.HOUDINGEN))
    print('Uitrusting:    dracht, pak, ski')
    print('Kraai:        ', namen('kraai') + ', vlieg')


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('spec', nargs='?')
    a.add_argument('uit', nargs='?')
    a.add_argument('--moment', type=float, help='seconde in het filmpje voor een stilstaand beeld')
    a.add_argument('--snel', action='store_true')
    a.add_argument('--werkers', type=int, default=max(1, (os.cpu_count() or 2) // 2))
    a.add_argument('--lijst', action='store_true')
    a = a.parse_args()
    if a.lijst:
        return lijst()
    if not (a.spec and a.uit):
        raise SystemExit(__doc__)
    spec, film = lees_spec(a.spec), a.uit.lower().endswith('.mp4')
    kwaliteit = dict(schaal=.4, samples=4) if a.snel else dict(schaal=.8, samples=10) if film else dict(schaal=1.25, samples=32)
    cv2.setNumThreads(max(1, (os.cpu_count() or 2)))
    if film:
        maak_film(spec, a.uit, kwaliteit, max(1, a.werkers))
    else:
        maak_beeld(spec, a.uit, a.moment, kwaliteit, max(1, a.werkers))
    print('klaar:', a.uit)


if __name__ == '__main__':
    main()
