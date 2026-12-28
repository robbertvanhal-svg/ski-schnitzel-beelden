"""Uitbreiding op figuur3.py: bolle schnitzelbuik (dik 0..2) en beslagen skibril (mist 0..1)."""
import bpy,math
import figuur as F,figuur3 as G
from mathutils import Vector
from onkel3d import hexc
BUIK=('X j romp','X j broek','X j streep','X j rits','broek','broekband','bretel.','gespen.','borststuk','edelweiss','latz','stiksel.');LAATST=[None]
def scene(q,sp):
    r=G.scene(q,sp);global LENS;LENS=F.OB['X bril glas'].data.materials[0];return r
_P=((.6,.29),(.72,.30),(.85,.325),(1.05,.325),(1.12,.305),(1.2,.27),(1.25,.215),(1.30,.16),(1.6,.12))
def _rb(z):
    for (a,p),(b,q) in zip(_P,_P[1:]):
        if z<b:return p+(q-p)*max(0,(z-a)/(b-a))
    return .12
def dik(k):
    if LAATST[0]==k:return
    LAATST[0]=k
    for n,o in F.OB.items():
        if n.startswith('edelweiss') and 'borst' not in n:o['weg']=k>.2;continue
        if not n.startswith(BUIK) or n.startswith('broekspijp') or o.type!='MESH':continue
        me=o.data;sk=me.shape_keys
        if 'd0' not in o:o['d0']=[x for w in me.vertices for x in w.co]
        B=o['d0'];U=[]
        for i in range(0,len(B),3):
            x,y,z=B[i:i+3];rb=_rb(z);R=.33+.30*k;V=.40+.05*k;d=(z-1.0)/V;rs=R*max(0,1-abs(d)**2.3)**(1/2.3);w=1-max(0,min(1,(z-1.10)/.26));w=w*w*(3-2*w)*min(1,k*3);f=1+w*(max(1,rs/rb)-1);z2=z-(max(0,1.0-z)*.30+.03)*k*min(1,w*1.5)
            U+=[x*f,y*(f if y<0 else 1+(f-1)*.45),z2]
        me.vertices.foreach_set('co',U);me.update()
SCH=[None]
def schacht(k):
    """Kortere schacht van de skischoen (1 = gewoon): als hij zit, blijft de knie met de broek erboven vrij."""
    if SCH[0]==k or SCH[0] is None and k==1:return
    SCH[0]=k
    for n,o in F.OB.items():
        if not n.startswith(('X laars.','X laars manchet.','X laars band.','X gesp')):continue
        if 's0' not in o:o['s0']=[x for w in o.data.vertices for x in w.co]
        B=o['s0'];U=[]
        for i in range(0,len(B),3):x,y,z=B[i:i+3];h=max(0,z-.13);U+=[x,y+.29*h*(1-k),z-h*(1-k)]
        o.data.vertices.foreach_set('co',U);o.data.update()
ZIT=[None]
def zit(k,kn=0):
    """Echt zitten (0..1): langer bovenbeen, platte onderkant van de broek op de zitting en een ronde knie met plooien, zodat het been niet als een buis buigt."""
    kn=max(k,kn)                                                            # kn: alleen de ronde knie en de smalle pijp in de schoen, zonder zitten
    if ZIT[0]==(k,kn) or ZIT[0] is None and not kn:return
    ZIT[0]=(k,kn)
    for s in 'LR':F.P['bovenbeen.'+s].scale=(1,1+.35*k,1);F.ar.data.bones['onderbeen.'+s].inherit_scale='NONE'
    from mathutils import Quaternion
    for s in 'LR':                                                          # beginstand voor het strekken en buigen: knie omhoog en naar voren, nooit onder de zitting door
        for b,g in(('bovenbeen.',-80 if k else -25),('onderbeen.',80 if k else 50)):q=F.P[b+s];q.rotation_euler=Quaternion(q.bone.matrix_local.to_3x3().inverted()@Vector((1,0,0)),math.radians(g*kn)).to_euler('XYZ')
    for n,o in F.OB.items():
        been=n.startswith('X j been.')
        if o.type!='MESH' or not(been or n.startswith(('X j broek','X j romp','broek','latz','stiksel.','borststuk')) and not n.startswith('broekspijp')):continue
        me=o.data
        if 'z0' not in o:o['z0']=[x for w in me.vertices for x in w.co]
        B=o['z0'];U=[]
        for i in range(0,len(B),3):
            x,y,z=B[i:i+3]
            if been:
                sg=1 if n.endswith('L') else -1;cx,cy=sg*.16,-.035;u=z-.545;a=math.atan2(y-cy,abs(x)-abs(cx))
                voor=max(0,-math.sin(a));achter=max(0,math.sin(a))
                f=1+kn*(.16*voor*math.exp(-(u/.075)**2)-.10*math.exp(-((u+.17)/.09)**2)-.10*achter*math.exp(-(u/.06)**2)+.035*math.sin(u*95)*math.exp(-((abs(u)-.10)/.05)**2))
                w=max(0,min(1,(-.13-u)/.07));f*=1-.34*kn*w*w*(3-2*w)                 # smal in de schoen, bol erboven
                x=cx+(x-cx)*f;y=cy+(y-cy)*f
            elif z<.80:z=.80-(.80-z)*(1-.32*k)
            U+=[x,y,z]
        me.vertices.foreach_set('co',U);me.update()
def zet(p):
    p=dict(p);zit(p.pop('zit',0),p.pop('knie',0));schacht(round(p.pop('schacht',1),2));d=p.pop('dik',0);m=p.pop('mist',0);dik(round(d,3));G.zet(p);[setattr(o,'hide_render',True) for o in F.OB.values() if o.get('weg')];a,b=hexc('#f39a2b'),hexc('#f4f7f7');LENS.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=tuple(a[i]+(b[i]-a[i])*m for i in range(4))
