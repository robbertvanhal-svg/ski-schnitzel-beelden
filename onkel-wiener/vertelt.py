"""Onkel Wiener vertelt - algemeen animatiefilmpje (story 1080x1920).
Gebruik: python vertelt.py config.json uit.mp4
config: {"kicker": "SKIWOORD VAN DE DAG", "titel": "Skiwoord met Onkel Wiener", "muziek": "pad.mp3", "bron": "",
         "paneel": {"type": "foto", "beeld": "pad.png", "woord": "Einkehrschwung", "woord_vanaf": 1}
                 of {"type": "bergen", "items": [{"naam", "cm"}], "eerste_scene": 1}
                 of {"type": "hut", "beeld": "pad.png"}  -> volledig scherm: Onkel Wiener van top tot teen
                    voor het schilderij, in een sneeuwstorm, met wapperende sjaal (onkel.OnkelLichaam),
         "scenes": [{"tekst": "ballontekst", "nl": "Nederlandse ondertitel (optioneel)", "kaart": {"kop", "groot", "onder"} (optioneel)}],
         "woorden": optioneel per stem [[start, duur, woord]] (mondanimatie op klank),
         "stem": optioneel [pad per scene]  -> duur per scene volgt de stem}
Wordt aangeroepen door onkel_wiener_skiwoord.py en onkel_wiener_sneeuw.py.
"""
import sys, json, math, subprocess, random, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
K = os.environ.get('SKI_FONTS', os.path.join(HERE, 'fonts') + os.sep)
PARTS = os.path.join(HERE, 'parts')
W, H, FPS = 1080, 1920, 30
CREAM = (244, 231, 203); RED = (179, 38, 43); GREEN = (47, 82, 51); BROWN = (58, 42, 28); GREY = (110, 90, 70)
PAPER = (253, 249, 240, 255)
def F(n, s): return ImageFont.truetype(os.path.join(K, n), s)
_dd = ImageDraw.Draw(Image.new('L', (1, 1)))
def tl(t, f): return _dd.textlength(t, font=f)

cfg = json.load(open(sys.argv[1], encoding='utf-8')); OUT = sys.argv[2]
scenes = cfg['scenes']; pan = cfg['paneel']
NS = len(scenes)

# ---------- timing
def audio_len(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True)
    return float(r.stdout.strip())
stem = cfg.get('stem')
if stem:
    talk = [audio_len(p) for p in stem]
    segd = [t + 0.35 for t in talk]
    segd[0] = max(segd[0], 1.6); segd[-1] += 1.2
    import array
    env = []
    for p in stem:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '12000', '-f', 's16le', '-'], capture_output=True).stdout
        a = array.array('h', raw); step = 12000 // FPS
        env.append([math.sqrt(sum(x * x for x in a[j:j + step]) / max(1, len(a[j:j + step]))) for j in range(0, len(a), step)])
    peak = max(max(e) for e in env) or 1
else:
    talk = [max(1.6, len(s['tekst']) / 15) for s in scenes]
    segd = [t + 0.7 for t in talk]; segd[-1] += 1.0
starts = [sum(segd[:i]) for i in range(NS)]
DUR = sum(segd)

# ---------- vaste achtergrond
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
def fit(txt, name, size, maxw, mins=20):
    while size > mins and tl(txt, F(name, size)) > maxw: size -= 2
    return F(name, size)

random.seed(5)
base = Image.new('RGB', (W, H), CREAM)
n = Image.effect_noise((W, H), 18).convert('L')
base = Image.composite(base, Image.new('RGB', (W, H), (232, 214, 180)), n.point(lambda v: 255 if v > 120 else 200))
d = ImageDraw.Draw(base)
d.rectangle([18, 18, W - 19, H - 19], outline=GREEN, width=6); d.rectangle([34, 34, W - 35, H - 35], outline=GREEN, width=2)
y = ctext(d, 70, 'De Ski-Schnitzel', F('GrenzeGotisch.ttf', 66), GREEN) + 6
y = ctext(d, y, cfg['kicker'], F('AlegreyaSC-Bold.ttf', 34), GREEN) + 8
d.line([(330, y + 12), (500, y + 12)], fill=RED, width=2); d.line([(580, y + 12), (750, y + 12)], fill=RED, width=2)
d.text((W / 2, y + 12), '*', font=F('Alegreya.ttf', 30), fill=RED, anchor='mm'); y += 36
ctext(d, y, cfg['titel'], fit(cfg['titel'], 'AlfaSlabOne-Regular.ttf', 64, 960), RED)

