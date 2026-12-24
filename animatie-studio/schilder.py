"""Maakt van een ruwe 3D-weergave (EXR met lagen) een tekening met inktlijn, verfvlakken en papier."""
import sys,cv2,numpy as np,OpenEXR
rng=np.random.default_rng(4)
def lees(n,pad=''):
    d={}
    for p in OpenEXR.File(f'{pad}{n}.exr').parts:
        for k,c in p.channels.items():d[k.replace('ViewLayer.','')]=np.array(c.pixels,dtype=np.float32)
    return d
def srgb(x):x=np.clip(x,0,None);return np.where(x<.0031308,12.92*x,1.055*np.power(np.maximum(x,1e-9),1/2.4)-.055)
def ruis(h,w,s,a=1.,sx=None):
    n=rng.standard_normal((max(2,int(h/s)+2),max(2,int(w/(sx or s))+2))).astype(np.float32);n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);return n/n.std()*a
def kuwahara(im,r):
    im=im.astype(np.float32);g=im.mean(2);k=(r+1,r+1);H,W=g.shape;best=np.full((H,W),1e9,np.float32);out=im.copy()
    for ax in(0,r):
        for ay in(0,r):
            m=cv2.blur(im,k,anchor=(ax,ay));v=cv2.blur(g*g,k,anchor=(ax,ay))-cv2.blur(g,k,anchor=(ax,ay))**2;q=v<best;best=np.where(q,v,best);out[q]=m[q]
    return out
def stap(x,a,b):u=np.clip((x-a)/(b-a),0,1);return u*u*(3-2*u)
def macht(x,p):return cv2.pow(x,p).reshape(x.shape)
def srgb32(x):x=np.maximum(x,0);return np.where(x<.0031308,12.92*x,1.055*macht(np.maximum(x,1e-9),1/2.4)-.055)
def kuwahara_vlak(im,r,yy,xx):
    """Als kuwahara, maar alleen voor de pixels (yy,xx) en met één keer vervagen: de vier hoeken zijn hetzelfde vervaagde beeld, verschoven."""
    g=im.mean(2);k=(r+1,r+1);nul=dict(anchor=(0,0),borderType=cv2.BORDER_CONSTANT)
    P=lambda x:cv2.copyMakeBorder(x,r,0,r,0,cv2.BORDER_CONSTANT)
    m=cv2.blur(P(im),k,**nul);v=cv2.blur(P(g*g),k,**nul)-cv2.blur(P(g),k,**nul)**2
    W=v.shape[1];m=m.reshape(-1,3);v=v.ravel();hier=yy*W+xx                      # hoek (0,0) van het vergrote beeld = r terug
    plek=hier+r*W+r;best=v[plek]
    for d in(r*W,r,0):
        n=hier+d;w=v[n];q=w<best;best=np.where(q,w,best);plek=np.where(q,n,plek)
    return m[plek]
