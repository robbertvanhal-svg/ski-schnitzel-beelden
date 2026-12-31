"""Zelfgemaakte geluidjes bij de film (vuurwerk, kurk, klok, glazen, snurken): geluid.wav, even lang als de film. Na bouw.py draaien."""
import json, os, wave
import numpy as np
M = os.path.dirname(os.path.abspath(__file__))
HZ = 48000
KF = json.load(open('/tmp/oj/kf.json'))
B, g = KF['begin'], np.random.default_rng(4)
Y = np.zeros(int((KF['eind'] + .5) * HZ))
S = lambda n: B[n if isinstance(n, str) else f's{n:02d}']
D = lambda n: KF['duur'][f's{n:02d}']


def zet(t, x, v=1.):
    i = int(t * HZ)
    if 0 <= i < len(Y):
        x = x[:len(Y) - i]
        Y[i:i + len(x)] += v * x


T = lambda d: np.arange(int(d * HZ)) / HZ


def band(x, lo, hi):
    F, f = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / HZ)
    return np.fft.irfft(F * np.exp(-(np.log(np.maximum(f, 1) / np.sqrt(lo * hi)) / (np.log(hi / lo) / 1.6)) ** 2), len(x))


def norm(x):
    return x / (abs(x).max() + 1e-9)


def boem(kraak=False):
    t = T(1.9)
    x = norm(band(g.normal(size=len(t)), 45, 170)) * np.exp(-t * 4.2) + .35 * norm(band(g.normal(size=len(t)), 300, 1500)) * np.exp(-t * 11)
    if kraak:
        for _ in range(26):
            i = int((.35 + .9 * g.random()) * HZ)
            n = int(.012 * HZ)
            x[i:i + n] += .28 * g.random() * g.normal(size=n) * np.exp(-np.arange(n) / 120)
    return norm(x)


def fluit(d, a=900, b=2300):
    t = T(d)
    f = a + (b - a) * (t / d) ** .7
    return (np.sin(2 * np.pi * np.cumsum(f) / HZ) * .5 + .35 * norm(band(g.normal(size=len(t)), 1200, 4000))) * np.sin(np.pi * np.minimum(1, t / d)) ** .6


def tik(f=1900, d=.05):
    t = T(d)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 130)


def bel(f=110, d=4.5):
    t = T(d)
    return norm(sum(a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * k) for r, a, k in ((.5, .5, .5), (1, .8, .8), (1.2, .5, 1.1), (1.5, .35, 1.4), (2, .5, 1.8), (2.7, .2, 2.6), (4.1, .12, 4))) * np.minimum(1, t / .004))


def glas(f):
    t = T(1.1)
    return norm(sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 5), (2.32, .5, 8), (4.2, .25, 14))))


def snurk():
    t = T(1.0)
    return norm(band(g.normal(size=len(t)), 90, 420) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 27 * t))) * np.sin(np.pi * t) ** 1.5)


def sis(d):
    t = T(d)
    return norm(band(g.normal(size=len(t)), 2500, 8000)) * np.minimum(1, t / .02) * np.exp(-t * 3.2 / d)


def plop():
    t = T(.16)
    return np.sin(2 * np.pi * np.cumsum(260 + 700 * t / .16) / HZ) * np.exp(-t * 16)


for sc in (2, 7, 8, 14):
    a, b = {2: (.3, D(2) - 1.2), 7: (KF['V']['20'] + 5, D(7) - 1.2), 8: (.1, KF['s08']['plop'] - .8), 14: (KF['s14']['dut'] + .4, D(14) - 1)}[sc]
    while a < b:
        zet(S(sc) + a, snurk(), .055)
        a += 1.7
zet(S(4) + KF['s04']['weg'], plop(), .30)
zet(S(4) + KF['s04']['weg'] + .05, sis(.3), .05)
zet(S(6) + KF['s06']['giet'] + .12, sis(1.1), .13)
s7 = KF['s07']
for i in range(int(s7['spin'] / 1.)):
    zet(S(7) + .3 + i, tik(1700 + 200 * (i % 2)), .06)
for i in range(22):
    zet(S(7) + s7['spin'] + .12 * i, tik(1700 + 200 * (i % 2)), .06)
p = S(8) + KF['s08']['plop']
zet(p, plop(), .55)
zet(p, boem(), .28)
zet(p + .05, sis(1.4), .10)
zet(S(8) + KF['s08']['raak'], tik(500, .09), .25)
zet(S(10) + KF['s10']['aan'], np.concatenate([sis(1.2)] * 4), .045)
zet(S(11), np.concatenate([sis(1.4)] * 4)[:int((KF['s11']['nul'] + .2) * HZ)], .025)
zet(S(11) + KF['s11']['piep'], fluit(1.35), .13)
for n in (12, '12v', 13, 14):
    n_ = 's' + str(n)
    for i, v in enumerate(json.load(open(f'{M}/{n_}.json'))['vuurwerk']):
        zet(S(n_) + v[0], boem(v[4] != 'rond'), .15 if n == 12 and i < 4 else .06 if n == 14 else .09)
        if i % 3 == 0:
            zet(S(n_) + v[0] - .7, fluit(.65, 1100, 2000), .025)
for i in range(6):
    zet(S('s12v') - 1.2 + 2.1 * i, bel(), .11 if i < 3 else .06)
for i in range(9):
    zet(S('s04w') + .3 + .33 * i, sis(.22), .02)
for i, f in enumerate((2150, 2480, 1980)):
    zet(S(12) + KF['s12']['proosten'] + .85 + .09 * i, glas(f), .07)
for d in (0, .09):
    zet(S(14) + KF['s14']['klik'] + d, tik(2600, .03), .25)
Y = np.clip(Y, -.95, .95)
with wave.open(f'{M}/geluid.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(HZ); w.writeframes((Y * 32767).astype('<i2').tobytes())
print('geluid', round(len(Y) / HZ, 1), 's')
