"""SNEEUWVAL-SPECIAL (afgeleid van ../weerbericht.py). Onkel Wiener presenteert het bergweer - story 1080x1920.
Gebruik: python weerbericht.py config.json uit.mp4
config: {"datum": "MAANDAG 7 DECEMBER", "muziek": "pad.mp3", "bron": "Open-Meteo",
         "intro": "...", "outro": "...",
         "gebieden": [{"naam","lat","lon","icoon": zon|wolk|sneeuw|zonwolk,"berg","dal","tekst"}],
         "stem": optioneel [pad intro, pad gebied1..N, pad outro]  -> duur per segment volgt de stem}
"""
import sys, json, math, subprocess, random, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = os.environ.get('SKI_FONTS', os.path.join(HERE, 'fonts') + os.sep)
PARTS = os.path.join(HERE, 'parts')
W, H, FPS = 1080, 1920, 30
CREAM = (244, 231, 203); RED = (179, 38, 43); GREEN = (47, 82, 51); BROWN = (58, 42, 28); GREY = (110, 90, 70)
def F(n, s): return ImageFont.truetype(os.path.join(K, n), s)

# ---------- sjaal die wappert in de storm (in figuur-coördinaten, schaal SC)
SJ_KLEUR = [(47, 82, 51, 255), (47, 82, 51, 255), (244, 231, 203, 255), (179, 38, 43, 255), (244, 231, 203, 255)]
def sjaal(fig, t):
    S2 = 2
    L = Image.new('RGBA', (fig.width * S2, fig.height * S2), (0, 0, 0, 0)); g = ImageDraw.Draw(L)
    def P(x, y): return (x * SC * S2, y * SC * S2)
    # band om de nek (lichte doorbuiging)
    top = [P(296 + i * 10, 298 + 22 * math.sin(i / 19 * math.pi)) for i in range(20)]
    bot = [P(296 + i * 10, 346 + 26 * math.sin(i / 19 * math.pi)) for i in range(20)]
    DG = (34, 60, 38, 255)
    g.polygon(top + bot[::-1], fill=SJ_KLEUR[0])
    g.line(bot, fill=DG, width=6 * S2, joint='curve'); g.line(top, fill=(78, 120, 82, 255), width=3 * S2, joint='curve')
    for k in range(1, 19):  # ribbels
        g.line([top[k], bot[k]], fill=(40, 70, 44, 255), width=2 * S2)
    for yy in (0.33, 0.66):  # rode streep rond de nek
        g.line([(tp[0], tp[1] + (bt[1] - tp[1]) * yy) for tp, bt in zip(top, bot)], fill=SJ_KLEUR[3], width=5 * S2, joint='curve')
    kx, ky = 452, 352
    # korte tweede slip (laat het schnitzel-zakje vrij)
    sw = 6 * math.sin(t * 3.1)
    hang = [P(kx - 4, ky + 6), P(kx + 26, ky + 2), P(kx + 40 + sw, ky + 62), P(kx + 14 + sw, ky + 68)]
    g.polygon(hang, fill=SJ_KLEUR[0]); g.line(hang + [hang[0]], fill=DG, width=3 * S2)
    g.line([P(kx + 8 + sw * 0.7, ky + 46), P(kx + 34 + sw * 0.7, ky + 42)], fill=SJ_KLEUR[3], width=7 * S2)
    # wapperende slip naar rechts: één doorlopend lint, golf loopt met de wind mee
    gust = 1 + 0.35 * math.sin(t * 0.9) + 0.2 * math.sin(t * 2.3)
    n = 40; Lng = 240 * (0.88 + 0.12 * gust)
    mid, wid = [], []
    for i in range(n + 1):
        u = i / n
        mid.append((kx + 8 + u * Lng, ky - 6 - 34 * u + (4 + 24 * u) * math.sin(u * 5.0 - t * 8 * gust) + 4 * math.sin(t * 3.7 + u * 2)))
        wid.append(22 - 4 * u + 3 * math.sin(u * 5.0 - t * 8 * gust + 1.2))
    up, dn = [], []
    for i in range(n + 1):
        x0, y0 = mid[max(0, i - 1)]; x1, y1 = mid[min(n, i + 1)]
        dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l, dx / l
        up.append((mid[i][0] + nx * wid[i], mid[i][1] + ny * wid[i])); dn.append((mid[i][0] - nx * wid[i], mid[i][1] - ny * wid[i]))
    g.polygon([P(*q) for q in up + dn[::-1]], fill=SJ_KLEUR[0])
    for i in range(1, n):
        shade = math.sin(i / n * 5.0 - t * 8 * gust)
        if shade < -0.4: g.line([P(*up[i]), P(*dn[i])], fill=(40, 70, 44, 255), width=4 * S2)
    for i in (12, 15, 24, 27, 36):
        g.line([P(*up[i]), P(*dn[i])], fill=SJ_KLEUR[3] if i in (15, 27) else SJ_KLEUR[2], width=9 * S2)
    g.line([P(*q) for q in up], fill=DG, width=3 * S2, joint='curve'); g.line([P(*q) for q in dn], fill=DG, width=3 * S2, joint='curve')
    g.ellipse([*P(kx - 30, ky - 26), *P(kx + 28, ky + 28)], fill=(40, 72, 45, 255), outline=DG, width=3 * S2)
    # franjes
    ex, ey = mid[-1]
    for f in range(6):
        y0 = up[-1][1] + (dn[-1][1] - up[-1][1]) * (f + 0.5) / 6
        x0_ = up[-1][0] + (dn[-1][0] - up[-1][0]) * (f + 0.5) / 6
        g.line([P(x0_, y0), P(x0_ + 18 + 4 * math.sin(t * 12 + f), y0 + 6 * math.sin(t * 10 + f * 1.7))], fill=SJ_KLEUR[3], width=3 * S2)
    L = L.resize(fig.size, Image.LANCZOS)
    out = fig.copy(); out.alpha_composite(L)
    return out

