"""Onkel Wiener skiet naast een echte skiër die met een telefoon van achteren gefilmd is.
python naast.py uit.mp4  |  python naast.py still t t t        (t = filmtijd; werkmap in ECHT_MAP)

Werkmap: bron.mp4, scene.npz (naast_meten/pad.py), geluid.wav, zeg.json (naast_geluid.py).
Wereld: X rechts, Y van de camera af, Z omhoog, in meters. scene.npz: C camera, R wereld->camera, S lijn van de skiër, Y+g hoogte van de sneeuw."""
import sys, os, json, hashlib, math, subprocess
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d as glad
import skien as Sk, houdingen as Hd, groep as Gr, maak as Mk, teken as Tk
FPS = 30
Sk.FPS = Gr.FPS = FPS
M_ = os.environ.get('ECHT_MAP', '.') + '/'
F0, W, H, SAMP = 1048.86, 1080, 1920, 12
START, EIND = 2.6, 20.7                                         # stuk van de opname
MAAT = 1.0
D = dict(np.load(M_ + 'scene.npz'))
CAM, ROT, S = D['C'], D['R'], D['S']
N_ = len(CAM)
TB = np.arange(N_) / FPS                                        # tijd in de opname
DUUR = EIND - START
ZEG = json.load(open(M_ + 'zeg.json')) if os.path.exists(M_ + 'zeg.json') else []
DWARS = .0                                                      # hoeveel de sneeuw naar rechts oploopt


def lijn_s(y): return np.interp(y, S[:, 1], S[:, 0])
def h2(x, y):
    y = np.asarray(y, float)
    return np.interp(y, D['Y'], D['g']) + DWARS * (np.asarray(x, float) - lijn_s(y))


class Helling:
    s = {}
    def midden(self, y): return 0.
    def hoogte(self, y): return np.interp(y, D['Y'], D['g']) if np.ndim(y) else float(np.interp(y, D['Y'], D['g']))
    def schuin(self, y): return (self.hoogte(y + .5) - self.hoogte(y - .5))


def pr(X, n):
    c = (np.atleast_2d(X) - CAM[n]) @ ROT[n].T
    return F0 * c[:, 0] / np.maximum(c[:, 2], .05) + 360, F0 * c[:, 1] / np.maximum(c[:, 2], .05) + 640, c[:, 2]


cam = lambda t: min(N_ - 1, int(round((t + START) * FPS)))
# ---- lijn van Onkel: eerst van achter de camera aansluiten, dan links naast de skiër in hetzelfde ritme
AANLOOP = [(3.2, -420, 1.15), (3.9, -190, 1.75), (4.5, 0, 2.35), (5.3, 110, 2.95), (6.3, 158, 3.6), (7.2, 170, 4.15), (8.0, 170, 4.8)]      # opnametijd, beeldpunt x, afstand
NAAST = [(8., 1.55), (9.5, 1.65), (11., 1.8), (13., 1.95), (21.5, 2.1)]


def route():
    dal = glad(S, 1.1 * FPS, axis=0, mode='nearest')
    r = glad(np.gradient(dal, axis=0), 10, axis=0)
    r /= np.linalg.norm(r, axis=1)[:, None]
    links = np.c_[-r[:, 1], r[:, 0]]
    zwaai = S - dal
    laat = np.stack([np.interp(TB - .10, TB, zwaai[:, k]) for k in (0, 1)], 1)
    naast = dal + laat * .92 + links * np.interp(TB, *zip(*NAAST))[:, None] - r * .25
    a = np.array(AANLOOP)
    px, d = (np.interp(TB, a[:, 0], a[:, k]) for k in (1, 2))
    px, d = glad(px, 8), glad(d, 8)
    q = np.zeros((N_, 2))
    for i in range(N_):                                          # plek op de sneeuw recht onder beeldpunt px, op afstand d
        w = ROT[i].T @ np.array([(px[i] - 360) / F0, 0, 1.])
        lr = np.array([w[0], w[1]]) / np.hypot(w[0], w[1])
        q[i] = CAM[i, :2] + lr * d[i]
    u = np.array([float(Hd.zacht((t - 7.2) / 1.6)) for t in TB])[:, None]
    return glad(q * (1 - u) + naast * u, 4, axis=0, mode='nearest')


