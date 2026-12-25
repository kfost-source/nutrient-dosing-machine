"""Shared shapes for the detailed Version 3 model: rounded solids, real helical threads, fasteners. Units mm."""
import math,os,hashlib,json,time
import FreeCAD as App, Part
import math,os,hashlib,json,time
V=App.Vector; CACHE=os.environ.get('V3CACHE',os.path.join(os.path.dirname(os.path.abspath(__file__)),'build','cache')); os.makedirs(CACHE,exist_ok=True)
AX=dict(x=V(1,0,0),y=V(0,1,0),z=V(0,0,1))
def cached(f):
    "keep slow shapes on disk, keyed by function name, arguments and source"
    import inspect; src=hashlib.md5(inspect.getsource(f).encode()).hexdigest()[:8]
    def g(*a,**k):
        key=hashlib.md5((f.__name__+src+repr(a)+repr(sorted(k.items()))).encode()).hexdigest()[:16]; p=CACHE+'/%s_%s.brep'%(f.__name__,key)
        if key in MEM: return MEM[key]
        if os.path.exists(p): s=Part.Shape(); s.read(p)
        else: s=f(*a,**k); s.exportBrep(p)
        MEM[key]=s; return s
    return g
MEM={}
def pl(pos=(0,0,0),rot=None): return App.Placement(V(*pos),rot or App.Rotation())
def R(ax,ang): return App.Rotation(AX[ax] if isinstance(ax,str) else V(*ax),ang)
def to(d):
    "rotation that takes +Z to direction d"
    return App.Rotation(V(0,0,1),V(*d))
def T(s,x=0,y=0,z=0,rot=None):
    "moved copy that shares geometry"
    s=s.copy(False) if False else Part.Shape(s); s.Placement=App.Placement(V(x,y,z),rot or App.Rotation()).multiply(s.Placement); return s
def bake(s): return s.copy()
def fuse(*a):
    a=list(a[0]) if len(a)==1 and isinstance(a[0],(list,tuple)) else list(a)
    if len(a)==1: return a[0]
    r=a[0].fuse(a[1:]); 
    try: r=r.removeSplitter()
    except Exception: pass
    return r
def cut(s,*a):
    a=list(a[0]) if len(a)==1 and isinstance(a[0],(list,tuple)) else list(a)
    return s.cut(a) if a else s
