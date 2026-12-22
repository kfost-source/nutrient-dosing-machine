import sys,os,csv,json,math,time,traceback
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else '/root/pr02/cad')
from helpers import *
P={r['name']:float(r['value']) for r in csv.DictReader(open(HERE+'/params.csv'))}
PARTS=[];WARN=[]
RHO=dict(ss_brushed=7930,ss_sheet=7930,steel_grey=7850,powder_white=2700,powder_green=2700,powder_dark=2700,al_clear=2700,pe_black=950,pe_natural=950,pc_clear=1200,acrylic=1190,
 rubber=1150,tpr_grey=1200,pp_black=910,pp_white=910,pp_grey=910,pvc_grey=1400,pvc_white=1400,nylon_black=1150,nylon_white=1140,abs_dark=1050,abs_light=1050,abs_blue=1100,abs_teal=1050,blue_clear=1200,
 red_plastic=1150,yellow_plastic=1150,green_plastic=1150,bpt=990,lldpe_clear=920,lldpe_blue=920,silicone=1150,liquid_mix=1000,liquid_stock=1100,cable_black=1500,cable_grey=1500,wire_blue=2500,wire_whblue=2500,wire_green=2500,wire_red=2500,
 loom=1100,brass=8500,zinc=7850,chrome=7850,led_green=1100,led_amber=1100,led_red=1100,screen=1500,pcb=1900,motor_black=5200,motor_silver=5200,uhmw=940,gasket=1100,hdpe_white=950,glass=2500)
def A(name,shape,fin,grp,tag='',pn='',g='C',mass=None,mate=''):
    s=shape[0] if isinstance(shape,tuple) else shape
    if s.isNull() or not s.Solids: WARN.append('EMPTY '+name); return
    PARTS.append(dict(name=name,shape=s,fin=fin,grp=grp,tag=tag,pn=pn,grade=g,mate=mate,mass=mass if mass is not None else sum(abs(x.Volume) for x in s.Solids)*1e-9*RHO.get(fin.split(':')[0],1200)))
def T(name,pts,od,id_,fin,grp,tag='',r=None,pn='',mate='tube'):
    s,rm,L=tube(pts,od,id_,r); need=2.0*od if fin not in('bpt','silicone') else 1.4*od
    if mate=='tube' and rm<need: WARN.append('BEND %s r=%.1f need %.1f'%(name,rm,need))
    A(name,s,fin,grp,tag,pn or {6.4:'PharMed BPT 3.2x6.4',4.8:'PharMed BPT 1.6x4.8',12.7:'1/2 in OD LLDPE',9.5:'3/8 in OD LLDPE'}.get(od,''),'B',mate=mate); TUBES.append((name,od,round(L),round(min(rm,999),1)))
TUBES=[]
def LABEL(name,img,b,grp='Labels'): A(name,box(*b),'label:'+img,grp,g='B',mate='label')
W=P['W'];a=P['tube'];t=P['wall'];zb=P['z_base'];zt=P['z_top'];ZT=P['z_tank'];ZM=P['z_mix'];ZE=P['z_enc']
XT=[P['x_tankA']+i*P['pitch'] for i in range(3)]; YC=280
# ============ FRAME ============
F='Frame'
def rail(n,x0,x1,y0,y1,z0,z1,t=t): A(n,sqtube((x0,y0,z0),(x1,y1,z1),a,t),'ss_brushed',F,'FR-01','PR02-FR-01 weldment','B',mate='frame')
for n,y in(('front',0),('rear',W-a)):
    rail('Base rail '+n,20,930,y,y+a,zb,zb+a,P['wall_base']); rail('Top rail '+n,170,930,y,y+a,zt-a,zt); rail('Shelf rail '+n,195,905,y,y+a,275,300); rail('Cradle rail '+n,195,905,y,y+a,678,703)
    for x in(170,905): rail('Post %s %d'%(n,x),x,x+a,y,y+a,zb+a,zt-a)
for x in(20,170,380,640,905): rail('Base cross %d'%x,x,x+a,a,W-a,zb,zb+a,P['wall_base'] if x in(20,170,905) else t)
for x in(170,905): rail('Top cross %d'%x,x,x+a,a,W-a,zt-a,zt)
for x in(20,825):
    for y in(0,W-85): A('Caster pad %d %d'%(x,y),box(x,x+105,y,y+85,155,159),'ss_sheet',F,'FR-02','PR02-FR-02','B',mate='frame')
    # gussets
for x,s in((195,1),(905,-1)):
    for y in(W-3,):
        g=Part.Face(Part.makePolygon([V(x,y,184),V(x+s*45,y,184),V(x,y,229),V(x,y,184)])).extrude(V(0,3,0)); A('Gusset %d %d'%(x,y),g,'ss_sheet',F,'FR-03','PR02-FR-03','B',mate='frame')
for y in(0,W-a):
    for z in(zb,):
        for x,sg in((20,-1),(930,1)): A('End cap %d %d %d'%(x,y,z),fuse(rbox(x if sg>0 else x-3,x+3 if sg>0 else x,y,y+a,z,z+a,1),box(x-12 if sg>0 else x,x if sg>0 else x+12,y+3.2,y+a-3.2,z+3.2,z+a-3.2)),'pp_black',F,'FR-07','25 mm square tube plug','B',mate='frame')
# weld beads: small tori-like rings at post feet
for x in(170,905):
    for y in(0,W-a):
        b=box(x-1.6,x+a+1.6,y-1.2 if y==0 else y-1.6,y+a+(1.6 if y==0 else 1.2),zb+a-1.4,zb+a+1.6).cut(box(x,x+a,y,y+a,zb,zb+60)).cut(box(x-9,x+a+9,-9,W+9,zb,zb+a)); A('Weld %d %d'%(x,y),b.makeFillet(.7,[e for e in b.Edges if abs(e.BoundBox.ZMin-(zb+a+1.6))<.01 and e.Length>25.5]) if b.Volume>0 else b,'ss_sheet',F,mate='weld')
sh=box(195,905,a,W-a,300,303).fuse(box(195,905,0,W,300,303))
for x in(238,300): sh=sh.cut(box(x-8,x+8,455,500,299,304))
for i in range(5):
    for j in range(7): 
        cx,cy=450+i*66,115+j*55; sh=sh.cut(cyl((cx,cy,299),14,5))
A('Tank shelf plate',sh,'powder_white',F,'FR-04','PR02-FR-04 3 mm 5052','B',mate='frame')
# ---- casters (Tente KP41BD125-325RX) ----
def caster(cx,cy,sg,yaw):
    G='Casters';o=[]
    pl=rbox(cx-52.5,cx+52.5,cy-42.5,cy+42.5,151.5,155,8,(0,0,1))
    for i in(-40,40):
        for j in(-30,30): pl=pl.cut(cyl((cx+i,cy+j,150),4.5,8))
    o.append(('plate',pl,'ss_brushed'))
    off=38; wx=cx+off
    hd=fuse(cyl((cx,cy,140),33,11.5),cone((cx,cy,132),24,33,8)); o.append(('swivel head',hd,'ss_brushed'))
    side=[]
    for s in(-1,1):
        y0=cy+s*21-(1.5); poly=[V(cx-26,y0,136),V(cx+30,y0,136),V(wx+16,y0,62.5+16),V(wx+16,y0,62.5-14),V(wx-14,y0,62.5-14),V(wx-22,y0,78),V(cx-26,y0,136)]
        f=Part.Face(Part.makePolygon(poly)).extrude(V(0,3,0)); f=f.makeFillet(7,[e for e in f.Edges if abs(e.Length-3)<1e-6]); side.append(f)
    side.append(box(cx-24,cx+28,cy-22,cy+22,130.8,133.8)); o.append(('fork',fuse(side),'ss_brushed'))
    tr=ring((wx,cy-16,62.5),62.5,50,32,'y'); tr=tr.makeFillet(5,[e for e in tr.Edges if isinstance(e.Curve,Part.Circle) and abs(e.Curve.Radius-62.5)<.1]); o.append(('tread',tr,'tpr_grey'))
    hub=ring((wx,cy-14.5,62.5),50,42,29,'y').fuse([cyl((wx,cy-18,62.5),14,36,'y')]+[cyl((wx,cy-4,62.5),44,8,'y')]); 
    for k in range(5): hub=hub.cut(cyl((wx+27*math.cos(k*1.2566),cy-20,62.5+27*math.sin(k*1.2566)),8.5,40,'y'))
    o.append(('wheel centre',hub,'pp_grey'))
    ax=fuse(cyl((wx,cy-27,62.5),5,54,'y'),hexa((wx,cy+22.5,62.5),13,6,'y'),hexa((wx,cy-28.5,62.5),13,6,'y')); o.append(('axle',ax.cut(hub),'zinc'))
    br=rbox(wx+24,wx+62,cy-19,cy+19,112,117,2).fuse(box(cx+20,wx+30,cy-15,cy+15,118,122)); o.append(('brake pedal',rot(br,(wx+20,cy,115),'y',18),'red_plastic'))
    for n,s,f in o:
        s=rot(s,(cx,cy,0),'z',yaw); A('Caster %d %s'%(sg,n),s,f,G,'CA-%02d'%sg,'Tente KP41BD125-325RX','B',mass={'plate':.2,'swivel head':.2,'fork':.2,'tread':.12,'wheel centre':.13,'axle':.05,'brake pedal':.03}[n],mate='caster')
    for i in(-40,40):
        for j in(-30,30): A('Caster %d bolt %d %d'%(sg,i,j),fuse(cyl((cx+i,cy+j,146),4,17),hexa((cx+i,cy+j,146.5),13,5)),'zinc',G,'CA-%02d'%sg,'M8x20 A2-70',mate='fastener')
