"""Geometry helpers for the PR-02 FreeCAD build."""
import math, os
import FreeCAD as App, Part
V=App.Vector
HERE=os.path.dirname(os.path.abspath(__file__))
def box(x0,x1,y0,y1,z0,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def rbox(x0,x1,y0,y1,z0,z1,r=2,axis=None):
    s=box(x0,x1,y0,y1,z0,z1)
    es=s.Edges if axis is None else [e for e in s.Edges if abs(abs(e.tangentAt(e.FirstParameter).dot(V(*axis)))-1)<1e-6]
    try: return s.makeFillet(r,es)
    except Exception: return s
AX=dict(x=V(1,0,0),y=V(0,1,0),z=V(0,0,1))
def cyl(c,r,h,ax='z',s=1): return Part.makeCylinder(r,h,V(*c),AX[ax]*s)
def cone(c,r1,r2,h,ax='z',s=1): return Part.makeCone(r1,r2,h,V(*c),AX[ax]*s)
def fcyl(c,r,h,ax='z',f=1,s=1):
    b=cyl(c,r,h,ax,s)
    f=min(f,h*.45,r*.9)
    try:
        q=b.makeFillet(f,[e for e in b.Edges if isinstance(e.Curve,Part.Circle)]); return q if q.isValid() and q.Volume>0 else b
    except Exception: return b
def ring(c,ro,ri,h,ax='z',s=1): return cyl(c,ro,h,ax,s).cut(cyl(c,ri,h,ax,s))
def hexa(c,af,h,ax='z'):
    r=af/math.sqrt(3); p=Part.makePolygon([V(r*math.cos(math.radians(60*i)),r*math.sin(math.radians(60*i)),0) for i in range(7)])
    s=Part.Face(p).extrude(V(0,0,h)); s.Placement=App.Placement(V(*c),App.Rotation(V(0,0,1),AX[ax])); return s
def fuse(*a):
    a=[x for i in a for x in (i if isinstance(i,(list,tuple)) else [i])]
    s=a[0].multiFuse(a[1:]) if len(a)>1 else a[0]
    return s.removeSplitter() if len(a)>1 else s
def comp(*a): return Part.makeCompound([x for i in a for x in (i if isinstance(i,(list,tuple)) else [i])])
def sqtube(p0,p1,a=25.0,t=1.5):
    """square tube along one axis; p0 = min corner, p1 = max corner"""
    o=box(p0[0],p1[0],p0[1],p1[1],p0[2],p1[2]); d=[p1[i]-p0[i] for i in range(3)]; L=d.index(max(d))
    axv=[(1,0,0),(0,1,0),(0,0,1)][L]
    o=o.makeFillet(2.5,[e for e in o.Edges if abs(abs(e.tangentAt(e.FirstParameter).dot(V(*axv)))-1)<1e-6])
    q0=[p0[i]+(0 if i==L else t) for i in range(3)]; q1=[p1[i]-(0 if i==L else t) for i in range(3)]
    return o.cut(box(q0[0],q1[0],q0[1],q1[1],q0[2],q1[2]))
def path(pts,r):
    """polyline -> wire with tangent arcs of radius r (shrunk where a leg is too short); returns wire, smallest radius used"""
    P=[V(*p) for p in pts]; E=[]; cur=P[0]; rmin=1e9
    for i in range(1,len(P)-1):
        a=(P[i-1]-P[i]); b=(P[i+1]-P[i]); la,lb=a.Length,b.Length; a.normalize(); b.normalize()
        ang=math.acos(max(-1,min(1,a.dot(b))))
        if abs(ang-math.pi)<1e-3: continue
        av=min(la*(.999 if i==1 else .499),lb*(.999 if i==len(P)-2 else .499)); t=min(r/math.tan(ang/2),av); rr=t*math.tan(ang/2); rmin=min(rmin,rr)
        s=P[i]+a*t; e=P[i]+b*t; bis=(a+b); bis.normalize(); c=P[i]+bis*(rr/math.sin(ang/2)); m=c-bis*rr
        if (s-cur).Length>1e-4: E.append(Part.LineSegment(cur,s).toShape())
        E.append(Part.Arc(s,m,e).toShape()); cur=e
    if (P[-1]-cur).Length>1e-4: E.append(Part.LineSegment(cur,P[-1]).toShape())
    return Part.Wire(E),rmin
def tube(pts,od,id_=0,r=None):
    r=r or od*4
    w,rm=path(pts,r); d=V(*pts[1])-V(*pts[0])
    def sw(rad):
        c=Part.Wire([Part.Circle(V(*pts[0]),d,rad).toShape()]); return w.makePipeShell([c],True,False)
    s=sw(od/2)
    if id_: s=s.cut(sw(id_/2))
    return s,rm,w.Length
def obb(s): return s.optimalBoundingBox(False,False)
def lib(name,mv=(0,0,0)):
    s=Part.Shape(); s.importBrep(os.path.join(HERE,'pr01_parts',name+'.brep')); s.translate(V(*mv)); return s
def scaled_inner(s,wall):
    """hollow a vendor solid by removing a copy of itself scaled about its centre so the wall is about `wall` thick"""
    b=s.BoundBox; m=App.Matrix(); c=b.Center
    m.move(c.negative()); k=[1-2*wall/x for x in (b.XLength,b.YLength,b.ZLength)]; m.scale(V(*k)); m.move(c)
    return s.transformGeometry(m)
def rot(s,c,ax,deg): s=s.copy(); s.rotate(V(*c),AX[ax],deg); return s
def mv(s,*d): s=s.copy(); s.translate(V(*d)); return s
