"""Ontwerpt per gezinslid een eigen stem uit een beschrijving (Qwen3-TTS VoiceDesign): er wordt niemand nagedaan."""
import sys,os,time,torch,numpy as np,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
B='Close, dry studio recording without echo. Natural, spontaneous human speech with small pauses and breaths, never like an announcer. '
S={'resi':('Austrian woman in her late thirties with a gentle Austrian accent. Warm, clear, medium-pitched voice, confident and quick-witted. She teases her husband with a dry sense of humour and a smile you can hear.',
 'Grüß euch! Ich bin die Resi. Mein Mann steht schon wieder in der Küche und klopft Schnitzel, und ich hab inzwischen die Ski gewachst. Morgen geht es auf den Berg, und dann schauen wir einmal, wer zuerst unten ist!'),
'poldi':('Austrian teenage boy, about fifteen years old, with a light Austrian accent. Young, bright, clear male voice. Enthusiastic, talkative and cheerful, a bit proud of himself, he laughs easily.',
 'Servus, ich bin der Poldi! Heute hat es die ganze Nacht geschneit, und ich will unbedingt als Erster auf die Piste. Der Papa sucht noch seinen Hut, aber ich steh schon längst bei der Gondel!'),
'wastl':('Austrian boy, about twelve years old, with a light Austrian accent. Light, youthful boy voice, calm and dry. Mischievous, he speaks slowly in short sentences with a deadpan little joke at the end.',
 'Ich bin der Wastl. Mein Bruder redet immer sehr viel. Ich esse lieber. Zum Skifahren nehme ich eine Breze mit, und für den Lift noch eine. Man weiß ja nie, wie lang das dauert.')}
if __name__=='__main__':
    m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign',device_map='cpu',dtype=torch.float32)
    for n in S:
        for z in (21,22):
            torch.manual_seed(z);t=time.time();w,hz=m.generate_voice_design(text=S[n][1],language='German',instruct=B+S[n][0],max_new_tokens=400)
            x=np.asarray(w[0],np.float64);sf.write(f'/tmp/film/ruw/{n}-{z}.wav',x,hz);open(f'/tmp/film/ruw/{n}.txt','w').write(S[n][1]);print(n,z,round(len(x)/hz,1),round(time.time()-t),flush=True)