for k,(x,y,w) in enumerate([(72.5,42.5,8),(72.5,W-42.5,-6),(877.5,42.5,5),(877.5,W-42.5,-9)]): caster(x,y,k+1,w)
# ============ DRIP TRAY ============
G='Drip tray'; tz=187;th=P['tray_h']
for x in(382,642): A('Tray glide %d'%x,box(x,x+21,30,W-30,184,187),'uhmw',G,'TR-02','UHMW-PE strip','B',mate='frame')
tr=rbox(200,900,30,530,tz,tz+th+6,10,(0,0,1)).cut(rbox(201.5,898.5,31.5,528.5,tz+1.5,tz+th+9,9,(0,0,1))).cut(box(190,910,20,540,tz+th,tz+th+10))
A('Drip tray pan',tr,'powder_white',G,'TR-01','PR02-TR-01 welded pan, 1.5 mm 5052, epoxy powder coat','B')
A('Drip tray front',rbox(198,902,2,5,187,271,1),'powder_white',G,'TR-01','PR02-TR-01','B'); A('Tray front web',fuse([box(x,x+15,5,30,200,203) for x in(230,540,855)]),'ss_sheet',G,mate='frame')
hh=tube([(480,2,228),(480,-20,228),(620,-20,228),(620,2,228)],10,0,12)[0]; A('Tray handle',hh,'ss_brushed',G,mate='frame')
A('LS-01 leak sensor',fuse(fcyl((560,300,188.5),16,12),cyl((560,300,200.5),6,8)),'abs_light',G,'LS-01','conductive spot leak sensor (part unresolved)',mate='tubefit')
# ============ PANELS / DOORS ============
G='Skins'
ep=box(167,170,0,W,184,zt); ep=ep.cut(rbox(160,175,385,465,835,875,6,(1,0,0))); A('Enclosure mounting plate',ep,'powder_white',G,'SK-01','PR02-SK-01 3 mm 5052','B',mate='frame')
rp=box(170,930,W,W+2,275,zt); rp=rp.cut(cyl((250,W-5,470),17,12,'y'))
for i in range(9): rp=rp.cut(rbox(560+i*18,568+i*18,W-2,W+4,585,655,3.5,(0,1,0)))
A('Rear skin',rp,'powder_white',G,'SK-02','PR02-SK-02 2 mm 5052','B',mate='frame')
dk=box(170,930,0,W,zt,zt+3)
for x in XT: dk=dk.cut(cyl((x,YC,zt-1),86,5))
YB=[92.5+125*i for i in range(4)]; XB=843
for y in YB: dk=dk.cut(cyl((XB,y,zt-1),49,5))
A('Top deck',dk.makeFillet(1.2,[e for e in dk.Edges if e.BoundBox.ZMin>zt+2.9 and e.Length>500]),'powder_white',G,'SK-03','PR02-SK-03 3 mm 5052','B',mate='frame')
# front door: aluminium frame + polycarbonate
def door(n,x0,x1,y0,y1,z0,z1,ax,tag,pn):
    e=26; 
    if ax=='y':
        fr=rbox(x0,x1,y0,y1,z0,z1,8,(0,1,0)).cut(rbox(x0+e,x1-e,y0-1,y1+1,z0+e,z1-e,14,(0,1,0))); pn_=rbox(x0+e-6,x1-e+6,y1-5,y1-1,z0+e-6,z1-e+6,12,(0,1,0))
    else:
        fr=rbox(x0,x1,y0,y1,z0,z1,8,(1,0,0)).cut(rbox(x0-1,x1+1,y0+e,y1-e,z0+e,z1-e,14,(1,0,0))); pn_=rbox(x0+1,x0+5,y0+e-6,y1-e+6,z0+e-6,z1-e+6,12,(1,0,0))
    A(n+' frame',fr.cut(pn_),'powder_dark',G,tag,pn,'B',mate='frame'); A(n+' window',pn_,'pc_clear',G,tag,'4 mm hard-coated polycarbonate','B',mate='frame')
door('Front door',172,928,-10,-1,275,928,'y','SK-04','PR02-SK-04'); door('Service door',931,940,2,W-2,548,928,'x','SK-05','PR02-SK-05')
for z in(330,600,870): A('Front door hinge %d'%z,fuse(cyl((169,-6,z),5,50),box(169,196,-13,-10,z+2,z+48)),'ss_brushed',G,'SK-04','SS butt hinge 50 mm',mate='frame')
for z in(420,790): A('Front door latch %d'%z,fuse(fcyl((912,-10,z),14,5,'y',1.5,-1),rbox(908,916,-22,-15,z-15,z+15,3)),'pp_black',G,'SK-04','quarter-turn compression latch',mate='frame')
for y in(12,W-62): A('Service hinge %d'%y,fuse(cyl((936,y,930.5),4,50,'y'),),'ss_brushed',G,'SK-05',mate='frame')
A('Service latch',fuse(fcyl((940,YC,561),13,5,'x',1.5),rbox(945,951,YC-15,YC+15,557,565,2.5)),'pp_black',G,'SK-05','quarter-turn compression latch',mate='frame')
op=box(930,933,0,W,184,545)
ZP=[(330,y) for y in(70,175,280,385,490)]+[(450,y) for y in(70,175,280,385)]
for z,y in ZP: op=op.cut(cyl((928,y,z),11.2,8,'x'))
A('Outlet panel',op,'powder_white',G,'SK-06','PR02-SK-06 3 mm 5052','B',mate='frame')
A('Bay divider',box(757,760,a,W-a,303,703).cut(rbox(750,765,143,177,566,690,5,(1,0,0))).cut(cyl((750,445,530),10,20,'x')).cut(rbox(750,765,505,533,600,660,5,(1,0,0))),'powder_white',G,'SK-07','PR02-SK-07 3 mm 5052','B',mate='frame')
# handles
hp=lambda n,pts:A(n,tube(pts,25,22,40)[0],'ss_brushed','Handles','HD-01','PR02-HD 25 x 1.5 mm 304 tube','B',mate='frame')
HZ=P['handle_z']
hp('Push handle, valve end',[(918,40,933),(918,40,HZ),(976,40,HZ),(976,W-40,HZ),(918,W-40,HZ),(918,W-40,933)])
hp('Push handle, panel end',[(182,40,933),(182,40,HZ),(60,40,HZ),(60,W-40,HZ),(182,W-40,HZ),(182,W-40,933)])
for i,(x,y0) in enumerate([(976,130),(60,130)]): A('Handle grip %d'%(i+1),ring((x,y0,HZ),15.5,12.55,300,'y'),'rubber','Handles','HD-02','EPDM grip sleeve',mate='frame')
for x in(182,918):
    for y in(40,W-40): A('Handle flange %d %d'%(x,y),ring((x,y,933),21,12.6,5).fuse(ring((x,y,938),15,12.6,3)),'ss_brushed','Handles','HD-01',mate='weld')
for x in(182,918):
    for y in(95,W-95): 
        tor=Part.makeTorus(15,4,V(x,y,955),V(1,0,0)); A('Lift eye %d %d'%(x,y),fuse(tor,cyl((x,y,933),6,10),fcyl((x,y,933),12,5)),'ss_brushed','Handles','LE-01','DIN 580 M10 A4 lifting eye',mate='fastener')