O = route()
HL = Helling()
k0 = int(3.2 * FPS)
PAD = [[TB[i] - START, -O[i, 0], O[i, 1]] for i in range(k0, N_)]                  # skien.py kijkt van de andere kant: x omgekeerd
b = Sk.Baan(dict(pad=PAD, wolk=.75, diep=.9), DUUR, HL, MAAT)
DRAAI = np.diag([-1., -1., 1., 1.])


def matrix(i):
    A = DRAAI @ b.matrix(b._i(i))
    A[2, 3] += float(h2(A[0, 3], A[1, 3])) - HL.hoogte(A[1, 3])
    return A @ np.diag([MAAT, MAAT, MAAT, 1.])


KIJK = [(1.6, 4.9, 1.), (9.2, 11.4, 1.), (15.7, 19., -1.2)]                       # wanneer hij omkijkt: 1 = naar rechts (naar de skiër), - = naar links achterom
# Niet zwaaien: van achteren gezien lijkt een hand naast het hoofd op een gestrekte arm.


def deel(t, a, e, v=.35): return float(Hd.zacht((t - a) / v) * Hd.zacht((e - t) / v))


def mond(t):
    for z in ZEG:
        i = int((t - z['t']) / .04)
        if 0 <= i < len(z['mond']):
            return tuple(z['mond'][i])
    return (0, .1, .85)


def houding(i):
    t = i / FPS
    p = dict(b.houding(i))
    for a, e, k in KIJK:
        u = deel(t, a, e) * k
        p['hoofd'] = (p['hoofd'][0], p['hoofd'][1], p['hoofd'][2] - 62 * u)
        p['romp'] = (*p['romp'][:2], p['romp'][2] - 16 * u)
    p['mond'] = mond(t)
    return {k: v for k, v in Hd.veilige_armen(p).items() if k != 'golf'}


_Z = {}


def zoom(t):
    """Als een telefoon die langzaam inzoomt en het tweetal volgt: (vergroting, midden x, y)."""
    if not _Z:
        Q = []
        for i in range(int(DUUR * FPS) + 1):
            n = cam(i / FPS)
            a, c = pr([[*S[n], h2(*S[n]) + .8]], n), pr([[*O[n], h2(*O[n]) + .8]], n)
            v = float(Hd.zacht((i / FPS - 4.2) / 2.5))
            Q.append(((a[0][0] + (c[0][0] - a[0][0]) * .5) * v + 360 * (1 - v), (a[1][0] + c[1][0]) / 2 * v + 640 * (1 - v)))
        _Z['q'] = glad(np.array(Q), 5, axis=0, mode='nearest')
        _Z['z'] = glad(np.interp(np.arange(len(Q)) / FPS, [0, 4.6, 8., 12, 18.1], [1., 1., 1.38, 1.75, 1.95]), 15, mode='nearest')
    i = min(len(_Z['z']) - 1, int(round(t * FPS)))
    return float(_Z['z'][i]), *map(float, _Z['q'][i])


def plaat(t, F):
    z, cx, cy = zoom(t)
    w, h = 720 / z, 1280 / z
    x0, y0 = np.clip(cx - w / 2, 0, 720 - w), np.clip(cy - h * .52, 0, 1280 - h)
    s = 1.5 * z
    return cv2.warpAffine(F, np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), s, x0, y0


CACHE = M_ + 'cache'
os.makedirs(CACHE, exist_ok=True)


def opdracht(t):
    i, n = int(round(t * FPS)), cam(t)
    if (n / FPS) < 3.4:
        return None
    A, C = matrix(i), CAM[n]
    P = (A @ np.array([0, 0, .9, 1]))[:3]
    d = np.linalg.norm(P - C)
    u, v, z = pr(P, n)
    if z[0] < .8 or u[0] < -F0 * 1.3 / z[0]:
        return None
    p = {k: Gr._rond(v) for k, v in sorted(houding(i).items())}
    m = int(np.clip(F0 * 1.5 * zoom(t)[0] * 3.6 * MAAT / d * 1.2, 420, 1900)) // 2 * 2
    o = dict(houding=p, uitrusting='ski', M=[[round(float(q), 4) for q in r] for r in A], oog=[float(C[0]), -float(C[1]), float(C[2])], doel=[float(P[0]), -float(P[1]), float(P[2])],
             hoogte=round(3.6 * MAAT, 3), W=m, H=m, lijn=round(.62 * m / 900, 3), samples=SAMP, v=13)
    o['oog'], o['doel'] = Gr._rond(o['oog']), Gr._rond(o['doel'])
    o['uit'] = os.path.join(CACHE, hashlib.sha1(json.dumps(o, sort_keys=True).encode()).hexdigest()[:20])
    return o


