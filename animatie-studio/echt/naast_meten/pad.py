import numpy as np
from scipy.ndimage import gaussian_filter1d as gf
f=1048.86; HC=1.45
G=np.load('geo1.npz'); Rw,rel=G['Rw'],G['rel'].copy(); rel[:,2]+=.10; N=len(rel); t=np.arange(N)/30; V=np.load('snel.npy')
vx=np.interp(t,V[:,0],V[:,1]); vy=np.interp(t,V[:,0],V[:,2]); w=np.clip((t-9.6)/.8,0,1)
vx=gf(vx*w+(1-w)*np.interp(t,[6.6,7.3,8,8.9,9.4,9.8],[0,-1.2,-2.6,-2.4,-.2,.2]),6); vy=gf(vy*w+(1-w)*np.interp(t,[6.6,7.6,8.7,9.6,10.4],[0,.4,1.1,1.8,2.6]),8)
C=np.c_[np.cumsum(vx),np.cumsum(vy)]/30; r=np.c_[gf(rel[:,0],3),gf(rel[:,1],12)]; S=gf(C+r,3,axis=0)
# hoogte van de sneeuw langs de lijn: gemiddelde helling tussen telefoon en skiër
hel=gf(np.where(t<1,.06,(rel[:,2]+HC)/rel[:,1]),18); ym=(C[:,1]+S[:,1])/2; Y=np.arange(-6,125,.25); o=np.argsort(ym); s=gf(np.interp(Y,ym[o],hel[o]),12); g=np.cumsum(s)*.25; g-=np.interp(0,Y,g)
Cz=np.interp(S[:,1],Y,g)-gf(rel[:,2],1.2); print('telefoon boven sneeuw',(Cz-np.interp(C[:,1],Y,g))[::45].round(2))
lean=np.load('pad.npz')['lean']
np.savez('scene.npz',C=np.c_[C,Cz],R=np.transpose(Rw,(0,2,1)),S=S,Y=Y,g=g,rel=rel,foot=G['foot'],lean=lean)
for i in range(60,N,15):
    d=r[i]/np.linalg.norm(r[i]); q=[]
    for D in (-2.8,-1.8,0,1.8,2.8):
        c=np.array([r[i,0]+D*d[1],r[i,1]-D*d[0],rel[i,2]])@Rw[i]; q.append((int(c[0]/c[2]*f+360),int(c[1]/c[2]*f+640)))
    print(round(i/30,1),q,round(f*1.75/np.linalg.norm(rel[i])))
