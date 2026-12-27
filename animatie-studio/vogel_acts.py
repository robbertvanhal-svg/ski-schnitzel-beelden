"""De bewegingen van het maatje, als houdingen per 1/24 seconde. vogel_teken.py tekent ze één keer; maatje.py speelt ze af.

Een act is een lijst sleutels (seconde, houding, manier). Tussen twee sleutels loopt alles vloeiend over; "snel" komt met een
klein beetje doorschieten aan, zoals een vogel zijn kop met rukjes beweegt.
"""
import math

FPS = 24
ZIT = dict(draai=42., helling=0., zak=.12, kop=(0., 0., 0.), kijk=(0., 0.), lid=0., frons=0., bek=0., reik=0., staart=0., rek=1., wieg=0.,
           open=0., slag=0., punt=0., los=0., lucht=0.)


def _zacht(u):
    return u * u * (3 - 2 * u)


def _snel(u):
    return 1 - math.exp(-6 * u) * math.cos(6.5 * u) * (1 - u)


def _tussen(a, b, u):
    if isinstance(a, tuple):
        return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u


def act(*sleutels, basis=ZIT):
    """[houding per 1/24 s]; elke sleutel neemt over wat hij niet noemt."""
    S, vorige = [], dict(basis)
    for s in sleutels:
        t, h = s[0], s[1]
        vorige = {**vorige, **h}
        S.append((t, vorige, s[2] if len(s) > 2 else 'zacht'))
    uit = []
    for i in range(int(round(S[-1][0] * FPS)) + 1):
        t = i / FPS
        k = next((k for k in range(1, len(S)) if t <= S[k][0] + 1e-6), len(S) - 1)
        (t0, a, _), (t1, b, hoe) = S[k - 1], S[k]
        u = max(0., min(1., (t - t0) / max(1e-6, t1 - t0)))
        u = _snel(u) if hoe == 'snel' else _zacht(u)
        uit.append({n: _tussen(a[n], b[n], u) for n in a})
    return uit


def vlucht(n, draai, per=8, helling=16.):
    """Vliegen: de vleugelpunt komt steeds iets later dan de arm, en het lijf deint tegen de slag in."""
    uit = []
    for i in range(n):
        f = 2 * math.pi * i / per
        uit.append({**ZIT, 'draai': draai, 'open': 1., 'slag': 14 + 44 * math.cos(f), 'punt': 34 * math.sin(f) - 4, 'los': 1., 'helling': helling,
                    'lucht': .25 - .035 * math.cos(f - .5), 'zak': 0., 'staart': -4., 'kijk': (0., -.1)})
    return uit


def landing():
    """Van volle vlucht: lijf achterover, vleugels breed als rem, poten vooruit, plof, vleugels dicht."""
    rem = dict(open=1., slag=48., punt=20., helling=-20., los=.7, lucht=.10, staart=-24., frons=-.7, draai=46., zak=0.)
    return act((0, {**vlucht(1, 55)[0]}), (.13, rem), (.21, dict(slag=8., punt=-24., los=.0, lucht=.0, helling=-6., zak=.35)),
               (.29, dict(open=.8, slag=30., punt=10., zak=.85, helling=16., rek=.90, staart=16.)), (.42, dict(open=.0, slag=0., punt=0., zak=.0, helling=-3., rek=1.05, staart=-4.)),
               (.58, dict(zak=.12, helling=0., rek=1., staart=0., frons=0., draai=42.)))


def rond():
    """Schudt zijn veren, kijkt naar links en naar ons, kop scheef en een knipoog."""
    H = [(0, {}), (.10, dict(rek=.94, zak=.3, kop=(0., 6., 0.)))]
    for i in range(4):
        H.append((.16 + .06 * i, dict(wieg=(4., -4.)[i % 2], staart=(14., -8.)[i % 2], rek=1.03, zak=.1, lid=.75)))
    H += [(.46, dict(wieg=0., staart=0., rek=1., zak=.12, lid=0.)), (.56, dict(kop=(-52., -4., 0.), kijk=(-.4, 0.)), 'snel'), (.86, {}),
          (.96, dict(kop=(-34., 0., 16.), kijk=(-.2, .1), frons=-.5), 'snel'), (1.2, {}), (1.26, dict(lid=1.)), (1.34, dict(lid=0.)), (1.5, {})]
    return act(*H)


