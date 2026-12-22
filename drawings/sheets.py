"""PR-02 drawing set: general arrangement, custom parts, P&ID, schematics, panel layout -> PR-02_drawings.pdf (ANSI B, 17 x 11 in)."""
import json,math,os,csv
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
HERE=os.path.dirname(os.path.abspath(__file__)); CAD=HERE+'/../cad/'
W,Hh=17*72,11*72; C=canvas.Canvas(HERE+'/PR-02_drawings.pdf',pagesize=(W,Hh)); C.setTitle('PR-02 Nutrient Dosing Machine drawing set'); C.setAuthor('PR-02 project')
SH=[]; INK=(.08,.09,.11); BLUE=(.05,.25,.6); RED=(.75,.08,.08); GRN=(.02,.42,.18); GY=(.45,.47,.5)
def col(c): C.setStrokeColorRGB(*c); C.setFillColorRGB(*c)
def T(x,y,s,z=8,c=INK,a='l',b=0,rot=0):
    C.saveState(); C.setFillColorRGB(*c); C.setFont('Helvetica-Bold' if b else 'Helvetica',z); C.translate(x,y); C.rotate(rot)
    {'l':C.drawString,'c':C.drawCentredString,'r':C.drawRightString}[a](0,0,str(s)); C.restoreState()
def Ln(p,w=.8,c=INK,d=None):
    C.saveState(); C.setStrokeColorRGB(*c); C.setLineWidth(w); C.setLineJoin(1)
    if d: C.setDash(*d)
    q=C.beginPath(); q.moveTo(*p[0]); [q.lineTo(*x) for x in p[1:]]; C.drawPath(q); C.restoreState()
def Bx(x,y,w,h,lw=.8,c=INK,f=None,r=0):
    C.saveState(); C.setStrokeColorRGB(*c); C.setLineWidth(lw)
    if f: C.setFillColorRGB(*f)
    (C.roundRect(x,y,w,h,r,fill=1 if f else 0) if r else C.rect(x,y,w,h,fill=1 if f else 0)); C.restoreState()
def Ci(x,y,r,lw=.8,c=INK,f=None):
    C.saveState(); C.setStrokeColorRGB(*c); C.setLineWidth(lw)
    if f: C.setFillColorRGB(*f)
    C.circle(x,y,r,fill=1 if f else 0); C.restoreState()
def wrap(s,n):
    o=[];l=''
    for w in s.split():
        if len(l)+len(w)+1>n: o.append(l); l=w
        else: l=(l+' '+w).strip()
    return o+[l]
def sheet(no,title,scale='-',mat=''):
    if SH: C.showPage()
    SH.append((no,title)); Bx(18,18,W-36,Hh-36,1.4); y=18; x=W-18-430
    Bx(x,y,430,62,1.2,f=(1,1,1)); Ln([(x+250,y),(x+250,y+62)]); Ln([(x,y+22),(x+430,y+22)]); Ln([(x+345,y),(x+345,y+22)])
    T(x+8,y+46,'PR-02 NUTRIENT DOSING MACHINE',10,b=1); T(x+8,y+31,title,9); T(x+8,y+7,'Third-angle. Dimensions in mm. Untoleranced: ISO 2768-mK.',7); T(x+258,y+44,'SHEET',6,GY); T(x+258,y+28,no,14,b=1); T(x+340,y+44,'MATERIAL',6,GY)
    for i,l in enumerate(wrap(mat,26)[:2]): T(x+340,y+34-i*8,l,6)
    T(x+258,y+7,'Scale '+scale,7); T(x+350,y+7,'Rev A  2026-12-22',7); T(24,24,'DESIGN RELEASE FOR REVIEW. Not certified. Not yet built or tested.',7,RED)
def dim(x0,y0,x1,y1,off,txt,z=7.5):
    dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy) or 1; nx,ny=-dy/L,dx/L; a=(x0+nx*off,y0+ny*off); b=(x1+nx*off,y1+ny*off); s=1 if off>0 else -1
    Ln([(x0+nx*3*s,y0+ny*3*s),(a[0]+nx*4*s,a[1]+ny*4*s)],.35,BLUE); Ln([(x1+nx*3*s,y1+ny*3*s),(b[0]+nx*4*s,b[1]+ny*4*s)],.35,BLUE); Ln([a,b],.45,BLUE)
    for p,q in((a,1),(b,-1)): ux,uy=dx/L*q,dy/L*q; Ln([(p[0]+ux*6+nx*1.6,p[1]+uy*6+ny*1.6),p,(p[0]+ux*6-nx*1.6,p[1]+uy*6-ny*1.6)],.5,BLUE)
    ang=math.degrees(math.atan2(dy,dx)); ang=ang if -90<ang<=90 else ang-180; T((a[0]+b[0])/2+(-4*math.sin(math.radians(ang)) if 0 else 0)-3*math.sin(math.radians(ang)),(a[1]+b[1])/2+3*math.cos(math.radians(ang)),txt,z,BLUE,'c',rot=ang)
