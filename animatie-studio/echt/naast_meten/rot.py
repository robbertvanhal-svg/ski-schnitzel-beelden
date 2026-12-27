import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
f=1048.86; N=690
sift=cv2.SIFT_create(2500,contrastThreshold=.02)
def feat(i):
    g=cv2.imread(f'b/{i+1:04d}.jpg',0); m=np.zeros_like(g); m[:620]=255; k,d=sift.detectAndCompute(g,m); p=np.array([q.pt for q in k]); v=np.c_[(p-(360,640))/f,np.ones(len(p))]; return v/np.linalg.norm(v,axis=1)[:,None],np.sqrt(d/np.maximum(d.sum(1,keepdims=True),1e-6)).astype(np.float32),p
with ThreadPoolExecutor(4) as ex: F=list(ex.map(feat,range(N)))
bf=cv2.BFMatcher(); rng=np.random.default_rng(1)
def kab(a,b): U,_,V=np.linalg.svd(b.T@a); return (U@np.diag([1,1,np.linalg.det(U@V)])@V)     # b = R a
def rotm(i,j):
    a,b=F[i],F[j]; m=[x[0] for x in bf.knnMatch(a[1],b[1],k=2) if len(x)==2 and x[0].distance<.8*x[1].distance]
    if len(m)<8: return None,0,9
    A=a[0][[q.queryIdx for q in m]]; B=b[0][[q.trainIdx for q in m]]; best=0;bi=None
    for _ in range(300):
        s=rng.choice(len(A),2,replace=False); R=kab(A[s],B[s]); e=np.linalg.norm(A@R.T-B,axis=1); g=e<3/f
        if g.sum()>best: best=g.sum();bi=g
    for _ in range(4): R=kab(A[bi],B[bi]); e=np.linalg.norm(A@R.T-B,axis=1); bi=e<2.5/f
    return R,int(bi.sum()),float(np.median(e[bi])*f)
R=[np.eye(3)]; key=[0]; info=[(999,0)]
for i in range(1,N):
    c=sorted(key[-14:],key=lambda k:np.arccos(np.clip((R[i-1]@R[k].T)[2,2],-1,1)))[:2]; best=None
    for k in c:
        q=rotm(k,i)
        if q[0] is not None and (best is None or q[1]>best[1]): best=(q[0]@R[k],q[1],q[2])
    if best is None or best[1]<40:
        q=rotm(i-1,i); 
        if best is None or q[1]>best[1]: best=(q[0]@R[i-1],q[1],q[2])
    R.append(best[0]); info.append(best[1:])
    if best[1]<140 or i-key[-1]>60: key.append(i)
R=np.array(R); np.savez('rot.npz',R=R,info=np.array(info),f=f); info=np.array(info); print('inliers min/med',info[1:,0].min(),np.median(info[1:,0]),'fout',info[1:,1].max(),len(key))
z=R[:,2]; print('yaw',np.degrees(np.arctan2(z[::60,0],z[::60,2])).round(1),'pitch',np.degrees(np.arcsin(z[::60,1])).round(1),'rol',np.degrees(np.arctan2(R[::60,0,1],R[::60,1,1])).round(1))
