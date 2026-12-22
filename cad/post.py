import FreeCAD as App, json, os, time
log.write('') if 'log' in globals() else None
import pickle
os.makedirs('/root/pr02/cad/mesh',exist_ok=True)
for f in os.listdir('/root/pr02/cad/mesh'): os.remove('/root/pr02/cad/mesh/'+f)
meta=[];import struct
for i,p in enumerate(PARTS):
    s=p["shape"]; b=obb(s)
    lin=.05 if max(b.XLength,b.YLength,b.ZLength)<400 else .12
    if p['mate']=='wire': lin=.15
    vs,fs=s.tessellate(lin) if False else (None,None)
    import MeshPart
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=lin,AngularDeflection=.22 if p['mate'] not in('wire','fastener') else .45,Relative=False)
    pts,fc=m.Topology
    with open('/root/pr02/cad/mesh/%04d.bin'%i,'wb') as f:
        f.write(struct.pack('<II',len(pts),len(fc))); f.write(b''.join(struct.pack('<3f',*q) for q in pts)); f.write(b''.join(struct.pack('<3I',*q) for q in fc))
    c=s.CenterOfMass if hasattr(s,'CenterOfMass') else s.BoundBox.Center
    meta.append({k:p[k] for k in('name','fin','grp','tag','pn','grade','mate','mass')}|dict(i=i,cog=[c.x,c.y,c.z],bb=[b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax],tris=len(fc),valid=s.isValid()))
json.dump(dict(parts=meta,warn=WARN,tubes=TUBES),open('/root/pr02/cad/parts.json','w'))
