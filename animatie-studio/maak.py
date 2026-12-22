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
        p = Hd.leven(p, t, laag.get('tempo', 1.0))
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


def lichtjes(fr, x, top, onder, halve_breedte, aantal, t, ster):
    """Twinkelende lampjes binnen een driehoek (top -> onderrand), vaste plekken, en een gele ster op de top."""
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
    elif s == 'lichtjes':          # kerstlichtjes + ster in een driehoek (bv. over een denneboom): x = midden, y = top
        lichtjes(fr, x, y, l.get('onder', .9) * H, l.get('breedte', .3) * W / 2, l.get('aantal', 24), t, l.get('ster', True))
    else:
        raise SystemExit(f"Onbekende soort laag '{s}'")


def beeld(spec, t, film, kwaliteit):
    W, H = spec['_maat']
    a = spec.get('achtergrond', 'berghut_buiten')
    a = {'naam': a} if isinstance(a, str) else a
    if a['naam'] == 'stralen':
        fr = T.stralen(W, H, t)
    else:
        naam = a['naam'] if os.path.exists(os.path.join(T.BEELDEN, 'achtergronden', a['naam'] + '.jpg')) else pad_van(spec, a['naam'])
        fr = T.achtergrond(W, H, naam, nu(a.get('zoom', 1.), t), nu(a.get('x', .5), t), nu(a.get('y', .5), t), a.get('wazig', 0))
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
    n, (W, H) = int(round(spec['duur'] * FPS)), spec['_maat']
    zin = lambda l, t: l.get('van', 0) <= t and (l.get('tot') is None or t < l['tot'])
    onkels = [l for l in spec.get('lagen', []) if l['soort'] == 'onkel']
    render_onkel([onkel_opdracht(spec, l, i / FPS, True, kwaliteit) for l in onkels for i in range(n) if zin(l, i / FPS)], werkers)
    geluid = [z for l in onkels for z in stemmen(spec, l)]
    geluid += [{'van': 0, **g, 'bestand': pad_van(spec, g['bestand'])} for g in spec.get('geluid', [])]
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if geluid:
        # Eerst het geluid apart mengen tot één wav van precies de filmduur. Alle stemmen als losse ingangen naast de
        # beeldpijp liet ffmpeg op Windows soms vastlopen (22 dec 2026).
        mix = os.path.splitext(uit)[0] + '.mix.wav'
        A = ['ffmpeg', '-v', 'error', '-y']
        for g in geluid:
            A += ['-i', g['bestand']]
        F = [f"[{i}:a]aresample=48000,adelay={int(g['van'] * 1000)}:all=1,volume={g.get('volume', 1)}[a{i}]" for i, g in enumerate(geluid)]
        F.append(''.join(f'[a{i}]' for i in range(len(geluid))) + f'amix={len(geluid)}:normalize=0,alimiter=limit=0.89,apad[a]')
        subprocess.run(A + ['-filter_complex', ';'.join(F), '-map', '[a]', '-t', f'{n / FPS:.3f}', '-ac', '2', mix], check=True)
        cmd += ['-i', mix, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
    else:
        mix = None
    cmd += ['-t', f'{n / FPS:.3f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', uit]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(beeld(spec, i / FPS, True, kwaliteit).tobytes())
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
