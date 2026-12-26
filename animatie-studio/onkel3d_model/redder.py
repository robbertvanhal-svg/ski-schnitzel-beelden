"""Man van de bergredding: rode jas, donkere broek, witte helm (zie skier.py). Geen echt logo."""
import skier
KLEUR = dict(skijas='#c9302f', skigeel='#fbf3e0', skibroek='#2b2a36', helm='#f7f4ea', haar='#3b2a20', haar2='#57402f')


def scene(q, sp):
    return skier.scene(q, sp, KLEUR)


def zet(p):
    skier.zet({'helm': 1, 'bril': 1, 'want': 1, **p}, 1.0, .98)
