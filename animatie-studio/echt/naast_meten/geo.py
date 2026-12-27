import numpy as np,cv2
from scipy.ndimage import gaussian_filter1d as gf, median_filter as mf
f=1048.86; HC=1.6; HS=1.55
P=np.load('pose.npy')[:323]; Rr=np.load('rot.npz')['R']; I=P[:,0].astype(int); N=int(I[-1])+1; t=np.arange(N)
a=np.radians(22.5); Rx=np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]])       # wereld (x rechts, y omlaag, z vooruit) van camera 0
W=np.array([[1,0,0],[0,0,1],[0,-1,0]])                                                          # -> X rechts, Y vooruit, Z op
# camera i: c = R_i * v0 ; v0 = camera 0 ; w = W Rx v0
Rw=np.array([W@Rx@Rr[i].T for i in range(N)])                                                    # camera -> wereld
K=P[:,6:].reshape(-1,17,3); b=P[:,1:5]; ip=lambda q:np.interp(t,I,q)
an=(K[:,15,:2]+K[:,16,:2])/2; sch=(K[:,5,:2]+K[:,6,:2])/2; hp=(K[:,11,:2]+K[:,12,:2])/2; neus=K[:,:5,:2].mean(1)
L1=np.linalg.norm(sch-hp,axis=1); L2=np.linalg.norm(neus-sch,axis=1)+L1; hb=b[:,3]-b[:,1]
z1=L1; est=lambda q,w: np.exp(gf(mf(np.log(q),w,mode='nearest'),w/3,mode='nearest'))
s=ip(est(L1,17)); H=ip(np.exp(gf(np.log(hb),12)));  # lichaamslengte in px, traag
# hoogste stand per seconde = rechtop
from scipy.ndimage import maximum_filter1d as mx
top=ip(np.exp(gf(np.log(mx(hb,27)),9)))
zL=.50*f/s; zH=HS*f/top; print('z lijf',zL[::60].round(1),'\nz hoog',zH[::60].round(1))
z=np.sqrt(zL*zH); z=np.exp(gf(np.log(z),10))
foot=np.c_[ip(gf(mf(an[:,0],3),1)),ip(gf(mf(an[:,1],3),1))]; ray=np.c_[(foot[:,0]-360)/f,(foot[:,1]-640)/f,np.ones(N)]
rel=np.einsum('nij,nj->ni',Rw,ray*z[:,None])                                                      # skiër (enkels) t.o.v. camera
rel[:,2]-=.10
print('skiër t.o.v. camera',rel[::45].round(2)); sl=(rel[:,2]+HC)/rel[:,1]; print('helling (negatief = omlaag)',sl[::45].round(3))
np.savez('geo1.npz',Rw=Rw,rel=rel,z=z,foot=foot)
