"""Schilderstap voor hele decors, met lucht (sky). De snelle schilder.py ernaast is voor losse figuren en kent geen lucht."""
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
def verf(n,sky=False,ink=1.,licht=None,schaduw=(.52,.50,.72),warm=(1.10,1.02,.88),bol=14,licht_wit=False,S=None,pad='',geefm=False,luchtk=((.25,.47,.62),(.98,.80,.58))):
    d=lees(n,pad);B=d['Combined'];al=np.clip(B[...,3],0,1) if B.shape[2]>3 else np.ones(B.shape[:2],np.float32);H,W=al.shape;S=S or W/1080
    A=d['Diffuse Color'][...,:3];E=d['Emission'][...,:3];Z=d['Depth.Z'];N=np.stack([d['Normal.'+c] for c in'XYZ'],-1);I=d['Object Index.X']
    lb=B[...,:3].mean(2);la=A.mean(2);ir=cv2.GaussianBlur(lb/np.maximum(la,.03),(0,0),2.5*S);obj=(I>0)&(la>.004)
    if not obj.any():return np.zeros((H,W,4),np.uint8)
    m=np.median(ir[obj]) if licht is None else licht
    if geefm:return m
    q=np.log2(np.maximum(ir,1e-4)/m)
    t1=stap(q,-1.35,-.75);t2=stap(q,.35,.95);t3=stap(q,1.6,2.1)
    sh,wa=np.array(schaduw,np.float32),np.array(warm,np.float32);mid=np.array([.92,.88,.86],np.float32)
    tone=sh*(1-t1[...,None])+mid*t1[...,None];tone=tone*(1-t2[...,None])+wa*t2[...,None];tone=tone+t3[...,None]*np.array([.12,.10,.02],np.float32)
    wit=(A.min(2)>.80)[...,None]&(licht_wit);tone=np.where(wit,np.maximum(tone,.97),tone);a=srgb(A);g=a.mean(2,keepdims=True);a=np.clip(g+(a-g)*1.18,0,1);a=a**.86
    c=a*tone
    e=np.clip(srgb(E/ (E.max(2,keepdims=True)+1e-6)),0,1);em=np.clip(E.max(2)*1.5,0,1)[...,None];c=c*(1-em)+(e*.6+np.array([1,.93,.62])*.4)*em
    lucht=(I<=0)
    if sky: 
        s=srgb(B[...,:3]);yy=np.linspace(0,1,H)[:,None,None];s=np.array(luchtk[0])*(1-yy*1.9).clip(0,1)+np.array(luchtk[1])*(yy*1.9).clip(0,1)
        c=np.where(lucht[...,None],s,c)
    c=np.clip(c,0,1).astype(np.float32)*255
    c=kuwahara(c,max(2,int(5*S)))
    # penseel, papier
    br=.3*ruis(H,W,6*S,1,30*S)+.7*ruis(H,W,70*S)+.35*ruis(H,W,1.6);c*=(1+.028*br)[...,None];c+=ruis(H,W,160*S)[...,None]*np.array([2.5,0,-2.5],np.float32)
    # inkt
    Zc=np.minimum(Z,400);inv=1/np.maximum(Zc,.05);lap=np.abs(cv2.Laplacian(inv,cv2.CV_32F,ksize=1))/inv
    def rand(x):return np.maximum(np.abs(x-np.roll(x,1,0)),np.abs(x-np.roll(x,1,1)))
    nd=np.maximum(1-(N*np.roll(N,1,0)).sum(2),1-(N*np.roll(N,1,1)).sum(2));idx=rand(I)>.5
    lijn=(((lap>.05)&idx)|((nd>.25)&(idx|(Z<60)))|(lap>.14)).astype(np.float32)
    lijn[:2]=0;lijn[:,:2]=0
    ver=np.clip(1-(Zc-35)/60,.12,1);dik=(1.05+.35*ruis(H,W,40*S))*S*ink
    b=cv2.GaussianBlur(lijn,(0,0),1.25*S);L=np.clip(b*3.4*np.clip(dik,.5,1.7)/max(S,.6)-.12,0,1)*ver
    inkt=np.array([44,24,20],np.float32);c=c*(1-L[...,None]*.92)+inkt*L[...,None]*.92
    if al.min()<.5:  # silhouetlijn om losse laag
        k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(5*S)|1,)*2);big=cv2.GaussianBlur(cv2.dilate(al,k),(0,0),.9*S);c=c*al[...,None]+inkt*(1-al[...,None]);al=np.maximum(al,big)
    glow=cv2.GaussianBlur((em[...,0]*(al>.2)).astype(np.float32),(0,0),22*S)[...,None];c=255-(255-np.clip(c,0,255))*(1-np.clip(glow*np.array([.75,.52,.16]),0,.8))
    out=np.dstack([np.clip(c,0,255),al*255]).astype(np.float32)
    # niets kaarsrecht: licht bollend en golvend
    x,y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));u,v=x/S,y/S
    dx=bol*np.sin(v/330+.8)+2.0*np.sin(v/61+u/140)+1.1*np.sin(v/23+u/37);dy=bol*.8*np.sin(u/270+.4)+2.0*np.sin(u/57+v/160)+1.1*np.sin(u/21+v/31)
    pm=out.copy();pm[...,:3]*=pm[...,3:]/255;pm=cv2.remap(pm,x+dx*S,y+dy*S,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);a_=np.maximum(pm[...,3:],1)/255;pm[...,:3]=np.clip(pm[...,:3]/a_,0,255)
    return pm.astype(np.uint8)
