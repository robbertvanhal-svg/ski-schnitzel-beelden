"""Onkel Wiener van top tot teen voor zijn hut, in een sneeuwstorm (story 1080x1920).
Gebruik: python huttenfilm.py config.json uit.mp4
config: {"muziek": pad.mp3, "bron": "...", "titel": "...", "kop": "...",
         "regels": ["ondertitel NL", ...], "stem": [wav per regel]}
"""
import sys, json, math, subprocess, random, os, array
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OW = os.path.dirname(HERE)
K = os.environ.get('SKI_FONTS', os.path.join(OW, 'fonts') + os.sep)
W, H, FPS = 1080, 1920, 30
CREAM = (244, 231, 203); RED = (179, 38, 43); GREEN = (47, 82, 51); BROWN = (58, 42, 28)
def F(n, s): return ImageFont.truetype(os.path.join(K, n), s)
cfg = json.load(open(sys.argv[1], encoding='utf-8')); OUT = sys.argv[2]
texts = cfg['regels']; stem = cfg.get('stem')

# ---------- timing
def audio_len(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True)
    return float(r.stdout.strip())
if stem:
    talk = [audio_len(p) for p in stem]
    segd = [t + 0.2 for t in talk]; segd[0] += 0.4; segd[-1] += 1.0
    env = []
    for p in stem:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '12000', '-f', 's16le', '-'], capture_output=True).stdout
        a = array.array('h', raw); step = 12000 // FPS
        env.append([math.sqrt(sum(x * x for x in a[j:j + step]) / max(1, len(a[j:j + step]))) for j in range(0, len(a), step)])
    peak = max(max(e) for e in env) or 1
else:
    talk = [2.0] * len(texts); segd = [2.6] * len(texts)
LEAD = 0.4  # eerste regel start iets later (intro-beeld)
starts = [LEAD + sum(segd[:i]) for i in range(len(segd))]
DUR = LEAD + sum(segd)

# ---------- achtergrond: Robberts hut in de winter, iets kouder/stormachtiger
bg0 = Image.open(os.path.join(HERE, 'huette-winter.png')).convert('RGB')
sc = H / bg0.height * 1.06
bg0 = bg0.resize((int(bg0.width * sc), int(bg0.height * sc)), Image.LANCZOS)
cold = Image.new('RGB', bg0.size, (205, 220, 235))
bg0 = Image.blend(bg0, cold, 0.16)
BGX = bg0.width - W - 40; BGY = bg0.height - H
def wrap(d, txt, font, maxw):
    words = txt.split(); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]
# titel bovenaan (in de lege lucht van het schilderij)
title = Image.new('RGBA', (W, 330), (0, 0, 0, 0)); g = ImageDraw.Draw(title)
g.text((W / 2, 70), 'De Ski-Schnitzel', font=F('GrenzeGotisch.ttf', 66), fill=GREEN, anchor='mm')
g.text((W / 2, 128), cfg.get('kop', 'SNEEUWALARM'), font=F('AlegreyaSC-Bold.ttf', 36), fill=GREEN, anchor='mm')
g.line([(330, 160), (500, 160)], fill=RED, width=2); g.line([(580, 160), (750, 160)], fill=RED, width=2)
g.text((W / 2, 160), '*', font=F('Alegreya.ttf', 30), fill=RED, anchor='mm')
fs = 92
while g.textlength(cfg.get('titel', 'Es schneit!'), font=F('AlfaSlabOne-Regular.ttf', fs)) > 960: fs -= 4
g.text((W / 2, 232), cfg.get('titel', 'Es schneit!'), font=F('AlfaSlabOne-Regular.ttf', fs), fill=RED, anchor='mm',
       stroke_width=4, stroke_fill=(250, 244, 230))
