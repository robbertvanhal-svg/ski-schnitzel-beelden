"""Onkel Wiener in een echt filmpje. python echt.py uit.mp4  |  python echt.py still t t t"""
import sys,os,json,hashlib,math,subprocess
S_=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path[:0]=[S_]
import cv2,numpy as np
import beweging as Bw,skien as Sk,val as Vl,houdingen as Hd,groep as Gr,maak as Mk
FPS=30
for m in (Sk,Vl,Gr): m.FPS=FPS
M_=__import__('os').environ.get('ECHT_MAP','.')+'/'; f0=1048.86; START,DUUR=1.0,14.2; MAAT=1.5; W,H=1080,1920
D=dict(np.load(M_+'cam.npz')); G_=dict(np.load(M_+'grond.npz')); CAM,ROT=D['C'],D['R']
KAM=146.; REF=170.; TP=10.5                                    # KAM = de top waar hij overheen komt; TP = filmtijd waarop hij onder de lift is
def h2(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float); yy=np.minimum(y,KAM)
    z=cv2.remap(G_['H'].astype(np.float32),((yy-G_['Y'][0])*2).astype(np.float32).reshape(-1,1),((x-G_['X'][0])*2).astype(np.float32).reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) if 0 else None
    fy=np.clip((yy-G_['Y'][0])*2,0,len(G_['Y'])-1.001); fx=np.clip((x-G_['X'][0])*2,0,len(G_['X'])-1.001); i,j=fy.astype(int),fx.astype(int); a,b=fy-i,fx-j; Hh=G_['H']
    return (Hh[i,j]*(1-a)*(1-b)+Hh[i+1,j]*a*(1-b)+Hh[i,j+1]*(1-a)*b+Hh[i+1,j+1]*a*b)-.30*np.maximum(0,y-KAM)
class Helling:
    s={}
    def midden(self,y): return float(np.interp(REF-y,[40,62,80,100,125,KAM,170],[.5,.5,.8,1.1,1.9,3.5,3.9]))
    def hoogte(self,y):
        if np.ndim(y): return np.array([self.hoogte(q) for q in np.ravel(y)]).reshape(np.shape(y))
        return float(h2(self.midden(y),REF-y))
    def schuin(self,y): return (self.hoogte(y+.6)-self.hoogte(y-.6))/1.2           # negatief = omlaag, net als in piste.py
