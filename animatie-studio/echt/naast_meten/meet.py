import sys,os; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from naast import *
print('   t  px(onkel) px(skiër) hoogte  v  richting  leun')
for i in range(24,int(DUUR*FPS),12):
    n=cam(i/FPS); A=matrix(i); a=pr(A[:3,3],n); c=pr([*S[n],h2(*S[n])],n); k=b._i(i); K=b.K; hh=[(A@np.array([0,y,0,1]))[:3] for y in (-1.,0,.75)]; z,x,y=zoom(i/FPS); x0=np.clip(x-360/z,0,720-720/z)
    print(f'{i/FPS:5.1f} {(a[0][0]-x0)*z:6.0f} {(c[0][0]-x0)*z:6.0f} {F0*1.8/a[2][0]*z:6.0f} {K["v"][k]:5.1f} {math.degrees(K["rit"][k]):6.0f} {math.degrees(K["leun"][k]):6.0f}  sneeuw(cm) punt/voet/eind', *[round(100*(q[2]-float(h2(q[0],q[1])))) for q in hh])