# ============ STOCK TANKS ============
G='Stock tanks'; t0=lib('A_SP002_5_RT__051'); b=t0.BoundBox; COL=dict(A='powder_green',B='powder_blue',C='powder_orange'); RHO.update(powder_blue=2700,powder_orange=2700)
tk0=mv(t0,-b.Center.x,-b.Center.y,-b.ZMin); 
lo=Part.Wire(Part.makePolygon([V(-14,-13,14),V(14,-13,14),V(14,13,14),V(-14,13,14),V(-14,-13,14)])); hi=Part.Wire(Part.makePolygon([V(-80,-146,128),V(80,-146,128),V(80,182,128),V(-80,182,128),V(-80,-146,128)]))
inner=fuse(Part.makeLoft([lo,hi],True,True),rbox(-80,80,-146,182,128,272,6,(0,0,1)),cyl((0,0,270),68,60)).common(tk0)   # cavity kept clear of the molded grip
shell=tk0.cut(inner)
cr=box(195,755,0,W,703,706)
for x in XT:
    s=mv(tk0,x,YC,ZT); sec=s.common(box(x-95,x+95,0,W,703,706)); bb=sec.BoundBox; cr=cr.cut(rbox(bb.XMin-.3,bb.XMax+.3,bb.YMin-.3,bb.YMax+.3,700,710,12,(0,0,1))).cut(s)
A('Tank cradle plate',cr,'powder_white',F,'FR-05','PR02-FR-05 3 mm 5052','B',mate='frame')
for i,(n,x) in enumerate(zip('ABC',XT)):
    A('TK-%s stock tank'%n,mv(shell,x,YC,ZT),'pe_black',G,'TK-'+n,'A-SP002.5-RT, 2.5 gal','A',mass=1.6,mate='tank')
    li=mv(inner,x,YC,ZT).common(box(x-95,x+95,0,W,ZT,ZT+255)); A('Nutrient %s'%n,li,'liquid_stock','Fluids','TK-'+n,mate='fluid')
    rg=ring((x,YC,zt+3),92,85.8,3)
    for k in range(i+1): rg=rg.fuse(cyl((x+(k-i/2)*24,YC-92,zt+3),6,3))
    A('Fill collar %s'%n,rg,COL[n],G,'TK-'+n,'PR02-TK-02 keyed collar','B',mate='label')
    LABEL('Label tank %s'%n,'tank_%s'%n,(x-55,x+55,20,75,zt+3,zt+3.25))
    # outlet elbow: threaded cap, body, barb, level transmitter
    e=fuse(ring((x,YC,ZT-8),21,15.2,26),cyl((x,YC,ZT-60),13,52),cyl((x,YC-38,557),6.5,38,'y'),cyl((x,YC,557),9,24,'y')); A('Outlet elbow %s'%n,e,'pp_black',G,'EL-'+n,'PP tank outlet elbow, 1/8 in ID barb (part unresolved)',mate='tankfit')
    A('LT-%s level transmitter'%n,fuse(cyl((x,YC+24,557),9.5,6,'y'),hexa((x,YC+30,557),22,10,'y'),cyl((x,YC+40,557),11,38,'y'),cyl((x,YC+78,557),5,8,'y')),'ss_brushed','Instruments','LT-'+n,'0-50 mbar, 0-10 V hydrostatic transmitter (part unresolved)',mate='tubefit')
# ============ DOSING PUMPS (Kamoer KCM) ============
def kcm(n,cx,cz,face,ax,up,head_fin,tag,pn):
    """face = coordinate of the mounting plate front surface. ax 'y' faces -Y, 'x' faces +X. up=+1 ports up, -1 down"""
    o=[]
    pl=rbox(-37,37,-3,0,-32,32,9,(0,1,0)); pl=pl.common(cyl((0,-4,0),40,5,'y'))
    body=rbox(-31,31,-24,-3,-30,30,8,(0,1,0)).common(cyl((0,-30,0),37,30,'y')); 
    o.append(('body',fuse(pl,body),'pp_black'))
    cov=cyl((0,-24,0),31,9.5,'y',-1); cov=cov.makeFillet(5,[e for e in cov.Edges if isinstance(e.Curve,Part.Circle) and e.BoundBox.YMax<-33])
    cov=cov.fuse(cyl((0,-33.4,0),13,7.7,'y',-1)).cut(cyl((0,-23,0),28.5,8,'y',-1))
    o.append(('cover',cov,head_fin))
    ro=fuse(cyl((0,-24,0),8,6.6,'y',-1),*[cyl((17*math.cos(k*2.094),-24.2,17*math.sin(k*2.094)),6,6,'y',-1) for k in range(3)]); o.append(('rotor',ro,'pp_white'))
    for s in(-1,1):
        kn=cyl((s*18,-14,29),7.5,18); 
        for k in range(10): kn=kn.cut(cyl((s*18+8.0*math.cos(k*.628),-14+8.0*math.sin(k*.628),28),1.3,21))
        o.append(('nut %d'%s,kn.cut(cyl((s*18,-14,28),2.4 if '14' in pn else 3.25,22)),'pp_white'))
    mt=fuse(rbox(-21,21,0,34,-21,21,4,(0,1,0)),rbox(-21,21,34,43,-21,21,4,(0,1,0))); o.append(('motor',mt,'motor_black')); o.append(('motor plug',box(-8,8,36,44,21,25),'nylon_white'))
    for nm,s,f in o:
        if up<0: s=rot(s,(0,0,0),'y',180)
        if ax=='x': s=rot(s,(0,0,0),'z',90)
        s=mv(s,*( (cx,face,cz) if ax=='y' else (face,cx,cz)))
        A('%s %s'%(tag,nm),s,f,'Dosing pumps',tag,pn,'B',mass={'body':.18,'cover':.05,'rotor':.03,'motor':.36}.get(nm,.01),mate='pump')
def drybox(n,x0,x1,y0,y1,z0,z1,holes,ax,tag):
    b=rbox(x0,x1,y0,y1,z0,z1,3).cut(box(x0+2,x1-2,y0+2,y1-2,z0+2,z1-2))
    for c in holes: b=b.cut(box(c[0]-21.75,c[0]+21.75,y0-1,y0+3,c[1]-21.75,c[1]+21.75) if ax=='y' else box(x1-3,x1+1,c[0]-21.75,c[0]+21.75,c[1]-21.75,c[1]+21.75))
    A(n,b,'powder_white','Dosing pumps',tag,'PR02-DB sealed dry box, 2 mm 5052','B',mate='frame')
PZ=625
drybox('Nutrient pump dry box',215,735,72,142,565,685,[(x,PZ) for x in XT],'y','DB-01'); drybox('Adjustment pump dry box',785,855,30,530,565,685,[(y,PZ) for y in YB],'x','DB-02')
for i,(n,x) in enumerate(zip('ABC',XT)):
    kcm(n,x,PZ,72,'y',-1,'blue_clear','DP-'+n,'Kamoer KCM-B163, 24 V'); LABEL('Label pump %s'%n,'pump_%s'%n,(x+40,x+73,71.7,72,608,641))
    T('Suction %s'%n,[(x-18,58,585),(x-18,58,556.6),(x-18,170,556.6),(x,205,556.6),(x,241,556.6)],6.4,3.2,'bpt','Tubing','L-S'+n,14,mate='tube')
    A('HV-%s shutoff'%n,fuse(cyl((x,212,557),7.6,22,'y'),cyl((x,223,549),5,0.5),rbox(x-14,x+14,219,227,547,549.4,1)),'pp_black','Dosing pumps','HV-'+n,'inline 1/4-turn PP valve (part unresolved)',mate='tubefit')
