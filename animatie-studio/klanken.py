"""Mondstanden uit de woorden zelf: elke klank krijgt zijn eigen mond, zoals op het mondenblad van oude tekenfilms.

Nodig zijn de woordtijden van de stem: [[begin, duur, "woord"], ...] in seconden (tts.py bewaart ze als json).
Mond = (rond, open, lach), elk 0..1, net als in houdingen.py.
"""
import re

DICHT, SMAL, OPEN, HALF, ROND, TUIT, TAND = (0., 0., .25), (0., .3, .30), (0., .9, 0.), (.05, .55, .10), (.6, .6, 0.), (.8, .22, 0.), (0., .16, .20)
# langste eerst; (letters, mond, gewicht in tijd)
KLANK = [('sch', TUIT, 1.2), ('au', OPEN, 2.4), ('ou', ROND, 2.4), ('oa', ROND, 2.4), ('ua', TUIT, 2.4), ('ia', SMAL, 2.2), ('ei', HALF, 2.4), ('ai', HALF, 2.4),
         ('eu', ROND, 2.4), ('äu', ROND, 2.4), ('ie', SMAL, 2.2), ('ch', TAND, .8), ('ck', HALF, .6), ('ph', TAND, 1.), ('qu', TUIT, 1.2),
         ('a', OPEN, 2.), ('ä', HALF, 2.), ('e', HALF, 1.5), ('i', SMAL, 1.6), ('y', SMAL, 1.6), ('o', ROND, 2.), ('ö', TUIT, 2.), ('u', TUIT, 1.8), ('ü', TUIT, 1.8),
         ('m', DICHT, 1.1), ('b', DICHT, 1.), ('p', DICHT, 1.), ('f', TAND, 1.), ('v', TAND, 1.), ('w', TAND, 1.)]
NAAR_KLINKER = {'oa': (ROND, OPEN), 'ua': (TUIT, HALF), 'ia': (SMAL, HALF), 'au': (OPEN, TUIT), 'ei': (OPEN, SMAL), 'ai': (OPEN, SMAL),
                'ou': (ROND, TUIT), 'eu': (ROND, SMAL), 'äu': (ROND, SMAL)}           # tweeklanken: de mond beweegt mee


def _meng(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def _klanken(woord):
    w, uit = re.sub(r'[^a-zäöüß]', '', woord.lower()), []
    w = re.sub(r'(.)\1', r'\1', w)                    # dubbele letters klinken één keer
    while w:
        for k, m, g in KLANK:
            if w.startswith(k):
                a, b = NAAR_KLINKER.get(k, (m, m))
                uit += [(a, g / 2), (b, g / 2)] if a != b else [(m, g)]
                w = w[len(k):]
                break
        else:                                         # overige medeklinkers: tong en tanden, mond klein open
            uit.append((TAND, .7))
            w = w[1:]
    return uit or [(HALF, 1.)]


def monden(woorden, volume, fps):
    """Per beeld een mond. volume: 0..1 per beeld; bij stilte gaat de mond dicht, zachte klanken gaan minder ver open."""
    P = []                                            # (begin, eind, mond)
    for i, (t0, duur, woord) in enumerate(woorden):
        duur = max(.05, min(duur, woorden[i + 1][0] - t0) if i + 1 < len(woorden) else duur)
        K = _klanken(woord)
        som, t = sum(g for _, g in K), t0
        for m, g in K:
            P.append((t, t + duur * g / som, m))
            t += duur * g / som
    uit, j = [], 0
    for i in range(len(volume)):
        t = (i + .5) / fps + .05                      # de mond is er twee beelden eerder dan de klank
        while j < len(P) and P[j][1] <= t:
            j += 1
        m = P[j][2] if j < len(P) and P[j][0] <= t else DICHT
        if m is not DICHT:
            m = DICHT if volume[i] < .05 and not P[j][0] <= t < P[j][1] else _meng(DICHT, m, .55 + .45 * min(1., volume[i] * 1.3))
        uit.append(m)
    for i in range(len(uit) - 1):                     # een gesloten m, b of p staat minstens twee beelden, anders zie je hem niet
        if uit[i + 1] is DICHT and uit[i] is not DICHT and (i + 2 >= len(uit) or uit[i + 2] is not DICHT) and (i == 0 or uit[i - 1] is not DICHT):
            uit[i] = DICHT
    # vloeiend: de klank zelf telt het zwaarst; een gesloten m, b of p blijft echt dicht
    return [m if m is DICHT else _meng(m, _meng(uit[max(0, i - 1)], uit[min(len(uit) - 1, i + 1)], .5), .35) for i, m in enumerate(uit)]