def f1(x): return ('%.1f'%x).rstrip('0').rstrip('.')
# ------------------------------------------------ G sheets
PT=json.load(open(CAD+'parts.json'))['parts']; CK=json.load(open(CAD+'checks.json'))
def light(p):
    from PIL import Image,ImageEnhance
    a=Image.open(p).convert('RGBA'); rgb=ImageEnhance.Brightness(a.convert('RGB')).enhance(1.32); bg=Image.new('RGB',a.size,(255,255,255)); bg.paste(rgb,mask=a.getchannel('A')); return bg
def ga():
    sheet('G-001','General arrangement','1:8 approx.','See part sheets and BOM')
    V=[('ga_front','FRONT (service side)',70,360),('ga_right','VALVE END',470,360),('ga_left','PANEL END',780,360),('ga_top','TOP',70,60)]
    for n,t,x,y in V:
        m=json.load(open(HERE+'/ga/%s.json'%n)); s=.36; w,h=m['w']*s,m['h']*s; C.drawImage(ImageReader(light(HERE+'/ga/%s.png'%n)),x,y,w,h); T(x+w/2,y-26 if n!='ga_top' else y+h+8,t,9,b=1,a='c')
        u0,u1,v0,v1=[k*s for k in m['bb']]; dim(x+u0,y+v0,x+u1,y+v0,-9,f1((u1-u0)/s)); dim(x+u0,y+v0,x+u0,y+v1,12,f1((v1-v0)/s))
    x=560; y=300; T(x,y,'Measured from CAD',10,b=1)
    R=[('Overall size','%.0f x %.0f x %.0f mm (width includes the tray handle)'%tuple(CK['size_mm'])),('Narrowest door','28 in door, 711 mm nominal; machine 609 mm'),('Dry mass','%.1f kg calculated (target 60 kg: NOT MET)'%CK['dry_kg']),('Full mass','%.1f kg calculated, tanks full'%CK['full_kg']),('Static tip angle, full','%.1f deg minimum (requirement 15 deg)'%min(CK['tip_full'].values())),('Centre of gravity, full','X %d  Y %d  Z %d mm'%tuple(CK['cg_full'])),('Drip tray','%.1f L (needs %.1f L)'%(CK['tray_L'],CK['tray_need_L'])),('Casters','4 x Tente KP41BD125, 125 mm, total lock, 100 kg each')]
    for i,(a,b) in enumerate(R): T(x,y-18-i*15,a,8.5,GY); T(x+130,y-18-i*15,b,8.5)
    T(x,y-150,'Datum: X = 0 at the panel end, Y = 0 at the front of the frame, Z = 0 at the floor.',8)
def custom():
    P=json.load(open(HERE+'/parts2d.json'))
    for i,p in enumerate(P):
        sx,sy,sz=p['size']; mat=p['mat']; 
        std=[(1,'1:1'),(.5,'1:2'),(.25,'1:4'),(.2,'1:5'),(.1,'1:10'),(.125,'1:8')]; std=sorted(std,reverse=True)
        aw,ah=620,560
        for k,l in std:
            s=k*72/25.4
            if (sx+sy)*s+110<=aw and (sz+sy)*s+110<=ah: break
        sheet('M-%03d'%(101+i),p['tag']+'  '+p['name'],l,mat)
        x0=80; y0=110; fx,fy=x0,y0; tx,ty=x0,y0+sz*s+70; rx,ry=x0+sx*s+70,y0
        for v,(ox,oy) in dict(front=(fx,fy),top=(tx,ty),right=(rx,ry)).items():
            for q in p['views'][v]['hid']:
                if len(q)>1: Ln([(ox+a*s,oy+b*s) for a,b in q],.3,GY,(2,1.6))
            for q in p['views'][v]['vis']:
                if len(q)>1: Ln([(ox+a*s,oy+b*s) for a,b in q],.75)
        T(fx,fy-44,'FRONT',7,GY); T(rx,ry-44,'RIGHT',7,GY); T(tx,ty+sy*s+8,'TOP',7,GY)
        dim(fx,fy,fx+sx*s,fy,-16,f1(sx)); dim(fx,fy,fx,fy+sz*s,16,f1(sz)); dim(tx,ty,tx,ty+sy*s,16,f1(sy))
        dim(rx,ry,rx+sy*s,ry,-16,f1(sy))
        # hole table
        X=770; Y=Hh-50; T(X,Y,'Hole and circle table (centre from the lower left corner of the view)',8.5,b=1); Y-=16
        for a,xx in zip(('Axis','U','V','Diameter'),(0,60,130,200)): T(X+xx,Y,a,7.5,GY)
        best={}
        for h in p['holes']: ax,u,v,d=h.split('|'); best[(ax,float(u),float(v),float(d))]=1
        rows=sorted(best,key=lambda r:(r[0],r[3],r[1],r[2])); two=len(rows)>44
        for j,(ax,u,v,d) in enumerate(rows[:88]):
            cx=X+(210 if j>=44 else 0); k=1 if not two else .68; yy=Y-13-(j%44)*11.5
            vw={'x':'RIGHT','y':'FRONT','z':'TOP'}[ax]; T(cx,yy,vw,7); T(cx+60*k,yy,f1(u),7); T(cx+130*k,yy,f1(v),7); T(cx+200*k,yy,'%.1f dia'%d,7)
        if not rows: T(X,Y-14,'No full circles on this part.',7.5)
        if len(rows)>88: T(X,60+30,'%d more in the STEP file'%(len(rows)-88),7,RED)
        T(X,120,'Volume %.1f cm3. Break sharp edges 0.3 mm. Deburr holes.'%(p['vol']/1000),7.5); T(X,108,'M5 screw clearance 5.5 mm; frame rivet nut holes 7.0 mm; caster bolts 9.0 mm.',7.5); T(X,96,'The STEP file governs any feature that is not dimensioned here.',7.5)
        if p['tag']=='FR-01': T(X,150,'Weld: TIG 1.5 mm fillet, 308L filler, passivate. Weld procedure and pull test still to be qualified.',7.5,RED)
