"""LAYOUT 2 (more useful to run). Layout 1 had a frame that was too weak at the real weight and is not included.
Nutrient Dosing Machine Version 3: combined cart layout (FreeCAD, headless).
Version 1's cart dimensions and part shapes are rebuilt here from its build script, then changed for Version 3.
Units mm. X length (screen end to outlet end), Y width (0 = front door), Z up.
Run: <freecad env>/bin/python v3_layout.py     Writes FCStd, STEP, parts json, layout_results.json, meshes."""
import sys,os,json,math,time
import FreeCAD as App, Part
import sys,os,json,math,time  # FreeCAD start-up clears these names
V=App.Vector; HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('V3OUT',os.path.join(os.path.dirname(os.path.abspath(__file__)),'mesh')); os.makedirs(OUT,exist_ok=True)
# ---------------- parameters (what changed from Version 1) ----------------
S=-20      # everything from the bay divider outward moves in by 20 mm
L=8        # tray 82 -> 90 mm deep lifts the shelf by 8
SC=35      # space for the scale under the mixing tank
R=45       # stock tanks, pumps boxes, deck and handles go up by 45
W=560;a=25;t=1.5
ZS=303+L; ZM=ZS+SC; ZTK=600+R; ZD=930+R; HZ=985+R; ZE=370; UP=15   # UP: everything above the 40 mm high base rails is lifted 15 mm at the end; screen box raised 40
XT=[279,461,643]; YC=280; PZ=625+R; ZC=703+R
P=[];BAD=[]
RHO=dict(ss=7930,al=2700,dark=2700,pe_black=950,pe_nat=950,pc=1200,rubber=1150,pp=910,ppw=910,nylon=1150,pvc=1400,abs=1050,absl=1050,blue=1100,red=1100,yel=1100,green=1100,orange=1100,tube=920,tubeb=920,bpt=990,sil=1150,liq=1000,liqs=1100,water=1000,acr=1190,motor=5200,brass=8500,hdpe=950,cable=1300,new=1100,screen=1500,amber=1100,grey=2700)
def box(x0,x1,y0,y1,z0,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
D=dict(x=V(1,0,0),y=V(0,1,0),z=V(0,0,1))
def cyl(c,r,h,ax='z',sg=1): return Part.makeCylinder(r,h,V(*c),D[ax]*sg)
def rbox(x0,x1,y0,y1,z0,z1,r,ax='z'):
    b=box(x0,x1,y0,y1,z0,z1); d=D[ax]
    es=[e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).dot(d))>.99]
    return b.makeFillet(r,es)
def fuse(*s):
    s=list(s[0]) if len(s)==1 and isinstance(s[0],list) else list(s); return s[0].fuse(s[1:]) if len(s)>1 else s[0]
def ring(c,ro,ri,h,ax='z'): return cyl(c,ro,h,ax).cut(cyl(c,ri,h,ax))
def mv(s,x,y,z): s=s.copy(); s.translate(V(x,y,z)); return s
def rot(s,c,ax,ang): s=s.copy(); s.rotate(V(*c),D[ax],ang); return s
def tube(pts,od,id_=0,r=None):
    pts=[V(*p) for p in pts]; r=r or 1.6*od; e=[]; last=pts[0]
    for i in range(1,len(pts)-1):
        p=pts[i];u=(pts[i-1]-p);w=(pts[i+1]-p);lu,lw=u.Length,w.Length;u.normalize();w.normalize()
        an=u.getAngle(w)
        if abs(an-math.pi)<.02: continue
        d=r/math.tan(an/2); d=min(d,.48*lu,.48*lw); rr=d*math.tan(an/2)
        A1=p+u*d;B1=p+w*d; b=(u+w); b.normalize(); C=p+b*(rr/math.sin(an/2)); M=C-b*rr
        if (A1-last).Length>1e-3: e.append(Part.makeLine(last,A1))
        e.append(Part.Arc(A1,M,B1).toShape()); last=B1
    e.append(Part.makeLine(last,pts[-1])); w_=Part.Wire(e); tg=(pts[1]-pts[0])
    o=w_.makePipeShell([Part.Wire(Part.makeCircle(od/2,pts[0],tg))],True,True)
    if id_: o=o.cut(w_.makePipeShell([Part.Wire(Part.makeCircle(id_/2,pts[0],tg))],True,True))
    return o
LAY2=False
def A(n,s,fin,sys_,grp,mass=None,new=False,conn=(),base=False):
    assert s.Solids,n
    if not s.isValid():
        s=s.copy(); s.fix(1e-4,1e-4,1e-3)
        if not s.isValid(): BAD.append(n)
    P.append(dict(lay2=LAY2,base=base,name=n,shape=s,fin=fin,sys=sys_,grp=grp,new=new,conn=set(conn),mass=mass if mass is not None else sum(x.Volume for x in s.Solids)*1e-9*RHO[fin]))
def T(n,pts,od,fin,conn=(),id_=None,r=None,new=False): A(n,tube(pts,od,od*.7 if id_ is None else id_,r),fin,n,'Tubing',new=new,conn=conn)
# ---------------- frame: folded 1.5 mm 316, closed on three sides ----------------
def sec(n,x0,x1,y0,y1,z0,z1,open_,wt=t):
    b=box(x0,x1,y0,y1,z0,z1); lx,ly,lz=x1-x0,y1-y0,z1-z0; k=dict(x=[wt,wt],y=[wt,wt],z=[wt,wt])
    long_='x' if lx==max(lx,ly,lz) else 'y' if ly==max(lx,ly,lz) else 'z'; k[long_]=[-1,-1]
    o,sg=open_[0],open_[1]; k[o]=[wt,-1] if sg=='+' else [-1,wt]
    b=b.cut(box(x0+k['x'][0],x1-k['x'][1],y0+k['y'][0],y1-k['y'][1],z0+k['z'][0],z1-k['z'][1])); A(n,b,'ss','frame','Frame')
X9=930+S
def closed(n,x0,x1,y0,y1,z0,z1,wt,base=False):
    b=box(x0,x1,y0,y1,z0,z1); lx,ly,lz=x1-x0,y1-y0,z1-z0; k=[wt,wt,wt]; k[[lx,ly,lz].index(max(lx,ly,lz))]=-1
    A(n,b.cut(box(x0+k[0],x1-k[0],y0+k[1],y1-k[1],z0+k[2],z1-k[2])),'ss','frame','Frame',base=base)
for n,y,o in(('front',0,'y+'),('rear',W-a,'y-')):
    closed('Base rail '+n,20,X9,y,y+a,159,199,2,True); yi=60 if y==0 else 475; closed('Inner base rail '+n,20,X9,yi,yi+a,159,199,2,True)
    closed('Shelf rail '+n,195,X9-a,y,y+a,ZS-28,ZS-3,2.5); closed('Cradle rail '+n,195,X9-a,y,y+a,ZC-25,ZC,2.5); sec('Top rail '+n,170,X9,y,y+a,ZD-a,ZD,o)
    for x in(170,X9-a): closed('Post %s %d'%(n,x),x,x+a,y,y+a,184,ZD-a,2.5)