frame_l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(frame_l)
g.rectangle([18, 18, W - 19, H - 19], outline=GREEN, width=6); g.rectangle([34, 34, W - 35, H - 35], outline=GREEN, width=2)
# bordje onderaan
st_ = '@de.ski.schnitzel · Bron: ' + cfg.get('bron', ''); f_ = 30
while g.textlength(st_, font=F('AlegreyaSC-Bold.ttf', f_)) > 640: f_ -= 1
g.rounded_rectangle([W / 2 - 360, H - 140, W / 2 + 360, H - 70], 16, fill=(47, 82, 51, 235), outline=(244, 231, 203, 255), width=3)
g.text((W / 2, H - 105), st_, font=F('AlegreyaSC-Bold.ttf', f_), fill=CREAM, anchor='mm')

# ---------- Onkel Wiener, volledig lichaam (karakterblad vooraanzicht) + pratend gezicht
BODY = Image.open(os.path.join(HERE, 'vooraanzicht.png')).convert('RGBA')
AL = dict(s=0.725, ox=265.5, oy=46.75)  # positie van de kop-uitdrukkingen op het lichaam (template matching)
PARTS = os.path.join(OW, 'parts')
ORDER = ['dicht', 'oo', 'open', 'lach']
KOP = {n: Image.open(os.path.join(PARTS, f'kop_{n}.png')).convert('RGBA') for n in ORDER}
fm = Image.new('L', KOP['dicht'].size, 0)
ImageDraw.Draw(fm).ellipse([395 - 118, 205 - 112, 395 + 118, 205 + 140], fill=255)
fm = np.array(fm.filter(ImageFilter.GaussianBlur(16)), dtype=np.float32)
FACE = []
for n in ORDER:
    a_ = np.array(KOP[n], dtype=np.float32)
    a_[:, :, 3] = a_[:, :, 3] * fm / 255.0
    FACE.append(a_)
