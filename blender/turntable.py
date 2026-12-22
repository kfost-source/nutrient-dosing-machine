"""360 degree turntable, frames are resumable. usage: python3 turntable.py WxHxSPP outdir nframes threshold [first last]"""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from studio import *; import os,time
W,H,S=map(int,sys.argv[1].split('x')); out=sys.argv[2]; N=int(sys.argv[3]); tr=float(sys.argv[4]); a,b=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>6 else (0,N)
reset(); ob=machine(); e=bpy.data.objects.new('Turntable',None); bpy.context.scene.collection.objects.link(e); e.location=(.47,.28,0); bpy.context.view_layer.update()
for o,p in ob.values(): o.parent=e; o.matrix_parent_inverse=e.matrix_world.inverted()
cyc(); lights(); world(); s=setup(W,H,S,tr); s.camera=cam((2.75,-3.05,1.62),(.47,.28,.50),60); s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95
s.frame_start=1; s.frame_end=N
for f in range(a,b):
    p='%s/f%04d.jpg'%(out,f)
    if os.path.exists(p): continue
    t=time.time(); e.rotation_euler[2]=-2*math.pi*f/N; s.render.filepath=p; bpy.ops.render.render(write_still=True); print('FR',f,round(time.time()-t,1),flush=True)