def box(x0,x1,y0,y1,z0,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def cyl(r,h,c=(0,0,0),ax='z',sg=1): return Part.makeCylinder(r,h,V(*c),AX[ax]*sg)
def fil(s,r,sel=None):
    "fillet the chosen edges; falls back to a smaller radius, then edge by edge"
    es=[e for e in s.Edges if sel is None or sel(e)]
    if not es: return s
    for k in(1,.6,.35):
        try:
            q=s.makeFillet(r*k,es)
            if q.isValid() and q.Volume>0 and q.Solids: return q
        except Exception: pass
    for e in es:
        for k in(1,.4):
            try:
                m=[x for x in s.Edges if x.isSame(e)] or [x for x in s.Edges if abs(x.Length-e.Length)<1e-4 and (x.CenterOfMass-e.CenterOfMass).Length<1e-3]
                if not m: break
                q=s.makeFillet(r*k,m[:1])
                if q.isValid() and q.Solids: s=q; break
            except Exception: pass
    return s
def cham(s,c,sel=None):
    es=[e for e in s.Edges if sel is None or sel(e)]
    for k in(1,.5):
        try:
            q=s.makeChamfer(c*k,es)
            if q.isValid(): return q
        except Exception: pass
    return s
def par(ax): return lambda e: isinstance(e.Curve,Part.Line) and abs(e.tangentAt(e.FirstParameter).dot(AX[ax]))>.999
def at(ax,v,tol=1e-3):
    "edges lying in the plane ax=v"
    i='xyz'.index(ax); return lambda e:all(abs((e.BoundBox.__getattribute__(m+'M'+n))-v)<tol+.02 for m,n in((ax.upper(),'in'),(ax.upper(),'ax')))
def rb(x0,x1,y0,y1,z0,z1,rc=3,re=.8,ax='z'):
    "box with corner radius rc along ax and edge radius re on both end faces"
    b=box(x0,x1,y0,y1,z0,z1); i='xyz'.index(ax); lo,hi=((x0,x1),(y0,y1),(z0,z1))[i]
    if rc>0: b=b.makeFillet(rc,[e for e in b.Edges if par(ax)(e)])
    if re>0:
        re=min(re,(hi-lo)*.45); es=[e for e in b.Edges if not par(ax)(e) or not isinstance(e.Curve,Part.Line)]
        es=[e for e in b.Edges if at(ax,lo)(e) or at(ax,hi)(e)]
        b=fil(b,re,lambda e:any(e.isSame(x) for x in es))
    return b
def shell(x0,x1,y0,y1,z0,z1,t,rc=3,re=2,ax='z',open_=None):
    "thin-walled box, optionally open on one end (open_='+' or '-')"
    o=rb(x0,x1,y0,y1,z0,z1,rc,re,ax); q=[x0+t,x1-t,y0+t,y1-t,z0+t,z1-t]; i='xyz'.index(ax)
    if open_=='+': q[2*i+1]+=t+rc+5
    if open_=='-': q[2*i]-=t+rc+5
    return o.cut(rb(*q,max(rc-t,.3),max(re-t,.3),ax))
def poly(pts,close=True):
    "wire from (u,v[,r]) points in XY, each corner rounded by r"
    P=[(V(p[0],p[1],0),(p[2] if len(p)>2 else 0)) for p in pts]; n=len(P); seg=[]
    for i,(p,r) in enumerate(P):
        if r<=0: seg.append((p,p,None)); continue
        u=P[i-1][0]-p; w=P[(i+1)%n][0]-p; lu,lw=u.Length,w.Length; u.normalize(); w.normalize(); an=u.getAngle(w)
        if abs(an-math.pi)<1e-3: seg.append((p,p,None)); continue
        d=min(r/math.tan(an/2),.499*lu,.499*lw); rr=d*math.tan(an/2); b=u+w; b.normalize(); C=p+b*(rr/math.sin(an/2)); seg.append((p+u*d,p+w*d,C-b*rr))
    es=[]
    for i in range(n):
        a,b,m=seg[i]
        if m is not None: es.append(Part.Arc(a,m,b).toShape())
        c=seg[(i+1)%n][0]
        if (c-b).Length>1e-6: es.append(Part.makeLine(b,c))
    return Part.Wire(es)
def rev(pts,ang=360):
    "solid of revolution about Z from (radius,z[,corner radius]) points"
    w=poly(pts); w.rotate(V(0,0,0),V(1,0,0),90); s=Part.Face(w).revolve(V(0,0,0),V(0,0,1),ang)
    return s if s.Volume>0 else s.reversed()
def ext(pts,h,re=0,holes=()):
    "extrusion of a rounded polygon, edges of both faces rounded by re"
    f=Part.Face(poly(pts)); s=f.extrude(V(0,0,h))
    for x,y,r in holes: s=s.cut(cyl(r,h+2,(x,y,-1)))
    return fil(s,min(re,h*.45),lambda e:at('z',0)(e) or at('z',h)(e)) if re else s
def ngon(af,n=6,h=5,ch=True,both=False,rc=.3):
    "hexagon across flats af with the 30 degree corner chamfer of real nuts and bolt heads"
    r=af/2/math.cos(math.pi/n); p=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),rc) for i in range(n)]; s=ext(p,h)
    if ch:
        k=(r-af/2*.95)*math.tan(math.radians(30)); q=[(0,0),(af/2*.95,0) if both else (r+1,0)]+([(r+.01,k)] if both else [])+[(r+.01,h-k),(af/2*.95,h),(0,h)]; s=s.common(rev(q))
    return s
def tube(pts,od,id_=0,r=None):
    "round tube along a polyline with bends of radius r"
    P=[V(*p) for p in pts]; r=r or 1.6*od; e=[]; last=P[0]
    for i in range(1,len(P)-1):
        p=P[i];u=P[i-1]-p;w=P[i+1]-p;lu,lw=u.Length,w.Length;u.normalize();w.normalize();an=u.getAngle(w)
        if abs(an-math.pi)<.02: continue
        d=min(r/math.tan(an/2),.48*lu,.48*lw); rr=d*math.tan(an/2); A=p+u*d;B=p+w*d;b=u+w;b.normalize();C=p+b*(rr/math.sin(an/2));M=C-b*rr
        if (A-last).Length>1e-3: e.append(Part.makeLine(last,A))
        e.append(Part.Arc(A,M,B).toShape()); last=B
    e.append(Part.makeLine(last,P[-1])); w_=Part.Wire(e); tg=P[1]-P[0]
    o=w_.makePipeShell([Part.Wire(Part.makeCircle(od/2,P[0],tg))],True,True)
    if id_: o=o.cut(w_.makePipeShell([Part.Wire(Part.makeCircle(id_/2,P[0],tg))],True,True))
    return o
