"""Gedeelde hulp voor de Onkel Wiener-filmpjes: stem inspreken (edge-tts), renderen met vertelt.py, loudnorm.
Elk filmpje eindigt op "Tschüss!" (vaste regel van Robbert)."""
import argparse, json, os, random, subprocess, sys, tempfile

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

def spreek(tts_python, tekst, uit_mp3):
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    subprocess.run([tts_python, '-m', 'edge_tts', '--voice', STEM, *STEM_OPTS, '--text', tekst,
                    '--write-media', uit_mp3] + (['--proxy', proxy] if proxy else []), check=True)

def trim(mp3, wav):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mp3, '-af',
                    'silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
                    'silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.05',
                    '-ar', '44100', wav], check=True)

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
        stem = []
        for i, s in enumerate(cfg['scenes']):
            mp3 = os.path.join(tmp, f'{i:02d}.mp3'); wav = os.path.join(tmp, f'{i:02d}.wav')
            spreek(a.tts_python, s.get('spraak', s['tekst']), mp3); trim(mp3, wav); stem.append(wav)
        cfg['stem'] = stem
    cj = os.path.join(tmp, 'config.json')
    json.dump(cfg, open(cj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ruw = os.path.join(tmp, 'ruw.mp4')
    subprocess.run([sys.executable, os.path.join(HERE, 'vertelt.py'), cj, ruw], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', ruw, '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-movflags', '+faststart', a.uit], check=True)
    cfg.pop('stem', None)
    json.dump(cfg, open(os.path.splitext(a.uit)[0] + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('klaar:', a.uit)