for x in(20,170,380,620,X9-a):
    for y0,y1 in((25,60),(85,475),(500,535)): closed('Base cross %d'%x,x,x+a,y0,y1,159,199,3,True)
for x in(170,X9-a): sec('Top cross %d'%x,x,x+a,a,W-a,ZD-a,ZD,'z-')
for x0 in(17,X9):
    for y in(0,60,475,W-a): A('End plug',box(x0,x0+3,y,y+a,159,199),'pp','frame','Frame',base=True)
CX=(72.5,877.5+S)
for x in CX:
    for y in(42.5,W-42.5): A('Caster pad',box(x-52.5,x+52.5,y-42.5,y+42.5,155,159),'ss','frame','Frame',base=True)
A('Tank shelf',box(195,X9-a,0,W,ZS-3,ZS),'al','frame','Frame')
def caster(cx,cy,yaw,k):
    sy='caster%d'%k; wx=cx+38
    o=[(rbox(cx-52.5,cx+52.5,cy-42.5,cy+42.5,151.5,155,8),'ss',.3),(fuse(cyl((cx,cy,140),33,11.5),box(cx-24,cx+28,cy-22,cy+22,131,140)),'ss',.2)]
    for s in(-1,1):
        y0=cy+s*21-1.5; o.append((Part.Face(Part.makePolygon([V(*q) for q in[(cx-26,y0,136),(cx+30,y0,136),(wx+16,y0,78.5),(wx+16,y0,48),(wx-14,y0,48),(wx-22,y0,78),(cx-26,y0,136)]])).extrude(V(0,3,0)),'ss',.1))
    tr=ring((wx,cy-16,62.5),62.5,50,32,'y'); tr=tr.makeFillet(5,[e for e in tr.Edges if isinstance(e.Curve,Part.Circle) and abs(e.Curve.Radius-62.5)<.1])
    o+=[(tr,'rubber',.12),(ring((wx,cy-14.5,62.5),50,42,29,'y').fuse([cyl((wx,cy-18,62.5),14,36,'y'),cyl((wx,cy-4,62.5),44,8,'y')]),'grey',.13),(rot(rbox(wx+24,wx+62,cy-19,cy+19,112,117,2),(wx+20,cy,115),'y',18),'red',.03)]
    for s,f,m in o: A('Caster %d'%k,rot(s,(cx,cy,0),'z',yaw),f,sy,'Casters',m,conn=['frame'])
for k,(x,y,w) in enumerate([(CX[0],42.5,8),(CX[0],W-42.5,-6),(CX[1],42.5,5),(CX[1],W-42.5,-9)]): caster(x,y,w,k+1)
# ---------------- drip tray, 90 mm deep ----------------
TX=(200,X9-a-5); TZ=187
A('Drip tray pan',rbox(TX[0],TX[1],30,530,TZ,TZ+90,10).cut(rbox(TX[0]+1.5,TX[1]-1.5,31.5,528.5,TZ+1.5,TZ+99,9)),'al','tray','Drip tray')
A('Drip tray front',rbox(198,TX[1],2,5,187,ZS-32,1).cut(cyl((240,0,200),9,8,'y')),'al','tray','Drip tray')
A('Tray handle',tube([(480,2,232),(480,-15,232),(620,-15,232),(620,2,232)],10,0,10),'ss','tray','Drip tray')
for x in(382,622): A('Tray glide',box(x,x+21,30,W-30,184,187),'nylon','tray','Drip tray')
# ---------------- skins, doors, handles ----------------
A('Enclosure mounting plate',box(167,170,0,W,184,ZD).cut(cyl((160,50,545),11,20,'x')),'al','plate','Skins')
A('Rear skin',box(170,X9,W,W+2,184,ZD).cut(cyl((230,W-5,560),17,12,'y')),'al','rear skin','Skins')
YB={'E':275,'U':380,'S':485}; XB=843+S; JG=(X9-165,X9-28,30,215)   # acid jug X0,X1,Y0,Y1
dk=box(170,X9,0,W,ZD,ZD+3)
for x in XT: dk=dk.cut(cyl((x,YC,ZD-1),86,5))
for y in YB.values(): dk=dk.cut(cyl((XB,y,ZD-1),49,5))
dk=dk.cut(rbox(JG[0]-2,JG[1]+2,JG[2]-2,JG[3]+2,ZD-1,ZD+4,14))
for x in (250,330,410,490,570): dk=dk.cut(cyl((x,60,ZD-1),22.5,6))
A('Top deck',dk,'al','deck','Skins')
def door(n,b,ax,sy):
    x0,x1,y0,y1,z0,z1=b;e=26
    if ax=='y': fr=rbox(*b,8,'y').cut(rbox(x0+e,x1-e,y0-1,y1+1,z0+e,z1-e,14,'y')); w=rbox(x0+e-6,x1-e+6,y1-5,y1-1,z0+e-6,z1-e+6,12,'y')
    else: fr=rbox(*b,8,'x').cut(rbox(x0-1,x1+1,y0+e,y1-e,z0+e,z1-e,14,'x')); w=rbox(x0+1,x0+5,y0+e-6,y1-e+6,z0+e-6,z1-e+6,12,'x')
    A(n+' frame',fr.cut(w),'dark',sy,'Doors'); A(n+' window',w,'pc',sy,'Doors')
door('Front door',(172,X9-2,-10,-1,ZS-28,ZD-2),'y','front door'); door('Service door',(X9+1,X9+10,2,W-2,548+R,ZD-2),'x','service door')
for z in(430,840): A('Front door latch',cyl((X9-18,-10,z),14,5,'y',-1),'pp','front door','Doors')
A('Service latch',cyl((X9+10,YC,561+R),13,6,'x'),'pp','service door','Doors')
ZL,ZU=330+L,450+L; ZP=[(ZL,y) for y in(70,175,280,385,490)]+[(ZU,y) for y in(70,175,280,385)]
op=box(X9,X9+3,0,W,184,545+R)
for z,y in ZP: op=op.cut(cyl((X9-2,y,z),11.2,8,'x'))
A('Outlet panel',op,'al','outlet panel','Skins')
XV=757+S
dv=box(XV,XV+3,a,W-a,ZS,ZC-25).cut(box(XV-5,XV+8,143,177,566+R,690+R)).cut(box(XV-5,XV+8,500,533,600+R,680+R)).cut(cyl((XV-5,40,ZS+29),9,15,'x')).cut(cyl((XV-5,30,500),6,15,'x'))
A('Bay divider',dv,'al','divider','Skins')
for n,x,xo in(('outlet end',918+S,976+S),('screen end',182,60)):
    A('Push handle '+n,tube([(x,40,ZD+3),(x,40,HZ),(xo,40,HZ),(xo,W-40,HZ),(x,W-40,HZ),(x,W-40,ZD+3)],25,22,40),'ss','handle '+n,'Handles'); A('Handle grip '+n,ring((xo,130,HZ),15.5,12.55,300,'y'),'rubber','handle '+n,'Handles')
