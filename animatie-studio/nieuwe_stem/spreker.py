"""Draait op de achtergrond met de Python van de stemmaker (Qwen3-TTS) en spreekt zinnen in met de vaste stem van Onkel Wiener.

stem.py start dit programma een keer per film en stuurt per regel een opdracht: {"tekst": ..., "wav": ..., "zaad": 1, "wie": "vrolijk"}.
De stem komt altijd uit hetzelfde voorbeeld (vrolijk.wav), dus het blijft dezelfde man. Zijn gezin (resi, poldi, wastl) heeft elk
een eigen voorbeeld. Dat voorbeeld is zelf ook bedacht door de
stemmaker, uit een beschrijving in proef.py; er wordt geen bestaand iemand nagedaan."""
import json
import os
import sys

MODEL = 'Qwen/Qwen3-TTS-12Hz-1.7B-Base'
HIER = os.path.dirname(os.path.abspath(__file__))


def main():
    antwoord = os.fdopen(os.dup(1), 'w', encoding='utf-8')
    os.dup2(2, 1)                                       # wat de stemmaker zelf meldt komt niet tussen de antwoorden
    import numpy as np
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel
    model = Qwen3TTSModel.from_pretrained(MODEL, device_map='cpu', dtype=torch.float32)
    stemmen = {}

    def stem(wie):
        if wie not in stemmen:
            with open(os.path.join(HIER, wie + '.txt'), encoding='utf-8') as f:
                tekst = f.read().strip()
            x, hz = sf.read(os.path.join(HIER, wie + '.wav'))
            stemmen[wie] = model.create_voice_clone_prompt(ref_audio=(x.astype(np.float32), hz), ref_text=tekst)
        return stemmen[wie]
    stem('vrolijk')
    print(json.dumps({'klaar': True}), file=antwoord, flush=True)
    for regel in sys.stdin.buffer:
        o = json.loads(regel.decode('utf-8'))
        try:
            torch.manual_seed(o.get('zaad', 1))
            lang = 60 + 12 * len(o['tekst'].split())    # 12 stukjes klank per seconde; zo praat hij nooit eindeloos door
            wavs, hz = model.generate_voice_clone(text=o['tekst'], language='German', voice_clone_prompt=stem(o.get('wie', 'vrolijk')), max_new_tokens=lang)
            sf.write(o['wav'], np.asarray(wavs[0], np.float64), hz, subtype='PCM_16')
            uit = {'goed': True}
        except Exception as e:
            uit = {'goed': False, 'fout': f'{type(e).__name__}: {e}'}
        print(json.dumps(uit), file=antwoord, flush=True)


if __name__ == '__main__':
    main()