def veer():
    """Draait zich om, ziet de veer, pikt twee keer, bijt zich vast en trekt."""
    voor = dict(draai=-58., helling=24., reik=.05, kop=(0., 10., 0.), zak=.3, staart=14.)
    raak = dict(helling=36., reik=.13, kop=(0., 16., 0.), staart=26.)
    H = [(0, dict(kop=(-34., 0., 16.), frons=-.5)), (.08, dict(zak=.5, kop=(-60., 0., 0.), kijk=(-.6, 0.))), (.22, dict(draai=-58., lucht=.06, zak=0., kop=(0., 0., 0.))),
         (.30, dict(lucht=0., zak=.4)), (.42, dict(zak=.15, kop=(0., 4., -14.), frons=.4), 'snel'), (.70, {}), (.80, dict(**voor, frons=.8, bek=.5)),
         (.86, dict(**raak, bek=.1)), (.94, dict(**voor, bek=.5)), (1.02, {}), (1.08, dict(**raak, bek=.1)), (1.18, dict(**voor, bek=.5)), (1.28, dict(**raak, bek=.12, lid=.4)),
         (1.44, dict(helling=6., zak=.55, reik=.10, kop=(0., 4., 0.), staart=34., lid=.6, frons=1.)), (1.54, dict(helling=12.)), (1.66, dict(helling=0., zak=.6)), (1.76, dict(helling=9.)),
         (1.92, dict(helling=-6., zak=.62)), (2.0, dict(helling=-20., zak=.2, bek=.9, lid=0., frons=-1., reik=0., kop=(0., -14., 0.))), (2.2, dict(helling=2., zak=.12, staart=0., bek=0., kop=(0., 0., 0.)))]
    return act(*H)


def betrapt(van):
    """Onkel kijkt omhoog: verstijven, grote ogen naar de kijker, dan onschuldig wegkijken en een deuntje fluiten."""
    weg = 1 if van['draai'] > 0 else -1
    return act((0, {}), (.09, dict(rek=1.10, zak=0., frons=-1., kop=(-van['draai'] * .9, 0., 0.), kijk=(0., 0.), lid=0., bek=0., staart=0., helling=0.), 'snel'), (.62, {}),
               (.74, dict(rek=1., zak=.1, kop=(weg * 8., -20., 8. * weg), kijk=(.3 * weg, 1.), frons=-.6), 'snel'), (.82, dict(bek=.30)), (.98, dict(kop=(weg * 8., -20., -8. * weg))),
               (1.14, dict(kop=(weg * 8., -20., 8. * weg))), (1.24, dict(bek=0., kop=(0., 0., 0.), kijk=(0., 0.), frons=0.)), basis=van)


def dutje():
    """Zijn ogen vallen dicht, hij zakt in elkaar, begint om te vallen en schrikt wakker."""
    return act((0, dict(kop=(-34., 0., 16.), frons=-.5)), (.25, dict(kop=(-20., 0., 0.), frons=0., lid=.45)), (.5, dict(lid=.3)), (.85, dict(lid=1., zak=.65, kop=(-16., 16., 6.), rek=.95)),
               (1.25, dict(rek=1.0)), (1.6, dict(rek=.95, wieg=5.)), (2.0, dict(rek=1., wieg=15., kop=(-16., 20., 14.))),
               (2.10, dict(wieg=-4., lid=0., frons=-1., zak=0., kop=(-34., 0., 0.), open=.7, slag=30., rek=1.08), 'snel'), (2.24, dict(open=0., slag=0., wieg=0., rek=1., zak=.12, kop=(-34., 0., 0.))), (2.4, dict(frons=0.)))


