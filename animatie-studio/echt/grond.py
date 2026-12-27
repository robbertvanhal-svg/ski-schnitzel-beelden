import numpy as np,cv2
from scipy.interpolate import RBFInterpolator
D=np.load('cam.npz');P,m,K,C=D['P'],D['meta'],D['K'].astype(float),D['C']
wit=(K.min(1)>120)&(K.max(1)-K.min(1)<45)&(m[:,0]<1.2)&(m[:,1]>=4)&(P[:,1]>8)&(P[:,1]<175)&(abs(P[:,0])<16)
hc=np.interp(P[:,1],C[:,1],C[:,2]); hc=np.where(P[:,1]>C[-1,1],C[-1,2]+.3*(P[:,1]-C[-1,1]),hc)
wit&=(P[:,2]<hc-3)
p=P[wit]; q=[]
for i in range(-16,16,2):
    for j in range(8,175,2):
        c=p[(p[:,0]>=i)&(p[:,0]<i+2)&(p[:,1]>=j)&(p[:,1]<j+2)]
        if len(c)>=4: z=np.percentile(c[:,2],30); c=c[abs(c[:,2]-z)<.8]; len(c)>2 and q.append([*np.median(c,0),len(c)])
q=np.array(q); 
for _ in range(3):
    f=RBFInterpolator(q[:,:2]*(1,.7),q[:,2],smoothing=2.,kernel='thin_plate_spline',neighbors=60); r=q[:,2]-f(q[:,:2]*(1,.7)); q=q[abs(r)<max(.5,2.5*r.std())]
print(len(q),r.std())
X,Y=np.arange(-14,14.1,.5),np.arange(0,176,.5); g=np.stack(np.meshgrid(X,Y),-1).reshape(-1,2)
H=f(g*(1,.7)).reshape(len(Y),len(X)); 
lo=q[:,1].min(); print('laagste y',lo)
np.savez('grond.npz',X=X,Y=Y,H=H,q=q)
for y in range(10,176,6): j=int(y*2); print(y,H[j,[12,20,28,32,36,44]].round(1),'cam hoogte',round(float(np.interp(y,C[:,1],C[:,2])-H[j,28]),1),'n',((q[:,1]>y-3)&(q[:,1]<y+3)).sum())
