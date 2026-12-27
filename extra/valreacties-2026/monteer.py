"""Zet de echte valpartijen en de reacties van Onkel achter elkaar, met muziek, klappen en Onkel die in de hoek meekijkt.

  python monteer.py opname.mp4 uit.mp4 [muziek.mp3]   (opname = schermopname van de short, 588 x 1280)
  python monteer.py - proef.mp4          (zonder opname: een bordje op de plek van elke val)

Het geluid van de short wordt niet gebruikt."""
import os
import subprocess
import sys
import wave

import cv2
import numpy as np

M = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [M, os.path.join(M, '..', '..', 'animatie-studio')]
import klapgeluid as Kg
import teken as Tk
from PIL import Image, ImageDraw, ImageFont

FPS, W, H, HZ = 24, 1080, 1920, 48000
# per val: stukken uit de opname (van, tot in seconden), bovenkant van de uitsnede (beeldpunten in de opname), klappen (seconden na het begin van de val)
STUK = [([(22.72, 24.), (.96, 1.44)], 175, [.80]), ([(2.80, 5.5)], 190, [1.63]), ([(7.13, 9.18)], 155, []), ([(9.27, 12.13)], 195, [1.65]),
        ([(12.18, 13.44)], 155, []), ([(13.50, 16.88)], 268, [2.85]), ([(18., 22.60)], 255, [2.6, 3.55])]
SNEDE = (420, 746, 95)                                             # breedte, hoogte, links: hierbinnen staan geen knoppen van de app
BRON = 'beelden: @KANAL1ZE (YouTube)'
MUZIEK = os.path.join(M, '..', '..', 'muziek', 'plat-op-zn-snoet.mp3')      # moet langer zijn dan de film; de film eindigt samen met het lied
HOEK = (W - 320, H - 500, 175)                                     # Onkel die meekijkt: midden en straal
ANDERS = {1: (215, H - 440), 4: (215, H - 440), 6: (215, 530)}                        # bij deze vallen gebeurt het rechtsonder: dan zit hij links


HERHAAL = {1: (23.15, 23.95, .4, .55, .40, 1.3), 2: (4.0, 4.9, .5, .50, .43, 1.6), 4: (10.2, 11.5, .5, .55, .50, 1.25),
           6: (15.95, 16.86, .5, .60, .68, 1.2), 7: (19.3, 20.5, .5, .35, .60, 1.5)}   # slow motion: van, tot, snelheid, midden x en y, zoom. Niet bij de val uit de lift
LOKKER = (10.1, 11.4, 'Wie valt het mooist?')                    # eerste seconde van de film
LACH = (1, 4, 6, 7)


