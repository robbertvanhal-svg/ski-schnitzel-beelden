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
import re
import subprocess
import sys
import time
import wave

import cv2
import numpy as np

import doorlopen
import houdingen as Hd
import leefdecor as Ld
import maatje as Mj
import vuurwerk as Vw
import zonlucht as Zl
import aanvullen
import kijkmee
import pistegasten
import perzin
import slotakkoord
import skishot
import keuze as Kz
import weerbeeld as Wb
import maatslag
import naast
import opkomst as Ok
import slotzin
from plekken import plekken
import stem
import weerpraat
import klanken
import dichtbij as Db
import prent as Pr
import teken as T

HIER = os.path.dirname(os.path.abspath(__file__))
LID = 'lid2'          # versie van de halfdichte ogen: ophogen als ze anders getekend worden, dan maakt hij alleen die tekeningen opnieuw
CACHE = os.environ.get('STUDIO_CACHE') or os.path.join(HIER, '.cache')
FORMATEN = dict(post=(1080, 1350), vierkant=(1080, 1080), story=(1080, 1920), reel=(1080, 1920))
FPS, TEKENINGEN = 24, 12          # Onkel krijgt 12 tekeningen per seconde, zoals oude tekenfilms
LENGTE = 2.1                      # meter, van zool tot hoed
MAATJE_OP = .20                    # meter van de hoedrand tot de deuk waar het maatje op zit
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
def tekeningen(spec):
    """Tekeningen van Onkel per seconde: 12 zoals oude tekenfilms, of 24 met "vloeiend": true."""
    return FPS if spec.get('vloeiend') else TEKENINGEN


def woordtijden(z):
    """Woordtijden bij een stem: "woorden" in het json-bestand, als lijst [[begin, duur, "woord"], ...] of als bestand."""
    w = z.get('woorden')
    if isinstance(w, str):
        with open(w, encoding='utf-8') as f:
            w = json.load(f)
    return w or None


