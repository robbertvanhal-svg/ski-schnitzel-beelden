"""Zet de valpartijen (boven), Onkel die meekijkt (onder) en zijn reacties achter elkaar.

  python monteer.py opname.mp4 uit.mp4 [muziek.mp3]     (opname = schermopname van YouTube, 440 x 960, film in de breedte bovenaan)
  python monteer.py opname.mp4 proef.jpg beeld          (alleen een vel met de gekozen uitsneden)"""
import importlib.util
import os
import subprocess
import sys

import cv2
import numpy as np

M = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('basis', os.path.join(M, '..', 'valreacties-2026', 'monteer.py'))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)
FPS, W, H, HZ = G.FPS, G.W, G.H, G.HZ
BOVEN, STREEP = 1100, 14                                               # hoogte van de val, en van de streep eronder
BEELD = (440, 246, 70)                                                 # breedte, hoogte en bovenkant van de film in de opname
BRON = 'beelden: @bestskisnowboardfails4911 (YouTube)'
BORD_X, BORD_Y = 220, 216                                              # hier zet YouTube zijn ondertitels: daar komt ons bordje met het nummer
# per val: delen [(van, tot, snelheid)], camera [(tijd, midden x, midden y, hoogte)] in beeldpunten van de film, klappen (tijd in de opname), slow motion (van, tot, snelheid, midden x, midden y, hoogte) of niets
V = {1: ([(92.95, 95.75, 1)], [(0, 220, 123, 246)], [94.3], (93.85, 95.1, .5, 220, 100, 200)),
     2: ([(69.4, 71.95, 1)], [(0, 236, 123, 246)], [71.1], (69.85, 71.25, .5, 236, 97, 194)),
     3: ([(178.9, 181.5, 1)], [(178.9, 225, 123, 246), (180.0, 215, 123, 246), (180.5, 205, 123, 246), (181.0, 250, 123, 246), (181.5, 225, 123, 246)], [180.6], (180.2, 181.25, .45, 215, 130, 210)),
     4: ([(113.3, 116.9, 1)], [(0, 190, 123, 246)], [114.45], (113.95, 115.5, .55, 170, 115, 165)),
     5: ([(124.75, 127.6, 1)], [(0, 262, 123, 246)], [125.3, 126.95], (125.0, 126.0, .5, 262, 123, 246)),
     6: ([(194.3, 196.5, 1)], [(194.3, 300, 123, 246), (195.1, 292, 123, 246), (195.4, 230, 123, 246), (195.65, 190, 123, 246), (196.0, 135, 123, 246)], [195.65], (195.3, 196.0, .35, None, 123, 246)),
     7: ([(206.7, 209.7, 1), (209.7, 223.5, 6)], [(0, 222, 123, 246)], [208.2], None)}
LOKKER = (180.05, 181.3, 3, 'Kijk uit!')
VOLGORDE = (2, 1, 4, 7, 3, 6, 5)                                       # zo valt "de tafel kapot" bij de tafel en "waar is m'n ski" bij de man zonder ski's


def camera(q, k, t):
    P = V[k][1]
    c = [np.interp(t, [p[0] for p in P], [p[i] for p in P]) for i in (1, 2, 3)]
    return kader(q, *c)


def kader(q, cx, cy, h, dx=0., dy=0.):
    """Snijdt een stuk uit en geeft ook terug waar het bordje moet staan."""
    b = h * W / BOVEN
    x0, y0 = np.clip(cx - b / 2 + dx, 0, BEELD[0] - b), np.clip(cy - h / 2 + dy, 0, BEELD[1] - h)
    s = W / b
    p = cv2.warpAffine(q, np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (W, BOVEN), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    zacht = cv2.GaussianBlur(p, (0, 0), 3)
    p = cv2.addWeighted(p, 1.5, zacht, -.5, 0)
    bx, by = (BORD_X - x0) * s, (BORD_Y - y0) * s
    return p, (bx, by if by < BOVEN - 70 else BOVEN + 10 ** 6)


def stuk(bron, a, e, fps=FPS):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{e - a:.3f}', '-i', bron, '-an', '-vf', f'fps={fps},crop={BEELD[0]}:{BEELD[1]}:0:{BEELD[2]}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, BEELD[1], BEELD[0], 3)


