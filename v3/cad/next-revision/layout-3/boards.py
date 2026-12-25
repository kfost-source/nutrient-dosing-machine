"""Our own circuit boards, read from the shape files in electronics/ with the color of every face. The part shapes on them come from KiCad's libraries (CC-BY-SA 4.0 with KiCad's exception for designs)."""
import Part,FreeCAD as App,re,os,glob,json

HERE=os.path.dirname(os.path.abspath(__file__)); DIRS=[os.environ.get('V3BOARDS',''),os.path.join(HERE,'..','..','electronics'),os.path.join(HERE,'..','..','..','electronics','next-revision'),os.path.join(HERE,'..','..','..','electronics')]   # the last two while this folder waits in next-revision
def path(n):
    for d in DIRS:
        for p in(os.path.join(d,n+'.step'),os.path.join(d,n,n+'.step')):
            if d and os.path.exists(p): return p
    raise FileNotFoundError(n)
PAL=[((.82,.82,.78),'zinc'),((.69,.66,.60),'capb'),((.34,.68,.44),'plugg'),((.89,.89,.81),'capw'),((.31,.48,.41),'pcb'),((.08,.09,.09),'chip'),((.15,.14,.14),'chip'),((.15,.15,.15),'chip'),((.38,.27,.21),'capt'),((.86,.74,.50),'gold'),((.67,.67,.67),'zinc'),((.51,.51,.51),'zinc'),((.84,.60,.12),'gold'),((.92,.92,.90),'capw'),((.35,.35,.35),'chip'),((.42,.42,.42),'chip'),((.85,.83,.80),'capw')]
def fin(c): return min(PAL,key=lambda p:sum((a-b)**2 for a,b in zip(p[0],c)))[1]
KIND=dict(PLANE='Plane',CYLINDRICAL_SURFACE='Cylinder',CONICAL_SURFACE='Cone',SPHERICAL_SURFACE='Sphere',TOROIDAL_SURFACE='Toroid')
def parse(p):
    "for every solid in the file: the kinds of its faces in order, and the color of each"
    t=re.sub(r'\n','',open(p).read()); E={int(a):(b,c) for a,b,c in re.findall(r"#(\d+) = ([A-Z_0-9]+)\((.*?)\);(?=#|ENDSEC)",t)}; ids=lambda s:[int(x) for x in re.findall(r'#(\d+)',s)]
    def col(i,d=0):
        k,a=E.get(i,('',''))
        if k=='COLOUR_RGB': return tuple(float(x) for x in a.split(',')[-3:])
        if k=='DRAUGHTING_PRE_DEFINED_COLOUR': return dict(black=(.08,.09,.09),white=(.92,.92,.9),yellow=(.84,.6,.12),red=(.7,.1,.1),green=(.31,.48,.41),blue=(.1,.1,.6)).get(a.strip("' "),(.5,.5,.5))
        for j in ids(a) if d<9 else []:
            c=col(j,d+1)
            if c: return c
    C={}
    for i,(k,a) in E.items():
        if k in('STYLED_ITEM','OVER_RIDING_STYLED_ITEM'):
            q=ids(a); st=re.search(r'\(([^)]*)\)',a)[1]; C[ids(a[a.index(')'):])[0]]=col(ids(st)[0])
    o=[]
    for i,(k,a) in E.items():
        if k in('MANIFOLD_SOLID_BREP','BREP_WITH_VOIDS'):
            f=ids(E[ids(a)[0]][1]); sg=[]
            for x in f:
                q=ids(E[x][1]); sg.append((KIND.get(E.get(q[-1],('',))[0],'BSplineSurface'),len(q)-1))
            o.append((sg,[C.get(x) or C.get(i) for x in f]))
    return o
TOP=1.55   # top of the copper on a 1.51 mm board
def _box(x0,x1,y0,y1,z0,z1,r=0):
    b=Part.makeBox(x1-x0,y1-y0,z1-z0,App.Vector(x0,y0,z0)); return b.makeFillet(r,b.Edges) if r else b