rg = np.random.default_rng(4)
_g = lambda z: glad(glad(rg.standard_normal((H // 2, W // 2)).astype(np.float32), z, axis=0, mode='wrap'), z, axis=1, mode='wrap')      # loopt rond door, dus geen naad bij het verschuiven
RAF, _r = _g(9), _g(3)
RAF = RAF / RAF.std() + .6 * _r / _r.std()


def sporen(t, n, s, K, lum):
    """Zijn sporen op de sneeuw van nu: (donkere geul, lichte rand)."""
    spoor, rand = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
    for px, py, di, br, _ in b.sporen(t):
        g = (py > CAM[n, 1] - 1) & (py > PAD[0][2])
        X, Y, di, br = -px[g][-900:], py[g][-900:], di[g][-900:], br[g][-900:]
        if len(Y) < 3:
            continue
        u, v, d = pr(np.c_[X, Y, h2(X, Y)], n)
        u, v = K(u, v)
        for q in range(len(u) - 1):
            if min(d[q], d[q + 1]) < .7 or v[q] > H * 2 or abs(u[q]) > W * 3:
                continue
            dik = (.055 + br[q] * .20) * MAAT * F0 * s / d[q]
            st = min(1., dik) * float(di[q]) * min(1, .45 + d[q] / 12)
            p1, p2 = (int(u[q] * 16), int(v[q] * 16)), (int(u[q + 1] * 16), int(v[q + 1] * 16))
            cv2.line(spoor, p1, p2, int(st * 255), max(1, int(round(dik * .7))), cv2.LINE_AA, 4)
            o = int(max(1, dik * .5) * 16)
            cv2.line(rand, (p1[0] - o, p1[1] + o // 3), (p2[0] - o, p2[1] + o // 3), int(st * 200), max(1, int(dik * .35)), cv2.LINE_AA, 4)
    sn = np.clip((lum - 128) / 22, 0, 1)
    ruw = np.clip(.62 + .30 * cv2.resize(RAF, (W, H)), .1, 1.)
    return [cv2.GaussianBlur(q.astype(np.float32) / 255, (0, 0), .8 * s) * sn * ruw for q in (spoor, rand)], sn


def figuur(o, n, s, x0, y0, sch=True):
    """Getekende Onkel -> beeld van de telefoon; en zijn zachte schaduw op de sneeuw."""
    inf = json.load(open(o['uit'] + '.json')) if os.path.exists(o['uit'] + '.json') else None
    if not inf:
        return np.zeros((H, W, 4), np.float32), None
    C = CAM[n]
    a, zz = cv2.imread(o['uit'] + '.png', -1).astype(np.float32), cv2.imread(o['uit'] + '.z.png', -1).astype(np.float32) / 2000
    a[..., :3] *= a[..., 3:] / 255
    Bv, oog, fv = Gr.camera(o)
    m, d = o['W'], np.linalg.norm(np.array(o['doel']) * (1, -1, 1) - C)
    Kv = np.array([[fv, 0, m / 2], [0, fv, m / 2], [0, 0, 1.]])
    Kr = np.array([[F0 * s, 0, (360 - x0) * s], [0, F0 * s, (640 - y0) * s], [0, 0, 1.]])
    Hm = Kr @ ROT[n] @ Bv.T @ np.linalg.inv(Kv) @ np.array([[1, 0, inf['x0']], [0, 1, inf['y0']], [0, 0, 1.]])
    if F0 * s / fv < .8:
        a = cv2.GaussianBlur(a, (0, 0), .42 / (F0 * s / fv))
    fig = cv2.warpPerspective(a, Hm, (W, H), flags=cv2.INTER_LINEAR)
    yy, xx = np.mgrid[0:zz.shape[0]:3, 0:zz.shape[1]:3]
    q = zz[::3, ::3]
    g = q > 0
    q = q[g]
    X = oog[:, None] + q * ((xx[g] + inf['x0'] - m / 2) / fv * Bv[0][:, None] + (yy[g] + inf['y0'] - m / 2) / fv * Bv[1][:, None] + Bv[2][:, None])
    u, v, z = pr(np.c_[X[0], X[1], h2(X[0], X[1])], n)
    iu, iv = ((u - x0) * s / 4).astype(int), ((v - y0) * s / 4).astype(int)
    ok = (iu >= 0) & (iv >= 0) & (iu < W // 4) & (iv < H // 4) & (z > .3)
    sc = np.zeros((H // 4, W // 4), np.float32)
    sc[iv[ok], iu[ok]] = 1
    straal = F0 * s / d / 4
    kk = max(3, int(.10 * straal)) | 1
    sc = cv2.GaussianBlur(cv2.morphologyEx(sc, cv2.MORPH_CLOSE, np.ones((kk, kk))), (0, 0), max(.7, .09 * straal))
    return fig, cv2.resize(sc, (W, H)) * .46


def wolk(fr, fig, t, n, s, K):
    Q = b.sneeuw(t)
    if not len(Q):
        return fr
    X, Y = -Q[:, 0], -Q[:, 1]
    u, v, d = pr(np.c_[X, Y, Q[:, 2] + h2(X, Y) - HL.hoogte(Y)], n)
    u, v = K(u, v)
    # de skiër zelf blijft altijd goed zichtbaar: dicht bij hem, en vlak voor de camera, is de wolk dun
    su, sv, sd = pr([*S[n], h2(*S[n]) + .75], n)
    su, sv = K(su, sv)
    hs = 1.6 * F0 * s / sd[0]
    vrij = np.clip((np.hypot((u - su[0]) / (.42 * hs), (v - sv[0]) / (.62 * hs)) - 1) / .8, 0, 1) * np.clip((d - 2.5) / 4, .15, 1)
    Q = Q.copy()
    Q[:, 4] *= vrij
    A_, vl = np.zeros((H // 2, W // 2), np.float32), np.zeros((H, W), np.uint8)
    for i in np.where(d > 1.)[0]:
        R = Q[i, 3] * MAAT * F0 * s / d[i]
        if Q[i, 5] == 0:
            R = max(R / 2, .7)
            x, y, m = u[i] / 2, v[i] / 2, 2 * R + 1
            a0, b0, c0, e0 = int(max(0, x - m)), int(max(0, y - m)), int(min(W // 2, x + m + 1)), int(min(H // 2, y + m + 1))
            if c0 > a0 and e0 > b0:
                A_[b0:e0, a0:c0] += Q[i, 4] * min(.55, .10 + R * .03) * np.exp(-1.5 * (((np.arange(a0, c0) - x) / R) ** 2 + (((np.arange(b0, e0) - y) / R) ** 2)[:, None])).astype(np.float32)
        elif 0 <= u[i] < W and 0 <= v[i] < H and R > .35 and vrij[i] > .5:
            cv2.circle(vl, (int(u[i] * 16), int(v[i] * 16)), int(max(R * .62, .6) * 16), int(255 * min(1., R * .7)), -1, cv2.LINE_AA, 4)
    A_ *= np.clip(1 + .38 * np.roll(RAF, (int(t * 23), int(t * 11)), (0, 1)), .15, 2)
    st = max(2, int(3 * s))
    lt = np.clip((A_ - np.roll(np.roll(A_, st, 0), st // 2, 1)) / (.25 + A_), -1, 1)
    op, li = cv2.resize(1 - np.exp(-1.35 * A_), (W, H)), cv2.resize(np.clip(.62 + .55 * lt, 0, 1), (W, H))[..., None]
    kl = np.array((190, 181, 172), np.float32) * (1 - li) + np.array((222, 214, 206), np.float32) * li
    A = matrix(int(round(t * FPS)))
    hp = K(*pr(A[:3, 3] + np.array([0, 0, .7 * MAAT]), n)[:2])[1][0]                  # boven de heup blijft hij goed zichtbaar
    dek = np.clip((hp - np.arange(H, dtype=np.float32)) / 12 + .5, 0, 1)[:, None]
    op = (op * (1 - .72 * fig[..., 3] / 255 * dek))[..., None] * .72
    fr = fr * (1 - op) + kl * op
    vl = cv2.GaussianBlur(vl.astype(np.float32) / 255, (0, 0), .55 * s)[..., None] * .42
    return fr * (1 - vl) + np.array((230, 224, 218), np.float32) * vl


def beeld(t, F):
    n = cam(t)
    fr, s, x0, y0 = plaat(t, F)
    fr = fr.astype(np.float32)
    K = lambda u, v: ((u - x0) * s, (v - y0) * s)
    o = opdracht(t)
    if not o:
        return fr
    lum = cv2.GaussianBlur(cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY), (0, 0), .8).astype(np.float32)
    (spoor, rand), sn = sporen(t, n, s, K, lum)
    fr *= 1 - spoor[..., None] * np.array((.09, .12, .145), np.float32)
    fr += rand[..., None] * 9
    fig, schaduw = figuur(o, n, s, x0, y0)
    if schaduw is not None:
        fr *= 1 - schaduw[..., None] * sn[..., None] * np.array((.60, .72, .80), np.float32)
    # licht van een grijze dag, met een beetje nevel in de verte
    al, kl = fig[..., 3:] / 255, fig[..., :3]
    g = (kl @ np.array((.114, .587, .299), np.float32))[..., None]
    kl = (g + (kl - g) * .86) * np.array((.84, .79, .755), np.float32) + al * np.array((7, 5, 4), np.float32)
    fig = np.dstack([kl, al * 255])
    i = int(round(t * FPS))
    c, c2 = (np.array(K(*pr((matrix(q) @ np.array([0, 0, .9, 1]))[:3], m)[:2])).ravel() for q, m in ((i, n), (i - 1, max(0, n - 1))))
    dl = (c - c2) * .35
    l = np.linalg.norm(dl)
    if l > 2.5:                                                 # bewegingsonscherpte
        l2 = min(l, 40)
        r = int(l2 / 2) + 2
        ker = np.zeros((2 * r + 1, 2 * r + 1), np.float32)
        e = dl / l * l2 / 2
        cv2.line(ker, (int((r - e[0]) * 16), int((r - e[1]) * 16)), (int((r + e[0]) * 16), int((r + e[1]) * 16)), 1., 1, cv2.LINE_AA, 4)
        fig = cv2.filter2D(fig, -1, ker / ker.sum())
    fig = cv2.GaussianBlur(fig, (0, 0), .42 * s)
    fr = fr * (1 - fig[..., 3:] / 255) + fig[..., :3]
    fr = wolk(fr, fig, t, n, s, K)
    kor = cv2.resize(rg.normal(0, 3., (H // 2, W // 2)).astype(np.float32), (W, H))[..., None]
    return fr + np.clip(fig[..., 3:] / 255, 0, 1) * kor


_T = {}


def ondertitel(fr, t):
    for z in ZEG:
        a, e = z['t'] - .05, z['t'] + z['duur'] + .5
        if not a <= t < e or not z.get('nl'):
            continue
        if z['nl'] not in _T:
            from PIL import Image, ImageDraw, ImageFont
            im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(im).multiline_text((W / 2, H * .80), z['nl'], font=ImageFont.truetype(os.path.join(Tk.FONTS, Tk.GOTISCH), 64), fill=(255, 250, 238, 255), anchor='mm', align='center', spacing=14, stroke_width=5, stroke_fill=(52, 34, 24, 255))
            _T[z['nl']] = np.array(im).astype(np.float32)[..., [2, 1, 0, 3]]
        q = _T[z['nl']]
        d = q[..., 3:] / 255 * min(1, (t - a) / .12, (e - t) / .2)
        fr = fr * (1 - d) + q[..., :3] * d
    return fr


def klaar(t, F): return np.clip(ondertitel(beeld(t, F), t), 0, 255).astype(np.uint8)


def bron():
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', M_ + 'bron.mp4', '-vf', 'fps=30', '-frames:v', str(N_), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, 1280, 720, 3)


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        T = [float(q) for q in sys.argv[2:]]
        Mk.render_onkel([o for o in map(opdracht, T) if o], 4)
        al = bron()
        for t in T:
            cv2.imwrite(M_ + f'st_{t}.jpg', klaar(t, al[cam(t)]))
    else:
        N = int(DUUR * FPS)
        Mk.render_onkel([o for o in (opdracht(i / FPS) for i in range(N)) if o], 4)
        zoom(0)
        al = bron()
        import multiprocessing as mp

        def een(i):
            cv2.setNumThreads(1)
            return klaar(i / FPS, al[cam(i / FPS)])[..., ::-1].tobytes()
        P = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', M_ + 'geluid.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sys.argv[1]], stdin=subprocess.PIPE)
        with mp.get_context('fork').Pool(4) as p:
            for q in p.imap(een, range(N), 4):
                P.stdin.write(q)
        P.stdin.close()
        P.wait()