# ------------------------------------------------ P&ID
def valveS(x,y,tag,c=INK,lab=(0,14),v=False,sol=True):
    s=7; 
    pts=[(x-s,y-5),(x-s,y+5),(x+s,y-5),(x+s,y+5),(x-s,y-5)] if not v else [(x-5,y-s),(x+5,y-s),(x-5,y+s),(x+5,y+s),(x-5,y-s)]
    C.saveState(); C.setFillColorRGB(1,1,1); C.setStrokeColorRGB(*c); C.setLineWidth(1); q=C.beginPath(); q.moveTo(*pts[0]); [q.lineTo(*p) for p in pts[1:]]; C.drawPath(q,fill=1); C.restoreState()
    if sol: 
        if v: Ln([(x,y),(x+12,y)]); Bx(x+12,y-5,10,10,f=(1,1,1)); T(x+17,y-3,'S',7,a='c')
        else: Ln([(x,y),(x,y+9)]); Bx(x-5,y+9,10,9,f=(1,1,1)); T(x,y+11,'S',7,a='c')
    T(x+lab[0],y+lab[1],tag,7.5,b=1,a='c')
def bub(x,y,a,b,r=13,local=False):
    Ci(x,y,r,.9,f=(1,1,1)); T(x,y+1.5,a,7,a='c',b=1); T(x,y-7,b,6.2,a='c')
