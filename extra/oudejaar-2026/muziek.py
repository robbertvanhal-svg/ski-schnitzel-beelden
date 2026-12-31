"""Muziek onder de hele film, met Robberts eigen liedjes: zacht als er gepraat wordt, harder in de stukken zonder woorden.
Eerst bouw.py, dan geluid.py, dan dit. Stube = stubenlichtlied, op weg en na middernacht = Onkel Wiener tanzt im Schnee, wals = Dreh di im Kreis."""
import json, os, subprocess
import numpy as np, soundfile as sf
M = os.path.dirname(os.path.abspath(__file__))
KF = json.load(open('/tmp/oj/kf.json'))
B, V, HZ = KF['begin'], KF['V'], 48000
Y = np.zeros((int((KF['eind'] + .3) * HZ), 2))
z = np.zeros(len(Y))                                                   # 1 = er wordt gepraat
for s, b in B.items():
    d = json.load(open(f'{M}/{s}.json'))
    for l in d['lagen']:
        for q in l.get('stem') or []:
            W = json.load(open(q['woorden'] if os.path.isabs(q['woorden']) else os.path.join(M, q['woorden'])))
            a = b + q.get('van', 0)
            e = a + max(w[0] + w[1] for w in W)
            z[int(max(0, a - .15) * HZ):int((e + .25) * HZ)] = 1
k = int(.35 * HZ)
c = np.cumsum(np.r_[np.zeros(k // 2 + 1), z, np.zeros(k)])
z = ((c[k:] - c[:-k]) / k)[:len(Y)]
print('gepraat', round(z.mean() * 100), '%')


def lied(pad, bron, van, tot, zacht, luid, op=.5, af=1.5):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(bron), '-t', str(tot - van), '-i', pad, '-ac', '2', '-ar', str(HZ), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).reshape(-1, 2).copy()
    n, i = len(x), int(van * HZ)
    n = min(n, len(Y) - i)
    t = np.arange(n) / HZ
    g = np.clip(t / op, 0, 1) * np.clip((n / HZ - t) / af, 0, 1) * (luid + (zacht - luid) * z[i:i + n])
    Y[i:i + n] += x[:n] * g[:, None]


R = M + '/../../muziek/'
S = R + 'onkel-wiener-tanzt-im-schnee.mp3'
lied(R + 'stubenlichtlied.mp3', 0, 0, B['s09'] + .6, .20, .42, .2, 1.4)
lied(S, .0, B['s09'], B['s10'] + KF['s10']['aan'] + .5, .17, .36, .4, 1.2)
pr = B['s12'] + V['32'] + 1.35                                         # het koor "Prosit, prosit" begint na hun eigen "Prosit Neujahr!"
a = B['s12'] + .5
lied(S, 72.2 - (pr - a), a, B['s13'] + .7, .16, .42, .3, 1.0)
dans = B['s13'] + KF['s13']['dans']                                    # "Eins, zwei, drei, dreh di im Kreis" valt op de eerste danspas
a = B['s13'] - .1
lied(R + 'dreh-di-im-kreis.mp3', 31.5 - (dans - a), a, KF['eind'], .20, .48, .7, 2.2)
sf.write(f'{M}/muziek.wav', Y, HZ, subtype='PCM_16')
json.dump([dict(bestand='muziek.wav', volume=1.0, invloeien=.01, uitvloeien=.05), dict(bestand='geluid.wav', volume=1.0, invloeien=.01, uitvloeien=.3)], open(f'{M}/muziek.json', 'w'))