# ---------- paneel (bovenste helft): PX,PY,PW,PH
HEEFT_NL = any(sc.get('nl') for sc in scenes)
PX, PY, PW, PH = 55, 335, 970, 560
d.rounded_rectangle([PX + 8, PY + 8, PX + PW + 8, PY + PH + 8], 22, fill=(190, 170, 135))
def ease(u): u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3
def ease_pop(u):
    if u <= 0: return 0
    if u >= 1: return 1
    return 1 + 0.18 * math.sin(u * math.pi) * (1 - u) * 2 if u > 0.5 else (u / 0.5) * 1.12
PMASK = Image.new('L', (PW, PH), 0); ImageDraw.Draw(PMASK).rounded_rectangle([0, 0, PW - 1, PH - 1], 22, fill=255)
prng = random.Random(7)
flakes = [(prng.uniform(0, PW), prng.uniform(0, PH), prng.uniform(2.5, 6), prng.uniform(50, 130), prng.uniform(0, 6)) for _ in range(60)]
def snow(g, t, n=60, x0=0, x1=PW, top=0, bottom=PH):
    for (fx, fy, r, sp, ph) in flakes[:n]:
        yy = top + (fy + t * sp) % (bottom - top); xx = x0 + (fx % (x1 - x0)) + math.sin(t * 1.6 + ph) * 10
        g.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 235))

if pan['type'] == 'foto':
    src = Image.open(pan['beeld']).convert('RGB')
    cw = src.width; chh = int(cw * PH / PW); cy1 = int(src.height * pan.get('onderkant', 0.985)); cy0 = cy1 - chh
    PHOTO = src.crop((0, cy0, cw, cy1))
    woord = pan.get('woord'); wv = pan.get('woord_vanaf', 1)
    if woord:
        WF = fit(woord, 'AlfaSlabOne-Regular.ttf', 96, PW - 150)
        WTOT = tl(woord, WF)
    def paneel(t, seg, ts):
        z = 1.0 + 0.14 * (t / DUR); w = PHOTO.width / z; h = PHOTO.height / z
        x0 = (PHOTO.width - w) * (0.5 + 0.35 * math.sin(t / DUR * math.pi - math.pi / 2)); y0 = (PHOTO.height - h) * 0.75
        im = PHOTO.resize((PW, PH), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h)).convert('RGBA')
        g = ImageDraw.Draw(im)
        snow(g, t, 36)
        if woord and seg >= wv:
            tw = t - starts[wv]
            bh = WF.size + 46; by = PH - bh - 34; u = ease(tw / 0.3)
            bw = (WTOT + 90) * u
            g.rounded_rectangle([PW / 2 - bw / 2 + 6, by + 6, PW / 2 + bw / 2 + 6, by + bh + 6], 16, fill=(40, 25, 15, 110))
            g.rounded_rectangle([PW / 2 - bw / 2, by, PW / 2 + bw / 2, by + bh], 16, fill=RED + (255,), outline=CREAM + (255,), width=4)
            x = PW / 2 - WTOT / 2
            for i, ch in enumerate(woord):                      # letters stempelen een voor een
                lu = (tw - 0.25 - i * 0.055) / 0.16
                if lu > 0:
                    dy = (1 - ease_pop(lu)) * 46
                    g.text((x, by + bh / 2 + dy), ch, font=WF, fill=CREAM + (255,), anchor='lm')
                x += tl(woord[:i + 1], WF) - tl(woord[:i], WF)
        return im
elif pan['type'] == 'hut':
    paneel = None
