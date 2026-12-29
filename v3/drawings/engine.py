"""Drawing sheets from solid shapes: third-angle views with hidden lines, overall sizes, hole table, notes and title block. Runs in FreeCAD's Python. A3, millimetres."""
import FreeCAD as App, Part, TechDraw, math, html
V=App.Vector
M=dict(front=App.Matrix(1,0,0,0, 0,0,1,0, 0,-1,0,0, 0,0,0,1),top=App.Matrix(1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1),
       right=App.Matrix(0,1,0,0, 0,0,1,0, 1,0,0,0, 0,0,0,1),left=App.Matrix(0,-1,0,0, 0,0,1,0, -1,0,0,0, 0,0,0,1),bottom=App.Matrix(1,0,0,0, 0,-1,0,0, 0,0,-1,0, 0,0,0,1),back=App.Matrix(-1,0,0,0, 0,0,1,0, 0,1,0,0, 0,0,0,1))
a=math.radians(45); b=math.radians(30)
M['iso']=App.Matrix(math.cos(a),math.sin(a),0,0, -math.sin(a)*math.sin(b)*-1*-1,math.cos(a)*math.sin(b),math.cos(b),0, math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b),0, 0,0,0,1)
def turned(s,view):
    s=s.copy(); return s.transformGeometry(M[view]) if False else s.transformShape(M[view],True) or s
def lines(s,view):
    "visible and hidden polylines in view coordinates"
    t=turned(s,view); r=TechDraw.projectEx(t,V(0,0,1)); vis=[];hid=[]
    for i,g in enumerate(r):
        if g is None or g.isNull(): continue
        if i in(2,): continue                                     # smooth seams
        for e in g.Edges:
            try: n=2 if type(e.Curve).__name__=='Line' else max(6,min(40,int(e.Length/1.5)+4)); p=[(q.x,q.y) for q in e.discretize(n)]
            except Exception: continue
            (vis if i<5 else hid).append(p)
    return vis,hid
def ext(L):
    x=[p[0] for l in L for p in l]; y=[p[1] for l in L for p in l]; return min(x),max(x),min(y),max(y)
def full(s,view):
    b=turned(s,view).optimalBoundingBox(False,False); return b.XMin,b.XMax,b.YMin,b.YMax
def holes(s,view):
    "round holes seen end-on: (u, v, diameter, depth, words)"
    t=turned(s,view); bb=t.optimalBoundingBox(False,False); o={}; cn={}
    for f in t.Faces:
        c=f.Surface; k0=type(c).__name__
        if k0 not in('Cylinder','Cone') or abs(abs(c.Axis.z)-1)>1e-4: continue
        u0,u1,v0,v1=f.ParameterRange; n=f.normalAt((u0+u1)/2,(v0+v1)/2); p=f.valueAt((u0+u1)/2,(v0+v1)/2); w=p-c.Center; w.z=0
        if n.dot(w)>0: continue                                   # a boss, not a hole
        if k0=='Cone':
            rr=[math.hypot(q.x-c.Center.x,q.y-c.Center.y) for q in(x.Point for x in f.Vertexes)]
            if rr and max(rr)-min(rr)>.7: q=cn.setdefault((round(c.Center.x,1),round(c.Center.y,1)),[1e9,0,0,0]); q[0]=min(q[0],min(rr)); q[1]=max(q[1],max(rr)); q[2]+=u1-u0; q[3]=f.BoundBox.Center.z
            continue
        k=(round(c.Center.x,1),round(c.Center.y,1),round(2*c.Radius,2)); z=(f.BoundBox.ZMin,f.BoundBox.ZMax); q=o.setdefault(k,[0,1e9,-1e9,[]]); q[3].append(z); q[0]+=u1-u0; q[1]=min(q[1],z[0]); q[2]=max(q[2],z[1])
    o={k:q for k,q in o.items() if q[0]>5.5}
    for (x,y),q in cn.items():
        if q[2]>5.5 and not any(abs(k[0]-x)<.2 and abs(k[1]-y)<.2 for k in o): o[(x,y,round(2*q[0],1))]=[7,q[3],q[3],[(q[3],q[3])]]
    out=[]
    for k,q in o.items():
        same=[z for z in o if abs(z[0]-k[0])<.2 and abs(z[1]-k[1])<.2]; w=how(t,k,q,bb,k[2]<=min(z[2] for z in same)+.05,max(o[z][2] for z in same),min(o[z][1] for z in same))
        c=cn.get((k[0],k[1]))
        if c and c[2]>5.5 and k[2]<=min(z[2] for z in same)+.05 and 2*c[1]>max(z[2] for z in same)+.5: w+=', countersunk to dia %s'%fmt(2*c[1])
        out.append((k[0],k[1],k[2],q[2]-q[1],w))
    return sorted(out,key=lambda h:(h[2],h[0],h[1]))
