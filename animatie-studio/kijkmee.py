"""Verschijnt er een kaartje, dan kijkt Onkel er even naar: "kijkmee": "auto" (vanzelf aan als er een "opkomst" in het bestand staat).

Eerst de ogen, dan draait het hoofd mee en gaan de wenkbrauwen omhoog; na een krappe seconde kijkt hij de kijker weer aan, met een klein knikje.
Zo ziet de kijker waar hij moet kijken. Bij de kaartjes A en B kijkt hij naar allebei. De armen doen niets extra's. "kijkmee": false zet het uit."""
import math

LANG, MAX = .95, 6                                     # seconden kijken; zo vaak per film hooguit


def plan(spec):
    """Zet bij Onkel de momenten: [(tijdstip, richting, hoogte)]. Als laatste stap, want de camera kan een kaartje verschoven hebben."""
    lagen = spec.get('lagen', [])
    O = [l for l in lagen if l['soort'] == 'onkel']
    if not spec.get('kijkmee', bool(spec.get('opkomst'))) or spec.get('stijl') != 'jaren50' or len(O) != 1 or any(isinstance(O[0].get(q, 0.), list) for q in ('x', 'y', 'hoogte')):
        return spec
    o = O[0]
    bezet = [(b['van'] - .3, b['van'] + 1.3) for b in o.get('bezoek', [])]
    clips = [(l.get('van', 0), l.get('tot') or 1e9) for l in lagen if l['soort'] == 'clip']
    uit = []
    for l in sorted((l for l in lagen if l['soort'] in ('prent', 'keuze')), key=lambda l: l.get('van', 0)):
        t = l.get('van', 0) + .08
        if t < 2 or any(a < t + LANG and b > t for a, b in bezet + clips) or uit and t - uit[-1][0] < .6 or len(uit) >= MAX:
            continue
        uit.append((round(t, 3), 1 if l.get('x', .78) > o.get('x', .5) else -1, .15 if l.get('letter') == 'B' else .4))
    if uit:
        o['kijkmee'] = uit
    return spec


def _zacht(u):
    u = min(1., max(0., u))
    return u * u * (3 - 2 * u)


def invloed(p, momenten, t):
    for n, (s, kant, hoog) in enumerate(momenten):
        eind = s + LANG
        if n + 1 < len(momenten) and momenten[n + 1][0] < eind + .3:      # A en B vlak na elkaar: hij blijft kijken
            eind = momenten[n + 1][0] + .15
        u = t - s
        if not 0 < u < eind - s + .5:
            continue
        ogen = _zacht(u / .09) * _zacht((eind - t) / .09)
        hoofd = _zacht((u - .05) / .20) * _zacht((eind + .12 - t) / .22)
        p = dict(p)
        mix = lambda a, b, k: tuple(c + (d - c) * k for c, d in zip(a, b))
        p['kijk'] = mix(p['kijk'], (kant, hoog), ogen)
        h = p['hoofd']
        p['hoofd'] = mix(h, (h[0] * .5 - 7 * hoog, h[1] * .5 + 2 * kant, 15 * kant), hoofd)
        p['verr'] = max(p['verr'], .6 * hoofd)
        v = t - eind - .05                             # terug bij de kijker: knikje
        if 0 < v < .4:
            h = p['hoofd']
            p['hoofd'] = (h[0] + 4 * math.sin(math.pi * v / .4), h[1], h[2])
        if ogen > .4:                                  # ook als hij net lacht met zijn ogen dicht
            p['knip'] = tuple(x if x > .9 and isinstance(p['knip'], tuple) else 0. for x in p['knip']) if isinstance(p['knip'], tuple) else 0.
    return p
