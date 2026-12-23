"""Maakt de zinsmelodie levendiger of juist rustiger, passend bij het gevoel. Alleen de toonhoogte verandert, niet de timing.

Uit onderzoek naar gevoel in stemmen: bij blijdschap gaat vooral de melodie verder op en neer, veel meer dan dat de hele
stem hoger wordt; rust en gezelligheid klinken juist met kleinere stappen. (Overzicht: Schröder 2001, Burkhardt voor Duits.)
Nodig: pip install praat-parselmouth. Ontbreekt dat pakket, dan blijft het geluid zoals het is.
"""
import math

try:
    import numpy as np
    import parselmouth
    from parselmouth.praat import call
except ImportError:
    parselmouth = None

# gewenste beweeglijkheid (spreiding in halve tonen) en slotbeweging in halve tonen
DOEL = {'groet': (5.0, 1.), 'blij': (5.2, 0.), 'trots': (4.6, -.5), 'feit': (4.0, -1.), 'vraag': (4.8, 2.5), 'gezellig': (3.4, -1.),
        'spanning': (3.8, 0.), 'terzijde': (3.2, -1.), 'citaat': (5.4, .5), 'pasop': (4.4, -1.5), 'afscheid': (5.0, 1.)}
MIN, MAX = .8, 1.35                                    # nooit verder rekken, anders klinkt het gemaakt


def spreiding(geluid):
    """(mediaan in Hz, spreiding in halve tonen, ondergrens, bovengrens); twee keer meten voorkomt octaaffouten."""
    p = geluid.to_pitch_ac(None, 70., very_accurate=False, pitch_ceiling=420.).selected_array['frequency']
    v = p[p > 0]
    if len(v) < 12:
        return None
    a, b = np.percentile(v, [25, 75])
    onder, boven = max(65., .72 * a), min(500., 1.9 * b)
    p = geluid.to_pitch_ac(None, onder, pitch_ceiling=boven).selected_array['frequency']
    v = p[p > 0]
    if len(v) < 12:
        return None
    m = float(np.median(v))
    return m, float((12 * np.log2(v / m)).std()), float(onder), float(boven)


def levendig(monsters, hz, gevoel):
    """monsters: array van 16-bits getallen (mono). Geeft evenveel monsters terug."""
    if parselmouth is None or gevoel not in DOEL or len(monsters) < hz * .35:
        return monsters
    x = np.array(monsters, dtype=np.float64) / 32768
    s = parselmouth.Sound(x, sampling_frequency=hz)
    m = spreiding(s)
    if m is None or m[1] < .3:
        return monsters
    mid, sd, onder, boven = m
    doel, slot = DOEL[gevoel]
    k = max(MIN, min(MAX, doel / sd))
    man = call(s, 'To Manipulation', .01, onder, boven)
    toon = call(man, 'Extract pitch tier')
    n = call(toon, 'Get number of points')
    P = [(call(toon, 'Get time from index', i), call(toon, 'Get value at index', i)) for i in range(1, n + 1)]
    if len(P) < 5:
        return monsters
    eind = P[-1][0]
    call(toon, 'Remove points between', 0, s.duration)
    for t, f in P:
        st = k * 12 * math.log2(f / mid) + slot * max(0., 1 - (eind - t) / .35)       # slotbeweging in de laatste 0,35 s
        call(toon, 'Add point', t, max(70., min(430., mid * 2 ** (max(-11., min(13., st)) / 12))))
    call([toon, man], 'Replace pitch tier')
    y = call(man, 'Get resynthesis (overlap-add)').values[0]
    y = np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]
    y *= min(1.3, float(np.sqrt((x ** 2).mean() / max(1e-9, (y ** 2).mean()))))        # even luid als het origineel
    uit = np.clip(y * 32768, -32767, 32767).astype(np.int16)
    return type(monsters)('h', uit.tobytes()) if not isinstance(monsters, np.ndarray) else uit
