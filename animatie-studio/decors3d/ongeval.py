"""Decors bij de film over een ongeval op de piste: een verzonnen blauwe piste, nummer 3.

  python decors3d/ongeval.py <decor> <uit.jpg> [--deel .4]
decors: ongeval_piste (breed, naar boven kijkend), ongeval_bos (dichter bij de bosrand)
"""
from kaibling import *


def ongeval_piste(a):
    begin()

    def v(g, l):
        for x, y in ((-3.6, 9.), (3.5, 13.)):
            pistepaal(x, y, g(x, y), 3)
    afdaling(5, 4.8, 48, 11, .17, v)
    klaar(a, (0, -17, 3.6), (0, 0, 4.7), 38)


def ongeval_bos(a):
    begin()

    def v(g, l):
        pistepaal(3.3, 7, g(3.3, 7), 3)
    afdaling(9, 4.4, 60, 7, .15, v)
    klaar(a, (0, -17, 3.6), (0, 0, 4.7), 38)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('wat')
    p.add_argument('uit')
    p.add_argument('--deel', type=float, default=1.)
    p.add_argument('--samples', type=int, default=20)
    a = p.parse_args()
    globals()[a.wat](a)