# ---------------------------------------------------------------- threads
def _ridge(pts,p,z0,L,r,ang=0):
    h=Part.makeHelix(p,L,r,ang); h.translate(V(0,0,z0)); w=Part.makePolygon([V(a,0,b+z0) for a,b in pts+[pts[0]]]); s=Part.Wire(h).makePipeShell([w],True,True)
    return s if s.Volume>0 else s.reversed()
@cached
def thread(d,p,L,c0=1,c1=1,form='iso'):
    """external thread, axis Z from 0 to L, major diameter d, pitch p. c0/c1: end chamfer in thread depths.
    iso/un: 60 deg, crest p/8, depth .6134p (ISO 68-1). whit: 55 deg depth .640p"""
    H=math.sqrt(3)/2*p; dep=.61343*p if form=='iso' else .64033*p; ro=d/2; ri=ro-dep; tn=math.tan(math.radians(30 if form=='iso' else 27.5)); cr=p/8 if form=='iso' else p/6
    e=.12*p; hb=cr/2+(dep+e)*tn; hb=min(hb,p*.497); q=[(ri-e,-hb),(ro,-cr/2),(ro,cr/2),(ri-e,hb)]
    rg=_ridge(q,p,-1.5*p,L+3*p,ri); core=cyl(ri,L+4*p,(0,0,-2*p)); s=core.fuse(rg)
    a,b=dep*c0,dep*c1; env=rev([(0,0),(ro-a,0),(ro+.01,a*.8),(ro+.01,L-b*.8),(ro-b,L),(0,L)] if a and b else [(0,0),(ro-a,0),(ro+.01,a*.8 if a else 0.001),(ro+.01,L),(0,L)] if a else [(0,0),(ro+.01,0),(ro+.01,L-b*.8),(ro-b,L),(0,L)] if b else [(0,0),(ro+.01,0),(ro+.01,L),(0,L)])
    s=s.common(env); s=max(s.Solids,key=lambda x:x.Volume); return s
NPT={'1/4':(13.716,18,12.126,5.08,10.206),'3/8':(17.145,18,15.545,6.096,10.358),'1/2':(21.336,14,19.264,8.128,13.556),'3/4':(26.670,14,24.579,8.611,13.861),'1':(33.401,11.5,30.826,10.160,17.343)}
@cached
def npt(size,L=None):
    "male taper pipe thread to ASME B1.20.1: 1 in 16 taper, 60 deg, small end at z=L. L defaults to the effective length L2"
    D,tpi,E0,L1,L2=NPT[size]; p=25.4/tpi; L=L or L2; h=.8*p; half=math.degrees(math.atan(1/32)); tn=math.tan(math.radians(30)); fl=.033*p+.02
    r_small=E0/2+h/2-0; ri=E0/2-h/2   # radii of crest and root at the small end
    # built small end down (the kernel only opens a conical helix upward), then turned over
    k=lambda z:z/32; z0=-1.5*p; Lh=L+3*p; e=.1*p; hb=min(fl/2+(h+e)*tn,p*.497); rc=ri+k(z0)
    rg=_ridge([(rc-e,-hb),(rc+h,-fl/2),(rc+h,fl/2),(rc-e,hb)],p,z0,Lh,rc,half)
    core=Part.makeCone(ri+k(-2*p),ri+k(L+2*p),L+4*p,V(0,0,-2*p)); s=core.fuse(rg); ro=lambda z:r_small+k(z)+.02
    env=rev([(0,0),(ro(0)-h,0),(ro(h),h),(ro(L),L),(0,L)]); s=s.common(env); s=max(s.Solids,key=lambda x:x.Volume); s=T(s,0,0,L,R('x',180)); return s
