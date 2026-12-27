from meet import *
i=np.arange(0,int(DUUR*FPS),3); T=(i/FPS).round(2).tolist(); k=[b._i(int(q)) for q in i]
P=np.array([matrix(int(q))[:3,3] for q in i]); C=np.array([CAM[cam(q/FPS)] for q in i]); L=lambda v:[[a,round(float(c),2)] for a,c in zip(T,v)]
json.dump(dict(duur=DUUR,start=START,afstand=L(np.linalg.norm(P-C,axis=1)),vaart=L(b.K['v'][k]),druk=L(np.clip(np.abs(b.K['leun'][k])/.5,0,1)),juch=[12.7],zeg=[dict(t=2.1,wav='tts/g3.wav',nl='Hallo! Gaan we samen?'),dict(t=9.3,wav='tts/h2.wav',nl='Wat ski jij goed!\nHeel sterk!'),dict(t=16.7,wav='tts/d1.wav',nl='Tschüss!')]),open('regels.json','w'))
