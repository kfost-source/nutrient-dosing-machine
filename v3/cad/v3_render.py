"""Angled pictures of the Version 3 layout with Blender's bpy. usage: python v3_render.py MODE OUT.png [samples]
MODE full = finished look; open = doors and skins off, parts new in Version 3 in orange; use = from the screen end, layout 2 additions in orange"""
import bpy,json,sys,math,os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
mode,out=sys.argv[1:3]; sm=int(sys.argv[3]) if len(sys.argv)>3 else 48; M=os.environ.get('V3OUT',os.path.join(os.path.dirname(os.path.abspath(__file__)),'mesh'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
C=dict(ss=((.62,.63,.64),.3,1),al=((.82,.83,.84),.45,0),dark=((.025,.028,.035),.45,0),pe_black=((.012,.012,.013),.42,0),pe_nat=((.72,.80,.76),.4,0),pc=((.9,.95,1),.03,0),rubber=((.03,.03,.03),.8,0),pp=((.02,.02,.022),.5,0),ppw=((.85,.85,.83),.45,0),nylon=((.03,.03,.035),.5,0),pvc=((.22,.24,.26),.5,0),abs=((.05,.05,.05),.5,0),absl=((.6,.62,.64),.5,0),blue=((.015,.12,.55),.35,0),red=((.6,.015,.015),.35,0),yel=((.8,.5,.01),.4,0),green=((.01,.32,.09),.4,0),orange=((.85,.22,.01),.4,0),tube=((.75,.8,.85),.15,0),tubeb=((.03,.22,.7),.3,0),bpt=((.75,.62,.4),.4,0),sil=((.8,.8,.78),.35,0),acr=((.85,.95,1),.05,0),motor=((.06,.06,.07),.35,.6),brass=((.7,.45,.12),.3,1),hdpe=((.86,.86,.84),.45,0),cable=((.015,.015,.015),.6,0),new=((.05,.42,.45),.4,0),screen=((.02,.1,.2),.1,0),amber=((.9,.4,.02),.3,0),grey=((.66,.68,.69),.5,0),liq=((.5,.75,.6),.1,0),liqs=((.4,.3,.1),.1,0),water=((.35,.65,.9),.05,0))
mats={}
def mat(k,over=None):
    key=k if over is None else over
    if key in mats: return mats[key]
    c,r,m=((.95,.23,.01),.38,0) if over=='hot' else ((.60,.62,.64),.55,0) if over=='pale' else C[k]
    x=bpy.data.materials.new(key); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if key in('pc','acr'): b.inputs['Alpha'].default_value=.035 if key=='pc' else .4
    if key in('pe_nat','hdpe'): b.inputs['Subsurface Weight'].default_value=.15
    if key=='screen': b.inputs['Emission Color'].default_value=(.01,.08,.16,1); b.inputs['Emission Strength'].default_value=1.0
    mats[key]=x; return x
idx=json.load(open(M+'/index.json'))
for q in idx:
    if q['grp']=='Fluids': continue
    if mode=='open' and (q['grp']=='Doors' or q['name'] in('Outlet panel','Rear skin','Top deck')): continue
    bpy.ops.wm.stl_import(filepath=M+'/'+q['f'],global_scale=.001); o=bpy.context.selected_objects[0]
    o.data.materials.clear(); o.data.materials.append(mat(q['fin'],'hot' if (mode=='open' and (q['new'] or q.get('lay2'))) or (mode=='use' and q.get('lay2') and q['fin']!='screen') else None))
    try: bpy.ops.object.shade_auto_smooth(angle=math.radians(32))
    except Exception: pass
def text(s,loc,size,rotz,fin='dark',rx=90):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=size; cu.align_x='CENTER'; cu.extrude=.0002; o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(math.radians(rx),0,math.radians(rotz)); cu.materials.append(mat(fin))
if mode!='open':
    text('NUTRIENT DOSING MACHINE  V3',(.52,-.0106,.96),.017,0,'ppw')
    for i,(z,y) in enumerate([(338,y) for y in(70,175,280,385,490)]+[(458,y) for y in(70,175,280,385)]): text('D' if i==4 else str(i+1 if i<4 else i),(.9135,y/1000,(z+35)/1000),.026,90,'red' if i==4 else 'dark')
for n,x in zip('ABC',(279,461,643)): text(n,(x/1000,.148 if mode!='open' else .0705,.997 if mode!='open' else .655),.04 if mode!='open' else .03,0,{'A':'green','B':'blue','C':'orange'}[n],0 if mode!='open' else 90) if mode!='open' else None
if mode!='open':
    for t_,y_,z_,sz,f_ in(('TANK B IS LOW',.28,.885,.021,'amber'),('Its light is on. Hold the wand in',.28,.858,.0115,'ppw'),('the filler: 8.5 L, measured for you',.28,.842,.0115,'ppw'),('A  71%     B  9%     C  64%',.28,.808,.0135,'ppw')): text(t_,(-.0066,y_,z_),sz,-90,f_)
    for t_,x_ in zip(('pH 4','pH 7','EC','RINSE','STORE'),(250,330,410,490,570)): text(t_,(x_/1000,.108,.9962),.016,0,'ppw',0)
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,0)); g=bpy.context.object; gm=bpy.data.materials.new('g'); gm.use_nodes=True; b=gm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.42,.44,.46,1) if mode!='open' else (.8,.81,.82,1); b.inputs['Roughness'].default_value=.6; g.data.materials.append(gm)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.86,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55 if mode=='full' else .8
def area(loc,to,size,e):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-.6,-2.2,2.6),(.5,.3,.5),1.6,75); area((-2.2,-.2,1.6),(.2,.3,.6),1.4,45 if mode=='use' else 0.1); area((2.8,-.8,1.8),(.5,.3,.5),1.4,45); area((.5,2.4,2.6),(.5,.3,.7),1.4,45)
cam=bpy.data.cameras.new('c'); cam.lens=62; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
tgt=Vector((.49,.27,.50)); co.location=Vector((1.95,-2.35,1.62)) if mode=='full' else Vector((-1.55,-1.95,1.85)) if mode=='use' else Vector((1.62,-2.62,1.55)); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=sm; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=12
sc.render.resolution_x,sc.render.resolution_y=(1600,1200); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.25
sc.render.filepath=out; bpy.context.view_layer.update()
pj=lambda p:(lambda v:[v.x*1600,(1-v.y)*1200])(world_to_camera_view(sc,co,Vector(p)/1000)); json.dump({k:pj(p) for k,p in dict(brk=(690,480,495),scale=(480,90,325),scale2=(600,90,330),pump=(276,130,486),mixer=(500,30,340),outlet=(660,20,430),series=(830,470,500),acid=(882,120,850),acid0=(745,30,900),fill=(300,372,500),x0=(-8,-20,0),x1=(971.5,-20,0),psu=(92,165,215),wps=(640,90,335),wand=(75,40,870),hose=(95,14,330),cup=(410,60,990),light=(461,185,994),cab=(15,520,600),drain=(240,-18,215),scr=(-7,200,840),mat=(640,100,990)).items()},open(out+'.json','w'))
bpy.ops.render.render(write_still=True)