def pumpS(x,y,tag,r=11): Ci(x,y,r,1.1,f=(1,1,1)); Ln([(x-r*.5,y-r*.86),(x+r,y),(x-r*.5,y+r*.86)],1); T(x,y-r-9,tag,7.5,a='c',b=1)
def pipe(p,w=1.6,c=BLUE): Ln(p,w,c)
def pid():
    sheet('P-001','Piping and instrumentation diagram','none','Tube list on sheet P-002')
    T(40,Hh-44,'P&ID: source water, dosing, mixing, delivery',12,b=1)
    C.saveState(); C.translate(0,64); yW=650; pipe([(50,yW),(520,yW),(520,560)])
    T(50,yW+8,'RO OR POTABLE WATER',7,b=1); T(50,yW-14,'0.7 to 6 bar, BH-02',6.5)
    Bx(140,yW-8,22,16,f=(1,1,1)); T(151,yW-20,'ST-01 strainer',6.5,a='c'); valveS(195,yW,'IV-01',lab=(0,-15)); Bx(230,yW-8,34,16,f=(1,1,1)); T(247,yW-3,'BF',8,a='c'); T(247,yW-20,'BF-01 backflow',6.5,a='c'); bub(300,yW,'FT','01')
    for x,t in((340,'WF-01'),(395,'WF-02')): Bx(x,yW-9,40,18,f=(.92,.95,1),r=6); T(x+20,yW-3,t,7,a='c',b=1)
    T(395,yW-22,'sediment + carbon, polishing',6.5,a='c'); T(528,590,'L-08',6.5,BLUE); Ln([(511,558),(529,558),(523,546),(517,546),(511,558)],1); T(534,551,'AG-01 air gap 25 mm',6.5)
    # mix tank
    Bx(440,360,190,165,1.6,f=(.95,.98,.95),r=8); T(535,478,'TK-M MIXING TANK',9,a='c',b=1); T(535,466,'22.7 L, 19 L working, HDPE',7,a='c'); Ln([(446,498),(624,498)],.6,GRN,(5,3))
    bub(660,415,'LT','M'); Ln([(630,415),(647,415)],.7); bub(660,498,'LSHH','M'); Ln([(630,498),(647,498)],.7); T(678,496,'hard-wired in series with IV-01',6.5,RED); T(678,413,'0-10 V',6.5)
    # stock
    for i,(k,cc,n) in enumerate((('A',GRN,'Ca nitrate + iron'),('B',BLUE,'K nitrate, MKP, Epsom, micros'),('C',(.8,.35,.02),'K sulfate + Epsom, fruiting'))):
        x=760+i*105; Bx(x,560,80,90,1.4,c=cc,f=(.93,.93,.93)); Ln([(x+20,560),(x+40,545),(x+60,560)],1.4,cc); T(x+40,622,'TK-'+k,10,cc,'c',1); T(x+40,609,'200x, 9.5 L',7,a='c')
        for j,l in enumerate(wrap(n,16)): T(x+40,597-j*8,l,6.3,a='c')
        bub(x+66,530,'LT',k,10); pipe([(x+40,545),(x+40,520)],1.1,cc); valveS(x+40,512,'HV-'+k,v=True,sol=False,lab=(-22,-3)); pumpS(x+40,482,'',10); T(x+18,480,'DP-'+k,7.5,a='r',b=1); pipe([(x+40,472),(x+40,330+i*0)],1.1,cc)
    for i,(k,n,cc) in enumerate((('D','pH down',RED),('E','EC trim',(.7,.5,0)),('S','spare',GY),('U','pH up',BLUE))):
        x=1082+i*33; Bx(x-12,590,24,60,1.2,c=cc,f=(1,1,1)); T(x+3,597,'BT-%s %s'%(k,n),6.5,cc,rot=90); pipe([(x,590),(x,496)],1,cc); pumpS(x,482,'',9); T(x,462,'DP-'+k,6.2,a='c',b=1); 
        pipe([(x,473 if 0 else 458),(x,330)],1,cc)
    T(1130,656,'each in its own vented containment cup CC',6.5,a='c')
    # manifold
    Bx(770,302,422,20,1.3,f=(.9,.92,.94)); T(980,308,'MX-01 INJECTION MANIFOLD (dosing only into moving water)',8,a='c',b=1)
    for x,k in[(800,'A'),(905,'B'),(1010,'C'),(1082,'D'),(1115,'E'),(1148,'S'),(1181,'U')]: Ln([(x-4,338),(x+4,338),(x,330),(x-4,338)],1); Ln([(x-4,330),(x+4,330)],1); T(x+6,336,'CV-'+k,5.8)
    # pump loop
    pipe([(535,360),(535,250),(560,250)]); pumpS(575,250,'P-01',15); T(600,238,'SHURflo 2088-474-144',6.3); T(545,300,'L-01',6.5,BLUE); pipe([(590,250),(690,250),(690,312),(717,312)]); valveS(724,312,'RV-01',lab=(0,-15)); pipe([(731,312),(770,312)]); T(665,256,'T-01',6.5)
    pipe([(1192,312),(1199,312),(1199,276),(400,276),(400,440),(440,440)]); T(420,446,'MX-02',6.5,b=1); T(374,300,'return through mixing eductor',6.5,a='r')
    # flow cell
    pipe([(745,312),(745,196),(670,196)],1.1); Bx(450,176,220,40,1.2,f=(.94,.98,1),r=5); T(560,166,'FC-01 FLOW CELL (keeps probes wet)',7,a='c',b=1); bub(490,196,'AE','01A'); bub(560,196,'AE','01B'); bub(630,196,'CE/TE','02'); pipe([(450,196),(380,196),(380,470),(440,470)],1.1); T(490,219,'pH',7,a='c'); T(545,219,'pH',7,a='c'); T(630,219,'EC, temp',7,a='c')
    # delivery
    pipe([(690,250),(690,140),(800,140)]); bub(735,140,'FT','02'); bub(770,170,'PT','01',11); Ln([(770,159),(770,140)],.7); Bx(800,130,370,20,1.2,f=(.9,.92,.94)); T(985,136,'MF-01 OUTLET MANIFOLD',8,a='c',b=1)
    for i in range(9):
        x=818+i*42; t='ZV-0%d'%(i+1) if i<8 else 'DV-01'; pipe([(x,130),(x,64)],1.1); valveS(x,110,'',v=True); T(x-10,107,t,6,a='r',b=1) if 0 else T(x+1,121,'',5); T(x-7,96,t,5.8,a='c',b=1,rot=90) ; Ln([(x-4,82),(x+4,82),(x,75),(x-4,82)],1); Ln([(x-4,75),(x+4,75)],1)
        n=['1 greens','2 herbs','3 tomato','4 pepper','5 cucumber','6 strawb.','7 capped','8 capped','drain'][i]; T(x+9,46,n,6.3,RED if i==8 else INK,rot=90)
    C.restoreState()
    # notes
    N=['Notes','1  Only one zone valve opens at a time. The controller output guard blocks every other combination.','2  A and B never meet undiluted: separate pumps, separate check valves, water flowing before each dose.','3  Acid and base sit in separate vented cups at opposite ends of the cartridge shelf.','4  E-stop, watchdog and leak remove pump and valve power through SR-1 and WD-1.','5  Drip tray TR-01 (28.6 L) under every wet part. LS-01 leak sensor.','6  Zone tanks need an air gap at the fill point and their own overflow.','7  RO is external with its own storage tank: a 75 gal/day membrane would need','    about 96 minutes per batch.']
    for i,l in enumerate(N): T(34,398-i*12+(0),l,7.2,b=i==0) if 0 else T(34,160-i*12,l,6.9,b=i==0)
