# camera per beeld (30 per seconde), vanuit de 126 opgeloste beelden
import numpy as np,cv2,subprocess
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.signal import savgol_filter
from concurrent.futures import ThreadPoolExecutor
D=np.load('sfm.npz');O,t,Q,P=D['O'],D['t'],D['Q'],D['P'];f=1048.86;s=105/12.3989
r=subprocess.run(['ffmpeg','-v','error','-i','bron.mp4','-vf','fps=30','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
F=np.frombuffer(r,np.uint8).reshape(-1,1280,720); print(F.shape)
K=np.array([[f,0,360],[0,f,640],[0,0,1.]])
S=Slerp(t,Ro.from_matrix(Q)); G=P[(P[:,4]>=8)&(P[:,3]<.8)][:,:3]
cl=lambda g: cv2.createCLAHE(4.,(10,10)).apply(g)
def een(n):
    T=n/30; k=min(len(t)-1,int(round(T*6))); a=min(len(F)-1,int(round(t[k]*30)))
    Tc=min(T,t[-1]); R0=S(Tc).as_matrix(); o0=np.array([np.interp(Tc,t,O[:,j]) for j in range(3)])
    c=(G-O[k])@Q[k].T; g=c[:,2]>.5; u=np.c_[f*c[:,0]/c[:,2]+360,f*c[:,1]/c[:,2]+640]
    g&=(u[:,0]>8)&(u[:,0]<712)&(u[:,1]>8)&(u[:,1]<1272)&(c[:,2]*s<150); X,u=G[g],u[g]
    if len(X)>2500: i=np.random.default_rng(1).choice(len(X),2500,False); X,u=X[i],u[i]
    A,B=cl(F[a]),cl(F[n]); p=u.astype(np.float32)[:,None]
    q,st,_=cv2.calcOpticalFlowPyrLK(A,B,p,None,winSize=(21,21),maxLevel=4); b,sb,_=cv2.calcOpticalFlowPyrLK(B,A,q,None,winSize=(21,21),maxLevel=4)
    ok=(st[:,0]>0)&(sb[:,0]>0)&(np.linalg.norm(b-p,axis=2)[:,0]<.7)
    X=X*s; rv=cv2.Rodrigues(R0)[0]; tv=(-R0@o0*s)[:,None]; inl=np.where(ok)[0]
    for gr in (6,2,1.2,1.0):
        er=np.linalg.norm(cv2.projectPoints(X[ok],rv,tv,K,None)[0]-q[ok],axis=2)[:,0]; inl=np.where(er<max(gr,np.percentile(er,30)))[0]
        rv,tv=cv2.solvePnPRefineLM(X[ok][inl],q[ok][inl].astype(np.float64),K,None,rv,tv)
    R=cv2.Rodrigues(rv)[0]; e=np.linalg.norm(cv2.projectPoints(X[ok][inl],rv,tv,K,None)[0]-q[ok][inl],axis=2)
    return R,(-R.T@tv)[:,0]/s,len(inl),ok.sum(),np.median(e)
cv2.setNumThreads(1)
with ThreadPoolExecutor(4) as p: U=list(p.map(een,range(len(F))))
R=np.array([u[0] for u in U]);C=np.array([u[1] for u in U]); print('inliers min',min(u[2] for u in U),'fout max',max(u[4] for u in U))
C2=np.c_[[savgol_filter(C[:,j],15,2) for j in range(3)]].T; print('ruis plek (m)',np.abs(C-C2).max(0)*s,'draai per beeld max',max(np.degrees(np.arccos(min(1,(np.trace(R[i].T@R[i+1])-1)/2))) for i in range(len(R)-1)))
# wereld: X rechts, Y vooruit, Z op
A0=Q[0]; op=np.array([.01,-1,.197]);op/=np.linalg.norm(op); v=(O[-1]-O[0])@A0.T; v-=op*(v@op); v/=np.linalg.norm(v); W=np.stack([np.cross(v,op),v,op])@A0
wC=(C2-O[0])@W.T*s; wR=np.array([r@W.T for r in R]); wP=(P[:,:3]-O[0])@W.T*s
np.savez('cam.npz',C=wC,R=wR,P=wP,meta=P[:,3:],K=D['K']); print('cam',wC[::90].round(1))
