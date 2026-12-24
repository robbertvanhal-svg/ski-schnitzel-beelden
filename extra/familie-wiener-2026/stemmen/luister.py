"""Schrijft op wat er echt gezegd wordt, met woordtijden, en meet de toonhoogte."""
import sys,json,os,numpy as np,soundfile as sf
sys.path.insert(0,'/home/user/ski-schnitzel-beelden/animatie-studio')
import voordracht
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
for f in sys.argv[1:]:
    x,hz=sf.read(f);q=voordracht.toonhoogte(x,hz);q=q[q>0]
    s,_=m.transcribe(np.interp(np.arange(0,len(x),hz/16000),np.arange(len(x)),x).astype(np.float32),language='de',word_timestamps=True,beam_size=5);W=[(w.start,w.end,w.word.strip(),w.probability) for y in s for w in y.words]
    json.dump(W,open(f[:-4]+'.w.json','w'),ensure_ascii=False)
    print(os.path.basename(f),f'{len(x)/hz:.1f}s toon {np.median(q):.0f}Hz spreiding {np.std(12*np.log2(q/np.median(q))):.1f} zeker {np.mean([w[3] for w in W]):.2f} piek {abs(x).max():.2f}|',' '.join(w[2] for w in W),flush=True)
