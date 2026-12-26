"""Houding van Onkel Wiener als simpel woordenboek; hd/vt = doelposities (m) t.o.v. de figuur, voorkant -Y."""
import bpy,math
from mathutils import Vector
from onkel3d import bouw,stel,licht
R_=math.radians
def scene(q,sp):
    global sc,ar,OB,cam,doel,P
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.preferences.addon_enable(module='cycles');sc=bpy.context.scene
    c=bpy.data.collections.new('Onkel');sc.collection.children.link(c);ar,OB=bouw(c);licht(sc,c);P=ar.pose.bones
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=.45
    for i,o in enumerate(bpy.data.objects):o.pass_index=i+1
    v=sc.view_layers[0];v.use_pass_z=v.use_pass_normal=v.use_pass_diffuse_color=v.use_pass_emit=v.use_pass_object_index=True
    r=sc.render;r.engine='CYCLES';sc.cycles.samples=sp;sc.cycles.use_denoising=True;sc.cycles.max_bounces=2;r.use_persistent_data=True;r.film_transparent=True;r.image_settings.media_type='MULTI_LAYER_IMAGE';r.image_settings.file_format='OPEN_EXR_MULTILAYER';r.image_settings.color_depth='16'
    r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=int(q*100)
    d=bpy.data.cameras.new('c');d.sensor_fit='VERTICAL';d.sensor_height=36;cam=bpy.data.objects.new('c',d);sc.collection.objects.link(cam);doel=bpy.data.objects.new('d',None);sc.collection.objects.link(doel);k=cam.constraints.new('TRACK_TO');k.target=doel;k.track_axis='TRACK_NEGATIVE_Z';k.up_axis='UP_Y';sc.camera=cam
    return sc,ar,OB
def kijk(p,q,l):cam.location=(p[0],-p[1],p[2]);doel.location=(q[0],-q[1],q[2]);cam.data.lens=l
def _doel(n,abs_,rot=(0,0,0)):
    b=P[n];m=b.bone.matrix_local.to_3x3();b.location=m.inverted()@(Vector(abs_)-b.bone.head_local)
    from mathutils import Euler
    b.rotation_mode='QUATERNION';b.rotation_quaternion=(m.inverted()@Euler([R_(a) for a in rot]).to_matrix()@m).to_quaternion()
from figuur_rust import RUST
def zet(p):
    p={**RUST,**p};r=P['root'];r.location=p['pos'];r.rotation_euler=(0,R_(p['kantel']),R_(p['draai']));k=p['rek'];r.scale=(k**-.5,k**-.5,k)
    # romp/hoofd: (voor-achter, zijwaarts, draaien) in graden
    for b,q in(('romp',p['romp']),('hoofd',p['hoofd'])):P[b].rotation_euler=(R_(q[0]),R_(q[2]),R_(q[1]))
    P['heup'].location=(p['heup'][0],p['heup'][2],-p['heup'][1]);P['hoed'].rotation_euler=(0,0,R_(p['hoed']));P['hoed'].location=(0,p['hoedop'],0);P['veer'].rotation_euler=(0,0,R_(p['veer']))
    for s in'LR':_doel('handdoel.'+s,p[s]);_doel('voetdoel.'+s,p['v'+s],p['r'+s]);P['hand.'+s].rotation_euler=(0,R_(p['t'+s]),R_(p['p'+s]));OB['hand.'+s].data.shape_keys.key_blocks['Wijs'].value=p['w'+s]
    for s in'LR':
        k=OB['pupil.'+s].data.shape_keys.key_blocks;x,z=p['kijk']
        for n,w in(('KijkL',x),('KijkR',-x),('KijkO',z),('KijkB',-z)):k[n].value=max(0,min(1,w))
    stel(ar,OB,p['mond'],p['knip'],p['verr'],p['frons'])
    # hL/hR = (x,y,z,kracht): waar de hand heen wijst, los van de onderarm; zo ligt een hand plat op wat hij aanraakt
    r=[s for s in'LR' if p.get('h'+s) and p['h'+s][3]>.01]
    if r:
        from mathutils import Matrix,Quaternion
        bpy.context.view_layer.update();W=(P['root'].matrix@P['root'].bone.matrix_local.inverted()).to_3x3().normalized()
        for s in r:
            b=P['hand.'+s];x,y,z,k=p['h'+s];B=b.matrix.copy();nu=B.to_3x3().col[1].normalized();d=Quaternion().slerp(nu.rotation_difference((W@Vector((x,y,z))).normalized()),min(1,k)).to_matrix().to_4x4();T=Matrix.Translation(B.translation);b.matrix=T@d@T.inverted()@B
