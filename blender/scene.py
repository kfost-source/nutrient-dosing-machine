import bpy,json,struct,os,math,sys
import numpy as np
import os as _o
R=_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.preferences.addon_enable(module='cycles')
    except Exception: pass
def load(skip=lambda p:False,mats=None):
    d=json.load(open(R+'/cad/parts.json'))['parts']; obs={}
    for p in d:
        if skip(p): continue
        b=open(R+'/cad/mesh/%04d.bin'%p['i'],'rb').read(); nv,nf=struct.unpack('<II',b[:8])
        v=np.frombuffer(b,'<f4',nv*3,8).reshape(-1,3)/1000; f=np.frombuffer(b,'<u4',nf*3,8+nv*12).astype('i4')
        me=bpy.data.meshes.new(p['name']); me.vertices.add(nv); me.vertices.foreach_set('co',v.ravel()); me.loops.add(nf*3); me.loops.foreach_set('vertex_index',f)
        me.polygons.add(nf); me.polygons.foreach_set('loop_start',np.arange(0,nf*3,3,dtype='i4')); me.update(calc_edges=True); me.validate()
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); 
        try: me.set_sharp_from_angle(angle=math.radians(28))
        except Exception: pass
        o=bpy.data.objects.new(p['name'],me)
        c=bpy.data.collections.get(p['grp']) or bpy.data.collections.new(p['grp'])
        if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
        c.objects.link(o); o['tag']=p['tag'];o['pn']=p['pn'];o['fin']=p['fin'];o['grade']=p['grade']; obs[p['name'] if p['name'] not in obs else p['name']+'#%d'%p['i']]=(o,p)
        if mats: me.materials.append(mats(p['fin']))
    return obs
def cam(loc,tgt,lens=50,name='Cam'):
    from mathutils import Vector
    c=bpy.data.cameras.new(name); c.lens=lens; o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def area(loc,tgt,size,power,col=(1,1,1),sy=None):
    from mathutils import Vector
    l=bpy.data.lights.new('Area','AREA'); l.energy=power; l.size=size; l.color=col
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('Area',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