SPI={24:(23.7,21.5,10.2,1.17,8),28:(27.4,25.0,10.2,1.17,6),38:(37.2,34.8,10.2,1.17,6),48:(47.1,44.7,10.2,1.17,6),58:(56.0,53.7,10.4,1.17,6),63:(62.1,59.7,10.4,1.17,6),110:(109.6,106.5,15.2,1.52,5),120:(119.5,116.5,17.4,1.52,5)}
@cached
def bottle(T_,E_,p,turns,wb=2.4,wt=1.0,z0=0,bore=None):
    "blow-moulded bottle or drum bead: rounded trapezoid ridge of T-E, turns long, ends run out; ridge only, to be fused on a neck"
    ro,ri=T_/2,E_/2+.05; e=.6   # no corner of the ridge may lie on the neck itself, or the kernel drops the thread
    rg=_ridge([(ri-e,-wb/2-e*.3),(ri,-wb/2),(ro-.25,-wt/2-.12),(ro,-wt/2+.15),(ro,wt/2-.15),(ro-.25,wt/2+.12),(ri,wb/2),(ri-e,wb/2+e*.3)],p,z0,p*turns,ri)
    try: # soften the two ends
        q=fil(rg,.5,lambda x:x.Length<wb*1.5 and x.BoundBox.ZLength<wb*1.2 and not isinstance(x.Curve,Part.Circle)); rg=q if q.isValid() else rg
    except Exception: pass
    return rg
# ---------------------------------------------------------------- fasteners (ISO sizes)
PITCH={3:.5,4:.7,5:.8,6:1.0,8:1.25,10:1.5,12:1.75,16:1.5,20:1.5,25:1.5,26:1.5}
BH={3:(5.7,1.65,2,1.04),4:(7.6,2.2,2.5,1.3),5:(9.5,2.75,3,1.56),6:(10.5,3.3,4,2.08),8:(14,4.4,5,2.6)}      # ISO 7380-1: dk,k,socket,depth
SH={3:(5.5,3,2.5,1.3),4:(7,4,3,2),5:(8.5,5,4,2.5),6:(10,6,5,3),8:(13,8,6,4)}                           # ISO 4762
HX={5:(8,3.5),6:(10,4),8:(13,5.3),10:(16,6.4),12:(18,7.5)}                                             # ISO 4017
NT={3:(5.5,2.4),4:(7,3.2),5:(8,4.7),6:(10,5.2),8:(13,6.8),10:(16,8.4),12:(18,10.8)}                     # ISO 4032
WS={3:(3.2,7,.5),4:(4.3,9,.8),5:(5.3,10,1),6:(6.4,12,1.6),8:(8.4,16,1.6),10:(10.5,20,2),12:(13,24,2.5)}  # ISO 7089
def sock(af,dep): return ngon(af,6,dep+1,False,rc=0)
@cached
def bhs(d,L):
    "button head socket screw, head on +Z above z=0, shank down"
    dk,k,s,t=BH[d]; h=rev([(0,0),(dk/2-.15,0,.12),(dk/2,.25,.1),(dk/2*.62,k,.8),(0,k)]); h=h.cut(T(sock(s,t),0,0,k-t))
    return fuse(h,T(thread(d,PITCH[d],L+.05,1,0),0,0,-L))
@cached
def shs(d,L):
    dk,k,s,t=SH[d]; h=rev([(0,0),(dk/2,0,.2),(dk/2,k,.4),(0,k)]).cut(T(sock(s,t),0,0,k-t)); return fuse(h,T(thread(d,PITCH[d],L+.05,1,0),0,0,-L))
@cached
def hexb(d,L,grip=0):
    s,k=HX[d]; h=fuse(ngon(s,6,k),cyl(s*.475,.3,(0,0,-.0))); g=[cyl(d/2,grip+.05,(0,0,-grip))] if grip else []
    return fuse([h]+g+[T(thread(d,PITCH[d],L-grip+.05,1,0),0,0,-L)])
@cached
def nut(d,nyloc=False,af=None,h=None,pitch=None):
    s,m=NT.get(d,(af,h)); s=af or s; m=h or m; p=pitch or PITCH[d]; b=ngon(s,6,m,both=True)
    if nyloc: b=fuse(b,rev([(0,m-.2),(s*.44,m-.2),(s*.44,m+m*.32,.8),(0,m+m*.32)]))
    H=b.BoundBox.ZMax; b=b.cut(T(thread(d+.12*p,p,H+4*p,0,0),0,0,-2*p)); c=d/2+.15
    return b.cut([Part.makeCone(c+.3,c-p*.6,p*.6+.3,V(0,0,-.01)),Part.makeCone(c-p*.6,c+.3,p*.6+.3,V(0,0,H-p*.6-.29))])
@cached
def washer(d,od=None,t=None):
    a,b,c=WS[d]; b=od or b; c=t or c; return rev([(a/2,0,.1),(b/2,0,.25),(b/2,c,.25),(a/2,c,.1)])