HL=Helling()
# schuin(y) in skien.py: hoeveel de sneeuw per meter zakt naar het dal toe
cam=lambda t: min(len(CAM)-1,int(round((t+START)*FPS)))
yp=REF-CAM[cam(TP)][1]                                          # hier passeren ze elkaar
VL=1.62; TJ=TP-VL; VY=11.; V0=10.2
sk=dict(van=[-1.1,0],snelheid=V0,bocht=1.18,hoek=29,wolk=.9,los=TJ,sprong=TJ,diep=1.)
def baan(): return Sk.Baan(sk,DUUR,HL,MAAT)
b=baan(); k=b._i(int(TJ*FPS)); sk['van']=[sk['van'][0],sk['van'][1]+(yp-VY*VL)-b.K['y'][k]]; b=baan(); k=b._i(int(TJ*FPS)); sk['van'][1]+=(yp-VY*VL)-b.K['y'][k]; b=baan(); k=b._i(int(TJ*FPS))
xj,yj=b.K['x'][k],b.K['y'][k]; print('sprong op X',round(xj,2),'Y',REF-yj,'onder de lift op Y',REF-yp,'camera hoog',CAM[cam(TP)][2]-h2(1.5,REF-yp)); 
i=[q for q in range(0,int(TJ*FPS)) if REF-b.K['y'][b._i(q)]<KAM]; print('komt over de top op film-t',i[0]/FPS)
TOP=7.3; UP=1.18; g_=2*TOP/UP**2; ts=[TJ+q/30 for q in range(int(2.7*30))]
zj=HL.hoogte(yj); L=lambda *a: dict(lijn=[list(q) for q in a])
zv=L(*[(t,zj+(HL.hoogte(yj+VY*VL)-zj)*min(1,(t-TJ)/VL)+g_*UP*(t-TJ)-.5*g_*(t-TJ)**2) for t in ts])
hoogtegraad=lambda u: float(Hd.zacht(u))
SK=dict(ski=1); STREK=dict(SK,L=[.56,-.34,1.18],R=[-.56,-.34,1.18],vL=[.135,.02,.17],vR=[-.135,.02,.17],romp=[6,0,0],hoofd=[-14,0,0],heup=[0,-.10,.02],sL=[30,16,0],sR=[30,-16,0],rek=1.05)
HEL=math.degrees(math.atan(-HL.schuin(yj))); print('helling bij de sprong',round(HEL)); HURK=dict(SK,L=[.52,-.42,1.00],R=[-.52,-.42,1.00],vL=[.16,-.16,.50],vR=[-.16,-.16,.50],rL=[3,0,0],rR=[3,0,0],romp=[26,0,0],hoofd=[-24,0,16],heup=[0,.02,-.02],sL=[62,16,0],sR=[62,-16,0])
WUIF=lambda a: dict(SK,L=[.52,-.30,1.02],R=[-.50+.07*a,-.26,1.45],vL=[.20,-.14,.43],vR=[-.15,.02,.33],rL=[2,0,0],rR=[8,0,0],hoofd=[-22,4*a,0],romp=[8,-3,0],sL=[48,16,0],sR=[20,-14,0])
U_=[0,.12,.25,.4,.55,.7,.82,.92,1.]
dan=dict(van=TJ,spil=.9*MAAT,x=L((TJ,xj),(TP-.5,.55),(TP,.7),(TP+1.4,.8)),y=L((TJ,yj),(TJ+2.7,yj+VY*2.7)),zvast=zv,
  rz=L((TJ-.01,0),(TJ,0),*[(TJ+.86*u,360*(u-.10*math.sin(2*math.pi*u)/math.pi)) for u in U_[1:]],(TJ+2.7,360)),rx=L((TJ,HEL),(TJ+.45,7),(TP-.3,9),(TJ+2.6,HEL)),ry=L((TJ,0),(TJ+.20,14),(TJ+.60,12),(TJ+.95,-5),(TP,4)),
  slap=.35,houding=[[0,STREK],[TJ+.10,dict(HURK,**{'in':.22})]]+[[TJ+.80+.17*q,dict(WUIF(1 if q%2 else -1),**{'in':.22 if q==0 else .17})] for q in range(8)])
laag=dict(leden=dict(onkel=dict(uitrusting='ski',skien=sk,dan=dan)),stuif=[dict(t=TJ-.06,duur=.12,volg='onkel',punt=.05,v=[0,2.5,1.9],sprei=2.1,maat=.85,n=50,leven=.7)])
class Groep(Gr.Groep):
    def __init__(s,l,duur,mond):
        s.l,s.duur,s.mond,s.C,s.sim,s.piste=l['leden'],duur,lambda m,p,t:p,{},{},HL
        s.baan={'onkel':b}; s.water=None; s.stuif=Gr.Stuif(l['stuif'],s)
GR=Groep(laag,DUUR,None)
import jodel_t; MOND=jodel_t.mond()
def mond(t):
    a=[m for m in MOND if m[0]<=t]
    if not a: return (0,.1,.8)
    u=min(1,(t-a[-1][0])/.07); v=np.array(a[-1][1] or (0,.1,.7),float); w=np.array(a[-2][1] or (0,.1,.7),float) if len(a)>1 else v
    return tuple(round(float(q),2) for q in w+(v-w)*u)
B2=np.diag([1.,-1.,1.])                                         # model-as y wijst van de kijker af: wereld(X, vooruit, op) -> (x, REF.., z)
_MC={}
def _recht(i):                                                   # hoeveel de ski in de lengte nog moet kantelen om overal op de echte sneeuw te liggen
    A=b.matrix(b._i(i)); f=-A[:3,1]; P=A[:3,3]+A[:3,0]*(Sk.BREED*MAAT*(-1 if b.K['leun'][b._i(i)]>0 else 1)); q=P[:2]+(0,REF)
    v,a=q+f[:2]*1.0,q-f[:2]*.75; return math.atan2(float(h2(*v)-h2(*a)),1.75*np.hypot(f[0],f[1]))-math.atan2(f[2],np.hypot(f[0],f[1]))
