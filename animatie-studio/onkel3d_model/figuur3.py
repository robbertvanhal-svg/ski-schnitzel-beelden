"""Uitbreiding op figuur2.py: Onkel in lang ondergoed, sokken, skipak, lederhose erover, skischoenen met gespen, helm, skibril, wanten."""
import bpy,math
from mathutils import Vector,Matrix
import figuur as F,figuur2 as G
from onkel3d import hexc
pi=math.pi
EXTRA3=dict(sok=1,flap=0,pak=0,leder=0,laars=0,gesp=4,helm=0,bril=None,want=0,dikte=1.,skivast=None)
def scene(q,sp):
    global X;sc,ar,OB=G.scene(q,sp);c=bpy.data.collections['Onkel'];X={};D={k:o.data for k,o in OB.items()}
    def mat(n,k,r=.75):m=bpy.data.materials.new('OW '+n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=hexc(k);b.inputs['Roughness'].default_value=r;return m
    ROOD=mat('ondergoed','#d8483f');ROODD=mat('ondergoed boord','#b02f30');WIT=mat('knoopje','#fbf3e0');JAS=mat('skijas','#2f7fa8');GEEL=mat('skigeel','#f3c63f');BROEK=mat('skibroek','#33415e');SCHAAL=mat('skischoen','#eef0ea');ZOOL=mat('skischoenzool','#2c2a33');GESP=mat('gesp','#e2452f');HELM=mat('helm','#d5352c');LENS=mat('brilglas','#f39a2b',.2);RAND=mat('brilrand','#262431');GLANS=mat('brilglans','#fff0c4');WANT=mat('want','#e2452f');SOK=mat('skisok','#ece4d2');SOKK=[mat('sok%d'%i,k) for i,k in enumerate(('#e08a2e','#4e8f5a','#8a5aa8','#d8483f'))];HUID=OB['hand.L'].data.materials[0]
    def obj(n,v,f,m,w,mi=None,sm=True,kapot=None):
        me=bpy.data.meshes.new('X '+n);me.from_pydata([tuple(x) for x in v],[],f)
        for x in(m if isinstance(m,list) else [m]):me.materials.append(x)
        me.polygons.foreach_set('use_smooth',[sm]*len(f))
        if mi:me.polygons.foreach_set('material_index',mi)
        o=bpy.data.objects.new('X '+n,me);c.objects.link(o);o.parent=ar
        for i,x in enumerate(v):
            for b,g in({w:1} if isinstance(w,str) else w(Vector(x),i)).items():(o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i],g,'REPLACE')
        o.modifiers.new('s','ARMATURE').object=ar;X[n]=o;return o
    def kopie(n,bron,m,op=0.,quilt=0.,per=.075):
        s=OB[bron];me=s.data;N=[v.normal.copy() for v in me.vertices];V=[v.co+N[i]*(op+quilt*abs(math.sin(pi*v.co.z/per))) for i,v in enumerate(me.vertices)];g={k.index:k.name for k in s.vertex_groups}
        return obj(n,V,[tuple(p.vertices) for p in me.polygons],m,lambda x,i:{g[e.group]:e.weight for e in me.vertices[i].groups})
    def ring(R,n=24,cap=True):
        v=[];f=[]
        for p,ax,ay in R:v+=[Vector(p)+Vector(ax)*math.cos(2*pi*i/n)+Vector(ay)*math.sin(2*pi*i/n) for i in range(n)]
        for j in range(len(R)-1):f+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
        if cap:f+=[tuple(range(n-1,-1,-1)),tuple(range(len(v)-n,len(v)))]
        return v,f
    def buis(P,r,n=22,up=(0,0,1)):
        P=[Vector(p) for p in P];R=[]
        for i,p in enumerate(P):
            d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();x=d.cross(Vector(up)).normalized();y=x.cross(d);q=r[i] if isinstance(r,list) else r;R.append((p,x*q,y*q))
        return ring(R,n)
    def bol(c_,r,n=24,k=14,fn=None,rot=None):
        v=[]
        for j in range(k+1):
            for i in range(n):
                t,a=pi*j/k,2*pi*i/n;q=Vector((r[0]*math.sin(t)*math.cos(a),r[1]*math.sin(t)*math.sin(a),r[2]*math.cos(t)));q=fn(q) if fn else q;v.append(Vector(c_)+(rot@q if rot else q))
        return v,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(k) for i in range(n)]
    def join(*L):
        V,Fc=[],[]
        for v,f in L:o=len(V);V+=list(v);Fc+=[tuple(i+o for i in q) for q in f]
        return V,Fc
    lp=lambda a,b,u:Vector(a).lerp(Vector(b),u)
    def twee(b1,b2,A,B,lo,hi):
        A,B=Vector(A),Vector(B);d=B-A;L=d.length;d.normalize()
        def g(x,i):u=max(0,min(1,((x-A).dot(d)/L-lo)/(hi-lo)));u=u*u*(3-2*u);return {b1:1-u,b2:u}
        return g
    # --- romp
    kopie('o romp','overhemd',ROOD,.0);kopie('o broek','broek',ROOD,-.004)
    L=[bol((0,-(.86*r+.012),z),(.014,.009,.014),10,6) for z,r in((1.215,.262),(1.12,.305),(1.02,.325),(.92,.318))];obj('o knopen',*join(*L),WIT,lambda x,i:{'romp':1} if x.z>.96 else {'heup':1})
    obj('o kraag',*ring([((0,0,z),(r,0,0),(0,r*.9,0)) for z,r in((1.30,.125),(1.335,.118),(1.36,.112))]),ROODD,'romp')
    kopie('j romp','overhemd',JAS,.006,.016,.082);kopie('j broek','broek',BROEK,-.002)
    obj('j kraag',*ring([((0,0,z),(r,0,0),(0,r*.92,0)) for z,r in((1.27,.165),(1.31,.158),(1.35,.150),(1.385,.148),(1.39,.13))]),JAS,'romp');
    v,f=ring([((0,.0,z),(r,0,0),(0,r*.86,0)) for z,r in((1.175,.304),(1.18,.309),(1.205,.297),(1.21,.292))],40);obj('j streep',v,f,GEEL,'romp')
    v,f=buis([(0,-(.86*r+.030),z) for z,r in((1.30,.15),(1.25,.215),(1.20,.262),(1.12,.300),(1.05,.318),(.95,.318))],.007,8,(1,0,0));obj('j rits',v,f,GEEL,'romp')
    # billenflap
    v=[];f=[]
    def achter(x,z,e):r=.322+e;return Vector((x,.86*math.sqrt(max(0,r*r-x*x)),z))
    n=12
    for z0,z1,e,nm,m in((.80,.98,.010,'flap dicht',ROODD),(.81,.97,.006,'flap wit',WIT)):
        v=[achter(-.155+.31*i/n,z0+(z1-z0)*j/6,e) for j in range(7) for i in range(n+1)];f=[(j*13+i,j*13+i+1,(j+1)*13+i+1,(j+1)*13+i) for j in range(6) for i in range(n)];obj(nm,v,f,m,'heup')
    v=[];
    for j in range(7):
        for i in range(n+1):p=achter(-.155+.31*i/n,.80,.012);v.append(p+Vector((0,.07*math.sin(j/6*1.5),-.17*j/6)))
    obj('flap open',v,f,ROODD,'heup')
    L=[]   # hartjes op de witte onderbroek
    for x,z in((-.09,.92),(.0,.86),(.09,.92),(-.05,.83),(.06,.835)):
        P=[(0,-.32),(-.3,.02),(-.27,.24),(-.1,.27),(0,.14),(.1,.27),(.27,.24),(.3,.02)];L.append(([achter(x+a*.075,z+b*.075,.011) for a,b in P],[tuple(range(8))]))
    obj('flap hart',*join(*L),ROOD,'heup',sm=False)
    J=lambda n,h=1:ar.data.bones[n].head_local if h else ar.data.bones[n].tail_local
    for s,sg in(('L',1),('R',-1)):
        S,El,Po=J('bovenarm.'+s),J('onderarm.'+s),J('hand.'+s);d=(El-S).normalized();ga=twee('bovenarm.'+s,'onderarm.'+s,S,El,.78,1.22)
        A=[lp(S-d*.05,El,i/12) for i in range(13)]+[lp(El,Po,i/10) for i in range(1,11)];m=len(A)
        obj('o arm.'+s,*buis(A,[.062,.082,.090]+[.090-.022*i/(m-4) for i in range(m-3)]),ROOD,ga);q=(Po-El).normalized()
        obj('o boord.'+s,*buis([Po-q*.045,Po-q*.04,Po-q*.005,Po],[.066,.074,.074,.064]),ROODD,'onderarm.'+s)
        A=[lp(S-d*.05,El,i/22) for i in range(23)]+[lp(El,Po,i/20) for i in range(1,20)];m=len(A);r=[.050,.066]+[((.112-.018*i/m)+.012*abs(math.sin(i*pi/6)))*(.68+.32*min(1,i/9)) for i in range(2,m)];obj('j arm.'+s,*buis(A,r),JAS,ga,mi=None)
        obj('j boord.'+s,*buis([Po-q*.06,Po-q*.055,Po-q*.012,Po-q*.006],[.080,.096,.096,.08]),GEEL,'onderarm.'+s)
        # want: opgeblazen hand + kap
        vo=Vector((0,-1,0));vo=(vo-q*vo.dot(q)).normalized();QQ=Matrix((vo,q.cross(vo),q)).transposed();obj('want.'+s,*join(bol(Po+q*.105,(.082,.056,.100),20,14,None,QQ),bol(Po+q*.080+vo*.075,(.034,.034,.060),14,10,None,QQ@Matrix.Rotation(.45,3,'Y'))),WANT,'hand.'+s);obj('want kap.'+s,*buis([Po-q*.075,Po-q*.07,Po+q*.01,Po+q*.02],[.088,.108,.092,.07]),BROEK,'hand.'+s)
        H,K,En=J('bovenbeen.'+s),J('onderbeen.'+s),J('onderbeen.'+s,0);gb=twee('bovenbeen.'+s,'onderbeen.'+s,H,K,.80,1.22)
        P=[lp(H,K,-.05+1.05*i/12) for i in range(13)]+[lp(K,En,i/10) for i in range(1,11)];m=len(P)
        obj('o been.'+s,*buis(P,[.115,.135]+[.132-.052*(i/(m-3)) for i in range(m-2)],24,(0,1,0)),ROOD,gb);e=(En-K).normalized();obj('o beenboord.'+s,*buis([En-e*.05,En-e*.045,En-e*.005,En],[.076,.088,.088,.074],22,(0,1,0)),ROODD,'onderbeen.'+s)
        obj('j been.'+s,*buis(P,[.12,.143]+[.142-.004*i/m+.006*abs(math.sin(i*pi/4)) for i in range(m-2)],24,(0,1,0)),BROEK,gb)
        # voet / sokken
        x=sg*.165
        def voet(k):
            sch=ring([((x,.01,z),(r*k,0,0),(0,r*k*1.1,0)) for z,r in((.27,.074),(.20,.076),(.12,.080),(.06,.082),(.01,.075))],22);tn=bol((x,-.095,.062),(.082*k,.150*k,.060*k),24,14,lambda q:Vector((q.x*(1+.12*(q.y<-.05)),q.y,max(q.z,-.055))));return join(sch,tn)
        T=[bol((x+sg*(-.052+.030*i),-.235+.012*i*i*.8,.060),((.034 if i==0 else .024),.034,.030),12,8) for i in range(5)];obj('voet.'+s,*join(voet(.96),*T),HUID,'voet.'+s)
        for i,(k,mm) in enumerate(((1.06,SOK),(1.24,SOKK[0]),(1.44,SOKK[1]),(1.66,SOKK[2]))):
            v,f=voet(k);zz=min(q.z for q in v);v=[q-Vector((0,0,zz-.004)) for q in v];obj(f'sok{i+1}.'+s,v,f,mm,'voet.'+s);t=.30+.02*(i>0);v,f=ring([((x,.01,z),(r,0,0),(0,r*1.08,0)) for z,r in((t-.05,.086*k),(t-.045,.096*k),(t,.098*k),(t+.004,.082*k))],22);obj(f'sokb{i+1}.'+s,v,f,(WIT if i else GESP),'voet.'+s)
        # skischoen: de schacht kantelt met het scheenbeen mee, anders steekt de broek erdoor zodra hij door de knieën gaat
        gs=lambda x,i,s=s:(lambda u:{'voet.'+s:1-u,'onderbeen.'+s:u})(max(0,min(1,(x.z-.20)/.14)))
        kz=.0;R=[((x,-.02-.10*u,.10+.34*u),(.112+.010*u,0,0),(0,.128+.006*u,0)) for u in(0,.2,.45,.7,.92,1)]
        sch=ring(R,26);neus=bol((x,-.105,.085),(.118,.215,.105),26,16,lambda q:Vector((q.x,q.y*(1 if q.y<0 else .9),max(q.z,-.055))));obj('laars.'+s,*join(sch,neus),SCHAAL,gs)
        R=[((x,-.125-.0*u,.43+.05*u),(.112-.01*u,0,0),(0,.125-.01*u,0)) for u in(0,.5,1)];obj('laars manchet.'+s,*ring(R,26),ZOOL,gs)
        def zl(z,k):return((x,-.10,z),(.122*k,0,0),(0,.25*k,0))
        obj('laars zool.'+s,*ring([zl(0,.95),zl(.006,1),zl(.04,1),zl(.046,.96)],30),ZOOL,'voet.'+s)
        obj('laars band.'+s,*join(ring([((x,-.02-.10*u,.10+.34*u),(.128+.010*u,0,0),(0,.144+.006*u,0)) for u in(.80,.82,.93,.95)],26),bol((x,-.316,.045),(.06,.03,.022),12,8)),GESP,gs)
        for i,(y,z,w) in enumerate(((-.262,.150,.105),(-.205,.215,.112),(-.196,.300,.126),(-.224,.372,.128))):
            pts=[(x+w*math.sin(a),y+.10*(1-math.cos(a))+(-.012),z) for a in[-1.35+2.7*j/12 for j in range(13)]];dicht=join(buis(pts,.013,8),bol((x+sg*.03,y-.022,z),(.036,.014,.021),12,8));obj(f'gesp{i} dicht.'+s,*dicht,GESP,gs)
            pp=[(x+sg*(.105+.10*u),y+.06-.05*u,z+.055*math.sin(u*2.2)) for u in[j/8 for j in range(9)]];obj(f'gesp{i} open.'+s,*join(buis(pp,.012,8),bol(pp[-1],(.030,.014,.022),12,8)),GESP,gs)
    # bretels over de dikke jas
    for n,o in OB.items():
        if n.startswith(('bretel.','gespen.','borststuk')) or n in('edelweiss borst','edelweisshart borst'):
            for w in o.data.vertices:
                r=math.hypot(w.co.x,w.co.y)
                if r>.05:e=.032*min(1,max(0,(1.31-w.co.z)/.06));w.co.x*=1+e/r;w.co.y*=1+e/r
                w.co.z+=.034*max(0,min(1,(w.co.z-1.22)/.06))
                if n.startswith('bretel.') and w.co.y<-.02:      # iets naar binnen, vrij van de mouwen, en weer buitenop de ronding van de jas
                    R0=math.hypot(w.co.x,w.co.y/.86);x=w.co.x*(1-.24*max(0,min(1,(w.co.z-1.06)/.08))*max(0,min(1,(1.31-w.co.z)/.06)));w.co.y=-.86*math.sqrt(max(0,R0*R0-x*x));w.co.x=x
    # --- helm
    v,f=bol((0,.012,1.735),(.285,.292,.225),44,24);z0=lambda y:1.735-.012 if y<-.05 else 1.735-.012-.12*min(1,(y+.05)/.12)
    v=[Vector((q.x,q.y,max(q.z,z0(q.y)))) for q in v];obj('helm',v,f,HELM,'hoofd')
    L=[ring([((0,.012,z),(r,0,0),(0,r*1.025,0)) for z,r in((1.720,.284),(1.722,.297),(1.748,.297),(1.752,.284))],44)];obj('helm rand',*join(*L),WIT,'hoofd')
    S_=[]
    for x in(-.075,.075):
        pts=[(x,.012-.297*math.sin(a)*math.sqrt(1-(x/.285)**2),1.735+.230*math.cos(a)*math.sqrt(1-(x/.285)**2)) for a in[-1.25+2.55*j/18 for j in range(19)]];S_.append(buis(pts,.012,8,(1,0,0)))
    obj('helm strepen',*join(*S_),WIT,'hoofd')
    L=[bol((sg*.262,.015,1.615),(.045,.095,.105),16,12) for sg in(1,-1)];obj('helm oren',*join(*L),ZOOL,'hoofd')
    pts=[(.245*math.cos(a),-.045-.02*math.sin(-a),1.53+.175*math.sin(a)) for a in[pi+pi*j/16 for j in range(17)]];obj('helm band',*buis(pts,.011,8,(0,1,0)),ZOOL,'hoofd')
    # --- skibril: nulstand = voor de ogen
    def lens(kx,kz,e):
        v=[];f=[];n=40;m=7
        for j in range(m+1):
            for i in range(n):
                a=2*pi*i/n;r=j/m;u=abs(math.cos(a))**.6*math.copysign(1,math.cos(a))*kx*r;w=abs(math.sin(a))**.75*math.copysign(1,math.sin(a))*kz*r;w-=.028*max(0,1-abs(u)/.06)*(w<0)*-1*r
                v.append(Vector((u,-.245-e+.9*u*u*1.9,1.652+w)))
        return v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m) for i in range(n)]
    v1,f1=lens(.190,.092,.014);v2,f2=lens(.190,.092,-.05);o=len(v1);rand_=[(o-40+i,o-40+(i+1)%40,2*o-40+(i+1)%40,2*o-40+i) for i in range(40)];obj('bril rand',v1+v2,f1+[tuple(q+o for q in t) for t in f2]+rand_,RAND,'hoofd');obj('bril glas',*lens(.170,.072,.024),LENS,'hoofd')
    L=[]
    for x0 in(-.10,-.055):
        w=.017 if x0<-.08 else .008;P=[(x0-.02,-.045),(x0-.02+w,-.045),(x0+.03+w,.045),(x0+.03,.045)];L.append(([Vector((a,-.245-.030+.9*a*a*1.9,1.652+b)) for a,b in P],[(0,1,2,3)]))
    obj('bril glans',*join(*L),GLANS,'hoofd',sm=False)
    obj('bril band',*ring([((0,.012,z),(.300,0,0),(0,.307,0)) for z in(1.640,1.645,1.695,1.70)],44,False),RAND,'hoofd')
    for i,o in enumerate(bpy.data.objects):o.pass_index=i+1
    OB.update({'X '+k:o for k,o in X.items()});return sc,ar,OB
