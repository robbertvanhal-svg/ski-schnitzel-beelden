"""Proef: laat Qwen3-TTS (Apache 2.0, draait helemaal op de eigen pc) vriendelijke vertellers bedenken voor Onkel Wiener.

    <eigen map>\\venv\\Scripts\\python proef.py <uitmap> [naam ...]

De stemmen komen uit een beschrijving, dus er wordt geen bestaand iemand nagedaan. Er gaat geen enkele bewerking overheen.
Elke stem spreekt dezelfde tekst in een keer uit en krijgt een wav. Staat een wav er al, dan wordt die overgeslagen.
"""
import os
import sys
import time

MODEL = 'Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign'
TEKST = ("Servus! Heute geht's auf die Planai! Lange Unterhose, Skischuhe, Helm … und das Schnitzel in die Tasche. Nur für den Notfall. "
         "In Schladming steige ich in die Zehnergondel, und schon geht's hinauf, von siebenhundertfünfzig auf über achtzehnhundert Meter! "
         "Mein Bauch kommt ein bisserl später nach. "
         "Gleich neben der Bergstation steht die Schladminger Hütte, mit hausgemachtem Apfelstrudel. Soll ich? Na gut … aber nur ganz kurz!")
BASIS = 'Close, dry studio recording without echo. Natural, spontaneous human speech with small pauses and breaths, never like an announcer. '
STEMMEN = {
    'warm': 'Austrian man in his forties with a soft Austrian accent from the Alps. Warm, friendly, medium-pitched voice with a smile you can hear. '
            'He tells a funny story to good friends at the table, relaxed and cheerful.',
    'vrolijk': 'Cheerful Austrian man in his thirties with a gentle Austrian accent. Bright but not high, clear and very friendly voice. '
               'Lively and enthusiastic, he almost laughs while he talks and is excited about a day of skiing.',
    'gezellig': 'Good-natured Austrian innkeeper in his fifties with a gentle Austrian accent. Soft, round, kind voice, medium pitch, not deep. '
                'Tells stories with humour and heart, playful, changes his tempo, whispers the small jokes with a wink.',
}


def main(uit, namen):
    import numpy as np
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel
    os.makedirs(uit, exist_ok=True)
    t = time.time()
    model = Qwen3TTSModel.from_pretrained(MODEL, device_map='cpu', dtype=torch.float32)
    print(f'model geladen in {time.time() - t:.0f} s', flush=True)
    for i, n in enumerate(namen):
        doel = os.path.join(uit, f'nieuw-{n}.wav')
        if os.path.exists(doel):
            continue
        torch.manual_seed(20 + i)
        t = time.time()
        wavs, hz = model.generate_voice_design(text=TEKST, language='German', instruct=BASIS + STEMMEN[n], max_new_tokens=1024)
        x = np.asarray(wavs[0], dtype=np.float64)
        sf.write(doel, x, hz)
        d = time.time() - t
        print(f'{n}: {len(x) / hz:.1f} s geluid in {d:.0f} s rekenen ({d * hz / len(x):.1f} keer de duur)', flush=True)


if __name__ == '__main__':
    if len(sys.argv) < 2 or set(sys.argv[2:]) - set(STEMMEN):
        raise SystemExit(__doc__ + '\nNamen: ' + ', '.join(STEMMEN))
    main(sys.argv[1], sys.argv[2:] or list(STEMMEN))