ADJ=[('D','pHd','pH DOWN','ph_down'),('E','ec','EC TRIM','ec_trim'),('S','sp','SPARE','spare'),('U','phu','pH UP','ph_up')]
AF=dict(D='red_plastic',E='yellow_plastic',S='pp_grey',U='abs_blue')
for (k,_,lab,img),y in zip(ADJ,YB):
    kcm(k,y,PZ,855,'x',1,'blue_clear','DP-'+k,'Kamoer KCM-B146, 24 V')
    # bottle, cup, cap, dry break
    G='Adjustment cartridges'
    bt=cyl((XB,y,712),44,190); bt=bt.makeFillet(8,[e for e in bt.Edges if isinstance(e.Curve,Part.Circle)]).fuse(cyl((XB,y,895),24,30)); inn=cyl((XB,y,715),41.5,183)
    A('BT-%s bottle'%k,bt.cut(inn).cut(cyl((XB,y,890),20,40)),'hdpe_white',G,'BT-'+k,'PR02-BT 1 L HDPE, bottom dry-break (custom)',mass=.09,mate='tank')
    A('Reagent %s'%k,cyl((XB,y,715.2),41.3,130),'liquid_mix','Fluids','BT-'+k,mate='fluid')
    cp=cyl((XB,y,908),29,27)
    for j in range(24): cp=cp.cut(cyl((XB+29.8*math.cos(j*.2618),y+29.8*math.sin(j*.2618),907),1.4,26))
    A('BT-%s cap'%k,fuse(cp,fcyl((XB,y,935),12,8,'z',2)).cut(cyl((XB,y,900),24.2,25.5)),AF[k],G,'BT-'+k,'vented cap, PTFE membrane, keyed %s'%lab)
    A('BT-%s dust ring'%k,ring((XB,y,929),48.2,29.3,3),'rubber',G,'BT-'+k,'EPDM dust ring on cap',mate='tank')
    cu=ring((XB,y,706),50,47,60).fuse(cyl((XB,y,706),50,4)).cut(cyl((XB,y,700),13,15)); A('BT-%s containment cup'%k,cu,'pp_black',G,'CC-'+k,'PR02-CC molded PP cup','B',mate='frame')
    A('BT-%s dry break'%k,fuse(cyl((XB,y,690),8,22.1),hexa((XB,y,700),19,5),cyl((XB+7,y,694),4,14,'x')),'pp_black',G,'QD-'+k,'PP/EPDM dry-break coupling (part unresolved)',mate='tubefit')
    A('BT-%s label'%k,(cyl((XB,y,770),44.25,90).cut(cyl((XB,y,769),44,92))).common(box(XB,XB+60,y-60,y+60,700,900)),'label:bottle_'+img,'Labels','BT-'+k,mate='label')
    LABEL('Deck label %s'%k,'deck_'+img,(XB-79,XB-51,y-28,y+28,zt+3,zt+3.25))
    T('Suction %s'%k,[(864,y,694),(876,y,694),(876,y-14,694),(869,y-18,680),(869,y-18,664)],4.8,1.6,'bpt','Tubing','L-S'+k,9)
bayplate=box(760,905,0,W,703,706)
for y in YB: bayplate=bayplate.cut(cyl((XB,y,700),13,10))
A('Cartridge shelf',bayplate,'powder_white',F,'FR-06','PR02-FR-06','B',mate='frame')
# ============ MIXING TANK ============
G='Mixing tank'; m0=lib('A_SP0006_2P__050'); b=m0.BoundBox; m1=mv(m0,-b.Center.x,-b.Center.y,-b.ZMin); m1=rot(m1,(0,0,0),'z',180); MX,MY=582.4,280.5
min_=rbox(-148.9,148.9,-187,187,3.5,200,24); ms=mv(m1.cut(min_),MX,MY,ZM); A('TK-M mixing tank',ms,'pe_natural',G,'TK-M','A-SP0006-2P, 6 gal','A',mass=2.3,mate='tank')
A('Solution in mixing tank',mv(min_,MX,MY,ZM).common(box(300,800,0,600,ZM,ZM+172)),'liquid_mix','Fluids','TK-M',mate='fluid')
A('Tank outlet bulkhead',fuse(hexa((418,330,340),34,8,'x'),cyl((405,330,340),9.5,45,'x'),hexa((435,330,340),34,7,'x')).cut(cyl((400,330,340),6.35,60,'x')),'pp_black',G,'BH-01','1/2 in PP bulkhead',mate='tankfit')
A('LT-M level transmitter',fuse(hexa((420,235,325),24,10,'x'),cyl((382,235,325),12,38,'x'),cyl((374,235,325),5,8,'x'),cyl((430,235,325),7,8,'x')),'ss_brushed','Instruments','LT-M','0-50 mbar, 0-10 V hydrostatic transmitter (part unresolved)',mate='tankfit')
A('LSHH-M high-level switch',fuse(hexa((560,420,506),24,10),cyl((560,420,516),9,22),cyl((560,420,478),4,28),ring((560,420,480),11,4.2,16)),'pp_white','Instruments','LSHH-M','PP float switch, hard-wired (part unresolved)',mate='tankfit')
for x in(505,605):
    A('Tank strap %d'%x,box(x-8,x+8,86,89.8,303,506).fuse([box(x-8,x+8,471.4,475,303,506),box(x-8,x+8,86,475,506.2,508)]).cut(ms),'ss_sheet',G,'ST-01','304 strap 16 x 1.5 mm',mate='frame')
# ============ DELIVERY PUMP P-01 ============
G='Delivery pump'; px,pz=288,362; tg='P-01';pn='SHURflo 2088-474-144, 24 VDC'
pb=[('P-01 motor',fuse(fcyl((px,372,pz),42,138,'y',4),cyl((px,510,pz),16,6,'y')),'motor_silver',1.5),
 ('P-01 end bell',fuse(ring((px,372,pz),43.5,42,14,'y'),ring((px,496,pz),43.5,42,12,'y')),'motor_black',.1),
 ('P-01 head',fuse(rbox(px-52,px+52,318,372,pz-50,pz+50,12,(0,1,0)),rbox(px-44,px+44,306,318,pz-42,pz+42,14,(0,1,0))),'pp_black',.45),
 ('P-01 pressure switch',fuse(rbox(px-18,px+18,300,318,pz+22,pz+56,4),cyl((px,308,pz+56),6,6)),'pp_black',.05),
 ('P-01 base',rbox(px-54,px+54,345,455,309,316,3).fuse([box(px-30,px+30,360,440,316,pz-41)]),'steel_grey',.12),
 ('P-01 ports',fuse(cyl((px+52,330,340),10.4,20,'x'),cyl((px-72,330,340),10.4,20,'x')),'pp_black',.02)]
for n,s,f,m in pb: A(n,s,f,G,tg,pn,'B',mass=m,mate='pump')
for x in(px-46,px+46):
    for y in(355,445): A('P-01 foot %d %d'%(x,y),fuse(cyl((x,y,303),9,6),cyl((x,y,316),7,3),cyl((x,y,319),4.5,3)),'rubber',G,tg,'SBR isolation grommet',mate='frame')
for i in range(6): A('P-01 head screw %d'%i,cyl((px+38*math.cos(i*1.047+.5),302.5,pz+34*math.sin(i*1.047+.5)),3.5,4,'y'),'zinc',G,tg,mate='fastener')
T('Suction hose P-01',[(406,330,340),(359,330,340)],19,12.7,'silicone','Tubing','L-01',mate='hose',pn='1/2 in ID reinforced silicone')
for x in(364,396): A('Hose clamp %d'%x,fuse(ring((x,330,340),11,9.5,8,'x'),box(x,x+8,325,335,350,357)),'ss_brushed','Tubing','L-01','oetiker 21',mate='tubefit')
A('Discharge elbow',fuse(cyl((203,330,340),11,16,'x'),cyl((203,330,340),11,24)).fuse(Part.makeSphere(11,V(203,330,340))),'pp_white',G,'L-02','1/2 in push-fit elbow',mate='tubefit')
RX=203
T('Discharge riser 1',[(RX,330,355),(RX,330,396)],12.7,9.5,'lldpe_clear','Tubing','L-02')
def tee(n,c,ax,br,L=22,R=10.5): 
    s=[cyl([c[i]-(L if 'xyz'[i]==ax else 0) for i in range(3)],R,2*L,ax)]; d='xyz'.index(br[0]); sg=1 if br[1]=='+' else -1; s.append(cyl(c,R,L,br[0],sg)); A(n,fuse(s),'pp_white','Fittings',n,'1/2 in push-fit tee',mate='tubefit')
tee('T-01',(RX,330,410),'z','y-')
T('Discharge riser 2',[(RX,330,424),(RX,330,440)],12.7,9.5,'lldpe_clear','Tubing','L-02')
def ftm(n,c,ax,tag):
    d='xyz'.index(ax); p=lambda o:[c[i]+(o if i==d else 0) for i in range(3)]; side='y' if ax!='y' else 'x'
    A(n,fuse(cyl(p(-27.5),8.5,55,ax),hexa(p(-12),25,24,ax),cyl(c,8,16,side,-1)),'nylon_black','Instruments',tag,'Gems FT-110 173934-C, 2200 p/L','B',mate='tubefit')