def how(t,k,q,bb,least=True,hi=None,lo=None):
    "says in words how deep a hole goes, from the material met along its axis"
    top_=bb.ZMax if hi is None or bb.ZMax-hi<2.5 else hi; bot_=bb.ZMin if lo is None or lo-bb.ZMin<2.5 else lo
    ln=Part.makeLine(V(k[0]+.01,k[1]+.013,bb.ZMin-5),V(k[0]+.01,k[1]+.013,bb.ZMax+5)); m=[(e.BoundBox.ZMin,e.BoundBox.ZMax) for e in t.common(ln).Edges]; m=[x for x in m if x[1]-x[0]>.05]; g=[]
    for a,b in sorted(q[3]):
        if g and a<=g[-1][1]+.5: g[-1][1]=max(g[-1][1],b)
        else: g.append([a,b])
    if not m:
        if len(g)>1:
            zm=(g[0][1]+g[1][0])/2
            if any(t.isInside(V(k[0]+dx*k[2]*.47,k[1]+dy*k[2]*.47,zz),.01,False) for zz in(zm,zm-7,zm+7,zm-19,zm+19,zm-31,zm+31) if g[0][1]<zz<g[1][0] for dx,dy in((1,0),(0,1),(-1,0),(0,-1))): return '%s deep from each end'%fmt(g[-1][1]-g[-1][0])
        if least: return 'through'
        top=bb.ZMax-q[2]; bot=q[1]-bb.ZMin
        return 'opened to this size %s deep'%fmt(min(top_-q[1],q[2]-bot_))+('' if top<=bot else ', from the far side')
    above=[x for x in m if x[0]>=q[2]-.5]; below=[x for x in m if x[1]<=q[1]+.5]
    if above and below: return 'inside, %s long'%fmt(q[2]-q[1])
    gap=(q[1]-max(x[1] for x in below)) if below else (min(x[0] for x in above)-q[2]) if above else 0
    if gap>2.5 and q[2]-q[1]<6: return ('near wall only' if below else 'far wall only')
    return '%s deep%s'%(fmt(top_-q[1] if below else q[2]-bot_),'' if below else ', from the far side')
def mids(t,at):
    b=t.optimalBoundingBox(False,False); return [w for a in at for w in t.slice(V(0,0,1),b.ZMin+b.ZLength*a)]
def most(w):
    "the corner radius that makes up most of the rounding"
    q={}
    for e in w.Edges:
        if type(e.Curve).__name__=='Line': continue
        a,b=e.ParameterRange; c=e.curvatureAt((a+b)/2); k=round(1/c,1 if type(e.Curve).__name__=='Circle' else 0) if c>1e-4 else 0; q[k]=q.get(k,0)+e.Length
    return max(q,key=q.get)
def openings(s,view,at=(.5,)):
    "cut-outs that are not round, read from a cut through the sheet: (left, bottom, width, height, corner radius)"
    t=turned(s,view); W=mids(t,at); o={}; big=max((w.BoundBox.XLength*w.BoundBox.YLength for w in W),default=0)
    for w in W:
        b=w.BoundBox; rr=[e.Curve.Radius for e in w.Edges if type(e.Curve).__name__=='Circle']
        if b.XLength*b.YLength>.97*big or b.XLength<4 or b.YLength<4: continue
        if len(rr)==len(w.Edges) and abs(b.XLength-b.YLength)<.1: continue
        inside=any(u.BoundBox.XMin<b.XMin-.2 and u.BoundBox.XMax>b.XMax+.2 and u.BoundBox.YMin<b.YMin-.2 and u.BoundBox.YMax>b.YMax+.2 for u in W)
        if inside: o[(round(b.XMin,1),round(b.YMin,1),round(b.XLength,1),round(b.YLength,1))]=(b.XMin,b.YMin,b.XLength,b.YLength,most(w) if len([e for e in w.Edges if type(e.Curve).__name__!='Line']) else 0)
    return sorted(o.values())
