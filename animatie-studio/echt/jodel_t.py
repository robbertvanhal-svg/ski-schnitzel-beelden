import os
os.chdir(os.environ.get('ECHT_MAP','.'))
from jodel import *
T0,T1=.20,1.93
N1,N2=JUCH[:-1],A1+A2
def mond():
    uit=[]
    for t0,N in ((T0,N1),(T1,N2)):
        r=t0
        for s,m,d in N:
            uit.append((round(r,3),B[s][5] if m else None)); r+=d*.178
        uit.append((r,None))
    uit+=[(10.95,(.8,.2,0)),(11.4,None)]
    return uit