ftm('FT-02 delivery flow meter',(RX,330,470),'z','FT-02')
T('Delivery main',[(RX,330,490),(RX,330,530),(RX,445,530),(790,445,530),(790,445,470)],12.7,9.5,'lldpe_clear','Tubing','L-03',r=32)
# ---- solenoid valve NS211 (69 L x 47 W x 103 H) ----
def valve(n,c,ax,tag,pn,flip=1):
    """c = port-axis centre"""
    o=[]
    b=fuse(rbox(-22,22,-23.4,23.4,-17,14,5),cyl((-34.4,0,0),13,68.8,'x'),hexa((-34.4,0,0),27,10,'x'),hexa((24.4,0,0),27,10,'x')).cut(cyl((-35,0,0),8.3,70,'x')); o.append(('body',b,'nylon_black'))
    bo=rbox(-22,22,-23.4,23.4,14,21,4,(0,0,1)); o.append(('bonnet',bo,'nylon_black'))
    o.append(('screws',comp([cyl((i*17,j*18,21),3.4,3) for i in(-1,1) for j in(-1,1)]),'ss_brushed'))
    o.append(('coil',fuse(rbox(-16,20,-15,15,28,66,3),cyl((0,0,21),9,8)),'abs_dark')); o.append(('nut',fuse(hexa((0,0,66),16,5),cyl((0,0,70),6.5,15.6)),'ss_brushed'))
    o.append(('plug',fuse(rbox(-44,-16,-9,9,32,60,3),cyl((-34,0,60),6.5,0.5+9)),'abs_dark')); o.append(('plug screw',cyl((-44.8,0,46),2.5,2,'x'),'zinc'))
    for nm,s,f in o:
        if flip<0: s=rot(s,(0,0,0),'z',180)
        if ax=='y': s=rot(s,(0,0,0),'z',90)
        A('%s %s'%(tag,nm),mv(s,*c),f,'Valves',tag,pn,'B',mass={'body':.12,'bonnet':.03,'coil':.22,'screws':.01,'nut':.03,'plug':.03,'plug screw':.002}[nm],mate='valve')
NS='AutomationDirect NS211YH16CPCG4'
valve('RV-01',(RX+5,250,410),'y','RV-01',NS); 
T('Recirc leg 1',[(RX,316,410),(RX+5,290,410)],12.7,9.5,'lldpe_clear','Tubing','L-04',mate='hose')
def pfit(n,c,ax,sg=1,L=16): A(n,fuse(hexa(c,20,6,ax) if sg>0 else hexa([c[i]-(6 if 'xyz'[i]==ax else 0) for i in range(3)],20,6,ax),cyl(c,9.8,L,ax,sg)),'pp_white','Fittings','PF','3/8 NPT x 1/2 in push-fit',mate='tubefit')
pfit('Fit RV in',(RX+5,284.5,410),'y'); pfit('Fit RV out',(RX+5,215.5,410),'y',-1)
T('Recirc leg 2',[(RX+5,206,410),(RX+5,165,410),(RX+5,165,535),(236,165,535)],12.7,9.5,'lldpe_clear','Tubing','L-04',r=27)
# injection manifold
inj=dict(A=XT[0]+18,B=XT[1]+18,C=XT[2]+18,D=255,S=400,E=560,U=600); mf=fcyl((232,165,535),12.5,478,'x').cut(cyl((220,165,535),6.4,480,'x')).cut([cyl((x,165,536),1.6,12.6) for x in inj.values()])
A('MX-01 injection manifold',mf,'pvc_grey','Fittings','MX-01','PR02-MX-01 machined PVC-U','B',mate='tubefit')
for k,x in inj.items(): A('CV-%s injection check valve'%k,fuse(cyl((x,165,545),6.5,9),hexa((x,165,547.4),12,4)),'pp_white' if k in 'ABC' else AF[k],'Fittings','CV-'+k,'duckbill injection check, EPDM (part unresolved)',mate='tubefit')
for x in(275,520,690): A('Manifold clip %d'%x,ring((x,165,535),15,12.5,8,'x').fuse(box(x,x+8,161,169,549.6,565)),'pp_black','Fittings','MX-01',mate='frame')
for n,x in zip('ABC',XT): T('Discharge %s'%n,[(x+18,58,585),(x+18,58,556.6),(x+18,150,556.6),(x+18,165,553)],6.4,3.2,'bpt','Tubing','L-D'+n,14)
T('Return to tank',[(704,165,535),(722,165,535)],12.7,9.5,'lldpe_clear','Tubing','L-05',mate='hose')
A('Return elbow',fuse(Part.makeSphere(11,V(722,165,535)),cyl((712,165,535),11,10,'x'),cyl((722,165,500),9.8,35),hexa((722,165,506.5),24,6)),'pp_white','Fittings','L-05','1/2 in bulkhead elbow',mate='tankfit')
A('MX-02 mixing eductor',fuse(cone((722,165,330),13,7,40),cyl((722,165,370),7,132)),'pp_black','Fittings','MX-02','3/8 in PP tank-mixing eductor (part unresolved)',mate='tankfit')
# adjustment discharges through channel behind dry box
for j,((k,*_),y) in enumerate(zip(ADJ,YB)):
    zz=582+j*13; ds=y+18
    T('Discharge %s'%k,[(869,ds,664),(869,ds,694),(780.6-j*5.2,ds,694),(780.6-j*5.2,160+(j-1.5)*7,694),(780.6-j*5.2,160+(j-1.5)*7,zz),(inj[k],160+(j-1.5)*7,zz),(inj[k],165,553)],4.8,1.6,'bpt','Tubing','L-D'+k,12)
# ============ FLOW CELL + PROBES ============
G='Instruments'
fc=rbox(208,398,46,104,310,372,4).cut(cyl((205,75,332),8,196,'x')); PX=[238,303,368]
for x in PX: fc=fc.cut(cyl((x,75,331),13.5,50))
A('FC-01 flow cell',fc,'acrylic',G,'FC-01','PR02-FC-01 machined acrylic','B'); A('Flow cell carriage',fuse(box(205,401,42,108,303,306),box(205,401,104,107,306,330)).cut(fc),'ss_sheet',G,'FC-01',mate='frame'); A('Flow cell feet',fuse(box(212,230,50,100,306,310),box(376,394,50,100,306,310)),'pp_black',G,'FC-01',mate='frame')
for x,tg_,pn_,c in zip(PX,('AT-01A pH probe','AT-01B pH probe','AT-02 EC probe'),('Seeed S-pH-01 RS485','Seeed S-pH-01 RS485','industrial RS485 EC probe, 3/4 NPT (part unresolved)'),('abs_blue','abs_blue','abs_dark')):
    A(tg_,fuse(cyl((x,75,338),8,36),cyl((x,75,356),13.2,18),hexa((x,75,374),32,12),fcyl((x,75,386),14.5,92,'z',3),cone((x,75,478),13,6,16),cyl((x,75,494),4.5,14)),c,G,tg_[:6].strip(),pn_,'C',mass=.3,mate='tubefit')
tee('T-02',(RX+5,165,455),'z','y-',L=16)
T('Flow cell feed',[(RX+5,149,455),(RX+4,116,455),(190,75,415),(190,75,352)],9.5,6.35,'lldpe_clear','Tubing','L-06',r=30)
for nm,xx,sg in(('in',208,-1),('out',398,1)): A('Flow cell '+nm,fuse(cyl((xx,75,332),8.5,18,'x',sg),Part.makeSphere(9.5,V(xx+sg*18,75,332)),cyl((xx+sg*18,75,332),9.5,28),hexa((xx-(7 if sg<0 else 0),75,332),18,7,'x')),'pp_white','Fittings','PF','3/8 in push-fit elbow',mate='tubefit')
T('Flow cell return',[(416,75,352),(416,75,470),(428,112,519),(456,130,519)],9.5,6.35,'lldpe_clear','Tubing','L-06',r=30); A('Return grommet',fuse(cyl((470,130,498),8,21),hexa((470,130,506.5),20,5),Part.makeSphere(9.5,V(470,130,519)),cyl((470,130,519),9.5,20,'x',-1)),'pp_white','Fittings','PF','3/8 in bulkhead elbow',mate='tankfit')
# ============ WATER INLET ============
G='Water inlet'
A('BH-02 inlet hose connector',fuse(cyl((250,W+2,470),16.5,22,'y').cut(cyl((250,W+8,470),13,20,'y')),hexa((250,W+2,470),38,6,'y'),cyl((250,W-29,470),10.5,31,'y'),hexa((250,W-8,470),32,8,'y')),'brass',G,'BH-02','3/4 in GHT x 1/2 NPT, lead-free brass',mate='tubefit')
A('BF-01 backflow preventer',fuse(Part.makeSphere(13.5,V(250,512,470)),cyl((250,512,470),13.5,20,'y'),cyl((250,512,470),13,20,'x'),cyl((250,512,443),9,27)),'pp_black',G,'BF-01','dual check with vent, ASSE 1024 class (part unresolved)',mate='tubefit')
A('ST-01 strainer',fuse(cyl((270,512,470),14,32,'x'),fcyl((286,512,418),14,48,'z',4)),'pp_white',G,'ST-01','50 mesh T-strainer',mate='tubefit')
valve('IV-01',(340,512,470),'x','IV-01','AutomationDirect NS201YH16CPCG4'); A('Nipple IV',cyl((302,512,470),7.5,6,'x'),'pp_black',G,mate='tubefit')
ftm('FT-01 inlet flow meter',(403,512,470),'x','FT-01')
A('Fit FT-01',fuse(hexa((430,512,470),20,6,'x'),cyl((430,512,470),9.8,16,'x')),'pp_white','Fittings','PF',mate='tubefit')
def canister(n,z,tag,pn):
    c=cyl((470,507,z),25.4,254,'x'); c=c.makeFillet(14,[e for e in c.Edges if isinstance(e.Curve,Part.Circle)]); A(n,fuse(c,cyl((456,507,z),8,14,'x'),cyl((724,507,z),8,14,'x')),'pp_white',G,tag,pn,'A',mass=.45,mate='tubefit')
    for x in(520,660): A('%s clip %d'%(tag,x),ring((x,507,z),28,25.5,12,'x').fuse(box(x,x+12,534.8,560,z-8,z+8)),'pp_black',G,tag,mate='frame')
