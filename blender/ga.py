"""orthographic views for sheet G-001. usage: python3 ga.py"""
import sys; sys.path.insert(0,'/root/pr02/blender'); from studio import *
CK=json.load(open(R+'/cad/checks.json'))['envelope']; x0,y0,z0,x1,y1,z1=CK
reset(); machine(); w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
s=setup(100,100,20,.08); s.render.film_transparent=True; s.view_settings.look='None'
M=30
for n,rot,cx,cy,w_,h_ in(('ga_front',(math.pi/2,0,0),'x','z',x1-x0,z1-z0),('ga_right',(math.pi/2,0,math.pi/2),'y','z',y1-y0,z1-z0),('ga_left',(math.pi/2,0,-math.pi/2),'y','z',y1-y0,z1-z0),('ga_top',(0,0,0),'x','y',x1-x0,y1-y0)):
    c=bpy.data.cameras.new(n); c.type='ORTHO'; o=bpy.data.objects.new(n,c); bpy.context.scene.collection.objects.link(o); o.rotation_euler=rot; m=((x0+x1)/2000,(y0+y1)/2000,(z0+z1)/2000); d={'ga_front':(0,-4,0),'ga_right':(4,0,0),'ga_left':(-4,0,0),'ga_top':(0,0,4)}[n]; o.location=[a+b for a,b in zip(m,d)]
    W_=w_+2*M; H_=h_+2*M; s.render.resolution_x=round(W_*1.4); s.render.resolution_y=round(H_*1.4); c.ortho_scale=max(W_,H_)/1000; s.camera=o; s.render.filepath=R+'/drawings/ga/%s.png'%n; bpy.ops.render.render(write_still=True)
    json.dump(dict(w=W_,h=H_,bb=[M,M+w_,M,M+h_]),open(R+'/drawings/ga/%s.json'%n,'w')); print('GA',n,flush=True)