def tubes():
    sheet('P-002','Tube, hose and line list','none'); D={}
    for p in PT:
        if p['grp']=='Tubing' and p['tag'].startswith('L-'): D.setdefault(p['tag'],[p['pn'],0,p['name']]); D[p['tag']][1]+=1
    FT={'L-01':('TK-M outlet','P-01 suction','water'),'L-02':('P-01','T-01, FT-02','mix'),'L-03':('FT-02','MF-01','mix'),'L-04':('T-01','RV-01, MX-01','mix'),'L-05':('MX-01','MX-02 in TK-M','mix'),'L-06':('T-02','FC-01, back to TK-M','sample'),'L-07':('FT-01','WF-01, WF-02','water'),'L-08':('WF-02','AG-01','water')}
    rows=[('Line','From','To','Service','Tube','Segments')]
    for t in sorted(D):
        k=t[-1]; f=FT.get(t) or ((('TK-' if k in'ABC' else 'BT-')+k,'DP-'+k,'concentrate') if t[2]=='S' else ('DP-'+k,'CV-'+k+' on MX-01','concentrate')); rows.append((t,)+f+(D[t][0],D[t][1]))
    for i in range(8): rows.append(('L-Z%d'%(i+1),'OUT-%02d'%(i+1),'Zone %d tank'%(i+1),'mix','1/2 in OD LLDPE, field run up to 20 m','site'))
    rows.append(('L-DR','DV-01','Waste container or drain','drain','1/2 in OD LLDPE','site')); table(40,Hh-60,rows,(60,170,190,90,260,70),14)
def table(x,y,rows,w,h=13,z=7.5):
    for i,r in enumerate(rows):
        if i==0: Bx(x-4,y-4,sum(w)+4,h,.4,f=(.88,.91,.94))
        xx=x
        for a,b in zip(r,w): T(xx,y-i*h,str(a)[:int(b/(z*.47))],z,b=i==0); xx+=b
        Ln([(x-4,y-4-i*h),(x+sum(w),y-4-i*h)],.25,GY)
# ------------------------------------------------ electrical
def wireL(p,no,c=INK,w=1.0,lab=None): Ln(p,w,c); l=lab or ((p[0][0]+p[1][0])/2,p[0][1]+3); T(l[0],l[1],no,6.3,BLUE,'c')
def comp(x,y,w,h,tag,sub='',f=(1,1,1)):
    Bx(x,y,w,h,1.1,f=f); T(x+w/2,y+h-11,tag,8,a='c',b=1)
    for i,l in enumerate(wrap(sub,max(8,int(w/3.6)))): T(x+w/2,y+h-21-i*8,l,6.3,a='c')
def cont(x,y,tag,nc=False): Ci(x-9,y,2,1,f=(1,1,1)); Ci(x+9,y,2,1,f=(1,1,1)); Ln([(x-7,y+(0 if nc else 1)),(x+8,y+(3 if nc else 9))],1.1); T(x,y+13,tag,6.8,a='c',b=1)
def load(x,y,tag,desc,kind='o'):
    Ci(x,y,9,1.1,f=(1,1,1)); T(x,y-3,kind,7,a='c'); T(x-11,y+3,tag,6.6,a='r',b=1); T(x-11,y-6,desc,6,a='r')
