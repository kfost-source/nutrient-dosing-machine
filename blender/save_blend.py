"""Save editable Blender files with all textures packed. usage: python3 save_blend.py machine|exploded|doorway|greenhouse outdir"""
import sys,os; nm,out=sys.argv[1:3]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scenes import *; import scenes,shots,mats
reset(); mats._M.clear()
if nm=='machine':
    machine(lambda p:False); cyc(); lights(); world(); s=setup(3840,2160,24,.04)
    for k,v in shots.V.items():
        c=cam(v[0],v[1],v[2]); c.name='CAM '+k
        if k=='front34': s.camera=c
else:
    loc,tgt,lens,fs=getattr(scenes,nm)(); s=setup(3840,2160,24,.04); s.camera=cam(loc,tgt,lens)
s.render.filepath='//render_'+nm+'.png'
bpy.ops.file.pack_all(); [bpy.data.orphans_purge(do_recursive=True) for _ in range(3)]
for i in bpy.data.images:
    if i.source=='FILE': i.filepath='//tex/'+os.path.basename(i.filepath); i.filepath_raw=i.filepath; [setattr(q,'filepath',i.filepath) for q in i.packed_files]
f=os.path.abspath(out)+'/PR-02_'+nm+'.blend'; bpy.ops.wm.save_as_mainfile(filepath=f,compress=True)
bpy.ops.wm.open_mainfile(filepath=f); im=[i for i in bpy.data.images if i.source=='FILE']
print('%s objects %d meshes, images %d packed %d, cameras %d\n'%(nm,len(bpy.data.objects),len(bpy.data.meshes),sum(bool(i.packed_file) for i in im),len(bpy.data.cameras)))