for x in(182,918+S):
    for y in(95,W-95): A('Lift eye',fuse(Part.makeTorus(15,4,V(x,y,ZD+25),V(1,0,0)),cyl((x,y,ZD+3),12,5)),'ss','lift eye','Handles')
# ---------------- stock tanks ----------------
def loft(p,q): 
    f=lambda x,y,z:Part.Wire(Part.makePolygon([V(-x,-y,z),V(x,-y,z),V(x,y,z),V(-x,y,z),V(-x,-y,z)])); return Part.makeLoft([f(*p),f(*q)],True,True)
def body(d): return fuse(loft((20-d,20-d,d),(89-d,187-d,122)),rbox(-89+d,89-d,-187+d,187-d,122,285-d,14),cyl((0,0,280-d),70-d,50))
tk=body(0).cut(body(4)).cut(cyl((0,0,300),66,60))
cr=box(195,XV-2,0,W,ZC,ZC+3)
for x in XT: cr=cr.cut(mv(body(-1.5),x,YC,ZTK))
A('Tank cradle plate',cr,'al','frame','Frame')
COL=dict(A='green',B='blue',C='orange')
for n,x in zip('ABC',XT):
    A('TK-%s stock tank'%n,mv(tk,x,YC,ZTK),'pe_black','TK-'+n,'Stock tanks',1.6); A('TK-%s cap'%n,mv(fuse(cyl((0,0,331),82,14),cyl((0,0,345),74,11)),x,YC,ZTK),'pe_black','TK-'+n,'Stock tanks',.2)
    A('Stock %s'%n,mv(body(4.3),x,YC,ZTK).common(box(x-95,x+95,0,W,ZTK,ZTK+230)),'liqs','TK-'+n,'Fluids')
    A('Fill collar %s'%n,ring((x,YC,ZD+3),90.5,85.8,3),COL[n],'deck','Stock tanks')
    A('Outlet elbow %s'%n,fuse(cyl((x,YC,ZTK-60),13,60),cyl((x,YC-38,ZTK-43),6.5,38,'y')),'pp','TK-'+n,'Stock tanks'); A('HV-%s shutoff'%n,cyl((x,212,ZTK-43),7.6,22,'y'),'pp','TK-'+n,'Stock tanks')
    A('LS-%s level strip'%n,box(x-15,x+15,YC-188.5,YC-187.2,ZTK+130,ZTK+270),'new','TK-'+n,'Stock tanks',.02,new=True)
# ---------------- peristaltic pumps ----------------
def kcm(tag,c,face,ax,up):
    o=[(fuse(rbox(-37,37,-3,0,-32,32,9,'y'),rbox(-31,31,-24,-3,-30,30,8,'y')),'pp',.18),(fuse(cyl((0,-24,0),31,9.5,'y',-1),cyl((0,-33.4,0),13,7.7,'y',-1)),'blue',.08),(fuse(rbox(-21,21,0,43,-21,21,4,'y')),'motor',.36)]
    for s in(-1,1): o.append((cyl((s*18,-14,29),7.5,18),'ppw',.01))
    for s,f,m in o:
        if up<0: s=rot(s,(0,0,0),'y',180)
        if ax=='x': s=rot(s,(0,0,0),'z',90)
        A(tag,mv(s,*((c,face,PZ) if ax=='y' else (face,c,PZ))),f,tag,'Dosing pumps',m,conn=['DB-01','DB-02'])
def drybox(n,x0,x1,y0,y1,holes,ax):
    z0,z1=PZ-60,PZ+60; b=rbox(x0,x1,y0,y1,z0,z1,3).cut(box(x0+2,x1-2,y0+2,y1-2,z0+2,z1-2))
    for c in holes: b=b.cut(box(c-21.75,c+21.75,y0-1,y0+3,PZ-21.75,PZ+21.75) if ax=='y' else box(x1-3,x1+1,c-21.75,c+21.75,PZ-21.75,PZ+21.75))
    A(n+' dry box',b,'al',n,'Dosing pumps')
YD=122; drybox('DB-01',205,715,72,142,XT,'y'); drybox('DB-02',785+S,855+S,30,530,[YD,275,380],'x')
IX=dict(A=XT[0]+18,B=XT[1]+18,C=XT[2]+18,D=235,E=540)
for n,x in zip('ABC',XT):
    kcm('DP-'+n,x,72,'y',-1); z=PZ-68.4
    T('L-S'+n,[(x-18,58,PZ-46),(x-18,58,z),(x-18,170,z),(x,200,z),(x,213,z)],6.4,'bpt',['DP-'+n,'TK-'+n],3.2,14); T('L-D'+n,[(x+18,58,PZ-46),(x+18,58,z),(x+18,150,z),(x+18,165,z-3.6)],6.4,'bpt',['DP-'+n,'MX-01'],3.2,12)
for k,y in(('D',YD),('E',275),('U',380)): kcm('DP-'+k,y,855+S,'x',1)
# ---------------- adjustment bottles ----------------
xs=869+S
A('Cartridge shelf',box(XV+3,X9-a,0,W,ZC,ZC+3),'al','frame','Frame')
jx0,jx1,jy0,jy1=JG; jz=ZC+3+18
A('Acid scale plate',box(jx0+4,jx1-4,jy0+4,jy1-4,jz-4,jz).cut(cyl((xs,YD+18,jz-9),12,18)),'al','WT-02','Adjustment bottles',new=True); A('WT-02 load cell',box((jx0+jx1)/2-40,(jx0+jx1)/2+40,(jy0+jy1)/2-37,(jy0+jy1)/2-7,ZC+3,jz-4),'new','WT-02','Adjustment bottles',.12,new=True)
jo=rbox(jx0,jx1,jy0,jy1,jz,ZD-6,18); ji=rbox(jx0+2,jx1-2,jy0+2,jy1-2,jz+2,ZD-8,16)
A('BT-D pH down jug, 4.4 L',jo.cut(ji).fuse(cyl(((jx0+jx1)/2,jy0+60,ZD-6),24,8)),'hdpe','BT-D','Adjustment bottles',.3,new=True); A('BT-D cap',cyl(((jx0+jx1)/2,jy0+60,ZD+2),29,24),'red','BT-D','Adjustment bottles',.05,new=True)
JL=ji.common(box(0,2000,0,W,0,ZD-20)); A('Acid 1 N',JL,'liq','BT-D','Fluids')
A('Acid label',box(jx1,jx1+.4,jy0+22,jy1-22,jz+40,jz+130),'red','BT-D','Adjustment bottles',.01)
A('BT-D dry break',cyl((xs,YD+18,ZC-18),8,39),'pp','BT-D','Adjustment bottles',.02,conn=['frame','WT-02'])
for k,y in YB.items():
    c=dict(E='yel',U='blue',S='grey')[k]
    A('BT-%s bottle'%k,fuse(cyl((XB,y,ZC+9),44,190),cyl((XB,y,ZC+199),24,30)).cut(cyl((XB,y,ZC+12),41.5,184)),'hdpe','BT-'+k,'Adjustment bottles',.09); A('BT-%s cap'%k,cyl((XB,y,ZD-22),29.5,35).cut(cyl((XB,y,ZD-23),24.2,25)),c,'BT-'+k,'Adjustment bottles',.04)
    A('BT-%s cup'%k,ring((XB,y,ZC+3),50,47,60).fuse(cyl((XB,y,ZC+3),50,4)),'pp','BT-'+k,'Adjustment bottles'); A('BT-%s label'%k,ring((XB,y,ZC+70),44.4,44,85),c,'BT-'+k,'Adjustment bottles',.01); A('BT-%s dry break'%k,cyl((XB,y,ZC-16),8,22),'pp','BT-'+k,'Adjustment bottles',.02,conn=['frame'])
    if k!='S': A('Reagent %s'%k,cyl((XB,y,ZC+12.2),41.3,175),'liq','BT-'+k,'Fluids')
