import sys,numpy as np,soundfile as sf; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
import klapgeluid as Kg; from jodel_t import *; from scipy.signal import butter,sosfilt,resample_poly
import warnings
H=48000; DUUR=14.2; n=int(DUUR*H); TP=10.5; t=np.arange(n)/H; g=np.random.default_rng(3)
droog=np.zeros(n)
def leg(x,t0,v=1.):
    x=resample_poly(x,2,1); i=int(t0*H); x=x[:max(0,n-i)]; droog[i:i+len(x)]+=x*v
x1,_=jodel(N1); x2,_=jodel(N2); rms=lambda x: np.sqrt((x[abs(x)>.02]**2).mean())
leg(x1,T0,.16/rms(x1)); leg(x2,T1,.16/rms(x2))
d,_=sf.read('tts/d1.wav'); leg(d,10.93,.20/rms(d)); x3,_=jodel([('ju',62,1.0),('di',71,1.0),('ju',74,3.2)],zaad=5); leg(x3,12.35,.16/rms(x3))
afst=np.interp(t,[0,2.1,6,8.9,10,10.5,11,12.3,14.2],[150,125,75,28,10,4,8,38,60])
lp=lambda x,f: sosfilt(butter(2,f/(H/2),output='sos'),x); hp=lambda x,f: sosfilt(butter(2,f/(H/2),'high',output='sos'),x)
ver=lp(droog,2600); w=np.clip((afst-15)/110,0,1); v=10**((-11.5*np.clip((afst-5)/130,0,1)**.7)/20)
y=(droog*(1-w)+ver*w)*v
echo=np.zeros(n)
for dt,a in ((.41,.20),(.78,.11),(1.17,.055)):                    # de bergkant antwoordt zachtjes, alleen als hij ver weg is
    k=int(dt*H); echo[k:]+=(ver*w*v)[:n-k]*a
y=y+lp(echo,1800)
wind=lp(g.standard_normal(n+H),420)[H:]*(.7+.3*np.sin(2*np.pi*.13*t+1)+.2*np.sin(2*np.pi*.31*t)); wind/=wind.std()
zoem=lp(hp(g.standard_normal(n+H),70),130)[H:]; zoem/=zoem.std()
ski=hp(lp(g.standard_normal(n),7000),1400); ski/=ski.std(); TJ=TP-1.62
bocht=.55+.45*np.abs(np.cos(np.pi*t/1.18))**1.5; ski=ski*bocht*np.where((t>2.1)&(t<TJ),1,0)*np.interp(afst,[4,20,60,125],[.05,.045,.014,.003]); k=np.ones(960)/960
los=Kg.spoor([[TJ-.03,'plof',.55],[TP-.38,'zoef',1.0,.75],[TP+1.12,'dof',.35]],DUUR)[:n]
los=np.r_[los,np.zeros(n-len(los))]
tot=y+wind*.010+zoem*.006+ski+los*.5
tot*=np.clip(t/.15,0,1)*np.clip((DUUR-t)/.6,0,1); sf.write('ruw.wav',tot/max(1,np.abs(tot).max()*1.02),H)
