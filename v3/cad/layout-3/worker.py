"""Separate worker process: takes jobs from a folder (drill, break edges, mesh or clash volume) so the kernel's own threads stay safe."""
import FreeCAD
import sys,os,json,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import sys,os,json,time
def rd(p): s=Part.Shape(); s.read(p); return s
D=sys.argv[1]; J=json.load(open(D+'/jobs.json')); mode=J['mode']; jobs=J['jobs']; MEMO={}
def get(p):
    if p not in MEMO: MEMO[p]=rd(p)
    return MEMO[p]
for i,j in enumerate(jobs):
    try: os.close(os.open('%s/%d.lock'%(D,i),os.O_CREAT|os.O_EXCL))
    except FileExistsError: continue
    t=time.time(); r={}
    try:
        if mode=='fin':
            s=rd(j['s']); 
            if j['cuts']:
                s=s.cut(rd(j['cuts']).childShapes()); 
                if len(s.Solids)>1: s=max(s.Solids,key=lambda x:x.Volume)
            if j['c']: s=soft(s,j['c'],tries=40)
            s.exportBrep(j['out']+'.tmp'); os.replace(j['out']+'.tmp',j['out']); r=dict(ok=s.isValid(),n=len(s.Solids))
        elif mode=='pol':
            s=rd(j['s']); n0=len(sharp_edges(s,52,1.0)); q=polish(s,cap=j.get('cap',60)) if n0 else s; q.exportBrep(j['s']+'.tmp'); os.replace(j['s']+'.tmp',j['s']); r=dict(a=n0,b=len(sharp_edges(q,52,1.0)) if n0 else 0); open(j['mark'],'w').write(json.dumps(r))
        elif mode=='mesh':
            import MeshPart; MeshPart.meshFromShape(Shape=rd(j['s']),LinearDeflection=j['d'],AngularDeflection=.28,Relative=False).write(j['out'])
        elif mode=='clash':
            a,b=[Part.Shape(get(j[k])) for k in('a','b')]; a.Placement=FreeCAD.Placement(FreeCAD.Matrix(*j['ma'])); b.Placement=FreeCAD.Placement(FreeCAD.Matrix(*j['mb'])); r=dict(v=a.common(b).Volume)
        elif mode=='sharp': s=rd(j['s']); E=sharp_edges(s,52,1.0); r=dict(n=len(E),l=sum(e.Length for e in E),w=[(round(e.Length,1),[round(x,1) for x in e.CenterOfMass]) for e in sorted(E,key=lambda e:-e.Length)[:3]])
    except Exception as e: r=dict(err=str(e)[:200])
    r['t']=round(time.time()-t,1); json.dump(r,open('%s/%d.out'%(D,i),'w'))