xs=869+S
T('L-SD',[(xs,YD+18,ZC-17),(xs,YD+18,PZ+46)],4.8,'bpt',['BT-D','DP-D'],1.6,5)
for k in'EU': y=YB[k]; T('L-S'+k,[(XB+8,y,ZC-11),(XB+20,y,ZC-11),(XB+20,y+8,ZC-14),(xs,y+18,ZC-26),(xs,y+18,PZ+46)],4.8,'bpt',['BT-'+k,'DP-'+k],1.6,5)
for j,(k,y) in enumerate((('D',YD),('E',275))):
    xx=780.6+S-j*5.2; zz=582+R+j*13; yy=160+(j-1)*7
    T('L-D'+k,[(xs,y-18,PZ+46),(xs,y-18,ZC-9),(xx,y-18,ZC-9),(xx,yy,ZC-9),(xx,yy,zz),(IX[k],yy,zz),(IX[k],165,600)],4.8,'bpt',['DP-'+k,'MX-01'],1.6,9)
T('L-DU pH up to dilution water',[(xs,362,PZ+46),(xs,362,ZC-9),(745,362,ZC-9),(745,31,ZC-9),(745,31,700),(745,8,665),(745,8,350),(330,8,350),(330,30,331)],4.8,'bpt',['DP-U','L-10 dilution water','divider'],1.6,9,new=True)
# ---------------- mixing tank on its scale ----------------
MX,MY=562.4,280.5; mx0,mx1,my0,my1=MX-152.5,MX+152.5,MY-190.5,MY+190.5
A('WT-01 weighing plate',box(mx0,mx1,my0,my1,ZM-5,ZM),'al','WT-01','Scale',new=True)
for x in(mx0+45,mx1-45):
    for y in(my0+45,my1-45): A('WT-01 load cell',cyl((x,y,ZS),22,SC-5),'new','WT-01','Scale',.25,new=True)
mo=rbox(mx0,mx1,my0,my1,ZM,ZM+205,26); mi=rbox(mx0+3.5,mx1-3.5,my0+3.5,my1-3.5,ZM+3.5,ZM+201.5,23)
A('TK-M mixing tank',mo.cut(mi).cut(cyl((MX,MY,ZM+195),50,20)),'pe_nat','TK-M','Mixing tank',2.1); A('TK-M cap',cyl((MX,MY,ZM+205),58,33),'ppw','TK-M','Mixing tank',.2)
A('Mixed batch, 19 L',mi.common(box(0,2000,0,W,0,ZM+3.5+171)),'liq','TK-M','Fluids')
A('BH-01 outlet',fuse(cyl((385,148,ZM+37),9.5,45,'x'),cyl((398,148,ZM+37),17,12,'x')),'pp','TK-M','Mixing tank'); A('LSHH-M level switch',fuse(cyl((620,420,ZM+205),12,30),cyl((620,420,ZM+170),4,36)),'ppw','TK-M','Mixing tank',.05)
A('MX-02 eductor and return',fuse(cyl((690,165,ZM+30),9,190),cyl((690,165,ZM+198),14,12),Part.makeSphere(11,V(690,165,580)),cyl((690,165,ZM+205),9.8,580-ZM-205)),'ppw','TK-M','Mixing tank',.1,conn=['MX-01']); A('Air sparger',cyl((480,420,ZM+12),8,150,'x'),'new','TK-M','Aeration',.05,new=True)
# ---------------- water inlet and break tank ----------------
def valve(tag,c,ax,flip=1,new=False,conn=()):
    o=[(fuse(rbox(-22,22,-23.4,23.4,-17,21,4),cyl((-34.4,0,0),13,68.8,'x')),'nylon',.17),(fuse(rbox(-16,20,-15,15,28,66,3),cyl((0,0,21),9,8)),'pp',.22),(cyl((0,0,66),8,20),'ss',.03),(rbox(-44,-16,-9,9,32,60,3),'pp',.03)]
    for s,f,m in o:
        if flip<0: s=rot(s,(0,0,0),'z',180)
        if ax=='y': s=rot(s,(0,0,0),'z',90)
        A(tag,mv(s,*c),f,tag,'Valves',m,new=new,conn=conn)
ZI=560;YI=512
A('BH-02 hose connector',fuse(cyl((230,W+2,ZI),16.5,22,'y'),cyl((230,YI,ZI),10.5,50,'y')),'brass','BH-02','Water inlet',.2,conn=['rear skin','ST-01']); A('ST-01 strainer',fuse(cyl((230,YI,ZI),13,42,'x'),cyl((252,YI,ZI-52),14,48)),'ppw','ST-01','Water inlet',.1,conn=['IV-01'])
valve('IV-01',(310,YI,ZI),'x'); A('FT-01 water meter',fuse(cyl((345,YI,ZI),8.5,55,'x'),box(360,384,YI-12,YI+12,ZI-12,ZI+12)),'nylon','FT-01','Water inlet',.1,conn=['IV-01'])
A('Fill spout',tube([(400,YI,ZI),(450,YI,ZI),(450,YI,ZI-28)],12.7,9.5,16),'tubeb','FT-01','Water inlet')
BK=(415,XV-4,477,552,ZS,500)
bo=rbox(BK[0],BK[1],BK[2],BK[3],BK[4],BK[5],8); bi=rbox(BK[0]+3,BK[1]-3,BK[2]+3,BK[3]-3,BK[4]+3,BK[5]+5,6)
A('TK-W break tank',bo.cut(bi).cut(box(BK[1]-8,BK[1]+2,500,530,488,501)),'new','TK-W','Break tank',.75,new=True); BL=bi.common(box(0,2000,0,W,0,485)); A('Dilution water',BL,'water','TK-W','Fluids')
A('TK-W level switch',fuse(cyl((560,515,440),6,75),box(545,575,478,551,501,506)),'ppw','TK-W','Break tank',.06,new=True); A('TK-W outlet',cyl((392,514,335),9.5,26,'x'),'pp','TK-W','Break tank',.03)
# ---------------- two pumps, stacked ----------------
px=276;Z1=362+L;Z2=Z1+116
def shur(tag,pz,new):
    y=-182
    o=[(fuse(cyl((px,372+y,pz),42,138,'y'),cyl((px,510+y,pz),16,6,'y')),'motor',1.5),(fuse(rbox(px-52,px+52,318+y,372+y,pz-50,pz+50,12,'y'),rbox(px-44,px+44,306+y,318+y,pz-42,pz+42,14,'y')),'pp',.55),(fuse(rbox(px-18,px+18,300+y,318+y,pz+22,pz+52,4)),'pp',.05),(fuse(rbox(px-54,px+54,345+y,455+y,pz-53,pz-46,3),box(px-30,px+30,372+y,440+y,pz-46,pz-41)),'ss',.12),(fuse(cyl((px+52,148,pz-22),10.4,20,'x'),cyl((px-72,148,pz-22),10.4,20,'x')),'pp',.02)]
    for s,f,m in o: A(tag,s,f,tag,'Pumps',m,new=new)
    A(tag+' discharge elbow',Part.makeSphere(11,V(191,148,pz-22)).fuse(cyl((191,148,pz-22),10,14,'x')),'ppw',tag,'Pumps',.02)