def corners(s,view,at=(.5,)):
    "corner points of the outline when it is not a plain rectangle, from the longest straight pieces"
    t=turned(s,view); W=mids(t,at[:1])
    if not W: return []
    w=max(W,key=lambda w:w.BoundBox.XLength*w.BoundBox.YLength); E=[e for e in w.OrderedEdges if type(e.Curve).__name__=='Line' and e.Length>1.2]; p=[]
    if len(E)<=4 or len(E)>26: return []
    for a,b in zip(E,E[1:]+E[:1]):
        a0,a1=a.Vertexes[0].Point,a.Vertexes[-1].Point; b0,b1=b.Vertexes[0].Point,b.Vertexes[-1].Point; d=a1-a0; e=b1-b0; den=d.x*e.y-d.y*e.x
        if abs(den)<1e-6*d.Length*e.Length: continue
        u=((b0.x-a0.x)*e.y-(b0.y-a0.y)*e.x)/den; p.append((a0.x+u*d.x,a0.y+u*d.y))
    return p if len(p)>4 else []
INK='#111'; MU='#666'; DIM='#1c4f9c'
class Sheet:
    W,H=420,297
    def __init__(s): s.o=[]
    def t(s,x,y,t,z=2.8,a='start',c=INK,b=0,rot=0):
        s.o.append('<text x="%.2f" y="%.2f" font-size="%.2f" text-anchor="%s" fill="%s"%s%s>%s</text>'%(x,y,z,a,c,' font-weight="700"' if b else '',' transform="rotate(%g %.2f %.2f)"'%(rot,x,y) if rot else '',html.escape(str(t))))
    def l(s,x1,y1,x2,y2,w=.18,c=INK,d=''): s.o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f"%s/>'%(x1,y1,x2,y2,c,w,' stroke-dasharray="%s"'%d if d else ''))
    def r(s,x,y,w,h,lw=.35,f='none'): s.o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="%s" stroke-width="%.2f"/>'%(x,y,w,h,f,INK,lw))
    def poly(s,L,T,w,c=INK,d=''):
        if not L: return
        p=' '.join('M'+' L'.join('%.2f %.2f'%T(*q) for q in l) for l in L); s.o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round" stroke-linejoin="round"%s/>'%(p,c,w,' stroke-dasharray="%s"'%d if d else ''))
    def arrow(s,x,y,dx,dy): s.o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="%s"/>'%(x,y,x+dx*2+dy*.55,y+dy*2+dx*.55,x+dx*2-dy*.55,y+dy*2-dx*.55,DIM))
    def dimh(s,x1,x2,y,yo,t):
        if x2<x1: x1,x2=x2,x1
        s.l(x1,yo,x1,y+(1.2 if y>yo else -1.2),.13,DIM); s.l(x2,yo,x2,y+(1.2 if y>yo else -1.2),.13,DIM); s.l(x1,y,x2,y,.18,DIM); s.arrow(x1,y,1,0); s.arrow(x2,y,-1,0); s.t((x1+x2)/2,y-.8,t,2.7,'middle',DIM) if x2-x1>len(t)*1.9 else s.t(x2+1.2,y+1,t,2.7,'start',DIM)
    def dimv(s,y1,y2,x,xo,t):
        if y2<y1: y1,y2=y2,y1
        s.l(xo,y1,x+(1.2 if x>xo else -1.2),y1,.13,DIM); s.l(xo,y2,x+(1.2 if x>xo else -1.2),y2,.13,DIM); s.l(x,y1,x,y2,.18,DIM); s.arrow(x,y1,0,1); s.arrow(x,y2,0,-1); s.t(x-.8,(y1+y2)/2,t,2.7,'middle',DIM,rot=-90) if y2-y1>len(t)*1.9 else s.t(x-1,y2+3.4,t,2.7,'end',DIM)
    def svg(s): return '<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297" font-family="DejaVu Sans, Arial, sans-serif"><rect width="420" height="297" fill="#fff"/>'+''.join(s.o)+'</svg>'
