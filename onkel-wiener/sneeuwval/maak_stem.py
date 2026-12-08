"""Spreekt regels.json in met de Florian-stem (edge-tts) -> stem/00.wav ... (op de pc draaien)."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from onkel_wiener_weer import spreek, trim
HERE = os.path.dirname(os.path.abspath(__file__))
tts = sys.argv[1] if len(sys.argv) > 1 else sys.executable
uit = os.path.join(HERE, 'stem'); os.makedirs(uit, exist_ok=True)
for i, (_, spraak) in enumerate(json.load(open(os.path.join(HERE, 'regels.json'), encoding='utf-8'))):
    mp3 = os.path.join(uit, f'{i:02d}.mp3'); wav = os.path.join(uit, f'{i:02d}.wav')
    spreek(tts, spraak, mp3); trim(mp3, wav); os.remove(mp3)
print('klaar', uit)