@cached
def rivnut(d=5,L=13):
    "blind rivet nut, countersunk head, upset collar shown behind the wall; flush at z=0, body down"
    return rev([(d/2-.35,0),(5.0,0,.1),(3.45,-1.2),(3.45,-3.2),(4.9,-3.6,.4),(4.9,-5.2,.4),(3.45,-5.8),(3.45,-L,.4),(d/2-.35,-L)])
@cached
def gland(d=16,p=1.5,sw=22,cable=6,H=27,thr=9):
    "cable gland: thread down through the wall, hexagon, domed clamping nut with ribs, rubber seal; cable leaves on +Z"
    r=sw/2; b=[T(thread(d,p,thr,1,0),0,0,-thr),ngon(sw,6,5.5,both=True),cyl(r*.86,2,(0,0,5))]
    dome=rev([(0,6.5),(r*1.04,6.5,.5),(r*1.04,H*.72,2.5),(cable/2+2.2,H,1.2),(0,H)]); 
    for i in range(12):
        a=2*math.pi*i/12; dome=dome.cut(cyl(1.0,H,(r*1.09*math.cos(a),r*1.09*math.sin(a),8)))
    return fuse(b+[dome]).cut(cyl(cable/2,H+thr+2,(0,0,-thr-1)))
@cached
def clip(od,w=9):
    "worm-drive hose clip for a hose of outside diameter od, axis Z, centred on z=0, screw housing on +X"
    r=od/2; b=rev([(r,-w/2,.2),(r+.8,-w/2,.35),(r+.8,w/2,.35),(r,w/2,.2)]); hs=rb(r+.3,r+7,-6.5,6.5,-w/2+.4,w/2-.4,1.6,.7,'y'); hs=hs.cut(cyl(2.9,14,(r+3.9,-7,0),'y'))
    sc=fuse(cyl(2.6,15,(r+3.9,-6,0),'y'),T(ngon(7,6,4,rc=.2),r+3.9,-6,0,R('x',90))).cut(box(r,r+8,-12,-9.2,-.5,.5))
    sl=[rb(r+.55,r+1.05,-r*.0+0,0+.01,0,0) for _ in ()]
    return fuse(b,hs,sc)
@cached
def barb(id_,L=20,bore=None,n=3):
    "hose tail for hose bore id_, axis Z up from 0"
    r=id_/2; s=L/n; p=[(0,0),(r,0)]
    for i in range(n): p+=[(r+.9,i*s+s*.25,.25),(r-.15,(i+1)*s)]
    p+=[(0,L)]; o=rev(p); return o.cut(cyl(bore/2 if bore else max(r-1.6,r*.55),L+2,(0,0,-1)))
FONT='/usr/share/fonts/truetype/liberation/'
def ftxt(s,size,h=.25,bold=True,align='c'):
    "raised letters as solids, in XY, height size (capital letters)"
    ws=Part.makeWireString(s,FONT,'LiberationSans-Bold.ttf' if bold else 'LiberationSans-Regular.ttf',size/.72,0); out=[]
    for ch in ws:
        if not ch: continue
        try: f=Part.makeFace(ch,'Part::FaceMakerBullseye')
        except Exception: continue
        out.append(f.extrude(V(0,0,h)))
    c=Part.makeCompound(out); b=c.BoundBox; c.translate(V(-(b.XMin+b.XMax)/2 if align=='c' else -b.XMin,-(b.YMin+b.YMax)/2,0)); return c
def sharp(s,lim=52):
    "convex edges that turn more than lim degrees and are longer than .5 mm: (count, total length, worst places)"
    n=0;L=0;w=[]
    m={}
    for f in s.Faces:
        for e in f.Edges: m.setdefault(e.hashCode(),[]).append((f,e))
    for v in m.values():
        if len(v)!=2: continue
        (f,e),(g,_)=v
        if e.Degenerated or e.Length<.5: continue
        try:
            t=(e.FirstParameter+e.LastParameter)/2; p=e.valueAt(t); nn=[]
            for q in(f,g): u=q.Surface.parameter(p); nn.append(q.normalAt(*u))
            a=math.degrees(nn[0].getAngle(nn[1]))
            if a<lim: continue
            d=(nn[0]+nn[1]); d.normalize(); 
            if s.isInside(p+d*.02,1e-5,False): continue   # concave edge
            n+=1; L+=e.Length; w.append((round(e.Length,1),round(a),[round(x,1) for x in p]))
        except Exception: pass
    return n,round(L,1),sorted(w,reverse=True)[:4]

