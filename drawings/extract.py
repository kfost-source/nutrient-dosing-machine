"""FreeCAD: hidden-line projections and hole tables for every custom part -> parts2d.json. Run with freecadcmd."""
import FreeCAD as App, Part, json, os, math, traceback
V=App.Vector; H='/root/pr02/drawings/'; L=open('/tmp/draw.log','w')
import TechDraw
D=App.openDocument('/root/pr02/cad/PR-02_assembly.FCStd')
objs=[o for o in D.Objects if hasattr(o,'Shape') and not o.Shape.isNull()]
L.write('%d objs\n'%len(objs)); L.write(str([(o.Name,o.Label) for o in objs[:5]])+'\n'); L.flush()
by={}
for o in objs: by.setdefault(o.Label,o.Shape)
def pick(*p): 
    r=[]
    for q in p:
        m=[s for l,s in by.items() if l==q] or [s for l,s in by.items() if l.startswith(q)]; r+=m
    return r
S=[('FR-01','Frame weldment','304 stainless, 25 x 25 x 1.5 tube, base rails 3.0 wall, TIG',pick('Base rail','Top rail','Shelf rail','Cradle rail','Post','Base cross','Top cross')),
('FR-02','Caster pad (4 off)','304 stainless 4 mm',pick('Caster pad 20 0')),
('FR-04','Tank shelf plate','5052-H32 3 mm, powder coat',pick('Tank shelf plate')),('FR-05','Tank cradle plate','5052-H32 3 mm, powder coat',pick('Tank cradle plate')),('FR-06','Cartridge shelf','5052-H32 3 mm, powder coat',pick('Cartridge shelf')),
('SK-01','Enclosure mounting plate','5052-H32 3 mm, powder coat',pick('Enclosure mounting plate')),('SK-02','Rear skin','5052-H32 2 mm, powder coat',pick('Rear skin')),('SK-03','Top deck','5052-H32 3 mm, powder coat',pick('Top deck')),
('SK-04','Front door frame','5052-H32, powder coat black',pick('Front door frame')),('SK-04W','Front door window','Hard-coated polycarbonate 4 mm',pick('Front door window')),('SK-05','Service door frame','5052-H32, powder coat black',pick('Service door frame')),('SK-05W','Service door window','Hard-coated polycarbonate 4 mm',pick('Service door window')),
('SK-06','Outlet panel','5052-H32 3 mm, powder coat',pick('Outlet panel')),('SK-07','Bay divider','5052-H32 3 mm, powder coat',pick('Bay divider')),
('TR-01','Drip tray','5052-H32 1.5 mm welded, epoxy powder coat',pick('Drip tray pan','Drip tray front','Tray front web')),('HD-01','Push handle (2 off)','304 stainless tube 25 x 1.5',pick('Push handle, valve end')),
('DB-01','Nutrient pump dry box','5052-H32 2 mm, gasketed',pick('Nutrient pump dry box')),('DB-02','Adjustment pump dry box','5052-H32 2 mm, gasketed',pick('Adjustment pump dry box')),
('MX-01','Injection manifold','PVC-U schedule 80, machined',pick('MX-01 injection manifold')),('FC-01','Flow cell','Cast acrylic, machined and bonded',pick('FC-01 flow cell')),('MF-01','Outlet manifold, lower','PVC-U schedule 80',pick('MF-01 manifold lower')),('MF-02','Outlet manifold, upper','PVC-U schedule 80',pick('MF-01 manifold upper')),
('EN-02','Back panel (PR-01 outline)','Galvanized steel 2.5 mm',pick('Back panel')),('PS-01B','Adapter tray','5052-H32 2 mm',pick('Adapter tray')),('CC-01','Cartridge containment cup (4 off)','PP, molded',pick('BT-D containment cup')),('TK-02','Keyed fill collar (A shown)','PP, molded',pick('Fill collar A'))]
R=App.Rotation
VW={'front':R(V(1,0,0),-90),'top':R(),'right':None}
import sys
out=[]
def pts(e):
    c=e.Curve.TypeId if hasattr(e.Curve,'TypeId') else ''
    n=2 if 'Line' in c else max(6,min(40,int(e.Length/4)+6))
    try: return [[round(p.x,2),round(p.y,2)] for p in e.discretize(n)]
    except Exception: return []
for tag,name,mat,sh in S:
    try:
        if not sh: L.write('MISSING %s\n'%tag); continue
        c=Part.makeCompound(sh) if len(sh)>1 else sh[0].copy(); bb=c.optimalBoundingBox(False,False); c=c.copy(); c.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin)); size=[bb.XLength,bb.YLength,bb.ZLength]
        views={}
        # each view: rotate the part so that the view plane becomes XY, viewer on +Z
        M={'front':App.Matrix(1,0,0,0, 0,0,1,0, 0,-1,0,0, 0,0,0,1),'top':App.Matrix(1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1),'right':App.Matrix(0,1,0,0, 0,0,1,0, 1,0,0,0, 0,0,0,1)}
        for v,m in M.items():
            t=c.copy(); t=t.transformShape(m,True) or t if False else c.transformed(m,True)
            r=TechDraw.projectEx(t,V(0,0,1)); vis=[];hid=[]
            for i,g in enumerate(r):
                if g is None or g.isNull(): continue
                (vis if i in(0,3) else hid if i==5 else []).extend(pts(e) for e in g.Edges)
            views[v]=dict(vis=vis,hid=hid)
        holes={}
        for e in c.Edges:
            try: cv=e.Curve
            except Exception: continue
            if isinstance(cv,Part.Circle) and e.isClosed():
                a=e.Curve.Axis; k=max(range(3),key=lambda i:abs(a[i]))
                if abs(a[k])<.999: continue
                q=e.Curve.Center; u=[q.x,q.y,q.z]; uv=[round(u[i],1) for i in range(3) if i!=k]
                key='xyz'[k]+'|%s|%s|%.1f'%(uv[0],uv[1],2*e.Curve.Radius); holes[key]=1
        out.append(dict(tag=tag,name=name,mat=mat,size=[round(x,1) for x in size],vol=round(c.Volume,0),views=views,holes=sorted(holes))); L.write('%s %s holes %d\n'%(tag,out[-1]['size'],len(holes))); L.flush()
    except Exception: L.write('ERR %s %s\n'%(tag,traceback.format_exc())); L.flush()
json.dump(out,open(H+'parts2d.json','w'))
