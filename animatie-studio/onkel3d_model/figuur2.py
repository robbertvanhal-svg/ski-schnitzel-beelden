"""Uitbreiding op figuur.py: ski's, stokken, schnitzel in de hand, bevroren snor, bolle buik, hoed los."""
import bpy,math
from mathutils import Vector,Matrix,Euler
import figuur as F
from figuur import kijk,R_
from onkel3d import hexc
HOED=('hoedrand','hoedbol','hoedkoord','veer','veerschacht','hulst','besjes');ZAK=('schnitzel','citroen')
EXTRA=dict(buik=0,ijs=0,ski=0,sL=None,sR=None,schn=None,soort='heel',gsm=None,grot=(0,0,0),srot=(0,0,0),zak=1,hoedaan=1,L_=None)
def scene(q,sp):
    sc,ar,OB=F.scene(q,sp);c=bpy.data.collections['Onkel']
    def mat(n,k):m=bpy.data.materials.new('OW '+n);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=hexc(k);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7;return m
    def ob(n,v,f,m,mi=None,sm=True):
        me=bpy.data.meshes.new(n);me.from_pydata([tuple(x) for x in v],[],f);[me.materials.append(x) for x in(m if isinstance(m,list) else [m])];me.polygons.foreach_set('use_smooth',[sm]*len(f))
        if mi:me.polygons.foreach_set('material_index',mi)
        o=bpy.data.objects.new('P '+n,me);c.objects.link(o);o.parent=ar;PR[n]=o;return o
    global PR,SN,ARM;PR={};ARM=ar
    ROOD,GEEL,ZW,STAAL,KORST,CIT,IJS=mat('ski','#cf2f2a'),mat('skipunt','#f2c14a'),mat('zool ski','#2b2228'),mat('stok','#e9e2cf'),mat('korst','#dd9130'),mat('citroenschijf','#f8df55'),mat('ijs','#c6e6f3')
    for s in'LR':   # ski: lang plankje met opgekrulde punt (voorkant -Y)
        P=[(.75,.02),(.5,.012),(0,.012),(-.6,.012),(-.95,.013),(-1.08,.032),(-1.18,.068),(-1.25,.112)];v=[];f=[]
        for i,(y,z) in enumerate(P):
            w=.062*(1 if i<5 else (.95,.8,.45)[i-5]);v+=[(-w,y,z-.012),(w,y,z-.012),(w,y,z+.012),(-w,y,z+.012)]
        for i in range(len(P)-1):
            for j in range(4):f.append((i*4+j,(i+1)*4+j,(i+1)*4+(j+1)%4,i*4+(j+1)%4))
        f+=[(0,1,2,3),(31,30,29,28)];ob('ski.'+s,v,f,[ROOD,GEEL],[1 if i//4>=4 and i<28 else 0 for i in range(len(f))],False)
        n=12;v=[];f=[]
        for z,r in((.12,.02),(.10,.024),(-.02,.024),(-.03,.013),(-1.02,.011),(-1.03,.055),(-1.045,.055),(-1.05,.010),(-1.13,.004)):v+=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n)]
        for j in range(8):f+=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for i in range(n)]
        ob('stok.'+s,v,f,[STAAL,ZW],[1 if i//n in(0,1,5,6) else 0 for i in range(len(f))])
    def schijf(n,half):
        a,k=34,12;v=[];f=[]
        for j in range(k+1):
            t=math.pi*j/k
            for i in range(a):
                g=2*math.pi*i/a;r=.165*(1+.07*math.sin(3*g+1)+.04*math.sin(7*g));b=1+.05*math.sin(9*g+5*t);x=r*b*math.sin(t)**.6*math.cos(g);z=r*.85*b*math.sin(t)**.6*math.sin(g);y=.030*math.cos(t)*(1+.25*math.sin(5*g+j))
                if half and x>0:x=.022*math.sin(3.2*math.asin(max(-1,min(1,z/.15))))
                v.append((x,y,z))
        ob(n,v,[(j*a+i,(j+1)*a+i,(j+1)*a+(i+1)%a,j*a+(i+1)%a) for j in range(k) for i in range(a)],KORST)
    schijf('heel',0);schijf('half',1)
    # telefoon: hoort bij de hand (gsm='L' of 'R'), dus hij kan nooit los gaan zweven; grot = draaiing, scherm naar voren bij 0
    v=[];f=[];mi=[]
    def doosje(x,y,z,c,m):o=len(v);v.extend((c[0]+a*x,c[1]+b*y,c[2]+d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1));f.extend(tuple(i+o for i in q) for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)));mi.extend([m]*6)
    doosje(.072,.015,.132,(0,0,0),0);doosje(.060,.005,.112,(0,-.0155,.004),1);doosje(.026,.008,.026,(.036,.016,.092),2)
    ob('gsm',v,f,[mat('telefoon','#39374a'),mat('scherm','#8fd0e0'),mat('lens','#c9ced6')],mi,False)
    # ijspegels aan de snor
    v=[];f=[]
    for x,z,l in((-.145,1.51,.055),(-.105,1.50,.085),(-.06,1.495,.07),(-.02,1.50,.045),(.025,1.50,.06),(.065,1.495,.09),(.11,1.50,.065),(.148,1.51,.05)):
        o=len(v);y=-.243+abs(x)*.42;v+=[(x+.013*math.cos(2*math.pi*i/8),y+.013*math.sin(2*math.pi*i/8),z) for i in range(8)]+[(x,y,z-l)];f+=[(o+i,o+(i+1)%8,o+8) for i in range(8)]+[tuple(range(o+7,o-1,-1))]
    o=ob('pegels',v,f,IJS);o.vertex_groups.new(name='hoofd').add(range(len(v)),1,'REPLACE');q=o.modifiers.new('s','ARMATURE');q.object=ar;o.shape_key_add(name='uit');k=o.shape_key_add(name='aan')
    for i in range(0,len(v),9):
        for j in range(8):o.data.shape_keys.key_blocks['uit'].data[i+j].co=Vector(v[i+8])*0+Vector(v[i+j])+Vector((0,.05,0))
        o.data.shape_keys.key_blocks['uit'].data[i+8].co=Vector(v[i])+Vector((0,.05,0))
    SN=OB['snor.L'].data.materials[0].copy();SN.name='OW snor'
    for s in'LR':OB['snor.'+s].data.materials[0]=SN
    for s in'LR':ar.data.bones['bovenarm.'+s].inherit_scale='NONE'
    ar.data.bones['hoofd'].inherit_scale='NONE'
    for i,o in enumerate(bpy.data.objects):o.pass_index=i+1
    OB.update({'P '+k:o for k,o in PR.items()});return sc,ar,OB