canister('WF-01 sediment and carbon filter',400,'WF-01','inline 2 x 10 in, sediment/carbon'); canister('WF-02 polishing filter',340,'WF-02','inline 2 x 10 in (LiquaGen body)')
T('Inlet line 1',[(444,512,470),(743,512,470),(751,511,462),(751,508,408),(743,507,400),(733,507,400)],9.5,6.35,'lldpe_blue','Tubing','L-07',mate='hose',r=19)
T('Inlet line 2',[(460,507,400),(436,507,400),(436,507,340),(460,507,340)],9.5,6.35,'lldpe_blue','Tubing','L-07',r=24,mate='hose')
T('Fill line',[(733,507,340),(745,507,340),(748,500,350),(748,485,365),(748,485,540),(706,462,540),(706,462,512)],9.5,6.35,'lldpe_blue','Tubing','L-08',r=20,mate='hose'); A('Fill air-gap funnel',cone((706,455,500),7,15,16).cut(cone((706,455,500),5,13.5,16.5)),'pp_white',G,'AG-01','25 mm air gap funnel, ASME A112.1.2 principle',mate='tankfit')
# ============ OUTLET VALVE BANK ============
G='Outlet manifolds'
for nm,z,ys in(('lower',330,(70,175,280,385,490)),('upper',450,(70,175,280,385))):
    m=fuse(fcyl((790,35,z),13,490,'y'),*[cyl((790,y,z),9,18,'x') for y in ys]); A('MF-01 manifold %s'%nm,m,'pvc_grey',G,'MF-01','PR02-MF-01 PVC-U sch 80','B',mass=.35,mate='tubefit')
A('Manifold inlet fitting',fuse(cyl((790,445,461),9.8,16),hexa((790,445,461.5),20,7)),'pp_white','Fittings','PF',mate='tubefit'); A('Manifold jumper',cyl((790,227,342),9,96),'pvc_grey',G,'MF-01',mate='tubefit')
PTb=fuse(hexa((790,490,463),24,8),cyl((790,490,471),12,40),cyl((790,490,511),5,8),cyl((790,490,460),6,4)); A('PT-01 pressure transmitter',PTb,'ss_brushed','Instruments','PT-01','0-10 bar, 0-10 V (part unresolved)',mate='tubefit')
for y in(150,350,515) :
    for z in(330,450): A('Manifold bracket %d %d'%(y,z),fuse(ring((790,y,z),16,13.1,10,'y'),box(760,775.5,y,y+10,z-10,z+10)),'pp_black',G,'MF-01',mate='frame')
ZN=[('ZV-0%d'%(i+1)) for i in range(4)]+['DV-01']+[('ZV-0%d'%(i+5)) for i in range(4)]
for (z,y),tg_ in zip(ZP,ZN):
    valve(tg_,(842,y,z),'x',tg_,NS,flip=-1)
    A('%s outlet'%tg_,fuse(cyl((875,y,z),8,60,'x'),hexa((876,y,z),20,8,'x'),hexa((921,y,z),27,9,'x'),hexa((933,y,z),27,6,'x'),fcyl((939,y,z),11,17,'x',1.5)).cut(cyl((915,y,z),6.35,60,'x')),'pp_white','Fittings',tg_.replace('ZV','OUT'),'1/2 in push-fit bulkhead with check',mate='tubefit')
    A('%s collet'%tg_,ring((956,y,z),9.5,6.4,3.5,'x'),'abs_blue' if tg_!='DV-01' else 'red_plastic','Fittings',mate='tubefit')
    LABEL('%s label'%tg_,'zone_'+tg_[-1] if tg_!='DV-01' else 'zone_drain',(933,933.25,y-34,y+34,z+20,z+44))
for z,y in ZP[7:]: A('Cap %d'%y,fuse(cyl((950,y,z),6.3,10,'x'),fcyl((959.6,y,z),9,9,'x',2)),'pp_black','Fittings','OUT-SP','spare outlet plug',mate='tubefit')
# ============ AC ADAPTER (optional, external to the machine enclosure) ============
G='AC adapter'
A('Adapter tray',box(20,166,175,410,184,186),'powder_white',G,'PS-01','PR02-PS bracket 2 mm 5052','B',mate='frame')
A('PS-01 AC adapter',rbox(60,145,185,395,186.2,232,5),'abs_dark',G,'PS-01','Mean Well GST220A24, 24 VDC 221 W (optional)','B',mass=1.1,mate='frame'); LABEL('Adapter label','adapter',(75,130,220,350,232,232.25))
for y in(230,350): A('Adapter strap %d'%y,box(57,148,y,y+18,186,234).cut(box(59.8,145.2,y-1,y+19,185,232.2)),'pp_black',G,'PS-01',mate='frame')
T('PS-01 DC lead',[(102,185,209),(102,160,209),(102,150,250),(97,185,262),(97,185,299)],7.5,0,'cable_black',G,'PS-01',r=16,mate='cable')
# ============ CONTROL ENCLOSURE ============
G='Enclosure'; dz=139.0;dy=70.2; MVE=(0,dy,dz); EN='Schneider NSYCRN64150'
eb=rbox(10,150,80,480,ZE,ZE+600,6).cut(box(0,148.5,81.5,478.5,ZE+1.5,ZE+598.5)); lip=box(10,22,80,480,ZE,ZE+600).cut(box(9,23,92,468,ZE+12,ZE+588)).cut(box(9,20,80,480,ZE,ZE+1.5)); eb=eb.cut(box(5,21.5,70,490,ZE-5,ZE+605)).fuse(box(21.5,23,81,479,ZE+1,ZE+599).cut(box(20,24,95,465,ZE+15,ZE+585)))
eb=eb.cut(box(45,146,160,410,ZE-2,ZE+3)).cut(rbox(145,152,385,465,835,875,6,(1,0,0))); A('Enclosure body',eb,'powder_grey',G,'EN-01',EN,'B',mass=6.8,mate='frame'); RHO['powder_grey']=2700
dr=lib('nsycrn64150_02__193',MVE)
HC=(280,775); hx0=HC[0]-124;hx1=HC[0]+124;hz0=HC[1]-90;hz1=HC[1]+90   # HMI cut-out
dr=dr.cut(box(-5,30,hx0,hx1,hz0,hz1)); 
EY,EZ=372,600; PLT=[(150,600,'led_green','PWR'),(205,600,'led_amber','WARN'),(260,600,'led_red','ALARM')]
for y,z,*_ in PLT: dr=dr.cut(cyl((-5,y,z),11.2,40,'x'))
dr=dr.cut(cyl((-5,280,530),10.3,40,'x')).cut(cyl((-5,EY,EZ),42,40,'x')).cut(cyl((-5,190,530),11.2,40,'x'))
A('Enclosure door',dr,'powder_grey',G,'EN-01',EN,'A',mass=4.2,mate='frame')
for n in('03__194','05__196'): A('Door lock %s'%n[:2],lib('nsycrn64150_'+n,MVE),'pp_black',G,'EN-01',EN,'A',mate='frame')
gp=lib('nsycrn64150_07__198',MVE)
for y_ in(185,230,275,320,365): gp=gp.cut(cyl((97,y_,310),10.5,20))
A('Gland plate',gp,'steel_grey',G,'EN-01',EN,'A',mate='frame'); A('Back panel',lib('Panel_for_Enclosure__231',MVE),'zinc',G,'EN-02','PR02-EN-02 2.5 mm galvanized','A',mass=3.9,mate='frame')
for y in(110,450):
    for z in(360,880): A('Enclosure standoff %d %d'%(y,z),fuse(cyl((150,y,z),9,17,'x'),hexa((143.5,y,z),13,6.5,'x')),'ss_brushed',G,'EN-01','M8 standoff',mate='fastener')
