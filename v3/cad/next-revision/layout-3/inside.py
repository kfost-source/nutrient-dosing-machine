"""Overlaps between parts of the same system (control box, tanks, pumps), which the main clash check leaves out."""
import FreeCAD
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import v3_model as M, FreeCAD as App, Part
M.finish(); J=[];N=[];KEEP=[];f={}
def path(q):
    s=Part.Shape(q['shape']) if q.get('chk') is None else Part.Shape(q['chk']); pm=s.Placement; s.Placement=App.Placement(); h=(s.hashCode(),q.get('chk') is not None)
    if h not in f:
        p='%s/fin_%s.brep'%(M.CACHE,q['k']) if q.get('chk') is None else '%s/ins_%d.brep'%(M.CACHE,len(f)); 
        if q.get('chk') is not None: s.exportBrep(p)
        f[h]=p; KEEP.append(s)
    return f[h],list(pm.toMatrix().A)
P=[q for q in M.P if q['grp'] not in('Fluids','Labels','Welds')]
for i,p in enumerate(P):
    for q in P[i+1:]:
        if p['sys']!=q['sys'] or p['name']==q['name']: continue
        if sys.argv[1:] and p['sys'] not in sys.argv[1:]: continue
        if not p['shape'].BoundBox.intersect(q['shape'].BoundBox): continue
        a,b=path(p),path(q); N.append((p['sys'],p['name'],q['name'])); J.append(dict(a=a[0],b=b[0],ma=a[1],mb=b[1]))
R=M.farm('clash',J); o={}
for n,r in zip(N,R):
    if r.get('v',99)>20: o[n]=max(o.get(n,0),round(r.get('v',-1)))
print(len(J),'pairs'); [print(v,k) for k,v in sorted(o.items(),key=lambda x:-x[1])]
