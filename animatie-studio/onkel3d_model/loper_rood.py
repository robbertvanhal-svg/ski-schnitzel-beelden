"""Langlaufer in het rood (als Oostenrijk): verzonnen gezicht, zonder helm, bril of logo; zie skier.py."""
import skier
KLEUR = dict(skijas='#c9302f', skigeel='#fbf3e0', skibroek='#a02422', helm='#f7f4ea', haar='#7a5a34', haar2='#97764a')


def scene(q, sp):
    return skier.scene(q, sp, KLEUR)


def zet(p):
    skier.zet({**p, 'helm': 0, 'bril': None, 'want': 1}, .97, .98)