shur('P-01',Z1,False); shur('P-02',Z2,True)
A('P-02 rack',fuse(box(px-58,px+58,163,273,Z2-57,Z2-53),box(px-61,px-58,163,273,ZS,Z2-53),box(px+58,px+61,163,273,ZS,Z2-53)),'al','rack','Pumps',new=True)
A('P-01 mount',box(px-54,px+54,163,273,ZS,Z1-53),'rubber','P-01','Pumps',.05)
p1,p2=Z1-22,Z2-22
T('L-01 batch to P-01',[(384,148,ZM+37),(372,148,ZM+30),(360,148,p1+8),(347,148,p1)],19,'sil',['TK-M','P-01'],12.7,14)
T('L-09 water to P-02',[(392,514,335),(362,514,335),(362,330,335),(362,215,p2),(362,170,p2),(362,148,p2)],19,'sil',['TK-W','P-02'],12.7,24,new=True); A('P-02 suction elbow',Part.makeSphere(11,V(362,148,p2)).fuse(cyl((345,148,p2),10.5,17,'x')),'ppw','P-02','Pumps',.02,new=True)
# recirculation and injection
T('L-02 P-01 riser',[(191,158,p1),(191,440,p1),(191,440,580),(200,300,580),(200,284,580)],12.7,'tube',['P-01','RV-01','CT'],9.5,22)
valve('RV-01',(200,250,580),'y'); T('L-04 recirculation',[(200,216,580),(200,165,580),(214,165,580)],12.7,'tube',['RV-01','MX-01'],9.5,14)
mf=cyl((212,165,580),12.5,466,'x').cut(cyl((205,165,580),6.4,480,'x')); A('MX-01 injection manifold',mf,'pvc','MX-01','Fittings')
for k,x in IX.items(): A('CV-%s'%k,cyl((x,165,591),6.5,9),COL.get(k,'red' if k=='D' else 'yel'),'MX-01','Fittings',.01)
# concentrate path: tee, meter, valve, check
A('CT concentrate tee',fuse(cyl((191,440,378),10.5,44),cyl((191,440,400),10.5,22,'x')),'ppw','CT','Fittings',.03,conn=['FT-02']); A('FT-02 concentrate meter',fuse(cyl((213,440,400),8.5,50,'x'),box(225,249,428,452,388,412)),'nylon','FT-02','Water inlet',.1,conn=['CV-01'])
valve('CV-01',(298,440,400),'x',new=True)
T('L-03 concentrate',[(333,440,400),(384,440,400),(384,440,500),(384,110,500),(405,40,500),(405,40,352)],12.7,'tube',['CV-01','static mixer'],9.5,18)
# batch fill from the break tank by P-02
T('L-11 water to mixing tank a',[(191,158,p2),(191,372,p2),(255,372,p2)],12.7,'tubeb',['P-02','FV-01'],9.5,20,new=True); valve('FV-01',(290,372,p2),'x',new=True)
T('L-11 water to mixing tank b',[(325,372,p2),(341,372,p2),(341,372,590),(440,372,590),(440,372,ZM+206)],12.7,'tubeb',['FV-01','TK-M'],9.5,15,new=True)
T('L-10 dilution water',[(191,138,p2),(191,118,p2),(191,118,322),(191,35,322),(345,35,322),(362,40,340),(376,40,340)],12.7,'tubeb',['P-02','FT-03','static mixer'],9.5,15,new=True)
A('FT-03 water meter',box(179,203,106,130,372,396),'nylon','FT-03','Water inlet',.08,new=True)
# static mixer, outlet check cell, series valve
zm=ZS+29; A('MX-03 static mixer',fuse(cyl((374,40,zm),10.5,32,'x'),cyl((405,40,zm),10.5,22),cyl((404,40,zm),14.5,186,'x')),'new','static mixer','Outlet check',.25,new=True)
A('OC-01 outlet check cell',rbox(604,716,13,67,ZS+7,ZS+69,4).cut(cyl((600,40,zm),8,125,'x')),'acr','OC-01','Outlet check',new=True,conn=['static mixer']); A('OC-01 fittings',fuse(cyl((590,40,zm),9,14,'x'),cyl((716,40,zm),9,14,'x'),box(620,700,20,60,ZS,ZS+7)),'ppw','OC-01','Outlet check',.05,new=True,conn=['static mixer'])
def probe(tag,x,y,f,sy,new=False): A(tag,fuse(cyl((x,y,ZS+35),8,36),cyl((x,y,ZS+69),16,14),cyl((x,y,ZS+83),14.5,92),cyl((x,y,ZS+175),8,20)),f,sy,'Sensors',.3,new=new)
probe('AT-03 outlet pH',632,40,'blue','OC-01',True); probe('AT-04 outlet EC',688,40,'dark','OC-01',True)
T('L-12 outlet to series valve',[(729,40,zm),(749.5,40,zm),(749.5,40,600),(870,40,600),(870,490,600),(870,490,472)],12.7,'tube',['OC-01','divider','SV-01'],9.5,14,new=True)
valve('SV-01',(842+S,490,ZU),'x',new=True); A('SV-01 inlet elbow',Part.makeSphere(11,V(870,490,ZU)).fuse([cyl((856,490,ZU),10,14,'x'),cyl((870,490,ZU),9.8,20)]),'ppw','SV-01','Fittings',.03,new=True)
# batch flow cell
fx=208; A('FC-01 batch flow cell',rbox(fx,fx+190,52,110,ZS+7,ZS+69,4).cut(cyl((205,81,zm),8,196,'x')),'acr','FC-01','Sensors'); A('FC-01 feet',fuse(box(212,230,56,106,ZS,ZS+7),box(376,394,56,106,ZS,ZS+7)),'pp','FC-01','Sensors')
for x,n,f in((238,'AT-01A pH','blue'),(303,'AT-01B pH','blue'),(368,'AT-02 EC','dark')): probe(n,x,81,f,'FC-01')
A('FC-01 elbows',fuse(cyl((192,81,zm),8.5,16,'x'),cyl((190,81,zm),9.5,22),cyl((398,81,zm),8.5,8,'x')),'ppw','FC-01','Fittings',.04)
T('L-06 cell feed',[(190,81,zm+22),(190,84,400),(177,100,430),(177,165,520),(196,165,566)],9.5,'tube',['FC-01','L-04 recirculation','P-02'],6.35,14); T('L-06 cell return',[(406,81,zm),(421,81,zm),(421,81,560),(440,140,590),(465,140,590),(465,140,ZM+206)],9.5,'tube',['FC-01','TK-M'],6.35,12)
# air pump
A('AP-01 air pump',rbox(500,620,482,532,590,652,8),'new','AP-01','Aeration',.6,new=True); T('L-13 air',[(500,507,610),(486,507,610),(480,440,600),(480,430,ZM+206)],8,'sil',['AP-01','TK-M'],5,10,new=True)
A('AP-01 bracket',box(500,620,532,535,590,ZC-25),'ss','AP-01','Aeration',.1,new=True)
# ---------------- outlet valves ----------------
xm=790+S
for nm,z,ys in(('lower',ZL,(70,175,280,385,490)),('upper',ZU,(70,175,280,385,490))): A('MF-01 %s manifold'%nm,fuse(cyl((xm,60,z),13,465,'y'),*[cyl((xm,y,z),9,18,'x') for y in ys]),'pvc','MF-01','Outlets',.35)
A('MF-01 jumper',cyl((xm,227,ZL+12),9,96),'pvc','MF-01','Outlets',.05); A('PT-01 pressure',cyl((xm-1,440,ZU+13),11,48),'ss','MF-01','Sensors',.15)
for i,(z,y) in enumerate(ZP):
    tg='ZV-%d'%(i+1); valve(tg,(842+S,y,z),'x',-1,conn=['MF-01'])
    A(tg+' outlet',fuse(cyl((876+S,y,z),8,60,'x'),cyl((933+S,y,z),13,6,'x'),cyl((939+S,y,z),11,17,'x')),'ppw',tg,'Outlets',.03,conn=['outlet panel']); A(tg+' collet',ring((956+S,y,z),9.5,6.4,3.5,'x'),'blue' if i!=4 else 'red',tg,'Outlets',.005)
