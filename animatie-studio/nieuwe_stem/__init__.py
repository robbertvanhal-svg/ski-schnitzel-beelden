"""De vaste stem van Onkel Wiener, gemaakt met Qwen3-TTS op de eigen pc. Zie stem.py (ONKEL_STEM=vrolijk) en STEM.md."""
import array
import atexit
import hashlib
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import wave

import numpy as np

import voordracht
from . import woordtijden

HIER = os.path.dirname(os.path.abspath(__file__))
HZ = 44100
PAST = 3.1                                              # hoger = de woorden kloppen niet met de tekst (goede zinnen 2,6; verkeerde tekst 3,5)
TOON = {'vrolijk': 208., 'resi': 207., 'poldi': 195., 'wastl': 247.}      # middentoon van elk voorbeeld in Hz; vrolijk is Onkel Wiener zelf
SPEELT = .3                                             # bij de gezinsleden mag het passen iets losser: hun stem lijkt minder op die van edge-tts
BEURTEN = 3                                             # zo vaak mag hij een zin inspreken als er iets niet klopt
LEVENDIG = int(os.environ.get('ONKEL_LEVENDIG', '1'))   # zo veel beurten krijgt een zin die wel klopt maar vlak of gehaast klinkt; de levendigste wint
MELODIE, HAAST = 3.6, 6.4                               # halve tonen op en neer, en lettergrepen per seconde (Planai-zinnen: 3,3 tot 5,9 en 5,3 tot 7,0)
VERSIE = f'vrolijk-1-{LEVENDIG}'                                   # verandert als het voorbeeld of de bewerking verandert
_loopt = None


class GeenAntwoord(RuntimeError):
    pass


class Spreker:
    def __init__(self):
        py = os.environ.get('ONKEL_QWEN_PYTHON')
        if not py:
            raise RuntimeError('zet ONKEL_QWEN_PYTHON op de python.exe van de stemmaker')
        thuis = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(py)))), 'hf')
        self.p = subprocess.Popen([py, os.path.join(HIER, 'spreker.py')], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  env={'HF_HOME': thuis, **os.environ, 'PYTHONIOENCODING': 'utf-8'})
        self.q = queue.Queue()
        threading.Thread(target=self._lees, daemon=True).start()
        atexit.register(self.stop)
        self._antwoord(float(os.environ.get('ONKEL_QWEN_START', '420')), 'bij het laden')

    def _lees(self):
        for r in self.p.stdout:
            self.q.put(r)
        self.q.put(None)

    def _antwoord(self, wacht, waar):
        try:
            r = self.q.get(timeout=wacht)
        except queue.Empty:
            r = None
        if r is None:
            try:
                code = self.p.wait(2)                   # is hij gestopt, of alleen te traag?
            except subprocess.TimeoutExpired:
                code = None
            self.stop()
            raise GeenAntwoord(f'de stemmaker geeft geen antwoord {waar} (' + (f'na {wacht:.0f} s' if code is None else f'gestopt met code {code}') + ')')
        return json.loads(r.decode('utf-8'))

    def maak(self, tekst, wav, zaad, wie='vrolijk'):
        if self.p.poll() is not None:
            code = self.p.returncode
            self.stop()
            raise GeenAntwoord(f'de stemmaker is gestopt met code {code}')
        self.p.stdin.write((json.dumps({'tekst': tekst, 'wav': os.path.abspath(wav), 'zaad': zaad, 'wie': wie}) + '\n').encode('utf-8'))
        self.p.stdin.flush()
        a = self._antwoord(90 + 10 * len(tekst.split()), 'bij een zin')      # in de cloud duurt een zin een minuut, de eerste langer
        if not a.get('goed'):
            raise RuntimeError(a.get('fout'))

    def stop(self):
        global _loopt
        if self.p.poll() is None:
            self.p.kill()
        _loopt = None


def _spreker():
    global _loopt
    _loopt = _loopt or Spreker()
    return _loopt