def matrix(i):                                                   # figuur -> wereld (X rechts, Y vooruit, Z op)
    A=GR.plek('onkel',i).copy(); t=i/FPS
    if t<TJ:
        x,y=A[0,3],REF+A[1,3]; A[2,3]+=float(h2(x,y))-HL.hoogte(-A[1,3])
        if i not in _MC: _MC[i]=float(np.mean([_recht(max(0,i+q)) for q in range(-3,4)]))
        f=-A[:3,1]; f=np.array([f[0],f[1],0])/np.hypot(f[0],f[1]); as_=np.cross(f,(0,0,1)); w=_MC[i]; X=np.array([[0,-as_[2],as_[1]],[as_[2],0,-as_[0]],[-as_[1],as_[0],0]]); R_=np.eye(3)+math.sin(w)*X+(1-math.cos(w))*X@X; A[:3,:3]=R_@A[:3,:3]
    A[1,3]+=REF
    return A@np.diag([MAAT,MAAT,MAAT,1.])
CACHE=M_+'cache'; os.makedirs(CACHE,exist_ok=True)
def opdracht(t):
    i=int(round(t*FPS)); A=matrix(i); n=cam(t); C=CAM[n]; P=(A@np.array([0,0,.85,1]))[:3]; d=np.linalg.norm(P-C)
    if (ROT[n]@(P-C))[2]<1.2 or P[1]>KAM+9: return None
    H_=dict(GR.houding('onkel',i))
    if t>TJ+.7:                                                                                       # zwaaien: hand naast het hoofd, elleboog gebogen
        r_=Hd.veilige_armen(GR.ruw('onkel',i)); w=float(Hd.zacht((t-TJ-.7)/.25))
        for k in 'LR': H_[k]=tuple(a+(b_-a)*w for a,b_ in zip(H_[k],r_[k]))
    p={k:Gr._rond(v) for k,v in sorted(H_.items())}
    if t<TJ and any(m[0]<=t for m in MOND): p['verr']=.5
    p['mond']=mond(t); dv=min(d,22.); oog=P+(C-P)*dv/d; px=f0*1.5*zoom(t)[0]*3.6*MAAT/d                   # hoogte van het vak (3,6 m figuur) in beeldpunten
    m=int(np.clip(px*1.25,420,1500))//2*2
    o=dict(houding=p,uitrusting='ski',M=[[round(float(q),4) for q in r] for r in A],oog=[float(oog[0]),-float(oog[1]),float(oog[2])],doel=[float(P[0]),-float(P[1]),float(P[2])],hoogte=round(3.6*MAAT*1.02,3),W=m,H=m,lijn=round(.62*m/900,3),samples=SAMP,v=13)
    o['oog'],o['doel']=Gr._rond(o['oog']),Gr._rond(o['doel'])
    o['uit']=os.path.join(CACHE,hashlib.sha1(json.dumps(o,sort_keys=True).encode()).hexdigest()[:20]); return o
SAMP=12
_Z={}
def zoom(t):
    """Als een telefoon die op hem inzoomt en hem volgt."""
    if not _Z:
        T=np.arange(0,DUUR+.1,1/FPS); u=lambda a,b_: np.array([float(Hd.zacht((q-a)/(b_-a))) for q in T]); Q=[]
        for q in T:
            A=matrix(int(round(min(q,TJ)*FPS))); P=A[:3,3]+(0,0,1.2)
            if P[1]>KAM: P=np.array([3.5,KAM,float(h2(3.5,KAM))+1.0])
            c=pr(P,cam(q)); Q.append((c[0][0],c[1][0]))
        from scipy.ndimage import gaussian_filter1d as gf
        Q=gf(np.array(Q),9,axis=0); _Z['z']=1+2.2*u(.5,1.6)*(1-u(5.0,8.5)); _Z['q']=Q
    i=min(len(_Z['z'])-1,int(round(t*FPS))); return (float(_Z['z'][i]),*map(float,_Z['q'][i]))
def plaat(t,F):
    """Beeld van het echte filmpje, met de ingezoomde uitsnede; geeft ook de afbeelding bronpunt -> uitvoerpunt."""
    z,cx,cy=zoom(t); b,h=720/z,1280/z; x0=np.clip(cx-b/2,0,720-b); y0=np.clip(cy-h*.44,0,1280-h)
    s=1.5*z; T=np.float32([[s,0,-x0*s],[0,s,-y0*s]])
    return cv2.warpAffine(F,T,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),s,x0,y0
