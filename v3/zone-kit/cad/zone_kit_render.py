"""Angled cutaway picture of the crop-zone kit with Blender's bpy. usage: python zone_kit_render.py MESHDIR OUT.png [samples]"""
import bpy,json,sys,math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
M,out=sys.argv[1:3]; sm=int(sys.argv[3]) if len(sys.argv)>3 else 48
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
C=dict(ss=((.62,.63,.64),.3,1),al=((.82,.83,.84),.45,0),dark=((.025,.028,.035),.45,0),pe_black=((.012,.012,.013),.42,0),pe_nat=((.72,.80,.76),.4,0),pc=((.9,.95,1),.03,0),rubber=((.03,.03,.03),.8,0),pp=((.02,.02,.022),.5,0),ppw=((.85,.85,.83),.45,0),nylon=((.03,.03,.035),.5,0),pvc=((.22,.24,.26),.5,0),abs=((.05,.05,.05),.5,0),absl=((.6,.62,.64),.5,0),blue=((.015,.12,.55),.35,0),red=((.6,.015,.015),.35,0),yel=((.8,.5,.01),.4,0),green=((.01,.32,.09),.4,0),orange=((.85,.22,.01),.4,0),tube=((.75,.8,.85),.15,0),tubeb=((.03,.22,.7),.3,0),bpt=((.75,.62,.4),.4,0),sil=((.8,.8,.78),.35,0),acr=((.85,.95,1),.05,0),motor=((.06,.06,.07),.35,.6),brass=((.7,.45,.12),.3,1),hdpe=((.86,.86,.84),.45,0),cable=((.015,.015,.015),.6,0),new=((.05,.42,.45),.4,0),screen=((.02,.1,.2),.1,0),amber=((.9,.4,.02),.3,0),grey=((.66,.68,.69),.5,0),liq=((.5,.75,.6),.1,0),liqs=((.4,.3,.1),.1,0),water=((.35,.65,.9),.05,0))
C.update(pc2=((.8,.88,.92),.15,0),hose=((.03,.10,.28),.45,0),pvcg=((.45,.47,.48),.45,0),stone=((.35,.42,.55),.95,0),tubeb=((.05,.05,.06),.5,0),water=((.35,.62,.72),.02,0),drum=((.02,.021,.023),.5,0))
C.update(pcb=((.010,.085,.035),.32,0),chip=((.020,.021,.022),.45,0),plugg=((.03,.33,.10),.4,0),capt=((.22,.12,.07),.5,0),capb=((.55,.50,.42),.5,0),capw=((.74,.74,.70),.35,.4),gold=((.80,.56,.18),.25,1),zinc=((.60,.62,.64),.3,1))
mats={}
def mat(k):
    if k in mats: return mats[k]
    c,r,m=C.get(k,((.5,.5,.5),.5,0)); x=bpy.data.materials.new(k); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if k=='water': b.inputs['Alpha'].default_value=.16
    if k=='green': b.inputs['Emission Color'].default_value=(.05,.9,.2,1); b.inputs['Emission Strength'].default_value=2
    mats[k]=x; return x
view=sys.argv[4] if len(sys.argv)>4 else ''
for q in json.load(open(M+'/index.json')):
    if view=='board' and q['name'].startswith(('Kit control box lid','Lid screw M4','Status light','Reset button')): continue
    bpy.ops.wm.stl_import(filepath=M+'/'+q['f'],global_scale=.001); o=bpy.context.selected_objects[0]; o.data.materials.clear(); o.data.materials.append(mat(q['fin']))
    try: bpy.ops.object.shade_auto_smooth(angle=math.radians(32))
    except Exception: pass
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,0)); g=bpy.context.object; gm=bpy.data.materials.new('g'); gm.use_nodes=True; b=gm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.62,.64,.66,1); b.inputs['Roughness'].default_value=.6; g.data.materials.append(gm)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
def area(loc,to,size,e):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-1.2,-2.2,2.4),(0,0,.5),1.4,90); area((1.8,-1.6,1.6),(0,0,.5),1.2,55); area((.2,2.2,2.4),(0,0,.8),1.2,50); area((-.2,-.9,.55),(0,.1,.35),.5,9)
cam=bpy.data.cameras.new('c'); cam.lens=62; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; tgt=Vector((.02,-.03,.52)); co.location=Vector((-1.45,-2.45,1.75)); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler()
if view=='board': tgt=Vector((.055,-.055,1.0)); co.location=Vector((-.12,-.55,1.62)); cam.lens=70; co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=sm; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=12
sc.render.resolution_x,sc.render.resolution_y=(1600,1200); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35; sc.render.filepath=out; bpy.context.view_layer.update()
pj=lambda p:(lambda v:[v.x*1600,(1-v.y)*1200])(world_to_camera_view(sc,co,Vector(p)/1000)); json.dump({k:pj(p) for k,p in dict(meter=(-60,-90,1000),float_=(-20,-30,850),overflow=(330,0,866),ph=(-150,40,300),ec=(-105,40,220),pump=(-60,-160,40),stone=(90,20,50),box=(60,-105,990),air=(100,20,985),leak=(0,-370,15),dip=(-60,50,150),gap=(-60,-55,940),hose=(-60,-430,300),out=(-110,-330,800)).items()},open(out+'.json','w')); bpy.ops.render.render(write_still=True)
