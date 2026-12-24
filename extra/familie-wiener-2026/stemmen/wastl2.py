import torch,numpy as np,soundfile as sf
from stemmen import *
D='Austrian boy, about eleven years old, with a light Austrian accent. High, light, bright child voice before the voice change, soft and calm. Mischievous, he speaks unhurried in short sentences with a deadpan little joke at the end.'
m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign',device_map='cpu',dtype=torch.float32)
for z in (31,32):
    torch.manual_seed(z);w,hz=m.generate_voice_design(text=S['wastl'][1],language='German',instruct=B+D,max_new_tokens=400);sf.write(f'ruw/wastl-{z}.wav',np.asarray(w[0],np.float64),hz)