else:  # bergen: sneeuwverwachting, een berg per gebied; de sneeuw groeit als het gebied aan de beurt is
    items = pan['items']; NI = len(items); es = pan.get('eerste_scene', 1)
    mx = max(1, max(i['cm'] for i in items)); colw = (PW - 60) / NI
    BASEY = PH - 96; MAXH = min(175, BASEY - 255)
    best = max(range(NI), key=lambda k: items[k]['cm'])
    sky = Image.new('RGBA', (PW, PH)); sg = ImageDraw.Draw(sky)
    for yy in range(PH):
        f = yy / PH; sg.line([(0, yy), (PW, yy)], fill=(int(176 + 60 * f), int(205 + 35 * f), int(228 + 15 * f), 255))
    rr = random.Random(3)
    pts = [(0, BASEY - 120)] + [(x, BASEY - 120 - rr.uniform(0, 110)) for x in range(40, PW, 70)] + [(PW, BASEY - 130), (PW, PH), (0, PH)]
    sg.polygon(pts, fill=(150, 176, 200, 255))
    sg.rectangle([0, BASEY, PW, PH], fill=(247, 249, 252, 255))
    fn = F('AlegreyaSC-Bold.ttf', 30); fc = F('AlfaSlabOne-Regular.ttf', 44)
    for k, it in enumerate(items):
        cx = 30 + colw * (k + 0.5)
        sg.polygon([(cx - colw * 0.48, BASEY), (cx - 8, BASEY - 150), (cx + 14, BASEY - 132), (cx + colw * 0.48, BASEY)], fill=(96, 112, 128, 255))
        sg.polygon([(cx - 8, BASEY - 150), (cx + 14, BASEY - 132), (cx + colw * 0.48, BASEY), (cx + 6, BASEY)], fill=(74, 88, 104, 255))
        f = fit(it['naam'].upper(), 'AlegreyaSC-Bold.ttf', 30, colw - 8, 16)
        sg.text((cx, BASEY + 48), it['naam'], font=f, fill=GREEN + (255,), anchor='mm')
    def paneel(t, seg, ts):
        im = sky.copy(); g = ImageDraw.Draw(im)
        for k, it in enumerate(items):
            cx = 30 + colw * (k + 0.5); sc = es + k
            if seg < sc: continue
            tk = t - starts[sc]; u = ease(tk / 1.3)
            h = 14 + MAXH * it['cm'] / mx * u if it['cm'] > 0 else 0
            top = BASEY - 150 + 12 - h
            if it['cm'] > 0:
                hw = colw * 0.2
                g.rounded_rectangle([cx - hw, top, cx + hw, BASEY - 120], 18, fill=(255, 255, 255, 255), outline=(170, 190, 210, 255), width=3)
                g.polygon([(cx - 52, BASEY - 86), (cx - 30, BASEY - 100), (cx - 8, BASEY - 152), (cx + 14, BASEY - 134), (cx + 40, BASEY - 96),
                           (cx + 62, BASEY - 72), (cx + 30, BASEY - 84), (cx + 12, BASEY - 70), (cx - 10, BASEY - 90), (cx - 30, BASEY - 74)], fill=(255, 255, 255, 255))
                g.rectangle([cx - hw + 3, BASEY - 140, cx + hw - 3, BASEY - 110], fill=(255, 255, 255, 255))
                if seg == sc and tk < 2.2: snow(g, t, 18, int(cx - colw * 0.4), int(cx + colw * 0.4), 0, int(max(40, top)))
            val = int(round(it['cm'] * u))
            win = (k == best and seg >= es + NI and it['cm'] > 0)
            pop = 1 + (0.12 * abs(math.sin((t - starts[es + NI]) * 5)) if win else 0)
            f = F('AlfaSlabOne-Regular.ttf', int(44 * pop))
            g.text((cx, top - 34), f'{val} cm', font=f, fill=(RED if (win or seg == sc) else BROWN) + (255,), anchor='mm', stroke_width=5, stroke_fill=(255, 255, 255, 255))
            if win:
                sr = 30 + 4 * math.sin(t * 5); sy = top - 92
                g.polygon([(cx + math.sin(j * math.pi / 5) * (sr if j % 2 == 0 else sr * 0.45), sy - math.cos(j * math.pi / 5) * (sr if j % 2 == 0 else sr * 0.45)) for j in range(10)],
                          fill=(240, 180, 40, 255), outline=(120, 70, 10, 255), width=3)
        snow(g, t, 14)
        return im