HEMD=('overhemd','mouw.','omslag.','kraag.','knoop ');LEDER=('broek','broekband','bretel.','gespen.','borststuk','edelweiss','latz','stiksel.','broekspijp.','zoom.');SCHOEN=('schoen.','zool.','veters.','sok.','knie.');RESTZAK=('borstzak',)
def zet(p):
    q={**G.F.RUST,**G.EXTRA,**EXTRA3,**p};G.zet({k:v for k,v in q.items() if k not in EXTRA3});OB=F.OB
    vis={}
    for n in OB:
        if n.startswith('X '):
            k=n[2:];a=False
            if k.startswith('o '):a=not q['pak']
            elif k.startswith('j '):a=q['pak']
            elif k=='flap dicht':a=not q['pak'] and not q['flap']
            elif k.startswith('flap'):a=not q['pak'] and q['flap']
            elif k.startswith('voet.'):a=q['sok']==0 and not q['laars']
            elif k.startswith('sok'):a=not q['laars'] and q['sok']>0 and k[3+(k[3]=='b')]==str(int(q['sok']))
            elif k.startswith('laars'):a=q['laars']
            elif k.startswith('gesp'):a=q['laars'] and (int(k[4])<q['gesp'])==('dicht' in k)
            elif k.startswith('helm'):a=q['helm']
            elif k.startswith('bril'):a=q['bril'] is not None and (k!='bril band' or 1)
            elif k.startswith('want'):a=q['want']
            OB[n].hide_render=not a
        elif n.startswith('P '):pass
        else:
            if n.startswith('hand.'):OB[n].hide_render=bool(q['want'])
            elif n.startswith('onderarm.'):OB[n].hide_render=True
            elif n.startswith(HEMD) or n.startswith(SCHOEN):OB[n].hide_render=True
            elif n.startswith(LEDER):OB[n].hide_render=not q['leder']
            elif n.startswith(RESTZAK):OB[n].hide_render=True
    for n in G.ZAK:OB[n].hide_render=True
    if q['helm']:OB['veer'].hide_render=OB['veerschacht'].hide_render=False
    for n in('hoed','helm') :pass
    if q['skivast']:
        for s,(x,y) in zip('LR',q['skivast']):G.PR['ski.'+s].matrix_local=Matrix.Translation((x,y-.05,-.005))
    b=q['bril'] or 0   # 0 = voor de ogen, 1 = omhoog op de helm
    for k in('rand','glas','glans','band'):
        o=X['bril '+k];ar=o.parent;M=Matrix.Identity(4)
        if b:c_=Vector((0,.012,1.70));M=Matrix.Translation(c_)@Matrix.Rotation(-math.radians(36)*b,4,'X')@Matrix.Scale(1+.07*b,4)@Matrix.Translation(-c_)
        # beweging gebeurt vóór het skelet: basisvorm verplaatsen
        if 'b0' not in o:o['b0']=[x for w in o.data.vertices for x in w.co]
        B=o['b0'];W_=[M@Vector(B[i:i+3]) for i in range(0,len(B),3)];o.data.vertices.foreach_set('co',[x for w in W_ for x in w]);o.data.update()