R24=(.75,.08,.08); B0=(.05,.2,.65)
def elec():
    sheet('E-001','24 VDC power distribution','none'); T(40,Hh-44,'E-001  24 VDC input, protection and safety contactor chain',12,b=1)
    comp(40,560,120,70,'BATTERY / SOLAR 24 VDC','User supply 22 to 29 V. Fuse at the battery by installer'); comp(40,440,120,74,'PS-01 (optional)','Mean Well GST220A24, 24 V 9.2 A, listed adapter. Mains stays outside')
    T(100,540,'one source at a time',6.5,RED,'c'); comp(200,500,86,90,'J-1 / GL-1','24 VDC inlet, keyed, 2-pole'); Ln([(160,590),(200,570)]); Ln([(160,480),(200,530)])
    y=575; wireL([(286,y),(330,y)],'2401',R24); comp(330,y-24,56,48,'CB-1','FAZ-C10 disconnect'); wireL([(386,y),(420,y)],'2402',R24); comp(420,y-24,56,48,'F-1','10 A class CC'); wireL([(476,y),(510,y)],'2403',R24); comp(510,y-40,86,64,'U-1','surge + reverse polarity'); wireL([(596,y),(1120,y)],'2410  +24 V CONTROL BUS',R24,2.2,(850,y+6))
    y0=505; wireL([(286,y0),(330,y0)],'2400',B0); Ln([(330,y0),(330,300),(1120,300)],2.2,B0); T(700,306,'2400  0 V BUS (blue)',7,B0,'c'); T(340,480,'CB-1 and F-1 are in the positive',6.5,RED); T(340,471,'lead. PR-01 had them in the negative.',6.5,RED)
    Ln([(360,300),(360,262)],1.2,GRN); [Ln([(360-12+i*4,262-i*5),(360+12-i*4,262-i*5)],1.2,GRN) for i in range(3)]; T(380,266,'PE stud on EN-01: bond frame, door, back panel. Green/yellow 4 mm2, wire 2499',7,GRN)
    for x,t,s,f in((640,'PF-1','buffer module, 20 s ride-through for PLC','2411'),(745,'PLC-1','Opta + 3 expansions, 10 W','2412'),(850,'HMI-1','reTerminal DM, 6 to 9 W','2413'),(955,'SW-1','5-port Ethernet','2414'),(1060,'JB-02','sensor supply, 4 W','2415')):
        wireL([(x+38,y),(x+38,430+0)],f,R24,lab=(x+54,500)); comp(x,370,78,60,t,s); Ln([(x+38,370),(x+38,300)],1,B0)
    T(640,356,'F-11 to F-15: 2 A electronic branch fuses in 2002-3208 fused terminals (to be confirmed)',6.8,RED)
    T(40,230,'Safety chain',10,b=1); wireL([(60,205),(140,205)],'2410',R24); cont(150,205,'ES-01 ch 1',True); wireL([(160,205),(230,205)],'2420'); cont(240,205,'WD-1',False); wireL([(250,205),(320,205)],'2421'); comp(320,175,90,48,'SR-1 A1','safety relay ch 1'); Ln([(410,195),(470,195)],1,B0); T(478,192,'0 V',7,B0)
    wireL([(60,150),(140,150)],'2410',R24); cont(150,150,'ES-01 ch 2',True); wireL([(160,150),(320,150)],'2422'); comp(320,120,90,40,'SR-1 S','safety relay ch 2'); wireL([(60,105),(140,105)],'2410',R24); cont(150,105,'PB-01 reset'); wireL([(160,105),(320,105)],'2423'); comp(320,86,90,28,'SR-1 RST','')
    wireL([(560,205),(640,205)],'2410',R24); cont(650,205,'SR-1 13-14'); wireL([(660,205),(730,205)],'2430'); cont(740,205,'SR-1 23-24'); wireL([(750,205),(1000,205)],'2431  +24 V MACHINE POWER',R24,2.2,(880,211)); T(560,170,'2431 feeds P-01, all dosing pumps, all valves. It drops on E-stop, watchdog trip, or loss of supply. No software can override it.',7.5); T(560,157,'LS-01 (leak) is read by the controller, which then drops the heartbeat: WD-1 opens within 2 s even if an output is welded.',7.5) if 0 else None
    T(560,157,'The two contacts are in series, so one welded contact cannot keep the machine energized.',7.5); T(560,144,'PR-01 fault closed: the E-stop was on no wiring sheet.',7.5,RED)
    sheet('E-002','Pump and dosing drives','none'); T(40,Hh-44,'E-002  Main pump and dosing pumps',12,b=1); y=690; Ln([(60,y),(1160,y)],2.2,R24); T(600,y+6,'2431 +24 V MACHINE POWER',7,BLUE,'c'); Ln([(60,250),(1160,250)],2.2,B0); T(600,240,'2400 0 V',7,B0,'c')
    Ln([(100,y),(100,640)],1,R24); comp(76,600,48,40,'F-21','5 A'); wireL([(100,600),(100,560)],'2440',lab=(118,580)); cont(100,548,'K-1 11-14'); wireL([(109,548),(109,470)] if 0 else [(100,540),(100,470)],'2441',lab=(118,505)); load(100,455,'','SHURflo 2088, 2.7 A','M'); T(122,460,'P-01',8,b=1); Ln([(100,446),(100,250)],1,B0); T(112,400,'R-SH 10 mOhm shunt',6.3); T(112,392,'to AI-6 pump current',6.3)
    comp(160,540,70,50,'K-1 coil','781-1C-24D'); wireL([(195,590),(195,640)],'D0',lab=(210,615)); T(195,645,'PLC-1 D0',6.8,a='c'); Ln([(195,540),(195,250)],1,B0)
    for i,(k,m,st,en) in enumerate((('A','KCM-B163','PWM1','O1'),('B','KCM-B163','PWM1','O2'),('C','KCM-B163','PWM1','O3'),('D','KCM-B146','PWM2','tied on'),('E','KCM-B146','PWM4','O4'),('S','KCM-B146','PWM4','O5'),('U','KCM-B146','PWM3','tied on'))):
        x=270+i*127; Ln([(x+45,y),(x+45,650)],1,R24); comp(x+21,615,48,35,'F-%d'%(22+i),'2 A'); wireL([(x+45,615),(x+45,560)],'245%d'%i,lab=(x+62,588)); comp(x,440,92,120,'DP-'+k,m+' stepper with built-in driver, 24 V 1.2 A'); T(x+46,470,'STEP: '+st,7,a='c'); T(x+46,458,'EN: '+en,7,a='c'); Ln([(x+45,440),(x+45,250)],1,B0); Ln([(x+10,440),(x+10,400)],.8,BLUE); T(x+10,390,'PLC-1.3',6.3,BLUE,'c')
    for i,l in enumerate(('One step clock drives DP-A, B and C. The enable outputs O1 to O3 pick exactly one pump, so A and B cannot run together.','DP-D (acid) and DP-U (base) have separate PWM channels. The output guard in pr02_core.h blocks two dosing outputs at once.','OPEN ITEM: the KCM driver input levels must be checked against the 10 V enable and the A0602 PWM level on a bench sample before the first board is wired.','Dry boxes DB-01 and DB-02 hold the motors, because the pump catalog limits them to 80 percent humidity.')): T(60,200-i*14,l,8,RED if 'OPEN' in l else INK)
    sheet('E-003','Solenoid valves, lamps and horn','none'); T(40,Hh-44,'E-003  Digital outputs: PLC-1.1 and PLC-1.2 (Ext D1608S, solid state)',12,b=1); y=690; Ln([(60,y),(850,y)],2.2,R24); Ln([(870,y),(1160,y)],2.2,(.7,.4,0)); T(1010,y+6,'2410 +24 V CONTROL BUS (lamps, horn)',7,BLUE,'c'); T(320,y+6,'2431 +24 V MACHINE POWER (valves)',7,BLUE,'c'); Ln([(60,250),(1160,250)],2.2,B0)
    OUTS=[('ZV-0%d'%(i+1),'zone %d'%(i+1)) for i in range(8)]+[('DV-01','drain'),('RV-01','recirc'),('IV-01','inlet'),('PL-ALARM','red'),('PL-WARN','amber'),('PL-PWR','green'),('BZ-01','horn')]
    for i,(t,d) in enumerate(OUTS):
        x=85+i*73; lamp=i>10; Ln([(x,y),(x,620)],1,R24 if not lamp else (.7,.4,0)); cont(x,600,'') ; Ln([(x-9,602),(x-9,620),(x,620)],.9); Ln([(x+9,598),(x+9,520)],.9); T(x+15,606,('1.1' if i<8 else '1.2')+' R%d'%(i+1 if i<8 else i-7),6.3); T(x+13,560,str(2460+i),6.3,BLUE)
        if t=='IV-01': cont(x+9,505,'LSHH-M',True); Ln([(x,505),(x,520),(x+9,520)],.9); Ln([(x+18,505),(x+18,430),(x+9,430)],.9)
        else: Ln([(x+9,520),(x+9,429)],.9)
        load(x+9,420,t,d,'SV' if not lamp else ('BZ' if 'BZ' in t else 'L')); Ln([(x+9,411),(x+9,250)],.9,B0)
        if not lamp: Ln([(x+9,445),(x+27,445),(x+27,400),(x+9,400)],.6,GY); T(x+29,418,'D',6,GY)
    for i,l in enumerate(('Lamps and horn are fed from the control bus 2410, so alarms still work while machine power is off.','LSHH-M (high level, normally closed) is wired in series with IV-01. It closes the inlet without the controller.','Each valve coil: 24 VDC, 10 W, 0.42 A. The controller opens at most two at a time. SSR rating 3 A at 24 VDC. D = suppression diode at the valve plug.','All valves are normally closed: power loss closes every path.')): T(60,200-i*14,l,8)
    sheet('E-004','Inputs, transmitters and field bus','none'); T(40,Hh-44,'E-004  Analog, digital and RS-485 inputs',12,b=1); rows=[r for r in csv.reader(open(HERE+'/../electrical/io_list.csv'))]; table(40,Hh-72,rows,(80,70,70,200,130,80,120,250),12.4,7)
    sheet('E-005','RS-485 field bus and Ethernet','none'); T(40,Hh-44,'E-005  RS-485 bus and network separation',12,b=1); y=560; comp(50,y-30,90,70,'PLC-1','RS-485 master, 9600 8N1, 120 ohm end'); Ln([(140,y),(1110,y)],1.4,BLUE); Ln([(140,y-10),(1110,y-10)],1.4,GRN)
    for i,(t,a) in enumerate([('AT-01A pH','addr 1'),('AT-01B pH','addr 2'),('AT-02 EC + temp','addr 3')]+[('Zone %d node'%(k+1),'addr %d'%(10+k)) for k in range(8)]): x=170+i*86; comp(x,y+50 if i%2==0 else y-100,76,46,t,a); Ln([(x+38,y+50 if i%2==0 else y-54),(x+38,y if i%2==0 else y-10)],.9)
    comp(1110,y-30,60,56,'120 ohm','bus end'); T(170,y-130,'Isolated repeater ISO-1 between machine probes and zone cable (part unresolved). Shield bonded at the panel end only.',8,RED)
    comp(60,250,130,70,'PLC-1 Ethernet','Modbus TCP server, port 502. Accepts requests only: checks every value again'); comp(300,250,110,70,'SW-1','unmanaged switch'); comp(520,250,140,70,'HMI-1','reTerminal DM. Recipes, history, screen'); comp(780,250,170,70,'Router / Growing Pod','optional. No route to PLC-1: the screen computer does not forward packets'); Ln([(190,285),(300,285)],1.4); Ln([(410,285),(520,285)],1.4); Ln([(660,285),(780,285)],1.4,GY,(4,3)); T(720,292,'second port or Wi-Fi',6.8,a='c')
