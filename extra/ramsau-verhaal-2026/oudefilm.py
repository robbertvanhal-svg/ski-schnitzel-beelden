"""Zet scènes van vroeger om naar een oude zwart-witfilm: sepia, flikkering, krassen en een licht trillend beeld. python oudefilm.py in.mp4 uit.mp4"""
import subprocess
import sys

import cv2
import numpy as np

B, H, FPS = 1080, 1920, 24
lees = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-f', 'rawvideo', '-pix_fmt', 'gray', '-r', str(FPS), '-s', f'{B}x{H}', '-'], stdout=subprocess.PIPE)
schrijf = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{B}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', sys.argv[2]], stdin=subprocess.PIPE)
r = np.random.default_rng(1928)
g = np.arange(256) / 255.
kromme = np.clip((g - .06) * 1.12, 0, 1) ** 1.02
sepia = np.stack([np.clip(kromme * k + v, 0, 1) for k, v in ((.98, .035), (.90, .025), (.74, .015))], -1)
kras, i = [], 0
while True:
    b = lees.stdout.read(B * H)
    if len(b) < B * H:
        break
    v = np.frombuffer(b, np.uint8).reshape(H, B)
    dy = 3 * np.sin(i * 1.7) * (r.random() < .5) + (7 if r.random() < .03 else 0)
    v = cv2.warpAffine(v, np.float32([[1.012, 0, -6 + r.uniform(-1, 1)], [0, 1.012, -11 + dy]]), (B, H), borderMode=cv2.BORDER_REPLICATE)
    licht = 1 + .045 * np.sin(i * 2.4) + r.normal(0, .02)
    u = cv2.LUT(cv2.merge([v] * 3), np.uint8(np.clip(sepia * licht, 0, 1) * 255)[:, None].transpose(1, 0, 2))
    if r.random() < .10:
        kras.append([r.uniform(60, B - 60), i + r.integers(8, 30)])
    kras = [k for k in kras if k[1] > i]
    for k in kras:
        k[0] += r.normal(0, 1.2)
        cv2.line(u, (int(k[0]), 0), (int(k[0] + 3), H), (222, 206, 172), 1, cv2.LINE_AA)
    for _ in range(r.poisson(1.1)):
        cv2.circle(u, (int(r.uniform(0, B)), int(r.uniform(0, H))), int(r.uniform(1, 5)), (52, 44, 34), -1, cv2.LINE_AA)
    schrijf.stdin.write(u.tobytes())
    i += 1
schrijf.stdin.close()
sys.exit(schrijf.wait() or lees.wait())
