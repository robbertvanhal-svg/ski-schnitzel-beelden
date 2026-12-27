"""Zet de echte valpartijen en de reacties van Onkel achter elkaar, met muziek, klappen en Onkel die in de hoek meekijkt.

  python monteer.py opname.mp4 uit.mp4   (opname = schermopname van de short, 588 x 1280)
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
MUZIEK = os.path.join(M, '..', '..', 'muziek', 'apres-ski-jawoi.mp3')
HOEK = (W - 320, H - 500, 175)                                     # Onkel die meekijkt: midden en straal
ANDERS = {1: (215, H - 440), 4: (215, H - 440), 6: (215, 530)}                        # bij deze vallen gebeurt het rechtsonder: dan zit hij links


def lees(p, extra=()):
    r = subprocess.run(['ffmpeg', '-v', 'error', *extra, '-i', p, '-an', '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)


def geluid(p, **k):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(HZ), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32)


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
        for q in F:
            P.stdin.write(q.tobytes())
        n += len(F)

    reactie(0)
    naam = Image.new('RGBA', (W, 90), (0, 0, 0, 0))
    ImageDraw.Draw(naam).text((40, 45), BRON, font=ImageFont.truetype(os.path.join(Tk.FONTS, 'AlegreyaSC-Bold.ttf') if os.path.exists(os.path.join(Tk.FONTS, 'AlegreyaSC-Bold.ttf')) else os.path.join(Tk.FONTS, 'Alegreya.ttf'), 38), fill=(255, 250, 238, 255), anchor='lm', stroke_width=3, stroke_fill=(40, 28, 22, 255))
    naam = np.array(naam).astype(np.float32)
    for k, (delen, boven, kl) in enumerate(STUK, 1):
        if bron == '-':
            V = np.repeat(kaart(k)[None], int(sum(e - a for a, e in delen) * FPS), 0)
        else:
            vf = f'fps={FPS},crop={SNEDE[0]}:{SNEDE[1]}:{SNEDE[2]}:{boven},scale={W}:{H}:flags=lanczos,unsharp=7:7:.7'
            V = np.concatenate([np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{e - a:.3f}', '-i', bron, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(-1, H, W, 3) for a, e in delen])
        klap.append([n / FPS, 'zoef', .35, .3])
        klap += [[n / FPS + t, 'plof', 1.] for t in kl]
        x, y = ANDERS.get(k, HOEK[:2])
        beeldje = 84 if k == 5 else beeldje                        # val uit de lift: verbaasd kijken, niet lachen
        for q in V:
            q = q.copy()
            v = q[y - r - 8:y + r + 8, x - r - 8:x + r + 8]
            o = klein[beeldje % len(klein)]
            o = o[:, ::-1] if x < W / 2 else o                         # hij kijkt altijd naar het midden van het beeld
            beeldje += 1
            v[:] = (v * (1 - rand) + np.array((250, 240, 214)) * (rand - rand * in_) + o * in_ * rand).clip(0, 255).astype(np.uint8)
            q[225:315] = (q[225:315] * (1 - naam[..., 3:] / 255) + naam[..., :3] * naam[..., 3:] / 255).astype(np.uint8)
            P.stdin.write(q.tobytes())
        n += len(V)
        reactie(k)
    reactie(8)
    P.stdin.close()
    P.wait()
    N = int(n / FPS * HZ)
    mu = geluid(MUZIEK)[:N]
    t = np.arange(len(mu)) / HZ
    vol = np.full(len(mu), .30)
    for a, b in zacht:                                             # muziek zachter als hij praat
        vol = np.minimum(vol, .30 - .19 * np.clip(np.minimum((t - a + .15) / .25, (b - t + .1) / .25), 0, 1))
    tot = np.zeros(N, np.float32)
    tot[:len(mu)] = mu / (np.sqrt((mu ** 2).mean()) * 5) * vol / .30 * .55
    for t0, s in stem:
        i = int(t0 * HZ)
        s = s[:N - i]
        tot[i:i + len(s)] += s / (np.sqrt((s[abs(s) > .02] ** 2).mean()) + 1e-6) * .17
    ks = Kg.spoor(klap, n / FPS)[:N]
    tot[:len(ks)] += ks * .5
    tot *= np.clip((n / FPS - np.arange(N) / HZ) / 1.2, 0, 1)
    with wave.open(uit + '.wav', 'wb') as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(HZ)
        f.writeframes((np.tanh(tot) * 32767 * .95).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', uit + '.stil.mp4', '-i', uit + '.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', uit], check=True)
    os.remove(uit + '.stil.mp4'), os.remove(uit + '.wav')
    print('klaar', round(n / FPS, 1), 's')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