def _smooth(f):
    n=type(f.Surface).__name__; return n in('BSplineSurface','SurfaceOfExtrusion','BezierSurface')
def sharp_edges(s,lim=52,minlen=.8,threads=False):
    "convex edges turning more than lim degrees; faces of helical threads are left out unless threads=True"
    m={};o=[]
    for f in s.Faces:
        for e in f.Edges: m.setdefault(e.hashCode(),[]).append((f,e))
    for v in m.values():
        if len(v)!=2: continue
        (f,e),(g,_)=v
        if e.Degenerated or e.Length<minlen or f.isSame(g): continue
        if not threads and (_smooth(f) or _smooth(g)): continue
        try:
            p=e.valueAt((e.FirstParameter+e.LastParameter)/2); nn=[]
            for q in(f,g): u=q.Surface.parameter(p); nn.append(q.normalAt(*u))
            a=math.degrees(nn[0].getAngle(nn[1]))
            if a<lim or a>178: continue
            d=nn[0]+nn[1]; d.normalize()
            # convex when stepping from the edge into one face goes against the other face's normal
            t=e.tangentAt((e.FirstParameter+e.LastParameter)/2); w=nn[0].cross(t); w.normalize(); h=min(.05,e.Length*.05); q1=p+w*h
            try: inside=f.isInside(q1,1e-2,True) if not isinstance(f.Surface,Part.Plane) else f.isInside(q1,1e-4,True)
            except Exception: inside=True
            if not inside: w=-w
            if w.dot(nn[1])>0: continue
            o.append(e)
        except Exception: pass
    return o
def soft(s,c=.3,lim=52,minlen=1.0,tries=70,how='c'):
    "break every remaining sharp convex edge by c (chamfer), skipping edges the kernel cannot do; leaves threads alone"
    bad=[]; n=None; key=lambda e:(round(e.CenterOfMass.x,1),round(e.CenterOfMass.y,1),round(e.CenterOfMass.z,1),round(e.Length,1))
    for _ in range(tries):
        E=[e for e in sharp_edges(s,lim,minlen) if key(e) not in bad]
        if not E: break
        k=min(n or len(E),len(E)); ok=False
        while k>=1:
            try:
                q=s.makeChamfer(c,E[:k]) if how=='c' else s.makeFillet(c,E[:k])
                if q.isValid() and q.Solids and abs(q.Volume-s.Volume)<.2*abs(s.Volume)+5: s=q; ok=True; n=k*2; break
            except Exception: pass
            if k==1: bad.append(key(E[0])); n=max(1,len(E)//4); break
            k=max(1,k//3)
    return s

def polish(s,sizes=(.3,.15,.07),cap=60,lim=52,minlen=1.0):
    "second pass for the edges the first pass had to skip: one connected run at a time, then one edge at a time, with smaller cuts"
    import time as _t
    t0=_t.time(); key=lambda e:(round(e.CenterOfMass.x,1),round(e.CenterOfMass.y,1),round(e.CenterOfMass.z,1),round(e.Length,1)); bad={}
    def ok(q,v): return q.isValid() and len(q.Solids)==len(s.Solids) and v-.03*v-2<q.Volume<=v+1e-3
    while _t.time()-t0<cap:
        E=[e for e in sharp_edges(s,lim,minlen) if bad.get(key(e),0)<2*len(sizes)]
        if not E: break
        E.sort(key=lambda e:-e.Length); lv=min(bad.get(key(e),0) for e in E); E=[e for e in E if bad.get(key(e),0)==lv]; c=sizes[lv//2]; run=[E[0]]
        if lv%2==0:   # grow a run of touching edges
            vs=[v.Point for v in E[0].Vertexes]; grow=True
            while grow and len(run)<40:
                grow=False
                for e in E:
                    if any(e.isSame(r) for r in run): continue
                    if any((v.Point-p).Length<1e-4 for v in e.Vertexes for p in vs): run.append(e); vs+=[v.Point for v in e.Vertexes]; grow=True
        d=False
        for how in('makeChamfer','makeFillet'):
            try:
                q=getattr(s,how)(c,run)
                if ok(q,s.Volume): s=q; d=True; break
            except Exception: pass
        if not d:
            for e in run: bad[key(e)]=lv+1
    return s
