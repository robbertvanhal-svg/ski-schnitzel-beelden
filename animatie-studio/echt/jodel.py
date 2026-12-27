"""Jodel uit losse klanken van de eigen stem van Onkel: WORLD houdt de klankkleur, wij geven de melodie. jodel(noten, tempo) -> (geluid, mondlijst)"""
import warnings;warnings.filterwarnings('ignore')
import numpy as np,soundfile as sf,pyworld as pw
from scipy.ndimage import gaussian_filter1d as gl
FP=.005; HZ=24000
# klank: bestand, begin, einde inzet, stabiel stuk van-tot, mond (oo, open, lach)
B=dict(jo=('a1',.09,.20,.24,.36,(.75,.2,0)),ho=('a1',.76,.86,.88,1.0,(.7,.3,0)),la=('f2',1.56,1.74,1.80,1.98,(0,.95,.2)),di=('f2',2.37,2.46,2.52,2.66,(0,.15,.9)),
       ri=('f2',2.66,2.76,2.86,3.06,(0,.2,.85)),ju=('a1',3.33,3.44,3.48,3.60,(1,.1,0)),oe=('f2',3.23,3.29,3.34,3.60,(.6,.45,0)))
A={}
def bron(f):
    if f not in A:
        x,h=sf.read(f'tts/{f}.wav'); assert h==HZ; x=x.astype(float); f0,t=pw.harvest(x,h,80,700,FP*1000); f0=pw.stonemask(x,f0,t,h)
        A[f]=(f0,pw.cheaptrick(x,f0,t,h),pw.d4c(x,f0,t,h))
    return A[f]
def jodel(N,tel=.178,zaad=1):
    """N: [(klank, midi of None, achtsten), ...]"""
    F,S,P,M=[],[],[],[]; g=np.random.default_rng(zaad); T=0.; rest=0.
    fr=np.arange(513)*HZ/2/512
    for k,(s,m,d) in enumerate(N):
        n=int(round((d*tel+rest)/FP)); rest+=d*tel-n*FP
        if m is None:
            F+=[0]*n; S+=[S[-1]*1e-5 if S else np.full(513,1e-12)]*n; P+=[np.ones(513)]*n; M.append((T,'',0)); T+=n*FP; continue
        f,a,b,c,e,mond=B[s]; f0,sp,ap=bron(f); ia,ib,ic,ie=(int(q/FP) for q in (a,b,c,e))
        L=ib-ia; kort=min(L,max(8,int(n*.42))); u=ia+np.linspace(0,L,kort,endpoint=False)
        r=n-kort; pp=np.abs((np.arange(r)*.6)%(2*(ie-ic))-(ie-ic)); i=np.round(np.r_[u,ie-pp]).astype(int); vast=[j for j in range(ic,ie) if f0[j]>0 and ap[j,60]<.6] or [min(range(ic,ie),key=lambda j:ap[j,60])]
        i[kort:]=[min(vast,key=lambda j:abs(j-q)) for q in i[kort:]]
        sq,aq=np.log(sp[i]+1e-14),ap[i].copy(); st=np.log(sp[vast].mean(0)+1e-14)
        w=np.clip((np.arange(n)-kort*.8)/8,0,1)[:,None]; sq=sq*(1-.8*w)+st*.8*w; aq=aq*(1-w)+np.minimum(aq,np.interp(fr,[0,1500,4000,8000,12000],[.02,.06,.22,.5,.8]))*w
        hz=440*2**((m-69)/12); kop=m>=66
        v=np.full(n,hz); t=np.arange(n)*FP; lang=np.clip((t-.20)/.15,0,1)
        v*=2**((34*lang*np.sin(2*np.pi*5.7*t+.5)+g.normal(0,5)+gl(g.normal(0,14,n),6))/1200)
        if k==0 or N[k-1][1] is None: v*=2**(-3.2*np.exp(-t/.035)/12)                      # van onderen inzetten
        if kop:                                                                             # kopstem: grondtoon sterk, boventonen zachter
            sq-= .23*np.maximum(0,np.log2(np.maximum(fr,1)/(1.6*hz)))*4.2; aq=np.clip(aq*1.25+.01,0,1)
        en=np.log((np.exp(sq)[:, :200]).sum(1)); doel=np.log((np.exp(st)[:200]).sum()); eind=en[-min(20,n):].mean()
        sq+= ( (0. if kop else -.35) - eind + 0 )                                          # overal even sterk
        aan=np.ones(n); q=min(10,n//4); aan[:q]=np.linspace(.35,1,q)**1; 
        if k+1==len(N) or N[k+1][1] is None: z=min(n//2,24); aan[-z:]*=np.cos(np.linspace(0,np.pi/2,z))**1.5+1e-3
        else: aan[-5:]*=np.linspace(1,.6,5)
        F+=list(v); S+=list(np.exp(sq)*aan[:,None]**2); P+=list(aq); M.append((T,mond,m)); T+=n*FP
    F=np.array(F);S=np.array(S);P=np.array(P)
    on=F>0; lf=np.where(on,np.log(np.maximum(F,1)),0); y=lf.copy()
    for i in np.where(on[1:]&on[:-1]&(abs(np.diff(lf))>.02))[0]:                            # de knik tussen borst- en kopstem duurt ~25 ms
        a,b=max(0,i-2),min(len(y),i+4); y[a:b]=np.linspace(lf[a],lf[b-1],b-a)
    F=np.where(on,np.exp(y),0); S=np.exp(gl(np.log(S+1e-14),1.2,axis=0))
    x=pw.synthesize(F,np.ascontiguousarray(S),np.ascontiguousarray(np.clip(P,1e-4,1-1e-4)),HZ,FP*1000)
    return x/np.abs(x).max()*.8,M
G3,A3,B3,C4,D4,E4,Fs4,G4,A4,B4,C5,D5,E5=55,57,59,60,62,64,66,67,69,71,72,74,76
JUCH=[('ju',D4,1.2),('di',B4,1.2),('ju',D5,3.6),(None,None,2.0)]
A1=[('ho',G3,1),('la',B3,1),('ri',D4,1),('di',B4,3), ('ho',D4,1),('la',B3,1),('ri',D4,1),('di',G4,3),
    ('ho',A3,1),('la',C4,1),('ri',D4,1),('di',A4,1),('ri',Fs4,1),('di',A4,1), ('jo',B3,1),('oe',G4,4),(None,None,1)]
A2=[('ho',G3,1),('la',B3,1),('ri',D4,1),('di',B4,3), ('ho',C4,1),('la',E4,1),('ri',C4,1),('di',C5,3),
    ('ri',B4,1),('di',D5,1),('ri',B4,1),('di',A4,1),('ri',Fs4,1),('di',A4,1), ('ho',D4,1),('ju',G4,5)]
if __name__=='__main__':
    x,M=jodel(JUCH+A1+A2); sf.write('jodel.wav',x,HZ); print(len(x)/HZ); np.save('jodel_mond.npy',np.array(M,dtype=object),allow_pickle=True)
    f0,t=pw.harvest(x,HZ,80,900); u=[]
    for a,_,m in M:
        if m: i=int((a+.10)/.005); v=f0[i:i+8]; v=v[v>0]; u.append(round(12*np.log2(np.median(v)/440)+69-m,2) if len(v) else None)
    print('afwijking in halve tonen',u)
    d,_=sf.read('tts/d1.wav'); f0,t=pw.harvest(d.astype(float),HZ,80,500); print('tschuss toon',np.median(f0[f0>0]),len(d)/HZ)