# ---------- kaart rechtsonder
def kaart(c):
    cw, ch = 400, 370
    im = Image.new('RGBA', (cw + 8, ch + 8), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([8, 8, cw + 7, ch + 7], 26, fill=(58, 42, 28, 70))
    g.rounded_rectangle([0, 0, cw - 1, ch - 1], 26, fill=PAPER, outline=GREEN, width=6)
    g.rounded_rectangle([12, 12, cw - 13, ch - 13], 20, outline=RED, width=2)
    g.text((cw / 2, 34), c.get('kop', ''), font=fit(c.get('kop', ''), 'AlegreyaSC-Bold.ttf', 32, cw - 60), fill=GREEN, anchor='mt')
    g.line([(60, 82), (cw - 60, 82)], fill=(180, 160, 130), width=2)
    onder = c.get('onder', ''); fo = F('Alegreya.ttf', 34)
    ol = wrap(g, onder, fo, cw - 60) if onder else []
    oh = len(ol) * 40
    groot = c.get('groot', ''); size = 76
    while True:
        fg = F('AlfaSlabOne-Regular.ttf', size); gl = wrap(g, groot, fg, cw - 56)
        if (len(gl) * size * 1.12 <= ch - 120 - oh and all(tl(l, fg) <= cw - 56 for l in gl)) or size <= 26: break
        size -= 2
    gh = len(gl) * size * 1.12
    yy = 96 + (ch - 116 - oh - gh) / 2
    for l in gl: g.text((cw / 2, yy), l, font=fg, fill=RED, anchor='mt'); yy += size * 1.12
    yy = ch - 26 - oh
    for l in ol: g.text((cw / 2, yy), l, font=fo, fill=BROWN, anchor='mt'); yy += 40
    return im
kaarten = [kaart(s['kaart']) if s.get('kaart') else None for s in scenes]

# ---------- Onkel Wiener: zie onkel.py (mond op klank, hoofd, veer, knipperen)
from onkel import Onkel
SC = 0.97
TABLE_Y = 1686
WX, WY = -10, TABLE_Y - int(470 * SC)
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
    g.text((W / 2, top + 94), '@de.ski.schnitzel' + (' · Bron: ' + cfg['bron'] if cfg.get('bron') else ''), font=F('AlegreyaSC-Bold.ttf', 30), fill=CREAM, anchor='mm')
    return L
TABLE = table_layer()
# ---------- tekstballon
def bubble(txt):
    hut = pan['type'] == 'hut'
    f = F('Alegreya.ttf', 42 if hut else 46); bw = 940 if hut else 640; tx = 150 if hut else 0   # tx: staartje verder naar rechts
    lines = wrap(ImageDraw.Draw(Image.new('L', (1, 1))), txt, f, bw - 70)
    LH = 51 if hut else 56
    bh = 50 + len(lines) * LH
    im = Image.new('RGBA', (bw + 10, bh + 70), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([6, 6, bw + 6, bh + 6], 34, fill=(58, 42, 28, 60))
    g.polygon([(tx + 60, bh - 10), (tx + 130, bh - 10), (tx + 20, bh + 64)], fill=BROWN)
    g.rounded_rectangle([0, 0, bw, bh], 34, fill=(255, 252, 244, 255), outline=BROWN, width=5)
    g.polygon([(tx + 66, bh - 8), (tx + 124, bh - 8), (tx + 30, bh + 52)], fill=(255, 252, 244, 255))
    g.line([(tx + 66, bh - 2), (tx + 30, bh + 52), (tx + 124, bh - 2)], fill=BROWN, width=5)
    yy = 25
    for l in lines: g.text((35, yy), l, font=f, fill=BROWN); yy += LH
    return im

# ---------- Nederlandse ondertiteling (donkere balk onderin, links van de kaart, onderkant op SUB_Y)
def ondertitel(txt):
    f = F('Alegreya.ttf', 37); g0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    lines = wrap(g0, txt, f, 880 if pan['type'] == 'hut' else 500)
    bw = int(max(g0.textlength(l, font=f) for l in lines)) + 44; bh = len(lines) * 44 + 24
    im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle([0, 0, bw - 1, bh - 1], 16, fill=(40, 28, 18, 228))
    for j, l in enumerate(lines): g.text((bw / 2, 12 + j * 44), l, font=f, fill=(255, 248, 230, 255), anchor='mt')
    return im
subs = [ondertitel(s['nl']) if s.get('nl') else None for s in scenes]
SUB_Y = 1666
bubbles = [bubble(s['tekst']) for s in scenes]
BX = 300
HUT = pan['type'] == 'hut'
if HUT:
    from onkel import OnkelLichaam
    ONKEL = OnkelLichaam(PARTS, FPS, starts, talk, [s['tekst'] for s in scenes], hoogte=pan.get('hoogte', 1010),
                         env=[[v / peak for v in e] for e in env] if stem else None, woorden=cfg.get('woorden'))
else:
    ONKEL = Onkel(PARTS, FPS, starts, talk, [s['tekst'] for s in scenes],
                  env=[[v / peak for v in e] for e in env] if stem else None, woorden=cfg.get('woorden'), sc=SC)

# ---------- stand "hut": schilderij over het hele scherm, sneeuwstorm, Onkel Wiener van top tot teen
if HUT:
    bg0 = Image.open(pan['beeld']).convert('RGB')
    z0 = H / bg0.height * 1.1
    bg0 = bg0.resize((int(bg0.width * z0), int(bg0.height * z0)), Image.LANCZOS)
    bg0 = Image.blend(bg0, Image.new('RGB', bg0.size, (205, 220, 235)), 0.16)          # kouder, stormachtiger
    BGX = max(0, bg0.width - W - int(pan.get('rechts', 40))); BGY = int((bg0.height - H) * 0.55)
    kop_l = Image.new('RGBA', (W, 330), (0, 0, 0, 0)); g = ImageDraw.Draw(kop_l)
    g.text((W / 2, 70), 'De Ski-Schnitzel', font=F('GrenzeGotisch.ttf', 66), fill=GREEN, anchor='mm', stroke_width=3, stroke_fill=(250, 244, 230))
    g.text((W / 2, 128), cfg['kicker'], font=fit(cfg['kicker'], 'AlegreyaSC-Bold.ttf', 34, 960), fill=GREEN, anchor='mm', stroke_width=3, stroke_fill=(250, 244, 230))
    g.text((W / 2, 220), cfg['titel'], font=fit(cfg['titel'], 'AlfaSlabOne-Regular.ttf', 80, 960), fill=RED, anchor='mm', stroke_width=5, stroke_fill=(250, 244, 230))
    rand_l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(rand_l)
    g.rectangle([18, 18, W - 19, H - 19], outline=GREEN, width=6); g.rectangle([34, 34, W - 35, H - 35], outline=GREEN, width=2)
    st_ = '@de.ski.schnitzel' + (' · Bron: ' + cfg['bron'] if cfg.get('bron') else ''); fb = fit(st_, 'AlegreyaSC-Bold.ttf', 30, 640)
    g.rounded_rectangle([W / 2 - 360, H - 130, W / 2 + 360, H - 62], 16, fill=(47, 82, 51, 240), outline=CREAM + (255,), width=3)
    g.text((W / 2, H - 96), st_, font=fb, fill=CREAM, anchor='mm')
    srng = random.Random(3)
    STORM = [[(srng.uniform(-400, W), srng.uniform(0, H), srng.uniform(1.5, 3), srng.uniform(90, 160)) for _ in range(260)],
             [(srng.uniform(-400, W), srng.uniform(0, H), srng.uniform(3, 6), srng.uniform(200, 320)) for _ in range(140)],
             [(srng.uniform(-400, W), srng.uniform(0, H), srng.uniform(9, 16), srng.uniform(500, 750)) for _ in range(16)]]
    def storm(base_, t, laag, wind, blur=0):
        L = Image.new('RGBA', (W, H), (255, 255, 255, 0)); g = ImageDraw.Draw(L)       # wit-transparant: geen grijze randen na blur
        for (fx, fy, r, sp) in STORM[laag]:
            yy = (fy + t * sp) % (H + 40) - 20
            xx = (fx + t * sp * 0.9 * wind + math.sin(t * 2.5 + fy) * 14) % (W + 400) - 200
            if laag == 1 and wind > 1.25: g.line([(xx - r * 4, yy - r * 1.6), (xx, yy)], fill=(255, 255, 255, 140), width=max(1, int(r * 0.7)))
            g.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 235 if laag < 2 else 200))
        if blur: L = L.filter(ImageFilter.GaussianBlur(blur))
        base_.alpha_composite(L)
    schaduw = Image.new('RGBA', (560, 90), (0, 0, 0, 0)); ImageDraw.Draw(schaduw).ellipse([0, 0, 559, 89], fill=(60, 70, 90, 110))
    schaduw = schaduw.filter(ImageFilter.GaussianBlur(14))
    VOET_X, GROND = pan.get('voet_x', 330), H - 285
    KOP_Y = GROND - ONKEL.body.height * ONKEL.bsc                        # bovenkant hoed
    HBX = 60
    # sneeuwbank vooraan: Onkel Wiener staat met zijn schoenen in de sneeuw
    bank = Image.new('RGBA', (W, H - GROND + 90), (255, 255, 255, 0)); g = ImageDraw.Draw(bank)
    rr_ = random.Random(9)
    pts = [(0, 40)] + [(x, 26 + 16 * math.sin(x / 140) + rr_.uniform(-4, 4)) for x in range(0, W + 40, 40)] + [(W, bank.height), (0, bank.height)]
    g.polygon(pts, fill=(250, 252, 255, 255))
    bank = bank.filter(ImageFilter.GaussianBlur(6))
    sh = Image.new('RGBA', bank.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 60, W, bank.height], fill=(200, 215, 232, 120))
    bank.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)))
    kaarten = [k.resize((int(k.width * 0.8), int(k.height * 0.8)), Image.LANCZOS) if k is not None else None for k in kaarten]
    def hut_frame(t, seg, ts):
        wind = 1 + 0.35 * math.sin(t * 0.9) + 0.25 * math.sin(t * 2.3 + 0.5)
        z = 1 + 0.035 * t / DUR; cw, ch = int(W / z), int(H / z)
        cx = BGX + (W - cw) // 2 + int(3 * math.sin(t * 7) * max(0, wind - 1.2)); cy = BGY + (H - ch) // 2
        fr = bg0.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.BILINEAR).convert('RGBA')
        fr.alpha_composite(Image.new('RGBA', (W, H), (235, 242, 250, int(40 + 30 * max(0, wind - 1)))))
        storm(fr, t, 0, wind, blur=1)
        fr.alpha_composite(kop_l, (0, 30))
        cur = max((k for k in range(seg + 1) if kaarten[k] is not None), default=None)
        if cur is not None:
            tc = t - starts[cur]; u = ease(tc / 0.45); kc = kaarten[cur]
            ky = int(GROND - 250 - kc.height)
            prev = max((k for k in range(cur) if kaarten[k] is not None), default=None)
            if prev is not None and tc < 0.25:
                pb = kaarten[prev].copy(); pb.putalpha(pb.getchannel('A').point(lambda v, a=1 - tc / 0.25: int(v * a)))
                fr.alpha_composite(pb, (W - 50 - pb.width, int(GROND - 250 - pb.height)))
            fr.alpha_composite(kc, (int(W - 50 - kc.width + (1 - u) * 520), ky))
        fig, vx, dy = ONKEL.teken(t, seg, ts, lach_in_rust=seg in (0, NS - 1), wind=wind)
        fr.alpha_composite(schaduw, (VOET_X - 280, GROND - 45))
        fr.alpha_composite(fig, (int(VOET_X - vx), int(GROND - fig.height + dy)))
        fr.alpha_composite(bank, (0, GROND - 70))
        storm(fr, t, 1, wind)
        def put(b, alpha, dd):
            if alpha <= 0.01: return
            L = b
            if alpha < 0.999: L = b.copy(); L.putalpha(b.getchannel('A').point(lambda v, a=alpha: int(v * a)))
            fr.alpha_composite(L, (HBX, int(max(300, KOP_Y - 6 - b.height) + dd)))
        fin = max(0.0, min(1.0, (ts - 0.1) / 0.25)); e3 = 1 - (1 - fin) ** 3
        if seg > 0 and ts < 0.12: put(bubbles[seg - 1], 1 - ts / 0.12, -6 * (ts / 0.12))
        put(bubbles[seg], e3, 18 * (1 - e3))
        if subs[seg] is not None and ts > 0.08:
            sb = subs[seg]; fr.alpha_composite(sb, (int((W - sb.width) / 2), H - 150 - sb.height))
        storm(fr, t, 2, wind, blur=3)
        fr.alpha_composite(rand_l)
        return fr

