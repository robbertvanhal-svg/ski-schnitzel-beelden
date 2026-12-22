"""Uitbreiding op figuur3.py: bolle schnitzelbuik (dik 0..2) en beslagen skibril (mist 0..1)."""
import bpy,math
import figuur as F,figuur3 as G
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
def zet(p):
    p=dict(p);d=p.pop('dik',0);m=p.pop('mist',0);dik(round(d,3));G.zet(p);[setattr(o,'hide_render',True) for o in F.OB.values() if o.get('weg')];a,b=hexc('#f39a2b'),hexc('#f4f7f7');LENS.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=tuple(a[i]+(b[i]-a[i])*m for i in range(4))