def pr(X,n): c=(np.atleast_2d(X)-CAM[n])@ROT[n].T; return f0*c[:,0]/np.maximum(c[:,2],.05)+360,f0*c[:,1]/np.maximum(c[:,2],.05)+640,c[:,2]
rg=np.random.default_rng(4); RAF=cv2.GaussianBlur(rg.standard_normal((H//2,W//2)).astype(np.float32),(0,0),9); RAF/=RAF.std(); RAF2=cv2.GaussianBlur(rg.standard_normal((H//2,W//2)).astype(np.float32),(0,0),3); RAF+=.6*RAF2/RAF2.std()
vorige={}
def beeld(t,F):
    n=cam(t); fr,s,x0,y0=plaat(t,F); fr=fr.astype(np.float32); K=lambda u,v:((u-x0)*s,(v-y0)*s)
    lum=cv2.GaussianBlur(cv2.cvtColor(np.clip(fr,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY),(0,0),.8).astype(np.float32)
    # --- sporen in de sneeuw
    spoor=np.zeros((H,W),np.float32); rand=np.zeros((H,W),np.float32); C=CAM[n]
    for px,py,di,br,_ in b.sporen(min(t,TJ)):
        Y=REF-py; g=(Y<KAM-.3)&(Y>C[1]+3); px,Y,di,br=px[g],Y[g],di[g],br[g]
        if len(Y)<3: continue
        u,v,d=pr(np.c_[px,Y,h2(px,Y)],n); u,v=K(u,v)
        for q in range(0,len(u)-1):
            if v[q]>H+60 or d[q]<2: continue
            dik=max(1.,(.07+br[q]*.22)*MAAT*f0*s/d[q]); sterk=min(1.,(.07+br[q]*.22)*MAAT*f0*s/d[q])*float(di[q])
            a,b_=(int(u[q]*16),int(v[q]*16)),(int(u[q+1]*16),int(v[q+1]*16))
            cv2.line(spoor,a,b_,sterk,int(round(dik)),cv2.LINE_AA,4); o=int(max(1,dik*.55)*16); cv2.line(rand,(a[0]-o,a[1]+o//3),(b_[0]-o,b_[1]+o//3),sterk*.8,max(1,int(dik*.4)),cv2.LINE_AA,4)
    sn=np.clip((lum-135)/25,0,1)                                                                     # alleen op sneeuw
    ruw=np.clip(.62+.30*cv2.resize(RAF,(W,H)),.1,1.); spoor,rand=(cv2.GaussianBlur(q,(0,0),.7*s)*sn*ruw for q in (spoor,rand))
    fr*=1-spoor[...,None]*np.array((.10,.135,.16),np.float32); fr+=rand[...,None]*9
    o=opdracht(t); schaduw=None
    fig=np.zeros((H,W,4),np.float32); diep=1e6
    if o and os.path.exists(o['uit']+'.json'):
        inf=json.load(open(o['uit']+'.json'))
        if inf:
            a=cv2.imread(o['uit']+'.png',-1).astype(np.float32); zz=cv2.imread(o['uit']+'.z.png',-1).astype(np.float32)/2000
            a[...,:3]*=a[...,3:]/255
            Bv,oog,fv=Gr.camera(o); oog=oog.copy(); Bv=Bv.copy()                                      # Gr.camera draait y om: precies onze wereld
            P=np.array(o['doel'])*(1,-1,1); d=np.linalg.norm(P-C); dv=np.linalg.norm(P-oog); diep=d; m=o['W']
            # virtuele camera -> echte camera (zelfde richting, andere draai): homografie
            Kv=np.array([[fv,0,m/2],[0,fv,m/2],[0,0,1.]])@np.diag([1,1,1.]); sch=np.diag([dv/d,dv/d,1.])
            Kr=np.array([[f0*s,0,(360-x0)*s],[0,f0*s,(640-y0)*s],[0,0,1.]])
            Hm=Kr@ROT[n]@Bv.T@sch@np.linalg.inv(Kv)@np.array([[1,0,inf['x0']],[0,1,inf['y0']],[0,0,1.]])
            schaal=f0*s*dv/d/fv
            if schaal<.8: a=cv2.GaussianBlur(a,(0,0),.42/schaal)
            fig=cv2.warpPerspective(a,Hm,(W,H),flags=cv2.INTER_LINEAR)
            # schaduw: elk punt recht naar beneden op de sneeuw
            yy,xx=np.mgrid[0:zz.shape[0]:3,0:zz.shape[1]:3]; q=zz[::3,::3]; g=q>0; q=q[g]; X=oog[:,None]+q*((xx[g]+inf['x0']-m/2)/fv*Bv[0][:,None]+(yy[g]+inf['y0']-m/2)/fv*Bv[1][:,None]+Bv[2][:,None])
            gr=h2(X[0],X[1]); hg=np.maximum(0,X[2]-gr); u,v,dd=pr(np.c_[X[0],X[1],gr],n); u,v=K(u,v); sc=np.zeros((H//4,W//4),np.float32); iu,iv=(u/4).astype(int),(v/4).astype(int); ok=(iu>=0)&(iv>=0)&(iu<W//4)&(iv<H//4)&(X[1]<KAM)
            sc[iv[ok],iu[ok]]=1; straal=f0*s/d/4; hoog=float(np.median(hg)) if len(hg) else 0; hoog=max(0,hoog-1.0)
            kk=max(3,int(.10*straal))|1; sc=cv2.morphologyEx(sc,cv2.MORPH_CLOSE,np.ones((kk,kk))); sc=cv2.GaussianBlur(sc,(0,0),max(.7,(.10+.16*hoog)*straal)); schaduw=cv2.resize(sc,(W,H))*(.46/(1+.30*hoog))
    if schaduw is not None: fr*=1-schaduw[...,None]*sn[...,None]*np.array((.62,.76,.84),np.float32)
    # --- Onkel in het licht van een grijze dag
    al=fig[...,3:]/255; kl=fig[...,:3]
    g=(kl@np.array((.114,.587,.299),np.float32))[...,None]; kl=g+(kl-g)*.90; kl=kl*np.array((.93,.885,.855),np.float32)+al*np.array((9,7,6),np.float32)
    nev=float(np.clip((diep-25)/260,0,.30)); kl=kl*(1-nev)+al*np.array((176,166,158),np.float32)*nev
    fig=np.dstack([kl,al*255]); Yo=None
    if o:
        A=matrix(int(round(t*FPS))); Yo=A[1,3]
        if Yo>KAM:                                                                                    # nog achter de top
            u,v,_=pr(np.array([[A[0,3],KAM,float(h2(A[0,3],KAM))]]),n); _,kv=K(u,v); m=np.clip(kv[0]+1-np.arange(H,dtype=np.float32),0,1); fig*=m[:,None,None]
        if Yo>CAM[n][1]+62:                                                                           # de stoel van de lift hangt dichterbij: die blijft voor hem
            xa,xb=((q-x0)*s for q in (336,404)); xx=np.arange(W,dtype=np.float32); vak=np.clip((xx-xa)/6,0,1)*np.clip((xb-xx)/6,0,1)
            u,v,_=pr(np.array([[A[0,3],min(Yo,KAM),float(h2(A[0,3],min(Yo,KAM)))]]),n); _,kv=K(u,v); vv=np.clip((kv[0]+2-np.arange(H,dtype=np.float32))/4,0,1)
            fig*=(1-np.clip((138-lum)/26,0,1)*vak[None]*vv[:,None])[...,None]
        c=pr((A@np.array([0,0,.85,1]))[:3],n); c=np.array(K(c[0][0],c[1][0])); A2=matrix(int(round(t*FPS))-1); c2=pr((A2@np.array([0,0,.85,1]))[:3],n); c2=np.array(K(c2[0][0],c2[1][0])); dl=(c-c2)*.42; l=np.linalg.norm(dl)
        if l>2.5:
            l=min(l,70); r=int(l/2)+2; ker=np.zeros((2*r+1,2*r+1),np.float32); e=dl/np.linalg.norm(dl)*l/2; cv2.line(ker,(int((r-e[0])*16),int((r-e[1])*16)),(int((r+e[0])*16),int((r+e[1])*16)),1.,1,cv2.LINE_AA,4); fig=cv2.filter2D(fig,-1,ker/ker.sum())
    fig=cv2.GaussianBlur(fig,(0,0),.42*s)
    fr=fr*(1-fig[...,3:]/255)+fig[...,:3]
    # --- opspattende sneeuw
    Q=np.concatenate([b.sneeuw(t),GR.stuif.sneeuw(t)]) if t<TP+1 else np.zeros((0,6)); Q=Q[(REF+Q[:,1]<KAM)] if len(Q) else Q
    if len(Q):
        u,v,d=pr(np.c_[Q[:,0],REF+Q[:,1],Q[:,2]+(h2(Q[:,0],REF+Q[:,1])-HL.hoogte(-Q[:,1]))],n); u,v=K(u,v); A_=np.zeros((H//2,W//2),np.float32); vl=np.zeros((H,W),np.float32)
        voor=fig[...,3]/255
        for i in np.where(d>1.5)[0]:
            R=Q[i,3]*MAAT*f0*s/d[i]
            if Q[i,5]==0:
                R=max(R/2,.7); x,y=u[i]/2,v[i]/2; m=2*R+1; a0,b0,c0,e0=int(max(0,x-m)),int(max(0,y-m)),int(min(W//2,x+m+1)),int(min(H//2,y+m+1))
                if c0<=a0 or e0<=b0: continue
                A_[b0:e0,a0:c0]+=Q[i,4]*min(.55,.10+R*.03)*np.exp(-1.5*(((np.arange(a0,c0)-x)/R)**2+(((np.arange(b0,e0)-y)/R)**2)[:,None]))
            elif 0<=u[i]<W and 0<=v[i]<H and R>.35: cv2.circle(vl,(int(u[i]*16),int(v[i]*16)),int(max(R*.62,.6)*16),min(1.,R*.7),-1,cv2.LINE_AA,4)
        A_*=np.clip(1+.38*np.roll(RAF,(int(t*23),int(t*11)),(0,1)),.15,2); st=max(2,int(3*s)); lt=np.clip((A_-np.roll(np.roll(A_,st,0),st//2,1))/(.25+A_),-1,1)
        op=cv2.resize(1-np.exp(-1.35*A_),(W,H)); u_=cv2.resize(np.clip(.62+.55*lt,0,1),(W,H))[...,None]; kl=np.array((196,187,180),np.float32)*(1-u_)+np.array((231,226,222),np.float32)*u_
        op=(op*(1-.72*voor*cv2.GaussianBlur((np.arange(H)[:,None]<(K(*[q[0] for q in pr(matrix(int(round(t*FPS)))[:3,3]+np.array([0,0,.75]),n)[:2]])[1])).astype(np.float32)*np.ones((1,W),np.float32),(0,0),6)))[...,None]*.93
        fr=fr*(1-op)+kl*op; vl=cv2.GaussianBlur(vl,(0,0),.55*s)[...,None]*.75; fr=fr*(1-vl)+np.array((238,234,231),np.float32)*vl
        kor=0
    al=np.clip(fig[...,3:]/255,0,1); fr+=al*rg.normal(0,2.2,(H,W,1)).astype(np.float32)                 # zelfde korrel als de telefoon
    return fr
def ondertitel(fr,t):
    if t>=TS and t<TS+1.5:
        from PIL import Image
        k='tekst'
        if k not in vorige:
            sp=dict(); from PIL import ImageDraw,ImageFont
            im=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(im); ft=ImageFont.truetype(LET,64); dr.text((W/2,H*.80),'Tschüss!',font=ft,fill=(255,250,238,255),anchor='mm',stroke_width=5,stroke_fill=(52,34,24,255)); q=np.array(im).astype(np.float32); vorige[k]=q[...,[2,1,0,3]]
        q=vorige[k]; a=q[...,3:]/255*min(1,(t-TS)/.12,(TS+1.5-t)/.2); fr=fr*(1-a)+q[...,:3]*a
    return fr
TS=TP+.45
import teken as Tk
LET=os.path.join(Tk.FONTS,Tk.GOTISCH)
def bron(van,n):
    r=subprocess.run(['ffmpeg','-v','error','-i',M_+'bron.mp4','-vf','fps=30','-ss',f'{van:.4f}','-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,1280,720,3)
if __name__=='__main__':
    if sys.argv[1]=='still':
        T=[float(q) for q in sys.argv[2:]]; Mk.render_onkel([o for o in map(opdracht,T) if o],4); al=bron(0,632)
        for t in T: cv2.imwrite(M_+f'st_{t}.jpg',np.clip(ondertitel(beeld(t,al[cam(t)]),t),0,255).astype(np.uint8))
    else:
        N=int(DUUR*FPS); Mk.render_onkel([o for o in (opdracht(i/FPS) for i in range(N)) if o],4)
        al=bron(0,632); from multiprocessing import Pool
        def een(i): cv2.setNumThreads(1); return np.clip(ondertitel(beeld(i/FPS,al[cam(i/FPS)]),i/FPS),0,255).astype(np.uint8).tobytes()
        P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',M_+'geluid.wav','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
        import multiprocessing as mp
        with mp.get_context('fork').Pool(4) as p:
            for q in p.imap(een,range(N),4): P.stdin.write(q)
        P.stdin.close(); P.wait()