# ---------- audio + render
music = cfg['muziek']
cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-stream_loop', '-1', '-i', music]
if stem:
    for p in stem: cmd += ['-i', p]
    filt = f'[1:a]volume=0.16,afade=t=in:d=0.3,afade=t=out:st={DUR - 1.5:.2f}:d=1.5[m];'
    labels = ['[m]']
    for k, st in enumerate(starts):
        filt += f'[{k + 2}:a]adelay={int(st * 1000 + 120)}:all=1[v{k}];'; labels.append(f'[v{k}]')
    filt += f'{"".join(labels)}amix=inputs={len(stem) + 1}:duration=first:normalize=0[a]'
    cmd += ['-filter_complex', filt, '-map', '0:v', '-map', '[a]']
else:
    cmd += ['-af', f'afade=t=in:d=0.3,afade=t=out:st={DUR - 1.5:.2f}:d=1.5', '-map', '0:v', '-map', '1:a']
cmd += ['-t', f'{DUR:.2f}', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '20', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', OUT]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

N = int(DUR * FPS)
random.seed(11)
STILLS = os.environ.get('OW_STILLS')
for i in range(N):
    t = i / FPS
    seg = max(k for k in range(NS) if starts[k] <= t + 1e-6)
    ts = t - starts[seg]
    if HUT:
        fr = hut_frame(t, seg, ts)
        if STILLS and any(abs(t - (starts[k] + segd[k] * 0.8)) < 0.5 / FPS for k in range(NS)):
            fr.convert('RGB').save(os.path.join(STILLS, f'{os.path.basename(OUT)[:-4]}-s{seg}.jpg'), quality=85)
        proc.stdin.write(fr.convert('RGB').tobytes()); continue
    fr = base.copy().convert('RGBA')
    p = paneel(t, seg, ts)
    fr.paste(p, (PX, PY), PMASK)
    g = ImageDraw.Draw(fr)
    g.rounded_rectangle([PX, PY, PX + PW - 1, PY + PH - 1], 22, outline=GREEN, width=6)
    g.rounded_rectangle([PX + 11, PY + 11, PX + PW - 12, PY + PH - 12], 14, outline=CREAM, width=2)
    # kaart: schuift in zodra hij verandert, blijft staan tot de volgende
    cur = max((k for k in range(seg + 1) if kaarten[k] is not None), default=None)
    if cur is not None:
        tc = t - starts[cur]; u = ease(tc / 0.45)
        prev = max((k for k in range(cur) if kaarten[k] is not None), default=None)
        if prev is not None and tc < 0.25:
            pb = kaarten[prev].copy(); pb.putalpha(pb.getchannel('A').point(lambda v, a=1 - tc / 0.25: int(v * a)))
            fr.alpha_composite(pb, (W - 46 - pb.width, TABLE_Y - pb.height - 20))
        kc = kaarten[cur]
        fr.alpha_composite(kc, (int(W - 46 - kc.width + (1 - u) * 560), TABLE_Y - kc.height - 20))
    # Onkel Wiener
    kijk = 2.6 * math.sin(tc / 0.8 * math.pi) if (cur is not None and tc < 0.8) else 0.0
    fig, odx, ody = ONKEL.teken(t, seg, ts, lach_in_rust=seg in (0, NS - 1), kijk=kijk)
    fr.alpha_composite(fig, (int(WX + odx), int(WY + ody)))
    fr.alpha_composite(TABLE)
    if subs[seg] is not None and ts > 0.08:
        sb = subs[seg]; fr.alpha_composite(sb, (int(50 + (556 - sb.width) / 2), SUB_Y - sb.height))
    def put_bubble(bimg, alpha, dy):
        if alpha <= 0.01: return
        L = bimg
        if alpha < 0.999:
            L = bimg.copy(); L.putalpha(bimg.getchannel('A').point(lambda v, a=alpha: int(v * a)))
        fr.alpha_composite(L, (BX, int(1205 - bimg.height + dy)))
    fin = max(0.0, min(1.0, (ts - 0.1) / 0.25)); e3 = 1 - (1 - fin) ** 3
    if seg > 0 and ts < 0.12: put_bubble(bubbles[seg - 1], 1 - ts / 0.12, -6 * (ts / 0.12))
    put_bubble(bubbles[seg], e3, 18 * (1 - e3))
    if STILLS and any(abs(t - (starts[k] + segd[k] * 0.8)) < 0.5 / FPS for k in range(NS)):
        fr.convert('RGB').save(os.path.join(STILLS, f'{os.path.basename(OUT)[:-4]}-s{seg}.jpg'), quality=85)
    proc.stdin.write(fr.convert('RGB').tobytes())
proc.stdin.close(); proc.wait()
print('klaar', OUT, round(DUR, 1), 's')
