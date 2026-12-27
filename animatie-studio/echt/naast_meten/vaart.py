import numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import gaussian_filter1d as gf, uniform_filter1d as uf
from scipy.spatial.transform import Rotation as Ro,Slerp
f=1048.86; G=np.load('geo1.npz'); Rw,rel=G['Rw'],G['rel']; N=len(rel); sl=gf(np.where(np.arange(N)<90,0,(rel[:,2]+1.6)/rel[:,1]),30); SL=Slerp(np.arange(N)/30,Ro.from_matrix(Rw))
S=.02; gx=np.arange(-2.56,2.56,S); gy=np.arange(1.6,6.72,S); X,Y=np.meshgrid(gx,gy); han=cv2.createHanningWindow((256,256),cv2.CV_32F)
def rec(j,t):
    t=min(t,(N-1)/30); s=np.interp(t*30,np.arange(N),sl); V=np.stack([X,Y,-1.6+s*Y],-1)@SL(t).as_matrix(); u=(V[...,0]/V[...,2]*f+360).astype(np.float32); v=(V[...,1]/V[...,2]*f+640).astype(np.float32)
    g=cv2.imread(f'b60/{j+1:04d}.jpg',0).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),1.2)-cv2.GaussianBlur(g,(0,0),14)
    m=((u>4)&(u<715)&(v>4)&(v<1275)&(V[...,2]>.1)).astype(np.float32); return np.clip(cv2.remap(g,u,v,cv2.INTER_LINEAR),-8,8)*cv2.GaussianBlur(cv2.erode(m,np.ones((21,21))),(0,0),6)*han
M=940
with ThreadPoolExecutor(4) as ex: A=np.array(list(ex.map(lambda j:np.fft.rfft2(rec(j,6+j/59.97)),range(M))))

vxg=np.arange(-6,6.01,.3); vyg=np.arange(-1.5,16.01,.3); tt=np.arange(0,M-40,6); E=np.zeros((len(tt),len(vyg),len(vxg)),np.float32)
for st in (2,3,4):
    C=A[:-st]*np.conj(A[st:]); C/=np.abs(C)+np.median(np.abs(C))*.5; C=uf(C.real,25,axis=0)+1j*uf(C.imag,25,axis=0); ky=np.fft.fftfreq(256); kx=np.fft.rfftfreq(256); fil=np.exp(-((kx[None]**2+ky[:,None]**2)/(2*.10**2))); fr=60/st*S
    mx,my=np.meshgrid((vxg/fr+128).astype(np.float32),(vyg/fr+128).astype(np.float32))
    for a,j in enumerate(tt):
        c=np.fft.fftshift(np.fft.irfft2(C[j]*fil)).astype(np.float32); E[a]+=cv2.remap(cv2.GaussianBlur(c/c.std(),(0,0),1.),mx,my,cv2.INTER_LINEAR)
T=6+tt/60; VX,VY=np.meshgrid(vxg,vyg); nul=(np.hypot(VX,VY)<1.1)
E[T>10.3]=np.where(nul[None],-3,E[T>10.3])
E=np.clip(E,-3,25); D=E[0].copy(); B=[]
from scipy.ndimage import maximum_filter
kern=[(dy,dx) for dy in range(-3,4) for dx in range(-3,4)]
for a in range(1,len(tt)):
    best=np.full(D.shape,-1e9,np.float32); arg=np.zeros(D.shape,int)
    for n,(dy,dx) in enumerate(kern):
        q=np.full(D.shape,-1e9,np.float32); q[max(0,-dy):D.shape[0]-max(0,dy),max(0,-dx):D.shape[1]-max(0,dx)]=D[max(0,dy):D.shape[0]+min(0,dy) or None,max(0,dx):D.shape[1]+min(0,dx) or None]-.6*(dy*dy+dx*dx)
        g=q>best; best[g]=q[g]; arg[g]=n
    B.append(arg); D=best+E[a]
k=np.unravel_index(D.argmax(),D.shape); pad=[k]
for arg in B[::-1]: dy,dx=kern[arg[k]]; k=(k[0]+dy,k[1]+dx); pad.append(k)
pad=pad[::-1]; V=np.array([(T[a],vxg[p[1]],vyg[p[0]],E[a][p]) for a,p in enumerate(pad)]); np.save('snel.npy',V)
print('\n'.join(' '.join(f'{x:6.2f}' for x in r) for r in V[::4]))