def zet(p):
    q={**F.RUST,**EXTRA,**p};F.zet({k:v for k,v in q.items() if k in F.RUST or k in('hL','hR')});P=F.P;OB=F.OB
    b=q['buik'];P['romp'].scale=(1+.30*b,1+.06*b,1+.34*b)
    bs=SN.node_tree.nodes['Principled BSDF'].inputs['Base Color'];a,z=hexc('#5a2f17'),hexc('#bfe2f0');t=q['ijs'];bs.default_value=tuple(a[i]+(z[i]-a[i])*t for i in range(4))
    PR['pegels'].data.shape_keys.key_blocks['aan'].value=t;PR['pegels'].hide_render=t<.05
    for n in HOED:OB[n].hide_render=not q['hoedaan']
    for n in ZAK:OB[n].hide_render=not q['zak']
    bpy.context.view_layer.update();M=P['root'].matrix@P['root'].bone.matrix_local.inverted()
    rot=lambda r:Euler([R_(x) for x in r]).to_matrix().to_4x4()
    for s in'LR':
        o=PR['ski.'+s];o.hide_render=not q['ski'];o.matrix_local=M@Matrix.Translation(Vector(q['v'+s])+Vector((0,-.05,-.205)))@rot(q['r'+s])@Matrix.Diagonal((1,.82,1,1))      # skilengte tot aan zijn kin, zoals echte slalomski's
        o=PR['stok.'+s];r=q['s'+s];o.hide_render=r is None
        h=P['hand.'+s];hm=h.matrix@Vector((0,.07,0))
        if r is not None:o.matrix_local=Matrix.Translation(hm)@M.to_3x3().normalized().to_4x4()@rot(r)
    o=PR['gsm'];o.hide_render=not q['gsm']
    if q['gsm']:h=P['hand.'+q['gsm']];o.matrix_local=Matrix.Translation(h.matrix@Vector((0,.105,0)))@M.to_3x3().normalized().to_4x4()@rot(q['grot'])@Matrix.Translation(Vector((0,0,.075)))
    for n in('heel','half'):
        o=PR[n];o.hide_render=not(q['schn'] and q['soort']==n)
        if q['schn']:h=P['hand.'+q['schn']];o.matrix_local=Matrix.Translation(h.matrix@Vector((0,.13,0)))@M.to_3x3().normalized().to_4x4()@Matrix.Translation(Vector((0,-.03,.03)))@rot(q['srot'])
