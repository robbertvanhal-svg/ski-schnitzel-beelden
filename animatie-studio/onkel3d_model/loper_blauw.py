"""Langlaufer in het blauw (als Noorwegen): verzonnen gezicht, zonder helm, bril of logo; zie skier.py."""
import skier
KLEUR = dict(skijas='#2f5fa8', skigeel='#fbf3e0', skibroek='#22457c', helm='#f7f4ea', haar='#c9a25c', haar2='#e0be7c')


def scene(q, sp):
    return skier.scene(q, sp, KLEUR)


def zet(p):
    skier.zet({**p, 'helm': 0, 'bril': None, 'want': 1}, .97, .98)