def verf(n,ink=1.,licht=None,schaduw=(.52,.50,.72),warm=(1.10,1.02,.88),bol=14,licht_wit=False,S=None,pad=''):
    """De tekening als RGBA. Rekent alleen op de pixels waar de figuur staat, dat scheelt ruim de helft van de tijd."""
    F=np.float32
    d=lees(n,pad);B=d['Combined'];al=np.clip(B[...,3],0,1);H,W=al.shape;S=S or W/1080
    A=d['Diffuse Color'];E=d['Emission'];Z=d['Depth.Z'];I=d['Object Index.X']
    yy,xx=np.nonzero(al>0);la=cv2.transform(A,np.full((1,3),1/3,F))
    ir=cv2.GaussianBlur(cv2.transform(B,np.array([[1/3,1/3,1/3,0]],F))/np.maximum(la,.03),(0,0),2.5*S);obj=(I>0)&(la>.004)
    if not obj.any():return np.zeros((H,W,4),np.uint8)
    m=np.median(ir[obj]) if licht is None else licht
    q=np.log2(np.maximum(ir[yy,xx],1e-4)/F(m));a=A[yy,xx];e=E[yy,xx]
    t1,t2,t3=(stap(q,*g)[:,None] for g in((-1.35,-.75),(.35,.95),(1.6,2.1)))
    sh,wa,mid=np.array(schaduw,F),np.array(warm,F),np.array([.92,.88,.86],F)
    tone=sh+(mid-sh)*t1;tone=tone+(wa-tone)*t2+t3*np.array([.12,.10,.02],F)
    if licht_wit:tone=np.where(a.min(1,keepdims=True)>.80,np.maximum(tone,F(.97)),tone)
    a=srgb32(a);g=a.mean(1,keepdims=True);a=np.clip(g+(a-g)*F(1.18),0,1);v=macht(a,.86)*tone
    em=e.max(1);gloeit=bool((em>0).any())
    if gloeit:
        u=np.clip(em*1.5,0,1)[:,None];v=v*(1-u)+(np.clip(srgb32(e/(em[:,None]+F(1e-6))),0,1)*F(.6)+np.array([1,.93,.62],F)*F(.4))*u
    c=np.zeros((H,W,3),F);c[yy,xx]=np.clip(v,0,1)*255
    v=kuwahara_vlak(c,max(2,int(5*S)),yy,xx)
    # penseel, papier
    br=F(.3)*ruis(H,W,6*S,1,30*S)+F(.7)*ruis(H,W,70*S)+F(.35)*ruis(H,W,1.6);v=v*(1+F(.028)*br[yy,xx])[:,None]+ruis(H,W,160*S)[yy,xx][:,None]*np.array([2.5,0,-2.5],F)
    # inkt
    Zc=np.minimum(Z,400);inv=1/np.maximum(Zc,F(.05));lap=np.abs(cv2.Laplacian(inv,cv2.CV_32F,ksize=1))/inv
    def buur(f,x):                                                # het grootste verschil met de pixel erboven en links; de eerste rij en kolom vallen toch weg
        u=np.zeros((H,W),F);u[1:]=f(x[1:],x[:-1]);u[:,1:]=np.maximum(u[:,1:],f(x[:,1:],x[:,:-1]));return u
    N=cv2.merge([d['Normal.'+k] for k in'XYZ'])
    een=np.ones((1,3),F);nd=buur(lambda p,q:1-cv2.transform(cv2.multiply(p,q),een),N);idx=buur(lambda p,q:np.abs(p-q),I)>.5
    lijn=(((lap>.05)&idx)|((nd>.25)&(idx|(Z<60)))|(lap>.14)).astype(F)
    lijn[:2]=0;lijn[:,:2]=0
    dik=(F(1.05)+F(.35)*ruis(H,W,40*S)[yy,xx])*F(S*ink)
    L=np.clip(cv2.GaussianBlur(lijn,(0,0),1.25*S)[yy,xx]*F(3.4)*np.clip(dik,.5,1.7)/F(max(S,.6))-F(.12),0,1)*np.clip(1-(Zc[yy,xx]-35)/60,.12,1)
    inkt=np.array([44,24,20],F);v=inkt+(v-inkt)*(1-L*F(.92))[:,None]
    c=np.empty((H,W,4),F);c[:]=(44,24,20,0)
    if al.min()<.5:                                               # silhouetlijn om de losse figuur
        v=inkt+(v-inkt)*al[yy,xx][:,None]
        k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(5*S)|1,)*2);al=np.maximum(al,cv2.GaussianBlur(cv2.dilate(al,k),(0,0),.9*S))
    c[yy,xx,:3]=v
    if gloeit:
        w=np.zeros((H,W),F);w[yy,xx]=np.clip(em*1.5,0,1);glow=cv2.GaussianBlur(w*(al>.2),(0,0),22*S)[...,None]
        c[...,:3]=255-(255-np.clip(c[...,:3],0,255))*(1-np.clip(glow*np.array([.75,.52,.16],F),0,.8))
    c[...,3]=al
    # niets kaarsrecht: licht bollend en golvend. Kleur keer dekking, zodat de rand schoon blijft
    np.clip(c,0,255,out=c);c[...,:3]*=al[...,None];c[...,3]*=255
    x,y=np.arange(W,dtype=F),np.arange(H,dtype=F)[:,None];u,v=x/F(S),y/F(S)
    som=lambda p,q:np.sin(p)*np.cos(q)+np.cos(p)*np.sin(q)         # sin(p+q) met een rij en een kolom: geen sinus per pixel
    dx=bol*np.sin(v/330+F(.8))+2*som(v/61,u/140)+F(1.1)*som(v/23,u/37);dy=bol*.8*np.sin(u/270+F(.4))+2*som(u/57,v/160)+F(1.1)*som(u/21,v/31)
    pm=cv2.remap(c,(x+dx*F(S)).astype(F),(y+dy*F(S)).astype(F),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    pm[...,:3]/=np.maximum(pm[...,3:],1)/255
    return np.clip(pm,0,255).astype(np.uint8)