# ---------- tekeningen voor de tip-kaarten (140x140)
def tekening(kind):
    s = 3; R_ = 140 * s
    im = Image.new('RGBA', (R_, R_), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    def B(*v): return [c * s for c in v]
    if kind == 'sneeuwpop':
        g.ellipse(B(30, 62, 110, 138), fill=(255, 255, 255, 255), outline=BROWN, width=3 * s)
        g.ellipse(B(44, 22, 96, 72), fill=(255, 255, 255, 255), outline=BROWN, width=3 * s)
        g.rectangle(B(50, 4, 90, 26), fill=GREEN); g.rectangle(B(42, 22, 98, 28), fill=GREEN)
        g.ellipse(B(58, 40, 64, 46), fill=BROWN); g.ellipse(B(76, 40, 82, 46), fill=BROWN)
        g.polygon(B(68, 50, 90, 56, 68, 58), fill=(230, 120, 40))
        g.rectangle(B(44, 68, 96, 76), fill=RED); g.rectangle(B(84, 68, 94, 96), fill=RED)
        for yy in (88, 104, 120): g.ellipse(B(67, yy, 73, yy + 6), fill=BROWN)
    elif kind == 'vuur':
        for x0 in (22, 52):
            g.rounded_rectangle(B(x0, 112, x0 + 66, 128), 6 * s, fill=(120, 72, 38))
        g.polygon(B(70, 10, 104, 70, 96, 112, 44, 112, 36, 70), fill=RED)
        g.polygon(B(70, 40, 90, 80, 84, 110, 56, 110, 50, 80), fill=(240, 150, 40))
        g.polygon(B(70, 70, 80, 92, 76, 110, 64, 110, 60, 92), fill=(255, 220, 90))
    elif kind == 'let-op':
        g.polygon(B(70, 8, 134, 126, 6, 126), fill=RED)
        g.polygon(B(70, 30, 114, 114, 26, 114), fill=(253, 249, 240))
        g.rounded_rectangle(B(64, 50, 76, 92), 4 * s, fill=BROWN); g.ellipse(B(63, 98, 77, 112), fill=BROWN)
    return im.resize((140, 140), Image.LANCZOS)


cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
areas = cfg['gebieden']
tips = cfg.get('tips', [])

# ---------- timing
def audio_len(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True)
    return float(r.stdout.strip())
stem = cfg.get('stem')
if stem:
    talk = [audio_len(p) for p in stem]
    segd = [t + 0.15 for t in talk]
    segd[0] = max(segd[0], 1.6); segd[-1] += 1.2
    import array
    env = []
    for p in stem:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '12000', '-f', 's16le', '-'], capture_output=True).stdout
        a = array.array('h', raw); step = 12000 // FPS
        env.append([math.sqrt(sum(x * x for x in a[j:j + step]) / max(1, len(a[j:j + step]))) for j in range(0, len(a), step)])
    peak = max(max(e) for e in env) or 1