A('Cable transit',fuse(rbox(145,172,385.4,464.6,835.4,874.6,5,(1,0,0)),rbox(170.05,174,379,471,829,881,6,(1,0,0)),rbox(144.4,148.45,379,471,829,881,6,(1,0,0))).cut(box(140,180,391,459,843,867)).fuse(comp([box(146,172,391.5+i*22.5,413.5+i*22.5,843,867) for i in range(3)])),'nylon_black',G,'CT-01','split cable transit frame (part unresolved)',mate='tubefit')
# HMI
zc=HC[1];yc=HC[0]
bz=rbox(-6.5,.3,yc-129.7,yc+129.7,zc-95.5,zc+95.5,3).cut(box(-7,-5.7,yc-108.5,yc+108.5,zc-67.8,zc+67.8)); A('HMI bezel',bz,'abs_dark',G,'HMI-1','Seeed reTerminal DM','B',mass=.5,mate='frame')
A('HMI screen',box(-5.9,-5.65,yc-108.4,yc+108.4,zc-67.7,zc+67.7),'screen:hmi_alarm',G,'HMI-1',mate='label'); A('HMI housing',rbox(.3,35.7,yc-122,yc+122,zc-88,zc+88,4),'al_clear',G,'HMI-1','Seeed reTerminal DM','B',mass=1.3,mate='frame')
A('HMI connectors',fuse([box(35.7,42,yc-90+i*30,yc-72+i*30,zc-80,zc-70) for i in range(6)]),'green_plastic',G,'HMI-1',mate='label')
# E-stop
gy=EY-119.6-0; gz=EZ-662.5
A('ES-01 guard',lib('Control_Panel_E_Stop_Recessed_Guard__092',(0,gy,gz)),'yellow_plastic',G,'ES-01','recessed guard, kept from PR-01','A',mate='frame')
A('ES-01 mushroom',fuse(fcyl((-8,EY,EZ),20,12,'x',3),cone((4,EY,EZ),14,11,10,'x')),'red_plastic',G,'ES-01','Siemens 3SU1000-1HB20-0AA0','B',mate='frame'); A('ES-01 contact block',fuse(cyl((14,EY,EZ),11,26,'x'),box(40,62,EY-15,EY+15,EZ-20,EZ+20)),'abs_dark',G,'ES-01','2 x 3SU1400 NC',mate='frame')
for y,z,f,l in PLT: A('Lamp %s'%l,fuse(fcyl((-1,y,z),14.5,5,'x',1),),'ss_brushed',G,'PL-'+l,'22 mm LED pilot',mate='frame'); A('Lens %s'%l,fcyl((-1,y,z),11,6,'x',2.5,-1),f,G,'PL-'+l,mate='frame'); A('Lamp body %s'%l,cyl((4,y,z),10.8,42,'x'),'abs_dark',G,'PL-'+l,mate='frame'); LABEL('Lamp label %s'%l,'lamp_'+l,(-.05,.25,y-22,y+22,z-34,z-20))
A('Reset button',fuse(fcyl((-4,190,530),14.5,8,'x',1.5),fcyl((-8,190,530),10.5,5,'x',1),cyl((4,190,530),10.8,42,'x')),'abs_blue',G,'PB-01','Siemens 3SU1 illuminated reset, blue',mate='frame'); LABEL('Reset label','reset',(-.05,.25,168,212,496,510))
LABEL('Nameplate','nameplate',(-.05,.25,250,440,400,470)); LABEL('Hazard label','hazard',(-.05,.25,120,210,400,470)); LABEL('E-stop label','estop',(-.05,.25,327,417,533,545))
A('BZ-01 sounder',fcyl((-4,280,530),17,7,'x',1.5).fuse(cyl((3,280,530),10,20,'x')).cut(comp([cyl((-6,280+9*math.cos(i*1.047),530+9*math.sin(i*1.047)),1.6,5,'x') for i in range(6)])),'abs_dark',G,'BZ-01','IP65 panel sounder',mate='frame')
# ---- inside ----
G='Control panel'
for n,z in(('105',0),('106',0),('107',0)): A('DIN rail %s'%n,lib('Din_rail_12_x1_38___'+n,MVE),'zinc',G,'','35 x 7.5 DIN rail','A',mate='frame')
RZ=[652.6+dz,476.5+dz,312.7+dz]; XR=126.2
def din(n,y,w,z,h,d,fin,tag,pn,g='B',mass=.2,extra=None):
    """DIN device: front steps back to look like a real module"""
    x1=XR;x0=x1-d; s=rbox(x0+12,x1,y+.3,y+w-.3,z-h/2,z+h/2,1.5).fuse(rbox(x0,x0+14,y+.3,y+w-.3,z-h/4,z+h/4,1.2)); A(n,s,fin,G,tag,pn,g,mass=mass,mate='frame')
    k=max(2,int((w-4)/6.2))
    for sg in(-1,1): A(n+' terminals %d'%sg,comp([cyl((x0+11.2,y+w/2+(i-(k-1)/2)*6.2,z+sg*(h/2-6)),2.1,2,'x') for i in range(k)]),'zinc',G,tag,mate='label',mass=.005)
    LABEL(n+' face','face_'+extra,(x0-.2,x0+.05,y+2,y+w-2,z-h/4+1.5,z+h/4-1.5),G) if extra else None
# rail 1: power
A('CB-1 breaker',lib('Circuit_Breaker_FAZ_C10_1_NA_SP__086',MVE),'abs_light',G,'CB-1','Eaton FAZ-C10-1-NA-SP (kept)','A',mass=.12,mate='frame'); A('CB-1 lever',lib('Circuit_Breaker_Switch_for_FAZ_C10_1_NA___087',MVE),'abs_dark',G,'CB-1',g='A',mate='frame'); A('F-1 fuse block',lib('DIN_Rail_Mount_Fuse_Block__108',(0,dy-.6,dz)),'abs_light',G,'F-1','class CC fuse block (kept), 10 A','A',mass=.09,mate='frame')
for n,f in(('skt','abs_dark'),('24d_Temp_1','abs_light'),('24d_Temp_2','blue_clear')): 
    fn=[x for x in os.listdir(HERE+'/pr01_parts') if x.startswith('781_1c_'+n)][0][:-5]; A('K-1 relay '+n,lib(fn,MVE),f,G,'K-1','AutomationDirect 781-1C-24D (kept)','A',mass=.03,mate='frame')
din('SR-1 safety relay',276,22.5,RZ[0],99,114*.55,'abs_light','SR-1','24 VDC safety relay, 2 NO (part unresolved)',extra='sr') ; din('U-1 surge and reverse protection',255,18,RZ[0],90,58,'abs_dark','U-1','24 VDC surge and reverse-polarity module (part unresolved)',extra='spd'); din('WD-1 watchdog relay',233,18,RZ[0],90,60,'abs_light','WD-1','retriggerable off-delay relay (part unresolved)',extra='wd'); din('SW-1 Ethernet switch',190,40,RZ[0],100,62,'al_clear','SW-1','5-port DIN Ethernet switch (part unresolved)',extra='sw'); din('PF-1 power-fail buffer',125,60,RZ[0],100,62,'al_clear','PF-1','24 VDC buffer module (part unresolved)',extra='buf')
# rail 2: controller
din('PLC-1 Arduino Opta',326,70,RZ[1],90,60,'abs_light','PLC-1','Arduino Opta RS485 AFX00001',extra='opta',mass=.25)
for i,(q,l) in enumerate((('AFX00006 Ext D1608S','d1608'),('AFX00006 Ext D1608S','d1608'),('AFX00007 Ext A0602','a0602'))): din('PLC-1.%d expansion'%(i+1),256-70*i,70,RZ[1],90,60,'abs_light','PLC-1.%d'%(i+1),'Arduino '+q,extra=l,mass=.2)
# rail 3: terminals, from PR-01 library
import glob
y=112; TBs=[]
def term(pat,k,w,fin,pn):
    global y
    for i in range(k):
        f=sorted(glob.glob(HERE+'/pr01_parts/'+pat))[0]; s=Part.Shape(); s.importBrep(f); b=s.BoundBox; s=mv(s,0,y-b.YMin,RZ[2]-b.Center.z); A('TB %s %d'%(pn.split()[1],i+1),s,fin,G,'TB','%s'%pn,'A',mass=.012,mate='frame'); TBs.append((y+w/2,fin)); y+=w
