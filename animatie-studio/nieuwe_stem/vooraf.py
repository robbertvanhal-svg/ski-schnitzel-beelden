"""Spreekt alle zinnen van een of meer films vooraf in met de vaste stem, zodat de stemmaker maar een keer hoeft te laden.

    python nieuwe_stem/vooraf.py <tts-python> film1.json film2.json ...            (bewaart in ONKEL_STEM_MAP)
    python nieuwe_stem/vooraf.py <tts-python> zinnen.json --uit map [--rust 05=neunzehnhundert ...]      (mp3 en json per zin)

Een json-bestand is een lijst of {"zinnen": [...]}, met per zin "de" (of "tekst") en eventueel "id" en "wie" (onkel, resi, poldi of wastl).
Per bestand komt er een regel GOED of MISLUKT. Bij MISLUKT gebruikt die hele film de oude stem: nooit twee stemmen in een film."""
import array
import json
import os
import subprocess
import sys
import time
import wave

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ['ONKEL_STEM'] = 'vrolijk'
import stem
import nieuwe_stem


def main(tts_python, bestanden, uit, rust):
    mis, t0, geluid = 0, time.time(), 0.
    for b in bestanden:
        with open(b, encoding='utf-8') as f:
            Z = json.load(f)
        Z = Z['zinnen'] if isinstance(Z, dict) else Z
        try:
            for i, z in enumerate(Z, 1):
                naam = str(z.get('id', f'{i:02}'))
                map_ = uit or os.environ['ONKEL_STEM_MAP']
                os.makedirs(map_, exist_ok=True)
                wav = os.path.join(map_, f'{naam}-nu.wav')
                W = stem.spreek(tts_python, z.get('de') or z['tekst'], wav, wie=z.get('wie', 'onkel'))
                with wave.open(wav, 'rb') as w:
                    a = array.array('h', w.readframes(w.getnframes()))
                for w in rust.get(naam, []):
                    a, W, melding = nieuwe_stem.rust_voor(a, W, w)
                    print(' ', naam, melding, flush=True)
                geluid += len(a) / stem.HZ
                if uit:
                    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(stem.HZ), '-ac', '1', '-i', '-', '-b:a', '192k',
                                    os.path.join(uit, naam + '.mp3')], input=a.tobytes(), check=True)
                    with open(os.path.join(uit, naam + '.json'), 'w', encoding='utf-8') as f:
                        json.dump([[round(t, 4), round(d, 4), w] for t, d, w in W], f, ensure_ascii=False)
                os.remove(wav)
                print(f'  zin {naam}: {len(a) / stem.HZ:.1f} s', flush=True)
            print('GOED', b, flush=True)
        except Exception as e:
            mis += 1
            print('MISLUKT', b, f'{type(e).__name__}: {e}', flush=True)
    print(f'{geluid:.0f} s geluid in {time.time() - t0:.0f} s')
    return mis


if __name__ == '__main__':
    a, bestanden, uit, rust = sys.argv[1:], [], None, {}
    if len(a) < 2:
        raise SystemExit(__doc__)
    i = 1
    while i < len(a):
        if a[i] == '--uit':
            uit, i = a[i + 1], i + 2
        elif a[i] == '--rust':
            i += 1
            while i < len(a) and '=' in a[i]:
                n, w = a[i].split('=', 1)
                rust.setdefault(n, []).append(w)
                i += 1
        else:
            bestanden.append(a[i])
            i += 1
    if not uit and not os.environ.get('ONKEL_STEM_MAP'):
        raise SystemExit('zet ONKEL_STEM_MAP op een map, of geef --uit')
    sys.exit(1 if main(a[0], bestanden, uit, rust) else 0)