else:
    talk = [1.4] + [1.3] * (len(areas) + len(tips)) + [1.2]
    segd = [2.2] + [1.8] * (len(areas) + len(tips)) + [2.4]
starts = [sum(segd[:i]) for i in range(len(segd))]
DUR = sum(segd)

# ---------- static background
def wrap(d, txt, font, maxw):
    words = txt.split(); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]
def ctext(d, y, txt, font, fill, maxw=960, lh=1.1):
    for l in wrap(d, txt, font, maxw):
        d.text(((W - d.textlength(l, font=font)) / 2, y), l, font=font, fill=fill); y += int(font.size * lh)
    return y

random.seed(5)
base = Image.new('RGB', (W, H), CREAM)
n = Image.effect_noise((W, H), 18).convert('L')
base = Image.composite(base, Image.new('RGB', (W, H), (232, 214, 180)), n.point(lambda v: 255 if v > 120 else 200))
d = ImageDraw.Draw(base)
d.rectangle([18, 18, W - 19, H - 19], outline=GREEN, width=6); d.rectangle([34, 34, W - 35, H - 35], outline=GREEN, width=2)
y = ctext(d, 70, 'De Ski-Schnitzel', F('GrenzeGotisch.ttf', 66), GREEN) + 6
y = ctext(d, y, cfg.get('kop', 'BERGWEER') + ' · ' + cfg['datum'], F('AlegreyaSC-Bold.ttf', 34), GREEN) + 8
d.line([(330, y + 12), (500, y + 12)], fill=RED, width=2); d.line([(580, y + 12), (750, y + 12)], fill=RED, width=2)
d.text((W / 2, y + 12), '*', font=F('Alegreya.ttf', 30), fill=RED, anchor='mm'); y += 36
ctext(d, y, cfg.get('titel', 'Het weer met Onkel Wiener'), F('AlfaSlabOne-Regular.ttf', 64), RED)

# map (drawn 2x for smooth edges)
outline = json.load(open(os.path.join(HERE, 'aut_outline.json')))
LON0, LON1, LAT0, LAT1 = 9.45, 17.25, 46.3, 49.1
MX, MY, MW = 55, 350, 970
MH = MW * (LAT1 - LAT0) / ((LON1 - LON0) * math.cos(math.radians(47.6)))
def proj(lon, lat): return (MX + (lon - LON0) / (LON1 - LON0) * MW, MY + (LAT1 - lat) / (LAT1 - LAT0) * MH)
S = 2
big = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
pts = [(x * S, y * S) for x, y in (proj(*p) for p in outline)]
bd.polygon([(x + 10 * S, y + 10 * S) for x, y in pts], fill=(58, 42, 28, 60))
bd.polygon(pts, fill=(250, 246, 236, 255), outline=GREEN, width=6 * S)
base.paste(big.resize((W, H), Image.LANCZOS), (0, 0), big.resize((W, H), Image.LANCZOS))
d = ImageDraw.Draw(base)
for nm, lon, lat in [('Wenen', 16.37, 48.21), ('Innsbruck', 11.39, 47.27), ('Salzburg', 13.04, 47.80)]:
    x, y = proj(lon, lat); d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=GREY)
    d.text((x - 10, y - 2) if nm == 'Wenen' else (x + 10, y - 2), nm, font=F('Alegreya.ttf', 26), fill=GREY, anchor='rm' if nm == 'Wenen' else 'lm')