EYE_BOXES = [(322, 148, 382, 186), (416, 148, 482, 188)]
EYE_MASKS = []
for (x0, y0, x1, y1) in EYE_BOXES:
    m = Image.new('L', (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).ellipse([3, 3, x1 - x0 - 4, y1 - y0 - 4], fill=255)
    EYE_MASKS.append(np.array(m.filter(ImageFilter.GaussianBlur(5)), dtype=np.float32)[:, :, None] / 255.0)
def face(m, k):
    mm = max(0.0, min(2.999, m)); i = int(mm); f = mm - i
    arr = FACE[i] * (1 - f) + FACE[i + 1] * f
    if k > 0.02:
        kk = min(0.8, k); arr = arr.copy()
        for (x0, y0, x1, y1), msk in zip(EYE_BOXES, EYE_MASKS):
            band = arr[y0:y1, x0:x1]; h = band.shape[0]; yy = np.arange(h, dtype=np.float32)
            sy = np.clip(yy * (1 - 0.8 * kk) + 4 * kk, 0, h - 1); lo = np.floor(sy).astype(int); hi = np.clip(lo + 1, 0, h - 1)
            ff = (sy - lo)[:, None, None]; warped = band[lo] * (1 - ff) + band[hi] * ff
            a2 = msk * kk; arr[y0:y1, x0:x1] = band * (1 - a2) + warped * a2
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
    return im.resize((int(im.width * AL['s']), int(im.height * AL['s'])), Image.LANCZOS)

SJ = [(47, 82, 51, 255), (47, 82, 51, 255), (244, 231, 203, 255), (179, 38, 43, 255), (244, 231, 203, 255)]
DG = (34, 60, 38, 255)
def sjaal(L, t, gust):
    """Tekent de sjaal op laag L (lichaam-coördinaten). Wind van links: slip waait naar rechts."""
    S2 = 2
    big = Image.new('RGBA', (L.width * S2, L.height * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(big)
    s, ox, oy = AL['s'], AL['ox'], AL['oy']
    def P(x, y): return ((ox + x * s) * S2, (oy + y * s) * S2)
    top = [P(300 + i * 10, 300 + 20 * math.sin(i / 19 * math.pi)) for i in range(20)]
    bot = [P(300 + i * 10, 350 + 26 * math.sin(i / 19 * math.pi)) for i in range(20)]
    g.polygon(top + bot[::-1], fill=SJ[0])
    g.line(bot, fill=DG, width=5 * S2, joint='curve'); g.line(top, fill=(78, 120, 82, 255), width=3 * S2, joint='curve')
    for k in range(1, 19): g.line([top[k], bot[k]], fill=(40, 70, 44, 255), width=2 * S2)
    for yy in (0.33, 0.66):
        g.line([(a[0], a[1] + (b[1] - a[1]) * yy) for a, b in zip(top, bot)], fill=SJ[3], width=4 * S2, joint='curve')
    kx, ky = 452, 356
    sw = 6 * math.sin(t * 3.1)
    hang = [P(kx - 4, ky + 6), P(kx + 26, ky + 2), P(kx + 40 + sw, ky + 66), P(kx + 14 + sw, ky + 72)]
    g.polygon(hang, fill=SJ[0]); g.line(hang + [hang[0]], fill=DG, width=3 * S2)
    g.line([P(kx + 8 + sw * 0.7, ky + 48), P(kx + 34 + sw * 0.7, ky + 44)], fill=SJ[3], width=7 * S2)
    n = 44; Lng = 330 * (0.85 + 0.15 * gust)
    mid, wid = [], []
    for i in range(n + 1):
        u = i / n
        mid.append((kx + 8 + u * Lng, ky - 6 - 40 * u + (4 + 30 * u) * math.sin(u * 5.5 - t * 8.5 * gust) + 5 * math.sin(t * 3.7 + u * 2)))
        wid.append(22 - 4 * u + 3 * math.sin(u * 5.5 - t * 8.5 * gust + 1.2))
    up, dn = [], []
    for i in range(n + 1):
        x0, y0 = mid[max(0, i - 1)]; x1, y1 = mid[min(n, i + 1)]
        dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy) or 1; nx, ny = -dy / l, dx / l
        up.append((mid[i][0] + nx * wid[i], mid[i][1] + ny * wid[i])); dn.append((mid[i][0] - nx * wid[i], mid[i][1] - ny * wid[i]))
    g.polygon([P(*q) for q in up + dn[::-1]], fill=SJ[0])
    for i in range(1, n):
        if math.sin(i / n * 5.5 - t * 8.5 * gust) < -0.4: g.line([P(*up[i]), P(*dn[i])], fill=(40, 70, 44, 255), width=4 * S2)
    for i in (13, 16, 27, 30, 40):
        g.line([P(*up[i]), P(*dn[i])], fill=SJ[3] if i in (16, 30) else SJ[2], width=9 * S2)
    g.line([P(*q) for q in up], fill=DG, width=3 * S2, joint='curve'); g.line([P(*q) for q in dn], fill=DG, width=3 * S2, joint='curve')
    g.ellipse([*P(kx - 30, ky - 26), *P(kx + 28, ky + 28)], fill=(40, 72, 45, 255), outline=DG, width=3 * S2)
    for f in range(6):
        x0_ = up[-1][0] + (dn[-1][0] - up[-1][0]) * (f + 0.5) / 6; y0 = up[-1][1] + (dn[-1][1] - up[-1][1]) * (f + 0.5) / 6
        g.line([P(x0_, y0), P(x0_ + 20 + 5 * math.sin(t * 12 + f), y0 + 7 * math.sin(t * 10 + f * 1.7))], fill=SJ[3], width=3 * S2)
    L.alpha_composite(big.resize(L.size, Image.LANCZOS))

# lichaam op het scherm
BB = BODY.getbbox()
BODY = BODY.crop((BB[0] - 40, 0, BB[2] + 400, BB[3] + 4))   # ruimte rechts voor de wapperende sjaal
AL['ox'] -= BB[0] - 40
BSC = 1180 / BODY.height
FEET = (int(150 + (BB[0] - (BB[0] - 40) + (BB[2] - BB[0]) / 2) * BSC), H - 175)  # voeten-midden op het scherm
BX0 = FEET[0] - int((40 + (BB[2] - BB[0]) / 2) * BSC); BY0 = FEET[1] - int(BODY.height * BSC)
shadow = Image.new('RGBA', (560, 90), (0, 0, 0, 0)); ImageDraw.Draw(shadow).ellipse([0, 0, 559, 89], fill=(60, 70, 90, 110))
shadow = shadow.filter(ImageFilter.GaussianBlur(14))

# ---------- tekstballon (NL-ondertitel)
def bubble(txt):
    f = F('Alegreya.ttf', 48); bw = 860
    lines = wrap(ImageDraw.Draw(Image.new('L', (1, 1))), txt, f, bw - 80)
    bh = 50 + len(lines) * 58
    im = Image.new('RGBA', (bw + 10, bh + 80), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([6, 6, bw + 6, bh + 6], 34, fill=(58, 42, 28, 60))
    tx = 330
    g.polygon([(tx, bh - 10), (tx + 70, bh - 10), (tx - 30, bh + 72)], fill=BROWN)
    g.rounded_rectangle([0, 0, bw, bh], 34, fill=(255, 252, 244, 255), outline=BROWN, width=5)
    g.polygon([(tx + 6, bh - 8), (tx + 64, bh - 8), (tx - 20, bh + 60)], fill=(255, 252, 244, 255))
    g.line([(tx + 6, bh - 2), (tx - 20, bh + 60), (tx + 64, bh - 2)], fill=BROWN, width=5)
    yy = 25
    for l in lines: g.text((40, yy), l, font=f, fill=BROWN); yy += 58
    return im
bubbles = [bubble(t) for t in texts]
BUB_BOTTOM = BY0 - 10

# ---------- sneeuwstorm
random.seed(3)
LAGEN = [  # (aantal, straal, snelheid, wind, blur)
    [(random.uniform(-400, W), random.uniform(0, H), random.uniform(1.5, 3), random.uniform(90, 160)) for _ in range(260)],
    [(random.uniform(-400, W), random.uniform(0, H), random.uniform(3, 6), random.uniform(200, 320)) for _ in range(140)],
    [(random.uniform(-400, W), random.uniform(0, H), random.uniform(9, 16), random.uniform(500, 750)) for _ in range(16)],
]
def sneeuw(base, t, laag, gust, blur=0):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(L)
    for (fx, fy, r, sp) in LAGEN[laag]:
        yy = (fy + t * sp) % (H + 40) - 20
        xx = (fx + t * sp * 0.9 * gust + math.sin(t * 2.5 + fy) * 14) % (W + 400) - 200
        if laag == 1 and gust > 1.25:  # windstrepen bij vlagen
            g.line([(xx - r * 4, yy - r * 1.6), (xx, yy)], fill=(255, 255, 255, 140), width=max(1, int(r * 0.7)))
        g.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 235 if laag < 2 else 200))
    if blur: L = L.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(L)

# ---------- audio (muziek loopt door tot het einde, stem erover)
music = cfg['muziek']
cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-stream_loop', '-1', '-i', music]
if stem:
    for p in stem: cmd += ['-i', p]
    parts = []; labels = []
    for i, st in enumerate(starts):
        ms = int((st + 0.1) * 1000); parts.append(f'[{i + 2}:a]adelay={ms}|{ms},apad[v{i}]'); labels.append(f'[v{i}]')
    filt = ';'.join(parts) + f';[1:a]volume=0.20,afade=t=in:d=0.3,afade=t=out:st={DUR - 1.5}:d=1.5[m];[m]{"".join(labels)}amix=inputs={len(stem) + 1}:duration=first:normalize=0[a]'
    cmd += ['-filter_complex', filt, '-map', '0:v', '-map', '[a]']
else:
    cmd += ['-af', f'afade=t=in:d=0.3,afade=t=out:st={DUR - 1.5}:d=1.5', '-map', '0:v', '-map', '1:a']
cmd += ['-t', f'{DUR:.2f}', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '20', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', OUT]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

N = int(DUR * FPS)
mouth = 0.0; sm = 0.0; blink_t = None; next_blink = 1.2
random.seed(11)
for i in range(N):
    t = i / FPS
    seg = max([k for k in range(len(starts)) if starts[k] <= t + 1e-6] or [0])
    ts = t - starts[seg]
    gust = 1 + 0.35 * math.sin(t * 0.9) + 0.25 * math.sin(t * 2.3 + 0.5)
    # achtergrond: trage zoom + lichte schok bij windvlagen
    z = 1 + 0.035 * t / DUR
    cw, ch = int(W / z), int(H / z)
    cx = BGX + (W - cw) // 2 + int(3 * math.sin(t * 7) * max(0, gust - 1.2)); cy = BGY + (H - ch) // 2
    fr = bg0.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.BILINEAR).convert('RGBA')
    # mistige sneeuwsluier
    fog = int(40 + 30 * max(0, gust - 1))
    fr.alpha_composite(Image.new('RGBA', (W, H), (235, 242, 250, fog)))
    sneeuw(fr, t, 0, gust, blur=1)
    fr.alpha_composite(title, (0, 30))
    # mond volgt de stem
    if stem and 0 <= ts < talk[seg] + 0.3:
        fi = int((ts - 0.1) * FPS); e = env[seg]
        raw = e[fi] / peak if 0 <= fi < len(e) else 0.0
    else:
        raw = 0.0
    sm = raw if raw > sm else sm * 0.62 + raw * 0.38
    target = min(2.9, sm * 3.6) if sm >= 0.03 else (2.5 if (t < starts[0] or seg == len(texts) - 1 and ts > talk[-1]) else 0.15)
    mouth += (target - mouth) * (0.55 if target > mouth else 0.28)
    if t >= next_blink: blink_t = t; next_blink = t + random.uniform(2.6, 5.2)
    bk = 0.0
    if blink_t is not None:
        e_ = t - blink_t
        if e_ < 0.16: bk = math.sin(e_ / 0.16 * math.pi)
        else: blink_t = None
    body = BODY.copy()
    fc = face(mouth, bk)
    body.alpha_composite(fc, (int(round(AL['ox'])), int(round(AL['oy']))))
    sjaal(body, t, gust)
    bw_, bh_ = int(body.width * BSC), int(body.height * BSC * (1 + 0.006 * math.sin(t * 1.2)))
    bimg = body.resize((bw_, bh_), Image.BILINEAR)
    # leunt tegen de wind in + adem/sway
    ang = -1.2 - 0.8 * (gust - 1) + 0.7 * math.sin(t * 0.8) + sm * 0.4
    pivot = (FEET[0] - BX0, bh_)
    bimg = bimg.rotate(ang, resample=Image.BICUBIC, center=pivot)
    rise = 0 if t > 0.6 else (1 - t / 0.6) ** 3 * 80
    fr.alpha_composite(shadow, (FEET[0] - 280, FEET[1] - 45))
    fr.alpha_composite(bimg, (BX0, int(FEET[1] - bh_ + rise)))
    sneeuw(fr, t, 1, gust)
    # ballon
    def put(b, alpha, dy):
        if alpha <= 0.01: return
        L = b
        if alpha < 0.999: L = b.copy(); L.putalpha(b.getchannel('A').point(lambda v, a=alpha: int(v * a)))
        fr.alpha_composite(L, (100, int(BUB_BOTTOM - b.height + dy)))
    if t >= starts[0]:
        fin = max(0.0, min(1.0, (ts - 0.05) / 0.25)); ease = 1 - (1 - fin) ** 3
        if seg > 0 and ts < 0.12: put(bubbles[seg - 1], 1 - ts / 0.12, -6 * ts / 0.12)
        put(bubbles[seg], ease, 18 * (1 - ease))
    sneeuw(fr, t, 2, gust, blur=3)
    fr.alpha_composite(frame_l)
    if i in (int(2.0 * FPS), int(N * 0.5), N - 20):
        fr.convert('RGB').save(OUT.replace('.mp4', f'-f{i}.jpg'), quality=88)
    proc.stdin.write(fr.convert('RGB').tobytes())
proc.stdin.close(); proc.wait()
print('klaar', OUT, round(DUR, 1), 's')