def lees(p, extra=()):
    r = subprocess.run(['ffmpeg', '-v', 'error', *extra, '-i', p, '-an', '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)


def stuk(bron, a, e, boven, fps=FPS):
    vf = f'fps={fps},crop={SNEDE[0]}:{SNEDE[1]}:{SNEDE[2]}:{boven},scale={W}:{H}:flags=lanczos,unsharp=7:7:.7'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{e - a:.3f}', '-i', bron, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)


def camera(q, zoom=1., mx=.5, my=.5, dx=0., dy=0.):
    """Inzoomen op (mx, my) en verschuiven, zonder dat er een rand in beeld komt."""
    zoom = max(zoom, 1 + 2 * max(abs(dx) / W, abs(dy) / H))
    b, h = W / zoom, H / zoom
    x0 = np.clip(mx * W - b / 2 + dx, 0, W - b)
    y0 = np.clip(my * H - h / 2 + dy, 0, H - h)
    return cv2.warpAffine(q, np.float32([[zoom, 0, -x0 * zoom], [0, zoom, -y0 * zoom]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def tekst(t, grootte, font=None, kleur=(255, 250, 238), rand=(120, 26, 22)):
    f = ImageFont.truetype(font or os.path.join(Tk.FONTS, Tk.GOTISCH), grootte)
    b = int(f.getlength(t)) + 30
    im = Image.new('RGBA', (b, int(grootte * 1.6)), (*rand, 0))
    ImageDraw.Draw(im).text((b / 2, grootte * .8), t, font=f, fill=(*kleur, 255), anchor='mm', stroke_width=max(3, grootte // 12), stroke_fill=(*rand, 255))
    return np.array(im).astype(np.float32)


def plak(q, im, x, y):
    h, b = im.shape[:2]
    v, a = q[y:y + h, x:x + b], im[..., 3:] / 255
    v[:] = v * (1 - a) + im[..., :3] * a


def geluid(p, **k):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(HZ), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32)


def lied(p, n):
    """De laatste n monsters van het lied, gelijkmatig van sterkte: gewoon, en met de zang gedempt (die zit in het midden)."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(HZ), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).reshape(-1, 2)
    assert len(x) >= n, f'{p} is korter dan de film: dan valt de muziek weg'
    x = x[-n:]
    midden, zij = x.mean(1), (x[:, 0] - x[:, 1]) / 2
    F, f = np.fft.rfft(midden), np.fft.rfftfreq(n, 1 / HZ)
    laag = np.fft.irfft(F * (1 / (1 + (f / 190) ** 8) + .7 / (1 + (6500 / np.maximum(f, 1)) ** 8)), n)
    uit = []
    for y in (midden, laag + 1.6 * zij):
        k = HZ // 10
        e = np.sqrt(np.convolve([(y[i:i + k] ** 2).mean() for i in range(0, n, k)], np.ones(30) / 30, 'same') + 1e-7)
        y = y * np.interp(np.arange(n), np.arange(len(e)) * k + k / 2, e) ** -.6
        uit.append((y / np.sqrt((y ** 2).mean())).astype(np.float32))
    return uit


def klank(uit, N, stem, zacht, klap, muziek):
    """Muziek, stem en klappen samen in een wav van N monsters."""
    t = np.arange(N) / HZ
    vol, zang = lied(muziek, N)
    praat = np.zeros(N, np.float32)
    for a, b in zacht:                                             # als hij praat: zachter en bijna zonder zang, maar altijd goed hoorbaar
        praat = np.maximum(praat, np.clip(np.minimum((t - a + .15) / .25, (b - t + .1) / .25), 0, 1))
    tot = (vol * .095 * (1 - praat) + zang * .055 * praat).astype(np.float32)
    for t0, s in stem:
        i = int(t0 * HZ)
        s = s[:N - i]
        tot[i:i + len(s)] += s / (np.sqrt((s[abs(s) > .02] ** 2).mean()) + 1e-6) * .17
    ks = Kg.spoor(klap, N / HZ)[:N]
    tot[:len(ks)] += ks * .5
    tot *= np.clip((N / HZ - t) / .8, 0, 1)
    with wave.open(uit, 'wb') as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(HZ)
        f.writeframes((np.tanh(tot * 1.25) * 32767 * .95).astype('<i2').tobytes())


def kaart(n):
    im = Image.new('RGB', (W, H), (228, 236, 242))
    d = ImageDraw.Draw(im)
    f = lambda g: ImageFont.truetype(os.path.join(Tk.FONTS, Tk.GOTISCH), g)
    d.text((W / 2, H * .42), f'Val {n}', font=f(190), fill=(150, 32, 26), anchor='mm')
    d.text((W / 2, H * .53), 'hier komen de echte beelden', font=f(64), fill=(52, 34, 24), anchor='mm')
    return np.array(im)


def main(bron, uit):
    kijk = lees(f'{M}/uit/kijk.mp4')
    r = HOEK[2]
    yy, xx = np.mgrid[-r - 8:r + 8, -r - 8:r + 8]
    af = np.hypot(xx, yy)
    in_, rand = np.clip(r - af, 0, 1)[..., None], np.clip(r + 7 - af, 0, 1)[..., None]
    klein = [cv2.resize(q[H // 2 - 620:H // 2 + 460], (2 * r + 16, 2 * r + 16), interpolation=cv2.INTER_AREA) for q in kijk]
    P = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', uit + '.stil.mp4'], stdin=subprocess.PIPE)
    n, stem, klap, zacht, beeldje = 0, [], [], [], 0

    def reactie(k):
        nonlocal n
        F = lees(f'{M}/uit/r{k}.mp4')
        stem.append((n / FPS, geluid(f'{M}/uit/r{k}.mp4')))
        zacht.append((n / FPS, (n + len(F)) / FPS))
        for i, q in enumerate(F):
            t = i / FPS
            z = 1.03 + .05 * i / len(F) + .10 * max(0, 1 - t / .22) ** 2      # komt met een duwtje in beeld en schuift dan langzaam dichterbij
            schud = 9 * np.sin(2 * np.pi * 5 * t) * max(0, 1 - t / 1.3) if k in LACH else 0
            P.stdin.write(camera(q, z, .5, .42, 0, schud).tobytes())
        n += len(F)

    naam = tekst(BRON, 42, os.path.join(Tk.FONTS, 'Alegreya.ttf'), rand=(40, 28, 22))
    nog = tekst('Nog een keer!', 92)
    if bron != '-':
        L = stuk(bron, LOKKER[0], LOKKER[1], STUK[3][1])
        lok = tekst(LOKKER[2], 96)
        klap.append([0, 'zoef', .4, .4])
        for i, q in enumerate(L):
            q = camera(q, 1.08 + .1 * i / len(L), .55, .5)
            plak(q, lok, (W - lok.shape[1]) // 2, 380)
            plak(q, naam, 30, 240)
            P.stdin.write(q.tobytes())
        n += len(L)
    reactie(0)
    for k, (delen, boven, kl) in enumerate(STUK, 1):
        if bron == '-':
            V = np.repeat(kaart(k)[None], int(sum(e - a for a, e in delen) * FPS), 0)
        else:
            V = np.concatenate([stuk(bron, a, e, boven) for a, e in delen])
        klap.append([n / FPS, 'zoef', .35, .3])
        klap += [[n / FPS + t, 'plof', 1.] for t in kl]
        x, y = ANDERS.get(k, HOEK[:2])
        beeldje = 84 if k == 5 else beeldje                        # val uit de lift: verbaasd kijken, niet lachen
        teller = tekst(f'Val {k} van 7', 62)

        def beeld(q):
            nonlocal beeldje
            v = q[y - r - 8:y + r + 8, x - r - 8:x + r + 8]
            o = klein[beeldje % len(klein)]
            o = o[:, ::-1] if x < W / 2 else o                         # hij kijkt altijd naar het midden van het beeld
            beeldje += 1
            v[:] = (v * (1 - rand) + np.array((250, 240, 214)) * (rand - rand * in_) + o * in_ * rand).clip(0, 255).astype(np.uint8)
            plak(q, naam, 30, 240)
            plak(q, teller, W - teller.shape[1] - 40, 215)
            P.stdin.write(q.tobytes())

        for i, q in enumerate(V):
            t = i / FPS
            s = sum(26 * np.exp(-(t - c) * 9) * np.sin(2 * np.pi * 11 * (t - c)) for c in kl if t >= c)
            beeld(camera(q, 1.02, .5, .5, s * .5, s))
        n += len(V)
        if bron != '-' and k in HERHAAL:
            a, e, tempo, mx, my, zoom = HERHAAL[k]
            S = stuk(bron, a, e, boven, 60)
            m = int((e - a) / tempo * FPS)
            klap.append([n / FPS, 'zoef', .3, .5])
            for i in range(m):
                p = min(i / FPS * tempo * 60, len(S) - 1.001)
                q = camera(S[int(p)], 1 + (zoom - 1) * min(1, i / (m * .6)), mx, my)
                plak(q, nog, W - nog.shape[1] - 40 if y < H / 2 else (W - nog.shape[1]) // 2, 330)
                beeld(q)
            n += m
        reactie(k)
    reactie(8)
    P.stdin.close()
    P.wait()
    N = int(n / FPS * HZ)
    klank(uit + '.wav', N, stem, zacht, klap, MUZIEK)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', uit + '.stil.mp4', '-i', uit + '.wav', '-c:v', 'copy', '-af', 'volume=3.6dB,alimiter=limit=.84:level=false', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', uit], check=True)
    os.remove(uit + '.stil.mp4'), os.remove(uit + '.wav')
    print('klaar', round(n / FPS, 1), 's')


if __name__ == '__main__':
    MUZIEK = sys.argv[3] if len(sys.argv) > 3 else MUZIEK
    main(sys.argv[1], sys.argv[2])