def dans():
    """Wipt van poot op poot, vleugels een beetje los, kop de andere kant op."""
    H = [(0, dict(kop=(-34., 0., 16.), frons=-.5)), (.12, dict(draai=8., kop=(0., 0., 0.), zak=.4, frons=-.4))]
    for i in range(7):
        k = 1 if i % 2 else -1
        H += [(.12 + .29 * i + .14, dict(wieg=9. * k, kop=(12. * k, -4., -15. * k), zak=0., lucht=.045, staart=10., lid=.0)), (.12 + .29 * i + .29, dict(wieg=11. * k, zak=.5, lucht=0., staart=-6., lid=.5 if i % 3 == 2 else 0.))]
    H += [(2.32, dict(wieg=0., zak=.12, kop=(0., 0., 0.), staart=0., lid=0., frons=0.))]
    return act(*H)


def buiging():
    """Slot: kijkt naar ons, buigt als een acteur en krast vrolijk."""
    return act((0, {}), (.12, dict(draai=14., zak=.35)), (.24, dict(zak=.05, frons=-.4, rek=1.05), 'snel'), (.42, dict(rek=1.)), (.62, dict(helling=36., kop=(0., 30., 0.), zak=.25, lid=1., staart=22.)),
               (.86, {}), (1.0, dict(helling=-8., kop=(0., -16., 0.), lid=0., zak=0., rek=1.06, staart=-6., bek=1., frons=-.8), 'snel'), (1.16, dict(bek=.3)), (1.24, dict(bek=1., kop=(0., -18., 8.))), (1.42, dict(bek=0., helling=0., kop=(0., 0., 0.), rek=1., zak=.12, staart=0.)))


def opstijgen():
    """Duikt in elkaar, zet af en slaat de vleugels uit, naar links."""
    v = vlucht(1, -55)[0]
    return act((0, {}), (.12, dict(zak=.9, helling=20., staart=24., rek=.92, draai=-30.)), (.20, dict(draai=-50., zak=0., rek=1.12, open=1., slag=60., punt=20., helling=2., lucht=.08, frons=.2)),
               (.29, dict(slag=-34., punt=-30., lucht=.22, los=.8, rek=1.)), (.38, v))


# praten en staan: stand per hoeveel de snavel open is, met twee kophoudingen; de speler kiest ze op de woorden
STAND = {f'{n}{i}{b}': {**ZIT, 'draai': d, 'bek': (0., .45, .95)[b], 'kop': K[i], 'rek': 1. + .02 * b, 'zak': .14 - .06 * b, 'frons': f, 'kijk': (0., 0.)}
         for n, d, f, K in (('praat', 34., -.4, ((-14., -4., 6.), (-10., 3., -8.))), ('zit', 42., 0., ((0., 0., 0.), (-34., 0., 10.))), ('links', -50., 0., ((0., 0., 0.), (34., 0., -10.)))) for i in (0, 1) for b in (0, 1, 2)}
STAND |= {n + 'dicht': {**STAND[n + '00'], 'lid': 1.} for n in ('praat', 'zit', 'links')}

ACTS = dict(heen=vlucht(8, 55.), weg=vlucht(8, -55.), landing=landing(), rond=rond(), veer=veer(), dutje=dutje(), dans=dans(), buiging=buiging(), opstijgen=opstijgen())
ACTS['betrapt'] = betrapt(ACTS['veer'][-1])
ACTS['betrapt_p'] = betrapt(STAND['praat00'])
ACTS['betrapt_r'] = betrapt(ACTS['dans'][-1])


def beeldjes():
    """{naam: houding} van alles wat getekend moet worden."""
    B = {f'{n}_{i:02d}': p for n, L in ACTS.items() for i, p in enumerate(L)}
    return {**B, **{'stand_' + n: p for n, p in STAND.items()}}


_n = lambda a, i: ACTS[a][i]
PROEF = dict(praat1=STAND['praat02'], zit=STAND['zit00'], dicht=STAND['zitdicht'], rem=_n('landing', 3), plof=_n('landing', 7), pik=_n('veer', 21), trek=_n('veer', 40), los=_n('veer', 48),
             betrapt=_n('betrapt', 8), fluit=_n('betrapt', 20), slaap=_n('dutje', 45), dans=_n('dans', 10), buig=_n('buiging', 18), kras=_n('buiging', 24), hop=_n('opstijgen', 5), vlieg=_n('weg', 3))