def extra(n):
    "bodies for the parts whose library shape is missing, from their data sheet sizes: (solid, finish), in the coordinates of the board file"
    o=[]
    if n=='SB-1_pump_board':
        x,y=127,-96   # U1, TI TPS54360B in the 8 pin DDA package: body 4.9 x 3.9 x 1.6, 6.0 over the leads, pitch 1.27
        b=_box(x-1.95,x+1.95,y-2.45,y+2.45,TOP+.1,TOP+1.6); b=b.makeChamfer(.12,b.Edges).cut(Part.makeCylinder(.3,.2,App.Vector(x-1.25,y+1.75,TOP+1.52))); o.append((b,'chip'))
        for s in(-1,1):
            for k in range(4):
                p=[(1.9,.95),(2.35,.95),(2.55,.22),(3.0,.22),(3.0,0),(2.38,0),(2.18,.73),(1.9,.73)]; yy=y+(k-1.5)*1.27-.205
                o.append((Part.Face(Part.makePolygon([App.Vector(x+s*u,yy,TOP+w) for u,w in p+p[:1]])).extrude(App.Vector(0,.41,0)),'zinc'))
        x,y=144.95,-96.4   # F1, Littelfuse 1812L050 resettable fuse: 4.55 x 3.24 x 0.63, end bands 0.5
        o+=[(_box(x-1.8,x+1.8,y-1.55,y+1.55,TOP,TOP+.58,.08),'pcb'),(_box(x-2.275,x-1.78,y-1.62,y+1.62,TOP,TOP+.63,.08),'zinc'),(_box(x+1.78,x+2.275,y-1.62,y+1.62,TOP,TOP+.63,.08),'zinc')]
    if n=='SP-1_input_guard':
        x,y=95.9,-43.2   # L1, Vishay IHLP-6767GZ choke: 17.15 x 17.15 x 7.0, a flat terminal bent under each side
        o.append((_box(x-8.5,x+8.5,y-8.575,y+8.575,TOP+.15,TOP+7,.7),'chip'))
        for s in(-1,1): o.append((_box(min(x+s*8.4,x+s*8.65),max(x+s*8.4,x+s*8.65),y-5.9,y+5.9,TOP,TOP+3.6,.08),'zinc')); o.append((_box(min(x+s*6.2,x+s*8.65),max(x+s*6.2,x+s*8.65),y-5.9,y+5.9,TOP,TOP+.2,.05),'zinc'))
    return o
def known(n,so):
    "board files made without colors: every part takes the colors of the same part on the earlier, colored board (board_colors.json), the nearest one of the same shape"
    K=json.load(open(os.path.join(HERE,'board_colors.json')))[n]; o=[]; new=0
    for x in so:
        k,v,c=len(x.Faces),x.Volume,x.CenterOfMass; dist=lambda a:sum((p-q)**2 for p,q in zip(a[2],c))
        h=[a for a in K if a[0]==k and abs(a[1]-v)<=.01*v+.002]
        if h: o+=min(h,key=dist)[3]
        else: new+=1; h=[a for a in K if a[0]==k]; h=[a for a in h if .7*v<a[1]<1.4*v]; o+=min(h,key=lambda a:abs(a[1]-v))[3] if h else ['chip']*k
    print(n,'colors from the earlier board,',new,'of',len(so),'parts without the same shape there',flush=True); return o
def load(n):
    "(shape, fin of every face, one box for each part)"
    p=path(n); s=Part.Shape(); s.read(p); J=parse(p); so=s.Solids; f=[]; bad=0; D={}
    for sg,c in J: D.setdefault((len(sg),tuple(a for a,_ in sg)),[]).append((sg,c))
    for x in so:
        ty=tuple(type(y.Surface).__name__ for y in x.Faces); h=D.get((len(ty),ty))
        if not h:
            h=[a for a in J if len(a[0])==len(ty)]
            if not h: bad+=1; f+=['chip']*len(ty); continue
            h=[max(h,key=lambda a:sum(u[0]==v for u,v in zip(a[0],ty)))]
        w=tuple(len(y.Wires) for y in x.Faces); h=[a for a in h if tuple(b for _,b in a[0])==w] or h; f+=[fin(c) if c else 'chip' for c in h[0][1]]
    if open(p).read().count('STYLED_ITEM')<9: f=known(n,so)
    bx=[]
    for x in so:
        b=x.BoundBox
        if len(bx)==0 and b.DiagonalLength>30: pass
        bx.append(b)
    for x,c in [] if n=='SP-1_input_guard' and any(abs(b.XLength-17.2)<.2 and abs(b.ZLength-7)<.2 for b in bx) else extra(n):   # newer board files bring the choke L1 themselves
        so=so+[x]; f+=[c]*len(x.Faces); bx.append(x.BoundBox)
    big=max(so,key=lambda x:x.BoundBox.XLength*x.BoundBox.YLength); ch=[big]+[Part.makeBox(max(b.XLength,.01),max(b.YLength,.01),max(b.ZLength,.01),App.Vector(b.XMin,b.YMin,b.ZMin)) for x,b in zip(so,bx) if x is not big]
    c=Part.makeCompound(so); assert len(c.Faces)==len(f),(len(c.Faces),len(f)); return c,f,Part.makeCompound(ch),bad,big
def texts(n):
    "white printing on the board, from the layout file: text, x, y, angle, height"
    for d in DIRS:
        for p in(os.path.join(d,n+'.kicad_pcb'),os.path.join(d,n,n+'.kicad_pcb')):
            if d and os.path.exists(p):
                o=[]
                for m in re.finditer(r'\n\t\(gr_text "([^"]*)"(.*?)\n\t\)',open(p,encoding='utf8').read(),re.S):
                    if '"F.SilkS"' in m[2]: a=[float(x) for x in re.search(r'\(at ([^)]*)\)',m[2])[1].split()]; o.append((m[1],a[0],a[1],a[2] if len(a)>2 else 0,float(re.search(r'\(size ([\d.]+)',m[2])[1])))
                return o
    return []
