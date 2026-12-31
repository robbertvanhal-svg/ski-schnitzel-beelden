"""feestveld.jpg: de open wei van bergtop.jpg met het dorp van bergdorp.jpg klein en ver weg in het dal. python decors3d/feestveld.py"""
import os
import cv2, numpy as np
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'beelden', 'achtergronden')
top, dorp = (cv2.imread(f'{A}/{n}.jpg') for n in ('bergtop', 'bergdorp'))
H, W = top.shape[:2]
y0, y1 = int(.325 * H), int(.622 * H)                                  # tot net boven het hek
hsv = cv2.cvtColor(dorp, cv2.COLOR_BGR2HSV)
d = np.zeros((H, W), np.uint8)                                         # het dorp: toren en huizen
for v in ([(.448, .465), (.497, .337), (.565, .465), (.565, .57), (.448, .57)], [(0, .56), (.05, .545), (.22, .496), (.25, .496), (.36, .532), (.40, .518), (.44, .515), (.56, .56), (.565, .515), (.80, .508), (.86, .56), (1, .56), (1, .622), (0, .622)]):
    cv2.fillPoly(d, [np.array([(x * W, y * H) for x, y in v], np.int32)], 255)
d = cv2.GaussianBlur(d, (0, 0), 2)
s = .36
klein = cv2.resize(dorp[y0:y1], None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32)
m = cv2.resize(d[y0:y1], None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
m[-10:] *= np.linspace(1, 0, 10)[:, None]
m[:, :6] *= np.linspace(0, 1, 6); m[:, -6:] *= np.linspace(1, 0, 6)
h, w = m.shape
x, y = int(.30 * W), int(.612 * H) - h
uit = top.astype(np.float32)
g = uit.mean(2, keepdims=True) * np.array((1.06, 1.0, .94), np.float32)   # koele bergen: 's nachts ziet de tekenaar geel als een verlicht raam
y_ = np.clip((.80 * H - np.arange(H)) / (.14 * H), 0, 1)[:, None, None]
uit = np.clip(uit * (1 - y_) + g * y_, 0, 255)
uit[y:y + h, x:x + w] += (klein - uit[y:y + h, x:x + w]) * m[..., None]
cv2.imwrite(f'{A}/feestveld.jpg', uit.round().astype(np.uint8), [1, 92])
