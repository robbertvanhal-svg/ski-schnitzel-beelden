import sys,json,time,os,torch,numpy as np,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
R='/home/user/ski-schnitzel-beelden/';NS=R+'animatie-studio/nieuwe_stem/'
Z=json.load(open(R+'extra/familie-kerst-2026/zinnen.json'))
zaden=[int(x) for x in sys.argv[1].split(',')];alleen=set(sys.argv[2:]);L=[]
for z in Z:
    if z['wie']=='allen': L.append((z['id'],'onkel',z['de']));L+=[(z['id']+'-'+w,w,z.get('kort',z['de'])) for w in ('resi','poldi','wastl')]
    else: L.append((z['id'],z['wie'],z['de']))
L=[l for l in L if not alleen or l[0] in alleen]
m=Qwen3TTSModel.from_pretrained('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/fd4b254389122332181a7c3db7f27e918eec64e3',device_map='cpu',dtype=torch.float32);P={}
for w in ('onkel','resi','poldi','wastl'):
    n='vrolijk' if w=='onkel' else w;x,hz=sf.read(NS+n+'.wav');P[w]=m.create_voice_clone_prompt(ref_audio=(x.astype(np.float32),hz),ref_text=open(NS+n+'.txt').read().strip())
for s in zaden:
  for i,w,t in L:
    torch.manual_seed(s);t0=time.time();a,hz=m.generate_voice_clone(text=t,language='German',voice_clone_prompt=P[w],max_new_tokens=60+12*len(t.split()))
    sf.write(f'/tmp/film/ruw/z{i}-{s}.wav',np.asarray(a[0],np.float64),hz);print(i,w,s,round(len(a[0])/hz,1),'s in',round(time.time()-t0),flush=True)