def fmt(x): return ('%.1f'%x).rstrip('0').rstrip('.')
SC=[5,2,1,1/2,1/3,1/4,1/5,1/8,1/10,1/15,1/20]; SN={5:'5:1',2:'2:1'}; SN.update({1/k:'1:%d'%k for k in(1,2,3,4,5,8,10,15,20)})
def title(s,no,name,qty,mat,fin,scale,mass,rev,page):
    s.r(6,6,408,285,.6); x,y=236,263; s.r(x,y,178,28,.5)
    for yy in(270,277,284): s.l(x,yy,414,yy,.2)
    s.l(336,y,336,291,.2)
    s.t(x+2,y+5,name,3.8,b=1); s.t(338,y+5,no,3.8,b=1); s.t(x+2,275,'Material: '+mat,2.5); s.t(x+2,282,'Finish: '+fin,2.5); s.t(x+2,289,'Made per machine: %s    Mass: %s'%(qty,mass),2.5)
    s.t(338,275,'Scale %s   Third angle   mm'%scale,2.5); s.t(338,282,'Revision %s, %s Dec 2026   Sheet %s'%(rev,27 if no=='NDM3-156' else 26 if no in NEW else 22,page),2.5); s.t(338,289,'Nutrient Dosing Machine Version 3',2.5)
    s.t(8,289.5,'For a first prototype. Nothing has been built or tested from this drawing. Unless shown: machined +/-0.2, sheet and weld +/-0.8, moulded +/-0.5 mm; break sharp edges 0.3 mm.',2.3,c=MU)
