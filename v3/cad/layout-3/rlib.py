"""Blender helpers: materials, lights, instanced meshes."""
import bpy,json,math,os,sys
from mathutils import Vector,Matrix
# colour, roughness, metallic, extras
C=dict(ss=((.58,.585,.59),.27,1),zinc=((.60,.62,.64),.30,1),chrome=((.72,.73,.74),.12,1),chromeb=((.02,.02,.022),.32,.3),al=((.70,.71,.72),.34,1),silver=((.63,.64,.655),.36,.9),brass=((.72,.47,.16),.28,1),
 white=((.80,.81,.80),.42,0),dark=((.022,.025,.030),.42,0),grey=((.50,.52,.53),.48,0),greyl=((.64,.66,.66),.45,0),pe_black=((.013,.013,.014),.40,0),pe_nat=((.74,.80,.77),.36,0),hdpe=((.82,.82,.79),.40,0),pp=((.018,.018,.02),.46,0),ppw=((.80,.80,.78),.38,0),nylon=((.02,.02,.021),.52,0),pvc=((.24,.26,.28),.42,0),
 absl=((.55,.57,.58),.5,0),rubber=((.022,.022,.023),.78,0),rubberg=((.13,.135,.14),.72,0),coil=((.012,.10,.42),.36,0),motorp=((.045,.047,.05),.33,.2),motor=((.05,.05,.052),.42,.5),blue=((.012,.12,.55),.35,0),red=((.58,.015,.012),.36,0),redm=((.60,.012,.010),.30,0),redw=((.6,.02,.02),.4,0),yel=((.86,.55,.01),.38,0),green=((.01,.30,.09),.38,0),orange=((.86,.23,.01),.38,0),
 tube=((.80,.85,.88),.12,0),tubeb=((.02,.16,.60),.22,0),bpt=((.76,.62,.40),.42,0),sil=((.80,.80,.77),.38,0),cable=((.018,.018,.019),.6,0),pc=((.92,.96,1),.03,0),acr=((.86,.95,1),.03,0),smoke=((.10,.11,.12),.08,0),glassb=((.35,.6,.9),.05,0),glassk=((.004,.004,.005),.04,0),screen=((.02,.1,.2),.1,0),light=((1,.96,.88),.3,0),
 ink=((.012,.012,.014),.5,0),labelw=((.86,.86,.85),.45,0),lens_g=((.02,.55,.10),.15,0),lens_a=((.95,.38,.01),.15,0),lens_r=((.75,.015,.01),.15,0),lens_b=((.02,.18,.8),.15,0),lens_y=((.95,.6,.02),.15,0),foam=((.03,.03,.032),.9,0),paper=((.8,.74,.6),.7,0),
 liq=((.42,.70,.50),.05,0),liqs=((.4,.3,.1),.1,0),water=((.35,.65,.9),.05,0),weld=((.50,.49,.47),.42,1),mat=((.03,.033,.037),.62,0),teal=((.02,.30,.32),.4,0),
 pcb=((.010,.085,.035),.32,0),chip=((.020,.021,.022),.45,0),plugg=((.03,.33,.10),.4,0),capt=((.22,.12,.07),.5,0),capb=((.55,.50,.42),.5,0),capw=((.74,.74,.70),.35,.4),gold=((.80,.56,.18),.25,1),
 violet=((.22,.05,.42),.35,0),pink=((.80,.22,.36),.35,0),slate=((.085,.115,.155),.45,0))
_m={}
def mat(k):
    if k in _m: return _m[k]
    c,r,m=C[k]; x=bpy.data.materials.new(k); x.use_nodes=True; nt=x.node_tree; b=nt.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=(*c,1); I['Roughness'].default_value=r; I['Metallic'].default_value=m
    if k in('pc',): I['Alpha'].default_value=.05
    if k in('acr',): I['Alpha'].default_value=.22
    if k in('smoke',): I['Alpha'].default_value=.45
    if k in('tube',): I['Alpha'].default_value=.55
    if k in('glassb',): I['Alpha'].default_value=.6
    if k in('liq','water','liqs'): I['Alpha'].default_value=.35
    if k in('pe_nat','hdpe','ppw','sil','bpt'): I['Subsurface Weight'].default_value=.12; I['Subsurface Radius'].default_value=(.004,.004,.004)
    if k in('white','greyl','grey','dark'): # powder coat: fine orange peel
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=900; g=nt.nodes.new('ShaderNodeBump'); g.inputs['Strength'].default_value=.05; g.inputs['Distance'].default_value=.0004; nt.links.new(n.outputs[0],g.inputs['Height']); nt.links.new(g.outputs[0],I['Normal'])
    if k in('ss','al','silver'): I['Anisotropic'].default_value=.5
    if k in('lens_g','lens_a','lens_r','lens_b','lens_y','light','screen'):
        I['Emission Color'].default_value=(*c,1); I['Emission Strength'].default_value=dict(light=2.5,screen=1,lens_g=.9).get(k,.18)
    _m[k]=x; return x
def scene(w=1600,h=1200,samples=64,floor=(.55,.56,.57),bg=.6):
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.max_bounces=8; sc.cycles.transparent_max_bounces=24; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03
    sc.render.resolution_x,sc.render.resolution_y=w,h; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.2
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; B=nt.nodes['Background']; g=nt.nodes.new('ShaderNodeTexGradient'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,math.radians(-90),0); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.35,.37,.40,1); r.color_ramp.elements[1].color=(1,1,1,1); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],B.inputs[0]); B.inputs[1].default_value=bg
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0)); o=bpy.context.object; m=bpy.data.materials.new('floor'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*floor,1); b.inputs['Roughness'].default_value=.45; o.data.materials.append(m)
    return sc
def area(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('a',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
_me={}
def mesh(path):
    if path in _me: return _me[path]
    bpy.ops.wm.stl_import(filepath=path,global_scale=.001); o=bpy.context.selected_objects[0]
    try: bpy.ops.object.shade_auto_smooth(angle=math.radians(28))
    except Exception: pass
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.materials.clear(); me.materials.append(None); bpy.data.objects.remove(o); _me[path]=me; return me
def add(path,fin,M=None,name='p'):
    o=bpy.data.objects.new(name,mesh(path)); bpy.context.scene.collection.objects.link(o); o.material_slots[0].link='OBJECT'; o.material_slots[0].material=mat(fin)
    if M: o.matrix_world=Matrix(M)
    return o
def camera(loc,tgt,lens=62,dof=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_start=.01; o=bpy.data.objects.new('c',c); sc=bpy.context.scene; sc.collection.objects.link(o); sc.camera=o; o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if dof: c.dof.use_dof=True; c.dof.focus_distance=(Vector(tgt)-Vector(loc)).length; c.dof.aperture_fstop=dof
    return o
def go(out): bpy.context.scene.render.filepath=out; bpy.ops.render.render(write_still=True)
