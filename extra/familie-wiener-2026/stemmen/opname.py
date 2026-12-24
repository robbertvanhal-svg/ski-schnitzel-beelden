"""Spreekt de zinnen in met per persoon een vast voorbeeld. python opname.py zaad [id ...]"""
import sys,json,time,torch,numpy as np,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
NS='/home/user/ski-schnitzel-beelden/animatie-studio/nieuwe_stem/'
KEUS=json.load(open('keus.json'))            # wie -> wav
zaad=int(sys.argv[1]);alleen=set(sys.argv[2:])
Z=json.load(open('zinnen.json'));L=[]
for z in Z:
    if z['wie']=='allen':
        L.append((z['id'],'onkel',z['de']));L+=[(z['id']+'-'+w,w,'Tschüss!') for w in ('resi','poldi','wastl')]
    else: L.append((z['id'],z['wie'],z['de']))
L=[l for l in L if not alleen or l[0] in alleen]
m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base',device_map='cpu',dtype=torch.float32)
P={}
for w in {l[1] for l in L}:
    f=NS+'vrolijk.wav' if w=='onkel' else KEUS[w];t=NS+'vrolijk.txt' if w=='onkel' else f'ruw/{w}.txt'
    x,hz=sf.read(f);P[w]=m.create_voice_clone_prompt(ref_audio=(x.astype(np.float32),hz),ref_text=open(t).read().strip())
for i,w,t in L:
    torch.manual_seed(zaad);t0=time.time()
    a,hz=m.generate_voice_clone(text=t,language='German',voice_clone_prompt=P[w],max_new_tokens=60+12*len(t.split()))
    sf.write(f'ruw/z{i}-{zaad}.wav',np.asarray(a[0],np.float64),hz);print(i,w,round(len(a[0])/hz,1),'s in',round(time.time()-t0),flush=True)