_herstart = 0


def _maak(*wat):
    """Eén keer opnieuw beginnen als de stemmaker blijft hangen of stopt: anders kreeg de hele film de oude stem (30 december 2026)."""
    global _herstart
    try:
        return _spreker().maak(*wat)
    except (GeenAntwoord, OSError) as e:
        if _loopt:
            _loopt.stop()
        if _herstart:
            raise
        _herstart += 1
        print('stemmaker opnieuw gestart:', e, flush=True)
        return _spreker().maak(*wat)


def _lees_wav(f):
    ruw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(HZ), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return array.array('h', ruw)


def _knip(a):
    """Zonder stilte voor en na; geeft ook hoeveel seconden er voor weg zijn."""
    luid = [i for i in range(0, len(a), 32) if abs(a[i]) > 184]
    if not luid:
        raise RuntimeError('geen geluid')
    i0, i1 = max(0, luid[0] - 220), min(len(a), luid[-1] + 1800)
    return a[i0:i1], i0 / HZ


def gewone_tekst(tekst):
    """Zonder de tekens die alleen voor de computerstem van edge-tts waren."""
    return re.sub(r'\s+', ' ', re.sub(r'[{}*()„“"”]', '', tekst)).strip()


def bewaard(tekst, wie='vrolijk'):
    """Waar deze zin bewaard wordt als ONKEL_STEM_MAP een map is, anders None."""
    map_ = os.environ.get('ONKEL_STEM_MAP')
    if not map_:
        return None
    os.makedirs(map_, exist_ok=True)
    return os.path.join(map_, hashlib.sha256((f'{VERSIE}|{tekst}' + ('' if wie == 'vrolijk' else '|' + wie)).encode('utf-8')).hexdigest()[:20])


def rust_voor(a, W, woord, minstens=.2):
    """Zorgt voor een rust voor `woord`, zodat het beeld daar kan wisselen. Alleen waar hij al even stil is, anders hoor je een knip."""
    zoek = woord.lower().split()                        # een of meer woorden achter elkaar
    i = next((i for i in range(1, len(W)) if len(W) >= i + len(zoek) and all(W[i + k][2].lower().startswith(z) for k, z in enumerate(zoek))), None)
    if i is None:
        return a, W, f'{woord}: niet gevonden'
    p, q = int((W[i - 1][0] + .5 * W[i - 1][1]) * HZ), int((W[i][0] + .05) * HZ)
    stap, best, x = HZ // 200, (0, 0), 0
    stil = [max(map(abs, a[y:y + stap]), default=0) < 260 for y in range(p, q, stap)]
    while x < len(stil):
        y = x
        while y < len(stil) and stil[y] == stil[x]:
            y += 1
        if stil[x] and y - x > best[1] - best[0]:
            best = (x, y)
        x = y
    lang = (best[1] - best[0]) * stap / HZ
    if lang < .02:
        return a, W, f'{woord}: hij praat hier door, geen rust gemaakt'
    if lang >= minstens:
        return a, W, f'{woord}: rust van {lang:.2f} s was er al'
    n, m = int((minstens - lang) * HZ), p + (best[0] + best[1]) // 2 * stap
    return a[:m] + array.array('h', [0] * n) + a[m:], [[t + (n / HZ if j >= i else 0), d, w] for j, (t, d, w) in enumerate(W)], f'{woord}: rust van {lang:.2f} naar {minstens:.2f} s'


HAWIDERE = os.environ.get('ONKEL_HAWIDERE') or 'Hawidere'      # zo leest de stem dit woord voor; gekozen op 24 december


def zoals_gezegd(tekst, vorm):
    """Zet "Hawidere" (ook Habedere, Hawedere, Habediehre) om in de vorm die de stem moet voorlezen."""
    def zet(m):
        return vorm if m.group(0)[0].isupper() else vorm[0].lower() + vorm[1:]
    return re.sub(r"\b(?:hawidere|habidere|habedere|hawedere|habediehre)\b", zet, tekst, flags=re.I)