NEW={'NDM3-%03d'%n for n in[2]+list(range(100,105))+[109,110,111,122,124,130,132,133,139,161,168,205]+list(range(181,193))}   # sheets drawn new or changed on 26 December
def draw(shape,no,name,qty,mat,fin,mass,notes,views=('front','top','right','iso'),dims=(),table=('front','top','right'),flat=None,at=(.5,),section=None,rev='B',page='',scale=None,small=0,extra=None):
    """views: up to four. dims: (view, 'h' or 'v', from, to, side offset, text). table: views whose holes are listed. section: (view, axis, at) adds a cut view in place of the isometric one."""
    s=Sheet(); D={v:lines(shape,v) for v in views if v!='sec'}; E={v:full(shape,v) if v!='iso' else ext(D[v][0]+D[v][1]) for v in D}
    if section:
        vw,ax,at=section; bb=shape.BoundBox; big=5000; k=dict(x=0,y=1,z=2)[ax]; c=[-big,-big,-big]; sz=[2*big]*3
        if vw in('front',): c[1]=at            # keep what lies behind the cut
        elif vw=='right': sz[0]=big+at
        elif vw=='top': sz[2]=big+at
        half=shape.common(Part.makeBox(sz[0],sz[1],sz[2],V(*c))); D['sec']=lines(half,vw); E['sec']=full(half,vw)
        face=shape.slice(dict(x=V(1,0,0),y=V(0,1,0),z=V(0,0,1))[ax],at); cutl=[]
        for w in face:
            w2=w.copy(); w2.transformShape(M[vw]); cutl+=[[(p.x,p.y) for p in e.discretize(2 if type(e.Curve).__name__=='Line' else 14)] for e in w2.Edges]
    fr,tp,rt=[v for v in list(views)+['','',''] if v!='iso'][:3]
    sz=lambda v:(E[v][1]-E[v][0],E[v][3]-E[v][2]) if v in E else (0,0)
    wmax,hmax=214,226
    if scale is None:
        for scale in SC:
            w=sz(fr)[0]*scale+sz(rt)[0]*scale+38; h=sz(fr)[1]*scale+sz(tp)[1]*scale+34
            if w<=wmax and h<=hmax: break
    x0=26; y0=14; pos={}
    ytop=y0+10; pos[tp]=(x0,ytop) if tp else None; yfr=ytop+sz(tp)[1]*scale+(24 if tp else 8); pos[fr]=(x0,yfr)
    if rt: pos[rt]=(x0+sz(fr)[0]*scale+26,yfr)
    NAME=dict(front='Front',top='Top',right='Right',left='Left',bottom='Bottom',back='Back',iso='',sec='Section')
    def put(v,px,py,sc):
        e=E[v]; T=lambda u,w:(px+(u-e[0])*sc,py+(e[3]-w)*sc)
        s.poly(D[v][1],T,.13,'#8a8a8a','1.2 .8'); s.poly(D[v][0],T,.3)
        return T
    TT={}; hid=1
    for v in(fr,tp,rt):
        if not v: continue
        px,py=pos[v]; TT[v]=put(v,px,py,scale); e=E[v]; s.t(px,py-3.2 if v!=tp else py-3.2,NAME[v],2.6,c=MU)
        X1,X2=px,px+(e[1]-e[0])*scale; Y1,Y2=py,py+(e[3]-e[2])*scale
        if v!=tp: s.dimh(X1,X2,Y2+9,Y2+.8,fmt(e[1]-e[0]))
        s.dimv(Y1,Y2,X1-9,X1-.8,fmt(e[3]-e[2])) if v!=rt else None
    rows=[]; used={}; let=iter([c for c in 'ABCDEFGHJKLMNPQRSTUVWXYZ']+['A'+c for c in 'ABCDEFGHJK']); 
    for v in table:
        if v not in TT: continue
        H=holes(shape,v); g={}
        for h in H: g.setdefault((h[2],h[4]),[]).append(h)
        for (d,dep),hs in g.items():
            try: L=next(let)
            except StopIteration: break
            for i,h in enumerate(hs):
                X,Y=TT[v](h[0],h[1]); q=max(1.2,d*scale/2+.8); s.l(X-q,Y,X+q,Y,.12,DIM); s.l(X,Y-q,X,Y+q,.12,DIM)
                if len(hs)<=14 or i%4==0: nn=used.setdefault((v,round(X),round(Y)),0); used[(v,round(X),round(Y))]+=1; big=max([z[2] for z in H if abs(z[0]-h[0])<.2 and abs(z[1]-h[1])<.2]); s.t(X+big*scale*.36+.6,Y-big*scale*.36-.6-2.3*nn,L if len(hs)==1 else L+str(i+1),2.1,c=DIM)
            e=E[v]; rows.append((L,NAME[v],len(hs),d,dep,[(h[0]-e[0],h[1]-e[2]) for h in hs]))
    ops=[]; cor=[]
    if flat and flat in TT:
        e=E[flat]
        gr={}
        for o in openings(shape,flat,at): gr.setdefault((round(o[2],1),round(o[3],1),round(o[4],1)),[]).append(o)
        c=0
        for (w,h,rr),q in gr.items():
            few=len(q)<=4
            for i,o in enumerate(q):
                c+=1; X,Y=TT[flat](o[0]+w/2,o[1]+h/2)
                if few or i in(0,len(q)-1): s.t(X,Y+.8+(2.6 if any(abs(o[0]+w/2-p[0]-p[2]/2)<3 and abs(o[1]+h/2-p[1]-p[3]/2)<3 for k2,v2 in gr.items() for p in v2 if k2!=(w,h,rr) and p[2]>w) else 0),'S%d'%c,2.4 if few else 1.8,'middle',DIM,1)
            nm='S%d'%c if len(q)==1 else 'S%d to S%d'%(c-len(q)+1,c)
            ops.append('%s: %s%s x %s%s. Lower left corner at:'%(nm,'%d of '%len(q) if len(q)>1 else '',fmt(w),fmt(h),', corner radius '+fmt(rr) if rr else ', rounded corners')); ps=['%s / %s'%(fmt(o[0]-e[0]),fmt(o[1]-e[2])) for o in q]
            for i in range(0,len(ps),6): ops.append('    '+';  '.join(ps[i:i+6]))
        q=corners(shape,flat,at)
        for i,(x,y) in enumerate(q): X,Y=TT[flat](x,y); s.t(X,Y-.6,'P%d'%(i+1),1.9,'middle','#8a4b00'); cor.append('P%d %s / %s'%(i+1,fmt(x-e[0]),fmt(y-e[2])))
    for d in dims:
        v,k,p,q,off,txt=d; T=TT[v]
        if k=='h': A=T(p,E[v][2])[0],T(q,E[v][2])[0]; y=T(0,E[v][2])[1]+off if off>0 else T(0,E[v][3])[1]+off; s.dimh(A[0],A[1],y,y-off+(.8 if off>0 else -.8),txt or fmt(abs(q-p)))
        else: A=T(E[v][0],p)[1],T(E[v][0],q)[1]; x=T(E[v][1],0)[0]+off if off>0 else T(E[v][0],0)[0]+off; s.dimv(A[0],A[1],x,x-off+(.8 if off>0 else -.8),txt or fmt(abs(q-p)))
    rx=262; ry=14
    v='sec' if section else 'iso'
    if v in D:
        e=E[v]; q=min(140/(e[1]-e[0]),74/(e[3]-e[2])); q=q if v=='iso' else max([k for k in SC if k<=q] or [q]); T=lambda u,w:(rx+(u-e[0])*q,ry+6+(e[3]-w)*q)
        if section: 
            for c in cutl:
                if len(c)>2: s.o.append('<path d="M%s Z" fill="#d9e4f2" stroke="none"/>'%' L'.join('%.2f %.2f'%T(*p) for p in c)) if False else None
            s.poly(D[v][0],T,.3); s.poly(cutl,T,.45,'#b3261e'); s.t(rx,ry+2,'Section at %s = %s, scale %s. Cut edges in red'%(section[1],fmt(section[2]),SN.get(q,fmt(q))),2.6,c=MU); s.dimh(rx,rx+(e[1]-e[0])*q,ry+12+(e[3]-e[2])*q,ry+7+(e[3]-e[2])*q,fmt(e[1]-e[0]))
        else: s.poly(D[v][0],T,.25)
        ry+=(e[3]-e[2])*q+20
    else: ry+=2
    if extra: ry=extra(s,rx,ry,shape)
    if rows:
        s.t(rx,ry,'Holes. Across / up from the lower left corner of that view',2.8,b=1); ry+=4.5
        for L,vn,n,d,dep,ps in rows:
            if ry>222: s.t(rx,ry,'More holes: read them from the STEP file.',2.4); ry+=4; break
            s.t(rx,ry,'%s  %d x dia %s, %s, %s view'%(L,n,fmt(d) if d>=3 or abs(d*10-round(d*10))<.01 else '%.2f'%d,dep,vn.lower()),2.4,b=1); ry+=3.3
            pr=['%s / %s'%(fmt(p[0]),fmt(p[1])) for p in ps]; line=''
            for i,t in enumerate(pr):
                line+=t+(';  ' if i<len(pr)-1 else '')
                if (i+1)%5==0 or i==len(pr)-1:
                    if ry>228: break
                    s.t(rx+4,ry,line,2.2,c='#333'); line=''; ry+=3
            ry+=.6
    if ops:
        ry+=2; s.t(rx,ry,'Openings, %s view. Across / up from its lower left corner'%NAME[flat].lower(),2.8,b=1); ry+=4.3
        for o in ops: s.t(rx,ry,o,2.3); ry+=3.2
    if cor:
        ry+=2; s.t(rx,ry,'Outline corners, %s view, before rounding'%NAME[flat].lower(),2.8,b=1); ry+=4.3
        for i in range(0,len(cor),6): s.t(rx,ry,';  '.join(cor[i:i+6]),2.2,c='#333'); ry+=3
    wr=[]
    for i,n in enumerate(notes):
        ln='%d.'%(i+1)
        for w in n.split():
            if len(ln)+len(w)>104: wr.append(ln); ln='   '
            ln+=' '+w
        wr.append(ln)
    ny=min(max(ry+3,200),258-3.6*len(wr)); s.t(rx,ny,'Notes',2.8,b=1)
    for i,n in enumerate(wr): s.t(rx+(3.4 if n.startswith('  ') else 0),ny+3.8+3.5*i,n.strip(),2.35)
    title(s,no,name,qty,mat,fin,SN.get(scale,fmt(scale)),mass,rev,page)
    return s,dict(scale=scale,size=[round(x,2) for x in (lambda b:(b.XLength,b.YLength,b.ZLength))(shape.optimalBoundingBox(False,False))],rows=[(r[0],r[1],r[2],r[3]) for r in rows])
