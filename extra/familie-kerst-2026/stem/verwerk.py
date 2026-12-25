"""ruw -> stem/: stilte weg, even luid, mp3 en woordtijden."""
import json,subprocess,sys,re,numpy as np,soundfile as sf
uit='/home/user/ski-schnitzel-beelden/extra/familie-kerst-2026/stem/'
G=json.load(open('gekozen.json'));Z=json.load(open('/home/user/ski-schnitzel-beelden/extra/familie-kerst-2026/zinnen.json'));T={z['id']:z['de'] for z in Z}
for n in list(T)+[a+'-'+b for a in ('16','17') for b in ('resi','poldi','wastl')]:
    f=f"ruw/z{n}-{G.get(n,1)}";x,hz=sf.read(f+'.wav');W=json.load(open(f+'.w.json'))
    l=np.flatnonzero(abs(x)>.012);a=max(0,l[0]-int(.02*hz));b=min(len(x),l[-1]+int(.12*hz));x=x[a:b];d=a/hz
    m=re.sub('[^\\wäöüß ]','',T.get(n,T['16'] if n[:2]=='16' else 'Tschüss!')).split()
    U=[[max(0,round(s-d,3)),round(min(e-d,len(x)/hz)-max(0,s-d),3)] for s,e,*_ in W]
    if len(U)!=len(m): print('AANTAL',n,len(U),len(m),[w[2] for w in W]);sys.exit(1)
    U=[u+[w] for u,w in zip(U,m)]
    n_=int(.4*hz);r=np.sqrt(np.convolve(x**2,np.ones(n_)/n_,'same')).max();x=x*(.16 if '-' not in n else .10)/r
    x=np.tanh(x/.9)*.9 if abs(x).max()>.9 else x
    x[-int(.03*hz):]*=np.linspace(1,0,int(.03*hz))
    sf.write('/tmp/film/x.wav',x,hz);subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/film/x.wav','-ar','44100','-ac','1','-b:a','192k',uit+n+'.mp3'],check=True)
    json.dump(U,open(uit+n+'.json','w'),ensure_ascii=False);print(n,round(len(x)/hz,2),U[0],U[-1],'gaten',[u[2] for u in U if u[1]<.04])
