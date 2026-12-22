import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from scene import *; import mats
from mathutils import Vector
def machine(skip=lambda p:False):
    ob=load(skip,mats.mat)
    for o,p in ob.values():
        if p['fin'].startswith(('label','screen')): mats.uv_label(o,p)
    return ob
def cyc(col=(.30,.315,.32)):
    # floor and wall with a large radius sweep
    v=[];f=[];N=24;R=1.6;Y=2.6;W=9
    pr=[(-7,0)]+[(Y+R*math.sin(a*math.pi/2/N),R-R*math.cos(a*math.pi/2/N)) for a in range(N+1)]+[(Y+R,7)]
    for y,z in pr: v+=[(-W,y,z),(W,y,z)]
    for i in range(len(pr)-1): f.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new('cyc'); me.from_pydata(v,[],f); [setattr(q,'use_smooth',True) for q in me.polygons]
    o=bpy.data.objects.new('cyc',me); bpy.context.scene.collection.objects.link(o); m,n,b=mats.nt('cyc'); mats.setv(b,col=col,rough=.38); mats.smudge(n,b,.3,.5,3); me.materials.append(m); return o
def lights():
    c=(.47,.28,.5)
    area((-1.6,-3.0,2.6),c,1.8,95,(1,.97,.93)); area((3.0,-1.6,1.9),c,1.0,55,(.92,.96,1),2.0); area((.5,.6,3.4),c,2.6,70); area((-2.6,1.8,1.7),c,.6,45,(.95,.98,1),1.8); area((2.6,2.2,2.0),c,.8,45,(1,.98,.95),1.6)
def world(col=(.75,.8,.85),s=.28):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=s
def setup(w,h,spp,thr=.03):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=thr; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.transparent_max_bounces=16; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=6; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=6
    s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25; s.render.use_persistent_data=True; return s
