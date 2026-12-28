"""Kijk zelf of hij goed skiet: python ski_proef.py uit.jpg [skien-json] [seconden per beeld] [begintijd]. Boven van voren, onder schuin opzij; duurt 10 seconden."""
import sys,os,json,hashlib,numpy as np,cv2
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import skien as Sk,groep as Gr,maak as Mk,houdingen as Hd
Sk.FPS=Gr.FPS=30
class H:
    s={}
    midden=lambda s,y:0.
    hoogte=lambda s,y:-HEL*np.asarray(y) if np.ndim(y) else -HEL*y
    schuin=lambda s,y:-HEL
HEL=.02 if 'stijl' in ' '.join(sys.argv) else .38
sk=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}
sk={**dict(van=[0,0],snelheid=10,bocht=1.2,hoek=31),**sk}; b=(__import__('langlaufen').Loop if sk.get('stijl') else Sk.Baan)(sk,4,H(),1.5); O=[]; n=12; stap=float(sys.argv[3]) if len(sys.argv)>3 else .1; t0=float(sys.argv[4]) if len(sys.argv)>4 else 1.
os.makedirs('/tmp/ski-proef',exist_ok=True)
for kijk in ((0,9,3.6),(6.5,6.5,2.)):
    for q in range(n):
        i=int(round((t0+q*stap)*30)); A=b.matrix(b._i(i))@np.diag([1.5,1.5,1.5,1]); P=A[:3,3]+(0,0,1.1)
        p={k:Gr._rond(v) for k,v in sorted(Hd.veilige_armen(b.houding(i)).items()) if k!='golf'}; m=420
        o=dict(houding=p,uitrusting='ski',M=[[round(float(x),4) for x in r] for r in A],oog=[float(P[0]+kijk[0]),-float(P[1]-kijk[1]),float(P[2]+kijk[2]-1)],doel=[float(P[0]),-float(P[1]),float(P[2])],hoogte=4.3,W=m,H=m,lijn=.3,samples=8,v=13)
        o['uit']='/tmp/ski-proef/'+hashlib.sha1(json.dumps(o,sort_keys=True).encode()).hexdigest()[:16]; O.append(o)
Mk.render_onkel(O,4)
R=[]
for o in O:
    v=np.full((420,420,3),232,np.uint8); inf=json.load(open(o['uit']+'.json')); a=cv2.imread(o['uit']+'.png',-1); x,y=inf['x0'],inf['y0']; h,w=a.shape[:2]; al=a[...,3:]/255.; h,w=min(h,420-y),min(w,420-x)
    v[y:y+h,x:x+w]=v[y:y+h,x:x+w]*(1-al[:h,:w])+a[:h,:w,:3]*al[:h,:w]; R.append(v[:,50:370])
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[k:k+6]) for k in range(0,24,6)]))
