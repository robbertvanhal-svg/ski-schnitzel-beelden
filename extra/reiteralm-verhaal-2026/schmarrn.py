"""Tekent een bord Kaiserschmarrn met pruimencompote, in de stijl van beelden/dingen/strudel.png. python schmarrn.py uit.png"""
import math
import sys

import cv2
import numpy as np

B, H, S = 900, 520, 2
INKT = (30, 34, 56, 255)
v = np.zeros((H * S, B * S, 4), np.uint8)
r = np.random.default_rng(7)


def vlak(q, k, lijn=6):
    q = np.int32(np.array(q) * S).reshape(-1, 1, 2)
    cv2.fillPoly(v, [q], (*k, 255), cv2.LINE_AA)
    if lijn:
        cv2.polylines(v, [q], True, INKT, lijn * S, cv2.LINE_AA)


def ovaal(x, y, a, b, k, lijn=6, bobbel=0.):
    vlak([(x + a * (1 + bobbel * math.sin(5 * t + x)) * math.cos(t), y + b * (1 + bobbel * math.cos(4 * t + y)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60, endpoint=False)], k, lijn)


ovaal(450, 385, 430, 112, (232, 240, 246), 8)
ovaal(450, 372, 400, 94, (120, 128, 204), 0)
ovaal(450, 370, 384, 86, (238, 244, 250), 3)
stukken = [(x + r.normal(0, 14), y + r.normal(0, 8)) for y, xs in ((350, (190, 290, 390, 490, 590)), (290, (230, 335, 440, 545)), (225, (290, 390, 480)), (165, (385,))) for x in xs]
for x, y in stukken:                                                       # gescheurde stukken pannenkoek met een bruin bakkantje
    d, w, h = r.uniform(-.5, .5), r.uniform(58, 74), r.uniform(38, 50)
    q = [(w * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)) * r.uniform(.88, 1.1), h * math.copysign(abs(math.sin(t)) ** .6, math.sin(t)) * r.uniform(.88, 1.1)) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    R = lambda f, dy=0: [(x + f * (a * math.cos(d) - b * math.sin(d)), y + dy + f * (a * math.sin(d) + b * math.cos(d))) for a, b in q]
    vlak(R(1., 9), (52, 104, 178)), vlak(R(.95, -4), (116, 200, 246), 0), vlak(R(.60, -8), (78, 152, 224), 0)
    if r.random() < .6:
        ovaal(x + r.uniform(-20, 20), y + r.uniform(-12, 12), 11, 8, (48, 36, 74), 2)
for _ in range(420):                                                       # poedersuiker, alleen op het eten
    x, y = stukken[r.integers(len(stukken))]
    x, y = x + r.normal(0, 30), y - 14 + r.normal(0, 15)
    ovaal(x, y, *([r.uniform(2, 6)] * 2), (250, 252, 255), 0)
ovaal(700, 352, 92, 62, (238, 238, 240), 6)                               # kommetje pruimencompote
ovaal(700, 336, 76, 38, (74, 30, 98), 4)
for x, y in ((670, 332), (712, 345), (738, 328), (694, 322)):
    ovaal(x, y, 18, 11, (110, 48, 140), 2)
cv2.imwrite(sys.argv[1], cv2.resize(v, (B, H), interpolation=cv2.INTER_AREA))