def panel():
    sheet('E-006','Control panel and door layout','1:3 approx.','Enclosure Schneider NSYCRN64150 (kept)'); s=.98; ox,oy=70,90; g=lambda b:(b[1]-80,b[2]-320,b[4]-80,b[5]-320)
    T(40,Hh-44,'E-006  Back panel (left) and door (right), from CAD positions',12,b=1); Bx(ox,oy,400*s,600*s,1.5)
    for p in PT:
        if p['grp']!='Control panel' and p['name'] not in('Back panel',): continue
        if 'face' in p['name'] or 'terminals' in p['name'] or p['name'].startswith('CB-1 lever'): continue
        a,b,c,d=g(p['bb']); f=(.96,.96,.96) if p['name']=='Back panel' else (.85,.9,.97) if 'PLC' in p['name'] else (.9,.9,.9) if 'duct' in p['name'] else (1,1,1); Bx(ox+(400-c)*s,oy+b*s,(c-a)*s,(d-b)*s,.6,f=f)
        if (c-a)>16 and p['tag'] and 'duct' not in p['name'] and 'TB' not in p['tag']: T(ox+(400-(a+c)/2)*s+2,oy+(b+d)/2*s-10,p['tag'],6.5,a='c',b=1,rot=90 if (c-a)<40 else 0)
        elif 'duct' in p['name']: T(ox+(400-(a+c)/2)*s,oy+(b+d)/2*s-3,'slotted duct 60 x 40',6.5,a='c')
    T(ox+200*s,oy-16,'600 x 400 x 150 mm, IP66. Terminals: 16 x 2002-3208, 14 x 281-532, 6 x AAP12, 2 x 870-537',7.5,a='c')
    dx=560; Bx(dx,oy,400*s,600*s,1.5,f=(.97,.97,.97)); seen=set()
    for p in PT:
        n=p['name']
        if n not in('HMI bezel','HMI screen','ES-01 guard','ES-01 mushroom','Lamp ALARM','Lamp WARN','Lamp PWR','Reset button','BZ-01 sounder'): continue
        a,b,c,d=g(p['bb']); r=n.startswith(('ES-01 m','Lamp','Reset','BZ')); X=dx+(400-(a+c)/2)*s; Y=oy+(b+d)/2*s
        (Ci(X,Y,(c-a)/2*s,.9,f=(1,1,1)) if r else Bx(dx+(400-c)*s,oy+b*s,(c-a)*s,(d-b)*s,.9,f=(1,1,1)))
        if n.startswith('HMI screen'): T(X,Y,'HMI-1  10.1 in',9,a='c',b=1)
        elif r: T(X,Y+(c-a)/2*s+4,n.split(' m')[0],6.5,a='c',b=1); T(X,Y-(c-a)/2*s-9,'%.0f, %.0f'%(400-(a+c)/2,(b+d)/2),6,BLUE,'c')
        if n.startswith('HMI bezel'): dim(dx+(400-c)*s,oy+d*s,dx+(400-a)*s,oy+d*s,10,f1(c-a)); dim(dx+(400-c)*s,oy+b*s,dx+(400-c)*s,oy+d*s,10,f1(d-b))
    T(dx,Hh-88 if 0 else oy+600*s+6,'Coordinates: mm from the lower left corner of the door, seen from outside',7.5)
    X=985; T(X,620,'Heat check',9,b=1); H=json.load(open(HERE+'/../electrical/heat.json'))
    for i,l in enumerate(H['lines']): T(X,604-i*12,l,7.2)