term('WAGO_870*',2,5.5,'green_plastic','WAGO 870-537'); term('WAGO_2002*',16,6.3,'abs_light','WAGO 2002-3208'); term('Weid*',6,5.2,'abs_blue','Weidmuller AAP12'); term('WAGO_281*',14,6.7,'abs_light','WAGO 281-532')
# wire duct
DU=[(680,722),(514,558),(345,385)]
for i,(z0,z1) in enumerate(DU):
    d=box(74,133.6,108,453,z0,z1).cut(box(76,131.6,107,454,z0+2,z1-2))
    for k in range(27): d=d.cut(box(80,126,113+k*12.6,119+k*12.6,z0-1,z1+1))
    A('Wire duct %d'%(i+1),d,'pvc_white',G,'WD','60 x 40 slotted duct','B',mate='frame'); A('Duct cover %d'%(i+1),rbox(71.5,74,107,454,z0-1,z1+1,1),'pvc_white',G,'WD',mate='frame')
import random; random.seed(3)
def wire(y0,z0,y1,z1,x0,fin): 
    pts=[(x0,y0,z0),(x0-9,y0,z0+(6 if z1>z0 else -6)),(x0-6,(y0+y1)/2,(z0+z1)/2),(92,y1,z1)]
    A('Wire',tube(pts,1.9,0,7)[0],fin,'Panel wiring','W','18 AWG MTW',mate='wire')
cols=['wire_blue','wire_whblue','wire_blue','wire_red']
for m,(z,h,dep) in enumerate(((RZ[1],90,60),)):
    for q in range(4):
        for i in range(10):
            yy=116+70*q+35+(i-4.5)*6.2
            for sg,dd in((1,DU[0][0]+3),(-1,DU[1][1]-3)): wire(yy,z+sg*(h/2-6),yy+random.uniform(-3,3),dd,XR-dep+12,cols[(i+q)%2] if not(i==0) else 'wire_red')
for i,(yy,f) in enumerate(TBs):
    c='wire_green' if f=='green_plastic' else cols[i%2]; wire(yy,RZ[2]+38,yy,DU[1][0]+3,84,c); wire(yy,RZ[2]-38,yy,DU[2][1]-3,84,c)
for yy in(130,142,154,166,178,196,206,216,238,246,261,268,284,292,368,398): wire(yy,RZ[0]-42,yy,DU[0][1]-3,XR-48,cols[int(yy)%3] )
# gland plate glands and connectors
for i,(y_,r) in enumerate(((185,11),(230,11),(275,9),(320,9),(365,9))): A('Gland %d'%(i+1),fuse(hexa((97,y_,ZE-9.2),2*r,6),cone((97,y_,ZE-24),r*.62,r*.95,15),cyl((97,y_,ZE-9),r*.7,16)),'nylon_black' if i else 'abs_dark','Enclosure','GL-%d'%(i+1),['24 VDC inlet, 2-pole sealed connector','Zone RS-485 bus gland M20','Ethernet IP67','E-stop loop spare','Vent, ePTFE membrane'][i],mate='tubefit')
# ============ BEACON ============
A('Beacon base',fcyl((225,500,933),24,16,'z',2),'abs_dark','Instruments','BC-01','24 VDC LED beacon',mate='frame'); A('Beacon lens',fcyl((225,500,949),21,30,'z',6),'led_amber','Instruments','BC-01',mate='frame')
# ============ CABLES ============
def C(n,pts,od=6,r=18): T(n,pts,od,0,'cable_black','Cables',n,r=r,mate='cable')
TY=535-8
def LOOM(n,pts,od,r): T(n,pts,od,0,'loom','Cables',n.split()[0],r=r,mate='loom',pn='split loom')
LOOM('W01 rear trunk',[(173,447,855),(186,447,855),(186,515,840),(186,515,640),(740,519,640),(772,519,640),(772,519,554),(858,519,554)],13,26)
LOOM('W02 nutrient pumps',[(173,402,855),(190.5,402,850),(190.5,402,735),(190.5,107,700),(190.5,107,640),(214.9,107,640)],8.5,17)
LOOM('W03 sensor trunk',[(173,425,855),(180,425,850),(179.5,425,790),(179.5,145,765),(179.5,145,620)],9.5,20)
C('W03B adjustment pumps',[(775,516,640),(784.9,516,640)],8)
A('JB-01 valve junction box',rbox(858,904,507,533,543,570,3),'abs_light','Cables','JB-01','IP67 junction box (part unresolved)',mate='jb'); A('JB-02 sensor junction box',rbox(172,197,112,224,572,620,3),'abs_light','Cables','JB-02','IP67 junction box (part unresolved)',mate='jb')
C('W04 P-01',[(186,512,650),(183,503,600),(183,503,400),(200,522,362),(262,522,362),(276,512,362)],6.5,13)
C('W05 inlet valve',[(215,519,640),(230,519,628),(306,512,600),(306,512,540)],5)
C('W06 FT-01',[(340,519,640),(352,512,628),(378,480,560),(403,484,490),(403,497,472)],4.5,14)
for i,(x,n) in enumerate(zip(PX,('W07 pH A','W08 pH B','W09 EC'))): C(n,[(x,75,506),(x,75,524),(x,122+9*i,548),(184,122+9*i,548),(184,122+9*i,573)],4.5,11)
for i,(x,n) in enumerate(zip(XT,'ABC')): C('W1%d LT-%s'%(i,n),[(x,364,557),(x,382,557),(x-12,402+8*i,592),(200,402+8*i,592),(187.5,402+8*i,634+7*i),(187.5,212-12*i,634+7*i),(187.5,212-12*i,619)],4.5,10)
C('W13 LT-M',[(376,235,325),(360,235,325),(360,235,470),(330,194,512),(184,194,520),(184,194,573)],4.5,14)
C('W14 LSHH',[(560,420,536),(560,420,560),(560,478,610),(560,514,636)],4.5,14)
C('W15 FT-02',[(RX,316,470),(RX,303,470),(184,290,500),(184,214,545),(184,214,573)],4.5,11); C('W16 RV-01',[(RX+5,216,479),(RX+5,216,512),(184,204,545),(184,204,573)],5,11)
for i,((z,y_),tg_) in enumerate(zip(ZP,ZN)):
    ln={0:899.5,1:894.6,2:889.7,3:884.8,4:879.9,5:875,6:870.1,7:865.2,8:861}[i]
    C('W2%d %s'%(i,tg_),[(876,y_,z+68),(876,y_,z+80),(ln,y_+(30 if i<5 else 10),z+90),(ln,y_+(30 if i<5 else 10),556),(ln,508,556)] if i!=4 else [(876,490,398),(876,490,410),(879.9,519,425),(879.9,519,544)],4.0,9)
C('W30 leak sensor',[(560,300,208),(560,300,240),(560,518,280),(202,518,281),(184,518,300),(184,518,560),(186,515,640)],4.5,16)
C('W31 PT-01',[(790,490,518),(790,490,532),(782,502,545),(776,516,554)],4.5,10)
# cable ties / clips
for x in(320,480,620): A('Trunk clip %d'%x,ring((x,519,640),9.5,7.1,8,'x').fuse(box(x,x+8,528,535,636,644)) ,'nylon_white','Cables','','screw-mount cable clip',mate='fastener')
# ============ FASTENERS ============
def bhs(n,c,ax,sg): A(n,fuse(fcyl(c,4.75,2.7,ax,1.2,sg),cyl(c,2.5,9,ax,-sg)).cut(hexa([c[i]+(sg*1.2 if 'xyz'[i]==ax else 0) for i in range(3)] if sg>0 else [c[i]-(2.8 if 'xyz'[i]==ax else 0) for i in range(3)],3,1.6 if sg>0 else 1.6,ax)),'ss_brushed','Fasteners','','M5x10 A2 button head','B',mate='fastener')
for i in range(7):
    x=195+i*118.3
    for z in(287,690.5,917): bhs('Rear screw %d %d'%(i,z),(x,W+2,z),'y',1)
for z in(205,525):
    for y_ in(12.5,W-12.5): bhs('Outlet screw %d %d'%(z,y_),(933,y_,z),'x',1)
for x in(300,430,560,690,800):
    for y_ in(12.5,W-12.5): bhs('Deck screw %d %d'%(x,y_),(x,y_,zt+3),'z',1)
for z in(215,560,905):
    for y_ in(12.5,W-12.5): bhs('Plate screw %d %d'%(z,y_),(167,y_,z),'x',-1)
for x in(222,382,568,728):
    for z in(572,678): bhs('Dry box screw %d %d'%(x,z),(x,72,z),'y',-1)
for x in(222,755-10):
    for y_ in(12.5,W-12.5): bhs('Cradle screw %d %d'%(x,y_),(x,y_,706),'z',1)
LABEL('Brand label','brand',(400,700,-10.25,-10,905,925)); LABEL('Rear nameplate','rear_plate',(700,850,W+2,W+2.25,800,890)); LABEL('Inlet label','inlet',(215,285,W+2,W+2.25,500,520)); LABEL('Zone header','zone_header',(933,933.25,60,500,508,532))
