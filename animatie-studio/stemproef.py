"""Spreekt een rij Duitse zinnen achter elkaar in als één geluidsbestand, om twee versies van de stem te vergelijken.

    python stemproef.py <tts-python> voorbeelden/verhaal-wolf.json nieuw.wav

Het json-bestand heeft "zinnen": [{"de": ..., "gevoel": ...}, ...]; "gevoel" mag weg. Er zit geen muziek onder.
Ook te gebruiken met een oudere stem.py: zet dit bestand dan naast die versie."""
import array
import json
import os
import sys
import wave

import stem

RUST = .45                                             # seconden tussen twee zinnen


def main(tts_python, bron, uit):
    with open(bron, encoding='utf-8') as f:
        zinnen = json.load(f)['zinnen']
    alles = array.array('h')
    for i, z in enumerate(zinnen):
        deel = f'{uit[:-4]}-zin{i:02}.wav'
        stem.spreek(tts_python, z['de'], deel, z.get('gevoel'))
        with wave.open(deel, 'rb') as w:
            a = array.array('h', w.readframes(w.getnframes()))
        os.remove(deel)
        alles += a + array.array('h', [0] * int(stem.HZ * RUST))
        print(f'zin {i + 1} van {len(zinnen)}', flush=True)
    with wave.open(uit, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(stem.HZ)
        w.writeframes(alles.tobytes())
    print(f'klaar: {uit}, {len(alles) / stem.HZ:.1f} s')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
