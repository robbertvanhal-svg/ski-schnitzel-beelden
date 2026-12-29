"""Onkel Wiener als volledig 3D-tekenfilmfiguur met skelet (armature), IK en mondvormen. 1 eenheid = 1 m, voorkant = -Y."""
import bpy,math
from mathutils import Vector,Matrix
pi=math.pi
def hexc(h):
    v=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(((c/12.92) if c<=.04045 else((c+.055)/1.055)**2.4) for c in v)+(1,)
def bouw(coll):
    M={}
    def mat(n,c,r=.75):
        if n not in M:
            m=bpy.data.materials.new('OW '+n);m.use_nodes=True;m.diffuse_color=hexc(c);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=hexc(c);b.inputs['Roughness'].default_value=r;M[n]=m
        return M[n]
    huid=mat('huid','#f0a870');wang=mat('wang','#e8806a');haar=mat('haar','#5a2f17');leer=mat('lederhose','#7a4322');leerd=mat('leer donker','#4d2814');geel=mat('borduursel','#efc65a');creme=mat('creme','#f7ecd0');wit=mat('wit','#fffaf0');zwart=mat('zwart','#1c1210');rood=mat('rood','#c4262e');groen=mat('hoed','#4d7238');groend=mat('groen','#2f6b3c');veer=mat('veer','#a8642f');mondm=mat('mond','#4a1214');tong=mat('tong','#e0605a');schn=mat('schnitzel','#d98a2b');citr=mat('citroen','#f7dc4a')
    ruit=bpy.data.materials.new('OW ruitoverhemd');ruit.use_nodes=True;nt=ruit.node_tree;im=bpy.data.images.new('OW ruit',2,2);im.colorspace_settings.name='Non-Color';im.pixels=[*hexc('#fbf1e2'),*hexc('#e2706c'),*hexc('#e2706c'),*hexc('#bf2129')];im.pack();t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.interpolation='Closest';nt.links.new(t.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    # ---- skelet
    ad=bpy.data.armatures.new('Onkel Wiener skelet');ar=bpy.data.objects.new('Onkel Wiener skelet',ad);coll.objects.link(ar);bpy.context.view_layer.objects.active=ar
    J=dict(schoL=(.24,.0,1.24),elL=(.42,.035,1.05),polL=(.58,-.0,.86),hanL=(.66,-.01,.765),heupL=(.145,0,.82),knL=(.16,-.035,.545),enkL=(.165,0,.2),teenL=(.165,-.2,.07))
    for k,v in list(J.items()):J[k[:-1]+'R']=(-v[0],v[1],v[2])
    BN=[('root',(0,0,0),(0,.25,0),None),('heup',(0,0,.8),(0,0,.95),'root'),('romp',(0,0,.95),(0,0,1.3),'heup'),('hoofd',(0,0,1.34),(0,0,1.75),'romp'),('hoed',(0,0,1.76),(0,0,2.0),'hoofd'),('veer',(.1,-.1,1.86),(.2,0,2.1),'hoed')]
    for s in'LR':
        BN+=[('bovenarm.'+s,J['scho'+s],J['el'+s],'romp'),('onderarm.'+s,J['el'+s],J['pol'+s],'bovenarm.'+s),('hand.'+s,J['pol'+s],J['han'+s],'onderarm.'+s),('bovenbeen.'+s,J['heup'+s],J['kn'+s],'heup'),('onderbeen.'+s,J['kn'+s],J['enk'+s],'bovenbeen.'+s),('voet.'+s,J['enk'+s],J['teen'+s],'voetdoel.'+s)]
        BN+=[('handdoel.'+s,J['pol'+s],tuple(Vector(J['pol'+s])+Vector((0,0,.15))),'root'),('voetdoel.'+s,J['enk'+s],tuple(Vector(J['enk'+s])+Vector((0,.15,0))),'root')]
    bpy.ops.object.mode_set(mode='EDIT');E=ad.edit_bones
    for n,a,b,p in BN:e=E.new(n);e.head=a;e.tail=b;e.use_deform='doel' not in n
    for n,a,b,p in BN:
        if p:E[n].parent=E[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    P=ar.pose.bones
    for q in P:q.rotation_mode='XYZ'
    for s in'LR':
        for b,d in(('onderarm.','handdoel.'),('onderbeen.','voetdoel.')):
            c=P[b+s].constraints.new('IK');c.target=ar;c.subtarget=d+s;c.chain_count=2;c.use_stretch=False
        for b in('bovenarm.','onderarm.','bovenbeen.','onderbeen.'):P[b+s].ik_stretch=.12
    # ---- meshbouwers
    OB={}
    def obj(n,v,f,m,bone,uv=None,mi=None,w=None,smooth=True):
        """bone: naam (star) of functie(co)->{bot:gewicht}"""
        me=bpy.data.meshes.new('OW '+n);me.from_pydata([tuple(x) for x in v],[],f)
        for q in(m if isinstance(m,list) else [m]):me.materials.append(q)
        me.polygons.foreach_set('use_smooth',[smooth]*len(f))
        if mi:me.polygons.foreach_set('material_index',mi)
        if uv:
            u=me.uv_layers.new()
            for l in me.loops:u.data[l.index].uv=uv[l.vertex_index]
        o=bpy.data.objects.new('OW '+n,me);coll.objects.link(o);o.parent=ar
        for i,x in enumerate(v):
            for b,g in({bone:1} if isinstance(bone,str) else bone(Vector(x))).items():
                (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i],g,'REPLACE')
        q=o.modifiers.new('skelet','ARMATURE');q.object=ar;OB[n]=o;return o
    def ring(rings,n=28,cap=True):
        """rings: lijst (midden, as-x, as-y) -> buis"""
        v=[];f=[]
        for c,ax,ay in rings:
            for i in range(n):a=2*pi*i/n;v.append(Vector(c)+Vector(ax)*math.cos(a)+Vector(ay)*math.sin(a))
        for j in range(len(rings)-1):
            for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        if cap:f+=[tuple(range(n-1,-1,-1)),tuple(range(len(v)-n,len(v)))]
        return v,f
    def bol(c,r,n=24,k=14,rot=None,fn=None):
        rot=rot or Matrix.Identity(3);v=[];rx,ry,rz=(r,)*3 if not isinstance(r,tuple) else r
        for j in range(k+1):
            p=pi*j/k
            for i in range(n):
                a=2*pi*i/n;q=Vector((rx*math.sin(p)*math.cos(a),ry*math.sin(p)*math.sin(a),rz*math.cos(p)))
                if fn:q=fn(q)
                v.append(Vector(c)+rot@q)
        return v,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(k) for i in range(n)]
    def buis(pts,rad,n=14,plat=1,up=(0,0,1)):
        R=[];pts=[Vector(p) for p in pts]
        for i,p in enumerate(pts):
            d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();x=d.cross(Vector(up));x=x.normalized() if x.length>1e-3 else Vector((1,0,0));y=x.cross(d).normalized();r=rad[i] if isinstance(rad,(list,tuple)) else rad;R.append((p,x*r,y*r*plat))
        return ring(R,n)
    def join(*vf):
        V,F=[],[]
        for v,f in vf:o=len(V);V+=list(v);F+=[tuple(i+o for i in q) for q in f]
        return V,F
    def lathe(prof,c=(0,0),sy=1.,n=36,cap=True):return ring([((c[0],c[1]+(p[2] if len(p)>2 else 0),p[1]),(p[0],0,0),(0,p[0]*sy,0)) for p in prof],n,cap)
    def meng(a,b,lo,hi,as_):   # vloeiende gewichten tussen twee botten langs een as
        A,B=Vector(J[as_[0]]),Vector(J[as_[1]]);d=(B-A);L=d.length;d.normalize()
        def g(x):
            u=((x-A).dot(d)/L-lo)/(hi-lo);u=max(0,min(1,u));u=u*u*(3-2*u);return {a:1-u,b:u} if 0<u<1 else ({a:1} if u<=0 else {b:1})
        return g
    lp=lambda a,b,u:tuple(a[i]+(b[i]-a[i])*u for i in range(3))
    # ---- romp
    SY=.86
    prof=[(.25,.84),(.292,.88),(.318,.95),(.325,1.02),(.312,1.10),(.285,1.17),(.25,1.23),(.20,1.28),(.13,1.315),(.10,1.335)]
    def rr(z):
        for a,b in zip(prof,prof[1:]):
            if a[1]<=z<=b[1]:u=(z-a[1])/(b[1]-a[1]);return a[0]+(b[0]-a[0])*u
        return prof[-1][0]
    fijn=[(rr(.84+(1.335-.84)*i/22),.84+(1.335-.84)*i/22) for i in range(23)]
    v,f=lathe(fijn,sy=SY,n=48);uv=[((i%48)/48*11,(i//48)*.0225*11/2.0*1.0) for i in range(len(v))]
    def rompw(x):u=max(0,min(1,(x.z-.88)/.12));return {'heup':1-u,'romp':u}
    # naad netjes: 48 segmenten, 11 ruiten -> gebruik hele herhalingen
    uv=[((min(i%48,48-i%48))/48*12,(x.z-.84)*13) for i,x in enumerate(v)]
    obj('overhemd',v,f,ruit,rompw,uv)
    v,f=lathe([(.20,.70),(.27,.74),(.315,.80),(.327,.86),(.322,.90),(.318,.915)],sy=SY,n=40);obj('broek',v,f,leer,'heup')
    v,f=lathe([(.324,.895),(.332,.90),(.332,.925),(.324,.93)],sy=SY,n=40);obj('broekband',v,f,leerd,'heup')
    # oppervlakpunt op de romp
    def opr(a,z,e=.012):r=rr(max(.84,min(1.33,z)))+e;return Vector((r*math.sin(a),-r*SY*math.cos(a),z))
    for s,sg in(('L',1),('R',-1)):
        pts=[opr(sg*.42,.90+.3*i/9,.016) for i in range(10)]+[Vector((sg*.155,-.12,1.285)),Vector((sg*.155,-.03,1.315)),Vector((sg*.15,.07,1.30))]+[opr(pi-sg*(.5-.0*i),1.24-.34*i/8,.016) for i in range(9)]
        v,f=buis(pts,.030,10,.32,up=(0,0,1));
        R=[]
        for i,p in enumerate(pts):   # plat lint, normaal naar buiten
            d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();nrm=Vector((p.x,p.y/SY,0 if p.z<1.22 else (p.z-1.2)*6)).normalized();x=d.cross(nrm).normalized();R.append((p,x*.032,x.cross(d)*.012))
        v,f=ring(R,12);obj('bretel.'+s,v,f,leerd,rompw)
        v,f=bol(opr(sg*.42,.945,.03),.021,12,8);v2,f2=bol(opr(sg*.42,1.16,.03),(.034,.014,.030),12,8);obj('gespen.'+s,*join((v,f),(v2,f2)),geel,rompw)
    R=[]
    for i in range(13):
        a=-.50+1.0*i/12;b=1.055+.012*math.cos(a*3);p=opr(a,b,.018);nr=Vector((p.x,p.y,0)).normalized();R.append((p,Vector((0,0,.052+.012*math.cos(a*3))),nr*.012))
    v,f=ring(R,14);obj('borststuk',v,f,leerd,'romp')
    def edel(c,nr,r):
        nr=Vector(nr).normalized();x=nr.cross(Vector((0,0,1))).normalized();y=x.cross(nr);L=[]
        for i in range(8):
            a=2*pi*i/8;d=x*math.cos(a)+y*math.sin(a);e=nr.cross(d);q=Matrix((d,e,nr)).transposed();L.append(bol(Vector(c)+d*r*.62,(r*.45,r*.2,r*.13),8,6,q))
        return join(*L),bol(Vector(c)+nr*r*.12,r*.27,10,6)
    for n,c,nr,r,b in[('borst',opr(0,1.066,.033),(0,-1,0),.05,'romp')]+[('pijp.'+s,(sg*.175,-.205,.70),(sg*.2,-1,.1),.045,'bovenbeen.'+s) for s,sg in(('L',1),('R',-1))]:
        (a,g)=edel(c,nr,r);obj('edelweiss '+n,*a,wit,b);obj('edelweisshart '+n,*g,geel,b)
    # latz met borduursel
    R=[(Vector((0,-.292+.03*(.9-z)*1.5-.003,z)),Vector((.085+(.90-z)*.12,0,0)),Vector((0,.014,0))) for z in(.905,.86,.80,.755,.74)];v,f=ring(R,16);obj('latz',v,f,leer,'heup')
    for sg in(1,-1):v,f=buis([(sg*(.075+(.9-z)*.12),-.303+.03*(.9-z)*1.5,z) for z in(.895,.85,.80,.755)],.0065,8);obj('stiksel.'+'LR'[sg<0],v,f,geel,'heup')
    # schnitzel met citroen in het borstzakje
    hob=lambda q:q*(1+.09*math.sin(q.x*90)*math.cos(q.z*80))
    p=opr(.72,1.185,.02);v,f=bol(p,(.085,.030,.080),26,16,Matrix.Rotation(.72,3,'Z'),hob);obj('schnitzel',v,f,schn,'romp')
    p=opr(.70,1.165,.052);v,f=bol(p,(.040,.012,.040),20,8,Matrix.Rotation(.70,3,'Z'));obj('citroen',v,f,citr,'romp')
    R=[]
    for i in range(5):a=.72-.2+.4*i/4;p=opr(a,1.115,.012);nr=Vector((p.x,p.y,0)).normalized();R.append((p,Vector((0,0,.036)),nr*.014))
    v,f=ring(R,12);obj('borstzak',v,f,rood,'romp')
    # kraag en hals
    v,f=lathe([(.10,1.29),(.098,1.34),(.105,1.42)],sy=.95,n=24);obj('hals',v,f,huid,'romp')
    for sg in(1,-1):
        A=[Vector((sg*.012,-.155,1.262)),Vector((sg*.105,-.165,1.235)),Vector((sg*.135,-.06,1.335)),Vector((sg*.045,-.115,1.335))];B=[q+Vector((0,-.014,.012)) for q in A];V=A+B;obj('kraag.'+'LR'[sg<0],V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],creme,'romp',smooth=False)
    for z in(1.215,1.145):v,f=bol(opr(0,z,.006),(.013,.008,.013),10,6);obj(f'knoop {z}',v,f,leerd,'romp')
    # ---- armen, benen
    for s,sg in(('L',1),('R',-1)):
        S,El,Po,Ha=[J[k+s] for k in('scho','el','pol','han')];d=(Vector(El)-Vector(S)).normalized()
        g=meng('bovenarm.'+s,'onderarm.'+s,.78,1.22,('scho'+s,'el'+s))
        st=tuple(Vector(S)-d*.05);pts=[lp(st,El,i/14) for i in range(15)];rad=[.065,.088,.098]+[.10-.012*i/11 for i in range(12)];v,f=buis(pts,rad,24)
        uv=[(min(i%24,24-i%24)/24*6,(i//24)*.30) for i in range(len(v))];obj('mouw.'+s,v,f,ruit,g,uv)
        d2=(Vector(Po)-Vector(El)).normalized();v,f=buis([Vector(El)-d*.035,Vector(El)-d*.03,Vector(El)+d2*.02,Vector(El)+d2*.028],[.088,.106,.106,.085],24);uv=[(min(i%24,24-i%24)/24*6,(i//24)*.35+.2) for i in range(len(v))];obj('omslag.'+s,v,f,ruit,g,uv)
        pts=[lp(El,Po,-.1+1.12*i/12) for i in range(13)];v,f=buis(pts,[.066+.012*math.sin(pi*i/9) if i<9 else .062-.004*(i-8) for i in range(13)],20);obj('onderarm.'+s,v,f,huid,g)
        # hand: palm + 3 vingers + duim (klassiek tekenfilmhandje)
        q=(Vector(Ha)-Vector(Po)).normalized();vo=Vector((0,-1,0));vo=(vo-q*vo.dot(q)).normalized();zij=q.cross(vo);Q=Matrix((vo,zij,q)).transposed();c=Vector(Po)+q*.065
        L=[bol(c,(.068,.043,.078),18,12,Q)]
        for i,o in enumerate((-.043,0,.043)):b=c+vo*o*1.05+q*.05;e=b+q*(.075+.012*(i==1))+vo*o*.35;L.append(buis([b-q*.02,b+q*.01,lp(b,e,.6),e,e+q*.018],[.02,.025,.025,.022,.008],12))
        b=c+vo*.055-q*.015;L.append(buis([b,b+vo*.035+q*.025,b+vo*.05+q*.06,b+vo*.053+q*.078],[.024,.024,.021,.007],12));o=obj('hand.'+s,*join(*L),huid,'hand.'+s)
        # vormsleutel Wijs: wijsvinger recht vooruit, de andere twee gekruld naar de handpalm, duim erop
        pal=zij*sg;W=[L[0]];rr=[.02,.025,.025,.022,.008]
        for i,o_ in enumerate((-.043,0,.043)):
            b=c+vo*o_*1.05+q*.05
            if i==2:e=b+q*.115-vo*.004;W.append(buis([b-q*.02,b+q*.01,lp(b,e,.6),e,e+q*.018],rr,12))
            else:W.append(buis([b-q*.02,b+q*.022,b+q*.034+pal*.034,b+q*.006+pal*.056,b-q*.012+pal*.052],[.02,.026,.026,.024,.010],12))
        b=c+vo*.050-q*.015;W.append(buis([b,b+vo*.022+q*.022+pal*.018,b+vo*.004+q*.045+pal*.050,b-vo*.012+q*.050+pal*.058],[.024,.024,.021,.007],12))
        o.shape_key_add(name='open');k=o.shape_key_add(name='Wijs')
        for i,v_ in enumerate(join(*W)[0]):k.data[i].co=v_
        H,K,A=[J[k+s] for k in('heup','kn','enk')];g=meng('bovenbeen.'+s,'onderbeen.'+s,.82,1.2,('heup'+s,'kn'+s))
        pts=[lp(H,K,-.05+.98*i/8) for i in range(9)];v,f=buis(pts,[.13,.15,.155,.155,.155,.156,.158,.162,.165],26,up=(0,1,0));obj('broekspijp.'+s,v,f,leer,'bovenbeen.'+s)
        v,f=buis([lp(H,K,u) for u in(.875,.88,.945,.95)],[.164,.171,.172,.165],26,up=(0,1,0));f=f[:-2];obj('zoom.'+s,v,f,geel,'bovenbeen.'+s)
        pts=[lp(H,K,.85+.15*i/4) for i in range(4)]+[lp(K,A,.0+i*.06) for i in range(6)];v,f=buis(pts,.079,20,up=(0,1,0));obj('knie.'+s,v,f,huid,g)
        n=18;pts=[lp(K,A,.16+.9*i/n) for i in range(n+1)];rad=[.098,.1]+[.088+.012*math.sin(pi*(i-1)/n) for i in range(2,n+1)];v,f=buis(pts,rad,22,up=(0,1,0));mi=[(1 if (i//22) in(3,4,7,8) else 0) for i in range(22*n)]+[0,0];obj('sok.'+s,v,f,[creme,groend],g,mi=mi)
        x=sg*.165;R=[((x,.005,.30),(.098,0,0),(0,.10,0)),((x,.005,.285),(.108,0,0),(0,.11,0)),((x,0,.2),(.105,0,0),(0,.115,0)),((x,-.01,.13),(.112,0,0),(0,.13,0)),((x,-.02,.05),(.115,0,0),(0,.14,0))];sch=ring(R,24)
        neus=bol((x,-.145,.095),(.125,.145,.092),24,14,fn=lambda q:Vector((q.x,q.y,max(q.z,-.05))));obj('schoen.'+s,*join(sch,neus),leer,'voet.'+s)
        R=[((x,-.075,z),(.14*k,0,0),(0,.235*k,0)) for z,k in((.0,.95),(.008,1),(.045,1),(.052,.96))];v,f=ring(R,30);obj('zool.'+s,v,f,leerd,'voet.'+s)
        L=[buis([(x-.05,-.10-.028*i,.262-.045*i),(x,-.128-.03*i,.262-.043*i),(x+.05,-.10-.028*i,.262-.045*i)],.0085,8) for i in range(3)];L+=[bol((x+k*.04,-.135,.285),(.035,.012,.018),10,6) for k in(1,-1)];obj('veters.'+s,*join(*L),creme,'voet.'+s)
    # ---- hoofd
    C=Vector((0,-.01,1.59));RX,RY,RZ=.215,.205,.235
    def kop(q):
        z=q.z/RZ;b=1+(.09 if z<0 else .02)*math.sin(max(-1,min(1,z))*pi)*-1 if z<0 else 1-.05*z*z;return Vector((q.x*b,q.y*b,q.z))
    v,f=bol(C,(RX,RY,RZ),40,28,fn=kop);obj('hoofd',v,f,huid,'hoofd')
    def gz(x,z,e=0):   # punt op het gezicht
        dz=z-C.z;zz=max(-.99,min(.99,dz/RZ));b=(1-.09*math.sin(zz*pi)) if zz<0 else 1-.05*zz*zz;r=1-zz*zz-(x/(RX*b))**2;return Vector((x,C.y-RY*b*math.sqrt(max(.0,r))-e,z))
    v,f=bol(gz(0,1.575,.030),(.056,.058,.052),22,14);obj('neus',v,f,mat('neus','#ee8f62'),'hoofd')
    for s,sg in(('L',1),('R',-1)):
        v,f=bol((sg*.222,.0,1.575),(.026,.04,.055),14,10);obj('oor.'+s,v,f,huid,'hoofd')
        p=gz(sg*.128,1.525,-.018);v,f=bol(p,(.047,.030,.040),18,12,Matrix.Rotation(sg*.62,3,'Z'));obj('wang.'+s,v,f,wang,'hoofd')
        rz=Matrix.Rotation(sg*.30,3,'Z');p=gz(sg*.073,1.655,-.012);v,f=bol(p,(.049,.026,.066),24,16,rz);obj('oog.'+s,v,f,wit,'hoofd')
        # taartpunt-pupil
        pc=p+rz@Vector((-sg*.010,-.0265,-.012));n=26;V=[pc+rz@Vector((0,-.002,0))];w0=(math.radians(20) if sg>0 else math.radians(20))
        for i in range(n+1):a=w0+math.radians(42)+(2*pi-math.radians(42))*i/n;V.append(pc+rz@Vector((.024*math.cos(a),.0045*(math.cos(a)**2+math.sin(a)**2)*.9,.037*math.sin(a))))
        o=obj('pupil.'+s,V,[(0,i+2,i+1) for i in range(n)],zwart,'hoofd',smooth=False);o.shape_key_add(name='recht')
        for naam,dx,dz in(('KijkL',.0125,0),('KijkR',-.0125,0),('KijkO',0,.016),('KijkB',0,-.011)):   # L = rechts in beeld, zoals bij de handen
            k=o.shape_key_add(name=naam)
            for i,q in enumerate(V):
                a=rz.transposed()@(q-p);m=-sg*.010;x_,z_=a.x+max(-.017,min(.017,m+dx))-m,a.z+dz
                e=min(.96,(x_/.049)**2+(z_/.066)**2);k.data[i].co=p+rz@Vector((x_,-.026*math.sqrt(1-e)-.0045-.002*(i==0),z_))    # op de bolling van het oog
        # ooglid met vormsleutel
        lid=bol(p,(.054,.034,.071),24,16,rz)[0];lf=f;base=[p+Vector((0,.035,.055))+(q-p)*.25 for q in lid];o=obj('ooglid.'+s,base,lf,huid,'hoofd');o.shape_key_add(name='open');k=o.shape_key_add(name='Knipper')
        for i,q in enumerate(lid):k.data[i].co=q
        k=o.shape_key_add(name='Half')                                                                # bovenste deel dicht, bol en buiten lager: loom of tevreden, nooit boos
        for i,q in enumerate(lid):
            a=rz.transposed()@(q-p);z_=max(a.z,.024-.34*sg*a.x-5.5*a.x*a.x)
            k.data[i].co=p+rz@Vector((a.x,a.y,z_))
        wp=[]
        for i in range(13):
            u=-1+i/6;x=.047*u;z=.010-.030*u*u;wp.append(p+rz@Vector((x,-.034*math.sqrt(max(.02,1-(x/.054)**2-(z/.071)**2))-.004,z)))
        wv,wf=buis(wp,[.003,.0065]+[.0075]*9+[.0065,.003],10);o=obj('wimper.'+s,[p+Vector((0,.05,0))+(q-p)*.05 for q in wv],wf,haar,'hoofd');o.shape_key_add(name='open');k=o.shape_key_add(name='Knipper')
        for i,q in enumerate(wv):k.data[i].co=q
        pts=[gz(sg*x,z,.016) for x,z in((.022,1.738),(.05,1.758),(.09,1.757),(.128,1.728))];v,f=buis(pts,[.010,.019,.018,.007],12);o=obj('wenkbrauw.'+s,v,f,haar,'hoofd');o.shape_key_add(name='normaal');k=o.shape_key_add(name='Verrast');[setattr(k.data[i],'co',q+Vector((0,.004,.03))) for i,q in enumerate(v)]
        for naam,bi,bu in(('Frons',-.030,.010),('Zorg',.030,-.012)):                                  # binnenkant omlaag of omhoog
            k=o.shape_key_add(name=naam)
            for i,q in enumerate(v):u=max(0,min(1,(abs(q.x)-.022)/.106));k.data[i].co=q+Vector((-sg*.006*(naam=='Frons'),-.003,bi+(bu-bi)*u))
        # krulsnor
        pts=[];rad=[]
        for i in range(17):
            u=i/16;x=.006+.150*min(1,u*1.35);z=1.527-.028*math.sin(min(1,u*1.6)*pi*.5)+.0
            if u>.55:a=(u-.55)/.45*pi*1.35;x=.127+.034*math.sin(a);z=1.533-.034*math.cos(a)+.0
            else:x=.006+.121*(u/.55);z=1.531-.032*math.sin(u/.55*pi*.5)
            pts.append(gz(sg*x,z,.030+.012*(1-u)) if x<.17 else Vector((sg*x,gz(sg*.16,z).y-.02,z)));rad.append(.026*(1-u)**.55+.0045 if u<.98 else .003)
        rad[0]=.018;v,f=buis(pts,rad,14);obj('snor.'+s,v,f,haar,'hoofd')
    # haar: krullen rond zij- en achterkant
    L=[]
    for j,(z,ro) in enumerate(((1.70,.215),(1.63,.232),(1.56,.232),(1.49,.21))):
        for i in range(13-j):
            a=math.radians(-12+204*i/(12-j));y=C.y+ro*.95*math.sin(a)+.02;x=ro*1.0*math.cos(a);L.append(bol((x,y,z+.012*math.sin(i*2.1)),.050+.008*math.sin(i*1.7+j),12,8))
    L.append(bol((0,.025,1.70),(.198,.180,.160),28,14))
    for a_,r_,z_ in[(k*.9,.09,1.835) for k in range(7)]+[(k*.62+.2,.145,1.80) for k in range(10)]+[(0,0,1.85)]:L.append(bol((r_*math.cos(a_),.025+r_*.9*math.sin(a_),z_),.042,12,8))
    obj('krullen',*join(*L),haar,'hoofd')
    # mond: vlak op het gezicht met 4 vormen (dicht, oo, open, lach)
    n=36;rn=6
    def vorm(kind,a,r):
        c_,s_=math.cos(a),math.sin(a)
        if kind=='dicht':x=.060*c_*r;return x,1.468+.012*(abs(c_*r))**2+.0045*s_*r
        if kind=='oo':return .026*c_*r,1.452+.033*s_*r
        if kind=='open':return .050*c_*r,1.442+(.050 if s_<0 else .032)*s_*r
        x=.092*c_*r;return x,1.474+.020*(c_*r)**2+(.072 if s_<0 else .006)*s_*r
    def mond(nm,m,schaal,off,e,cl):
        def pts(kind):
            V=[]
            for j in range(rn+1):
                for i in range(n):x,z=vorm(kind,2*pi*i/n,j/rn);x,z=cl(kind,x,z);V.append(gz(x*schaal,z,e))
            return V
        fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(rn) for i in range(n)];o=obj(nm,pts('dicht'),fs,m,'hoofd');o.shape_key_add(name='dicht')
        for k in('oo','open','lach'):
            q=o.shape_key_add(name=k)
            for i,c in enumerate(pts(k)):q.data[i].co=c
        return o
    mond('mond',mondm,1,0,.004,lambda k,x,z:(x,z))
    ond=dict(dicht=1.468,oo=1.425,open=1.408,lach=1.420)
    mond('tong',tong,.62,0,.0075,lambda k,x,z:(x,min(z,ond[k]+(.0 if k=='dicht' else .001))) if k!='dicht' else (x*.3,1.4705))
    mond('tanden',wit,.80,0,.0085,lambda k,x,z:(x,max(z,dict(open=1.462,lach=1.462)[k]) if k in('open','lach') else z) if k in('open','lach') else (x*.2,1.4705))
    # ---- hoed
    T=Matrix.Rotation(math.radians(-7),3,'X')
    def hd(vf,base=(0,.0,1.755)):
        b=Vector(base);return [b+T@(q-b) for q in vf[0]],vf[1]
    n=40;V=[];F_=[]
    for r,dz in((.19,.0),(.25,-.004),(.30,-.008),(.325,.004),(.318,.016),(.29,.010),(.24,.014),(.19,.018)):
        for i in range(n):a=2*pi*i/n;V.append(Vector((r*math.cos(a),r*.95*math.sin(a),1.755+dz+(r-.19)*.42*abs(math.cos(a))**2-(r-.19)*.25*max(0,-math.sin(a)))))
    for j in range(7):
        for i in range(n):F_.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    obj('hoedrand',*hd((V,F_)),groen,'hoed')
    kn=lambda x:x
    v,f=lathe([(.212,1.755),(.208,1.80),(.195,1.87),(.17,1.94),(.14,1.985),(.10,2.0),(.04,1.985),(.005,1.975)],sy=.92,n=36);v=[Vector((q.x*(1-.22*max(0,(q.z-1.85)/.15)*(q.y<0)),q.y,q.z)) for q in v];obj('hoedbol',*hd((v,f)),groen,'hoed')
    L=[ring([((0,0,z),(.214-k,0,0),(0,(.214-k)*.92,0)) for z,k in((1.775,.004),(1.779,-.004),(1.792,-.004),(1.796,.004))],36),ring([((0,0,z),(.211-k,0,0),(0,(.211-k)*.92,0)) for z,k in((1.80,.004),(1.804,-.004),(1.815,-.004),(1.819,.004))],36)];obj('hoedkoord',*hd(join(*L)),rood,'hoed')
    bp=Vector((-.13,-.165,1.80))
    NV=60;pts=[bp+Vector((-.02*i/NV-.30*(i/NV)**1.6,.02+.10*i/NV,.37*math.sin(i/NV*pi*.62))) for i in range(NV+1)];R=[]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,NV)]-pts[max(i-1,0)]).normalized();u=i/NV;br=.010+.058*math.sin(pi*min(1,u**.75))**.8*(1-.42*max(0,1-abs(u-.52)/.03)-.3*max(0,1-abs(u-.74)/.025));x=d.cross(Vector((.25,1,0))).normalized();R.append((p+x*br*.25,x*br,x.cross(d)*.012))
    v,f=ring(R,12);obj('veer',v,f,veer,'veer');v,f=buis([p+Vector((0,-.014,0)) for p in pts],[.007*(1-i/(NV+8)) for i in range(NV+1)],8);obj('veerschacht',v,f,creme,'veer')
    L=[]
    for a in(-.9,.2,1.9,3.0):
        d=Vector((math.cos(a),-.25,math.sin(a)));e=Vector((-math.sin(a),0,math.cos(a)));L.append(ring([(bp+Vector((0,-.02,0))+d*.1*u,e*.034*w,Vector((0,.007,0))) for u,w in((0,.15),(.2,.9),(.35,.6),(.5,1),(.68,.55),(.85,.6),(1,.05))],10))
    obj('hulst',*join(*L),groend,'hoed');L=[bol(bp+Vector(q),.021,12,8) for q in((-.015,-.045,.012),(.022,-.045,.0),(.0,-.05,-.026))];obj('besjes',*join(*L),rood,'hoed')
    return ar,OB
VORM=('oo','open','lach')
def stel(ar,OB,mond=(0,0,0),knip=0,verr=0,frons=0):
    for n in('mond','tong','tanden'):
        for k,w in zip(VORM,mond):OB[n].data.shape_keys.key_blocks[k].value=max(0,min(1,float(w)))
    for s in'LR':
        k=knip if not isinstance(knip,tuple) else knip['LR'.index(s)]                               # open, half of dicht, zoals op een tekenvel
        for n in('ooglid.','wimper.'):OB[n+s].data.shape_keys.key_blocks['Knipper'].value=float(k>.75)
        OB['ooglid.'+s].data.shape_keys.key_blocks['Half'].value=float(.25<k<=.75)
        b=OB['wenkbrauw.'+s].data.shape_keys.key_blocks;b['Verrast'].value=verr;b['Frons'].value=max(0,frons);b['Zorg'].value=max(0,-frons,.45*(.25<k<=.75 and frons<=0))
def licht(sc,coll):
    for n,e,r,c in(('hoofdlicht',3.2,(50,0,35),(1,.93,.82)),('vullicht',.9,(65,0,-70),(.8,.85,1))):
        l=bpy.data.lights.new(n,'SUN');l.energy=e;l.color=c;l.angle=.05;o=bpy.data.objects.new(n,l);o.rotation_euler=[math.radians(a) for a in r];coll.objects.link(o)