P[-1]['conn']|={'MF-01'}
for q in P:
    if q['sys']=='SV-01': q['conn']|={'MF-01'}
# ---------------- power supply under the screen box, 300 W class ----------------
A('PS-01 adapter, 300 W',rbox(32,152,165,395,190,240,5),'pp','PS-01','Power',1.7,new=True); A('PS-01 tray',box(20,166,160,400,184,190),'al','PS-01','Power',conn=['plate'])
# ---------------- control box ----------------
en=rbox(10,150,80,480,ZE,ZE+600,6,'x'); en=en.cut(box(21,148.5,81.5,478.5,ZE+1.5,ZE+598.5)); A('Enclosure',en,'grey','EN-01','Control box',6.8)
zc=ZE+455; hood_z=ZE+600
dr=rbox(0,10,82,478,ZE+2,ZE+598,6,'x').cut(box(-2,12,156,404,zc-90,zc+90)); A('Enclosure door',dr,'grey','EN-01','Control box',4.2)
A('HMI bezel',rbox(-6.5,0,150,410,zc-95.5,zc+95.5,4,'x').cut(box(-7,-5.7,171,389,zc-68,zc+68)),'dark','EN-01','Control box',.5); A('HMI screen',box(-5.9,-5.6,171.2,388.8,zc-67.8,zc+67.8),'screen','EN-01','Control box',0); A('HMI housing',box(0,36,158,402,zc-88,zc+88),'dark','EN-01','Control box',1.3)
ez=ZE+280; A('E-stop guard',ring((-6,372,ez),48,30,6,'x'),'yel','EN-01','Control box',.05); A('E-stop',cyl((-8,372,ez),20,14,'x'),'red','EN-01','Control box',.1)
for y,f in((150,'green'),(205,'amber'),(260,'red')): A('Lamp',cyl((-6,y,ez),11,8,'x'),f,'EN-01','Control box',.03)
A('Reset',cyl((-7,190,ez-70),10.5,9,'x'),'blue','EN-01','Control box',.03); A('Back panel and devices',box(133,136,106,454,ZE+20,ZE+580),'ss','EN-01','Control box',3.9)
A('Control devices',fuse(box(66,126,116,396,ZE+240,ZE+330),box(56,126,125,320,ZE+430,ZE+530),box(80,126,112,450,ZE+90,ZE+165)),'absl','EN-01','Control box',3.0)
A('Sun hood, slides out over the screen',box(12,150,110,450,hood_z,hood_z+3),'dark','EN-01','Control box',.4,new=True)
for y in(110,450):
    for z in(ZE+40,ZE+560): A('Standoff',cyl((150,y,z),9,17,'x'),'ss','EN-01','Control box',.03,conn=['plate'])
