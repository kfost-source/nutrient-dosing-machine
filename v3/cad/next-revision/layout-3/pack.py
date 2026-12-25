"""Smooth-shaded copies of every mesh in one Blender library, so each picture loads in seconds."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rlib import *
M=os.environ.get('V3OUT',os.path.join(os.path.dirname(os.path.abspath(__file__)),'build','mesh')); L=M+'/pack.blend'; idx=json.load(open(M+'/index.json')); ks={q['f'][:-4] for q in idx if q['grp']!='Fluids'}; old={}
bpy.ops.wm.read_factory_settings(use_empty=True)
if os.path.exists(L):
    t=os.path.getmtime(L); new=[k for k in ks if os.path.getmtime('%s/%s.stl'%(M,k))>t]
    with bpy.data.libraries.load(L) as (a,b): b.meshes=[n for n in a.meshes if n in ks and n not in new]
have={m.name for m in bpy.data.meshes}
for k in sorted(ks-have):
    me=mesh('%s/%s.stl'%(M,k)); [bpy.data.meshes.remove(x) for x in list(bpy.data.meshes) if x.name.split('.')[0]==k and x!=me]; me.transform(Matrix.Scale(.001,4)); me.name=k
for m in bpy.data.meshes: m.use_fake_user=True
bpy.data.libraries.write(L,set(bpy.data.meshes)); print('packed',len(ks),'new',len(ks-have))
