"""Bedenkt met Qwen3-TTS een eigen stem voor de gewonde skier (uit een beschrijving, niemand nagedaan) en zet hem in nieuwe_stem/.
    <stemmaker-python> stem_skier.py        (daarna gewoon vooraf.py met zinnen.json)"""
import os

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

DOEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'animatie-studio', 'nieuwe_stem', 'skier')
TEKST = 'Servus! Eigentlich wollte ich heute nur gemütlich Ski fahren. Aber dann bin ich gestürzt, und jetzt tut mir das Knie weh. Na ja, das wird schon wieder!'
WIE = ('Close, dry studio recording without echo. Natural, spontaneous human speech, never like an announcer. '
       'Young Austrian man of about twenty-five with a gentle Austrian accent. Soft, calm, slightly low and friendly voice, a little tired, relieved.')
torch.manual_seed(31)
m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign', device_map='cpu', dtype=torch.float32)
w, hz = m.generate_voice_design(text=TEKST, language='German', instruct=WIE, max_new_tokens=400)
sf.write(DOEL + '.wav', np.asarray(w[0], np.float64), hz)
open(DOEL + '.txt', 'w', encoding='utf-8').write(TEKST)
print('klaar', len(w[0]) / hz, 's')