A('Cable transit',box(145,174,385,465,ZE+515,ZE+555),'pp','EN-01','Control box',.2,conn=['plate','W01 loom'])
A('Beacon',fuse(cyl((215,500,ZD+3),24,16),cyl((215,500,ZD+19),21,30)),'amber','deck','Handles',.1)
# ---------------- cable looms (space claims) ----------------
A('W01 loom',tube([(174,447,ZE+535),(182,482,ZE+535),(182,515,ZE+500),(182,515,700),(725,517,700),(752,517,700),(752,517,575),(840,517,575)],13,0,18),'cable','W01 loom','Cables',conn=['plate','EN-01','divider'])
A('W03 loom',tube([(182,515,690),(181,480,680),(181,120,680),(181,85,640),(181,85,590)],9.5,0,14),'cable','W03 loom','Cables',conn=['W01 loom'])
# ================= LAYOUT 2: changes that help the person running it =================
LAY2=True
# 1 water wand: plain water, metered, before any nutrient joins the line
A('WT tee',fuse(cyl((262,35,322),10.4,26,'x'),cyl((275,35,322),10.5,22)),'ppw','wand line','Water wand',.03,conn=['L-10 dilution water','L-14 wand feed','L-DU pH up to dilution water'])
valve('WV-01',(225,50,545),'x',conn=['wand line'])
T('L-14 wand feed',[(275,35,342),(275,35,520),(275,50,545),(259,50,545)],12.7,'tubeb',['wand line','WV-01'],9.5,16)
A('CV-W check valve and coupler',fuse(cyl((160,50,545),9,32,'x'),cyl((136,50,545),13,27,'x')),'ppw','CV-W','Water wand',.08,conn=['WV-01','plate','hose'])
A('Wand hose, 1.5 m',fuse([Part.makeTorus(25,5.5,V(95,40,260+i*11.4)) for i in range(10)]+[tube([(70,40,362),(70,40,520),(75,40,560),(75,40,591)],11,0,30),tube([(120,40,362),(120,40,480),(126,50,545),(138,50,545)],11,0,20)]),'tubeb','hose','Water wand',.25,conn=['CV-W','wand'])
A('Wand',fuse(cyl((75,40,600),8,250),rbox(62,88,26,54,850,960,8),cyl((75,40,590),13,14)),'dark','wand','Water wand',.25); A('Wand clip',fuse(box(88,167,34,46,700,712),ring((75,40,700),13,8.2,12)),'ss','wand','Water wand',.05,conn=['plate'])
# 2 rinse ball in the mixing tank
A('Rinse ball',fuse(cyl((440,372,ZM+186),6,20),Part.makeSphere(13,V(440,372,ZM+188))),'ss','TK-M','Cleaning',.05,conn=['L-11 water to mixing tank b'])
# 3 drain on the drip tray, so nobody lifts a full tray
A('Tray drain valve',fuse(cyl((240,-14,200),8,50,'y'),box(234,246,-19,-14,186,214)),'red','tray','Cleaning',.12)
# 4 work top with calibration cups
A('Work top mat',box(212,735,8,182,ZD+3,ZD+5).cut([cyl((x,60,ZD),22.5,9) for x in (250,330,410,490,570)]),'dark','work top','Calibration'); A('Work top rim',box(212,735,8,182,ZD+5,ZD+11).cut(box(216,731,12,178,ZD+4,ZD+12)),'dark','work top','Calibration')
for x,c in zip((250,330,410,490,570),('red','green','yel','ppw','grey')): A('Calibration cup',fuse(ring((x,60,ZD-36),22,20,41),cyl((x,60,ZD-36),22,2),ring((x,60,ZD+5),26,20,2)),c,'work top','Calibration',.03,conn=['deck'])
# 5 lights: one inside, one beside every filler
A('Inside light',box(205,715,27,35,ZC-33,ZC-26),'screen','lights','Lights',.1)
for x in XT: A('Refill light',box(x-22,x+22,183,187,ZD+3,ZD+6),'screen','lights','Lights',.01)
for y in YB.values(): A('Refill light',box(XB-56,XB-52,y-15,y+15,ZD+3,ZD+6),'screen','lights','Lights',.01)
A('Refill light',box(JG[0]-9,JG[0]-5,JG[2]+40,JG[2]+80,ZD+3,ZD+6),'screen','lights','Lights',.01)
# 6 care cabinet for gloves, goggles, buffers, brushes and spare tubes
cab=rbox(18,163,486,556,340,800,4); A('Care cabinet',cab.cut(box(12,161.8,487.2,554.8,341.2,798.8)),'al','care cabinet','Care cabinet'); A('Care cabinet door',box(15,18,486,556,340,800),'grey','care cabinet','Care cabinet',.35)
for z in(480,640): A('Care cabinet shelf',box(20,161,488,554,z,z+1.5),'al','care cabinet','Care cabinet')
A('Gloves, goggles, buffers, spares',fuse(box(30,150,492,550,344,420),box(30,150,492,550,484,570),box(30,150,492,550,644,720)),'orange','care cabinet','Care cabinet',1.2)
LAY2=False
for q in P:
    if q['grp']!='Casters' and not q['base']: q['shape']=mv(q['shape'],0,0,UP)
# =====================================================================================================
tm=time.time(); res={}
def bb(ps): bs=[q['shape'].BoundBox for q in ps]; return [min(b.XMin for b in bs),max(b.XMax for b in bs),min(b.YMin for b in bs),max(b.YMax for b in bs),min(b.ZMin for b in bs),max(b.ZMax for b in bs)]
def ob(q): b=q['shape'].BoundBox; return q['shape'].optimalBoundingBox(False,False) if (b.XMin<0 or b.XMax>960 or b.YMin<-12 or b.YMax>575 or b.ZMin<2 or b.ZMax>1035) else b
OB=[ob(q) for q in P]; e=[min(b.XMin for b in OB),max(b.XMax for b in OB),min(b.YMin for b in OB),max(b.YMax for b in OB),min(b.ZMin for b in OB),max(b.ZMax for b in OB)]; res['envelope']=[round(x,1) for x in e]; res['size']=[round(e[i+1]-e[i],1) for i in(0,2,4)]
for i,ax in enumerate('XYZ'):
    k=lambda q,s:(q['shape'].BoundBox.__getattribute__(ax+s)); res['extreme_'+ax]=[min(P,key=lambda q:k(q,'Min'))['name'],max(P,key=lambda q:k(q,'Max'))['name']]
# clashes: every pair from different systems, overlap volume over 2 mm3, plus closest gaps
cl=[];ex=[]
for i,p in enumerate(P):
    b=p['shape'].BoundBox
    for q in P[i+1:]:
        jn=q['sys'] in p['conn'] or p['sys'] in q['conn']
        if p['sys']==q['sys'] or (p['grp']=='Fluids' or q['grp']=='Fluids'): continue
        if not b.intersect(q['shape'].BoundBox): continue
        try: v=p['shape'].common(q['shape']).Volume
        except Exception as ex: v=-1; cl.append((-1,p['name'],q['name']))
        if jn:
            if v>300: ex.append((round(v),p['name'],q['name']))
        elif v>2: cl.append((round(v),p['name'],q['name']))
res['clashes']=sorted(cl,reverse=True); res['joined_overlaps_over_300mm3']=sorted(ex,reverse=True); res['parts']=len(P); res['invalid_shapes']=BAD
# service paths: what stands in the way when a part is pulled straight out (doors and loose panels open, its own hoses off)
OPEN={'front door','service door','rear skin','deck','work top','lights'}
def path(tags,dr,far):
    b=None; tags=set(tags)
    for q in P:
        if q['sys'] in tags and q['grp']!='Fluids': b=q['shape'].BoundBox if b is None else b.united(q['shape'].BoundBox)
    x=[b.XMin+1,b.XMax-1,b.YMin+1,b.YMax-1,b.ZMin+1,b.ZMax-1]; k,sg='xyz'.index(dr[0]),dr[1]
    if sg=='+': x[2*k+1]=far
    else: x[2*k]=far
    v=box(x[0],x[1],x[2],x[3],x[4],x[5]); return sorted({q['sys'] if q['grp']!='Frame' else q['name'] for q in P if q['sys'] not in tags and q['sys'] not in OPEN and q['grp']!='Fluids' and q['shape'].BoundBox.intersect(v.BoundBox) and q['shape'].common(v).Volume>50})
