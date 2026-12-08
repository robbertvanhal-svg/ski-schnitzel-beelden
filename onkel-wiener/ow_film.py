"""Gedeelde hulp voor de Onkel Wiener-filmpjes: stem inspreken (edge-tts), renderen met vertelt.py, loudnorm.
Elk filmpje eindigt op "Tschüss!" (vaste regel van Robbert)."""
import argparse, array, json, os, random, subprocess, sys, tempfile, wave

HERE = os.path.dirname(os.path.abspath(__file__))
STEM = 'de-AT-JonasNeural'          # Oostenrijks Duits; de filmpjes krijgen Nederlandse ondertiteling ('nl' per scene)
STEM_OPTS = ['--rate=+4%', '--volume=+10%']

def argumenten(beschrijving):
    ap = argparse.ArgumentParser(description=beschrijving)
    ap.add_argument('--uit', required=True)
    ap.add_argument('--muziek', required=True, help='mp3-bestand of map met mp3s (willekeurige keuze)')
    ap.add_argument('--fonts')
    ap.add_argument('--tts-python', default=sys.executable)
    ap.add_argument('--geen-stem', action='store_true')
    ap.add_argument('--seed', type=int)
    return ap

def spreek(tts_python, tekst, wav):
    """Spreekt tekst in, knipt stilte voor en na weg en geeft de woordtijden [[start, duur, woord]] terug."""
    mp3 = wav[:-4] + '.mp3'; js = wav[:-4] + '.json'
    opts = dict(zip(['--rate', '--volume', '--pitch'], ['+0%', '+0%', '+0Hz']))
    for o in STEM_OPTS: k, v = o.split('=', 1); opts[k] = v
    subprocess.run([tts_python, os.path.join(HERE, 'tts.py'), '--voice', STEM, '--text', tekst, '--mp3', mp3, '--json', js]
                   + [x for kv in opts.items() for x in kv], check=True)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-ac', '1', '-ar', '44100', '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    a = array.array('h', raw); drempel = 184                      # -45 dB
    i0 = next((i for i, x in enumerate(a) if abs(x) > drempel), 0)
    i1 = next((i for i in range(len(a) - 1, -1, -1) if abs(a[i]) > drempel), len(a) - 1)
    stuk = a[i0:i1 + 1] + array.array('h', [0] * 2205)
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(stuk.tobytes())
    off = i0 / 44100
    return [[max(0.0, t - off), d, x] for t, d, x in json.load(open(js, encoding='utf-8'))]

def maak(cfg, a):
    """cfg['scenes'][i] = {'tekst': ballon (Duits), 'nl': ondertitel, 'spraak': stem (optioneel, anders = tekst), 'kaart': {...}}"""
    if a.fonts: os.environ['SKI_FONTS'] = a.fonts.rstrip('\\/') + os.sep
    muziek = a.muziek
    if os.path.isdir(muziek):
        muziek = os.path.join(muziek, random.choice(sorted(f for f in os.listdir(muziek) if f.lower().endswith('.mp3'))))
    cfg['muziek'] = muziek
    assert 'tschüss' in cfg['scenes'][-1]['tekst'].lower(), 'laatste zin moet op Tschüss eindigen'
    tmp = tempfile.mkdtemp(prefix='onkelwiener_')
    if not a.geen_stem:
        stem = []; woorden = []
        for i, s in enumerate(cfg['scenes']):
            wav = os.path.join(tmp, f'{i:02d}.wav')
            woorden.append(spreek(a.tts_python, s.get('spraak', s['tekst']), wav)); stem.append(wav)
        cfg['woorden'] = woorden
        cfg['stem'] = stem
    cj = os.path.join(tmp, 'config.json')
    json.dump(cfg, open(cj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ruw = os.path.join(tmp, 'ruw.mp4')
    subprocess.run([sys.executable, os.path.join(HERE, 'vertelt.py'), cj, ruw], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', ruw, '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', a.uit], check=True)
    cfg.pop('stem', None); cfg.pop('woorden', None)
    json.dump(cfg, open(os.path.splitext(a.uit)[0] + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('klaar:', a.uit)