def spreek(jonas, tekst, wav, kortere_rust, even_luid, lettergrepen, wie='vrolijk'):
    """jonas(tekst, basis) geeft (geluid, woordtijden) van edge-tts: daarmee vinden we de woordtijden, en merken we het als er een woord mist."""
    tekst = gewone_tekst(tekst)
    past_tot = PAST + (0 if wie == 'vrolijk' else SPEELT)
    netjes, tekst = zoals_gezegd(tekst, 'Habe die Ehre'), zoals_gezegd(tekst, HAWIDERE)      # edge-tts leest altijd de nette vorm, voor de woordtijden
    klaar = bewaard(tekst, wie)
    if klaar and os.path.exists(klaar + '.json'):       # al vooraf ingesproken, zie vooraf.py
        shutil.copyfile(klaar + '.wav', wav)
        with open(klaar + '.json', encoding='utf-8') as f:
            return json.load(f)
    A, W = jonas(netjes, wav[:-4] + '-tijden')
    A = np.array(A) / 32768
    beste = None
    for beurt in range(BEURTEN):
        ruw = f'{wav[:-4]}-ruw.wav'
        _maak(tekst, ruw, 1 + beurt, wie)
        try:
            a, _ = _knip(_lees_wav(ruw))
        except RuntimeError as e:
            print('opnieuw:', e, flush=True)
            continue
        finally:
            if os.path.exists(ruw):
                os.remove(ruw)
        U, past = woordtijden.zet_over(A, HZ, W, np.array(a) / 32768, HZ)
        q = voordracht.toonhoogte(np.array(a) / 32768, HZ)
        toon = 12 * float(np.log2(np.median(q[q > 0]) / TOON[wie])) if (q > 0).any() else 99.
        duur = len(a) / len(A)
        kort = min(d for _, d, _ in U)
        fout = max(0, past - past_tot) * 5 + max(0, abs(toon) - 3) + max(0, .6 - duur) * 10 + max(0, duur - 1.7) * 10
        st = 12 * np.log2(q[q > 0] / np.median(q[q > 0])) if (q > 0).any() else np.zeros(1)
        melodie, tempo = float(st.std()), lettergrepen([w for *_, w in U]) / max(.1, sum(d for _, d, _ in U))
        saai = max(0, MELODIE - melodie) + max(0, tempo - HAAST)
        print(f'{wie}: beurt {beurt + 1}, melodie {melodie:.1f}, tempo {tempo:.1f}, past {past:.2f}, toon {toon:+.1f}, duur {duur:.2f} keer, kortste woord {kort:.2f} s', flush=True)
        if beste is None or (fout, saai) < beste[0]:
            beste = ((fout, saai), a, U, past)
        if fout == 0 and (saai == 0 or beurt + 1 >= LEVENDIG) or beste[0][0] == 0 and beurt + 1 >= LEVENDIG:
            break
    if beste is None or beste[3] > past_tot + .25:
        raise RuntimeError('de zin klopt niet met de tekst: ' + tekst)
    _, a, W, _ = beste
    a, W = kortere_rust(a, W, .9, .7, (0, 0, 0))        # alleen heel lange stiltes worden korter
    k = 10 ** (even_luid(a) / 20)
    k = min(k, 31800 / max(1, max(map(abs, a))))
    a = array.array('h', (int(x * k) for x in a)) + array.array('h', [0] * int(.12 * HZ))
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(HZ)
        w.writeframes(a.tobytes())
    W = [[round(t, 4), round(d, 4), w] for t, d, w in W]
    if klaar:
        shutil.copyfile(wav, klaar + '.wav')
        with open(klaar + '.deel', 'w', encoding='utf-8') as f:
            json.dump(W, f, ensure_ascii=False)
        os.replace(klaar + '.deel', klaar + '.json')
    return W