res['in_the_way']={}
for nm,tg,dr,far in(('P-01 batch pump',['P-01'],'y-',-30),('P-02 water pump',['P-02'],'y-',-30),('DP-A nutrient pump',['DP-A'],'y-',-30),('DP-D acid pump',['DP-D'],'x+',1000),('AT-01A pH probe (up 130 mm)',[],'z+',0),('IV-01 inlet valve',['IV-01'],'y+',600),('ZV-1 zone valve',['ZV-1'],'x+',1000),('ZV-9 zone valve',['ZV-9'],'y-',-30),('SV-01 series valve',['SV-01'],'x+',1000),('Air pump',['AP-01'],'y+',600),('Drip tray',['tray'],'y-',-600),('Mixing tank',['TK-M'],'y-',-400),('Flow cell',['FC-01'],'y-',-150),('Outlet cell',['OC-01'],'y-',-150)):
    if tg: res['in_the_way'][nm]=path(tg,dr,far)
# mass and tilt. Budget mass from v3_checks: 79.1 kg dry, 95 with growth
def cg(ps): m=sum(q['mass'] for q in ps); return m,[sum(q['mass']*getattr(q['shape'].CenterOfMass if hasattr(q['shape'],'CenterOfMass') else q['shape'].BoundBox.Center,c) for q in ps)/m for c in'xyz']
def com(s):
    vs=[(x.Volume,x.CenterOfMass) for x in s.Solids]; m=sum(v for v,_ in vs); return [sum(v*getattr(c,k) for v,c in vs)/m for k in'xyz']
for q in P: q['cog']=com(q['shape'])
def cg(L_): m=sum(x[0] for x in L_); return m,[sum(x[0]*x[1][i] for x in L_)/m for i in range(3)]
dry=[(q['mass'],q['cog']) for q in P if q['grp']!='Fluids']; md,cd=cg(dry)
liq=[(q['mass'],q['cog'],q['shape'].BoundBox,q['name']) for q in P if q['grp']=='Fluids']
UNM=5.0 # wires, glands, screws, brackets not drawn (Version 1 allowed 6 with fewer brackets drawn)
def tilt(total,full,fill=1.0,skip=()):
    al=[(total-md,[450,280,485])]; items=dry+al
    lq=[(m*fill if b.ZLength>50 else m,[c[0],c[1],b.ZMin+(c[2]-b.ZMin)*fill],b) for m,c,b,n in liq if not any(k in n for k in skip)] if full else []
    out={}
    for nm,ax,edge,sg in(('+X',0,CX[1]-38,1),('-X',0,CX[0]+38,-1),('+Y',1,W-42.5-38,1),('-Y',1,42.5+38,-1)):
        th=0
        while th<45:
            tn=math.tan(math.radians(th)); M=Z=C=0
            for m,c in[(x[0],x[1]) for x in items]: M+=m;C+=m*c[ax];Z+=m*c[2]
            for m,c,b in lq:
                w=(b.XLength,b.YLength)[ax]; h=max(b.ZLength*fill,1); k=min(tn,2*h/w); d=w*w*k/(12*h); M+=m;C+=m*(c[ax]+sg*d);Z+=m*(c[2]+w*w*k*k/(24*h))
            if sg*(edge-C/M)<=Z/M*tn: break
            th+=.05
        out[nm]=round(th,1)
    a_=items+[(x[0],x[1]) for x in lq]; M,c=cg(a_); return dict(kg=round(M,1),cog=[round(x) for x in c],tilt=out,worst=min(out.values()))
res['modelled_dry_kg']=round(md,1)
M0=md+UNM; low=('Mixed','Dilution')
res['dry_kg']=round(M0,1)
for nm,a_ in dict(dry=(M0,False),full=(M0,True),half=(M0,True,.5),top_full_bottom_empty=(M0,True,1.0,low),top_half_bottom_empty=(M0,True,.5,low),light_build_full=(79.1 if md<79.1 else M0,True)).items(): res['tilt_'+nm]=tilt(*a_)
res['caster_need_kg']=round(res['tilt_full']['kg']/3,1)
sc=[q for q in P if q['sys']=='TK-M' or q['name']=='WT-01 weighing plate']; g=[]
for q in P:
    if q['sys'] in('TK-M','WT-01') or q['grp'] in('Fluids','Tubing'): continue
    for w in sc:
        if w['grp']=='Fluids' or q['sys'] in w['conn']: continue
        b=w['shape'].BoundBox; c=q['shape'].BoundBox
        if max(b.XMin-c.XMax,c.XMin-b.XMax,b.YMin-c.YMax,c.YMin-b.YMax,b.ZMin-c.ZMax,c.ZMin-b.ZMax)<12: g.append((round(w['shape'].distToShape(q['shape'])[0],1),w['name'],q['name']))
res['closest_to_weighed_tank']=sorted(g)[:6]
# volumes
res['litres']={q['name']:round(sum(s.Volume for s in q['shape'].Solids)*1e-6,2) for q in P if q['grp']=='Fluids'}
TL=TX[1]-TX[0]-3; TWd=497; dep=88.5+0; slope=math.tan(math.radians(2)); res['tray_L_level']=round(TL*TWd*dep*1e-6,1); res['tray_L_2deg']=round(TL*TWd*(dep-TL*slope/2)*1e-6,1); res['tray_need_L']=25.0
res['seconds_checks']=round(time.time()-tm)
json.dump(res,open(HERE+'/layout_results.json','w'),indent=1); json.dump([dict(name=q['name'],system=q['sys'],group=q['grp'],finish=q['fin'],new_in_v3=q['new'],layout2=q['lay2'],mass_kg=round(q['mass'],3),box=[round(x,1) for x in(q['shape'].BoundBox.XMin,q['shape'].BoundBox.YMin,q['shape'].BoundBox.ZMin,q['shape'].BoundBox.XMax,q['shape'].BoundBox.YMax,q['shape'].BoundBox.ZMax)]) for q in P],open(HERE+'/layout_parts.json','w'),indent=0)
print(json.dumps(res,indent=1))
if 'export' in sys.argv:
    doc=App.newDocument('V3_layout'); G={}
    for q in P:
        if q['grp'] not in G: G[q['grp']]=doc.addObject('App::Part',q['grp'].replace(' ','_')); G[q['grp']].Label=q['grp']
        o=doc.addObject('Part::Feature','P'); o.Shape=q['shape']; o.Label=q['name']; G[q['grp']].addObject(o)
    doc.recompute(); doc.saveAs(HERE+'/NDM-V3_layout.FCStd'); Part.makeCompound([q['shape'] for q in P]).exportStep(HERE+'/NDM-V3_layout.step')
import MeshPart
idx=[]
for i,q in enumerate(P):
    m=MeshPart.meshFromShape(Shape=q['shape'],LinearDeflection=.25,AngularDeflection=.25,Relative=False); f='%03d.stl'%i; m.write(OUT+'/'+f); idx.append(dict(f=f,name=q['name'],fin=q['fin'],grp=q['grp'],sys=q['sys'],new=q['new'],lay2=q['lay2']))
json.dump(idx,open(OUT+'/index.json','w'))