# ---------- weather icons + pin cards
def icon(kind, r=34):
    s = 4; im = Image.new('RGBA', (r * 2 * s + 20 * s, r * 2 * s), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    cx, cy = r * s, r * s
    def sun(cx, cy, rr):
        for a in range(0, 360, 30):
            x1 = cx + math.cos(math.radians(a)) * rr * 1.45; y1 = cy + math.sin(math.radians(a)) * rr * 1.45
            g.line([(cx, cy), (x1, y1)], fill=(230, 140, 40, 255), width=4 * s)
        g.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(246, 196, 60, 255), outline=(200, 110, 30, 255), width=2 * s)
    def cloud(cx, cy, k, col=(225, 230, 236, 255)):
        for dx, dy, rr in [(-0.55, 0.15, 0.42), (0, -0.15, 0.55), (0.55, 0.15, 0.42)]:
            g.ellipse([cx + dx * k - rr * k, cy + dy * k - rr * k, cx + dx * k + rr * k, cy + dy * k + rr * k], fill=col, outline=BROWN + (255,), width=2 * s)
        for dx, dy, rr in [(-0.55, 0.15, 0.40), (0, -0.15, 0.53), (0.55, 0.15, 0.40)]:
            g.ellipse([cx + dx * k - rr * k, cy + dy * k - rr * k, cx + dx * k + rr * k, cy + dy * k + rr * k], fill=col)
        g.rectangle([cx - 0.55 * k, cy + 0.05 * k, cx + 0.55 * k, cy + 0.5 * k], fill=col)
        g.line([(cx - 0.62 * k, cy + 0.55 * k), (cx + 0.62 * k, cy + 0.55 * k)], fill=BROWN + (255,), width=2 * s)
    R = r * s
    if kind == 'zon': sun(cx, cy, R * 0.55)
    elif kind == 'zonwolk': sun(cx - R * 0.3, cy - R * 0.3, R * 0.4); cloud(cx + R * 0.15, cy + R * 0.12, R * 0.75)
    elif kind == 'wolk': cloud(cx, cy - R * 0.05, R * 0.95)
    elif kind == 'sneeuw':
        cloud(cx, cy - R * 0.25, R * 0.85, (205, 214, 224, 255))
        for fx in (-0.45, 0, 0.45):
            x, y = cx + fx * R, cy + R * 0.72
            for a in (0, 60, 120):
                dx = math.cos(math.radians(a)) * R * 0.14; dy = math.sin(math.radians(a)) * R * 0.14
                g.line([(x - dx, y - dy), (x + dx, y + dy)], fill=(70, 110, 160, 255), width=3 * s)
    return im.resize((im.width // s, im.height // s), Image.LANCZOS)

def badge(a):
    f1 = F('AlegreyaSC-Bold.ttf', 24); f2 = F('AlfaSlabOne-Regular.ttf', 34)
    dd = ImageDraw.Draw(Image.new('L', (1, 1)))
    t = a['kaart'] if 'kaart' in a else f"{a['berg']}°"
    cw = int(max(dd.textlength(a['naam'], font=f1), 62 + dd.textlength(t, font=f2)) + 26); ch = 92
    im = Image.new('RGBA', (cw + 4, ch + 4), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([4, 4, cw + 3, ch + 3], 14, fill=(58, 42, 28, 60))
    g.rounded_rectangle([0, 0, cw - 1, ch - 1], 14, fill=(253, 249, 240, 255), outline=RED, width=3)
    g.text((cw / 2, 8), a['naam'], font=f1, fill=GREEN, anchor='mt')
    im.alpha_composite(icon(a['icoon'], 22), (int(cw / 2 - (62 + dd.textlength(t, font=f2)) / 2) - 4, 40))
    g.text((int(cw / 2 - (62 + dd.textlength(t, font=f2)) / 2) + 58, 38), t, font=f2, fill=RED)
    return im
def bigcard(a):
    cw, ch = 340, 360
    im = Image.new('RGBA', (cw + 8, ch + 8), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([8, 8, cw + 7, ch + 7], 26, fill=(58, 42, 28, 70))
    g.rounded_rectangle([0, 0, cw - 1, ch - 1], 26, fill=(253, 249, 240, 255), outline=GREEN, width=6)
    g.rounded_rectangle([12, 12, cw - 13, ch - 13], 20, outline=RED, width=2)
    fs = 52
    while ImageDraw.Draw(im).textlength(a['naam'], font=F('AlfaSlabOne-Regular.ttf', fs)) > cw - 60: fs -= 2
    g.text((cw / 2, 36), a['naam'], font=F('AlfaSlabOne-Regular.ttf', fs), fill=RED, anchor='mt')
    ik = a.get('tekening')
    if ik: im.alpha_composite(tekening(ik), (int(cw / 2 - 70), 100))
    else: im.alpha_composite(icon(a['icoon'], 46), (24, 130))
    if not ik:
        gs = 76
        while g.textlength(a['groot'], font=F('AlfaSlabOne-Regular.ttf', gs)) > cw - 150: gs -= 4
        g.text((cw - 32, 140), a['groot'], font=F('AlfaSlabOne-Regular.ttf', gs), fill=RED, anchor='rt')
        g.text((cw - 32, 235), a.get('sub', ''), font=F('Alegreya.ttf', 30), fill=BROWN, anchor='rt')
    g.line([(40, 282), (cw - 40, 290)], fill=(180, 160, 130), width=2)
    os_ = 36
    while g.textlength(a.get('onder', ''), font=F('Alegreya.ttf', os_)) > cw - 50: os_ -= 2
    g.text((cw / 2, 322), a.get('onder', ''), font=F('Alegreya.ttf', os_), fill=BROWN, anchor='mm')
    return im
cards = [badge(a) for a in areas]
bigs = [bigcard(a) for a in areas] + [bigcard(dict(tp, naam=tp['naam'])) for tp in tips]
ancr = [proj(a['lon'], a['lat']) for a in areas]
# greedy badge placement: above / below / left / right of the pin, avoid overlaps and other pins
placed = []
pos = []
def overlap(r1, r2): return not (r1[2] <= r2[0] or r2[2] <= r1[0] or r1[3] <= r2[1] or r2[3] <= r1[1])
for k, (ax, ay) in enumerate(ancr):
    c = cards[k]; w, h = c.width, c.height
    opts = [(ax - w / 2, ay - h - 22), (ax - w / 2, ay + 22), (ax - w - 22, ay - h / 2), (ax + 22, ay - h / 2),
            (ax - w / 2, ay - h - 130), (ax - w / 2, ay + 130)]
    best = opts[0]
    for o in opts:
        r = (o[0], o[1], o[0] + w, o[1] + h)
        if r[0] < 45 or r[2] > W - 45: continue
        if any(overlap(r, p) for p in placed): continue
        if any(overlap(r, (px - 12, py - 12, px + 12, py + 12)) for px, py in ancr): continue
        best = o; break
    placed.append((best[0], best[1], best[0] + w, best[1] + h)); pos.append(best)
# ---------- Onkel Wiener (karakterblad van Robbert), vloeiend geanimeerd
from PIL import ImageFilter
import numpy as np
SC = 0.97
ORDER = ['dicht', 'oo', 'open', 'lach']
KOP = {n: Image.open(os.path.join(PARTS, f'kop_{n}.png')).convert('RGBA') for n in ORDER}
_fm = Image.new('L', KOP['dicht'].size, 0)
ImageDraw.Draw(_fm).ellipse([395 - 130, 205 - 130, 395 + 130, 205 + 150], fill=255)
_fm = _fm.filter(ImageFilter.GaussianBlur(18))
FACE_NP = []
for n in ORDER:
    im = KOP[n]
    base_ = KOP['dicht'].copy()
    base_.paste(im, (0, 0), Image.composite(_fm, Image.new('L', _fm.size, 0), im.getchannel('A')))
    FACE_NP.append(np.array(base_, dtype=np.float32))
FH, FW = FACE_NP[0].shape[:2]
EYE_BOXES = [(322, 148, 382, 186), (416, 148, 482, 188)]
EYE_MASKS = []
for (x0, y0, x1, y1) in EYE_BOXES:
    m = Image.new('L', (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).ellipse([3, 3, x1 - x0 - 4, y1 - y0 - 4], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(5))
    EYE_MASKS.append(np.array(m, dtype=np.float32)[:, :, None] / 255.0)
_mix_cache = {}
def mix_face(m):
    """m in [0,3]: vloeiende overgang tussen dicht-oo-open-lach."""
    key = round(m * 20)
    if key in _mix_cache: return _mix_cache[key]
    mm = max(0.0, min(2.999, key / 20)); i = int(mm); f = mm - i
    arr = FACE_NP[i] if f < 1e-3 else FACE_NP[i] * (1 - f) + FACE_NP[i + 1] * f
    if len(_mix_cache) > 120: _mix_cache.clear()
    _mix_cache[key] = arr
    return arr
def blink(arr, k):
    """k in [0,1]: ooglid zakt, met zachte rand zodat er geen blokje ontstaat."""
    if k <= 0.02: return arr
    kk = min(0.8, k)
    out = arr.copy()
    for (x0, y0, x1, y1), msk in zip(EYE_BOXES, EYE_MASKS):
        band = arr[y0:y1, x0:x1]
        h = band.shape[0]
        yy = np.arange(h, dtype=np.float32)
        sy = np.clip(yy * (1 - 0.8 * kk) + 4 * kk, 0, h - 1)
        lo = np.floor(sy).astype(int); hi = np.clip(lo + 1, 0, h - 1)
        f = (sy - lo)[:, None, None]
        warped = band[lo] * (1 - f) + band[hi] * f
        a_ = msk * kk
        out[y0:y1, x0:x1] = band * (1 - a_) + warped * a_
    return out
def face_img(m, k):
    arr = blink(mix_face(m), k)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
    return im.resize((int(FW * SC), int(FH * SC)), Image.LANCZOS)

TABLE_Y = 1686
WX, WY = -10, TABLE_Y - int(470 * SC)
NECK = (395 * SC, 330 * SC)
def table_layer():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(L)
    top = TABLE_Y
    g.rectangle([34, top - 6, W - 35, top + 4], fill=(110, 70, 40, 255))
    sq = 30
    for r, yy in enumerate(range(top + 4, H - 35, sq)):
        for c, xx in enumerate(range(34, W - 35, sq)):
            k = (r % 2) + (c % 2)
            col = [(248, 241, 228, 255), (222, 130, 128, 255), (176, 40, 44, 255)][k]
            g.rectangle([xx, yy, min(xx + sq, W - 35), min(yy + sq, H - 35)], fill=col)
    g.rectangle([34, top + 4, W - 35, top + 14], fill=(58, 42, 28, 90))
    # bordje
    g.rounded_rectangle([W / 2 - 300, top + 48, W / 2 + 300, top + 140], 18, fill=(47, 82, 51, 255), outline=(244, 231, 203, 255), width=4)
    st_ = '@de.ski.schnitzel · Bron: ' + cfg.get('bron', 'Open-Meteo'); fs_ = 30
    while g.textlength(st_, font=F('AlegreyaSC-Bold.ttf', fs_)) > 560: fs_ -= 1
    g.text((W / 2, top + 94), st_, font=F('AlegreyaSC-Bold.ttf', fs_), fill=CREAM, anchor='mm')
    return L
TABLE = table_layer()
# ---------- speech bubbles
texts = [cfg['intro']] + [a['tekst'] for a in areas] + [tp['tekst'] for tp in tips] + [cfg['outro']]
def bubble(txt):
    f = F('Alegreya.ttf', 46); bw = 640
    lines = wrap(ImageDraw.Draw(Image.new('L', (1, 1))), txt, f, bw - 70)
    bh = 50 + len(lines) * 56
    im = Image.new('RGBA', (bw + 10, bh + 70), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([6, 6, bw + 6, bh + 6], 34, fill=(58, 42, 28, 60))
    g.polygon([(60, bh - 10), (130, bh - 10), (20, bh + 64)], fill=BROWN)
    g.rounded_rectangle([0, 0, bw, bh], 34, fill=(255, 252, 244, 255), outline=BROWN, width=5)
    g.polygon([(66, bh - 8), (124, bh - 8), (30, bh + 52)], fill=(255, 252, 244, 255))
    g.line([(66, bh - 2), (30, bh + 52), (124, bh - 2)], fill=BROWN, width=5)
    yy = 25
    for l in lines: g.text((35, yy), l, font=f, fill=BROWN); yy += 56
    return im
bubbles = [bubble(t) for t in texts]
BX = 300

def ease_pop(u):
    if u <= 0: return 0
    if u >= 1: return 1
    return 1 + 0.18 * math.sin(u * math.pi) * (1 - u) * 2 if u > 0.5 else (u / 0.5) * 1.12

flakes = [(random.uniform(-300, W), random.uniform(0, H), random.uniform(3, 7), random.uniform(160, 300)) for _ in range(150)]
flakes_voor = [(random.uniform(-300, W), random.uniform(0, H), random.uniform(5, 10), random.uniform(320, 480)) for _ in range(28)]
def storm(g, t, fl):
    # sneeuwstorm: wind van links, vlagen
    gust = 1 + 0.5 * math.sin(t * 0.9) + 0.3 * math.sin(t * 2.3)
    for (fx, fy, r, sp) in fl:
        yy = (fy + t * sp) % (H - 80) + 40
        xx = (fx + t * sp * 0.55 * gust + math.sin(t * 3 + fy) * 10) % (W + 300) - 150
        if xx < 40 or xx > W - 40: continue
        g.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 235), outline=(185, 200, 212, 255))

# ---------- audio
music = cfg['muziek']
cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-stream_loop', '-1', '-i', music]
if stem:
    for p in stem: cmd += ['-i', p]
    parts = []; labels = []
    for i, st in enumerate(starts):
        ms = int((st + 0.15) * 1000); parts.append(f'[{i + 2}:a]adelay={ms}|{ms},apad[v{i}]'); labels.append(f'[v{i}]')
    filt = ';'.join(parts) + f';[1:a]volume=0.22,afade=t=in:d=0.3,afade=t=out:st={DUR - 1.5}:d=1.5[m];[m]{"".join(labels)}amix=inputs={len(stem) + 1}:duration=first:normalize=0[a]'
    cmd += ['-filter_complex', filt, '-map', '0:v', '-map', '[a]']
else:
    cmd += ['-af', f'afade=t=in:d=0.3,afade=t=out:st={DUR - 1.5}:d=1.5', '-map', '0:v', '-map', '1:a']
cmd += ['-t', f'{DUR:.2f}', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '20', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', OUT]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

N = int(DUR * FPS)
mouth = 0.0; sm = 0.0; blink_t = None; next_blink = 1.4
random.seed(11)
snowing = any(a['icoon'] == 'sneeuw' for a in areas)
for i in range(N):
    t = i / FPS
    seg = max(k for k in range(len(starts)) if starts[k] <= t + 1e-6)
    ts = t - starts[seg]
    fr = base.copy().convert('RGBA')
    g = ImageDraw.Draw(fr)
    # snow over the map during snowy areas
    cur_area = seg - 1 if 1 <= seg <= len(areas) else None
    cur_card = seg - 1 if 1 <= seg <= len(areas) + len(tips) else None
    storm(g, t, flakes)
    # pins: shown once their segment started
    for k in range(len(areas)):
        st = starts[k + 1]
        ax, ay = ancr[k]
        active = (cur_area == k)
        if t < st:
            g.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], fill=GREY); continue
        u = (t - st) / 0.35; sc = ease_pop(u)
        r = 11 + (3 * math.sin((t - st) * 8) if active else 0)
        if active: g.ellipse([ax - r - 8, ay - r - 8, ax + r + 8, ay + r + 8], outline=RED, width=3)
        g.ellipse([ax - r, ay - r, ax + r, ay + r], fill=RED if active else GREEN, outline=BROWN, width=2)
        if sc <= 0: continue
        c = cards[k]; px, py = pos[k]
        cw, ch = max(1, int(c.width * sc)), max(1, int(c.height * sc))
        cc = c if (cw, ch) == c.size else c.resize((cw, ch), Image.LANCZOS)
        fr.alpha_composite(cc, (int(px + (c.width - cw) / 2), int(py + (c.height - ch) / 2)))
    if cur_card is not None:
        bc = bigs[cur_card]; u = min(1, ts / 0.45); u = 1 - (1 - u) ** 3
        if cur_card > 0 and ts < 0.25:
            pb = bigs[cur_card - 1].copy(); pb.putalpha(pb.getchannel('A').point(lambda v, a=1 - ts / 0.25: int(v * a)))
            fr.alpha_composite(pb, (int(W - 46 - pb.width), TABLE_Y - pb.height - 20))
        fr.alpha_composite(bc, (int(W - 46 - bc.width + (1 - u) * 520), TABLE_Y - bc.height - 20))
    # Onkel Wiener
    rise = 0 if t > 0.9 else (1 - t / 0.9) ** 3 * 520
    talking = ts < talk[seg]
    if stem:
        fi = int((ts - 0.12) * FPS)
        raw = env[seg][fi] / peak if 0 <= fi < len(env[seg]) else 0.0
    else:
        raw = (abs(math.sin(ts * 9)) * 0.6 + 0.2) if talking else 0.0
    sm = raw if raw > sm else sm * 0.62 + raw * 0.38          # snel open, traag dicht
    greet = cur_area is None
    if sm < 0.03 and not talking:
        target = 2.4 if greet else 0.12                        # rust: lachen bij groet
    else:
        target = min(2.9, sm * 3.6)
    mouth += (target - mouth) * (0.55 if target > mouth else 0.28)
    # knipperen
    if t >= next_blink:
        blink_t = t; next_blink = t + random.uniform(2.6, 5.4)
    bk = 0.0
    if blink_t is not None:
        e = t - blink_t
        if e < 0.16: bk = math.sin(e / 0.16 * math.pi)
        else: blink_t = None
    # adem + zachte hoofdbeweging
    breath = 3.2 * math.sin(t * 1.15) + 1.4 * math.sin(t * 2.6 + 1.2)
    sway = 1.15 * math.sin(t * 0.72) + 0.45 * math.sin(t * 1.9 + 2.1) + sm * 0.9
    if cur_area is not None and ts < 0.9:                      # knikje bij nieuw gebied
        sway -= 2.2 * math.sin(ts / 0.9 * math.pi) * math.exp(-ts * 1.5)
    drift = 5 * math.sin(t * 0.47 + 0.6)
    fig = sjaal(face_img(mouth, bk), t).rotate(sway, resample=Image.BICUBIC, center=NECK)
    fr.alpha_composite(fig, (int(WX + drift), int(WY + breath + rise)))
    fr.alpha_composite(TABLE)
    storm(ImageDraw.Draw(fr), t, flakes_voor)
    # bubble: oude ballon vervaagt, nieuwe glijdt zacht omhoog en verschijnt
    def put_bubble(bimg, alpha, dy):
        if alpha <= 0.01: return
        L = bimg
        if alpha < 0.999:
            L = bimg.copy(); L.putalpha(bimg.getchannel('A').point(lambda v, a=alpha: int(v * a)))
        fr.alpha_composite(L, (BX, int(1205 - bimg.height + dy)))
    fin = max(0.0, min(1.0, (ts - 0.1) / 0.25)); ease = 1 - (1 - fin) ** 3
    if seg > 0 and ts < 0.12:
        put_bubble(bubbles[seg - 1], 1 - ts / 0.12, -6 * (ts / 0.12))
    put_bubble(bubbles[seg], ease, 18 * (1 - ease))
    if i in (int(1.5 * FPS), int((starts[min(3, len(starts) - 1)] + 1.0) * FPS), N - 20):
        fr.convert('RGB').save(OUT.replace('.mp4', f'-f{i}.jpg'), quality=88)
    proc.stdin.write(fr.convert('RGB').tobytes())
proc.stdin.close(); proc.wait()
print('klaar', OUT, round(DUR, 1), 's')