def mond_uit_stem(pad, woorden=None):
    """Mondstanden per 1/24 seconde: uit de klanken van de woorden als de woordtijden er zijn, anders uit het volume."""
    ruw = subprocess.run(['ffmpeg', '-v', 'error', '-i', pad, '-ac', '1', '-ar', '12000', '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(ruw, '<i2').astype(float)
    n = 12000 // FPS
    v = np.array([math.sqrt((a[i:i + n] ** 2).mean()) for i in range(0, len(a), n)])
    v = np.clip(v / (np.percentile(v, 95) + 1e-6), 0, 1)
    if woorden:
        return klanken.monden(woorden, v, FPS)
    uit = []
    for i, x in enumerate(v):
        rond = .5 + .5 * math.sin(i * .9)          # afwisselend ronde en open klanken
        uit.append((0., 0., .25) if x < .12 else (.55 * x * rond, x * (1 - .45 * rond), .2 * (1 - x)))
    return uit


# Vaste mondstanden, zoals het mondenblad van oude tekenfilms. Zo komen tekeningen terug en hoeft er minder gerenderd.
MONDEN = [(0., 0., .25), (0., .3, .12), (.12, .55, .05), (0., .85, 0.), (.3, .35, 0.), (.5, .55, 0.)]


def accenten(woorden, van):
    """Momenten waarop hij kracht zet: de langste woorden, met minstens 0,8 s ertussen. [(tijd, kracht 0..1)]"""
    uit = []
    for t, d, w in sorted(woorden or [], key=lambda x: -x[1]):
        t += van
        if d >= .3 and len(w) > 3 and all(abs(t - u) > .8 for u, _ in uit):
            uit.append((t, min(1., .45 + d * .7)))
    return sorted(uit)


def stemmen(spec, laag):
    s = laag.get('stem') or []
    return [{'van': 0, **z, 'bestand': pad_van(spec, z['bestand']), **({'woorden': pad_van(spec, z['woorden'])} if isinstance(z.get('woorden'), str) else {})}
            for z in (s if isinstance(s, list) else [s])]


# ---------- Onkel: verzamelen welke tekeningen nodig zijn, renderen, terugvinden
def onkel_houding(spec, laag, t, film):
    p = _onkel_houding(spec, laag, t, film)
    if veert_mee(spec, film):
        V = T.onthoud(('hoedveer', id(laag), spec['duur']), lambda: Hd.hoedveer(
            [_onkel_houding(spec, laag, i / FPS, film) for i in range(int(spec['duur'] * FPS) + 2)], 1 / FPS))
        p['veer'] += V[min(len(V) - 1, int(t * FPS + 1e-6))]
    return p


def veert_mee(spec, film):
    return film and spec.get('stijl') == 'jaren50' and 'duur' in spec


def groet_op(spec, laag):
    """(tijdstip, rustig) van "Hawidere" als de film daarmee begint, anders None. Uit te zetten met "hoedgroet": false bij Onkel."""
    if laag.get('hoedgroet') is False or spec.get('stijl') != 'jaren50' or laag.get('uitrusting', 'dracht') not in ('dracht', 'pak'):
        return None
    z = min(stemmen(spec, laag), key=lambda z: z['van'], default=None)
    if not z or not re.match(r'\W*hawidere\b', z.get('tekst') or '', re.I):
        return None
    W = woordtijden(z)
    alles = ' '.join((q.get('tekst') or '') for q in stemmen(spec, laag)) + ' ' + ' '.join(l['tekst'] for l in spec['lagen'] if isinstance(l.get('tekst'), str))
    return z['van'] + (W[0][0] if W else 0), bool(re.search(Mj.ERNST, alles, re.I))


def _onkel_houding(spec, laag, t, film):
    h = laag.get('houding', 'sta')
    if isinstance(h, list):
        p = Hd.op_moment(h, t, aanloop=film and spec.get('stijl') == 'jaren50', vloeiend=bool(spec.get('vloeiend')))
    else:
        p = {**Hd.RUST, **Hd.houding(h)}
    if laag.get('bezoek'):                   # het maatje op zijn hoed
        p = Mj.invloed(p, laag['bezoek'], t)
    if laag.get('kijkmee'):                  # er springt een kaartje in beeld
        p = kijkmee.invloed(p, laag['kijkmee'], t)
    if film and laag.get('leven', True):
        p = Hd.leven(p, t, laag.get('tempo', 1.0), laag.get('veerkracht', 2.2 if spec.get('stijl') == 'jaren50' else 1.0),
                     None if 'tempo' in laag else spec.get('_tellen'), zwiep=not veert_mee(spec, film))
    if film and spec.get('vloeiend'):
        for z in stemmen(spec, laag):
            p = Hd.nadruk(p, t, T.onthoud(('accent', z['bestand'], z['van']), lambda: accenten(woordtijden(z), z['van'])))
    g = T.onthoud(('groet', id(laag)), lambda: groet_op(spec, laag)) if film else None
    if g:
        p = Hd.hoedgroet(p, t - g[0], g[1])
    p = Hd.veilige_armen(Hd.wuif(p, t))      # nooit een gestrekte arm omhoog/opzij, ook niet in een overgang
    for z in stemmen(spec, laag):
        M = T.onthoud(('mond', z['bestand']), lambda: mond_uit_stem(z['bestand'], woordtijden(z)))
        i = int((t - z['van']) * FPS) + 1
        if 0 < i < len(M):
            lach = p['mond'][2]                                              # het gevoel van de houding blijft in de mond te zien
            p['mond'] = (M[i][0], M[i][1], min(1., M[i][2] + .28 * lach)) if woordtijden(z) else M[i] if spec.get('vloeiend') else min(MONDEN, key=lambda m: sum((a - b) ** 2 for a, b in zip(m, M[i])))
    return p


def onkel_tekening(spec, laag, t, film, kwaliteit):
    H = spec['_maat'][1]
    per_meter = hoogste(laag.get('hoogte', .62)) * H / LENGTE
    p = onkel_houding(spec, laag, int(t * tekeningen(spec) + 1e-6) / tekeningen(spec), film)
    p = {k: [round(float(x), 3) for x in v] if isinstance(v, (tuple, list)) else round(float(v), 3)
         if isinstance(v, (int, float)) else v for k, v in sorted(p.items())}
    o = dict(houding=p, uitrusting=laag.get('uitrusting', 'dracht'), maat=int(round(4 * per_meter * kwaliteit['schaal'])),
             lijn=round(kwaliteit['schaal'] * max(.7, min(1.2, per_meter / 480)), 3), samples=kwaliteit['samples'])
    if o['uitrusting'] in ('ski', 'pak'):
        o['model'] = 3             # ophogen als het pak verandert, dan tekent hij opnieuw
    zs = tekenmaat(shot_basis(spec, t))
    if zs > 1:                     # dichterbij: groter tekenen, zodat de inktlijnen scherp blijven
        o['maat'], o['lijn'] = int(round(o['maat'] * zs)), round(o['lijn'] * zs, 3)
    if o['uitrusting'] not in ('dracht', 'pak', 'ski', 'resi', 'poldi', 'wastl'):
        raise SystemExit(f"Onbekende uitrusting '{o['uitrusting']}'. Keuze: dracht, pak, ski, resi, poldi, wastl")
    knip = o['houding'].get('knip', 0)
    half = any(.25 < k <= .75 for k in (knip if isinstance(knip, (tuple, list)) else (knip,)))
    o['uit'] = os.path.join(CACHE, hashlib.sha1((json.dumps(o, sort_keys=True) + LID * half).encode()).hexdigest()[:20])
    return o


# ---------- camerastandpunten ("shots"): totaal, halfdichtbij en dichtbij, met harde wissels
def shot_op(spec, t):
    """(zoom, x, y) van het camerastandpunt op tijd t; (x, y) is het punt van het decor dat in het midden komt."""
    nu_ = None
    for s in spec.get('shots', []):
        if t + 1e-6 >= s.get('van', 0):
            nu_ = s
    if nu_ is None:
        return 1., .5, .5
    z = max(1., float(nu_.get('zoom', 1.)))
    if nu_.get('naar'):            # de camera glijdt langzaam naar een andere zoom, tot "tot"
        z += (max(1., float(nu_['naar'])) - z) * Hd.zacht((t - nu_.get('van', 0)) / max(.1, nu_.get('tot', nu_.get('van', 0) + 4) - nu_.get('van', 0)))
    rand = .5 / z                  # nooit buiten het decor kijken
    return z, min(max(nu_.get('x', .5), rand), 1 - rand), min(max(nu_.get('y', .5), rand), 1 - rand)


def shot_basis(spec, t):
    """De vaste zoom van het lopende shot: daarop is de tekening gemaakt, ook als de camera glijdt."""
    z = 1.
    for s in spec.get('shots', []):
        if t + 1e-6 >= s.get('van', 0):
            z = max(1., float(s.get('zoom', 1.)))
    return z


def tekenmaat(zoom):
    """Hoeveel groter Onkel voor een shot wordt getekend: iets minder dan de zoom zelf, dat scheelt veel rekentijd."""
    return zoom ** .6


MATEN = ('hoogte', 'breedte', 'straal', 'grootte')


def in_shot(l, spec, t):
    """De laag zoals het camerastandpunt hem ziet: plek en maat omgerekend."""
    z, cx, cy = spec.get('_shot', (1., .5, .5))
    if z == 1:
        return l
    n = {'hoogte': {'onkel': .62, 'kraai': .12}, 'breedte': {'ding': .3, 'lichtjes': .3, 'pakjes': .25, 'schaduw': .3, 'voorgrond': .8},
         'straal': {'zon': .09, 'vuurgloed': .08, 'lantaarn': .05}, 'grootte': {'wolk': 1.}}
    l = dict(l)
    l['x'], l['y'] = (nu(l.get('x', .5), t) - cx) * z + .5, (nu(l.get('y', .95 if l['soort'] == 'onkel' else .5), t) - cy) * z + .5
    if l['soort'] == 'lichtjes':
        l['onder'] = (l.get('onder', .9) - cy) * z + .5
    for k in MATEN:
        if k in l or l['soort'] in n[k]:
            l[k] = nu(l.get(k, n[k].get(l['soort'], 1.)), t) * z
    return l


# ---------- automatische regie: licht en camerawissels zonder dat het json-bestand ze hoeft te beschrijven
BINNEN = ('berghut_avond', 'berghut_bar', 'berghut_kachel', 'berghut_open', 'skihut_binnen', 'slaapkamer')
ADEM = (.035, .185)                               # plek van de mond onder de hoed
BREED = ('juich', 'sprong', 'armen_wijd', 'wijs_rechts', 'wijs_links', 'dans', 'schrik', 'proost', 'ski_juich', 'ski_daal')


def met_decors(spec):
    """"decors": [{"van": 0, "naam": "bergtop"}, {"van": 11, "naam": "berghut_kachel"}] geeft een film meerdere plekken.
    Elk decor krijgt zijn eigen licht; zon, sneeuw en voorgrond verdwijnen binnen. "alleen": [naam, ...] bij een laag beperkt hem tot die decors."""
    D = sorted(spec.get('decors') or [], key=lambda d: d.get('van', 0))
    if not D:
        return spec
    subs = []
    for d in D:
        a = {k: v for k, v in d.items() if k in ('naam', 'zoom', 'x', 'y', 'wazig')}
        sub = {**spec, 'achtergrond': a, 'decors': None, 'nacht': d.get('nacht', spec.get('nacht'))}
        if 'licht' in d or len(D) > 1:
            sub.pop('licht', None)
            if d.get('licht'):
                sub['licht'] = d['licht']
        binnen = d.get('binnen', d['naam'] in BINNEN and d['naam'] not in Ld.BUITEN)      # berghut_avond is buiten bij de hut
        sub['lagen'] = [l for l in spec.get('lagen', []) if d['naam'] in l.get('alleen', [d['naam']])
                        and not (binnen and l['soort'] in ('zon', 'wolk', 'sneeuw', 'voorgrond') and 'alleen' not in l)]
        subs.append((d.get('van', 0), regie(sub)))
    spec['_decors'] = subs
    spec['achtergrond'] = subs[0][1]['achtergrond']
    return spec


VEEG = .55         # seconden voor de sneeuwveeg tussen twee decors


def sneeuwveeg(a, b, u):
    """Een vlaag stuifsneeuw waait schuin door het beeld en neemt het oude decor mee."""
    H, W = a.shape[:2]
    def maak():
        g = np.random.default_rng(21)
        n = cv2.resize(g.random((14, 8)).astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC)
        n += .45 * cv2.resize(g.random((56, 32)).astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC)
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
        return (xx / W + .35 * yy / H) / 1.35 + .16 * (n / 1.45 - .5)
    d = (Hd.zacht(u) * 1.7 - .35) - T.onthoud(('veeg', W, H), maak)            # > 0: het nieuwe decor is er al
    groot = lambda m: cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    nieuw, wit = groot(np.clip(d / .05 + .5, 0, 1)), groot(np.exp(-(d / .13) ** 2) * .96)
    fr = a * (1 - nieuw) + b * nieuw
    return (fr * (1 - wit) + np.array((250, 246, 240), np.float32) * wit).astype(np.uint8)


NACHTWOORDEN = r'nachtski|nachtrodel|nachtpiste|sterrenhemel|fakkeltocht|vuurwerk|flutlicht|nacht(?:elijke )?(?:reuzen)?slalom|nachtrace|nightrace'


def opgeruimd(spec):
    """Bij "regie": "auto": een losse @naam die over Onkels hoed zou vallen komt op de borden met ruimte, en een film over nachtskiën speelt 's nachts."""
    if spec.get('regie') != 'auto' or spec.get('stijl') != 'jaren50':
        return spec
    lagen, W = spec.get('lagen', []), spec['_maat'][0]
    borden = [l for l in lagen if l['soort'] == 'bord']
    for l in [l for l in lagen if l['soort'] == 'tekst' and re.fullmatch(r'@[\w.]+', l['tekst'].strip()) and 'van' not in l and 'tot' not in l]:
        ruim = [b for b in borden if len(T.bord_regels(b.get('tekst', ''), int(b.get('breedte', .8) * W))) < 2] or borden[-1:]
        for b in ruim:
            if l['tekst'].strip().lower() not in re.findall(r'@[\w.]+', f"{b.get('kop', '')} {b.get('tekst', '')}".lower()):      # geen twee keer dezelfde @naam op één bord
                b.setdefault('tag', l['tekst'].strip())
        if ruim:
            lagen.remove(l)
    for p in [l for l in lagen if l['soort'] == 'prent' and (l.get('prent') == 'lift' or l.get('naam') == 'gondel')]:      # praat hij over een gondel, dan ook een gondel op het kaartje
        bij = ' '.join([str(p.get('bij', ''))] + [f"{l.get('kop', '')} {l.get('tekst', '')}" for l in lagen if l['soort'] in ('bord', 'ondertitel') and abs(l.get('van', 0) - p.get('van', 0)) < .4])
        if p['prent'] == 'ding' or re.search(r'gondel|cabine|kabine', bij, re.I) and not re.search(r'stoel|zetel|sessel|sleeplift', bij, re.I):
            p.pop('naam', None)
            p['prent'] = 'gondel'
    a = spec.get('achtergrond', '')
    decor = a if isinstance(a, str) else a.get('naam', '')
    if 'nacht' not in spec and not spec.get('decors') and decor in Ld.BUITEN and sum(
            bool(re.search(NACHTWOORDEN, f"{l.get('kop', '')} {l.get('tekst', '')}", re.I)) for l in lagen if l['soort'] in ('bord', 'ondertitel')) >= 2:      # één keer noemen is nog geen nachtfilm
        spec['nacht'] = {'ramen_vanaf': 1.} if decor in ('piste', 'bergtop') else True      # daar staan geen ramen: anders geeft de zonnige sneeuw licht
        zon = [l for l in lagen if l['soort'] == 'zon']
        for l in zon:
            lagen.remove(l)
        if any(l['soort'] in ('lantaarn', 'vuurgloed') for l in lagen):
            pass
        elif decor in ('piste', 'bergtop'):                      # een lamp langs de piste
            lagen.insert(0, {'soort': 'lantaarn', 'x': .84, 'y': .42})
        else:                                                    # het licht komt uit de ramen
            spec.setdefault('licht', dict(x=.70, y=.60, straal=.5, diepte=.4, sterkte=.3))
    return spec


def regie(spec):
    """Vult bij "regie": "auto" het licht en de shots in. Wat er al in het bestand staat, blijft staan."""
    if spec.get('regie') != 'auto' or spec.get('stijl') != 'jaren50':
        return spec
    spec.setdefault('vloeiend', True)
    lagen, a = spec.get('lagen', []), spec.get('achtergrond', '')
    decor = a if isinstance(a, str) else a.get('naam', '')
    eerste = lambda *s: next((l for l in lagen if l['soort'] in s and not isinstance(l.get('x', .5), list)
                              and not isinstance(l.get('y', .5), list)), None)
    if 'licht' not in spec and decor != 'stralen':
        b = eerste('vuurgloed', 'lantaarn')
        if b:                                          # vuur of lamp in beeld is de lichtbron
            spec['licht'] = dict(x=b.get('x', .5), y=b.get('y', .5), straal=.75, diepte=.5)
        elif decor in BINNEN:
            spec['licht'] = dict(x=.62, y=.30, straal=.85, diepte=.45, sterkte=.45)
        elif not spec.get('nacht'):
            z = eerste('zon') or {}
            spec['licht'] = dict(x=z.get('x', .86), y=z.get('y', .33), straal=.75, kleur=[255, 226, 160],
                                 schaduw=[.55, .62, .92], diepte=.45, flakker=False, sterkte=.5)
    onkels = [l for l in lagen if l['soort'] == 'onkel']
    if 'shots' in spec or len(onkels) != 1 or 'duur' not in spec:
        return spec
    o = onkels[0]
    x, y, h = o.get('x', .5), o.get('y', .95), o.get('hoogte', .62)
    if isinstance(x, list) or isinstance(y, list) or isinstance(h, list) or o.get('van') or o.get('vast'):
        return spec                                    # Onkel loopt of houdt iets vast: één vast standpunt
    borden = [l for l in lagen if l['soort'] in ('bord', 'kaart', 'prent', 'keuze')]
    hd = o.get('houding', 'sta')
    H_ = [[0, hd]] if not isinstance(hd, list) else hd
    naam = lambda p: p if isinstance(p, str) else p.get('basis', 'eigen')
    grenzen = [0.]                                     # wisselen op het moment dat er een nieuw bord of nieuwe zin komt
    for t in sorted({round(l.get('van', 0) * TEKENINGEN) / TEKENINGEN for l in lagen if l['soort'] in ('bord', 'ondertitel')}):
        if t - grenzen[-1] >= 2.4 and spec['duur'] - t >= 1.5:
            grenzen.append(t)
    shots, dicht = [], True
    for i, (t0, t1) in enumerate(zip(grenzen, grenzen[1:] + [spec['duur']])):
        P = {naam(p) for j, (t, p) in enumerate(H_) if t < t1 - .05 and (H_[j + 1][0] if j + 1 < len(H_) else 1e9) > t0 + .05}
        bord = any(l.get('van', 0) < t1 - .05 and (l.get('tot') or 1e9) > t0 + .05 for l in borden)
        kaart_ = any(l['soort'] in ('kaart', 'prent', 'keuze') and l.get('van', 0) < t1 and (l.get('tot') or 1e9) > t0 for l in borden)
        c = spec.get('titel') or {}
        vraag = c.get('vorm') == 'vraag' and t0 < c.get('duur', 3.) - .1
        z = min(1.24 if vraag else 1.36 if bord else 1.5, .80 / h, spec.get('_naast', 9))
        kan = z >= 1.12 and not kaart_ and not P & set(BREED) and 'eigen' not in P
        if dicht and kan:                              # hoed net onder het bord, Onkel blijft op zijn plek in beeld
            top = .335 if vraag else .30 if bord else .17
            shots.append(dict(van=t0, zoom=round(z, 3), x=round(x + (.5 - x) / z, 4), y=round(y - h - (top - .5) / z, 4)))
        else:
            shots.append(dict(van=t0, zoom=1.))
        dicht = not (dicht and kan)
    if any(s['zoom'] > 1 for s in shots):
        for s, tot in zip(shots, grenzen[1:] + [spec['duur']]):       # elke instelling glijdt heel rustig verder naar voren
            s.update(naar=round(s['zoom'] * 1.045, 3), tot=tot)
        spec['shots'] = shots
    return spec


def weerborden(spec):
    """Weerbericht met kaart: elke kop op één regel, alle borden even hoog en de kaart er vlak onder, zodat hij geen bord en geen hoed bedekt."""
    kaarten = [l for l in spec.get('lagen', []) if l['soort'] == 'kaart' and isinstance(l.get('y', .5), (int, float))]
    if not spec.get('weerbeeld') or not kaarten:
        return spec
    W, H = spec['_maat']
    borden = [l for l in spec['lagen'] if l['soort'] == 'bord' and isinstance(l.get('y', .5), (int, float))]
    for l in borden:
        l['plat'] = True
    for k in kaarten:
        bij = [l for l in borden if l.get('van', 0) < (k.get('tot') or 1e9) and (l.get('tot') or 1e9) > k.get('van', 0)]
        if bij:
            onder = max(l.get('y', .5) * H + T.bord(l.get('kop', ''), l.get('tekst', ''), int(l.get('breedte', .8) * W), l.get('stijl', 'papier'), l.get('tag', ''), True, l.get('klein', '')).shape[0] / 2 for l in bij)
            hoog = _kaart_proj(int(k.get('breedte', .86) * W))[1] / H
            k['y'] = min(k.get('y', .5), round((onder + 14) / H + hoog / 2, 4))
            for o in spec['lagen']:                    # zijn hoed blijft net onder de kaart
                if o['soort'] == 'onkel' and all(isinstance(o.get(q), (int, float)) for q in ('y', 'hoogte')) and k['y'] < .45:
                    o['hoogte'] = round(max(.9 * o['hoogte'], min(o['hoogte'], o['y'] - k['y'] - hoog / 2 + .008)), 4)
    return spec


# ---------- licht op de figuur en in het decor
def lichtspec(spec):
    """Lichtbron van de scène, bv. {"x": .53, "y": .62, "straal": .5}: vuur, lamp of maan."""
    l = spec.get('licht')
    return {**dict(kleur=(255, 178, 92), schaduw=(.56, .44, .62), straal=.5, sterkte=.55, diepte=.75, flakker=True), **l} if l else None


def flakker(c, t):
    return .9 + .07 * math.sin(t * 9.3) + .05 * math.sin(t * 23.7 + 1) if c['flakker'] else 1.


def lichtplas(fr, spec, t):
    """Decor: warm rond de lichtbron, naar de randen toe een koele, donkere schaduwkleur (geschilderd licht)."""
    c = lichtspec(spec)
    H, W = fr.shape[:2]
    z, cx, cy = spec.get('_shot', (1., .5, .5))
    x, y, r = ((c['x'] - cx) * z + .5) * W / 8, ((c['y'] - cy) * z + .5) * H / 8, c['straal'] * z * W / 8
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
    d = np.sqrt((xx - x) ** 2 + ((yy - y) * .8) ** 2) / r
    g = np.exp(-d ** 2 * .9)[..., None] * flakker(c, t)
    donker = 1 - c['diepte'] * (1 - np.array(c['schaduw'][::-1], np.float32))
    warm = np.array((.92, 1.04, 1.12), np.float32)
    m = cv2.resize(donker * (1 - g) + warm * g, (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.multiply(fr, m, dtype=cv2.CV_8U)


def belicht(l, voet, x, y, spec, t, W, H, breder=1.):
    """Onkel in het licht van de scène: warme lichtrand aan de kant van de bron, zachte schaduwkant ertegenover.
    Zijn tekening zelf verandert niet. x, y: plek van zijn voeten in het beeld; l is voorvermenigvuldigd BGRA."""
    c = lichtspec(spec)
    z, cx, cy = spec.get('_shot', (1., .5, .5))
    h, w = l.shape[:2]
    dx = (((c['x'] - cx) * z + .5) * W - x)
    dy = (((c['y'] - cy) * z + .5) * H - (y - .3 * H * z * .56))
    n = math.hypot(dx, dy) + 1e-6
    ux, uy = dx / n, dy / n * .6
    k = 4
    a = cv2.resize(l[..., 3], (w // k + 1, h // k + 1), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    def verschoven(f, s):
        b = cv2.GaussianBlur(a, (0, 0), max(1., s * breder * h / k))
        return cv2.warpAffine(b, np.array([[1, 0, f * breder * ux * h / k], [0, 1, f * breder * uy * h / k]]), (a.shape[1], a.shape[0]))
    rand = a * np.clip(1.25 - 1.5 * verschoven(-.026, .006), 0, 1)          # smalle lichtrand
    donker = a * np.clip(1.05 - verschoven(.075, .035), 0, 1)               # brede, zachte schaduwkant
    f = c['sterkte'] * flakker(c, t)
    sch = np.array(c['schaduw'][::-1], np.float32)
    kl = np.array(c['kleur'][::-1], np.float32)
    basis = 1 - .12 * (1 - sch)                                             # alles een tikje in de sfeer van de kamer
    rand, donker = rand[..., None] * np.float32(f), donker[..., None]
    maal = np.maximum(0, basis * (1 - donker * (1 - sch) * .8) - .35 * rand * basis * (1 - donker * (1 - sch) * .8)).astype(np.float32)
    erbij = np.clip(rand * kl, 0, 255).astype(np.uint8)
    v = cv2.add(cv2.multiply(l[..., :3], cv2.resize(maal, (w, h)), dtype=cv2.CV_8U), cv2.resize(erbij, (w, h)))
    a = l[..., 3]
    return cv2.merge([*cv2.split(cv2.min(v, cv2.merge([a] * 3))), a])


def ding_in_licht(d, x, y, b, spec, t):
    """Een los ding (pint, boom, bord eten) in hetzelfde licht als Onkel. x, y: midden in het beeld; b: breedte in beeldpunten."""
    c = lichtspec(spec)
    if not c or b < 8:
        return d
    f = min(1., b / d.shape[1] * 1.15)
    if f < .95:                                                             # eerst op maat, dan is het goedkoop
        d = cv2.resize(d, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    W, H = spec['_maat']
    r = 40                                                                  # rand lucht, zodat het licht om de vorm heen loopt
    d = cv2.copyMakeBorder(d, r, r, r, r, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    z, _, cy = spec.get('_shot', (1., .5, .5))
    return belicht(d, None, x, y + .168 * H * z, spec, t, W, H, breder=max(.7, min(2.2, .36 * H * z / d.shape[0])))   # lichtrand even breed als bij Onkel


def slagschaduw(fr, l, voet, x, y, schaal, spec, W, H):
    """Schaduw van Onkels eigen silhouet op de vloer, weg van de lichtbron. Zo staat hij echt in het decor."""
    c = lichtspec(spec)
    z, cx, cy = spec.get('_shot', (1., .5, .5))
    kant = max(-.9, min(.9, (x - ((c['x'] - cx) * z + .5) * W) / (W * .5 * z)))
    k = 6
    a = cv2.resize(l[..., 3], (l.shape[1] // k, l.shape[0] // k), interpolation=cv2.INTER_AREA)
    s = schaal * k / 4
    M = np.array([[s, -s * kant * .55, x / 4 - s * voet[0] / k + s * kant * .55 * voet[1] / k],
                  [0, -s * .26, y / 4 + s * .26 * voet[1] / k]])
    m = cv2.warpAffine(a, M, (W // 4, H // 4), flags=cv2.INTER_LINEAR)
    m = cv2.GaussianBlur(m, (0, 0), 3.5)
    ver = np.clip(1 - (np.arange(H // 4, dtype=np.float32) - y / 4) / (.62 * schaal * l.shape[0] * .26 / 4 + 1), .25, 1)[:, None]
    m = cv2.resize(m.astype(np.float32) / 255 * ver, (W, H))[..., None] * .5
    y0 = max(0, int(y - .03 * H))
    fr[y0:] = (fr[y0:] * (1 - m[y0:] * np.array((.62, .85, .8), np.float32))).astype(np.uint8)


def lijkt(p, q, r=None, u=.5):
    """Verschillen twee houdingen zo weinig dat er een tussenbeeld van te maken is? Met r erbij: ligt r ook echt op u tussen p en q?"""
    maat = dict(L=.055, R=.055, vL=.045, vR=.045, pos=.10, hoofd=9., romp=9., draai=5., kantel=5., pL=10., pR=10., tL=10., tR=10., wL=.4, wR=.4,
                mond=.6, knip=0., verr=.7, frons=.7, kijk=.7, veer=22., rek=.05, hoed=8., hoedop=.05)
    rij = lambda v: v if isinstance(v, (tuple, list)) else (v,)
    for k in set(p) | set(q):
        a, b = p.get(k), q.get(k)
        c = r.get(k) if r else None
        if k not in maat:
            if a != b or r and c != a:
                return False
            continue
        if k == 'knip':
            a, b, c = (v if isinstance(v, (tuple, list)) else (v, v) for v in (a, b, c))
        a, b = rij(a), rij(b)
        if len(a) != len(b) or max(abs(x - y) for x, y in zip(a, b)) > maat[k]:
            return False
        if r and max(abs(x + (y - x) * u - z) for x, y, z in zip(a, b, rij(c))) > maat[k] * .35:
            return False
    return True


def onkel_opdracht(spec, laag, t, film, kwaliteit):
    """De tekening voor tijdstip t. Bij "vloeiend" is een beeld waarin hij rustig beweegt een tussenbeeld van twee tekeningen (veel sneller)."""
    f = tekeningen(spec)
    if not film or f != FPS or spec.get('tussenbeelden') is False:
        return onkel_tekening(spec, laag, t, film, kwaliteit)
    i = int(t * f + 1e-6)
    teken = lambda j: T.onthoud(('opdracht', id(laag), j, tekenmaat(shot_basis(spec, j / f))), lambda: onkel_tekening(spec, laag, j / f, film, kwaliteit))
    licht = spec['vloeiend'] == 'licht'            # snelle beweging op tweeën (12 tekeningen), rustige beweging vloeiend: scheelt veel tekenwerk
    c = teken(i)
    if licht and i % 2 and teken(i - 1)['maat'] == c['maat']:
        c = teken(i - 1)
    for stap in (4, 2):
        a = i // stap * stap
        if a == i:
            continue
        A, B, u = teken(a), teken(a + stap), (i - a) / stap
        if all(A[k] == B[k] == c[k] for k in ('uitrusting', 'maat', 'lijn')) and (not licht or lijkt(A['houding'], B['houding'])) and all(
                lijkt(A['houding'], B['houding'], teken(j)['houding'], (j - a) / stap) for j in range(a + 1, a + stap) if not licht or j % 2 == 0):
            return dict(c, tussen=(A, B, u))
    return c


def tussenbeeld(A, B, u):
    """Beeld tussen twee tekeningen (BGRA, voorvermenigvuldigd): volgt de beweging van elk stukje, dus de lijnen blijven scherp."""
    (a, ia), (b, ib) = A, B
    va, vb = np.round(ia['voet']).astype(int), np.round(ib['voet']).astype(int)
    v = np.maximum(va, vb) + 8                                     # beide op één vel leggen, met de voeten op dezelfde plek
    w, h = (np.maximum(np.array(a.shape[1::-1]) - va, np.array(b.shape[1::-1]) - vb) + v + 8).tolist()
    vel = []
    for l, q in ((a, va), (b, vb)):
        x, y = v - q
        e = np.zeros((h, w, 4), np.uint8)
        e[y:y + l.shape[0], x:x + l.shape[1]] = l
        vel.append(e)
    k = .5
    G = [cv2.resize(cv2.cvtColor(e[..., :3], cv2.COLOR_BGR2GRAY) // 2 + e[..., 3] // 2, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for e in vel]
    dis = T.onthoud('dis', lambda: cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST))
    xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    def schuif_(e, g0, g1, d):
        s = cv2.resize(cv2.GaussianBlur(dis.calc(g0, g1, None), (0, 0), 2), (w, h), interpolation=cv2.INTER_LINEAR) / k
        return cv2.remap(e, xx - s[..., 0] * d, yy - s[..., 1] * d, cv2.INTER_LINEAR)
    uit = cv2.addWeighted(schuif_(vel[0], G[0], G[1], u), 1 - u, schuif_(vel[1], G[1], G[0], 1 - u), u, 0)
    meng = lambda n: (np.array(ia[n]) + (v - va)) * (1 - u) + (np.array(ib[n]) + (v - vb)) * u
    info = {n: (meng(n).tolist() if isinstance(ia[n], list) else ia[n] * (1 - u) + ib[n] * u) for n in ia}
    return uit, info


def lees_tekening(o):
    """(beeld, ankerpunten) van een opdracht; de laatste paar blijven in het geheugen."""
    C = T._cache.setdefault('onkels', {})
    s = o['uit'] if 'tussen' not in o else (o['tussen'][0]['uit'], o['tussen'][1]['uit'], o['tussen'][2])
    if s not in C:
        if 'tussen' in o:
            A, B, u = o['tussen']
            r = lees_tekening(A) if A['uit'] == B['uit'] else tussenbeeld(lees_tekening(A), lees_tekening(B), u)
        else:
            with open(o['uit'] + '.json') as f:
                r = T.lees(o['uit'] + '.png'), json.load(f)
        while len(C) > 4:
            C.pop(next(iter(C)))
        C[s] = r
    return C[s]


def render_onkel(opdrachten, werkers):
    opdrachten = [p for o in opdrachten for p in (o['tussen'][:2] if 'tussen' in o else (o,))]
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


def ademwolkjes(fr, spec, laag, t, info, x, y, z, film):
    """Buiten in de kou komt er na elk stuk zin een wolkje uit zijn mond."""
    a = spec.get('achtergrond', '')
    if not film or spec.get('stijl') != 'jaren50' or not spec.get('leefdecor', True) or (a if isinstance(a, str) else a.get('naam')) not in Ld.BUITEN:
        return
    t = int(t * tekeningen(spec) + 1e-6) / tekeningen(spec)
    for s in stemmen(spec, laag):
        W = woordtijden(s) or []
        for i, (t0, d, _) in enumerate(W):
            if i + 1 == len(W) or W[i + 1][0] - t0 - d > .16:                       # hier stopt hij even met praten
                na = t - s['van'] - t0 - d + .06
                if 0 < na < .95:
                    hoed, voet = np.array(info['hoed']), np.array(info['voet'])
                    hoofd = np.linalg.norm(voet - hoed) * z
                    mx, my = (hoed - voet) * z + (x, y)
                    mond = np.array((mx + ADEM[0] * hoofd, my + ADEM[1] * hoofd))
                    if min(np.linalg.norm((np.array(info[k]) - voet) * z + (x, y) - mond) for k in 'LR') < .30 * hoofd:
                        continue                                                    # hand bij de mond met een wolkje lijkt op roken
                    Ld.adem(fr, *mond, na, .115 * hoofd)


def teken_onkel(fr, spec, laag, t, film, kwaliteit):
    W, H = spec['_maat']
    o = onkel_opdracht(spec, laag, t, film, kwaliteit)
    l, info = lees_tekening(o)
    hoogte = nu(laag.get('hoogte', .62), t)
    z = hoogte / hoogste(laag.get('hoogte', .62)) / kwaliteit['schaal']
    zs, cx, cy = spec.get('_shot', (1., .5, .5))
    z *= zs / tekenmaat(shot_basis(spec, t))                           # de tekening is voor dit shot al groter gemaakt
    x, y, m = nu(laag.get('x', .5), t) * W, nu(laag.get('y', .95), t) * H, hoogte * H / LENGTE
    x, y, m, hoogte = ((x / W - cx) * zs + .5) * W, ((y / H - cy) * zs + .5) * H, m * zs, hoogte * zs
    x0, y0, (dx, dy) = x, y, Ok.verzet(spec, t, W, hoogte * H)          # de eerste seconde: hij springt uit de sneeuw of het beeld in
    op, pers = Ok.mee(spec, t)                                          # en bij een ander decor springt hij mee
    x, y = x + dx, y + dy - op * hoogte * H
    diep = Ok.onder_de_grond(spec, t)
    if lichtspec(spec):
        if laag.get('schaduw', True) and y < H * 1.3 and not diep:
            slagschaduw(fr, l, info['voet'], x, y, z, spec, W, H)
        sleutel = (o['uit'], shot_basis(spec, t), int(t * tekeningen(spec) + 1e-6))      # het licht verandert per tekening, niet per beeld
        if T._cache.get('belicht', (None,))[0] != sleutel:
            T._cache['belicht'] = (sleutel, belicht(l, info['voet'], x, y, spec, t, W, H))
        l = T._cache['belicht'][1]
    lucht = min(1, max(0, info['sprong'], 5 * op))
    if laag.get('schaduw', True) and not diep:
        T.schaduw(fr, x, y0 + .015 * m, m * .42 * (1 - .7 * lucht), .5 * (1 - .8 * lucht))
    grond = fr[max(0, int(y0)):].copy() if diep else None
    T.leg(fr, l, info['voet'], x, y, z, pers=pers)
    if diep:                                                            # wat onder de sneeuw zit zie je niet
        fr[max(0, int(y0)):] = grond
    Ok.ervoor(fr, spec, t, x0, y0, hoogte * H, bool(spec.get('nacht') and lichtspec(spec)))
    spec['_hoed'] = *((np.array(info['hoed']) - info['voet']) * z * (1, 1 - pers) + (x, y)), m      # daar kan het maatje op zitten
    ademwolkjes(fr, spec, laag, t, info, x, y, z, film)
    if laag.get('vast'):           # ding in de hand, bv. {"naam": "pint", "hand": "L", "breedte": .2}
        v = laag['vast']
        px, py = (np.array(info[v.get('hand', 'L')]) - info['voet']) * z + (x, y)
        d = T.ding(v['naam'])
        b = v.get('breedte', .2) * hoogte * H
        ax, ay = v.get('anker', (.5, .7))
        if lichtspec(spec):
            n = d.shape
            d = ding_in_licht(d, px, py, b, spec, t)
            f = min(1., b / n[1] * 1.15) if b / n[1] * 1.15 < .95 else 1.
            b *= d.shape[1] / (n[1] * f)                       # de lichtrand kreeg wat lucht om het ding heen
            ax, ay = (40 + ax * n[1] * f) / d.shape[1], (40 + ay * n[0] * f) / d.shape[0]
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


def s_in_decor(l):
    return l['soort'] not in SCHERM + ('onkel', 'maatje', 'sneeuw', 'raam', 'vuurgloed', 'wimpels')


def voorgrond(fr, d, x, y, breedte, wazig, donker):
    """Ding vlak voor de camera: groot, onscherp en donker, zoals het voorste vlak van een multiplane-camera."""
    def maak():
        k = min(1., breedte / d.shape[1])
        g = cv2.resize(d, (max(1, int(d.shape[1] * k)), max(1, int(d.shape[0] * k))), interpolation=cv2.INTER_AREA)
        p = int(wazig * 3)
        g = cv2.GaussianBlur(cv2.copyMakeBorder(g, p, p, p, p, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)), (0, 0), wazig)
        g[..., :3] = (g[..., :3] * np.array((.62, .45, .5), np.float32) * (1 - donker) ).astype(np.uint8)
        return g
    g = T.onthoud(('voorgrond', id(d), int(breedte), wazig, donker), maak)
    T.plak(fr, g, x, y, max(1., breedte / d.shape[1]))


def teken_laag(fr, spec, l, t, film, kwaliteit):
    W, H = spec['_maat']
    van, tot, pop = l.get('van', 0), l.get('tot'), 1.
    if film or spec.get('_moment') is not None:
        if t < van or (tot is not None and t >= tot):
            return
        if van > 0 and l['soort'] not in ('onkel', 'sneeuw', 'schaduw', 'maatje'):      # springt in beeld
            pop = .72 + .28 * Hd.terug((t - van) / .3)      # begint al bijna op maat, dus geen piepklein bordje
    if l['soort'] == 'prent':     # standaard rechts naast Onkel, tussen bord en ondertitel
        l = {'x': .755, 'y': .455, **l}
    if l['soort'] == 'zon' and Zl.past(spec, l):      # in de lucht, achter de bergen en de bomen
        dx, dy, _ = kamera(t, spec.get('duur', 10))
        return Zl.teken(fr, spec, l, Zl.past(spec, l), t, (-.55 * dx, -.55 * dy))
    if '_buiten_clip' in l and not clip_op(spec, t):
        l = {**l, **l['_buiten_clip']}
    if s_in_decor(l):
        l = in_shot(l, spec, t)
    x, y, r = nu(l.get('x', .5), t) * W, nu(l.get('y', .5), t) * H, nu(l.get('draai', 0), t)
    s = l['soort']
    if s == 'onkel':
        teken_onkel(fr, spec, l, t, film, kwaliteit)
    elif s == 'kraai':
        p = l.get('pose', 'zit0')
        p = KRAAI_VLUCHT[int(t * 12 + 1e-6) % 6] if p == 'vlieg' else p
        T.kraai(fr, p, x, y, nu(l.get('hoogte', .12), t) * H * pop, l.get('spiegel', False), r)
    elif s == 'maatje':
        if spec.get('_hoed'):
            hx, hy, m = spec['_hoed']
            Mj.teken(fr, l, t, hx, hy - MAATJE_OP * m, Mj.HOOGTE * H * spec.get('_shot', (1.,))[0], lambda d, a, b, w: ding_in_licht(d, a, b, w, spec, t))
    elif s == 'ding':
        d, b = T.ding(l['naam']), nu(l.get('breedte', .3), t) * W
        g = ding_in_licht(d, x, y, b, spec, t) if l.get('belicht', True) else d
        T.plak(fr, g, x, y, b * pop / (d.shape[1] if g is d else g.shape[1] - 80), r)
    elif s == 'voorgrond':
        voorgrond(fr, T.ding(l['naam']), x, y, l.get('breedte', .8) * W, l.get('wazig', 9), l.get('donker', .35))
    elif s == 'tekst':
        sz = int(l.get('grootte', .1) * W)
        f = dict(slab=T.SLAB, gotisch=T.GOTISCH, gewoon=T.TEKST)[l.get('letter', 'slab')]
        kl = T.KLEUR.get(l.get('kleur', 'rood'), l.get('kleur'))
        R = T.regels(l['tekst'], f, sz, l.get('breedte', .88) * W)
        for i, regel in enumerate(R):
            g = T.letters(regel, f, sz, tuple(kl), max(2, sz // 11), max(2, sz // 9), sz // 14 if l.get('golf') else 0)
            T.plak(fr, g, x, y + (i - (len(R) - 1) / 2) * sz * 1.28, min(1., .95 * W / g.shape[1]) * pop, r)
    elif s == 'ondertitel':
        sz, breed, yb = int(l.get('grootte', .062) * W), l.get('breedte', .76) * W, l.get('y', .79)
        tekst = l['tekst']
        if film or spec.get('_moment') is not None:
            tekst = T.ondertitel_deel(tekst, sz, breed, max_regels=l.get('regels', 2), voortgang=(t - van) / max(.1, (tot or spec.get('duur', t + 1)) - van))
            if H / W > 1.6 and not l.get('vrij'):
                yb = min(yb, .83 if spec.get('_naast') and 'x' in l else .80)          # de onderste 320 van 1920 beeldpunten zijn voor de knoppen van Instagram
        if spec.get('tekstballon'):
            T.tekstballon(fr, tekst, sz, yb * H, breed, l.get('x', .5) * W, punt='x' in l or bool(spec.get('_naast') and not clip_op(spec, t)), hoogste=l.get('regels', 2) if 'x' in l else 0, pop=.9 + .1 * min(1., (t - van) / .14) if film else 1.)
        else:
            T.ondertitel(fr, tekst, sz, yb * H, breed, l.get('x', .5) * W)
    elif s == 'bord':
        g = T.bord(l.get('kop', ''), l.get('tekst', ''), int(l.get('breedte', .8) * W), l.get('stijl', 'papier'), l.get('tag', ''), bool(l.get('plat')), l.get('klein', ''))
        zwaai = 0.
        if l.get('touw') and spec.get('vloeiend') and film:      # zakt aan zijn touwen naar beneden, schommelt uit en gaat weer omhoog
            pop, weg = 1., y + g.shape[0] / 2 + 30
            if van > 0:
                d = t - van
                y -= weg * (1 - Hd.terug(d / .5)) if d < .5 else 0
                zwaai = 2.4 * math.exp(-2.6 * d) * math.sin(8.5 * d)
            if tot is not None and tot - t < .2 and tot < spec.get('duur', 0) - .1:
                y -= weg * (1 - (tot - t) / .2) ** 2
            r += zwaai
            x += math.tan(math.radians(zwaai)) * y       # het draaipunt is de bovenrand van het beeld
        if l.get('touw'):          # hangt aan twee touwen vanaf de bovenrand
            ca, sa = math.cos(math.radians(r)), math.sin(math.radians(r))
            for k in (-1, 1):
                px, py = k * g.shape[1] * .40, 12 - g.shape[0] / 2
                a = (int(nu(l.get('x', .5), t) * W + k * g.shape[1] * .36), -20), (int(x + ca * px + sa * py), int(y - sa * px + ca * py))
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
        if spec.get('_weerbeeld'):
            Wb.lucht(fr, spec['_weerbeeld'], t, tekeningen(spec))
        else:
            T.sneeuw(fr, t, l.get('aantal', 200), tekeningen(spec))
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
    elif s == 'clip':             # vult het hele beeld, zie clip_op
        pass
    elif s == 'keuze':            # A of B bij de vraag aan het eind, zie keuze.py
        Kz.teken(fr, l, t, x, y, W, pop, film)
    elif s == 'prent':            # getekend kaartje bij de zin: prent, waarde, bij (zie prent.py)
        u = (t - van - .15) / 1.1 if film else 1.
        T.plak(fr, Pr.kaartje(l, u, t - van - 1.25 if film else 0.), x, y, nu(l.get('breedte', .42), t) * W / Pr.B * pop, r - 1.5)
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
        zx, zy, zr = (x, y + r * .3, r * .74) if soort == 'zon' else (x - r * .42, y - r * .30, r * .66)     # bij zonwolk steekt de zon boven de wolk uit
        cv2.circle(fr, (int(zx), int(zy)), int(zr), (80, 212, 254), -1, cv2.LINE_AA)
        cv2.circle(fr, (int(zx), int(zy)), int(zr), T.INKT, max(2, int(r / 9)), cv2.LINE_AA)
    if soort == 'zonwolk':
        T.wolk(fr, x + r * .32, y + r * .42, r / 160, (250, 250, 248))
    elif soort != 'zon':
        T.wolk(fr, x + r * .1, y + r * .1, r / 120, (250, 250, 248) if soort != 'regen' else (215, 215, 220))
    if soort == 'sneeuw':
        for k in (-1, 0, 1):
            cx, cy = x + k * r * .55, y + r * 1.05
            for a in (0, 60, 120):
                d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * r * .2
                cv2.line(fr, (int(cx - d[0]), int(cy - d[1])), (int(cx + d[0]), int(cy + d[1])), (190, 120, 60), max(2, int(r / 10)), cv2.LINE_AA)


def _weerkaartje(naam, temp, icoon, sz):
    """Papieren kaartje met een plaatsnaam en de temperatuur; met icoon als er een soort weer is meegegeven."""
    def maak():
        n = T.letters(naam, T.TEKST, sz, T.KLEUR['inkt'], 0, 0)
        g = T.letters(f'{temp}°', T.TEKST, sz, (32, 88, 168) if temp < 0 else (176, 44, 32), max(1, sz // 34), 0)
        rand, ruim = int(sz * .42), int(sz * .34)
        ir = sz * .52 if icoon else 0
        w = int(2 * rand + n.shape[1] + ruim + g.shape[1] + (ruim * .6 + ir * 2.7 if ir else 0))
        h = int(sz * (1.95 if ir else 1.5))
        k = np.zeros((h + 6, w + 6, 4), np.uint8)
        k[6:, 6:] = (*T.INKT, 90)                            # zachte slagschaduw
        k[:h, :w] = (222, 246, 255, 255)
        cv2.rectangle(k, (0, 0), (w - 1, h - 1), (*T.INKT, 255), max(3, sz // 12) * 2)
        vlak = k[..., :3].copy()
        T.plak(vlak, n, rand + n.shape[1] / 2, h / 2)
        T.plak(vlak, g, rand + n.shape[1] + ruim + g.shape[1] / 2, h / 2)
        if ir:
            _weer_icoon(vlak, icoon, w - rand - ir * 1.2, h / 2 - ir * .3, ir)
        a = k[..., 3:].astype(np.float32) / 255
        return np.dstack([(vlak * a).astype(np.uint8), k[..., 3]])
    return T.onthoud(('weerkaartje', naam, temp, icoon, sz), maak)


def _kruist(a, b, c, d):
    zij = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return zij(a, b, c) * zij(a, b, d) < 0 and zij(c, d, a) * zij(c, d, b) < 0


def _raakt(p, q, R):
    """Loopt de lijn p-q door rechthoek R?"""
    return any(R[0] < p[0] + (q[0] - p[0]) * k / 24 < R[2] and R[1] < p[1] + (q[1] - p[1]) * k / 24 < R[3] for k in range(25))


def _kaartjes_plek(pins, maten, alle, bw, bh):
    """Zoekt voor elk kaartje een vrije plek: niet over een ander kaartje of een pin, met een korte lijn die geen andere lijn kruist."""
    m, r = bw * .025, bw * .017

    def beste(i, plek):
        (px, py), (w, h), keus = pins[i], maten[i], None
        for cx in np.linspace(m + w / 2, bw - m - w / 2, 20).tolist():
            for cy in np.linspace(m + h / 2, bh - m - h / 2, 22).tolist():
                R = (cx - w / 2 - 6, cy - h / 2 - 6, cx + w / 2 + 6, cy + h / 2 + 6)
                eind = (min(max(px, R[0] + 18), R[2] - 18), min(max(py, R[1] + 6), R[3] - 6))
                s = math.hypot(px - eind[0], py - eind[1])
                s += 4000 * sum(R[0] - r < a < R[2] + r and R[1] - r < b < R[3] + r for a, b in alle)
                s += 6000 * sum(min(R[2], R2[2]) > max(R[0], R2[0]) and min(R[3], R2[3]) > max(R[1], R2[1]) for j, (_, R2, _) in plek.items() if j != i)
                if keus and s >= keus[0]:
                    continue
                s += 900 * sum(_raakt((px, py), eind, (a - r, b - r, a + r, b + r)) for a, b in alle if (a, b) != (px, py))
                for j, (_, R2, e2) in plek.items():
                    if j != i:
                        s += 1500 * (_kruist((px, py), eind, pins[j], e2) + _raakt((px, py), eind, R2) + _raakt(pins[j], e2, R))
                if keus is None or s < keus[0]:
                    keus = (s, R, eind)
        return keus
    best = None
    hussel = np.random.default_rng(5)
    for poging in range(16):                                                       # begint steeds met een ander kaartje
        plek = {}
        volgorde = sorted(range(len(pins)), key=lambda i: pins[i][0]) if poging == 0 else hussel.permutation(len(pins)).tolist()
        for ronde in range(3):                                                     # eerst neerleggen, daarna nog twee keer verschuiven
            for i in volgorde:
                plek[i] = beste(i, plek)
        som = sum(beste(i, plek)[0] for i in volgorde)
        if best is None or som < best[0]:
            best = (som, plek)
        if som < 900:                                                              # niets raakt elkaar: goed genoeg
            break
    return {i: v[1:] for i, v in best[1].items()}


def kaart(fr, l, t, x, y, bw):
    """Kaart met pins. pins: [{naam, lat, lon, icoon, temp}]; licht: [[t, i]] = vanaf t licht pin i op
    (-1 = overzicht: alle pins met een kaartje). Elk kaartje hangt met een lijntje aan zijn eigen pin."""
    bw = int(bw)
    if bw < 40:
        return
    basis = _kaart_basis(bw)
    bh = basis.shape[0]
    x0, y0 = x - bw / 2, y - bh / 2
    T.plak(fr, basis, x, y)
    proj, _ = _kaart_proj(bw)
    licht, sinds = -1, l.get('van', 0) or 0
    for tt, i in l.get('licht', []):
        if t >= tt:
            licht, sinds = i, max(tt, l.get('van', 0) or 0)
    pins = l.get('pins', [])
    pos = [proj(p['lon'], p['lat']) for p in pins]
    toon = [licht] if 0 <= licht < len(pins) else list(range(len(pins)))
    sz = int(bw * (.075 if licht != -1 else .056 if len(pins) <= 6 else .046))
    beeld = {i: _weerkaartje(pins[i]['naam'], pins[i].get('temp', 0), pins[i].get('icoon') if licht != -1 else None, sz) for i in toon}
    plek = T.onthoud(('kaartjes', bw, licht, sz, json.dumps(pins, sort_keys=True)), lambda: dict(zip(toon, (
        v for _, v in sorted(_kaartjes_plek([pos[i] for i in toon], [beeld[i].shape[1::-1] for i in toon], pos, bw, bh).items())))))
    op = {i: min(1., max(0., (t - sinds - .09 * k) / .22)) for k, i in enumerate(toon)}      # de kaartjes komen een voor een op
    dik = max(3, bw // 240)
    for i in toon:
        (_, eind), (px, py), u = plek[i], pos[i], op[i]
        if u > 0:
            q = (int(x0 + px + (eind[0] - px) * u), int(y0 + py + (eind[1] - py) * u))
            cv2.line(fr, (int(x0 + px), int(y0 + py)), q, T.INKT, dik, cv2.LINE_AA)
    for i in sorted(range(len(pins)), key=lambda i: i == licht):                             # de oplichtende pin bovenop
        px, py = int(x0 + pos[i][0]), int(y0 + pos[i][1])
        r = bw * (.022 if i == licht else .014)
        if i == licht:
            puls = .5 + .5 * math.sin(t * 6)
            cv2.circle(fr, (px, py), int(r * (2.1 + .5 * puls)), (80, 212, 254), max(3, int(r / 4)), cv2.LINE_AA)
        cv2.circle(fr, (px, py), int(r), (52, 48, 214), -1, cv2.LINE_AA)
        cv2.circle(fr, (px, py), int(r), T.INKT, max(2, int(r / 4)), cv2.LINE_AA)
    for i in toon:
        R, u = plek[i][0], op[i]
        if u > .05:
            z = u if u >= 1 else u * (1 + .5 * (1 - u))                                    # veert een klein beetje na
            T.plak(fr, beeld[i], x0 + (R[0] + R[2]) / 2, y0 + (R[1] + R[3]) / 2, z)


# ---------- stijl "jaren50": oude kersttekenfilm. Onkel zelf wordt niet anders getekend.
SCHERM = ('ondertitel', 'bord', 'tekst', 'kaart', 'prent', 'keuze')          # liggen op het filmbeeld, bewegen niet mee met de camera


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
    cv2.insertChannel(cv2.LUT(cv2.extractChannel(hsv, 1), np.clip(np.arange(256) * 125 // 100, 0, 255).astype(np.uint8)), hsv, 1)
    fr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    H, W = fr.shape[:2]
    k = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
    helder = np.clip((k.max(axis=2, keepdims=True) - 200) / 55, 0, 1) * k
    gloed = cv2.GaussianBlur(helder, (0, 0), 9) * np.array((.55, .8, 1.05), np.float32) * .7
    return fr, cv2.convertScaleAbs(cv2.resize(np.minimum(gloed, 255).astype(np.float32), (W, H)))


def nacht(fr, ramen_vanaf=.45):
    """Blauwe nacht: alles koud blauw-paars, behalve warme heldere ramen (onder ramen_vanaf); hun licht valt op de sneeuw."""
    H, W = fr.shape[:2]
    lum = cv2.transform(fr, np.array([[.11, .59, .30]], np.float32))
    x = np.arange(256, dtype=np.float32) / 255
    tabel = 255 * (x[:, None] ** 1.15 * np.array((1.0, .62, .5), np.float32) * 1.05 + np.array((.06, .02, .03), np.float32))
    uit = cv2.LUT(cv2.merge([lum] * 3), np.clip(tabel.round(), 0, 255).astype(np.uint8)[None])
    y0 = int(ramen_vanaf * H)                            # daarboven geen ramen, dus geen gele avondlucht
    if y0 >= H:
        return uit
    d = fr[y0:]
    geel = cv2.LUT(cv2.subtract(d[..., 2], d[..., 0]), np.clip((x - .12) / .12 * 255, 0, 255).round().astype(np.uint8))
    m = cv2.multiply(cv2.LUT(lum[y0:], np.clip((x - .62) / .15 * 255, 0, 255).round().astype(np.uint8)), geel, scale=1 / 255)
    raam = np.zeros((H, W), np.uint8)
    raam[y0:] = m
    if m.any():
        warm = cv2.LUT(d, np.clip(255 * x[:, None] * np.array((.75, 1.0, 1.1), np.float32), 0, 255).round().astype(np.uint8)[None])
        m3 = cv2.merge([m] * 3)
        uit[y0:] = cv2.add(cv2.multiply(uit[y0:], 255 - m3, scale=1 / 255), cv2.multiply(warm, m3, scale=1 / 255))
        k = cv2.GaussianBlur(cv2.resize(raam, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 7)
        spil = k[..., None] * np.array((.25, .62, .95), np.float32) * .55
        uit = cv2.add(uit, cv2.resize(spil, (W, H)).round().astype(np.uint8))
    return uit


def hoeken_en_raster(fr):
    """Donkere hoeken en een heel fijn raster, zoals een oude afdruk."""
    H, W = fr.shape[:2]
    def maak():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        v = np.clip(np.hypot((xx / W - .5) * 1.1, (yy / H - .5) * .9) - .28, 0, 1)
        m = 1 - .9 * v ** 1.4
        m *= 1 - .035 * (((xx.astype(np.int32) + yy.astype(np.int32)) % 3) == 0)
        return cv2.merge([m.astype(np.float32)] * 3)
    return cv2.multiply(fr, T.onthoud(('j50hoeken', W, H), maak), dtype=cv2.CV_8U)


def schuif(fr, dx, dy, z=1.):
    H, W = fr.shape[:2]
    M = np.array([[z, 0, W / 2 * (1 - z) + dx], [0, z, H / 2 * (1 - z) + dy]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def beeld_jaren50(fr, spec, t, film, kwaliteit):
    lagen = spec.get('lagen', [])
    ACHTER, LICHT = ('raam', 'vuurgloed'), ('lantaarn', 'sneeuw')
    if spec.get('nacht') and lichtspec(spec):      # met een lichtbron houdt Onkel 's nachts zijn eigen kleuren
        LICHT += ('onkel', 'maatje')
    for l in lagen:                                # achterste vlak: decor + ramen + vuurgloed
        if l['soort'] in ACHTER:
            teken_laag(fr, spec, l, t, film, kwaliteit)
    dx, dy, z = kamera(t, spec.get('duur', 10))
    sz, cx, cy = spec['_shot'] = shot_op(spec, t)
    if sz > 1:                                     # dichterbij: het decor zoomt mee
        H, W = fr.shape[:2]
        fr = cv2.warpAffine(fr, np.array([[sz, 0, W * (.5 - cx * sz)], [0, sz, H * (.5 - cy * sz)]]), (W, H), flags=cv2.INTER_CUBIC,
                            borderMode=cv2.BORDER_REPLICATE)
    fr = schuif(fr, -.55 * dx, -.55 * dy, 1.0)    # het decor beweegt minder dan de voorgrond (multiplane)
    gloed, geschilderd = None, not lichtspec(spec)
    for l in lagen:
        if not geschilderd and l['soort'] in ('lichtjes', 'onkel'):
            fr, geschilderd = lichtplas(fr, spec, t), True         # lampjes en Onkel komen in het geschilderde licht
        if l['soort'] == 'wimpels' and sz > 1.15 or l['soort'] == 'voorgrond':
            continue
        if l['soort'] in SCHERM or l['soort'] in ACHTER or (spec.get('nacht') and l['soort'] in LICHT):
            continue
        if l['soort'] == 'onkel' and gloed is None:
            fr, gloed = technicolor(fr)            # kleuren van het decor, Onkel zelf blijft zoals hij is
            fr = cv2.add(fr, gloed)                # gloed achter Onkel, niet over hem
            gloed = False
        teken_laag(fr, spec, l, t, film, kwaliteit)
    if spec.get('nacht'):                          # buitenshot in de blauwe nacht; lantaarn en sneeuw daarna
        n_ = spec['nacht']
        fr = nacht(fr, n_.get('ramen_vanaf', .45) if isinstance(n_, dict) else .45)
        if film and spec.get('_vuurwerk') and Vw.buiten(spec):
            fr = Vw.teken(fr, spec, t, tekeningen(spec))
        for l in lagen:
            if l['soort'] in LICHT:
                teken_laag(fr, spec, l, t, film, kwaliteit)
    if gloed is None:
        fr, gloed = technicolor(fr)
    g = np.random.default_rng(int(t * FPS + 1e-6) + 313)
    flikker = 1 + (.022 * g.normal() if film else 0)
    if film and spec.get('vloeiend'):              # het licht ademt zacht, zonder bij elk beeld te verspringen
        flikker = 1 + .008 * math.sin(2 * math.pi * t / 2.3) + .005 * math.sin(2 * math.pi * t / 1.07 + 1)
    fr = cv2.convertScaleAbs(fr if gloed is False else cv2.add(fr, gloed), alpha=flikker)
    fr = schuif(fr, dx, dy, z)
    for l in lagen:                                # voorste vlak beweegt het meest
        if l['soort'] == 'voorgrond':
            teken_laag(fr, spec, {**l, 'x': nu(l.get('x', .5), t) + 2.2 * dx / fr.shape[1], 'y': nu(l.get('y', .5), t) + 2.2 * dy / fr.shape[0]}, t, film, kwaliteit)
    if spec.get('_weerbeeld'):                     # sneeuwbui, zon of kou van de plaats die op de kaart oplicht
        fr = Wb.ervoor(fr, spec['_weerbeeld'], t, tekeningen(spec))
    fr = hoeken_en_raster(fr)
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


def titelduur(spec):
    """Seconden die de openingstitel vóór de eerste scène inneemt; een titel als band ligt over de scène heen en kost geen tijd."""
    c = spec.get('titel')
    return c.get('duur', 2.4) if c and c.get('vorm') not in ('band', 'vraag') else 0


def titelband(fr, spec, t):
    """De naam op een rood bord met gouden rand, boven in de eerste scène. Hangt er vanaf het eerste beeld (dus ook op de omslag) en
    wordt daarna omhooggetrokken, met een klein zakje vooraf."""
    W, H = spec['_maat']
    c = spec['titel']
    weg = c.get('duur', 1.8)
    if t >= weg:
        return fr
    b, h = int(W * .88), int(W * .235)

    def bord():
        p, rand = np.zeros((h + 24, b + 24, 4), np.uint8), 12
        y, x = np.mgrid[0:h, 0:b].astype(np.float32)
        doek = np.array((30, 24, 120), np.float32) * np.clip(1.22 - .75 * np.hypot((x - b / 2) / b, (y - h / 2) / h), .4, 1.2)[..., None]
        p[rand:rand + h, rand:rand + b, :3], p[rand:rand + h, rand:rand + b, 3] = doek.astype(np.uint8), 255
        cv2.rectangle(p, (rand, rand), (rand + b, rand + h), (*T.INKT[:3], 255), 9, cv2.LINE_AA)
        for d, dik in ((16, 7), (30, 3)):
            cv2.rectangle(p, (rand + d, rand + d), (rand + b - d, rand + h - d), (60, 170, 225, 255), dik, cv2.LINE_AA)
        g = T.letters(c.get('tekst', 'De Ski-Schnitzel'), T.GOTISCH, int(W * .115), (250, 214, 120), 10, 12)
        z = min(1., .86 * b / g.shape[1])
        g = cv2.resize(g, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
        y0, x0 = (p.shape[0] - g.shape[0]) // 2, (p.shape[1] - g.shape[1]) // 2
        deel = p[y0:y0 + g.shape[0], x0:x0 + g.shape[1], :3]
        deel[:] = (g[..., :3] + deel * (1 - g[..., 3:] / 255.)).clip(0, 255).astype(np.uint8)
        return p
    l = T.onthoud(('titelband', W, H, c.get('tekst')), bord)
    u = max(0., (t - weg + .42) / .42)                       # eerst even zakken, dan snel omhoog
    y = H * .125 + H * (.018 * math.sin(math.pi * min(1, u / .4)) - .34 * max(0, (u - .3) / .7) ** 2)
    draai = 1.1 * math.sin(2 * math.pi * .7 * t) * math.exp(-.8 * t)
    for k in (-.3, .3):                                      # de touwen
        cv2.line(fr, (int(W * (.5 + k)), 0), (int(W * (.5 + k)), int(max(0, y - h * .45))), T.INKT, 13, cv2.LINE_AA)
        cv2.line(fr, (int(W * (.5 + k)), 0), (int(W * (.5 + k)), int(max(0, y - h * .45))), (92, 142, 190), 7, cv2.LINE_AA)
    T.plak(fr, l, W / 2, y, 1., draai)
    return fr


def vraagbord(fr, spec, t):
    """Titel met "vorm": "vraag": de film begint meteen met Onkel en een korte vraag groot op een rood bord, dus ook op de omslag.
    De camera veert in het eerste halve seconde naar achteren; na "duur" seconden (standaard 3) gaat het bord omhoog en komt het gewone bord."""
    W, H = spec['_maat']
    c = spec['titel']
    weg = c.get('duur', 3.)
    if t < .5:
        z = 1 + .16 * (1 - Hd.zacht(t / .5))
        fr = cv2.warpAffine(fr, np.float32([[z, 0, W * .36 * (1 - z)], [0, z, H * .45 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if t >= weg:
        return fr

    def bord():
        b, sz = int(W * .90), int(W * .098)
        woorden, regels = c.get('tekst', '').split(), []
        n = 1 if len(c.get('tekst', '')) <= 15 else 2 if len(c.get('tekst', '')) <= 34 else 3                  # regels ongeveer even lang
        while woorden:
            doel = len(' '.join(woorden)) / max(1, n - len(regels))
            k = min(range(1, len(woorden) + 1), key=lambda q: abs(len(' '.join(woorden[:q])) - doel)) if len(regels) < n - 1 else len(woorden)
            regels.append(' '.join(woorden[:k]))
            woorden = woorden[k:]
        L = [T.letters(r, T.TEKST, sz, (255, 246, 222), 9, 0) for r in regels]
        z = min(1., .86 * b / max(g.shape[1] for g in L))
        L = [T.letters(c.get('naam', 'De Ski-Schnitzel'), T.GOTISCH, int(W * .046), (250, 214, 120), 5, 0)] + [cv2.resize(g, None, fx=z, fy=z, interpolation=cv2.INTER_AREA) for g in L]
        stap = int(sz * z * 1.16)
        h, rand = int(W * .098) + stap * len(regels) + int(W * .035), 12
        p = np.zeros((h + 24, b + 24, 4), np.uint8)
        y, x = np.mgrid[0:h, 0:b].astype(np.float32)
        doek = np.array((30, 24, 120), np.float32) * np.clip(1.22 - .75 * np.hypot((x - b / 2) / b, (y - h / 2) / h), .4, 1.2)[..., None]
        p[rand:rand + h, rand:rand + b, :3], p[rand:rand + h, rand:rand + b, 3] = doek.astype(np.uint8), 255
        cv2.rectangle(p, (rand, rand), (rand + b, rand + h), (*T.INKT[:3], 255), 9, cv2.LINE_AA)
        for d, dik in ((16, 7), (30, 3)):
            cv2.rectangle(p, (rand + d, rand + d), (rand + b - d, rand + h - d), (60, 170, 225, 255), dik, cv2.LINE_AA)
        for i, g in enumerate(L):
            m = rand + (int(W * .062) if i == 0 else int(W * .098) + stap * (i - 1) + stap // 2)
            y0, x0 = max(0, m - g.shape[0] // 2), (p.shape[1] - g.shape[1]) // 2
            deel = p[y0:y0 + g.shape[0], x0:x0 + g.shape[1], :3]
            g = g[:deel.shape[0]]
            deel[:] = (g[..., :3] + deel * (1 - g[..., 3:] / 255.)).clip(0, 255).astype(np.uint8)
        return p
    l = T.onthoud(('vraagbord', W, H, c.get('tekst'), c.get('naam')), bord)
    h = l.shape[0]
    u = max(0., (t - weg + .42) / .42)
    y = H * .066 + h / 2 + H * (.018 * math.sin(math.pi * min(1, u / .4)) - .42 * max(0, (u - .3) / .7) ** 2)
    draai = 1.3 * math.sin(2 * math.pi * .7 * t) * math.exp(-.8 * t)
    for k in (-.3, .3):
        for kleur, dik in ((T.INKT, 13), ((92, 142, 190), 7)):
            cv2.line(fr, (int(W * (.5 + k)), 0), (int(W * (.5 + k)), int(max(0, y - h * .45))), kleur, dik, cv2.LINE_AA)
    T.plak(fr, l, W / 2, y, 1., draai)
    return fr


def met_vraag(spec):
    """Bij een titel met "vorm": "vraag" wacht het eerste gewone bord tot het vraagbord weg is."""
    c = spec.get('titel')
    if c and c.get('vorm') == 'vraag':
        weg = c.get('duur', 3.)
        for l in spec.get('lagen', []):
            if l['soort'] in ('bord', 'prent') and l.get('van', 0) < weg and (l.get('tot') or 1e9) > weg + 1.5:
                l['van'] = weg
    return spec


def voorduur(spec):
    """Seconden vóór de hoofdscène: openingstitel + voorshots."""
    return titelduur(spec) + sum(v['duur'] for v in spec.get('voorshots', []))


def voorshot_spec(spec, v):
    return {**{k: w for k, w in spec.items() if k not in ('titel', 'voorshots', 'geluid', '_tellen')}, **v}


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


def rondje(fr, spec, t, film, kwaliteit):
    """"rondje": true bij een film die met een vraag begint: in de laatste halve seconde waait het slotbeeld weg en staat het allereerste beeld er weer.
    Speelt de film opnieuw af, dan zie je geen harde overgang. Praat Onkel tot vlak voor het eind, dan gebeurt er niets."""
    begin = spec.get('duur', 0) - 1 / FPS - VEEG
    if not spec.get('rondje') or not film or spec.get('voorshots') or t <= begin:
        return fr
    laatste = max((s['van'] + w[-1][0] + w[-1][1] for l in spec['lagen'] if l['soort'] == 'onkel' for s in stemmen(spec, l) for w in [woordtijden(s)] if w), default=None)
    if laatste is None or laatste > begin - .8:
        return fr
    eerste = T.onthoud(('rondje', id(spec)), lambda: vraagbord(eerste_beeld(spec, 0., film, kwaliteit), spec, 0.))
    return sneeuwveeg(fr, eerste, min(1., (t - begin) / VEEG))


def met_titel(spec, t, film, kwaliteit):
    """Beeld op tijd t van de hele film, inclusief openingstitel en iris naar de eerste scène."""
    td = titelduur(spec)
    if t >= td:
        fr = eerste_beeld(spec, t - td, film, kwaliteit)
        if spec.get('titel') and not td:
            return rondje(vraagbord(fr, spec, t), spec, t, film, kwaliteit) if spec['titel'].get('vorm') == 'vraag' else titelband(fr, spec, t)
        return fr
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
    return T.oude_film(fr, int(t * FPS + 1e-6), krassen=film, rustig=bool(spec.get('vloeiend')))


CLIPS = os.path.join(T.BEELDEN, 'clips')
_band = {}                        # per proces: het open clipje en het nummer van het volgende beeld


def clip_op(spec, t):
    """De laag "clip" die op tijd t het hele beeld vult (een vooraf getekend shot, zoals Onkel op ski's), of None."""
    for l in spec.get('lagen', []):
        if l['soort'] == 'clip':
            eind = min(l.get('tot') or 1e9, l.get('van', 0) + (clip_beelden(l['naam']) / FPS - l.get('begin', 0)) / clip_tempo(l))
            if l.get('van', 0) - 1e-6 <= t < eind - 1e-6:
                return l


def clip_beelden(naam):
    pad = os.path.join(CLIPS, naam + '.mp4')
    if not os.path.exists(pad):
        raise SystemExit(f"Onbekend clipje '{naam}'. Kies uit: {', '.join(sorted(f[:-4] for f in os.listdir(CLIPS) if f.endswith('.mp4')))}")
    return T.onthoud(('clip', naam), lambda: int(cv2.VideoCapture(pad).get(cv2.CAP_PROP_FRAME_COUNT)))


def clip_tempo(l):
    """Is een clipje net iets te kort voor de zin (tot 15%), dan speelt het iets rustiger; anders flitst Onkel aan het eind nog even in beeld."""
    lang = clip_beelden(l['naam']) / FPS - l.get('begin', 0)
    k = lang / max(.1, (l.get('tot') or l.get('van', 0) + lang) - l.get('van', 0))
    return k if .85 <= k < 1 else 1.


def clip_beeld(l, t, W, H):
    # 27 dec 2026: afronden gaf op het laatste moment van een clip beeld n (bestaat niet); dat liet de film vastlopen.
    i = min(max(0, int(round(((t - l.get('van', 0)) * clip_tempo(l) + l.get('begin', 0)) * FPS))), clip_beelden(l['naam']) - 1)
    if l['naam'] in _band and _band[l['naam']][1] == i + 1:              # hetzelfde beeld nog een keer (rustiger tempo)
        return _band[l['naam']][2].copy()
    if l['naam'] not in _band or _band[l['naam']][1] != i:
        c = _band.get(l['naam'], (None,))[0] or cv2.VideoCapture(os.path.join(CLIPS, l['naam'] + '.mp4'))
        c.set(cv2.CAP_PROP_POS_FRAMES, i)
        _band[l['naam']] = [c, i, None]
    goed, fr = _band[l['naam']][0].read()
    if not goed:
        raise SystemExit(f"Beeld {i} van clipje '{l['naam']}' is niet te lezen")
    h, w = fr.shape[:2]
    z = max(W / w, H / h)
    if (w, h) != (W, H):
        fr = cv2.warpAffine(fr, np.float32([[z, 0, (W - w * z) / 2], [0, z, (H - h * z) / 2]]), (W, H), flags=cv2.INTER_LINEAR)
    _band[l['naam']][1:] = [i + 1, fr]
    return fr.copy()


def beeld(spec, t, film, kwaliteit):
    W, H = spec['_maat']
    c = clip_op(spec, t)
    if c:                         # het clipje heeft zijn licht en korrel al; alleen borden en ondertitels komen erover
        fr = clip_beeld(c, t, W, H)
        for l in spec['lagen']:
            if l['soort'] in SCHERM:
                teken_laag(fr, spec, l, t, film, kwaliteit)
        return fr
    if spec.get('_decors'):
        D = spec['_decors']
        i = max(k for k in range(len(D)) if k == 0 or t + 1e-6 >= D[k][0] - VEEG / 2)
        u = (t - D[i][0]) / VEEG + .5
        if not (i and u < 1 and film):
            return beeld(D[i][1], t, film, kwaliteit)
        zonder = lambda q: {**q, 'oude_film': False, 'lagen': [l for l in q['lagen'] if l['soort'] != 'ondertitel']}      # de sneeuw waait achter de ondertitel langs
        fr = sneeuwveeg(beeld(zonder(D[i - 1][1]), t, film, kwaliteit), beeld(zonder(D[i][1]), t, film, kwaliteit), u)
        for l in D[i][1]['lagen']:
            if l['soort'] == 'ondertitel':
                teken_laag(fr, D[i][1], l, t, film, kwaliteit)
        return T.oude_film(fr, int(t * FPS + 1e-6), krassen=film, rustig=bool(spec.get('vloeiend'))) if spec.get('oude_film', True) else fr
    a = spec.get('achtergrond', 'berghut_buiten')
    a = {'naam': a} if isinstance(a, str) else a
    if a['naam'] == 'stralen':
        fr = T.stralen(W, H, t)
    else:
        naam = a['naam'] if os.path.exists(os.path.join(T.BEELDEN, 'achtergronden', a['naam'] + '.jpg')) else pad_van(spec, a['naam'])
        stand = nu(a.get('zoom', 1.), t), nu(a.get('x', .5), t), nu(a.get('y', .5), t)
        fr = T.achtergrond(W, H, naam, *stand, a.get('wazig', 0))
        spec['_plek'] = T.decor_plek(W, H, naam, *stand)
        if spec.get('stijl') == 'jaren50' and spec.get('leefdecor', True) and not a.get('wazig'):
            Ld.decor(fr, naam, int(t * tekeningen(spec) + 1e-6) / tekeningen(spec), T.decor_plek(W, H, naam, *stand))
            if film and spec.get('_gasten'):
                pistegasten.teken(fr, naam, t, spec['_plek'])
    if spec.get('stijl') == 'jaren50':
        fr = beeld_jaren50(fr, spec, t, film, kwaliteit)
    else:
        for l in spec.get('lagen', []):
            teken_laag(fr, spec, l, t, film, kwaliteit)
    if spec.get('oude_film', True):
        fr = T.oude_film(fr, int(t * FPS + 1e-6), krassen=film, rustig=bool(spec.get('vloeiend')))
    return fr


def met_houdingen(spec):
    """"houding": "auto" bij Onkel: per zin een houding die past bij "gevoel" in zijn stem (of bij de Duitse "tekst")."""
    for l in spec.get('lagen', []):
        if l['soort'] != 'onkel' or l.get('houding') != 'auto':
            continue
        if l.get('uitrusting') == 'ski':
            l['houding'] = 'ski_sta'
            continue
        Z = []
        for z in stemmen(spec, l):
            with wave.open(z['bestand']) as w:
                tot = z['van'] + w.getnframes() / w.getframerate()
            g = z.get('gevoel')                        # één naam voor de hele zin, of een lijst met een naam per stuk
            S = stem.stukken(z['tekst']) if z.get('tekst') and (not g or isinstance(g, list)) else []
            G = (g or []) + [None] * len(S) if S else []
            t, per = z['van'], (tot - z['van']) / max(1, sum(map(len, S)))
            for s, eigen in zip(S, G):                 # elk stuk zin zijn eigen gevoel; de tijd naar lengte van de tekst
                Z.append((t, t + per * len(s), eigen or stem.raad(s)))
                t += per * len(s)
            if not S:
                Z.append((z['van'], tot, (g[0] if isinstance(g, list) and g else g) or 'feit'))
        l['houding'] = Hd.uit_gevoel(Z, 'wijs_links' if nu(l.get('x', .5), 0) > .55 else 'wijs_rechts')
        if groet_op(spec, l) and l['houding'][0][1] == 'zwaai':      # de hoed groet al; zwaaien bewaart hij voor het afscheid
            l['houding'][0][1] = 'sta'
    return spec


def met_doorlopen(spec):
    """Muziek die aan het eind moet uitvloeien maar korter is dan de film, loopt door. "herhaal": false bij het geluid zet dat uit."""
    if 'duur' not in spec or not any(g.get('uitvloeien') and g.get('herhaal', True) for g in spec.get('geluid', [])):
        return spec
    lijst_ = []
    for g in spec['geluid']:
        nodig = spec['duur'] + voorduur(spec) - g.get('van', 0)
        try:
            pad = pad_van(spec, g['bestand'])
            if g.get('uitvloeien') and g.get('herhaal', True) and nodig > 3:
                slot = met_slot(spec, g, pad, nodig)
                if slot:
                    lijst_.append(slot)
                    continue
                lang = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', pad], capture_output=True, check=True, text=True).stdout)
                if lang < nodig - .1:
                    os.makedirs(CACHE, exist_ok=True)
                    sleutel = json.dumps([os.path.basename(pad), os.path.getsize(pad), round(nodig, 2), 1])
                    uit = os.path.join(CACHE, 'lied-' + hashlib.sha1(sleutel.encode()).hexdigest()[:16] + '.wav')
                    if os.path.exists(uit) or doorlopen.doorlopen(pad, nodig + .05, uit):
                        g = {**g, 'bestand': uit}
        except Exception as e:                                       # nooit een film laten mislukken om de muziek
            print('muziek loopt niet door:', e)
        lijst_.append(g)
    spec['geluid'] = lijst_
    return spec


def met_slot(spec, g, pad, nodig):
    """De muziek eindigt met het echte slot van het liedje, na het laatste woord. Aan zodra er een "opkomst" is; "slotakkoord": false zet het uit."""
    if not spec.get('opkomst') or spec.get('slotakkoord') is False or g.get('van'):
        return None
    if re.search(Mj.ERNST, ' '.join(str(l.get(k, '')) for l in spec['lagen'] for k in ('kop', 'tekst')), re.I):
        return None                                                  # bij een ernstig bericht geen vrolijk slot
    eind = [z['van'] + w[-1][0] + w[-1][1] for l in spec['lagen'] if l['soort'] == 'onkel' for z in stemmen(spec, l) for w in [woordtijden(z)] if w]
    stil = round(voorduur(spec) + max(eind) + .05, 2) if eind else None
    os.makedirs(CACHE, exist_ok=True)
    sleutel = json.dumps([os.path.basename(pad), os.path.getsize(pad), round(nodig, 2), stil, 'slot', 3])
    uit = os.path.join(CACHE, 'slot-' + hashlib.sha1(sleutel.encode()).hexdigest()[:16] + '.wav')
    try:
        if not os.path.exists(uit) and not slotakkoord.maak(pad, nodig, uit, stil):
            return None
    except Exception as e:                                           # dan vloeit de muziek uit zoals altijd
        print('geen eigen slot:', e)
        return None
    return {**{k: w for k, w in g.items() if k != 'uitvloeien'}, 'bestand': uit, 'volume': g.get('volume', 1) * slotakkoord.OP}


def met_maat(spec):
    """Bij jaren50 veert Onkel op de maat van de muziek. Het lied komt uit "maat" (een bestand) of anders uit het eerste geluid; "maat": false zet het uit."""
    m = spec.get('maat', True)
    g = (spec.get('geluid') or [{}])[0]
    pad = m if isinstance(m, str) else g.get('bestand')
    if m is False or not pad or spec.get('stijl') != 'jaren50' or 'duur' not in spec:
        return spec
    try:
        T_ = maatslag.tellen(pad_van(spec, pad))        # altijd de hele eerste minuut: een kort stukje geeft bij rustige liedjes soms een andere maat
    except Exception as e:                                       # nooit een film laten mislukken om de maat
        print('maat niet gemeten:', e)
        T_ = None
    if T_:
        spec['_tellen'] = [round(t + g.get('van', 0) - voorduur(spec), 3) for t in T_]
    return spec


def lees_spec(pad):
    with open(pad, encoding='utf-8') as f:
        spec = json.load(f)
    spec['_map'] = os.path.dirname(os.path.abspath(pad))
    f = spec.get('formaat', 'post')
    if isinstance(f, str) and f not in FORMATEN:
        raise SystemExit(f"Onbekend formaat '{f}'. Keuze: {', '.join(FORMATEN)} of [breedte, hoogte]")
    spec['_maat'] = FORMATEN[f] if isinstance(f, str) else tuple(f)
    for stap in (met_vraag, lambda s: weerpraat.onthul(s, woordtijden), slotzin.herken, met_houdingen, Wb.plan, met_doorlopen, met_maat, opgeruimd, aanvullen.plan, skishot.plan, Kz.onthoud, Kz.plan, Vw.plan, plekken,
                 lambda s: slotzin.ondertitels(s, woordtijden), naast.plan, weerborden, regie, Ok.plan, met_decors, Mj.maatje, lambda s: Db.plan(s, BREED), kijkmee.plan, pistegasten.plan, lambda s: perzin.plan(s, woordtijden)):
        spec = stap(spec)
    return spec


def maak_beeld(spec, uit, moment, kwaliteit, werkers):
    spec['_moment'] = moment
    for _, sub in spec.get('_decors', []):
        sub['_moment'] = moment
    t = moment or 0.
    render_onkel([onkel_opdracht(spec, l, t, False, kwaliteit) for l in spec.get('lagen', []) if l['soort'] == 'onkel'], werkers)
    opties = [cv2.IMWRITE_JPEG_QUALITY, 94] if uit.lower().endswith(('.jpg', '.jpeg')) else []
    fr = beeld(spec, t, False, kwaliteit)
    if (spec.get('titel') or {}).get('vorm') == 'vraag':
        fr = vraagbord(fr, spec, t)
    if not cv2.imwrite(uit, fr, opties):
        raise SystemExit('Kon niet schrijven: ' + uit)


def montage_start(spec, kwaliteit):
    global _werk
    _werk = spec, kwaliteit
    cv2.setNumThreads(1)


def montage_stuk(i, j):
    spec, kwaliteit = _werk
    try:
        return b''.join(met_titel(spec, k / FPS, True, kwaliteit).tobytes() for k in range(i, j))
    except SystemExit as e:       # 27 dec 2026: SystemExit in een werker liet de pool eeuwig wachten; nu een gewone fout
        raise RuntimeError(f'beeld {i}-{j}: {e}') from None


def montage(spec, n, kwaliteit, stuk=8):
    """Alle beelden op volgorde als (nummer, bytes). Elk beeld hangt alleen van de tijd af, dus meerdere processen werken
    tegelijk aan stukjes; er staan er nooit meer dan een paar klaar, zodat het geheugen niet volloopt."""
    k = min(6, max(1, (os.cpu_count() or 2) - 1))
    if k == 1 or n < 4 * stuk:
        for i in range(n):
            yield i, met_titel(spec, i / FPS, True, kwaliteit).tobytes()
        return
    from collections import deque
    from multiprocessing import get_context
    with get_context('spawn').Pool(k, montage_start, (spec, kwaliteit)) as pool:
        wacht = deque()
        for i in range(0, n, stuk):
            wacht.append((i, pool.apply_async(montage_stuk, (i, min(n, i + stuk)))))
            if len(wacht) > k + 2:
                i0, r = wacht.popleft()
                yield i0, r.get()
        for i0, r in wacht:
            yield i0, r.get()


def maak_film(spec, uit, kwaliteit, werkers):
    if 'duur' not in spec:
        raise SystemExit("Voor een filmpje moet 'duur' (seconden) in het json-bestand staan.")
    td = voorduur(spec)                     # openingstitel en voorshots schuiven alles op
    n, (W, H) = int(round((spec['duur'] + td) * FPS)), spec['_maat']
    zin = lambda l, t: l.get('van', 0) <= t and (l.get('tot') is None or t < l['tot'])
    onkels = [l for l in spec.get('lagen', []) if l['soort'] == 'onkel']
    klok = [time.time()]
    render_onkel([onkel_opdracht(spec, l, i / FPS, True, kwaliteit) for l in onkels for i in range(n - int(round(td * FPS))) if zin(l, i / FPS) and not clip_op(spec, i / FPS)], werkers)
    klok.append(time.time())
    geluid = [{**z, 'van': z['van'] + td} for l in onkels for z in stemmen(spec, l)]   # stemmen na de titel
    geluid += [{'van': 0, **g, 'bestand': pad_van(spec, g['bestand'])} for g in spec.get('geluid', [])]   # alleen stemmen schuiven; muziek ('geluid') loopt vanaf de titel
    omgeving = None
    if spec.get('geluiden'):
        import geluiden
        omgeving = geluiden.maak_spoor(spec, os.path.splitext(uit)[0] + '.omgeving.wav', n / FPS, td)
        geluid.append({'bestand': omgeving, 'van': 0, 'volume': float(spec['geluiden'])})
    tikjes = None
    if spec.get('geluidjes') and geluid:
        import geluidjes
        groet = next((g for g in (groet_op(spec, l) for l in onkels) if g), None)
        tikjes = geluidjes.maak_spoor(spec, [{**z, 'woorden': woordtijden(z)} for l in onkels for z in stemmen(spec, l)],
                                      os.path.splitext(uit)[0] + '.geluidjes.wav', n / FPS, td, groet)
        if tikjes:
            geluid.append({'bestand': tikjes, 'van': 0})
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
        F.append(''.join(f'[a{i}]' for i in range(len(geluid))) + f'amix={len(geluid)}:normalize=0,loudnorm=I={spec.get("luidheid", -15)}:TP=-1.5:LRA=11,aresample=48000,apad[a]')
        subprocess.run(A + ['-filter_complex', ';'.join(F), '-map', '[a]', '-t', f'{n / FPS:.3f}', '-ac', '2', mix], check=True)
        cmd += ['-i', mix, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
    else:
        mix = None
    cmd += ['-t', f'{n / FPS:.3f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(spec.get('crf', 21)), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', uit]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i, beelden in montage(spec, n, kwaliteit):
        p.stdin.write(beelden)
        if i % 48 == 0:
            print(f'montage {i}/{n}', flush=True)
    p.stdin.close()
    if p.wait():
        raise SystemExit('ffmpeg gaf een fout')
    print(f'tijd: tekenen {klok[1] - klok[0]:.0f} s, geluid en montage {time.time() - klok[1]:.0f} s, {os.cpu_count()} processorkernen', flush=True)
    for f in (mix, omgeving, tikjes):
        if f and os.path.exists(f):
            os.remove(f)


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
    kwaliteit = dict(schaal=.4, samples=4) if a.snel else dict(schaal=1., samples=3) if film else dict(schaal=1.25, samples=32)
    cv2.setNumThreads(max(1, (os.cpu_count() or 2)))
    if film:
        maak_film(spec, a.uit, kwaliteit, max(1, a.werkers))
    else:
        maak_beeld(spec, a.uit, a.moment, kwaliteit, max(1, a.werkers))
    print('klaar:', a.uit)


if __name__ == '__main__':
    main()
