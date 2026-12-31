"""Opnames -> stem/: stilte weg, even luid, mp3 en woordtijden. python verwerk.py <map met opnames>; keus.json = {"id-wie": zaad}."""
import difflib, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
U, R = os.path.dirname(os.path.abspath(__file__)), sys.argv[1]
K = json.load(open(U + '/keus.json')) if os.path.exists(U + '/keus.json') else {}
kaal = lambda w: re.sub('[^a-zäöüß0-9]', '', w.lower())
CIJFER = dict(zip('12345', ('eins', 'zwei', 'drei', 'vier', 'fünf')))


def bewaar(x, hz, naam, W, luid):
    n = int(.4 * hz)
    r = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, 'same')).max()
    x = x * luid / r
    x = np.tanh(x / .9) * .9 if abs(x).max() > .9 else x
    x[-int(.03 * hz):] *= np.linspace(1, 0, int(.03 * hz))
    sf.write('/tmp/x.wav', x, hz)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/x.wav', '-ar', '44100', '-ac', '1', '-b:a', '192k', f'{U}/{naam}.mp3'], check=True)
    json.dump(W, open(f'{U}/{naam}.json', 'w'), ensure_ascii=False)


for z in json.load(open(U + '/../zinnen.json')):
    for wie in (('onkel', 'resi', 'poldi', 'wastl') if z['wie'] == 'allen' else (z['wie'],)):
        f = f"{R}/{z['id']}-{wie}-{K.get(z['id'] + '-' + wie, 1)}"
        x, hz = sf.read(f + '.wav')
        G = json.load(open(f + '.json'))
        D = [w.strip('.,!?:') for w in z['de'].split()]
        g = [CIJFER.get(kaal(w[2]), kaal(w[2])) for w in G]
        tijd = [None] * len(D)
        for op, a, b, c, d in difflib.SequenceMatcher(None, [kaal(w) for w in D], g, autojunk=False).get_opcodes():
            if op == 'equal' or (op == 'replace' and b - a == d - c):
                for i in range(b - a):
                    tijd[a + i] = G[c + i][:2]
            elif op == 'replace':
                s, e = G[c][0], G[d - 1][1]
                L = np.cumsum([0] + [len(w) for w in D[a:b]]) / sum(len(w) for w in D[a:b])
                for i in range(b - a):
                    tijd[a + i] = [s + (e - s) * L[i], s + (e - s) * L[i + 1]]
        for i, t in enumerate(tijd):                                       # niet gehoord: tussen de buren
            if t is None:
                p = tijd[i - 1][1] if i else 0.
                q = next((u[0] for u in tijd[i + 1:] if u), len(x) / hz)
                tijd[i] = [p, max(p + .08, q)]
                print('  geschat:', z['id'], wie, D[i])
        l = np.flatnonzero(abs(x) > .012)
        naam = z['id'] if wie == z['wie'] or wie == 'onkel' else f"{z['id']}-{wie}"
        luid = .16 if z['wie'] != 'allen' else .12 if wie == 'onkel' else .09
        if z['id'] == '29':                                                # aftellen: precies een cijfer per seconde
            y = np.zeros(int(5.2 * hz))
            for k, (s, e) in enumerate(tijd):
                a, b = int(max(0, s - .06) * hz), int(min(len(x) / hz, max(e + .12, s + .3), tijd[k + 1][0] - .04 if k < 4 else 99) * hz)
                q = x[a:b].copy()
                m = np.flatnonzero(abs(q) > .03)
                q = q[max(0, m[0] - int(.02 * hz)):][:int(.95 * hz)] if len(m) else q
                q[-400:] *= np.linspace(1, 0, 400)
                y[k * hz:k * hz + len(q)] += q
                tijd[k] = [k, min(.6, len(q) / hz)]
            bewaar(y, hz, naam, [[t, d, w] for (t, d), w in zip(tijd, D)], luid)
            continue
        a, b = max(0, l[0] - int(.02 * hz)), min(len(x), l[-1] + int(.12 * hz))
        d = a / hz
        bewaar(x[a:b], hz, naam, [[round(max(0, s - d), 3), round(max(.05, e - s), 3), w] for (s, e), w in zip(tijd, D)], luid)
        print(z['id'], wie, round((b - a) / hz, 2))