def bordje(t, b=390, h=124):
    im = np.zeros((h, b, 4), np.float32)
    im[..., 3] = 255
    im[..., :3] = (52, 34, 24)
    im[5:-5, 5:-5, :3] = (31, 104, 62)
    im[10:-10, 10:-10, :3] = (248, 239, 214)
    s = G.tekst(t, 62, kleur=(150, 32, 26), rand=(248, 239, 214))
    G.plak(im[..., :3], s, (b - s.shape[1]) // 2, (h - s.shape[0]) // 2 + 6)
    return im


def main(bron, uit, muziek=None):
    alleen = muziek == 'beeld'
    kijk = G.lees(f'{M}/uit/kijk.mp4') if os.path.exists(f'{M}/uit/kijk.mp4') else np.full((24, H, W, 3), 120, np.uint8)
    onder = H - BOVEN - STREEP
    klein = [q[KIJK_Y:KIJK_Y + onder] for q in kijk]
    naam = G.tekst(BRON, 40, os.path.join(G.Tk.FONTS, 'Alegreya.ttf'), rand=(40, 28, 22))
    nog, snel = bordje('Nog een keer!', 480), bordje('Hij glijdt door...', 560)
    n, stem, klap, zacht, kn, vel = 0, [], [], [], 0, []
    P = None
    if not alleen:
        P = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', uit + '.stil.mp4'], stdin=subprocess.PIPE)

    def zet(q):
        nonlocal n
        if alleen:
            if n % 8 == 0:
                vel.append(cv2.resize(q, (216, 384), interpolation=cv2.INTER_AREA))
        else:
            P.stdin.write(q.tobytes())
        n += 1

    def samen(p, plek, bord, *teksten):
        nonlocal kn
        q = np.empty((H, W, 3), np.uint8)
        q[:BOVEN] = p
        q[BOVEN:BOVEN + STREEP] = (31, 104, 62)
        q[BOVEN + 4:BOVEN + STREEP - 4] = (248, 239, 214)
        q[BOVEN + STREEP:] = klein[kn % len(klein)]
        kn += 1
        if bord is not None:
            h, b = bord.shape[:2]
            x, y = (plek if plek[1] < BOVEN else (W / 2, BOVEN - 100))
            G.plak(q, bord, int(np.clip(x - b / 2, 20, W - b - 20)), int(min(y - h / 2, BOVEN - h - 12)))
        G.plak(q, naam, 24, 215)
        for t in teksten:
            G.plak(q, t, (W - t.shape[1]) // 2, 300)
        zet(q)

    def reactie(k):
        f = f'{M}/uit/r{k}.mp4'
        F = G.lees(f)
        stem.append((n / FPS, G.geluid(f)))
        zacht.append((n / FPS, (n + len(F)) / FPS))
        for i, q in enumerate(F):
            t = i / FPS
            z = 1.03 + .05 * i / len(F) + .10 * max(0, 1 - t / .22) ** 2
            zet(G.camera(q, z, .5, .42, 0, 9 * np.sin(2 * np.pi * 5 * t) * max(0, 1 - t / 1.3) if k in (1, 2, 5, 6, 7) else 0))

    lok = G.tekst(LOKKER[3], 96)
    klap.append([0, 'zoef', .4, .4])
    for i, q in enumerate(stuk(bron, *LOKKER[:2])):
        p, plek = camera(q, LOKKER[2], LOKKER[0] + i / FPS)
        samen(p, plek, bordje('Au!', 400), lok)
    if not alleen:
        reactie(0)
    for nr, k in enumerate(VOLGORDE, 1):
        delen, _, kl, her = V[k]
        begin = n / FPS
        klap.append([begin, 'zoef', .35, .3])
        bord = bordje(f'Val {nr} van 7')
        for a, e, snelheid in delen:
            if snelheid == 1:
                klap += [[n / FPS + c - a, 'plof', 1.] for c in kl]
            for i, q in enumerate(stuk(bron, a, e, FPS / snelheid)):
                t = a + i / FPS * snelheid
                s = sum(7 * np.exp(-(t - c) * 9) * np.sin(2 * np.pi * 11 * (t - c)) for c in kl if t >= c) if snelheid == 1 else 0
                c = [np.interp(t, [p[0] for p in V[k][1]], [p[j] for p in V[k][1]]) for j in (1, 2, 3)]
                p, plek = kader(q, c[0], c[1], c[2] * (1 - .03 * min(1, abs(s))), s * .5, s)
                samen(p, plek, snel if snelheid > 1 else bord)
        if her:
            a, e, tempo, cx, cy, h = her
            Q = stuk(bron, a, e, 60)
            klap.append([n / FPS, 'zoef', .3, .5])
            m = int((e - a) / tempo * FPS)
            for i in range(m):
                t = a + i / FPS * tempo
                f = min(1, i / (m * .5))
                c = [np.interp(t, [p[0] for p in V[k][1]], [p[j] for p in V[k][1]]) for j in (1, 2, 3)]
                d = [c[0] if cx is None else cx, cy, h]
                p, plek = kader(Q[min(int((t - a) * 60), len(Q) - 1)], *[u + (w - u) * f for u, w in zip(c, d)])
                samen(p, plek, nog)
        print(k, 'van', round(begin, 1), 'tot', round(n / FPS, 1), 's')
        if not alleen:
            reactie(k)
    if alleen:
        while len(vel) % 12:
            vel.append(np.zeros_like(vel[0]))
        cv2.imwrite(uit, cv2.cvtColor(np.vstack([np.hstack(vel[i:i + 12]) for i in range(0, len(vel), 12)]), cv2.COLOR_RGB2BGR))
        return
    reactie(8)
    P.stdin.close()
    P.wait()
    G.klank(uit + '.wav', int(n / FPS * HZ), stem, zacht, klap, muziek or os.path.join(M, '..', '..', 'muziek', 'sneeuw-in-mn-broek.mp3'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', uit + '.stil.mp4', '-i', uit + '.wav', '-c:v', 'copy', '-af', 'volume=3.6dB,alimiter=limit=.84:level=false', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', uit], check=True)
    os.remove(uit + '.stil.mp4'), os.remove(uit + '.wav')
    print('klaar', round(n / FPS, 1), 's')


KIJK_Y = 545                                                           # bovenkant van het stuk van kijk.mp4 dat onder de val staat

if __name__ == '__main__':
    main(*sys.argv[1:4])