def index():
    sheet('G-000','Drawing index'); T(40,Hh-60,'PR-02 Nutrient Dosing Machine: drawing set',18,b=1); 
    for i,l in enumerate(('Drawings are generated from the FreeCAD model by drawings/extract.py and drawings/sheets.py. PR-01 drawings carry the MIT license; this set is released the same way.','No physical unit exists yet. Every value here is measured from CAD, calculated, or taken from a datasheet.','A certified lab must verify the electrical design before any claim of UL or CE compliance.')): T(40,Hh-84-i*13,l,8.5)
    for i,(a,b) in enumerate(IDX): T(40+(i//24)*400,Hh-150-(i%24)*17,a,9,b=1); T(95+(i//24)*400,Hh-150-(i%24)*17,b,9)
if __name__=='__main__':
    P=json.load(open(HERE+'/parts2d.json')); IDX=[('G-001','General arrangement'),('P-001','Piping and instrumentation diagram'),('P-002','Tube, hose and line list'),('E-001','24 VDC power distribution'),('E-002','Pump and dosing drives'),('E-003','Solenoid valves, lamps and horn'),('E-004','Inputs, transmitters and field bus'),('E-005','RS-485 field bus and Ethernet'),('E-006','Control panel and door layout')]+[('M-%03d'%(101+i),p['tag']+'  '+p['name']) for i,p in enumerate(P)]
    index(); ga(); pid(); tubes(); elec(); panel(); custom(); C.save(); print(len(SH),'sheets')
