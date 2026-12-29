"""Nutrient Dosing Machine Version 3, layout 3: layout 2's positions with real part shapes, real threads and no sharp edges.
X length (screen end to outlet end), Y width (0 = front door), Z up, mm.   Run: <freecad env>/bin/python v3_model.py [check] [export] [mesh]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parts import *
import sys,os,json,math,time,re
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('V3OUT',os.path.join(HERE,'build','mesh')); T0=time.time()
LOG=os.environ.get('LOG')
S_=-20;L_=8;SC=35;R_=45;W=560;a=25
ZS=303+L_;ZM=ZS+SC;ZTK=600+R_;ZD=930+R_;HZ=985+R_;ZE=370;UP=34;X9=910;XV=737
XT=[279,461,643];YC=280;ZB=174;DZB=9;PZ=625+R_;ZC=703+R_;PY=156;p1=ZS+52;Z2P=427;p2=Z2P+52;XM=759.5;XVL=816;XVM=813.35;XMF=776.5;RX=204;DXI=58.6;ZL,ZU=338,458
P=[];DR=[]
RHO=dict(ss=7930,zinc=7850,al=2700,white=2700,dark=2700,grey=2700,greyl=2700,silver=2700,brass=8500,chrome=7000,pe_black=950,pe_nat=950,hdpe=950,pp=910,ppw=910,pc=1200,acr=1190,nylon=1150,pvc=1400,rubber=1150,mat=1150,foam=200,tube=920,tubeb=920,bpt=990,sil=1150,cable=1300,weld=7930,liq=1000,liqs=1100,water=1000,violet=1200,pink=1200,slate=1400)
def A(name,s,fin,sys_,grp,mass=None,chk=None,conn=(),base=False,real='custom',at=None,c=.4):
    "add one solid. c: break remaining sharp edges by this much"
    if LOG: print('%6.1f'%(time.time()-T0),name,flush=True)
    if at is not None: s=T(s,*at[0],at[1]) if isinstance(at,tuple) else s; chk=T(chk,*at[0],at[1]) if chk is not None and isinstance(at,tuple) else chk
    dz=0 if base=='floor' else DZB if base else UP   # casters stand on the floor, the base frame sits 9 mm higher on the adapter plates
    P.append(dict(name=name,shape=T(s,0,0,dz),chk=T(chk,0,0,dz) if chk is not None else None,fin=fin,sys=sys_,grp=grp,mass=mass,conn=set(conn),base=base,real=real,c=c))
def put(name,comps,pos,rot,sys_,grp,conn=(),base=False,real='replica'):
    for s,f,m,c in comps: A(name,s,f,sys_,grp,m if m is not None else None,c,conn,base,real,(pos,rot or App.Rotation()),0 if grp=='Labels' or f in('ink','labelw','screen','bpt') else .12 if grp=='Hardware' else .3)
def drill(names,shape,base=False): DR.append((set(names),T(shape,0,0,DZB if base else UP)))
STEPS=os.path.join(HERE,'shapes')
def stp(n,_c={}):
    "a custom part from its build drawing file, lowest corner at 0 0 0"
    if n not in _c: q=Part.Shape(); q.read(os.path.join(STEPS,'NDM3-%s.step'%n)); _c[n]=max(q.Solids,key=lambda x:x.Volume)
    return _c[n]
@cached
def bar(n,L):
    q=stp(n); return fil(q,.5,lambda e:at('x',0)(e) or at('x',L)(e) or (at('y',34)(e) and isinstance(e.Curve,Part.Circle)))
import boards as BD
def brd(b,name,pos,rot,org,sys_,grp,mass,conn=(),silk=True):
    "one of our own circuit boards with its parts; org: the point of the board file that lands on pos"
    c,f,ch,_,_=BD.load(b); A(name,T(c,*[-x for x in org]),'pcb',sys_,grp,mass,T(ch,*[-x for x in org]),conn,c=0,at=None if pos is None else (pos,rot)); P[-1]['fc']=f
    if silk:
        L=[T(ftxt(t,h,.05),x-org[0],-y-org[1],1.515-org[2],R('z',a)) for t,x,y,a,h in BD.texts(b)]
        if L: A(name+' print',Part.makeCompound(L),'labelw',sys_,'Labels',0,c=0,at=(pos,rot))
NOPOL={'MF-01 lower manifold','MF-01 upper manifold','Probe box strap'}
def rt(x0,x1,y0,y1,z0,z1,wt,ax): return rb(x0,x1,y0,y1,z0,z1,wt*1.8,0,ax).cut(rb(*[q+(wt if i%2==0 else -wt)*(0 if 'xyz'[i//2]==ax else 1)+(0 if 'xyz'[i//2]!=ax else (-5 if i%2==0 else 5)) for i,q in enumerate((x0,x1,y0,y1,z0,z1))],wt*.8,0,ax))
# ================================================================ frame: 316 tube, welded
def closed(n,x0,x1,y0,y1,z0,z1,wt,base=False):
    l=[x1-x0,y1-y0,z1-z0]; A(n,rt(x0,x1,y0,y1,z0,z1,wt,'xyz'[l.index(max(l))]),'ss','frame','Frame',base=base,c=.3)
def chan(n,x0,x1,y0,y1,z0,z1,open_,wt=1.5):
    "folded 25 mm channel with rounded bends and rounded lips, open to one side"
    ax='x' if x1-x0>y1-y0 else 'y'; c=[(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]; lo=[x0,y0,z0]; hi=[x1,y1,z1]; i='xyz'.index(ax); o='xyz'.index(open_[0]); h=25/2; c[i]=lo[i]; c[o]=lo[o] if open_[1]=='+' else hi[o]; d=[0,0,0]; d[o]=1 if open_[1]=='+' else -1; e=[0,0,0]; e[i]=1
    s=ext([(0,-h,2.6),(25,-h,.6),(25,-h+wt,.6),(wt,-h+wt,1.1),(wt,h-wt,1.1),(25,h-wt,.6),(25,h,.6),(0,h,2.6)],hi[i]-lo[i],.3); A(n,T(s,*c,rot2(tuple(e),tuple(d))),'ss','frame','Frame',c=.3)
for n,y,o in(('front',0,'y+'),('rear',W-a,'y-')):
    closed('Base rail '+n,20,X9,y,y+a,159,199,2,True); yi=60 if y==0 else 475; closed('Inner base rail '+n,20,X9,yi,yi+a,159,199,2,True)
    closed('Shelf rail '+n,195,X9-a,y,y+a,ZS-28,ZS-3,2.5); closed('Cradle rail '+n,195,X9-a,y,y+a,ZC-25,ZC,2.5); closed('Top rail '+n,170,X9,y,y+a,ZD-a,ZD,2.5)
    for x in(170,X9-a): closed('Post %s %d'%(n,x),x,x+a,y,y+a,ZB,ZD-a,2.5)
closed('Scale beam',602.9,627.9,a,W-a,ZS-28,ZS-3,2.5)
for x in(360,542): closed('Cradle cross tube',x,x+20,a,W-a,ZC-15,ZC,2)
for x in(20,170,380,620,X9-a):
    for y0,y1 in((25,60),(85,475),(500,535)): closed('Base cross %d'%x,x,x+a,y0,y1,159,199,3,True)
for x in(170,X9-a): closed('Top cross %d'%x,x,x+a,a,W-a,ZD-a,ZD,2.5)
@cached
def bead(l): 
    s=ext([(0,0),(3.6,0,.5),(2.6,2.2,2.5),(0,3.6,.5)],l,0); return s   # TIG fillet, leg along +x and +y, runs along +z
def weld(p,run,l,u,v,base=True):
    r=V(*run); m=App.Matrix(u[0],v[0],r.x,0,u[1],v[1],r.y,0,u[2],v[2],r.z,0,0,0,0,1); A('Weld',bead(l),'weld','frame','Welds',base=base,real='custom',at=(p,App.Rotation(App.Placement(m).Rotation)),c=0)
for x in(170,X9-a):          # post on base rail, both sides (outer faces ground flush)
    for y in(0,W-a):
        yi=y+a if y==0 else y; s=1 if y==0 else -1
        for sx,xx in((1,x+a),(-1,x)):
            if 20<xx<X9-1: weld((xx,y+(0 if sx*1>0 else a)+(0 if sx>0 else 0),199),(0,1 if sx>0 else -1,0),a,(sx,0,0),(0,0,1)) if False else weld((xx,y if sx<0 else y+a,199),(0,1 if sx<0 else -1,0),a,(sx,0,0),(0,0,1))
for x in(20,170,380,620,X9-a):   # base cross tubes to the long rails, top side seams along x are flush; run vertical seams at the corners
    for y,s in((25,1),(60,-1),(85,1),(475,-1),(500,1),(535,-1)):
        for sx,xx in((1,x+a),(-1,x)):
            if 20<xx<X9-1: weld((xx,y,199-2) if sx*s<0 else (xx,y,161),(0,0,-1) if sx*s<0 else (0,0,1),36,(sx,0,0),(0,s,0))
for z0 in(ZS-28,ZC-25):
    for y,s in((25,1),(W-a,-1)):
        for x,sx in((195,1),(X9-a,-1)): weld((x,y,z0+UP-DZB+a-1.5) if sx*s<0 else (x,y,z0+UP-DZB+1.5),(0,0,-1) if sx*s<0 else (0,0,1),22,(sx,0,0),(0,s,0))
for x0,x1,zt,h in((602.9,627.9,ZS-3,22),(360,380,ZC,12),(542,562,ZC,12)):
    for y,s in((25,1),(W-a,-1)):
        for x,sx in((x1,1),(x0,-1)): weld((x,y,zt+UP-DZB-1.5) if sx*s<0 else (x,y,zt+UP-DZB-1.5-h),(0,0,-1) if sx*s<0 else (0,0,1),h,(sx,0,0),(0,s,0))
@cached
def endplug(): 
    b=T(rb(0,3,0,a,0,40,4,1.2,'x')); return b.fuse([rb(-14,.5,3,a-3,3+7*i,5+7*i,.4,.2) for i in range(6)])
for x0 in(17,X9):
    for y in(0,60,475,W-a): A('End plug',endplug(),'pp','frame','Frame',base=True,at=((x0,y,159),App.Rotation()) if x0>100 else ((x0+3,y+a,159),R('z',180)),c=0)
CX=(72.5,857.5); OFFS=40
CY=22.5   # caster centre from the frame edge: 20 mm further out than layout 2
def cpad(): return rb(-55,55,-43.5,62.5,158,168,9,1).cut([T(thread(8.15,1.25,13,0,0),x,y,156.5) for x in(-40,40) for y in(-30,30)]+[fuse(cyl(4.25,14,(x,y,156)),Part.makeCone(8.6,4.25,4.5,V(x,y,157.95)),cyl(8.6,2,(x,y,156))) for x in(-22,22) for y in(-10,50)])
CP=cpad(); RP=rb(-52,52,-44,44,150,158,10,1.5).cut([cyl(4.6,12,(x,y,149)) for x in(-40,40) for y in(-30,30)]); SL=rev([(0,0),(7,0,.4),(7,40,.4),(0,40)]).cut(T(thread(8.15,1.25,44,0,0),0,0,-2))
@cached
def csk8(L=34): return fuse(T(thread(8,1.25,L-4,1,0),0,0,-L),rev([(0,0),(8.2,0,.3),(8.2,-.5),(3.9,-4.8),(0,-4.8)]).cut(T(sock(5,2.8),0,0,-2.8)))
for k,(x,y,w) in enumerate([(CX[0],CY,8),(CX[0],W-CY,-6),(CX[1],CY,5),(CX[1],W-CY,-9)]):
    rr=R('z',0 if y<W/2 else 180); sg=1 if y<W/2 else -1; cs='caster%d'%(k+1)
    A('Caster adapter plate, 10 mm steel',CP,'ss','frame','Frame',base='floor',at=((x,y,0),rr),c=0,conn=[cs]); L=caster(); A('Caster rubber pad',RP,'rubber',cs,'Casters',base='floor',at=((x,y,0),App.Rotation()),c=0,conn=['frame'])
    put('Caster %d'%(k+1),L[:1],(x,y,0),None,cs,'Casters',['frame'],'floor'); put('Caster %d'%(k+1),L[1:],(x,y,0),R('z',w),cs,'Casters',['frame'],'floor')
    for dx in(-40,40):
        for dy in(-30,30):
            put('Caster bolt M8',[S(hexb(8,22),'zinc',.013,cyl(7.4,5.3))],(x+dx,y+dy,145.4),R('x',180),cs,'Hardware',['frame'],'floor','standard'); put('Caster washer',[S(washer(8),'zinc',.002)],(x+dx,y+dy,145.4),None,cs,'Hardware',['frame'],'floor','standard')
    for dx in(-22,22):
        for dy in(-10*sg,50*sg):
            put('Countersunk screw M8',[S(csk8(),'ss',.015,cyl(3.4,30,(0,0,-34)))],(x+dx,y+dy,158.05),R('x',180),'frame','Hardware',(),'floor','standard')
            put('Caster sleeve, tapped M8',[S(SL,'ss',None,cyl(7,40).cut(cyl(3.9,50,(0,0,-1))))],(x+dx,y+dy,159),None,'frame','Hardware',(),True,'custom'); drill(['Base rail front','Base rail rear','Inner base rail front','Inner base rail rear'],cyl(7.02,50,(x+dx,y+dy,154)),True)
@cached
def rivnut6(): return rev([(2.65,0),(6.2,0,.1),(4.4,-1.4),(4.4,-3),(6.1,-3.6,.4),(6.1,-5.6,.4),(4.4,-6.2),(4.4,-15,.4),(2.65,-15)])
BPX,BPY=(155,465,775),(12.5,72.5,487.5,547.5)
A('Ballast plate, 5 mm steel',rb(135,795,0,W,154,159,12,1).cut([cyl(3.3,9,(x,y,152)) for x in BPX for y in BPY]+[cyl(6,9,(x,y,152)) for x in(315,615) for y in(180,380)]),'dark','frame','Frame',14.47,base=True,c=.4)
for x in BPX:
    for y in BPY:
        put('Screw M6x16',[S(bhs(6,16),'ss',.005,cyl(5.3,3.3))],(x,y,154),to((0,0,-1)),'frame','Hardware',(),True,'standard'); put('Rivet nut M6',[S(rivnut6(),'ss',.006)],(x,y,159),to((0,0,-1)),'frame','Hardware',(),True,'standard'); drill(['Base rail front','Base rail rear','Inner base rail front','Inner base rail rear'],fuse(cyl(4.5,5,(x,y,157)),Part.makeCone(6.4,4.5,1.6,V(x,y,158.95))),True)
# ---------------------------------------------------------------- screws into rivet nuts
PLT={}
def scr(x,y,z,n,plates,sys_,frame=True,d=5,L=12,tp=3,wash=False,conn=(),thr=None,dep=None):
    "button head screw at the outer plate face (x,y,z), outward direction n; thr: whole stack, bolted through with a nut behind"
    r=to(n); put('Screw M%dx%d'%(d,L),[S(bhs(d,L),'ss',.003,cyl(BH[d][0]/2,BH[d][1]))],(x,y,z),r,sys_,'Hardware',['frame']+list(conn),False,'standard'); N=V(*n); q=lambda c:T(c,x,y,z,r); tq=dep or thr or tp; drill(plates,q(cyl(d/2+(.25 if d<6 else .3),tq+2,(0,0,-tq-1))))
    if thr: put('Nut M%d'%d,[S(nut(d),'ss',.001,cyl(NT[d][0]*.577,NT[d][1]))],(x-N.x*thr,y-N.y*thr,z-N.z*thr),to((-N.x,-N.y,-N.z)),sys_,'Hardware',['frame']+list(conn),False,'standard')
    if frame:
        b=(x-N.x*tp,y-N.y*tp,z-N.z*tp); put('Rivet nut M%d'%d,[S(rivnut(d),'ss',.004)],b,r,'frame','Hardware',(),False,'standard'); drill(FR,T(fuse(cyl(3.5,6,(0,0,-5)),Part.makeCone(3.5,5.2,1.6,V(0,0,-1.55))),*b,r))
FR=['Post front 170','Post front 885','Post rear 170','Post rear 885','Shelf rail front','Shelf rail rear','Cradle rail front','Cradle rail rear','Top rail front','Top rail rear','Top cross 170','Top cross 885']
# ================================================================ plates and skins
def plate(n,s,fin,sys_,grp='Skins',**k): A(n,s,fin,sys_,grp,**k)
sh=rb(195,X9-a,0,W,ZS-3,ZS,1,0); plate('Tank shelf',sh,'al','frame','Frame')
mp=rb(167,170,0,W,ZB,ZD,6,0,'x').cut([cyl(11,20,(160,50,890),'x'),cyl(9.55,20,(160,430,322),'x'),cyl(7.8,20,(160,405,298),'x'),cyl(7.35,20,(160,457,329),'x')]); mp=mp.cut([rb(160,175,-5,29,170,179,2,0,'x'),rb(160,175,531,565,170,179,2,0,'x')]); plate('Enclosure mounting plate',mp,'white','plate')
plate('Rear skin',rb(170,X9,W,W+2,ZB,ZD,6,0,'y').cut([cyl(17,12,(230,W-5,560),'y')]+[rb(762+i*13,768+i*13,W-3,W+5,z,z+20,2.9,0,'y') for i in range(9) for z in(762,926)]),'white','rear skin')
YB={'E':275,'U':380,'S':485};XB=823;JG=(745,882,30,215)
dk=rb(170,X9,0,W,ZD,ZD+3,6,0)
for x in XT: dk=dk.cut(cyl(86,5,(x,YC,ZD-1)))
for y in YB.values(): dk=dk.cut(cyl(49,5,(XB,y,ZD-1)))
dk=dk.cut(rb(JG[0]-2,JG[1]+2,JG[2]-2,JG[3]+2,ZD-1,ZD+4,14,0)).cut([cyl(22.5,6,(x,60,ZD-1)) for x in(250,330,410,490,570)]); plate('Top deck',dk,'white','deck')
for y in(12.5,W-12.5):
    for z in(210,330,470,640,800,935): scr(167,y,z,(-1,0,0),['Enclosure mounting plate'],'plate')
    for z in(205,390,570): scr(X9+3,y,z,(1,0,0),['Outlet panel'],'outlet panel')
    for x in(250,380,520,660,800): scr(x,y,ZD+3,(0,0,1),['Top deck'],'deck')
for x in(182.5,897.5):
    for z in(230,430,610,790,930): scr(x,W+2,z,(0,1,0),['Rear skin'],'rear skin',tp=2)
for x in(330,540,750):
    for z in(ZS-15.5,ZC-12.5,ZD-12.5): scr(x,W+2,z,(0,1,0),['Rear skin'],'rear skin',tp=2)
@cached
def csk(d=5,L=10): return fuse(rev([(0,0),(4.9,0,.2),(4.9,-.4),(2.4,-2.9),(0,-2.9)]).cut(T(sock(3,1.6),0,0,-1.6)),T(thread(d,PITCH[d],L-2.4,1,0),0,0,-L))
def flat(x,y,z,plates):
    put('Countersunk screw M5',[S(csk(),'ss',.002,cyl(2.5,3,(0,0,-3)))],(x,y,z-.05),None,'frame','Hardware',(),False,'standard'); drill(plates+FR,fuse(cyl(2.75,12,(x,y,z-11)),Part.makeCone(2.75,5.3,2.7,V(x,y,z-2.6))))
for y in(12.5,W-12.5):
    for x in(215,400,680,865): flat(x,y,ZS,['Tank shelf'])
    for x in(215,400,560,715): flat(x,y,ZC+3,['Tank cradle plate'])
    for x in(760,865): flat(x,y,ZC+3,['Cartridge shelf'])
# doors: frame with rolled edges, 4 mm window in a rubber seal, latch pads
def door(n,b,ax,sys_,pads):
    x0,x1,y0,y1,z0,z1=b;e=26; i=dict(y=(0,2),x=(1,2))[ax]; t0,t1=(y0,y1) if ax=='y' else (x0,x1)
    mk=lambda d,t0,t1,rc,re:rb(x0+d,x1-d,t0,t1,z0+d,z1-d,rc,re,'y') if ax=='y' else rb(t0,t1,y0+d,y1-d,z0+d,z1-d,rc,re,'x')
    f=mk(0,t0,t1,9,2.2)
    op=mk(e,t0-3,t1+3,16,0)
    for (u,v) in pads: 
        pd=rb(u-34,u+34,t0-4,t1+4,v-32,v+32,14,0,'y') if ax=='y' else rb(t0-4,t1+4,u-34,u+34,v-32,v+32,14,0,'x'); op=op.cut(pd)
    f=f.cut(op); out=t0 if ax=='y' else t1; sg=-1 if ax=='y' else 1
    for (u,v) in pads: c=(u,out,v) if ax=='y' else (out,u,v); pk=cyl(26,4,c,ax,-sg); f=f.cut(pk).cut(cyl(11.25,30,(c[0]-(15 if ax=='x' else 0),c[1]-(15 if ax=='y' else 0),c[2]),ax))
    f=fil(f,1.6,lambda E:at(ax,out)(E) and E.Length>3)
    for n_,c_ in NOTCH:
        if n_==n+' frame': f=f.cut(c_)
    wi=mk(e-7,*((t1-5,t1-1) if ax=='y' else (t0+1,t0+5)),14,.5); 
    for (u,v) in pads: wi=wi.cut(rb(u-36,u+36,t0-4,t1+4,v-34,v+34,14,0,'y') if ax=='y' else rb(t0-4,t1+4,u-36,u+36,v-34,v+34,14,0,'x'))
    A(n+' frame',f.cut(wi),'dark',sys_,'Doors',c=.5); A(n+' window',wi,'pc',sys_,'Doors',c=0)
    g=mk(e-.0,*((t0+1.6,t0+4) if ax=='y' else (t1-4,t1-1.6)),16,0).cut(mk(e+3,t0-3,t1+3,13,0))
    for (u,v) in pads: g=g.cut(rb(u-37,u+37,t0-4,t1+4,v-35,v+35,14,0,'y') if ax=='y' else rb(t0-4,t1+4,u-37,u+37,v-35,v+35,14,0,'x'))
    A(n+' window seal',g,'rubber',sys_,'Doors',c=.4)
    s=mk(6,*((t1,t1+.95) if ax=='y' else (t0-.95,t0)),7,0).cut(mk(14,t0-3,t1+3,5,0)); A(n+' gasket',s,'foam',sys_,'Doors',c=0,conn=['frame','outlet panel','plate','deck'])
    for (u,v) in pads: put(n+(' key lock' if (u,v) in KEYED else ' latch'),e3_at(31.7,(u,v) in KEYED),(u,out-sg*4,v) if ax=='y' else (out-sg*4,u,v),(to((0,-1,0)).multiply(R('z',CAM[(u,v)]))) if ax=='y' else to((1,0,0)).multiply(R('z',CAM[(u,v)])),sys_,'Doors',['frame'])
def keyhead(): return rev([(0,8.6),(14.2,8.6),(14.2,12,1.2),(9.4,13.4,.6),(9.4,12.6,.3),(0,12.6)]).cut(rb(-1.1,1.1,-4.2,4.2,6,20,.9,0))
KEYED={(868,680),(42,640)}
def e3_at(g,key=False):
    L=e3()
    if key: L[1]=S(keyhead(),'chrome',.05)
    L[5]=S(T(e3_cam(),0,0,28.5-g),'zinc',.03); L[4]=S(fuse(cyl(4,g+4,(0,0,-g-8)),T(nut(8),0,0,-g-10.5)),'zinc',.012,cyl(6.5,g,(0,0,-g-9))); return L
CAM={(868,430):-90,(868,680):-90,(42,640):180,(518,640):0}
_h=hinge(); HA,HB=_h
NOTCH=[]
@cached
def hnotch(L=61,R_=5.3,f=.8,k=2.5):
    "clearance for a hinge barrel at a door corner, with the two lips rounded. x: into the door, y: out of its face"
    q=R_+f; c1=V(math.sqrt(q*q-(k-f)**2),k-f,0); c2=V(k+f,-math.sqrt(q*q-(k+f)**2),0); o=[cyl(R_,L,(0,0,-L/2))]
    for c,t,far in((c1,V(c1.x,k,0),[V(c1.x,k+4,0),V(1.5,k+4,0)]),(c2,V(k,c2.y,0),[V(.2,c2.y,0)])):
        p=c*(R_/q); m=(p-c)+(t-c); m.normalize(); a=V(1.5,.5,0) if c is c1 else V(.6,-2.5,0); pts=[t]+far+[a,p]; w=Part.Wire([Part.Arc(p,c+m*f,t).toShape()]+[Part.makeLine(u,v) for u,v in zip(pts,pts[1:])]); o.append(T(Part.Face(w).extrude(V(0,0,L)),0,0,-L/2))
    g=o[0].fuse(o[1:]); return g
for z in(370,560,870):
    for h_ in(HA,HB): A('Front door hinge',h_,'zinc','front door','Doors',at=((169.5,-7.5,z),App.Rotation()),conn=['frame','plate'],c=.25,real='stand-in')
    NOTCH.append(('Front door frame',T(hnotch(),169.5,-7.5,z,R('x',180))))
    for dz in(-17,17):
        put('Hinge screw M5',[S(bhs(5,8),'ss',.003,cyl(4.8,2.8))],(187,-12,z+dz),to((0,-1,0)),'front door','Hardware',(),False,'standard'); drill(['Front door frame','Front door hinge'],cyl(2.6,12,(187,-13,z+dz),'y'))
        scr(165,12.5,z+dz,(-1,0,0),['Enclosure mounting plate','Front door hinge'],'front door',tp=5,L=14,conn=['plate','front door'])
for y in(190,390):
    for h_ in(HA,HB): A('Service door hinge',h_,'zinc','service door','Doors',at=((917.5,y,975.5),rot2((0,1,0),(0,0,-1))),conn=['deck','frame'],c=.25,real='stand-in')
    NOTCH.append(('Service door frame',T(hnotch(),917.5,y,975.5,App.Rotation(App.Placement(App.Matrix(0,1,0,0, 0,0,-1,0, -1,0,0,0, 0,0,0,1)).Rotation))))
    for dy in(-17,17):
        put('Hinge screw M5',[S(bhs(5,8),'ss',.003,cyl(4.8,2.8))],(922,y+dy,956),to((1,0,0)),'service door','Hardware',(),False,'standard'); drill(['Service door frame','Service door hinge'],cyl(2.6,14,(909,y+dy,956),'x'))
        scr(897.5,y+dy,980,(0,0,1),['Top deck','Service door hinge'],'service door',tp=5,L=14,conn=['deck'])
door('Front door',(172,X9-2,-10,-1,ZS-28,ZD-2),'y','front door',[(868,430),(868,680)]); door('Service door',(X9+1,X9+10,2,W-2,548+R_,ZD-2),'x','service door',[(42,640),(518,640)])
A('Name on door',T(ftxt('NUTRIENT DOSING MACHINE  V3',15,.3)),'labelw','front door','Labels',0,at=((540,-10,960),R('x',90)),c=0)
ZP=[(ZL,y) for y in(70,175,280,385,490)]+[(ZU,y) for y in(70,175,280,385)]
plate('Outlet panel',rb(X9,X9+3,0,W,ZB,545+R_,6,0,'x').cut([cyl(13.5,8,(X9-2,y,z),'x').common(box(X9-3,X9+7,y-12.1,y+12.1,z-20,z+20)) for z,y in ZP]),'white','outlet panel')
for i,(z,y) in enumerate(ZP): A('Outlet number',ftxt('DRAIN' if i==4 else str(i+1 if i<4 else i),9 if i==4 else 17,.3),'redm' if i==4 else 'ink','outlet panel','Labels',0,at=((X9+3,y,z+33),rot2((1,0,0),(0,1,0))),c=0)
dv=rb(XV,XV+3,a,W-a,ZS,ZC-25,1,0,'x').cut(box(XV-5,XV+8,143,177,566+R_,690+R_)).cut(box(XV-5,XV+8,500,533,600+R_,680+R_)).cut(cyl(9.5,15,(XV-5,36.5,ZS+29),'x')).cut(cyl(6,15,(XV-5,30,500),'x')); plate('Bay divider',dv,'al','divider',conn=['frame'])
@cached
def lbr(): s=ext([(0,0),(22,0,.6),(22,2,.6),(2,2,1.2),(2,22,.6),(0,22,.6)],40,.5); return s.cut([cyl(2.75,6,(13,-2,z),'y') for z in(10,30)]+[cyl(2.75,6,(-2,13,z),'x') for z in(10,30)])
for y in(90,250,338,384):
    A('Divider bracket',lbr(),'ss','divider','Hardware',at=((XV+3,y+40,ZS),rot2((0,-1,0),(1,0,0))),conn=['frame'],c=0)
    for dy in(10,30): 
        put('Countersunk screw M5',[S(csk(5,12.2),'ss',.002,cyl(2.5,3,(0,0,-3)))],(XV+4.95,y+dy,ZS+13),to((1,0,0)),'divider','Hardware',(),False,'standard'); drill(['Bay divider','Divider bracket'],T(fuse(cyl(2.75,9,(0,0,-8)),Part.makeCone(2.75,5.35,2.7,V(0,0,-2.6)),cyl(5.35,1,(0,0,.09))),XV+4.95,y+dy,ZS+13,to((1,0,0)))); put('Nut M5',[S(nut(5),'ss',.001,cyl(4.62,4.7))],(XV,y+dy,ZS+13),to((-1,0,0)),'divider','Hardware',(),False,'standard'); scr(XV+16,y+dy,ZS+2,(0,0,1),['Tank shelf'],'divider',False,L=12,thr=5)
# ================================================================ drip tray
TX=(207.9,872.1)
pan=rb(TX[0],TX[1],30,530,177,277,10,4).cut(rb(TX[0]+1.5,TX[1]-1.5,31.5,528.5,178.5,300,8.5,3)); lip=rb(TX[0]-2.6,TX[1]+2.6,27.4,532.6,275,277.6,12,.9).cut(rb(TX[0]+1.4,TX[1]-1.4,31.4,528.6,270,280,8.6,0)); pan=pan.common(box(0,1000,0,600,100,276.9)).fuse(lip); A('Drip tray pan',pan.cut(cyl(6.8,9,(240,26,190),'y')),'al','tray','Drip tray')
A('Drip tray front',fuse(rb(198,882,6,9,177,ZS-32,5,1,'y'),rb(209,TX[1]-2,8,18,ZS-34.5,ZS-32,1,.6)).cut([cyl(7.2,12,(240,0,190),'y')]+[cyl(2.75,12,(x,0,232),'y') for x in(480,620)]+[cyl(2.75,12,(x,0,z),'y') for x in(300,780) for z in(201,256)]),'white','tray','Drip tray')
@cached
def domenut(): return fuse(ngon(8,6,4),rev([(0,3.8),(3.6,3.8),(3.6,6.2),(2.4,8.6,1.6),(0,9.2)])).cut(cyl(2.6,5.6,(0,0,-1)))
for x in(300,780):
    for z in(201,256):
        put('Tray front stud M5, welded',[S(thread(5,.8,30.8,0,1),'ss',.004)],(x,30.1,z),to((0,-1,0)),'tray','Hardware',(),False,'standard'); put('Tray front spacer',[S(rev([(2.7,0,.2),(5,0,.5),(5,21,.5),(2.7,21,.2)]),'ss',.009)],(x,30,z),to((0,-1,0)),'tray','Drip tray',real='custom'); put('Dome nut M5',[S(domenut(),'ss',.003)],(x,6,z),to((0,-1,0)),'tray','Hardware',(),False,'standard')
for x,sg in((TX[0],-1),(TX[1],1)):
    for y in(44.3,364.3,460.3): put('Tray slide stud M4, welded',[S(thread(4,.7,8,0,1),'ss',.001)],(x-sg*.1,y,226),to((sg,0,0)),'tray','Hardware',(),False,'standard'); put('Slide nut M4',[S(nut(4),'ss',.001,cyl(4,3.2))],(x+sg*1.7,y,226),to((sg,0,0)),'tray','Hardware',(),False,'standard'); drill(['Tray slide, 550 mm'],cyl(2.2,3,(x+(.2 if sg>0 else -3.2)*1,y,226),'x'))
put('Tray drain fitting',[S(rev([(4.6,0),(6.6,0,.4),(6.6,24.5),(4.6,24.5)]),'brass',.02),S(T(nut(13.4,False,19,4,1),0,0,24),'brass',.01),S(rev([(6.7,20.4,.2),(11,20.4,.4),(11,22.3,.4),(6.7,22.3,.2)]),'rubber',.002)],(240,7.6,190),to((0,1,0)),'tray','Drip tray',real='stand-in')
@cached
def bow(cc=140,d=8,h=30): return fuse([tube([(-cc/2,0,0),(-cc/2,0,h),(cc/2,0,h),(cc/2,0,0)],d,0,11)]+[T(rev([(0,0),(8,0,.4),(8,2.2,1),(0,2.2)]),x,0,0) for x in(-cc/2,cc/2)])
A('Tray handle',bow(),'ss','tray','Drip tray',at=((550,6,232),to((0,-1,0)).multiply(R('z',0))),c=0)
for x in(480,620): put('Handle screw M5',[S(bhs(5,12),'ss',.003,cyl(4.8,2.8))],(x,9,232),to((0,1,0)),'tray','Hardware',(),False,'standard')
@cached
def slide(k):
    "one member of a 45 mm full-extension ball slide, 550 mm long, seen end on: opening to +X"
    h,x0,x1,t={0:(22.5,0,9.6,1.4),1:(17.4,1.9,10.9,1.2),2:(12.4,3.6,12.6,1.2)}[k]
    return ext([(x0,-h,1),(x1,-h,.5),(x1,-h+t,.5),(x0+t,-h+t,.4),(x0+t,h-t,.4),(x1,h-t,.5),(x1,h,.5),(x0,h,1)] if k<2 else [(16.2-u,v,q) for u,v,q in reversed([(x0,-h,1),(x1,-h,.5),(x1,-h+t,.5),(x0+t,-h+t,.4),(x0+t,h-t,.4),(x1,h-t,.5),(x1,h,.5),(x0,h,1)])],550,.4)
for sg,x in((1,195),(-1,885)):
    for k in range(3): A('Tray slide, 550 mm',slide(k),'zinc','tray','Drip tray',.42,at=((x,559.3 if sg>0 else 9.3,226),rot2((0,-sg,0),(sg,0,0))),conn=['frame'],real='stand-in',c=0)
    for y in(35.4,44.3,540.2): drill(['Post rear 170','Post rear 885','Tray slide front bracket'],cyl(2.2,14,(x-sg*12 if sg>0 else x-1,y,226),'x')); drill(['Tray slide, 550 mm'],cyl(2.25,1.7,(x-.1 if sg>0 else x-1.6,y,226),'x'))
for sg,x in((1,195),(-1,885)):
    A('Tray end stop',rb(*sorted((x,x+sg*10.2)),27,39,254,266,1.5,.6),'ss','frame','Drip tray',.01,conn=['tray']); A('Tray stop lug',rb(*sorted((x+sg*4,x+sg*13.4)),498,512,254,266,1.5,.6),'ss','tray','Drip tray',.01,conn=['frame'])
    A('Tray rear bumper',fuse(T(rev([(0,0),(8,0,1.5),(8,7,1),(0,7)]),x+sg*50,537.2,212,to((0,-1,0))),rb(x+sg*50-11,x+sg*50+11,537.2,540,174.1,222,3,.6,'y')),'rubber','frame','Drip tray',.01,c=.2)
put('Tray drain valve',[S(T(bv_body(6.4,22),0,0,0,R('z',90)),'brass',.05),S(T(bv_lever(6.4,24),0,0,0,R('y',90)).copy() if False else T(bv_lever(6.4,24),0,0,0,R('x',90)),'redm',.01),S(T(barb(7,8,3),0,-10.8,0,R('x',90)),'brass',.01),S(T(fuse(cyl(6.6,16,(0,0,0)),ngon(17,6,3.2)),0,13,0,R('x',90)),'brass',.02,cyl(9,16,(0,-3,0),'y'))],(240,-4,190),None,'tray','Drip tray',real='stand-in')
A('Leak sensor',rev([(0,0),(23.5,0,1),(23.5,22,2),(20,30,3),(0,30)]),'pp','tray','Sensors',.02,at=((820,470,178.6),App.Rotation()),real='replica')
# ================================================================ handles, lifting eyes, beacon
@cached
def grip(L=300):
    p=[(12.55,0,.3),(15.5,0,1.4)]
    for i in range(1,29): z=i*L/29; p+=[(15.5,z-1.1,.4),(14.6,z,.4),(15.5,z+1.1,.4)]
    return rev(p+[(15.5,L,1.4),(12.55,L,.3)])
@cached
def collar(): return rev([(12.5,0),(17,0,.5),(14,2.6,2.5),(12.5,4.4)])
def hflange(z0,z1,h=20,r=6): return rb(-12,h-7.5-.5,-37,37,z0,z1,r,.7)
for n,x,xo in(('outlet end',898,956),('screen end',182,60)):
    A('Push handle '+n,tube([(x,40,ZD+5),(x,40,HZ),(xo,40,HZ),(xo,W-40,HZ),(x,W-40,HZ),(x,W-40,ZD+5)],25,20,40),'ss','handle '+n,'Handles',c=0,conn=['frame','deck']); A('Handle grip '+n,grip(),'rubber','handle '+n,'Handles',at=((xo,130,HZ),to((0,1,0))),c=0,real='stand-in')
    for y in(40,W-40):
        A('Handle flange',rb(x-12,x+12,y-34,y+34,ZD+3,ZD+7,7,.7).cut([cyl(3.3,9,(x,y+d,ZD)) for d in(-24,24)]+[cyl(10.2,9,(x,y,ZD))]),'ss','handle '+n,'Handles',c=.3,conn=['deck']); A('Handle weld',collar(),'weld','handle '+n,'Handles',at=((x,y,ZD+7),App.Rotation()),c=0,conn=['deck'])
        for d in(-24,24):
            put('Handle bolt M6',[S(hexb(6,25),'ss',.007,cyl(5.7,4))],(x,y+d,ZD+7),None,'handle '+n,'Hardware',['deck','frame'],real='standard'); drill(['Top deck'],cyl(3.3,12,(x,y+d,ZD-5))); drill(['Top cross 170','Top cross 885','Top rail front','Top rail rear'],cyl(6.05,a+2,(x,y+d,ZD-a-1)))
for x in(182.5,897.5):
    for y in(95,W-95):
        put('Lift eye DIN 580 M10',eye(),(x,y,ZD+3),R('z',0),'lift eye','Handles',['frame','deck'],real='standard'); drill(['Top deck'],cyl(10.5,20,(x,y,ZD-12))); drill(['Top cross 170','Top cross 885'],cyl(10.05,a+2,(x,y,ZD-a-1)))
put('Beacon',[S(fuse(rev([(0,0),(27.5,0,1),(27.5,6,1),(24.5,15,2),(0,15)]).cut(knurl(27.1,16,24,.8,4)),T(thread(30,1.5,24,1,0),0,0,-24),T(ngon(37,6,7,both=True),0,0,-10,R('z',30)),cyl(6,11,(0,0,-35))),'pp',.05,fuse(cyl(27.5,15),cyl(15,24,(0,0,-24)),cyl(21.4,7,(0,0,-10)),cyl(6,11,(0,0,-35)))),S(rev([(0,15),(23.5,15),(23.5,43,6),(0,47)]).cut([rev([(22.9,18+3*i),(24.5,18+3*i),(24.5,19.2+3*i),(22.9,19.2+3*i)]) for i in range(6)]),'lens_a',.05)],(223,500,ZD+3),None,'deck','Handles',real='replica'); drill(['Top deck'],cyl(15.2,9,(223,500,ZD-2)))
put('Stirring paddle',[S(fuse([T(rev([(0,0),(8,0,2),(8,250,1),(0,250)]),90,0,0,R('y',90)),rb(0,100,-32,32,-3.5,3.5,14,2.5),rb(80,120,-9,9,-6,6,5,3)]).cut([rb(18+i*24,30+i*24,-20,20,-9,9,5.9,0) for i in range(3)]),'ppw',.18)],(262,505,ZD+20),None,'paddle','Calibration',real='stand-in')
for x in(400,560): put('Paddle clip',[S(fuse(rev([(8.1,-9,.6),(11,-9,1),(11,9,1),(8.1,9,.6)]).cut(rb(-6.2,6.2,2,20,-12,12,1,0)),rb(-13,13,-17,-10,-9,9,2,.8)),'pp',.01)],(x,505,ZD+20),rot2((1,0,0),(0,1,0)),'paddle','Calibration',['deck'],real='stand-in')
# ================================================================ stock tanks A-SP002.5-RT, 178 x 374 x 356, 5 in class lid
def rrw(hx,hy,r,z): w=poly([(-hx,-hy,r),(hx,-hy,r),(hx,hy,r),(-hx,hy,r)]); w.translate(V(0,0,z)); return w
@cached
def tbody(d,top=True):
    lo=Part.makeLoft([rrw(20-d*.6,20-d*.6,12-d*.4,d),rrw(89-d,187-d,24-d,122)],True,True); up=rb(-89+d,89-d,-187+d,187-d,122,285-d,24-d,0); s=lo.fuse(up).removeSplitter(); s=fil(s,16-d,at('z',285-d))
    q=[e for e in s.Edges if at('z',122)(e)]; s=fil(s,10,lambda e:any(e.isSame(x) for x in q)) if q else s
    q=[e for e in s.Edges if at('z',d)(e)]; s=fil(s,5,lambda e:any(e.isSame(x) for x in q)) if q else s
    return s
@cached
def tank():
    o=tbody(0).fuse(rev([(0,200),(77,200),(77,287,1.5),(71,290,2),(70,343.6,1.2),(0,343.6)])); n=tbody(4).fuse(rev([(0,250),(65,250),(65,350),(0,350)])); s=o.cut(n).cut(cyl(8,20,(0,0,-5)))
    return s.fuse(bottle(145,140,6.35,1.35,4.4,1.8,322))
def marks(zs,labels,x,y,L=16):
    "raised volume marks on a face that looks to -Y"
    o=[]
    for z,t in zip(zs,labels): o+=[rb(x,x+L,y-.5,y+.6,z-.7,z+.7,.3,.2),T(ftxt(t,7,.5,True,'l'),x+L+3,y+.05,z,R('x',90))]
    return Part.makeCompound(o)
@cached
def folded(l,w=560,z=3,d=20,e=30):
    "3 mm sheet with both long edges folded down, corner reliefs at the ends"
    sec=ext([(0,-d,.8),(z,-d,.8),(z,0,1.2),(l-z,0,1.2),(l-z,-d,.8),(l,-d,.8),(l,z,4),(0,z,4)],w-2*e,.3); q=T(sec,0,w-e,0,R('x',90)); return fuse(q,*[T(ext([(0,0,1.3),(e+.3,0),(e+.3,z),(0,z,1.3)] if k==0 else [(w-e-.3,0),(w,0,1.3),(w,z,1.3),(w-e-.3,z)],l,.5),rot=R((1,1,1),120)) for k in(0,1)])
cr=T(folded(540),195,0,ZC)
for x in XT: cr=cr.cut(T(tbody(-1.5),x,YC,ZTK)).cut(rb(x-17,x+17,YC-170.4,YC-140,ZC-2,ZC+9,1.2,0))
plate('Tank cradle plate',cr,'al','frame','Frame')
COL=dict(A='green',B='blue',C='orange'); TK=tank(); LC=capk(82,38,145,6.35,1.35,36,2.2,4,3)
def keyshape(n,r,h,re=0,z=0):
    "the pack shape: A round, B square, C triangle, inside radius r"
    if n=='A': pts=None
    elif n=='B': q=r*.88; pts=[(-q,-q,6),(q,-q,6),(q,q,6),(-q,q,6)]
    else: pts=[(1.28*r*math.cos(t),1.28*r*math.sin(t)-r*.16,9) for t in(math.pi/2,math.pi*7/6,math.pi*11/6)]
    o=(cyl(r,abs(h)) if re==0 else rev([(0,0),(r,0,.3),(r,abs(h),re),(0,abs(h))])) if pts is None else (Part.Face(poly(pts)).extrude(V(0,0,abs(h))) if re==0 else ext(pts,abs(h),re*.6)); return T(o,0,0,z if h>0 else h)
def shead(n):
    "the side head of a level strip with its electronics under resin, from the build drawing"
    q=stp(n); return q.common(box(30.05,80,0,400,-1,9))
@cached
def lstrip():
    "flexible level strip, 30 x 0.5 mm: down the front wall, round the bend and down the cone to 10 mm above the outlet"
    L_c=math.hypot(167,122); ny,nz=-122/L_c,-167/L_c
    def ln(o): return [(-187-o,270),(-187-o,122+nz*o+o*(1+ny)*122/167,10+o),(-20-167*10/122+ny*o,10+nz*o)]
    a_,b_=ln(.12),ln(.62); return T(ext(a_+b_[::-1],30,.05),-15,0,0,R((1,1,1),120))
for n,x in zip('ABC',XT):
    tg='TK-'+n; A(tg+' stock tank',TK,'pe_black',tg,'Stock tanks',1.55,at=((x,YC,ZTK),App.Rotation()),real='replica',chk=tbody(0).fuse(cyl(72.6,144,(0,0,200))).cut(tbody(4)).cut(cyl(65,200,(0,0,250))),c=0)
    A(tg+' lid',LC,'pe_black',tg,'Stock tanks',.2,at=((x,YC,ZTK+318),App.Rotation(V(0,0,1),-360*.7045/6.35)),real='replica',chk=cyl(82.6,38).cut(cyl(72.7,30,(0,0,-1))),c=0)
    A(tg+' lid badge',keyshape(n,38 if n=='C' else 29,1.4,.6),COL[n],tg,'Labels',.005,at=((x,YC,ZTK+353),App.Rotation()),c=0); A(tg+' keyed filler plate',fuse(rev([(0,0),(64.4,0,.5),(64.4,3,.8),(0,3)]),keyshape(n,33,-20,.6),keyshape(n,33,9,.8)).cut([keyshape(n,30.4,40,0,-25)]),COL[n],tg,'Stock tanks',.05,at=((x,YC,ZTK+330),App.Rotation()),conn=['deck'],c=.25); A(tg+' lid letter',ftxt(n,26,.3),'labelw',tg,'Labels',0,at=((x,YC-(3 if n=='C' else 0),ZTK+354.4),App.Rotation()),c=0)
    A(tg+' volume marks',marks([ZTK+z for z in(140.7,173.1,205.4)],['4','6','8 L'],x-68.5,YC-187),'greyl',tg,'Labels',0,c=0)
    A('Stock '+n,T(tbody(4.3),x,YC,ZTK).common(box(x-95,x+95,0,W,ZTK,ZTK+230)),'liqs',tg,'Fluids',c=0)
    A('Fill collar '+n,rev([(85.8,0,.5),(90.5,0,.4),(90.5,3,1.2),(85.8,3,1.2)]).cut(rb(-16.5,16.5,-99,-89.6,-1,5,.8,0)),COL[n],'deck','Stock tanks',at=((x,YC,ZD+3),App.Rotation()),c=0)
    # outlet: bulkhead under the cone, elbow, quarter-turn valve, hose tail
    A('Outlet elbow '+n,fuse([T(ngon(30,6,8,both=True),x,YC,ZTK-10),cyl(9.5,34,(x,YC,ZTK-43)),Part.makeSphere(10.2,V(x,YC,ZTK-43)),T(rev([(0,0),(9.6,0),(9.6,24,.8),(0,24)]),x,YC,ZTK-43,to((0,-1,0))),T(ngon(20,6,7,both=True),x,YC-18,ZTK-43,to((0,-1,0)))]).cut([cyl(5,60,(x,YC,ZTK-43)),cyl(5,60,(x,YC,ZTK-43),'y',-1)]),'pp',tg,'Stock tanks',.04,real='stand-in')
    put('HV-%s shutoff'%n,[S(T(bv_body(8,26),rot=R('z',90)),'ppw',.02),S(T(bv_lever(8,26),rot=R('z',-90)),COL[n],.01),S(T(barb(3.2,14),0,-12.6,0,to((0,-1,0))),'ppw',.004)],(x,YC-37,ZTK-43),None,tg,'Stock tanks',real='stand-in')
    put('LT-%s level strip'%n,[S(lstrip(),'teal',.02),S(T(shead('301'),-15,-187.12,-68,rot2((0,-1,0),(1,0,0))),'pp',.012),S(T(ftxt('LT-'+n,5,.2),38,-192.72,253,R('x',90)),'labelw',0),S(T(ftxt('LEVEL '+n,5,.2),0,-187.65,200,R('x',90).multiply(R('z',90))),'labelw',0)],(x,YC,ZTK),None,tg,'Stock tanks',real='custom')
# ================================================================ pump dry boxes and Kamoer pumps
SMALL=(198,380)   # the two low-flow heads, DP-F and DP-U
def drybox(n,x0,x1,y0,y1,holes,ax,top=60):
    z0,z1=PZ-60,PZ+top; b=shell(x0,x1,y0,y1,z0,z1,2,3.2,2.4)
    for c in holes:
        sq=lambda f:f
        b=b.cut(rb(c-21.75,c+21.75,y0-1,y0+4,PZ-21.75,PZ+21.75,2,0,'y') if ax=='y' else cyl(11.5,8,(x1-5,c,PZ),'x') if c in SMALL else rb(x1-4,x1+1,c-21.75,c+21.75,PZ-21.75,PZ+21.75,2,0,'x'))
        b=b.cut([cyl(1.75,6,(c+dx,y0-1,PZ+dz),'y') if ax=='y' else cyl(1.75,6,(x1-4,c+dx*(.681 if c in SMALL else 1),PZ+dz*(1.106 if c in SMALL else 1)),'x') for dx in(-23.5,23.5) for dz in(-23.5,23.5)])
    A(n+' dry box',b,'white',n,'Dosing pumps')
YD=122; A('DB-01 tray',T(stp('160'),205,75.5,PZ-60),'white','DB-01','Dosing pumps'); A('DB-01 lid',T(stp('180'),205,72,PZ-60),'white','DB-01','Dosing pumps'); A('DB-02 dry box',T(stp('161'),765,30,PZ-60).fuse([box(833,835,c-24,c+24,PZ-33,PZ+33) for c in SMALL]).removeSplitter().cut([rb(831,837,c-18,c+18,PZ-19.5,PZ+20.5,2,0,'x') for c in SMALL]+[cyl(1.75,6,(831,c+y,PZ+z),'x') for c in SMALL for y,z in((-16,-26),(16,-26),(0,26))]),'white','DB-02','Dosing pumps')
LSC=[(x,z) for x in(211.5,330,400,520,590,708.5) for z in(616.5,705.5)]
A('DB-01 lid seal',rb(205.3,714.7,74,75.5,PZ-59.7,PZ+41.7,3.2,0,'y').cut(rb(218,702,70,80,PZ-47,PZ+29,4,0,'y')).cut([cyl(5.1,5,(x,72.5,z),'y') for x,z in LSC]),'foam','DB-01','Dosing pumps',c=0)
@cached
def rivnut4(): return rev([(1.65,0),(4.6,0,.1),(4.6,.7,.15),(3.35,.7),(3.35,2.7),(4.6,3.1,.4),(4.6,4.5,.4),(3.35,5.1),(3.35,12.5,.4),(1.65,12.5)])
for x,z in LSC:
    put('Lid screw M4x12',[S(bhs(4,12),'ss',.002,cyl(3.8,2.2))],(x,70.6,z),to((0,-1,0)),'DB-01','Hardware',(),False,'standard'); put('Sealing washer M4',[S(rev([(2.15,.7,.1),(4.5,.7,.2),(4.5,1.4,.25),(2.15,1.4,.1)]),'ss',.0005),S(rev([(2.0,0,.1),(4.3,0,.2),(4.3,.7),(2.0,.7)]),'rubber',.0002)],(x,72,z),to((0,-1,0)),'DB-01','Hardware',(),False,'standard'); put('Rivet nut M4',[S(rivnut4(),'ss',.0025)],(x,74.8,z),to((0,1,0)),'DB-01','Hardware',(),False,'standard')
# pump and light board SB-1 on four pressed standoffs
BY=132; bp=lambda fx,fy,w=0:(fx+275,BY-w,fy+740)
@cached
def pstand(): return fuse(cyl(2.68,2),rev([(0,1.9),(2.9,1.9),(2.9,10,.3),(0,10)])).cut(T(thread(3.1,.5,9.5,0,0),0,0,2.2))
for x in(309,431):
    for z in(624,706):
        put('Pressed standoff M3x8',[S(pstand(),'ss',.002,cyl(2.9,8,(0,0,2)))],(x,142,z),to((0,-1,0)),'DB-01','Hardware',(),False,'standard'); put('Board screw M3x6',[S(bhs(3,6),'ss',.001,cyl(2.85,1.65))],(x,BY-1.52,z),to((0,-1,0)),'DB-01','Hardware',(),False,'standard')
brd('SB-1_pump_board','SB-1 pump and light board',(370,BY,665),rot2((0,-1,0),(1,0,0)),(95,-75,0),'DB-01','Dosing pumps',.11)
def mplug(n,p,h): return ext([(-3.6,0,.4),(3.6,0,.4),(3.6,h-2,.4),(1.6,h,.4),(-3.6,h,.4)],n*p+.9,.3).cut([cyl(1.25,1.4,(1.0,h-1.2,.45+p*(i+.5)),'y') for i in range(n)]) if n else None
PLG=dict(J4=(45.8,-34.5,4,0),J5=(62.2,-34.5,4,0),J6=(78.6,-34.5,4,0),J7=(95,-34.5,4,0),J8=(111.4,-34.5,4,0),J9=(127.8,-34.5,4,0),J10=(144.2,-34.5,4,0),J11=(49.25,-115,4,1),J12=(75.2,-115,5,1),J3=(101.25,-115.7,6,0),J1=(123.05,-115.7,5,0),J13=(155.7,-93.5,9,0))
for j,(fx,fy,n,big) in PLG.items():
    p=5.08 if big else 3.5; w=13.65 if big else 10.85; L_=n*p+.9; b=mplug(n,p,9)   # profile x = across the plug, y = away from the board, length along the row
    A('Plug '+j,T(b,0,0,-L_/2),'plugg','DB-01','Dosing pumps',.004,c=0,at=(bp(fx,fy,w),rot2((1,0,0),(0,0,1)) if j!='J13' else rot2((0,0,1),(-1,0,0))),real='stand-in')
def lead(n,pts,od=4.0,rr=6): A(n,tube(pts,od,0,rr),'cable','DB-01','Cables',.02,c=0,conn=['W03 loom','DB-01','plate'],real='standard')
def pend(j,dx=0,dz=0):
    fx,fy,n,big=PLG[j]; x,y,z=bp(fx+dx,fy+dz,(13.65 if big else 10.85)+9); return (x,y,z)
E1=(108.5,670)   # middle of the cable entry
def ent(row,col): return (E1[0]-12.45+col*8.3,E1[1]+(12,0,-12)[row]),(178.6,183.6,188.6)[row]
ENT=[('Lead DP-U','J8',0,0,0,(98,711)),('Lead DP-D','J10',0,0,1,(98,717)),('Lead DP-F','J9',0,0,2,(104,717)),('Lead DP-E','J7',0,0,3,(104,711)),
     ('Lead F1 and B1','J1',0,1,0,(87.5,630)),('Lead LD-1','J13',0,1,1,(93,640)),('Lead F7 and K3','J3',0,1,2,(92.5,634)),
     ('Lead F6','J12',5,2,0,(98.5,620)),('Lead P-02','J12',-6,2,1,(98.5,629)),('Lead F5','J11',4.5,2,2,(104.5,620)),('Lead P-01','J11',-4.5,2,3,(104.5,629))]
for n,j,dx,ro,co,(ly,lz) in ENT:   # cable from the loom through the entry, first up or down, then sideways to its lane, then to its plug
    (y,z),xr=ent(ro,co); e=pend(j,dx); lead(n,[(181+(xr-183.6)*.85,y,602),(xr,y,620),(xr,y,z),(213,y,z),(236,y,lz),(252,ly,lz),(e[0],ly,lz),(e[0],e[1]+.5,e[2])],4.0,4.5)
for n,x0,j,y,z in(('A',279,'J4',103.5,700.5),('B',461,'J5',103.5,700.5),('C',643,'J6',109,700.3)):
    e=pend(j); lead('Lead DP-'+n,[(x0,y if n!='C' else 106,695.5),(x0,y if n!='C' else 106,z),(e[0],y,z),(e[0],e[1]+.5,e[2])],4.0,3.5)
@cached
def entry(r,R_,h,holes):
    "rubber cable entry: flange outside (up to z=h), groove for the 2 mm wall below z=0, soft tubes around the cables"
    o=rev([(0,-4,0),(R_-2.5,-4,1),(R_-2.5,-2.02),(r-.1,-2.02),(r-.1,-.02),(R_,-.02),(R_,3,1.5),(R_-3,5,2),(0,5)]); return fuse([o]+[rev([(0,4),(q+1.9,4),(q+1.3,h,.4),(0,h)]).translated(V(x,y,0)) for x,y,q in holes]).cut([cyl(q,h+9,(x,y,-5)) for x,y,q in holes])
_h=[(ent(ro,co)[0][0]-E1[0],ent(ro,co)[0][1]-E1[1],2.05) for _,_,_,ro,co,_ in ENT]
A('DB-01 cable entry',entry(25,30,12,_h),'rubber','DB-01','Dosing pumps',.025,c=0,at=((205,*E1),rot2((-1,0,0),(0,1,0))) if False else ((205,*E1),App.Rotation(App.Placement(App.Matrix(0,0,-1,0, 1,0,0,0, 0,-1,0,0, 0,0,0,1)).Rotation)),real='stand-in')
_g=[(sx*4,sz*4,2.05) for sx in(-1,1) for sz in(-1,1)]
A('DB-02 cable entry',entry(12.5,16,12,_g),'rubber','DB-02','Dosing pumps',.01,c=0,at=((800,530,701),rot2((0,1,0),(1,0,0))),real='stand-in')
def tag(t,w=44,h=13,f='labelw'): return [S(rb(-w/2,w/2,-h/2,h/2,0,.8,2.2,.3),'dark',.001),S(T(ftxt(t,h*.45,.2),0,0,.8),f,0)]
QXH=((-16,-26),(16,-26),(0,26))
@cached
def qx_base():
    b=rb(-21,21,-31,32,0,9.5,6,1); return fuse(b,rb(-7,7,31,39.3,2,8,2,.6)).cut([cyl(1.75,20,(x,y,-1)) for x,y in QXH]+[cyl(2.9,4,(x,y,6.6)) for x,y in QXH])
@cached
def qx_cover(): o=rb(-20,20,-22.5,22.5,9.4,28.5,9,2.2); return o.cut(rb(-18.2,18.2,-20.7,20.7,5,26.7,7.5,1)).cut([rb(sx*12-3.4,sx*12+3.4,18,30,5,17,1,0) for sx in(-1,1)])
def qx():
    "low-flow head, 42 x 63 x 28.5 mm by the maker's drawing, on a small stepper behind the panel; front toward local -y as kcm()"
    up=lambda q:T(q,0,0,0,R('x',90)); mt=rb(-17.6,17.6,-18.6,16.6,-36,-.1,3,.8)
    return [S(up(qx_base()),'pp',.05),S(up(qx_cover()),'smoke',.02),S(up(fuse(rev([(0,9),(9.4,9,.8),(9.4,16,.8),(0,16)]),*[cyl(3,8.7,(10.7*math.cos(t),10.7*math.sin(t),9.3)) for t in(.5,2.594,4.688)])),'ppw',.01),S(up(fuse(cyl(11,3,(0,-1,-3)),mt)),'motor',.14,up(fuse(cyl(11,3,(0,-1,-3)),mt)))]+[S(up(fuse(T(rev([(0,0),(3.4,0,.4),(3.4,5,.6),(2.3,6),(2.3,18,.5),(0,18)]),x,24,17,R('x',-90)),rb(x-3.3,x+3.3,17,26,6,20.5,1.4,.5)).cut(T(cyl(.6,40),x,15,17,R('x',-90)))),'ppw',.002) for x in(-12,12)]+[S(up(cyl(2.7,1.6,(x,y,6.7)).cut(T(ngon(2,6,3,False,rc=0),x,y,7.3))),'ss',.001) for x,y in QXH]
def redb(a,b,L,dc):
    "straight reducing barb, natural Kynar: large end toward -z"
    f=lambda d,sg:[(d/2-.05,sg*1.2)]+[q for k in range(3) for q in((d/2-.05,sg*(L/2-(3-k)*L*.11)),(d/2*1.1,sg*(L/2-(3-k)*L*.11)))[::1]]+[(d/2*.8,sg*L/2)]
    A_=f(a,-1); B_=f(b,1); p_=[(0,-L/2)]+A_[::-1]+[(dc/2,-1.2),(dc/2,1.2)]+B_+[(0,L/2)]; return rev(p_).cut([cyl(b*.33,L+2,(0,0,-L/2-1)),Part.makeCone(a*.33,b*.33,L/2,V(0,0,-L/2-.01))])
C32=lambda:redb(4.8,3.2,33,6.3)       # Eldon James C3-2NK7
C15=lambda:redb(2.4,1.6,19.6,3.6)     # Eldon James C1.5-1-200NK7
def TP(n,pts,od,conn,q,at,r): A(n+' pump tube',tube(pts,od,od-3.2,r),'bpt',n,'Tubing',conn=conn,c=.25,real='standard'); A(n+' reducer',q,'ppw',n,'Fittings',at=at,conn=conn,c=0,real='replica')
def kp(tg,c,face,ax,up,od):
    r=R('z',0) if ax=='y' else R('z',90); r=r.multiply(R('y',180)) if up<0 else r
    put(tg,qx() if c in SMALL and ax!='y' else kcm(od,6 if od<6 else 3),(c,face,PZ) if ax=='y' else (face,c,PZ),r,tg,'Dosing pumps',['DB-01','DB-02'],real='stand-in' if tg in('DP-F','DP-U') else 'replica')
IX=dict(A=297,B=479,C=637,D=252,E=540)
def TT(n,pts,od,fin,conn=(),id_=None,r=None,m=None): A(n,tube(pts,od,od*.7 if id_ is None else id_,r),fin,n,'Tubing',m,conn=conn,c=.25,real='standard')
for n,x in zip('ABC',XT):
    kp('DP-'+n,x,72,'y',-1,8.0); z=PZ-68.4; put('Tag DP-'+n,tag('DP-'+n,32,11),(x+53.5,72,PZ+18),to((0,-1,0)),'DB-01','Labels')
    zd=604.65; TP('L-S'+n,[(x-18,55,PZ-45),(x-18,55,z),(x-18,100.8,z)],8.0,['DP-'+n],C32(),((x-18,102,z),to((0,1,0))),16)
    TT('L-S'+n,[(x-18,103.2,z)]+([(x-18,122,z),(x-10,146,z),(x-10,180,z)] if n=='A' else [(x-18,170,z)])+[(x,200,z),(x,219,ZTK-43)],6.4,'bpt',['DP-'+n,'TK-'+n],3.2,12)
    p0,p1_=V(x+18,55,zd),V(IX[n],132 if n=='C' else 150,zd); u=(p1_-p0).normalize(); q=lambda d:tuple(p0+u*d)   # line C runs slightly slanted, past the hanger of MX-01
    TP('L-D'+n,[(x+18,55,PZ-45),tuple(p0),q(45.8)],8.0,['DP-'+n],C32(),(q(47),to(tuple(u))),16)
    TT('L-D'+n,[q(48.2)]+([tuple(p1_)] if n=='C' else [])+[(IX[n],155,zd)],6.4,'bpt',['DP-'+n,'MX-01'],3.2,10)
for k,y in(('D',YD),('F',198),('E',275),('U',380)): kp('DP-'+k,y,835,'x',1,5.6 if k in'DE' else 4.8)
# ================================================================ adjustment bottles
A('Cartridge shelf',T(folded(145),XV+3,0,ZC).cut([cyl(9.2,9,(XB,y,ZC-2)) for y in YB.values()]+[cyl(9.2,9,(852,YD+18,ZC-2))]),'al','frame','Frame')
jx0,jx1,jy0,jy1=JG; jz=ZC+35; cx,cy=(jx0+jx1)/2,(jy0+jy1)/2
A('Acid scale plate',rb(jx0+4,jx1-4,jy0+4,jy1-4,jz-4,jz,8,1.2).cut(cyl(12,18,(852,YD+18,jz-9))),'ss','WT-02','Adjustment bottles')
put('WT-02 load cell',[S(rb(-12.7,12.7,-65,65,0,22,1.6,.8).cut([cyl(8,40,(-20,-13,11),'x'),cyl(8,40,(-20,13,11),'x'),rb(-20,20,-13,13,8.5,13.5,.8,0)]+[cyl(2.55,40,(sx*7.5,sy*53,-1)) for sx in(-1,1) for sy in(-1,1)]),'al',.18,rb(-12.7,12.7,-65,65,0,22,1.6,.8)),S(tube([(0,64,11),(0,76,11),(0,82,3)],3.6,0,6),'cable',.003)],(cx,cy,ZC+6),None,'WT-02','Adjustment bottles',real='replica')
@cached
def jug():
    w,d,h=jx1-jx0,jy1-jy0,ZD-6-ZC-21; o=rb(-w/2,w/2,-d/2,d/2,0,h,18,9); tn=rb(-w/2-5,w/2+5,d/2-50,d/2-24,h-62,h-20,11,0,'x'); o=fil(o.cut(tn),5,lambda e:abs(abs(e.CenterOfMass.x)-w/2)<1.5 and h-64<e.CenterOfMass.z<h-18 and e.CenterOfMass.y>d/2-52)
    o=o.cut([rb(-w/2+16,w/2-16,-d/2-2,-d/2+1.2,30,h-34,8,0,'y'),rb(w/2-1.2,w/2+2,-d/2+20,d/2-58,30,h-34,8,0,'x')])
    n=rb(-w/2+3.4,w/2-3.4,-d/2+3.4,d/2-3.4,2,h-2.2,15,7).cut(rb(-w/2-5,w/2+5,d/2-52.4,d/2-21.6,h-64.4,h-17.6,13,0,'x'))
    y=60-d/2; nk=rev([(0,h-3),(26,h-3),(24,h+5,2),(22.35,h+7,.5),(22.35,h+28.5,.8),(0,h+28.5)]); s=o.fuse(T(nk,0,y,0)).cut(n).cut(cyl(17.6,60,(0,y,h-6))); return s.fuse(T(bottle(47.1,44.7,4.233,1.15,2.4,1,h+11.45),0,y,0))
A('BT-D pH down jug, 4.4 L',jug(),'hdpe','BT-D','Adjustment bottles',.3,at=((cx,cy,jz),App.Rotation()),c=0)
A('BT-D cap',capk(29,24,47.1,4.233,1.15,40,.9),'red','BT-D','Adjustment bottles',.03,at=((cx,jy0+60,ZD+16),App.Rotation(V(0,0,1),-360*.853/4.233)),real='standard',c=0); A('BT-D cap text',ftxt('pH-',12,.4),'labelw','BT-D','Labels',0,at=((cx,jy0+60,ZD+38.8),App.Rotation()),c=0)
A('Acid 1 N',rb(jx0+4,jx1-4,jy0+4,jy1-4,jz+3,ZD-8,14,3).cut(rb(jx0-5,jx1+5,jy1-52.8,jy1-21,ZD+8-65,ZD+8-17,13,0,'x')),'liq','BT-D','Fluids',c=0)
def corr():
    "corrosion pictogram: two tubes dripping on a plate and on a hand"
    tb=ext([(-3.6,-1.6,1.5),(3.6,-1.6,.3),(3.6,1.6,.3),(-3.6,1.6,1.5)],.2).cut(T(ext([(-1.6,-.8,.7),(2.9,-.8,.1),(2.9,.8,.1),(-1.6,.8,.7)],2),0,0,-1)); o=[]
    o+=[T(tb,-4.1,6.2,0,R('z',200)),T(tb,4.1,6.2,0,R('z',-20))]
    for x in(-6.9,6.9): o+=[cyl(.62,.2,(x,2.6,0)),cyl(.75,.2,(x-.35*(x>0)+.35*(x<0),.2,0)),cyl(.5,.2,(x-1.5*(x>0)+1.5*(x<0),1.5,0)),cyl(.62,.2,(x-1.2*(x>0)+1.2*(x<0),-1.2,0))]
    o.append(ext([(-8.4,-6.4,.2),(-.9,-6.4,.2),(-.9,-3.6,.2),(-8.4,-3.6,.2)],.2).cut([cyl(1.1,2,(-6.5,-3.3,-1)),cyl(.9,2,(-5.1,-3.5,-1)),cyl(.6,2,(-4,-3.4,-1))]))
    o.append(ext([(9.9,-3.4,.2),(6.4,-2.9,.6),(1.4,-4.7,.4),(1.1,-5.7,.4),(4.4,-5.2,.3),(3.4,-6.6,.4),(4.3,-7.2,.4),(7.2,-6.2,.5),(8.9,-5.3,.2)],.2).cut([cyl(.9,2,(6.1,-2.6,-1)),cyl(.6,2,(5,-3.1,-1))]))
    return Part.makeCompound(o)
def aclabel(w,h):
    dm=lambda r,f,z:S(T(ext([(0,-r,.5),(r,0,.5),(0,r,.5),(-r,0,.5)],.2),0,-h*.17,z),f,0)
    return [S(rb(-w/2,w/2,-h/2,h/2,0,.35,4,.1),'labelw',.003),dm(21,'redm',.35),dm(17.5,'labelw',.5),S(T(corr(),0,-h*.17,.7),'ink',0),S(T(ftxt('pH DOWN',9.5,.2),0,h*.38,.35),'redm',0),S(T(ftxt('SULFURIC ACID 1 N',4.6,.2),0,h*.245,.35),'ink',0),S(T(ftxt('DANGER: CORROSIVE',4.2,.2),0,-h*.42,.35),'redm',0)]
put('Acid label',aclabel(98,118),(cx,jy0+1.2,jz+98),to((0,-1,0)),'BT-D','Labels',real='custom'); put('Acid label',aclabel(98,118),(jx1-1.2,(jy0+20+jy1-58)/2,jz+98),rot2((1,0,0),(0,1,0)),'BT-D','Labels',real='custom')
@cached
def drybreak(L=22): return rev([(0,0),(5,0,.4),(5,3),(8,4,.6),(8,9,.6),(6.6,9.6),(6.6,12),(8,12.6,.6),(8,L-1,.6),(6,L),(0,L)]).cut(cyl(2,L+2,(0,0,-1)))
A('BT-D dry break',drybreak(53),'ppw','BT-D','Adjustment bottles',.02,at=((852,YD+18,ZC-18),App.Rotation()),conn=['frame','WT-02'],real='stand-in')
@cached
def bot1():
    TB,Z0=ZD-22+31.5-ZC-9,ZD-22+2.597+.853-ZC-9
    o=rev([(0,0),(44,0,7),(44,168,16),(24.5,189,8),(22.35,192),(22.35,TB,.8),(0,TB)]); n=rev([(0,3),(41.6,3,5),(41.6,167,15),(18,190,8),(17.6,230),(0,230)]); s=o.cut(n).fuse(bottle(47.1,44.7,4.233,1.15,2.4,1,Z0)); return s
@cached
def cup(): return rev([(0,0),(50,0,2.5),(50,60,1.4),(47,60,1.4),(47,4,2),(0,4)]).cut(cyl(9.2,9,(0,0,-1))).cut(rb(-9,9,-60,-30,26,70,6,0,'y'))
for k,y in YB.items():
    c=dict(E='yel',U='blue',S='greyl')[k]; tg='BT-'+k; tx=dict(E='EC',U='pH+',S='SPARE')[k]
    A(tg+' bottle',bot1(),'hdpe',tg,'Adjustment bottles',.09,at=((XB,y,ZC+9),App.Rotation()),c=0); A(tg+' cap',capk(29.5,35,47.1,4.233,1.15,40,.9),c,tg,'Adjustment bottles',.04,at=((XB,y,ZD-22),App.Rotation(V(0,0,1),-360*.853/4.233)),real='standard',c=0); A(tg+' cap text',ftxt(tx,7 if k=='S' else 12,.4),'labelw' if k!='E' else 'ink',tg,'Labels',0,at=((XB,y,ZD+11.8),App.Rotation()),c=0)
    A(tg+' cup',cup(),'pp',tg,'Adjustment bottles',at=((XB,y,ZC+3),App.Rotation())); A(tg+' label',rev([(44.15,70),(44.45,70),(44.45,155),(44.15,155)]),c,tg,'Labels',.01,at=((XB,y,ZC+3),App.Rotation()),c=0)
    A(tg+' dry break',drybreak(24),'ppw',tg,'Adjustment bottles',.02,at=((XB,y,ZC-16),App.Rotation()),conn=['frame'],real='stand-in')
    if k!='S': A('Reagent '+k,cyl(41.3,170,(XB,y,ZC+13)),'liq',tg,'Fluids',c=0)
TT('L-SD',[(852,YD+18,ZC-15),(852,YD+18,PZ+45)],5.6,'bpt',['BT-D','DP-D','L-SF'],2.4,5)
A('L-SF suction tee',fuse(rev([(0,-6.5),(3.5,-6.5,.4),(4.3,-4,.4),(4.3,4,.4),(3.5,6.5,.4),(0,6.5)]),cyl(2.6,9,(0,0,0),'y')).cut(cyl(2.81,30,(0,0,-15))),'ppw','L-SF','Fittings',.003,at=((852,YD+18,ZC-24),App.Rotation()),conn=['L-SD','BT-D','DP-D'],real='stand-in')
TT('L-SF',[(852,YD+22,ZC-24),(852,186,ZC-24),(852,186,PZ+37)],4.8,'bpt',['L-SD','DP-F'],1.6,6)
TT('L-DF fine acid to dilution water',[(852,210,PZ+37),(852,210,ZC-15),(748.5,210,ZC-15),(748.5,37,ZC-15),(748.5,37,694),(748.5,14,659),(748.5,14,368),(734,8,368),(258,8,368),(258,34,361)],4.8,'bpt',['DP-F','L-10 dilution water','divider'],1.6,9)
for k in'EU': y=YB[k]; TT('L-S'+k,[(XB,y,ZC-14),(XB,y,ZC-20),(XB+8,y+12,ZC-24),(852,y+18,ZC-24),(852,y+18,PZ+45)] if 0 else [(XB,y,ZC-13),(XB,y,ZC-21),(852,y+(12 if k=='U' else 18),ZC-21),(852,y+(12 if k=='U' else 18),PZ+(37 if k=='U' else 45))],4.8 if k=='U' else 5.6,'bpt',['BT-'+k,'DP-'+k,'frame'],1.6 if k=='U' else 2.4,5)
for j,(k,y) in enumerate((('D',YD),('E',275))):
    xx=758.9-j*5.2; zz=627+j*13; yy=160+(j-1)*7
    TP('L-D'+k,[(852,y-18,PZ+45),(852,y-18,ZC-9),(830.2,y-18,ZC-9)],5.6,['DP-'+k],C15(),((829,y-18,ZC-9),to((-1,0,0))),9)
    TT('L-D'+k,[(827.8,y-18,ZC-9),(xx,y-18,ZC-9),(xx,yy,ZC-9),(xx,yy,zz),(IX[k],yy,zz),(IX[k],165,608)],4.8,'bpt',['DP-'+k,'MX-01'],1.6,9)
TT('L-DU pH up to dilution water',[(852,368,PZ+37),(852,368,ZC-9),(748.5,368,ZC-9),(748.5,31,ZC-9),(748.5,31,700),(748.5,8,665),(748.5,8,376.5),(274,8,376.5),(274,34,361)],4.8,'bpt',['DP-U','L-10 dilution water','divider'],1.6,9)
# ================================================================ mixing tank A-SP0006-2P on its scale
MX,MY=562.4,280.5; mx0,mx1,my0,my1=MX-152.5,MX+152.5,MY-190.5,MY+190.5
@cached
def csk6(L=20): return fuse(rev([(0,0),(6,0,.2),(6,-.4),(2.9,-3.5),(0,-3.5)]).cut(T(sock(4,2),0,0,-2)),T(thread(6,1.0,L-2.9,1,0),0,0,-L))
A('WT-01 weighing plate',rb(mx0,mx1,my0,my1,ZM-5,ZM,14,1.5).cut([fuse(cyl(3.3,9,(509.4,y,ZM-7)),Part.makeCone(3.3,6.5,3.2,V(509.4,y,ZM-3.19))) for y in(273,288)]),'al','WT-01','Scale')
for y in(273,288):
    put('Countersunk screw M6x20',[S(csk6(),'ss',.005,cyl(3,17,(0,0,-20)))],(509.4,y,ZM-.1),None,'WT-01','Hardware',(),False,'standard'); put('Screw M6x45',[S(bhs(6,45),'ss',.011,fuse(cyl(5.3,3.3),cyl(3,45,(0,0,-45))))],(615.4,y,ZS-28),to((0,0,-1)),'WT-01','Hardware',['frame'],False,'standard'); drill(['Scale beam','Tank shelf'],cyl(3.3,40,(615.4,y,ZS-33)))
put('WT-01 single-point load cell, 50 kg',[S(rb(-65,65,-15,15,4,26,1.6,.8).cut([cyl(9,40,(-14,-20,15),'y'),cyl(9,40,(14,-20,15),'y'),rb(-14,14,-20,20,12,18,.8,0)]+[cyl(2.55,40,(sx*53,sy*7.5,-1)) for sx in(-1,1) for sy in(-1,1)]),'al',.20,rb(-65,65,-15,15,4,26,1.6,.8)),S(rb(36,65,-15,15,0,4,1.5,.5),'ss',.02),S(rb(-65,-36,-15,15,26,30,1.5,.5),'ss',.02),S(T(gland(8,1.25,10,3.9,12,2),65.2,0,15,R('y',90)),'zinc',.003),S(tube([(77,0,15),(92,0,15),(98,0,4)],3.8,0,6),'cable',.003)],((mx0+mx1)/2,(my0+my1)/2,ZS),None,'WT-01','Scale',real='stand-in')
for x in(mx0+30,mx1-30):
    for y in(my0+35,my1-35): put('WT-01 overload stop',[S(rev([(0,0),(14,0,1),(14,4,1),(8,6,1),(8,25,1),(0,25)]),'ss',.03),S(rev([(0,24.9),(9,24.9,.4),(9,28.8,1.5),(0,28.8)]),'rubber',.002)],(x,y,ZS),None,'WT-01','Scale',real='stand-in')
@cached
def mtank():
    w,d=305,381; o=rb(-w/2,w/2,-d/2,d/2,0,205,28,14); o=o.fuse(rev([(0,195),(60,195),(60,207,1.5),(53.35,207.05,.4),(53.25,235.1,1),(0,235.1)])); n=rb(-w/2+3.5,w/2-3.5,-d/2+3.5,d/2-3.5,3.5,201.5,24.5,10.5).fuse(cyl(49.5,60,(0,0,190))); return o.cut(n).fuse(bottle(109.6,106.5,5.08,1.2,2.9,1.2,211.2))
BHZ=ZM+37
tm_=T(mtank(),MX,MY,ZM).cut([cyl(10.8,20,(mx0-8,PY,BHZ),'x'),cyl(9.6,20,(690,165,ZM+195)),*[cyl(15.5,20,(x,y,ZM+195)) for x,y in((620,420),(558,420))],*[cyl(2.2,20,(x+24*math.cos(t),y+24*math.sin(t),ZM+195)) for x,y in((620,420),(558,420)) for t in(.785,2.356,3.927,5.498)],cyl(6.6,20,(440,372,ZM+195)),cyl(5.2,20,(465,140,ZM+195)),cyl(4.2,20,(480,430,ZM+195))])
A('TK-M mixing tank',tm_,'pe_nat','TK-M','Mixing tank',2.1,real='replica',c=0); A('TK-M cap',capk(58,33,109.6,5.08,1.2,36,1.6,3,2),'ppw','TK-M','Mixing tank',.12,at=((MX,MY,ZM+207.3),App.Rotation(V(0,0,1),-360*1.024/5.08)),real='standard',c=0)
A('TK-M volume marks',marks([ZM+z for z in(39.8,75.9,112,148,175)],['4','8','12','16','19 L'],mx0+36,my0,20),'blue','TK-M','Labels',0,c=0)
A('Mixed batch, 19 L',rb(mx0+3.6,mx1-3.6,my0+3.6,my1-3.6,ZM+3.6,ZM+174.5,24,9),'liq','TK-M','Fluids',c=0)
for n_,x,y,r,rr in(('return',690,165,9.2,9.6),('level switch',620,420,0,0),('fill',440,372,6.4,6.6),('sample',465,140,4.8,5.2),('air',480,430,4.05,4.2)):
    if r: A('Grommet '+n_,rev([(r,-1,.3),(rr+3.4,-.0,.6),(rr+3.4,2.4,.9),(r,2.4,.6)]),'rubber','TK-M','Hardware',at=((x,y,ZM+205.0),App.Rotation()),c=0,conn=['L-11 water to mixing tank b','L-06 cell return','L-13 air'])
put('BH-01 outlet bulkhead',[S(fuse([T(ngon(34,6,8,both=True),0,0,.9),cyl(9.2,24,(0,0,-13)),T(thread(21.3,1.8143,14,1,0),0,0,-14),rev([(0,8.5),(10,8.5),(10,10),(0,10)]),T(barb(12.7,17),0,0,9.6)]).cut(cyl(4.8,60,(0,0,-20))),'pp',.03,fuse(cyl(19.6,8.9),cyl(10.65,14,(0,0,-14)),cyl(7.3,26))),S(T(nut(21.6,False,32,6,1.8143),0,0,-9.6),'pp',.01,cyl(18.4,6,(0,0,-9.6)).cut(cyl(10.8,8,(0,0,-10)))),S(rev([(10.7,0,.1),(17.5,0,.3),(17.5,1,.3),(10.7,1,.1)]),'rubber',.001)],(mx0,PY,BHZ),to((-1,0,0)),'TK-M','Mixing tank',real='stand-in')
LSX=((620,420),(558,420))
def ls3(): return [S(fuse(T(rev([(0,0),(5.15,0),(4.75,13.4,.4),(0,13.4)])),T(ngon(12.7,6,5.5,both=True),0,0,-5.5),cyl(3.2,36.7,(0,0,-39.7)),*[tube([(q,0,13),(q,0,19),(q*2,14,25)],1.7,0,3) for q in(-1.5,1.5)]),'ppw',.012),S(rev([(3.6,-37,.5),(12.7,-37,1.5),(12.7,-11.6,1.5),(3.6,-11.6,.5)]),'ppw',.008),S(rev([(3.2,-39.3,.2),(6.5,-39.3,.3),(6.5,-38,.3),(3.2,-38)]),'ss',.001)]   # Gems LS-3 142505 by the maker's drawing: switches 20.6 below its shoulder
put('LSHH-M level switch',ls3(),(*LSX[0],ZM+210.5),None,'TK-M','Mixing tank',real='replica')
@cached
def jet():
    "1/4 in mixing jet, 76 mm long and 31.8 mm wide, outlet at z=0"
    o=[rev([(9.2,0,.8),(12.6,0,.8),(11.2,34,3),(15.9,46,2),(15.9,51,.8),(13.6,51,.6),(8.2,33,3)]),T(ngon(20,6,12,both=True),0,0,64),rev([(0,48),(3.8,48,.5),(8,64),(0,64)])]+[T(rb(6,15.6,-1.6,1.6,44,67,1.2,.4),rot=R('z',i*90)) for i in range(4)]
    return fuse(o).cut([cyl(2.1,40,(0,0,40)),cyl(6.6,12,(0,0,65))])
put('MX-02 mixing jet and return',[S(cyl(9,131,(0,0,-146)).cut(cyl(6.2,140,(0,0,-150))),'pvc',.04),S(T(npt('1/4',10),0,0,-145,R('x',180)).cut(cyl(3.6,30,(0,0,-160))) ,'pvc',.004,cyl(6.4,10,(0,0,-155)).cut(cyl(3.6,30,(0,0,-160)))),S(T(jet(),0,0,-222),'pp',.03,fuse(cyl(15.9,24,(0,0,-179)),cyl(12.6,45,(0,0,-222)),cyl(11.5,24,(0,0,-170))).cut(cyl(6.6,30,(0,0,-157))))],(690,165,570),None,'TK-M','Mixing tank',['MX-01'],real='stand-in')
A('Air sparger',fuse(rb(0,150,-8,8,0,16,7.4,3,'x')),'teal','TK-M','Aeration',.05,at=((480,420,ZM+4.5),App.Rotation()),c=0,real='stand-in')
A('Rinse ball',stp('206'),'ppw','TK-M','Cleaning',.005,at=((440-13,372-13,ZM+173),App.Rotation()),conn=['L-11 water to mixing tank b'],c=0,real='custom')
put('Rinse ball push-fit joiner',[S(rev([(6.4,0,.3),(10.4,0,1),(10.4,26,1),(6.4,26,.3)]),'ppw',.01),S(rev([(6.42,-1.6,.2),(8.6,-1.6,.5),(8.6,-.1,.2),(6.42,-.1,.2)]),'grey',.001),S(rev([(6.42,26.1,.2),(8.6,26.1,.2),(8.6,27.6,.5),(6.42,27.6,.2)]),'grey',.001)],(440,372,ZM+210),None,'L-11 water to mixing tank b','Fittings',['TK-M'],real='standard')
# ================================================================ water inlet, break tank
ZI=560;YI=512;X0,Y0_,Z0_=(1,0,0),(0,1,0),(0,0,1)
def val(tg,c,ax,conn=(),yaw=0,flip=1,real='replica'):
    r=R('z',(0 if ax=='x' else 90)+(180 if flip<0 else 0)); L=valve(); fixed=L[:3]+L[5:13]; coil=[L[3],L[4],L[13],L[14]]; r2=r.multiply(R('z',yaw)); put(tg,fixed,c,r,tg,'Valves',conn,real=real); put(tg,coil,c,r2,tg,'Valves',conn,real=real)
    g=T(din_gland(),0,0,0); put(tg+' plug gland',[S(T(din_gland(),-40.5,0,79.4),'pp',.004,cyl(9.5,19,(-40.5,0,79.4)))],c,r2,tg,'Valves',conn,real='standard'); return V(*c)+r2.multVec(V(-40.5,0,97))
put('BH-02 hose inlet, 3/4 GHT',[S(fuse([T(thread(26.99,2.2087,14.3,0,1),0,0,3),T(ngon(36,6,3.4,both=True),0,0,-.1),cyl(11.4,13,(0,0,-13)),T(thread(25.4,1.5,12,1,0),0,0,-13.9)]).cut(cyl(9,60,(0,0,-30))),'brass',.12,fuse(cyl(13.5,14.3,(0,0,3)),cyl(20.8,3.3),cyl(12.8,14,(0,0,-13.9)))),S(T(nut(25.4,False,32,5,1.5),0,0,-7.2),'brass',.03,cyl(18.4,5,(0,0,-7.2)).cut(cyl(12.9,6,(0,0,-8)))),S(rev([(6,14.4,.3),(8.9,14.4,.3),(8.9,16.4,.3),(6,16.4,.3)]),'rubber',.001)],(230,W+2,ZI),to((0,1,0)),'BH-02','Water inlet',['rear skin','ST-01'],real='standard')
drill(['Rear skin'],cyl(13.2,10,(230,W-4,ZI),'y'))
A('Inlet elbow',fuse(T(elbow(12.6,7,20),230,YI,ZI,rot2((0,1,0),(1,0,0))),cyl(9.9,18,(230,YI+18,ZI),'y').cut(cyl(7,20,(230,YI+17,ZI),'y')),cyl(12.6,12,(249,YI,ZI),'x').cut(cyl(7,20,(245,YI,ZI),'x'))),'brass','ST-01','Water inlet',.12,conn=['BH-02'],real='stand-in',c=.3)
@cached
def str_head():
    o=fuse([cyl(18.5,74,(-37,0,0),'x'),T(ngon(39,8,14,both=True),-38,0,0,R('y',90)),T(ngon(39,8,14,both=True),24,0,0,R('y',90)),rev([(0,-10),(35,-10),(35,4,4),(24,20,7),(0,22)])]); return o.cut([cyl(12.7,16,(-39,0,0),'x'),cyl(12.7,16,(23,0,0),'x'),cyl(9,80,(-40,0,0),'x'),cyl(28,14,(0,0,-13))])
@cached
def str_ring(): return rev([(31.2,-31,.6),(37.6,-31,1.5),(37.6,-10.3,1.5),(31.2,-10.3,.6)]).cut(knurl(38.4,18,16,2.2,-30)).fuse([T(rb(36,39,-4,4,-30,-11.5,1.4,.8),rot=R('z',q*60)) for q in range(6)])
@cached
def str_bowl(): return rev([(0,-86),(16,-86,3),(27,-78,9),(31,-34,2),(31,-10.4,.3),(28.4,-10.4,.3),(28.4,-34,2),(24.6,-76,8),(14,-83,3),(0,-83)])
put('ST-01 strainer',[S(str_head(),'pp',.12,fuse(cyl(20,76,(-38,0,0),'x'),cyl(35,32,(0,0,-10))).cut([cyl(12.7,16,(-39,0,0),'x'),cyl(12.7,16,(23,0,0),'x')])),S(str_ring(),'pp',.04,cyl(39,20.7,(0,0,-31)).cut(cyl(31.2,30,(0,0,-35)))),S(str_bowl(),'pp',.05),S(rev([(22,-72,.2),(22.8,-72,.2),(22.8,-11,.2),(22,-11,.2)]),'ss',.02)],(288,YI,ZI),None,'ST-01','Water inlet',['IV-01'],real='stand-in')
put('ST-01 outlet nipple',[S(fuse([T(ngon(28,6,8,both=True),0,0,0),cyl(12.6,10,(0,0,-9.8)),T(npt('3/8',8),0,0,7.8)]).cut(cyl(5.5,40,(0,0,-15))),'ppw',.02,fuse(cyl(14,8),cyl(12.6,10,(0,0,-9.8))))],(326.2,YI,ZI),to(X0),'ST-01','Water inlet',['IV-01'],real='standard')
G={}
G['IV-01']=val('IV-01',(310+DXI,YI,ZI),'x'); put('FT-01 water meter',ft110(),(365+DXI,YI,ZI),None,'FT-01','Water inlet',['IV-01'])
A('FT-01 coupling',coupler(11.5,6.4,30,21).cut(cyl(8.6,9,(0,0,-1))),'ppw','FT-01','Water inlet',.02,at=((384+DXI,YI,ZI),to(X0)),real='stand-in',c=.3); A('Fill spout',tube([(393+DXI,YI,ZI),(450+DXI,YI,ZI),(450+DXI,YI,ZI-23)],12.7,9.5,16),'tubeb','FT-01','Water inlet',real='standard')
BK=(415,XV-4,477,552,ZS,500); bo=rb(*BK,8,2.5); A('TK-W break tank',bo.cut(rb(BK[0]+3,BK[1]-3,BK[2]+3,BK[3]-3,BK[4]+3,BK[5]+9,5.5,2.5)).cut(rb(BK[1]-9,BK[1]+2,500,530,480,494,3,0,'x')).cut(cyl(9.9,9,(BK[0]-4,514,335),'x')),'ppw','TK-W','Break tank',.75); A('Dilution water',rb(BK[0]+3.2,BK[1]-3.2,BK[2]+3.2,BK[3]-3.2,BK[4]+3.2,478,5,1),'water','TK-W','Fluids',c=0)
A('Break tank rim',rb(BK[0]-2,BK[1]+2,BK[2]-2,BK[3]+2,493.6,497,10,1.2).cut(rb(BK[0]+.05,BK[1]-.05,BK[2]+.05,BK[3]-.05,490,500,7.9,0)).cut(box(BK[1]-9,BK[1]+9,499,531,470,494)),'ppw','TK-W','Break tank',.05,c=.3)
put('LT-W level strip',[S(rb(0,30,0,160,0,.5,2,.1),'teal',.01),S(shead('304'),'pp',.012),S(T(ftxt('LT-W',5,.2),53,143,5.6),'labelw',0)],(575,552.1,318),rot2((0,1,0),(-1,0,0)),'TK-W','Break tank',real='custom')
put('TK-W outlet',[S(fuse(T(ngon(26,6,6,both=True),0,0,.8),cyl(9.5,12,(0,0,-10)),T(barb(12.7,17),0,0,6.7)).cut(cyl(4.8,60,(0,0,-20))),'pp',.02,fuse(cyl(15,7),cyl(9.5,12,(0,0,-10)),cyl(7.3,23))),S(rev([(9.6,0,.1),(14.5,0,.3),(14.5,.9,.3),(9.6,.9,.1)]),'rubber',.001)],(BK[0],514,335),to((-1,0,0)),'TK-W','Break tank',real='stand-in')
# ================================================================ the two water pumps, SHURflo 2088-474-144
px=276
for tg,z in(('P-01',p1),('P-02',p2)):
    put(tg,shurflo(),(px,PY,z),None,tg,'Pumps'); 
    put(tg+' suction adaptor',[S(swivel(),'ppw',.02,swivel_c())],(px+50.5,PY,z),to(X0),tg,'Pumps',real='stand-in'); 
put('P-01 discharge adaptor',[S(fuse(ngon(27,6,14,both=True),cyl(10.4,6,(0,0,13))).cut([cyl(10.75,12.5,(0,0,-1)),cyl(6.4,40)]),'ppw',.02,cyl(15.6,14).cut(cyl(10.75,12.5,(0,0,-1))))],(px-50.5,PY,p1),to((-1,0,0)),'P-01','Pumps',real='stand-in'); put('P-02 discharge adaptor',[S(fuse(ngon(27,6,14,both=True),cyl(10.4,6,(0,0,13))).cut([cyl(10.75,12.5,(0,0,-1)),cyl(6.4,40)]),'ppw',.02,cyl(15.6,14).cut(cyl(10.75,12.5,(0,0,-1))))],(px-50.5,PY,p2),to((-1,0,0)),'P-02','Pumps',real='stand-in')
A('P-01 discharge elbow',T(elbow(10.6,6.4,17),191,PY,p1,rot2((0,1,0),(1,0,0))),'ppw','P-01','Pumps',.02,real='standard',c=.3); A('P-02 discharge tee',T(tee(10.6,6.4,20),191,PY,p2,rot2((1,0,0),(0,1,0))),'ppw','P-02','Pumps',.03,real='standard',c=.3)
rk=[rb(px-66,px+66,PY+52,PY+146,Z2P-3,Z2P,6,.8)]+[rb(x-1.5,x+1.5,PY+52,PY+146,ZS,Z2P-1,6,.8,'x') for x in(px-67,px+67)]+[rb(px-67 if s<0 else px+67,px-67-14 if 0 else (px-55 if s<0 else px+79),PY+58,PY+140,ZS,ZS+3,4,.8) if s>0 else rb(px-79,px-67,PY+58,PY+140,ZS,ZS+3,4,.8) for s in(-1,1)]
rk=fuse(rk).cut([rb(px-80,px+80,PY+74,PY+124,ZS+30,Z2P-22,12,0,'x')]); A('P-02 rack',rk,'white','rack','Pumps')
for x in(px-53.5,px+53.5):
    for y in(PY+67,PY+130):
        for z in(ZS,Z2P): put('Pump nut M5',[S(nut(5,True),'zinc',.001,cyl(4.4,6))],(x,y,z-3 if z>ZS else ZS-3),R('x',180),'rack' if z>ZS else 'P-01','Hardware',['frame'],real='standard')
for y in(PY+68,PY+130):
    for x in(px-74,px+74): scr(x,y,ZS+3,(0,0,1),['Tank shelf','P-02 rack'],'rack',False,L=12,conn=['frame'],thr=6)
def clipat(n,p,d,od,sys_,rz=0,conn=()): put('Hose clip',[S(clip(od),'ss',.012,cyl(od/2+1,9,(0,0,-4.5)).cut(cyl(od/2,12,(0,0,-6))))],p,to(d).multiply(R('z',rz)),sys_,'Hardware',conn,real='standard')
TT('L-01 batch to P-01',[(390,PY,BHZ),(376,PY,BHZ),(359,PY,p1),(343,PY,p1)],19,'sil',['TK-M','P-01'],12.7,16); clipat('',(388,PY,BHZ),X0,19,'L-01 batch to P-01',90); clipat('',(350,PY,p1),X0,19,'L-01 batch to P-01',90)
TT('L-09 water to P-02',[(394,514,335),(362,514,335),(362,330,335),(362,220,p2),(362,PY+18,p2)],19,'sil',['TK-W','P-02'],12.7,24); clipat('',(399,514,335),X0,19,'TK-W',90) if 0 else None; clipat('',(362,PY+25,p2),Y0_,19,'L-09 water to P-02',90)
A('P-02 suction elbow',T(elbow(10.6,6.4,24),362,PY,p2,rot2((0,1,0),(-1,0,0))),'ppw','P-02','Pumps',.02,real='stand-in',c=.3,conn=['L-09 water to P-02'])
@cached
def mbv_body():
    "1/2 in two-piece stainless ball valve body, female 1/2 NPT ends"
    o=fuse([T(ngon(27,6,14.5,both=True),-31.75,0,0,R('y',90)),T(ngon(27,6,14.5,both=True),17.25,0,0,R('y',90)),cyl(12.8,56,(-28,0,0),'x'),T(rev([(0,-14),(12,-14,1),(16.2,-9,2),(16.2,9,2),(12,14,1),(0,14)]),0,0,0,R('y',90)),T(ngon(25,6,5,both=True),13.2,0,0,R('y',90)),cyl(8.5,20,(0,0,2))])
    return o.cut([cyl(10.6,12,(-32.75,0,0),'x'),cyl(10.6,12,(20.75,0,0),'x'),cyl(6.4,80,(-40,0,0),'x')])
@cached
def mbv_box(): return fuse([rb(-34.5,34.5,-30.5,30.5,30,70,6,1.6),rb(-31.5,31.5,-27.5,27.5,69,76.6,6,2.2),rb(-15,15,-13,13,22,31,3,.6)]).cut([rb(-36,36,-32,32,67.2,68.4,6.6,0).cut(rb(-33.9,33.9,-29.9,29.9,67,69,5.6,0))]+[cyl(2.9,3,(x,y,74.4)) for x in(-26,26) for y in(-22,22)])
MBV=[S(mbv_body(),'ss',.26,fuse(cyl(15.6,14.5,(-31.75,0,0),'x'),cyl(15.6,14.5,(17.25,0,0),'x'),cyl(16.2,40,(-20,0,0),'x')).cut([cyl(10.7,12,(-32.75,0,0),'x'),cyl(10.7,12,(20.75,0,0),'x'),cyl(6.4,80,(-40,0,0),'x')])),S(mbv_box(),'dark',.20),S(Part.makeCompound([cyl(2.6,1.4,(sx*26,sy*22,74.4)).cut(box(sx*26-2,sx*26+2,sy*22-.35,sy*22+.35,75.2,77)) for sx in(-1,1) for sy in(-1,1)]),'zinc',.004),S(rev([(0,76.4),(7,76.4),(7,78,.6),(0,78)]),'lens_y',.002),S(T(rev([(2.6,0),(5.2,0,.3),(4,7,.8),(2.6,7)]),34.5,0,50,to(X0)),'rubber',.002),S(rb(-22,22,30.3,30.75,33.5,55.5,2,.1,'y'),'labelw',0),S(T(ftxt('24 V DC   1/2 in',3.0,.15,True),0,30.75,48.5,R('z',180).multiply(R('x',90))),'ink',0),S(T(ftxt('CLOSES WITHOUT POWER',1.75,.15,True),0,30.75,40,R('z',180).multiply(R('x',90))),'ink',0)]
@cached
def jgs2_b(): return fuse(T(npt('1/2',11),0,0,.2,R('x',180)),ngon(24,6,7),rev([(0,6.8),(10.8,6.8),(10.8,24,1.2),(0,24)])).cut([cyl(6.4,20,(0,0,8)),cyl(5,30,(0,0,-12)),rev([(0,20.5),(9.4,20.5),(9.4,25),(0,25)])])
JGS2=[S(jgs2_b(),'ppw',.018,fuse(cyl(10.6,10.9,(0,0,-10.8)),cyl(13.8,7),cyl(10.8,24)).cut(cyl(6.4,30,(0,0,7.5)))),S(T(collet(),0,0,22.2),'grey',.002)]
@cached
def jge2_b(): return fuse(T(npt('1/2',11),0,0,.2,R('x',180)),ngon(24,6,6),cyl(9.6,17,(0,0,5)),Part.makeSphere(10.6,V(0,0,16.6)),T(rev([(0,0),(10.6,0),(10.6,22,1.2),(0,22)]),0,0,16.6,R('y',90))).cut([cyl(5,28,(0,0,-12)),cyl(6.4,30,(6,0,16.6),'x'),cyl(9.4,6,(18.5,0,16.6),'x')])
JGE2=[S(jge2_b(),'ppw',.022,fuse(cyl(10.6,10.9,(0,0,-10.8)),cyl(13.8,6),cyl(10.6,16.6),Part.makeSphere(10.6,V(0,0,16.6)),cyl(10.6,22,(0,0,16.6),'x')).cut(cyl(6.4,30,(6,0,16.6),'x'))),S(T(collet(),20.2,0,16.6,R('y',90)),'grey',.002)]
def mbv(tg,c,rot,conn=()): put(tg+' motor ball valve',MBV,c,rot,tg,'Valves',conn,real='stand-in'); return V(*c)+rot.multVec(V(37,0,50))
# ---------------------------------------------------------------- recirculation and injection
def ad(tg,c,d,conn=()): put(tg+' push-fit adaptor',jgs(),c,to(d),tg,'Fittings',conn,real='standard')
def el(tg,c,d,o,conn=()): put(tg+' push-fit elbow',jge(),c,rot2(d,o),tg,'Fittings',conn,real='standard')
TT('L-02 P-01 riser',[(191,PY+9,p1),(191,440,p1),(191,440,580),(RX,350,580),(RX,290,580)],12.7,'tube',['P-01','RV-01','CT'],9.5,22)
G['RV-01']=mbv('RV-01',(RX,250,580),R('z',90)); put('RV-01 push-fit adaptor',JGS2,(RX,281.75,580),to(Y0_),'RV-01','Fittings',['L-02 P-01 riser'],real='standard'); put('RV-01 push-fit adaptor',JGS2,(RX,218.25,580),to((0,-1,0)),'RV-01','Fittings',['L-04 recirculation'],real='standard')
TT('L-04 recirculation',[(RX,209,580),(RX,175,580)],12.7,'tube',['RV-01','MX-01'],9.5)
A('MX-01 inlet elbow',T(elbow(10.6,6.4,20),RX,165,580,rot2((0,1,0),(1,0,0))),'ppw','MX-01','Fittings',.02,real='standard',c=.3)
A('MX-01 injection manifold',stp('201'),'pvc','MX-01','Fittings',.55,at=((222,149,564),App.Rotation()),c=.5,real='custom'); A('MX-01 outlet elbow',T(elbow(12.5,7,20),690,165,580,rot2((0,0,-1),(-1,0,0))),'pvc','MX-01','Fittings',.04,real='standard',c=.3)
@cached
def chkv(): return fuse([ngon(11,6,5,both=True),rev([(0,4.8),(5,4.8),(5,10,.8),(0,10)]),T(barb(3.6,7,2),0,0,9.8),cyl(4,3,(0,0,-2.6))])
@cached
def chkvs(): return fuse([ngon(11,6,5,both=True),rev([(0,4.8),(5,4.8),(5,13.6,1.4),(0,13.6)]),T(barb(3.6,7,2),0,-4.4,8.6,to((0,-1,0))),cyl(4,3,(0,0,-2.6))])
for k,x in IX.items(): A('CV-%s injection check valve'%k,chkvs() if k in COL else chkv(),COL.get(k,'red' if k=='D' else 'yel'),'MX-01','Fittings',.01,at=((x,165,596.05),App.Rotation()),conn=['L-D'+k],real='stand-in',c=0)
for x in(244,648):
    A('MX-01 hanger plate',rb(x-7,x+7,142.1,144.1,560,650,3,.6,'y').cut(cyl(2.2,9,(x,140,569),'y')),'ss','MX-01','Hardware',conn=['DB-01'],real='custom'); scr(x,144.1,636,(0,1,0),['MX-01 hanger plate'],'MX-01',False,L=10,conn=['DB-01'],thr=4.1)
    put('Spacer 5 mm',[S(rev([(2.2,0,.2),(4.5,0,.4),(4.5,4.9,.4),(2.2,4.9,.2)]),'ss',.002)],(x,144.1,569),to((0,1,0)),'MX-01','Hardware',real='custom'); put('Screw M4x45',[S(bhs(4,45),'ss',.005,cyl(3.8,2.2))],(x,181,569),to((0,1,0)),'MX-01','Hardware',real='standard'); put('Nut M4',[S(nut(4),'ss',.001,cyl(4,3.2))],(x,142.1,569),to((0,-1,0)),'MX-01','Hardware',real='standard')
# ---------------------------------------------------------------- concentrate path
A('CT concentrate tee',T(tee(10.6,6.4,22),191,440,400,rot2((1,0,0),(0,0,1))),'ppw','CT','Fittings',.03,conn=['FT-02'],real='standard',c=.3); A('CT adaptor',coupler(11,6.4,12,20).cut(cyl(8.6,6,(0,0,7))),'ppw','CT','Fittings',.01,at=((211,440,400),to(X0)),real='standard',c=.3,conn=['FT-02'])
put('FT-02 concentrate meter',ft110(),(244.5,440,400),None,'FT-02','Water inlet',['CV-01'])
G['CV-01']=val('CV-01',(298,440,400),'x',['FT-02'],180); ad('CV-01',(332.4,440,400),X0,['L-03 concentrate'])
TT('L-03 concentrate',[(341,440,400),(384,440,400),(384,440,500),(384,110,500),(423,40,500),(423,40,366)],12.7,'tube',['CV-01','static mixer','CK-C'],9.5,18)
put('CK-C check valve',[S(fuse([rev([(0,-32),(11.5,-32,1.2),(11.5,-14,.6),(9.8,-13),(9.8,13),(11.5,14,.6),(11.5,32,1.2),(0,32)]),ngon(22,6,12,both=True).translated(V(0,0,-6))]).cut([cyl(6.4,80,(0,0,-40))]),'ppw',.03),S(rev([(9.9,8,.1),(10.6,8,.2),(10.6,10,.2),(9.9,10,.1)]),'red',.001)],(384,290,500),to((0,-1,0)),'CK-C','Fittings',['CV-01','L-03 concentrate'],real='stand-in')
TT('L-11 water to mixing tank a',[(191,PY+11,p2),(191,372,p2),(247,372,p2)],12.7,'tubeb',['P-02','FV-01'],9.5,20); G['FV-01']=val('FV-01',(290,372,p2),'x'); ad('FV-01',(255.6,372,p2),(-1,0,0),['L-11 water to mixing tank a']); el('FV-01',(324.4,372,p2),X0,Z0_,['L-11 water to mixing tank b'])
TT('L-11 water to mixing tank b',[(341,372,p2+9),(341,372,590),(440,372,590),(440,372,ZM+219)],12.7,'tubeb',['FV-01','TK-M'],9.5,15)
TT('L-10 dilution water a',[(191,PY-11,p2),(191,118,p2),(191,118,421)],12.7,'tubeb',['P-02','FT-03'],9.5,12)
put('FT-03 water meter',ft110()[:2],(191,118,384),rot2((0,1,0),(0,0,1)) if 0 else R('y',90).multiply(R('x',90)),'FT-03','Water inlet')
for z,d in((400,Z0_),(368,(0,0,-1))): A('FT-03 coupling',coupler(11.2,6.4,28,20).cut(cyl(8.6,12.5,(0,0,-1))),'ppw','FT-03','Water inlet',.01,at=((191,118,z),to(d)),conn=['L-10 dilution water','L-10 dilution water a'],real='standard',c=.3)
TT('L-10 dilution water',[(191,118,349),(191,118,322),(191,64,322),(191,40,340),(398,40,340)],12.7,'tubeb',['FT-03','static mixer'],9.5,15)
A('CV-F injection check valve',chkv(),'red','L-DF fine acid to dilution water','Fittings',.01,at=((258,40,347),App.Rotation()),conn=['L-10 dilution water','L-DU pH up to dilution water'],real='stand-in',c=0)
A('CV-U injection check valve',chkv(),'blue','L-DU pH up to dilution water','Fittings',.01,at=((274,40,347),R('x',0)),conn=['L-10 dilution water'],real='stand-in',c=0)
# ---------------------------------------------------------------- static mixer with visible helical elements
zm=ZS+29
MT=423   # inlet tee of the mixer
@cached
def helix_el(n=6,L=22,w=6.1,t=.75):
    o=[]
    for i in range(n):
        ws=[]
        for k in range(7):
            q=poly([(-w,-t),(w,-t),(w,t),(-w,t)]); q.rotate(V(0,0,0),V(0,0,1),(90 if i%2 else 0)+(1 if i%2==0 else -1)*180*k/6); q.translate(V(0,0,i*L+k*L/6)); ws.append(q)
        o.append(Part.makeLoft(ws,True,False))
    return Part.makeCompound(o)
A('MX-03 inlet tee',T(fuse(tee(10.6,6.4,22)),MT,40,zm,App.Rotation()),'ppw','static mixer','Outlet check',.03,real='standard',c=.3,conn=['L-10 dilution water','L-03 concentrate'])
put('MX-03 static mixer, 6.5 in',[S(cyl(8.57,145,(0,0,10)).cut(cyl(6.25,300,(0,0,-1))),'acr',.045),S(T(helix_el(),0,0,16),'orange',.015)]+[S(T(npt('3/8',10),0,0,z,R('x',q)).cut(cyl(6.25,40,(0,0,z-20))),'tube',.003,cyl(8.6,9.8,(0,0,0 if z<20 else 155.2)).cut(cyl(6.25,300,(0,0,-1)))) for z,q in((10,180),(155,0))]+[S(rev([(8.6,z,.4),(10.2,z,1),(10.2,z+16,1),(8.6,z+16,.4)]).cut(knurl(10.6,18,18,.7,z-1)),'pvc',.01) for z in(12,137)],(MT+12,40,zm),to(X0),'static mixer','Outlet check',real='stand-in')
# ---------------------------------------------------------------- acrylic cells and probes
def cell(n,x0,x1,y0,y1,ports,sys_,feet):
    zb,zt=ZS+4,ZS+56; yc=(y0+y1)/2; b=T(stp('203' if n[0]=='F' else '204'),x0,y0,zb)
    for x in(x0+8,x1-8):
        for y in(y0+8,y1-8): scr(x,y,ZS-3,(0,0,-1),['Tank shelf',n+' foot'],sys_,False,L=12,dep=7)
    A(n,b,'acr',sys_,'Outlet check' if sys_=='OC-01' else 'Sensors',c=0,conn=['static mixer'] if sys_=='OC-01' else ())
    for x in feet: 
        A(n+' foot',rb(x-9,x+9,y0+3,y1-3,ZS,zb,3,.8),'pp',sys_,'Sensors')
    for x,k in ports: put('%s %s'%(n[:5],'pH probe' if k=='ph' else 'EC probe'),ph_probe('blue') if k=='ph' else ec_probe(),(x,yc,zt if k=='ph' else ZS+101),None,sys_,'Sensors')
cell('FC-01 batch flow cell',208,398,52,110,[(238,'ph'),(303,'ph'),(368,'ec')],'FC-01',(222,384)); cell('OC-01 outlet check cell',604,716,13,67,[(634,'ph'),(688,'ec')],'OC-01',(618,702))
for n_,t_,x,y in(('AT-01A','AT-01A pH',238,52),('AT-01B','AT-01B pH',303,52),('AT-02','AT-02 EC',368,52),('AT-03','AT-03 pH',634,13),('AT-04','AT-04 EC',688,13)): put('Tag '+n_,tag(t_,46,9),(x,y,ZS+13.5),to((0,-1,0)),'FC-01' if y>20 else 'OC-01','Labels')
@cached
def stub(r,b,L): return fuse(ngon(r*2-1,6,L*.45,both=True),rev([(0,L*.4),(r*.9,L*.4),(r*.9,L,.8),(0,L)]),cyl(7.8,4,(0,0,-3.8))).cut(cyl(b,L+9,(0,0,-6)))
A('OC-01 inlet fitting',stub(12,6.4,14),'ppw','OC-01','Outlet check',.02,at=((604,40,zm),to((-1,0,0))),conn=['static mixer'],real='stand-in',c=.3); A('OC-01 outlet fitting',stub(11,6.4,20),'ppw','OC-01','Outlet check',.02,at=((716,40,zm),to(X0)),conn=['L-12 outlet to series valve'],real='stand-in',c=.3)
A('FC-01 inlet elbow',T(elbow(8.6,4.85,17),190,81,zm,App.Rotation()),'ppw','FC-01','Fittings',.02,real='standard',c=.3); A('FC-01 inlet nut',T(stub(9.5,4.85,6),208,81,zm,to((-1,0,0))),'ppw','FC-01','Fittings',.01,real='standard',c=.3) if 0 else None
A('FC-01 outlet fitting',stub(8.8,4.85,9),'ppw','FC-01','Fittings',.02,at=((398,81,zm),to(X0)),real='standard',c=.3)
TT('L-06 cell feed',[(190,81,zm+8),(190,84,400),(177,100,430),(177,165,520),(RX-4,165,572)],9.5,'tube',['FC-01','L-04 recirculation','P-02','MX-01'],6.35,14); TT('L-06 cell return',[(403,81,zm),(421,81,zm),(421,81,560),(440,140,590),(465,140,590),(465,140,ZM+202)],9.5,'tube',['FC-01','TK-M'],6.35,12)
TT('L-12 outlet to series valve',[(725,40,zm),(749.5,33,zm),(749.5,33,600),(867,33,600),(867,490,600),(867,490,467)],12.7,'tube',['OC-01','divider','SV-01'],9.5,14)
# ================================================================ outlet valves on their manifold
@cached
def dnip(z,r_): return fuse([cyl(r_,5.1),T(npt(z,11),0,0,4.9),T(npt(z,11),0,0,.2,R('x',180))]).cut(cyl(6.2 if z=='1/2' else 5,40,(0,0,-20)))
MR=App.Rotation(V(0,0,1),-90)
for nm,z,n_ in(('lower',ZL,'202'),('upper',ZU,'208')):
    A('MF-01 %s manifold'%nm,bar(n_,470),'pvc','MF-01','Outlets',.72,at=((742.5,515,z-20),MR),c=.3,real='custom')
    for y in(70,175,280,385,490): sz='3/8' if (z,y)==(ZU,490) else '1/2'; A('Manifold nipple',dnip(sz,8.4 if sz=='3/8' else 10.4),'pvc','MF-01','Outlets',.01,chk=cyl(8.4,5.1),at=((XMF,y,z),to(X0)),c=0,real='standard')
    for y,d_ in((45,-1),(515,1)): A('Manifold end plug',rev([(0,-14),(8.95,-14,.6),(8.95,-.4,.5),(0,-.4)]).cut(ngon(8,6,6,False).translated(V(0,0,-5.5))),'pp','MF-01','Outlets',.005,at=((756,y,z),to((0,d_,0))),c=0,real='standard')
    for y in(227.5,437.5):
        for dz in(-14,14):
            put('Screw M6x45',[S(bhs(6,45),'ss',.011,cyl(5.3,3.3))],(XMF,y,z+dz),to(X0),'MF-01','Hardware',['divider'],real='standard'); put('Nut M6',[S(nut(6),'ss',.002,cyl(5.7,5.2))],(XV,y,z+dz),to((-1,0,0)),'MF-01','Hardware',['divider'],real='standard'); drill(['Bay divider'],cyl(3.3,9,(XV-3,y,z+dz),'x'))
            put('Spacer 2.5 mm',[S(rev([(3.4,0,.2),(6,0,.4),(6,2.5,.4),(3.4,2.5,.2)]),'pp',.001)],(XV+3,y,z+dz),to(X0),'MF-01','Hardware',['divider'],real='custom')
A('MF-01 jumper',cyl(7.2,ZU-ZL-14,(XM,332.5,ZL+7)),'pvc','MF-01','Outlets',.03,c=.4)
for z,s in((ZL+20,1),(ZU-20,-1)): A('Jumper union',T(ngon(24,6,11,both=True),XM,332.5,z,to((0,0,s))),'pvc','MF-01','Outlets',.02,c=0,real='stand-in')
put('PT-01 pressure switch',[S(fuse(ngon(22.2,6,10,both=True),cyl(10.2,9,(0,0,9))),'ss',.06),S(rev([(0,17.5),(11,17.5,.4),(11,38,1.5),(7,45.7,2),(0,45.7)]),'pp',.02),S(tube([(0,0,45),(0,0,56),(0,16,64)],5.2,0,7),'cable',.004)],(XM,122.5,ZU+20.1),None,'MF-01','Sensors',real='replica')
for i,(z,y) in enumerate(ZP):
    tg='ZV-%d'%(i+1); put(tg+' motor ball valve',MBV,(XVM,y,z),None,tg,'Valves',['MF-01'],real='stand-in'); G[tg]=V(XVM+36,y,z+50); put(tg+' push-fit adaptor',JGS2,(XVM+31.75,y,z),to(X0),tg,'Fittings',(),real='standard'); put(tg+' outlet bulkhead',jgb('blue' if i!=4 else 'redm'),(X9+3,y,z),to(X0),tg,'Outlets',['outlet panel'],real='stand-in')
    A(tg+' tube',cyl(6.35,17,(XVL+61,y,z),'x').cut(cyl(4.75,20,(XVL+60,y,z),'x')) if 0 else cyl(6.3,42,(XVL+42,y,z),'x').cut(cyl(4.75,46,(XVL+40,y,z),'x')),'tube',tg,'Outlets',.003,real='standard')
    put(tg+' tag',tag(tg if i!=4 else 'DV-01',30,10),(XVM,y-30.5,z+52),to((0,-1,0)),tg,'Labels')
G['SV-01']=val('SV-01',(XVL,490,ZU),'x',['MF-01'],0,1); el('SV-01',(XVL+34.4,490,ZU),X0,Z0_,['L-12 outlet to series valve'])
WX=262;VZ=890;G['WV-01']=mbv('WV-01',(WX+10,34,488),R('z',180)); put('WV-01 tag',tag('WV-01',30,9.4),(WX+10,34-30.5,488+61.3),to((0,-1,0)),'WV-01','Labels')
# ================================================================ water wand
A('WT tee',T(tee(10.6,6.4,20),226,40,340,App.Rotation()),'ppw','wand line','Water wand',.03,conn=['L-10 dilution water','L-14 wand feed'],real='standard',c=.3)
TT('L-14 wand feed',[(226,40,351),(226,40,385),(320.35,34,440),(320.35,34,480)],12.7,'tubeb',['wand line','WV-01'],9.5,16); put('WV-01 push-fit elbow',JGE2,(WX+41.75,34,488),rot2(X0,(0,0,-1)),'WV-01','Fittings',['L-14 wand feed'],real='standard')
@cached
def qdbody(): return fuse([T(npt('3/8',11),0,0,0,R('x',180)),cyl(8.4,28,(0,0,-.2)),rev([(0,27),(12.6,27,1),(12.6,33,1),(11,34.5,.5),(11,38,.5),(13.2,39.5,1),(13.2,50,1.6),(10,54,1),(0,54)]).cut(knurl(13.6,9,24,.8,40.5))]).cut(cyl(4.8,80,(0,0,-15)))
put('WV-01 push-fit adaptor',JGS2,(WX-21.75,34,488),to((-1,0,0)),'WV-01','Fittings',['L-14 wand riser'],real='standard')
TT('L-14 wand riser',[(WX-31,34,488),(182,34,488),(182,34,790),(208,50,838),(208,50,868)],12.7,'tubeb',['WV-01','VB-W'],9.5,16)
def vbw(): return [S(fuse([ngon(22,6,9,both=True),cyl(10.4,18,(0,0,8)),rev([(0,12),(13,12,2),(14.6,18,1.5),(14.6,30,1.5),(12.6,32,.5),(0,32)]),cyl(10.6,14.4,(0,0,21),'x',-1),T(ngon(22,6,5,both=True),-9.6,0,21,to((-1,0,0)))]).cut([cyl(6.4,24,(0,0,-1)),cyl(8.2,16,(0,0,21),'x',-1)]),'brass',.16,fuse(cyl(12.6,9),cyl(14.8,24,(0,0,8)),cyl(12.6,14.4,(0,0,21),'x',-1))),S(rev([(0,32),(13.6,32,.4),(15.4,34,1),(15.4,41,2),(10,45,3),(0,45)]).cut([T(rb(-1.6,1.6,12,20,35,40,1.2,0),rot=R('z',i*45)) for i in range(8)]),'chrome',.05,cyl(15.4,13,(0,0,32)))]
put('VB-W vacuum breaker',vbw(),(208,50,VZ-21),None,'VB-W','Water wand',['CV-W','WV-01'],real='stand-in')
put('CV-W check valve and coupler',[S(qdbody(),'ss',.10,fuse(cyl(8.5,40,(0,0,-11)),cyl(13.2,28,(0,0,26))))]+[S(T(nut(16.8,False,24,5,1.5),0,0,z),'ss',.01,cyl(13.8,5,(0,0,z)).cut(cyl(8.6,7,(0,0,z-1)))) for z in(18.55,26.65-0)][:1],(193.6,50,VZ),to((-1,0,0)),'CV-W','Water wand',['VB-W','plate','hose'],real='stand-in')
WZ=664
def hose():
    r=25;pp=11.4;n=7; pts=[(140,50,VZ),(131,50,VZ-3),(124,58,VZ-28),(123,60,VZ-70),(123,60,450),(120,42,400),(120,40,372)]
    pts+=[(95+r*math.cos(2*math.pi*i/12),40+r*math.sin(2*math.pi*i/12),339.2-pp*i/12) for i in range(0,12*n+1)]
    pts+=[(112,40,252),(100,40,250),(95,40,262),(95,40,330),(94,40,385),(80,40,440),(75,40,500),(75,40,WZ-5)]
    return tube(pts,11,0,22)
A('Wand hose, 1.5 m',hose(),'tubeb','hose','Water wand',.25,conn=['CV-W','wand'],real='stand-in',c=0)
@cached
def wandg():
    g=rev([(0,0),(11,0,1),(11,12,1),(9.5,15,1),(12.5,28,8),(13,60,30),(11.5,100,8),(9,108,2),(0,108)]); return fuse(g,rb(6,14.5,-6,6,20,88,3,1.5)).cut([rev([(12.4,34+7*i),(16,34+7*i),(16,36+7*i),(12.4,36+7*i)]) for i in range(0)] or cyl(4,130,(0,0,-1)))
put('Wand',[S(wandg(),'dark',.10),S(T(ext([(0,0,2),(6,4,2),(7,48,2),(3,54,2),(0,50,2)],9,1.2),13,4.5,28,R('x',90)),'blue',.01),S(rev([(4.6,106,.3),(7,106,.3),(7,306,.3),(4.6,306,.3)]),'ss',.09),S(rev([(0,300),(9,300,1),(9,312,2),(13,335,3),(13,346,1.5),(0,346)]).cut([cyl(.7,8,(5*math.cos(t),5*math.sin(t),340)) for t in[i*math.pi/3 for i in range(6)]]),'dark',.04),S(rev([(0,-10),(8.5,-10,.6),(8.5,2,.6),(0,2)]).cut(knurl(8.9,9,16,.6,-9)),'ss',.03)],(75,40,WZ),R('z',-90),'wand','Water wand',['hose'],real='stand-in')
put('Wand trigger valve, closes by spring',[S(fuse(T(ngon(23,6,14,both=True),0,0,93),rev([(5,106.5),(9.5,106.5),(9.5,114,.8),(5,114)])).cut(cyl(4.7,40,(0,0,90))),'brass',.07,cyl(13.2,21,(0,0,93)).cut(cyl(4.7,40,(0,0,90)))),S(fuse(cyl(1.6,16,(14.5,-8,77),'y'),*[cyl(2.8,1.4,(14.5,y,77),'y') for y in(-8.6,7.2)]),'ss',.004)],(75,40,WZ),R('z',-90),'wand','Water wand',['hose'],real='stand-in')
put('Wand clip',[S(rev([(7.1,0,.8),(10.5,0,1),(10.5,12,1),(7.1,12,.8)]).cut(rb(-20,-4,-5.6,5.6,-1,13,1,0)),'pp',.01),S(rb(9.4,92,-6,6,0,12,2,1.5),'ss',.03),S(rb(89,92,-13,13,-12,24,3,.8,'x'),'ss',.02)],(75,40,WZ+138),None,'wand','Water wand',['plate'],real='custom')
for z in(WZ+131,WZ+157): scr(164,40,z,(-1,0,0),['Enclosure mounting plate'],'wand',False,L=12,conn=['plate','frame'],thr=6)
# ================================================================ air pump
AP=[S(rb(-60,60,-25,25,0,56,10,5,'x').cut([rb(-48+i*12,-43+i*12,-30,30,52.5,60,1.5,0) for i in range(9)]),'dark',.5),S(fuse(ngon(12,6,4),T(barb(5,10),0,0,3.5)),'ppw',.01) if 0 else S(T(fuse(ngon(12,6,4),T(barb(5,10,2),0,0,3.5)),-60,0,14,to((-1,0,0))),'ppw',.01)]+[S(rev([(0,-6),(6,-6,1),(7.5,.5,1),(0,.5)]),'rubber',.004) if 0 else S(T(rev([(0,0),(7,0,1),(5.5,6,1),(0,6)]),x,25,z,R('x',-90)),'rubber',.004) for x in(-45,45) for z in(12,44)]
put('AP-01 air pump',AP,(548,507,596),None,'AP-01','Aeration',real='stand-in')
for n,x in((3,614),(2,674)): put('AP-0%d air pump'%n,AP,(x,507,590),rot2((1,0,0),(0,0,-1)),'AP-0%d'%n,'Aeration',real='stand-in')
A('AP-02 and AP-03 bracket',rb(616,732,538,540,535,ZC-25,4,.7,'y'),'ss','AP-02','Aeration',.12,conn=['frame','AP-03'])
TT('L-A3 air to stock A',[(628,507,652),(628,507,668),(628,489,686),(628,489,962),(319,489,962),(319,430,962),(319,430,946)],6,'sil',['AP-03','TK-A'],4,7)
TT('L-A2 air to stock C',[(688,507,652),(688,507,668),(688,478,690),(688,478,962),(683,472,962),(683,430,962),(683,430,946)],6,'sil',['AP-02','TK-C'],4,7)
A('L-A2 tee',fuse([cyl(3.9,14,(0,0,-7)),T(barb(4,9,2),-3,0,0,to((-1,0,0))),T(ngon(9,6,4,both=True),0,0,-2)]).cut(cyl(3.02,20,(0,0,-10))),'ppw','L-A2 air to stock C','Aeration',.004,at=((688,478,930),App.Rotation()),conn=['L-A2 air to stock B'],real='stand-in')
TT('L-A2 air to stock B',[(681,478,930),(501,478,930),(501,478,962),(501,430,962),(501,430,946)],6,'sil',['L-A2 air to stock C','TK-B'],4,7)
for x,y in((628,489),(688,478)): drill(['Tank cradle plate'],cyl(5.6,9,(x,y,ZC-3))); A('Air tube grommet',rev([(3.05,-1.6,.3),(8,-1.6,.5),(8,-.05,.3),(5.5,-.05,.1),(5.5,3.05,.1),(8,3.05,.3),(8,4.6,.5),(3.05,4.6,.3)]),'rubber','frame','Hardware',at=((x,y,ZC),App.Rotation()),conn=['L-A3 air to stock A','L-A2 air to stock C'],real='stand-in')
for n,x in zip('ABC',XT):
    A('Air inlet and check valve '+n,fuse([T(ngon(17,6,5,both=True),0,0,.1),cyl(4.6,16,(0,0,-15)),T(chkv(),0,0,7.4),cyl(5,5,(0,0,4))]).cut([cyl(1.6,60,(0,0,-30))]),COL[n],'TK-'+n,'Aeration',.02,at=((x+40,430,ZTK+285),App.Rotation()),real='stand-in',c=0)
    TT('Air drop tube '+n,[(x+40,430,ZTK+271),(x+40,430,ZTK+170),(x+40,404,ZTK+104)],6,'sil',['TK-'+n],4,14); A('Air stone '+n,T(rev([(0,0),(8,0,2.5),(8,24,2.5),(0,24)]),x+40,393.5,ZTK+80,to((0,.366,.93))),'greyl','TK-'+n,'Aeration',.01,c=0,real='stand-in')
for n,x,sy in((1,585,'AP-01'),(3,614+40,'AP-03'),(2,674+40,'AP-02')): pass
TT('L-13 air',[(480,507,610),(470,507,610),(470,440,600),(470,430,ZM+202)],8,'sil',['AP-01','TK-M'],5,10); A('AP-01 bracket',rb(488,608,538,540,585,ZC-25,4,.7,'y'),'ss','AP-01','Aeration',.1,conn=['frame'])
# ================================================================ rail brackets for the dry boxes and manifold
for x in(230,690):
    A('DB-01 hanger',rb(x-15,x+15,64,90,PZ+60,ZC,3,.5).cut(rb(x-13,x+13,50,100,PZ+62.5,ZC-2.5,1.5,0,'y')),'ss','DB-01','Dosing pumps',conn=['frame'])
    A('MX-01 hanger',fuse(rev([(12.55,-7,.4),(15.5,-7,1),(15.5,7,1),(12.55,7,.4)]),rb(-5,5,14,20.5,-7,7,1,.5)).cut(cyl(12.55,20,(0,0,-10))),'pp','MX-01','Hardware',.01,at=((x+25,165,580),rot2((1,0,0),(0,1,0))),conn=['DB-01'],real='stand-in') if 0 else None
    scr(x,77,ZC+3,(0,0,1),['Tank cradle plate','DB-01 hanger'],'DB-01',False,L=12,conn=['frame'],thr=5.5)
for y in(150,430):
    scr(795,y,ZC+3,(0,0,1),['Cartridge shelf','DB-02 hanger'],'DB-02',False,L=12,conn=['frame'],thr=5.5)
    A('DB-02 hanger',rb(785,815,y-15,y+15,PZ+54,ZC,3,.5).cut(rb(770,830,y-13,y+13,PZ+56.5,ZC-2.5,1.5,0,'x')),'ss','DB-02','Dosing pumps',conn=['frame'])
# ================================================================ power supply, Mean Well GST360A24-C6P
PS01=os.environ.get('PS01','HEP')   # HEP: sealed supply Mean Well HEP-480-24A (26 December 2026, not chosen by the owner). PS01=GST puts the plain adapter GST360A24 back
if PS01=='GST':
    put('PS-01 adapter GST360A24',psu(),(92,172,191.5),None,'PS-01','Power'); 
    A('PS-01 tray',shell(24,166,165,398,184,204,2,7,2,'z','+').cut([rb(60,124,y,y+14,180,190,6,0) for y in(200,240,280,320,350)]),'white','PS-01','Power',conn=['plate'])
    for y in(200,360): A('PS-01 foot pad',rb(50,134,y-8,y+8,186,191.5,3,.8),'rubber','PS-01','Power',.01)
    for y in(230,330): A('PS-01 strap',rb(41.8,142.2,y-9,y+9,186,239.6,11,.4,'y').cut(rb(43.9,140.1,y-20,y+20,188,238.2,9.2,0,'y')),'rubber','PS-01','Power',.01,c=0,conn=['PS-01'])
    for y in(192,372): A('PS-01 tray spacer',rev([(0,0),(7,0,.6),(7,10,.6),(0,10)]),'pp','PS-01','Power',at=((32.5,y,174),App.Rotation()),conn=['frame'],c=0)
    A('PS-01 lead',tube([(92,411,213.5),(92,436,213.5),(92,440,240),(92,440,346)],8.2,0,14),'cable','PS-01','Power',.08,c=0,conn=['EN-01'],real='replica')
    A('IEC plug',fuse(rb(-13.2,13.2,-26,0,-10.5,10.5,3.3,1.5,'y'),rb(-10,10,-36,-24,-8,8,4,2,'y'),T(rev([(0,0),(6.5,0,.6),(5,14,.8),(0,14)]),0,-35.5,0,R('x',90))),'pp','PS-01','Power',.06,at=((92,171.9,214.5),App.Rotation()),real='standard',c=0)
    crd=[(92,128,214.5),(92,116,217),(92,110,240)]
    def cord():
        R0=34; pts=[(92,123,214.5),(95,115,217)]+[(92+R0*math.sin(math.pi*i/6),108-i*8.4/12,264-R0*math.cos(math.pi*i/6)) for i in range(2,37)]+[(116,82.5,228),(140,90,226),(148,108,226),(148,122,240)]; return tube(pts,7.8,0,30)
    A('Mains cord, coiled',cord(),'cable','PS-01','Power',.25,c=0,real='stand-in')
    put('Wall plug',[S(fuse(rb(-13,13,-10,10,4,34,5,2),rev([(0,-6),(5.6,-6,.6),(7.5,5,.8),(0,5)])),'pp',.03),S(fuse(rb(-7.1,-5.6,-3.2,3.2,33,50,.6,.4),rb(5.6,7.1,-3.2,3.2,33,50,.6,.4),rev([(0,33),(2.4,33),(2.4,54,1.6),(0,54)]).translated(V(0,6,0))),'brass',.01)],(148,122,246),None,'PS-01','Power',real='standard')
    put('Cord hook',[S(tube([(0,0,0),(-44,0,0),(-50,0,14)],6,0,7),'zinc',.03),S(T(rev([(0,0),(11,0,.5),(11,2.5,.8),(0,2.5)]),0,0,0,to((-1,0,0))),'zinc',.01)],(167,96,291),None,'PS-01','Power',['plate'],real='stand-in')
else:
    # case 262 x 125 x 43.8 and hole places from the maker's drawing (case 251): body 235.2, flange 13.4 at each end, slots 8.9 from the end, 78 apart. Lead diameters are estimated
    def hep():
        b=rb(-62.5,62.5,13.4,248.6,2,43.8,4,1,'y').cut([rb(-55+i*7.4,-51.6+i*7.4,0,262,41.6,50,0,0) for i in range(9)]+[rb(sx*62.5-2,sx*62.5+2,0,262,10+i*7,13.4+i*7,0,0) for sx in(-1,1) for i in range(4)])
        f=rb(-54,54,0,262,0,3,2,.4).cut([fuse(cyl(2.25,9,(x,y,-2)),box(x-2.25,x+2.25,min(y,e),max(y,e),-2,7)) for x in(-39,39) for y,e in((8.9,-5),(253.1,267))]+[rb(-5,5,y-2.25,y+2.25,-2,7,2.2,0) for y in(6.7,255.3)])
        return [S(b.fuse(f),'silver',2.75),S(fuse([rev([(0,0),(8,0,1),(7,9,1.5),(0,9)]).transformed(App.Placement(V(x,y,22),R('x',q)).toMatrix()) for x,y,q in((27.5,13.6,90),(10,248.4,-90),(27.5,248.4,-90))]),'rubber',.03),S(rb(-30,56,60,200,43.7,43.95,2,0),'labelw',0)]
    put('PS-01 supply HEP-480-24A',hep(),(92.5,142,192),None,'PS-01','Power')
    A('PS-01 tray',shell(24,166,138,408,184,194,2,5,1.6,'z','+').cut([rb(44,141,y,y+14,180,190,6,0) for y in(170,200,230,300,330,360)]),'white','PS-01','Power',conn=['plate'])
    for y in(192,372): A('PS-01 tray spacer',rev([(0,0),(7,0,.6),(7,10,.6),(0,10)]),'pp','PS-01','Power',at=((32.5,y,174),App.Rotation()),conn=['frame'],c=0)
    for x in(53.5,131.5):
        for y in(150.9,395.1): A('PS-01 foot',rev([(2.3,0),(6,0,.4),(6,6,.4),(2.3,6)]),'al','PS-01','Power',at=((x,y,186),App.Rotation()),c=0); scr(x,y,195,(0,0,1),['PS-01 tray'],'PS-01',False,d=4,L=16,thr=11)
    A('PS-01 lead',tube([(120,398,214),(120,425,216),(92,440,240),(92,440,346)],8.9,0,14),'cable','PS-01','Power',.04,c=0,conn=['EN-01'],real='replica'); A('PS-01 lead',tube([(102.5,398,214),(102.5,405,214),(92,405,234),(92,405,346)],8.9,0,8),'cable','PS-01','Power',.04,c=0,conn=['EN-01'],real='replica')
    A('PS-01 mains lead',tube([(120,147,214),(121,136,211),(140,116,192),(150,102,190),(146,92,190),(127,92,190)],9.6,0,10),'cable','PS-01','Power',.04,c=0,real='replica')
    box_=rb(26,106,77,108,178,250,4,1.2,'y').cut([rb(25,107,82.6,83.2,177,251,0,0).cut(rb(26.6,105.4,82,84,178.6,249.4,3.5,0,'y'))]+[cyl(2.6,2,(x,76.5,z),'y') for x in(32,100) for z in(184,244)])
    A('XB-1 mains entry box',box_,'greyl','PS-01','Power',.14,real='stand-in',c=0)
    ps=lambda c,p,q:put('Cable gland M16, mains',[S(gland(16,1.5,19,c,22,2),'pp',.01,cyl(10.9,22).cut(cyl(c/2,40,(0,0,-5))))],p,to(q),'PS-01','Power',real='standard'); ps(9.7,(106,92,190),(1,0,0)); ps(7.9,(26,92,214),(-1,0,0))
    A('Earth wire',tube([(40,107,188),(40,113,188),(36,118,182),(32.5,118,177.4)],3.2,0,4),'green','PS-01','Power',.01,c=0,real='standard'); put('Earth stud M6',[S(fuse(cyl(3,12),cyl(6.2,1.6)),'brass',.007)],(32.5,118,174.1),None,'PS-01','Hardware',['frame'],False,'standard')
    def loop():
        o=[(6,92,214),(-1,92,214),(2,112,199),(4.5,130,195),(4.5,410,195),(10.5,410,251),(10.5,122,251),(-5,122,195),(-5,410,195),(-14.5,410,251),(-14.5,122,251),(-14.5,122,195),(-14.5,364,195),(-8,364,223.7),(-2,340,223.7),(-2,314,223.7)]   # the upper strands pass left and right of the plug's blades
        return tube(o,7.8,0,24)
    A('Mains cord',loop(),'cable','PS-01','Power',.25,c=0,real='stand-in')
    for y in(150,380): A('Cord cleat',fuse(rb(-19,22,y-10,y+10,206,240,3,.6,'x'),rb(-22,-18.9,y-10,y+10,190,256,3,.6,'x')),'pp','PS-01','Power',.03,c=0,real='stand-in')
    # Leviton GSRM1 by the maker's drawing: 42.5 x 115.1 x 43.9, 66.6 with the blades, buttons on the side away from the blades
    A('Wall plug with ground-fault protection',rb(-23.25,19.25,200,304,203,245.7,5,2,'y').cut([rb(-13,9,254,278,201,204.6,3,0)]+[cyl(2.6,2,(-2+sx*16.5,y,244.2)) for sx in(-1,1) for y in(207,297)]),'yel','PS-01','Power',.2,c=0,real='replica')
    put('Wall plug blades',[S(fuse([rb(-2+q*6.35-.76,-2+q*6.35+.76,209.8,216.2,244,263.5,.5,.4) for q in(-1,1)]+[rev([(0,244),(2.4,244),(2.4,268.4,1.8),(0,268.4)]).translated(V(-2,224.9,0))]),'brass',.012)],(0,0,0),None,'PS-01','Power',real='replica')
    put('Wall plug cord nut',[S(rev([(4.1,303.9),(14,303.9,.8),(13,312,.8),(9,315.1,.6),(4.1,315.1)]).cut([box(-20,20,12.6,20,300,320),box(-20,20,-20,-12.6,300,320)]),'pp',.02)],(-2,0,223.7),to((0,1,0)),'PS-01','Power',real='replica')
    put('Wall plug screws',[S(Part.makeCompound([rev([(0,0),(2.4,0),(2.4,1,.3),(0,1)]).cut(rb(-1.9,1.9,-.35,.35,.4,2,.2,0)).translated(V(-2+sx*16.5,y,244.3)) for sx in(-1,1) for y in(207,297)]),'zinc',.004)],(0,0,0),None,'PS-01','Hardware',real='replica')
    for q,c_ in((258.5,'redm'),(271,'dark')): A('Wall plug button',rb(-11,7,q-4.6,q+5.4,201.8,204.7,2,.5),c_,'PS-01','Power',.001,c=0,real='replica')
    A('Drip cover',fuse(rb(22,167,108,396,250,251.5,2,0),rb(22,167,108,109.5,202,251.5,.5,0),rb(22,23.5,108,396,206,251.5,.5,0),rb(165.5,167,108,396,250,261,2,0,'x')),'white','PS-01','Power',conn=['plate'],c=.2)
    for y in(130,375): scr(165.5,y,256,(-1,0,0),['Drip cover','Enclosure mounting plate'],'PS-01',False,L=12,conn=['plate','frame'],thr=4.5)
    for x in(46,86): scr(x,109.5,240,(0,1,0),['Drip cover','XB-1 mains entry box'],'PS-01',False,d=4,L=8,tp=6)
    A('DV-1 divider, wand hose and cord',fuse(rb(26,167,73.5,75,176,311,3,0,'y'),rb(165.5,167,73.5,88,176,311,2,0,'x')),'white','plate','Skins',conn=['PS-01'],c=.2)
    for z in(195,292): scr(165.5,82,z,(-1,0,0),['DV-1 divider, wand hose and cord','Enclosure mounting plate'],'plate',False,L=12,conn=['PS-01','frame'],thr=4.5)
# ================================================================ control box: Schneider NSYCRN64150, 600 x 400 x 150, IP66
EY0,EY1=80,480; EZ0,EZ1=ZE,ZE+600
en=rb(11,150,EY0,EY1,EZ0,EZ1,4,1.5,'x').cut(rb(5,148.5,EY0+1.5,EY1-1.5,EZ0+1.5,EZ1-1.5,2.6,.5,'x')).fuse(rb(11,13,EY0+1,EY1-1,EZ0+1,EZ1-1,4,0,'x').cut(rb(5,20,EY0+16,EY1-16,EZ0+16,EZ1-16,6,0,'x'))); zc=ZE+455; yc_=280
en=en.cut([cyl(10.2,6,(92,440,EZ0-2)),cyl(12.7,6,(122,425,EZ0-2)),cyl(10.2,6,(122,385,EZ0-2)),rb(32,124,119,211,EZ0-3,EZ0+4,3,0),rb(34,126,EY1-4,EY1+3,855,947,3,0,'y')]); A('Enclosure',en,'greyl','EN-01','Control box',6.8,real='replica')
ESY,ESZ=395,ZE+203; QSY,QSZ=415,ZE+80; LZ=ZE+290
drr=rb(0,10.4,EY0+1,EY1-1,EZ0+1,EZ1-1,5,2.6,'x').cut(rb(1.5,20,EY0+2.5,EY1-2.5,EZ0+2.5,EZ1-2.5,3.6,1.2,'x')).cut(rb(-3,12,yc_-122.5,yc_+122.5,zc-88.5,zc+88.5,6,0,'x')).cut([cyl(47,20,(-3,ESY,ESZ),'x')]+[cyl(11.2,20,(-3,y,LZ),'x') for y in(150,205,260)]+[cyl(11.2,20,(-3,190,ESZ),'x')]+[cyl(11.2,20,(-3,112,z),'x') for z in(ZE+110,ZE+330)]+[rb(-3,20,QSY-45.4,QSY+45.4,QSZ-45.4,QSZ+45.4,6,0,'x')]+[rb(-3,20,330+i*5-1.2,330+i*5+1.2,LZ-h_,LZ+h_,1.15,0,'x') for i,h_ in((-2,7),(-1,10),(0,11),(1,10),(2,7))])
A('Enclosure door',drr,'greyl','EN-01','Control box',3.9,real='replica',c=.4); A('Enclosure door gasket',rb(8.5,11,EY0+6,EY1-6,EZ0+6,EZ1-6,5,.8,'x').cut(rb(5,20,EY0+14,EY1-14,EZ0+14,EZ1-14,4,0,'x')),'foam','EN-01','Control box',.02,c=0)
FD=rot2((-1,0,0),(0,-1,0))   # panel devices: front to -X, local x to -Y (left to right as you face it), local y up
for z in(ZE+110,ZE+330): put('Door lock, 3 mm double bar',[S(rev([(0,0),(13.5,0,.4),(13.5,2,1),(10.6,3,.6),(10.6,1),(0,1)]).fuse(cyl(3.4,1.6,(0,0,.9))).cut(box(-.0,0.01,-.01,0,0,.01)).cut(rev([(3.4,.95),(8.4,.95),(8.4,-6),(3.4,-6)]).common(cyl(20,10,(0,0,-6)))) if 0 else fuse(rev([(8.6,-14),(11,-14),(11,0),(13.5,0,.4),(13.5,2.2,1),(8.6,2.2,.6)]),cyl(8.8,2,(0,0,-14)),rb(-3.1,3.1,-2.6,2.6,-12.5,1.2,1.5,.4).cut(box(-1.5,1.5,-9,9,-9,3)) if 0 else fuse(cyl(2.2,14,(0,0,-13)),rb(-3.6,3.6,-1.1,1.1,-13,1,.8,.3))),'zinc',.05),S(fuse(rb(-8,8,-30,10,-18,-15,3,.8),cyl(5,8,(0,0,-20))),'zinc',.04)],(0,112,z),FD,'EN-01','Control box',real='stand-in')
put('HMI reTerminal DM',reterm(),(0,yc_,zc),FD,'EN-01','Control box')
A('E-stop recess cup',rev([(0,-22),(47,-22,3),(47,-.0),(53,0,.4),(53,2.4,1.4),(45,2.4,1.4),(45,-20,2),(0,-20)]).cut(cyl(11.3,9,(0,0,-25))),'yel','EN-01','Control box',at=((0,ESY,ESZ),FD),c=.4)
put('E-stop, Siemens 3SU1000-1HB20-0AA0',estop(),(20,ESY,ESZ),FD,'EN-01','Control box')
for y,f,t in((150,'lens_r','ALARM'),(205,'lens_a','CHECK'),(260,'lens_g','READY')):
    put('Lamp '+t,lamp(f),(0,y,LZ),FD,'EN-01','Control box',real='stand-in'); A('Lamp label',ftxt(t,6,.2),'ink','EN-01','Labels',0,at=((0,y,LZ-24),FD),c=0)
@cached
def qs_body(): return fuse([rb(-37.46,37.46,-37.46,37.46,-14.23,0,6,1),rev([(0,-.5),(29,-.5),(29,3.76,.8),(0,3.76)]),rb(-36,36,-36,36,-59.81,-14,5,1.5)]).cut([cyl(2.2,16,(sx*27.63,sy*27.63,-15)) for sx in(-1,1) for sy in(-1,1)]+[cyl(5.6,12,(x,s_*30,-40),'y',s_) for s_,x in((-1,14),(1,-13))])
@cached
def qs_knob(): return fuse([rev([(0,3.7),(24,3.7,1),(21,22,3),(11,26,2),(0,26)]),rb(-19,19,-5,5,22,41.76,4.4,2)])
put('QS-1 main switch',[S(qs_body(),'pp',.2),S(qs_knob(),'red',.06),S(Part.makeCompound([T(thread(9.5,1.5,14.5,0,1),x,0,-42,R('x',180)) for x in(-13,13)]),'brass',.03),S(Part.makeCompound([T(nut(9.5,False,16,6,1.5),x,0,-50) for x in(-13,13)]),'zinc',.03)]+[S(T(bhs(4,20),sx*27.63,sy*27.63,2),'ss',.002) for sx in(-1,1) for sy in(-1,1)]+[S(T(ftxt(t,5,.2),x,-34,2),'labelw',0) for t,x in(('OFF',-30),('ON',30))],(22,QSY,QSZ),FD,'EN-01','Control box',real='replica'); A('Main switch label',ftxt('MAIN SWITCH',6,.2),'ink','EN-01','Labels',0,at=((0,QSY,QSZ-54),FD),c=0)
put('H4 horn, 26 mm',[S(rev([(0,-18.4),(12,-18.4,1),(13,-14,1.5),(13,-3.2,.6),(0,-3.2)]),'dark',.02),S(rb(-19,19,-6,6,-6,-3.4,5,.6),'dark',.004),S(cyl(12.6,.8,(0,0,-3)),'rubber',.001)],(0,330,LZ),FD,'EN-01','Control box',real='stand-in')
put('Reset button',button('blue','R'),(0,190,ESZ),FD,'EN-01','Control box',real='stand-in'); A('Reset label',ftxt('RESET',6,.2),'ink','EN-01','Labels',0,at=((0,190,ESZ-24),FD),c=0)
# inside: back plate, rails, controller row, terminals, slotted ducts
A('Back panel',rb(133,136,106,454,ZE+20,ZE+580,6,.6,'x'),'zinc','EN-01','Control box',3.4,real='replica')
for y in(120,440):
    for z in(ZE+30,ZE+570): put('Panel stud nut M8',[S(nut(8),'zinc',.005,cyl(7.4,6.8)),S(fuse(T(thread(8,1.25,14,0,1),0,0,-4),cyl(3.4,10.05,(0,0,-14))),'zinc',.01,cyl(4,24,(0,0,-14)))],(133,y,z),to((-1,0,0)),'EN-01','Hardware',real='standard')
@cached
def rail(L): 
    s=ext([(-17.5,0,.3),(-13.5,0,.8),(-13.5,6.5,.8),(13.5,6.5,.8),(13.5,0,.8),(17.5,0,.3),(17.5,1,.3),(14.5,1,.4),(14.5,7.5,1.4),(-14.5,7.5,1.4),(-14.5,1,.4),(-17.5,1,.3)],L); return s
RY=342   # middle of the rows
for z,l in((ZE+518,222),(ZE+395,164),(ZE+288,224),(ZE+124.5,150)): yy=RY if l>200 else 313 if l==164 else 277; A('DIN rail 35 mm',rail(l),'zinc','EN-01','Control box',.08,at=((125.5,yy+l/2,z),rot2((0,-1,0),(0,0,1))),real='standard',c=.2)
A('DIN rail 35 mm',rail(440),'zinc','EN-01','Control box',.15,at=((125.5,155,ZE+535),rot2((0,0,-1),(0,-1,0))),real='standard',c=.2)
@cached
def opta():
    f=[(-45,0,.8),(45,0,.8),(45,34,1),(36,34,.8),(36,44,1),(26,44,.8),(26,59.5,1.5),(-26,59.5,1.5),(-26,44,.8),(-36,44,1),(-36,34,.8),(-45,34,1)]; s=ext(f,69.6,.6)   # profile x = height, y = depth
    t=[]
    for k in range(12): u=5.6+k*5.3; t+=[cyl(1.9,3,(sx*40.5,32,u),'y') for sx in(-1,1)]+[cyl(1.9,3,(sx*31,42,u),'y') for sx in(-1,1)]
    return s.cut(t+[box(-17.7,17.7,-1,7.2,-1,71)])
@cached
def optas(): return Part.makeCompound([cyl(1.6,1.4,(sx*(40.5 if q<2 else 31),32.4 if q<2 else 42.4,5.6+k*5.3),'y') for k in range(12) for q,sx in((0,-1),(1,1),(2,-1),(3,1))])
nm=['OPTA','D1608S','D1608S','D1608S','D1608S']
for i in range(5):
    z1=ZE+525-i*70; r=rot2((0,0,-1),(0,-1,0)); A('PLC-1 Arduino Opta' if i==0 else 'PLC-1.%d Opta expansion'%i,opta(),'dark','EN-01','Control box',.25,at=((125,155,z1),r),c=0,real='replica'); A('PLC terminal screws',optas(),'zinc','EN-01','Control box',.01,at=((125,155,z1),r),c=0)
    A('PLC name',ftxt(nm[i],5.5,.2),'labelw','EN-01','Labels',0,at=((125-59.5,155,z1-30),FD),c=0)
    for k in range(4): A('PLC light',cyl(1.1,.4),'lens_g','EN-01','Control box',0,at=((125-59.5,165-k*7,z1-46),FD),c=0)
def din(n,y0,w,z,d,col='greyl',h=90,real='stand-in',txt=None):
    A(n,rb(125-d,125,y0,y0+w-.4,z-h/2,z+h/2,1.5,1,'y'),col,'EN-01','Control box',.12,real=real); A(n+' face',rb(125-d-8,125-d+1,y0+1.5,y0+w-1.9,z-22,z+22,1.5,1,'x'),'dark' if col!='dark' else 'greyl','EN-01','Control box',.02,real=real)
    A(n+' screws',Part.makeCompound([cyl(1.8,.8,(125-d-.6,y0+w*(k+.5)/max(2,int(w//8)),z+s*(h/2-9)),'x') for k in range(max(2,int(w//8))) for s in(-1,1)]),'zinc','EN-01','Control box',0,c=0,real=real)
def dev(n,y0,w,z,h,front,sh,nose,col,toe=0,seat=117.9,xf=None):
    "rail device with a stepped housing: h high, front face at x=front; the shoulders at x=sh above and below a nose of the given height"
    f=xf or front; b=ext([(-h/2,0,.8),(h/2,0,.8),(h/2,seat-sh,1),(nose/2,seat-sh,.8),(nose/2,seat-front,1),(-nose/2,seat-front,1),(-nose/2,seat-sh,.8),(-h/2,seat-sh,1)],w-.4,.5); r_=rot2((0,1,0),(0,0,1))
    b=T(b,seat,y0,z,App.Rotation(App.Placement(App.Matrix(0,-1,0,0, 0,0,1,0, -1,0,0,0, 0,0,0,1)).Rotation)); A(n,fuse(b,rb(seat-.5,seat+5,y0+1,y0+w-1.4,z-24,z+24,1,.4,'x')).cut(box(seat-.01,seat+6,y0-1,y0+w+1,z-17.7,z+17.7)),col,'EN-01','Control box',.12,real='replica')
    A(n+' face',rb(front-toe,front+.6,y0+1.5,y0+w-1.9,z-(min(nose/2-3,18) if not toe else 9),z+(min(nose/2-3,18) if not toe else 9),1.5,.3,'x') if toe else rb(front-.4,front+.6,y0+1.5,y0+w-1.9,z-min(nose/2-3,18),z+min(nose/2-3,18),1.5,.3,'x'),'dark' if col!='dark' else 'greyl','EN-01','Control box',.02,real='replica')
    m=max(2,int(w//8)); A(n+' screws',Part.makeCompound([cyl(1.8,.8,(sh-.6,y0+w*(k+.5)/m,z+q*(h/2+nose/2)/2),'x') for k in range(m) for q in(-1,1)]),'zinc','EN-01','Control box',0,c=0,real='replica')
RX2=133   # the relay rail sits straight on the back panel, 7.5 mm deeper than the others
for a_ in(('CB-1 breaker',232,17.7,ZE+518,80,57.9,73.9,45,'white',7.5),('SR-1 safety relay',431.2,22.9,ZE+395,90,125.4-116,50,62,'yel',0,125.4),('WD-1 watchdog relay',407.8,23,ZE+395,90,125.4-92.1,62,62,'greyl',0,125.4),('K-3 changeover relay',250.5,30.1,ZE+395,79.2,48.8,88.7,28,'greyl'),('K-4 relay',281.1,17.4,ZE+395,67.6,50.9,89.5,28,'greyl')): dev(*a_)
pass   # TE-1, a rail unit, gave way to the sensor sleeve TT-P
@cached
def contactor():
    "Siemens 3RT2017-1BB42, 45 x 57.5 x 73 by the maker's drawing: the dark back part with its feet over and under the rail. x across, y up, z out from the rail face"
    return fuse([rb(-22.5,22.5,-24.5,24.5,.1,28,1,.4),rb(-22.5,22.5,-27.2,27.2,22,41.2,1.5,.5)]+[rb(-22.5,22.5,*sorted((sy*18.4,sy*28.75)),-5,3,1.2,.4) for sy in(-1,1)]).cut([rb(sx*22.5-1.2,sx*22.5+1.2,*sorted((sy*8,sy*13)),4,10,.5,0) for sx in(-1,1) for sy in(-1,1)])
@cached
def contfront():
    c=[cyl(3.7,6,(q*8.65,sy*18.05,63.2)) for q in range(-2,3) for sy in(-1,1)]+[rb(-13.3,-9.2,-3.9,11,60,70,.5,0),rb(-8.2,-.6,-3.9,12,60,70,.5,0),rb(.6,4.8,-3.9,11,60,70,.5,0),rb(-20.1,0,-12.1,-4.6,67.4,70,.5,0)]
    return rb(-22.5,22.5,-28.75,28.75,41,68,1.5,.8).cut(c+[rb(x0,x1,y0,y1,63,70,.4,0) for x0,x1,y0,y1 in((14.7,20,9.5,12.4),(16,19,7.4,10),(15.5,20.2,3.2,6),(15.5,20.2,-6.1,-3.4),(15.5,19,-12.7,-7.7))])
@cached
def contscr(): return Part.makeCompound([cyl(3.1,2.2).cut(fuse(rb(-2.7,2.7,-.45,.45,1.2,4,0,0),rb(-.45,.45,-2.7,2.7,1.2,4,0,0))).translated(V(q*8.65,sy*18.05,63.3)) for q in range(-2,3) for sy in(-1,1)])
for n,y0 in(('K-1',300),('K-2',345)):
    put(n+' contactor, Siemens 3RT2017-1BB42',[S(contactor(),'dark',.16),S(contfront(),'slate',.10),S(contscr(),'zinc',.02),S(fuse(rb(-7.6,-1.2,-3.3,8,61,66.4,.6,.3),rb(-12.8,-9.7,-3.3,4,61,65,.4,.2),rb(1.1,4.3,-3.3,4,61,65,.4,.2)),'pp',.002),S(T(ftxt('3RT2017-1BB42',2,.15),0,26.1,68),'labelw',0),S(rb(-19.8,-.3,-11.8,-4.9,67.4,67.6,.4,0),'labelw',0),S(T(ftxt(n.replace('-',''),4.6,.15),-10,-8.35,67.6),'ink',0)]+[S(T(ftxt(t,1.3,.12),q*8.65,sy*22.9,68),'labelw',0) for sy,v in((1,'1L1 3L2 5L3 21NC A1+'),(-1,'2T1 4T2 6T3 22NC A2-')) for q,t in zip(range(-2,3),v.split())],(118,y0+22.4,ZE+395),FD,'EN-01','Control box')
_o=rot2((0,-1,0),(0,0,1)); A('OS-1 outlet check controller',opta(),'dark','EN-01','Control box',.25,at=((125,436,ZE+518),_o),c=0,real='replica'); A('OS-1 terminal screws',optas(),'zinc','EN-01','Control box',.01,at=((125,436,ZE+518),_o),c=0)
A('OS-1 name',ftxt('OS-1',5.5,.2),'labelw','EN-01','Labels',0,at=((125-59.5,401.2,ZE+528),FD),c=0); A('OS-1 name',ftxt('OUTLET CHECK',3.6,.2),'labelw','EN-01','Labels',0,at=((125-59.5,401.2,ZE+520),FD),c=0)
for k in range(4): A('OS-1 light',cyl(1.1,.4),'lens_g','EN-01','Control box',0,at=((125-59.5,411.7-k*7,ZE+507),FD),c=0)
# input guard SP-1, upright on a rail holder
XG,YG,ZG=105,281.5,893
@cached
def gholder():
    "rail holder for an open board: shallow tray with four posts and a snap foot. x up, y across, z out; board back at z=10.5"
    o=rb(-50,50,-31,31,0,3,3,.6).cut([rb(-38+i*16,-28+i*16,-22,22,-1,5,2,.3) for i in(0,1,4)]); return fuse([o]+[T(rev([(0,2.5),(3.6,2.5),(3.6,10.5,.3),(0,10.5)]),sx*46,sy*27) for sx in(-1,1) for sy in(-1,1)]+[rb(-50,50,sy*30-1,sy*30+1,2,7,.8,.4) for sy in(-1,1)]+[rb(-27,17,-12,12,-2.5,1,2,.6)]+[rb(*sorted((q*18-5,q*21.5-5)),-12,12,-9.5,0,1.2,.4) for q in(-1,1)]).cut([cyl(1.25,7,(sx*46,sy*27,4)) for sx in(-1,1) for sy in(-1,1)])
A('SP-1 rail holder',gholder(),'dark','EN-01','Control box',.03,at=((115.5,YG,ZG),rot2((-1,0,0),(0,0,1))),c=0,real='stand-in')
brd('SP-1_input_guard','SP-1 input guard',(XG,YG,ZG),rot2((-1,0,0),(0,0,1)),(80,-61,0),'EN-01','Control box',.075)
for sx in(-1,1):
    for sy in(-1,1): put('Board screw M3x6',[S(bhs(3,6),'ss',.001,cyl(2.85,1.65))],(XG-1.52,YG+sy*27,ZG+sx*46),to((-1,0,0)),'EN-01','Hardware',(),False,'standard')
@cached
def lug():
    "M4 ring lug with an insulated sleeve; ring at 0 0, wire leaves toward -x"
    return fuse([rev([(2.2,0,.1),(4.6,0,.2),(4.6,.9,.2),(2.2,.9,.1)]),rb(-9,-3.6,-2.2,2.2,0,.9,.6,.2),T(rev([(0,0),(2.9,0,.4),(2.9,8,.5),(0,8)]),-8,0,3.1,R('y',-90))])
for t,fx,fy,x2 in(('CB-1 to SP-1, +',38,-44,88),('battery 0 V to SP-1',38,-68,94),('SP-1 to PS-02, +',115.5,-44,77),('SP-1 to PS-02, 0 V',116,-81.6,77)):
    z=ZG+fx-80; y=YG+fy+61; red='+' in t; put('Board screw M4x8',[S(bhs(4,8),'zinc',.001,cyl(3.8,2.2))],(XG-2.45,y,z),to((-1,0,0)),'EN-01','Hardware',(),False,'standard'); put('Nut M4',[S(nut(4),'zinc',.001,cyl(4,3.2))],(XG+.02,y,z),to((1,0,0)),'EN-01','Hardware',(),False,'standard')
    x0=XG-1.53-3.1; up=fx==116; sd=1 if fy>-50 else -1;   # the + output lug points sideways, clear of the choke L1
    A('Ring lug M4',lug(),'zinc','EN-01','Hardware',.002,at=((XG-1.53,y,z),rot2((-1,0,0),(0,0,1)) if up else rot2((-1,0,0),(0,-sd,0))),c=0,real='standard')
    A('Wire '+t,tube([(x0,y,z-15.9),(x0,y,z-21),(x2,y,z-32),(x2,y,ZE+440)] if up else [(x0,y+sd*15.7,z),(x0-4,y+sd*15.9,z),(x2,y+sd*15.9,z-6),(x2,y+sd*15.9,ZE+440)],4.6,0,2.5),'red' if red else 'cable','EN-01','Cables',.02,c=0,real='standard')
@cached
def dcdc():
    "Mean Well DDR-480B-24: 85.5 wide, 125.2 high, 129.2 deep. Here x = depth (front at -x), y = height, z = width"
    b=rb(-64.6,64.6,-62.6,62.6,0,85.5,1.6,1); c=[]
    for i in range(11): c+=[rb(-52+i*9,-47+i*9,s_*62.6-3,s_*62.6+3,10,76,2.4,0,'y') for s_ in(-1,1)]
    for i in range(6): c.append(rb(-50+i*17,-38+i*17,-30,30,84,90,2.5,0))
    return b.cut(c).cut([rb(-70,-58,33,57,8,78,1.5,0,'x'),rb(-70,-58,-57,-33,8,78,1.5,0,'x')])
def tblock(n,y): return S(T(fuse(rb(-n*4.4,n*4.4,-10,10,-9,1.6,1,.6)).cut([cyl(2.4,4,(-n*4.4+4.4+8.8*i,4.5,-.4)) for i in range(n)]+[rb(-n*4.4+1.4+8.8*i,-n*4.4+7.4+8.8*i,-7.5,-1.5,-4,4,.8,0) for i in range(n)]),-58.2,y,43,rot2((-1,0,0),(0,0,1))),'greyl',.02)
put('PS-02 converter Mean Well DDR-480B-24',[S(dcdc(),'silver',1.3,rb(-64.6,64.6,-62.6,62.6,0,85.5,1.6,1)),tblock(4,45),tblock(7,-45),S(T(ftxt('MEAN WELL',8,.2),64.6,6,43,rot2((1,0,0),(0,0,1))) if 0 else T(ftxt('DDR-480B-24',7,.2),0,38,85.5) ,'ink',0),S(T(ftxt('OUTPUT 24 V',5,.2),0,54,85.5),'ink',0),S(T(ftxt('INPUT',5,.2),0,-54,85.5),'ink',0),S(cyl(1.6,.8,(-65.2,20,20),'x'),'lens_g',0)],(125,277,ZE+124.5),FD,'EN-01','Control box')
put('PS-02 side bracket',[S(fuse(rb(64.8,66.8,-40,40,0,86,2,.5,'x'),rb(64.8,75,-40,40,-.0,2,2,.5)),'zinc',.12)],(125,277,ZE+124.5),FD,'EN-01','Control box',real='custom')
@cached
def fb_base(): return fuse([rb(-42.1,42.1,-93.3,93.3,0,15,5,1.5)]+[rb(sx*18-13,sx*18+13,-34+i*17,-34+i*17+12,14,24,2,.8) for i in range(6) for sx in(-1,1)]+[rb(-36,36,-90,-50,14,20,2,.8)]+[rb(*sorted((sx*3,sx*36)),67,90,14,20,2,.8) for sx in(-1,1)]).cut([q for sx in(-1,1) for sy in(-1,1) for q in(cyl(2.4,30,(sx*31.75,sy*80.4,-1)),cyl(4.6,30,(sx*31.75,sy*80.4,8)))])
# left column = Bus 1, always on: F1 to F4. Right column = Bus 2, after K1 and K2: F5 to F9 and F11. Each column has its own + stud; the 0 V bar is shared
FUSES=[(-1,0,'pink'),(-1,1,'dark'),(-1,2,'pink'),(-1,3,'dark'),(1,0,'pink'),(1,1,'pink'),(1,2,'violet'),(1,3,'violet'),(1,4,'greyl'),(1,5,'greyl')]   # 4 A pink, 1 A black, 3 A violet, 2 A gray
for sx in(-1,1):
    for sy in(-1,1): put('F-1 screw M4x12',[S(bhs(4,12),'ss',.002,cyl(3.8,2.2))],(125,408+sx*31.75,ZE+133+sy*80.4),to((-1,0,0)),'EN-01','Hardware',(),False,'standard'); drill(['Back panel'],cyl(2,6,(131,408+sx*31.75,ZE+133+sy*80.4),'x'))
put('F-1 fuse block, two groups of six, Blue Sea 5032',[S(fb_base(),'pp',.29)]+[S(rb(sx*18-9.5,sx*18+9.5,51-i*17+3.4,51-i*17+8.6,23.5,31,1.2,.7),c_,.002) for sx,i,c_ in FUSES]+[S(Part.makeCompound([T(cyl(3,1.6),-25+k*10,y_,19.8) for k in range(6) for y_ in(-57,-68)]+[T(ngon(9.5,4,4.85),x_,y_,19.8) for x_,y_ in((-19.5,78.5),(19.5,78.5),(0,-82))]),'zinc',.03),S(shell(-40,40,-46,65,15.2,38.4,1.6,5,2,'z','-'),'pc',.05)],(133,408,ZE+133),FD,'EN-01','Control box',real='replica')
tb=rb(-22.5,22.5,0,42,0,5,1,.5); tb=ext([(-24.3,0,.6),(24.3,0,.6),(24.3,20,1),(17,20,.6),(17,36.8,1.5),(-17,36.8,1.5),(-17,20,.6),(-24.3,20,1)],5.14,.35).cut([cyl(1.7,8,(s*20.6,14,2.6),'y') for s in(-1,1)])
tb=T(tb,rot=App.Rotation())
for i in range(38): A('Terminal',tb,'coil' if i in(8,9,10) else 'red' if i<4 else 'yel' if 4<=i<6 else 'greyl','EN-01','Control box',.008,at=((125,452.5-i*5.2,ZE+288),rot2((0,-1,0),(0,0,1))),c=0,real='standard')
@cached
def duct(L,w=28,h=60):
    "slotted wiring duct with rounded fingers and a snap-on cover"
    u=T(ext([(-w/2,0,1),(w/2,0,1),(w/2,14,.5),(w/2-1.6,14,.5),(w/2-1.6,1.6,.6),(-w/2+1.6,1.6,.6),(-w/2+1.6,14,.5),(-w/2,14,.5)],L,.3),rot=rot2((1,0,0),(0,1,0))); f=[]
    for k in range(int((L-6)//8)+1):
        for y in(-w/2,w/2-1.6): f.append(rb(3+k*8,7+k*8,y,y+1.6,8,h-1.2,1.2,.35,'y'))
    c=T(ext([(-w/2-1.4,h-8,.4),(-w/2-.1,h-8,.4),(-w/2-.1,h-1.3,.4),(w/2+.1,h-1.3,.4),(w/2+.1,h-8,.4),(w/2+1.4,h-8,.4),(w/2+1.4,h,1),(-w/2-1.4,h,1)],L,.3),rot=rot2((1,0,0),(0,1,0))); return fuse([u]+f+[c])
for z,y1,y0 in((ZE+457,454,232),(ZE+333,454,232),(ZE+241,366,232)): A('Slotted duct 60 x 28',duct(y1-y0),'greyl','EN-01','Control box',.09,at=((133,y1,z),rot2((-1,0,0),(0,-1,0))),c=0,real='standard')
A('Slotted duct 60 x 25',duct(312,22),'greyl','EN-01','Control box',.16,at=((133,216,ZE+545),rot2((-1,0,0),(0,0,-1))),c=0,real='standard')
A('Sun hood, slides out over the screen',rb(4,141.5,108,452,EZ1,EZ1+3,5,1),'dark','EN-01','Control box',.4); A('Sun hood pull',rb(1.5,6,250,310,EZ1-.0,EZ1+9,2,1.6),'dark','EN-01','Control box',.02)
for y in(110,450):
    for z in(ZE+40,ZE+560):
        put('Wall standoff',[S(rev([(0,0),(9,0,1),(9,17,1),(0,17)]),'ss',.03)],(150,y,z),to(X0),'EN-01','Control box',['plate'],real='custom'); put('Standoff screw M6',[S(hexb(6,10),'ss',.004,cyl(5.7,4))],(170,y,z),to(X0),'EN-01','Hardware',['plate','frame','W01 loom','W03 loom'],real='standard')
for nm_,y,d_,sw_,cb,sy in(('M25',425,25,30,13.1,'W01 loom'),('M20',385,20,24,9.6,'W03 loom')):
    put('Cable gland '+nm_,[S(T(gland(d_,1.5,sw_,cb,28,9),rot=R('x',180)),'pp',.03,fuse(cyl(sw_*.58,28,(0,0,-28)),cyl(d_/2,9)).cut(cyl(cb/2,60,(0,0,-40)))),S(T(nut(d_+.2,False,sw_,5,1.5),0,0,1.8),'pp',.008,cyl(sw_*.577,5,(0,0,1.8)).cut(cyl(d_/2+.1,6,(0,0,1))))],(122,y,EZ0),None,'EN-01','Control box',[sy],real='standard')
for y,q_,z in((430,6.6,322),(405,4.85,298),(457,4.4,329)): A('Plate grommet',rev([(q_,-2,.4),(q_+6,-2,.6),(q_+6,-.05,.3),(q_+3,-.05,.1),(q_+3,3.05,.1),(q_+6,3.05,.3),(q_+6,5,.6),(q_,5,.4)]),'rubber','plate','Hardware',at=((167,y,z),R('y',90)),conn=['W01 loom','W03 loom','probe boxes'],real='stand-in')
put('Power gland M20',[S(T(gland(20,1.5,24,9 if PS01=='HEP' else 11.2,27,9),rot=R('x',180)),'pp',.02,fuse(cyl(14,27,(0,0,-27)),cyl(10,9)))],(92,440,EZ0),None,'EN-01','Control box',['PS-01'],real='standard')
put('Rating plate',[S(rb(-34,34,-20,20,0,.6,2,.2),'al',.004),S(T(ftxt('NDM V3   24 V DC   15 A',4,.15),0,8,.6),'ink',0),S(T(ftxt('PROTOTYPE - NOT CERTIFIED',3.4,.15),0,-1,.6),'ink',0),S(T(ftxt('Serial no. 0001',3.4,.15,False),0,-10,.6),'ink',0)],(60,EY1,ZE+520) if 0 else (60,EY0,ZE+60),to((0,-1,0)),'EN-01','Labels',real='custom')
# wires you can see when the door is open
A('Supply cable to main switch',tube([(92,440,ZE+6),(92,440,ZE+17),(64,429,ZE+31),(64,429,ZE+52)],8.9 if PS01=='HEP' else 11,0,16),'cable','EN-01','Cables',.03,c=0,real='custom')
A('Supply cable to breaker',tube([(62,428,ZE+108),(62,428,ZE+128),(86,430,ZE+146),(86,430,ZE+212),(108,424,ZE+241),(108,358,ZE+241)],8.2,0,14),'cable','EN-01','Cables',.05,c=0,real='custom')
for i,col,x,z in((0,'red',69,169),(3,'ink',96,169),(4,'red',61,79),(7,'ink',96,79)):   # M3 and M4, one 10 AWG wire each for + and 0 V
    A('PS-02 wire',tube([(x,336,ZE+z+4),(x,348,ZE+z+4),(x,352 if z>100 else 361,ZE+z+16),(76+i*5,352 if z>100 else 361,ZE+206),(76+i*5,352 if z>100 else 361,ZE+231)],4.6,0,6.5),'red' if col=='red' else 'cable','EN-01','Cables',.01,c=0,real='custom')
# scale board WB-1 in a splash-proof box at the rear of the tank shelf
WX,WZ=290,316
@cached
def wbox(): return rb(-50,50,0,31,0,75,4,1.2,'y').cut(rb(-47.5,47.5,-1,28.5,2.5,72.5,3,.8,'y')).fuse([T(rev([(0,0),(3.6,0),(3.6,18,.3),(0,18)]),sx*33.5,29,37.5+sz*21,to((0,-1,0))) for sx in(-1,1) for sz in(-1,1)]+[T(rev([(0,0),(3.4,0),(3.4,27.8,.3),(0,27.8)]),sx*44.3,29,37.5+sz*31.8,to((0,-1,0))) for sx in(-1,1) for sz in(-1,1)]).cut([cyl(1.25,14,(sx*33.5,10,37.5+sz*21),'y') for sx in(-1,1) for sz in(-1,1)]+[cyl(1.25,14,(sx*44.3,0,37.5+sz*31.8),'y') for sx in(-1,1) for sz in(-1,1)]+[cyl(6.05,9,(45,16,z),'x') for z in(20,37.5,55)]+[cyl(2.1,9,(x,21.5,-1)) for x in(-30,30)])
A('WB-1 box',wbox(),'greyl','WB-1','Scale',.075,at=((WX,551,WZ),R('z',180)),c=0,real='stand-in')
A('WB-1 box lid',rb(-50,50,-4,0,0,75,4,1.4,'y').cut([cyl(1.7,9,(sx*44.3,-6,37.5+sz*31.8),'y') for sx in(-1,1) for sz in(-1,1)]+[cyl(3.1,2.6,(sx*44.3,-5,37.5+sz*31.8),'y') for sx in(-1,1) for sz in(-1,1)]),'greyl','WB-1','Scale',.03,at=((WX,551,WZ),R('z',180)),c=0,real='stand-in')
A('WB-1 box label',ftxt('WB-1  SCALES',6,.2),'ink','WB-1','Labels',0,at=((WX,555,WZ+37.5),rot2((0,1,0),(-1,0,0))),c=0)
for sx in(-1,1):
    for sz in(-1,1): put('Lid screw M3x12',[S(bhs(3,12),'ss',.001,cyl(2.85,1.65))],(WX+sx*44.3,553.4,WZ+37.5+sz*31.8),to((0,1,0)),'WB-1','Hardware',(),False,'standard'); put('Board screw M3x6',[S(bhs(3,6),'ss',.001,cyl(2.85,1.65))],(WX+sx*33.5,540+1.52,WZ+37.5+sz*21),to((0,1,0)),'WB-1','Hardware',(),False,'standard')
brd('WB-1_scale_board','WB-1 scale board',(WX,540,WZ+37.5),rot2((0,1,0),(-1,0,0)),(67.5,-55,0),'WB-1','Scale',.035)
for x in(-30,30): put('Box spacer',[S(rev([(2.1,0,.2),(5,0,.4),(5,5,.4),(2.1,5,.2)]),'ppw',.001)],(WX+x,529.5,ZS),None,'WB-1','Scale',['frame'],real='standard'); put('Box screw M4x16',[S(bhs(4,16),'ss',.002,cyl(3.8,2.2))],(WX+x,529.5,ZS-3),R('x',180),'WB-1','Hardware',['frame'],real='standard'); put('Nut M4',[S(nut(4),'ss',.001,cyl(4,3.2))],(WX+x,529.5,WZ+2.5),None,'WB-1','Hardware',['frame'],real='standard'); drill(['Tank shelf'],cyl(2.15,9,(WX+x,529.5,ZS-6)))
for z in(20,37.5,55): put('Cable gland M12',[S(gland(12,1.5,15,4.2,19,7),'pp',.006,fuse(cyl(8.2,19),cyl(6,7,(0,0,-7))))],(WX-50,535,WZ+z),to((-1,0,0)),'WB-1','Scale',real='standard')
# ================================================================ work top, lights
CUPS=(250,330,410,490,570)
A('Work top mat',fuse(rb(212,735,24,182,ZD+3,ZD+5.4,9,.5),rb(212,735,24,182,ZD+3,ZD+11,9,2).cut(rb(216,731,28,178,ZD,ZD+20,5.5,0))).cut([cyl(22.5,20,(x,60,ZD-1)) for x in CUPS]),'mat','work top','Calibration')
@cached
def ccup(): return rev([(0,-38),(20,-38,3),(22,3.6),(26,3.6,.5),(26,5.8,.9),(19.8,5.8,.9),(18.2,-36,2),(0,-36)])
for x,c,t in zip(CUPS,('red','green','yel','ppw','greyl'),('pH 4','pH 7','EC','RINSE','STORE')):
    A('Calibration cup '+t,ccup(),c,'work top','Calibration',.03,at=((x,60,ZD+2),App.Rotation()),conn=['deck'],c=.25); A('Cup label',ftxt(t,8.5,.25),'labelw','work top','Labels',0,at=((x,108,ZD+5.4),App.Rotation()),c=0)
def led(l,h=4,w=5): return [S(rb(-l/2,l/2,-w/2,w/2,0,h,1.2,.8),'silver',.004),S(rb(-l/2+2,l/2-2,-w/2+1.1,w/2-1.1,h-.6,h+.5,.8,.4),'light',.002)]
brd('LD-1_light_board','LD-1 inside light board',(200,25.5,ZC-20),rot2((0,0,-1),(1,0,0)),(30,-30,0),'lights','Lights',.032,['frame'])
@cached
def bhsp():
    "M3 x 30 button head, 18 mm of thread"
    return fuse(bhs(3,8),cyl(1.42,13.6,(0,0,-13.55)),T(thread(3,.5,17,1,0),0,0,-30))
for x,h_ in((206,20),(376,5),(714,20)):
    put('Light spacer',[S(rev([(1.65,0,.2),(3,0,.3),(3,h_,.3),(1.65,h_,.2)]),'ppw',.001)],(x,31.5,ZC-20),None,'lights','Lights',['frame'],real='standard')
    if h_==20: put('Light screw M3x30',[S(bhsp(),'ss',.002,cyl(2.85,1.65))],(x,31.5,ZC-20-1.52),R('x',180),'lights','Hardware',['frame'],real='standard'); put('Nut M3',[S(nut(3),'ss',.0005,cyl(3.2,2.4))],(x,31.5,ZC+3),None,'lights','Hardware',['frame'],real='standard'); drill(['Tank cradle plate'],cyl(1.65,9,(x,31.5,ZC-3)))
    else: put('Light screw M3x10',[S(bhs(3,10),'ss',.001,cyl(2.85,1.65))],(x,31.5,ZC-20-1.52),R('x',180),'lights','Hardware',['frame'],real='standard'); drill(['Cradle cross tube'],cyl(1.3,5,(x,31.5,ZC-16)))
RL=[]
def rlight(x,y,a):
    q=T(stp('305'),-16,-3,0); r_=R('z',a); put('Refill light',[S(q.common(box(-20,20,-5,5,-1,1.6)),'ppw',.0008),S(q.common(box(-20,20,-5,5,1.6,9)),'light',.0005)],(x,y,ZD+3),r_,'lights','Lights',['deck'],real='custom'); p_=r_.multVec(V(-13.4,0,0)); RL.append((x+p_.x,y+p_.y,a)); drill(['Top deck'],cyl(2.25,9,(x+p_.x,y+p_.y,ZD-2)))
for x in XT: rlight(x,186.9,0)
for y in YB.values(): rlight(XB-54.5,y,90)
rlight(790,227,0)
# hinged cover over the acid cap, opened with a key
A('Acid cover, key locked',shell(738,883.5,20,221,ZD+3,ZD+52,2,9,3,'z','-').cut([box(700,900,0,300,ZD-9,ZD+3.2),cyl(18.5,14,(898,40,ZD))]),'white','acid cover','Adjustment bottles',.42,conn=['deck'],c=.4)
for x in(757.5,869): put('Acid cover hinge',[S(fuse(cyl(3.2,28,(-14,0,3.4),'x'),rb(-14,14,1,9,0,1.6,1.5,.3)),'zinc',.01),S(rb(-14,14,-4.6,-2.6,2,16,1.5,.3,'y'),'zinc',.006)],(x,225.8,ZD+3),None,'acid cover','Hardware',['deck'],real='stand-in')
put('Acid cover key lock',[S(rev([(0,0),(11,0,.3),(11,2.4,1),(8,3.2,.5),(8,2.6,.2),(0,2.6)]).cut(rb(-1,1,-4,4,-1,9,.8,0)),'chrome',.02),S(T(thread(19,1,22,0,1),0,0,.1,R('x',180)),'ss',.03,cyl(9.5,22,(0,0,-22))),S(T(nut(19.2,False,24,4,1),0,0,-6.2),'zinc',.008,cyl(13,4,(0,0,-6.2)).cut(cyl(9.6,6,(0,0,-7)))),S(rb(-7,7,-20,8,-25,-22.3,4,.5),'zinc',.01)],(757,42,ZD+52),None,'acid cover','Hardware',real='stand-in')
drill(['Acid cover, key locked'],cyl(9.6,9,(757,42,ZD+46))); put('Acid cover label',[S(rb(-26,26,-26,26,0,.3,4,.1),'labelw',0),S(T(ftxt('ACID  1 N',8,.2),0,14,.3),'ink',0),S(T(ftxt('KEEP LOCKED',5.4,.2),0,0,.3),'redm',0),S(T(ftxt('EYES AND SKIN BURN',3.2,.2),0,-12,.3),'ink',0)],(823,120,ZD+52),None,'acid cover','Labels',real='custom')
# ================================================================ care cabinet
for y in(496,526):
    for z in(376,770): scr(165.2,y,z,(-1,0,0),['Care cabinet','Enclosure mounting plate'],'care cabinet',False,L=10,conn=['plate'],thr=4.8)
A('Care cabinet',shell(18,166.5,486,556,340,800,1.3,3,1.5,'x','-'),'white','care cabinet','Care cabinet',conn=['plate']); A('Care cabinet door',rb(15,17.6,485.5,556.5,339.5,800.5,4,1.1,'x'),'greyl','care cabinet','Care cabinet',.35)
for z in(480,640): A('Care cabinet shelf',rb(20,164,488,554,z,z+1.5,2,.4),'al','care cabinet','Care cabinet')
put('Care cabinet knob',[S(rev([(0,0),(11,0,.5),(7,5,2),(12,14,3),(12,18,2),(0,19)]).cut(knurl(12.6,20,18,.9,6)),'pp',.02)],(15,500,570),FD,'care cabinet','Care cabinet',real='stand-in'); put('Care cabinet label',[S(T(ftxt('CARE KIT',8,.25),rot=R('z',90)),'ink',0)],(15,524,690),FD,'care cabinet','Labels',real='custom')
for z in(400,740): put('Care cabinet hinge',[S(rev([(0,0),(3.2,0,.4),(3.2,40,.4),(0,40)]),'zinc',.02)],(17,558.6,z-20),None,'care cabinet','Care cabinet',real='stand-in')
@cached
def bufb(): return rev([(0,0),(27,0,4),(27,62,8),(14,72,3),(12.5,74),(12.5,83),(0,83)])
for i,(c,t) in enumerate((('red','pH4'),('yel','pH7'))): put('Buffer bottle '+t,[S(bufb(),'hdpe',.12),S(capk(15.5,14,27.4,4.233,1,30,.7,1.6,.6),c,.01) if 0 else S(T(rev([(0,0),(15.5,0,.4),(15.5,14,1.2),(0,14)]).cut(knurl(15.9,11,30,.7,1)),0,0,71),c,.01)],(55+i*66,520,341.6),None,'care cabinet','Care cabinet',real='stand-in')
A('Glove box',rb(30,150,494,550,482,560,3,1.5),'coil','care cabinet','Care cabinet',.35,real='stand-in'); A('Goggles and brushes',rb(35,145,496,548,642,715,14,8),'orange','care cabinet','Care cabinet',.3,real='stand-in')
# ================================================================ five probe transmitter boxes, 140 x 63 x 42 mm
@cached
def pbx_a(): return rb(0,63,14.6,42,0,140,5,1.6).cut([rb(-2,65,33,36,30,38,1,0),rb(-2,65,33,36,102,110,1,0)]).cut([cyl(3.6,9,(x,28,134)) for x in(14,48)])
@cached
def pbx_l(): return rb(0,63,0,14,0,140,5,1.6).cut([cyl(3.2,3,(x,-1,z),'y') for x in(7,56) for z in(7,133)])
def pbx(t): return [S(pbx_a(),'greyl',.14),S(pbx_l(),'greyl',.06),S(rb(.8,62.2,13.9,14.7,.8,139.2,4,0,'y'),'rubber',.003),S(Part.makeCompound([cyl(2.6,1.6,(x,.6,z),'y').cut(T(ngon(2.5,6,3,False,rc=0),x,.4,z,to((0,1,0)))) for x in(7,56) for z in(7,133)]),'zinc',.004),S(rb(10,53,-.35,.05,42,98,2,.1,'y'),'labelw',0),S(T(ftxt(t,7,.2),31.5,-.35,78,R('x',90)),'ink',0),S(T(ftxt('PROBE BOX',4,.2),31.5,-.35,64,R('x',90)),'ink',0)]+[S(T(rev([(2.55,-3,.3),(3.5,-3),(3.5,0),(5.4,0,.3),(4.6,4,.8),(2.55,4.4)]),x,28,140),'rubber',.001) for x in(14,48)]
PB=(('AT-01A',24,448),('AT-01B',100,448),('AT-02',24,500),('AT-03',100,500))
for t,x,y in PB:
    put('Probe box '+t,pbx(t),(x,y,178),None,'probe boxes','Sensors',real='stand-in'); q=(14,48) if y<500 else (22,40)
    for u,v in zip((14,48),q): A('Probe box cable',tube([(x+u,y+28,317),(x+u,y+28,329)]+([] if u==v else [(x+v,y+16,329)])+[(x+v,456,329)],5,0,9),'cable','probe boxes','Cables',.01,c=0,real='standard')
put('Probe box AT-04',pbx('AT-04'),(28,227,342),R('x',-90),'probe boxes','Sensors',real='stand-in')
for u in(14,48): A('Probe box cable',tube([(28+u,366,314),(28+u,384,314),(28+u,436,327),(28+u,456,329)],5,0,9),'cable','probe boxes','Cables',.02,c=0,real='standard')
A('W04 probe loom',tube([(36,457,329),(181,457,329),(181,466,350)],8.4,0,12),'cable','probe boxes','Cables',c=0,conn=['W03 loom','plate'],real='custom')
A('Probe box tray',shell(22,165,446,554,174,190,1.5,6,1.5,'z','+').cut([rb(40,147,y,y+8,170,180,3.9,0) for y in(462,482,512,532)]),'white','probe boxes','Sensors',conn=['frame','plate'])
for x in(30,57,106,133):
    for y in(452,504): A('Probe box pad',rb(x,x+24,y,y+34,175.5,178,4,.6),'rubber','probe boxes','Sensors',.003)
A('Probe box splash cover',fuse(rb(22,163,446,551.6,335,336.5,4,.5),rb(22,163,550.1,551.6,191,336,3,.5,'y')),'white','probe boxes','Sensors',conn=['care cabinet'])
A('Probe box shelf',fuse(rb(26,165.2,235,359,298,299.8,5,.6),rb(165.1,166.9,235,359,262,299.8,5,.6,'x')).cut([rb(100+i*12,106+i*12,247,347,290,310,2.9,0) for i in range(5)]+[rb(34+i*12,40+i*12,247,347,290,310,2.9,0) for i in range(5)]),'white','probe boxes','Sensors',conn=['plate'])
for y in(261,333): scr(165.1,y,276,(-1,0,0),['Probe box shelf','Enclosure mounting plate'],'probe boxes',False,L=12,conn=['plate'],thr=4.9)
for y in(249,339): A('Probe box strap',rb(25.8,93.4,y-6,y+6,299.8,344.4,4,.3,'y').cut(rb(27.9,91.2,y-9,y+9,290,342.3,3,0,'y')),'rubber','probe boxes','Sensors',.004,c=0)
# ================================================================ cable looms and drops
A('W01 loom',tube([(108,440,ZE+333),(112,464,ZE+333),(112,465,ZE+44),(122,425,ZE+18),(122,425,292),(136,427,272),(150,430,286),(150,430,322),(196,430,322),(196,505,322),(183,515,366),(183,515,700),(725,517,700),(752,517,700),(752,517,575),(840,517,575)],13,0,18),'cable','W01 loom','Cables',c=0,conn=['plate','EN-01','divider'],real='custom')
A('W03 loom',tube([(95,352,ZE+241),(95,396,ZE+241),(88.6,400,ZE+205),(88.6,392,ZE+34),(122,385,ZE+16),(122,385,285),(135,394,264),(149,405,274),(149,405,298),(181,405,298),(181,480,298),(181,480,691),(181,155,691),(181,155,598),(181,85,598),(181,85,585)],9.5,0,14),'cable','W03 loom','Cables',c=0,conn=['W01 loom'],real='custom'); A('W02 valve loom',tube([(845,60,575),(845,517,575)],10,0,10),'cable','W02 loom','Cables',c=0,conn=['W01 loom'],real='custom')
def wire(n,pts,sys_,conn,od=5): A(n,tube(pts,od,0,9),'cable',sys_,'Cables',.01,c=0,conn=conn,real='standard')
for i,(z,y) in enumerate(ZP):
    g=G['ZV-%d'%(i+1)]; s=1 if y<400 else -1
    if z==ZL: wire('Cable ZV-%d'%(i+1),[(g.x,g.y,g.z),(XVL+44,g.y,g.z),(XVL+44,y+s*52.5,g.z),(XVL+44,y+s*52.5,553),(845,y+s*52.5,573)],'W02 loom',['ZV-%d'%(i+1)])
    else: wire('Cable ZV-%d'%(i+1),[(g.x,g.y,g.z),(XVL+44,g.y,g.z),(XVL+44,g.y,553),(846,g.y,573)],'W02 loom',['ZV-%d'%(i+1)])
# level strips: 24 V, 0 V and the data pair, from the loom to strip A, on to B and on to C; LT-W has its own cable
WC=('redm','cable','yel','green')
def fan(name,at_,d,sys_,n=4,L=6.5,conn=()):
    "a 1.25 mm pitch plug at a board edge with its thin wires; at_: middle of the board edge, d: the way it points along x"
    w=[tube([(1.2,0,(k-(n-1)/2)*1.25),(3,0,(k-(n-1)/2)*1.25),(L,0,(k-(n-1)/2)*.95)],1.0,0,1.5) for k in range(n)]
    put(name,[S(rb(-.02,1.6,-1.5,1.5,-(n-1)*.625-1.25,(n-1)*.625+1.25,.4,.2),'capw',.0003)]+[S(q,WC[k],.0002) for k,q in enumerate(w)],at_,None if d>0 else R('z',180),sys_,'Cables',conn,real='standard')
LZ,LY=924,90.2; J1Z,J2Z=ZTK+264.4,ZTK+254.6
def lcab(n,pts,s_,conn=()): A(n,tube(pts,3.6,0,5),'cable',s_,'Cables',.02,c=0,conn=list(conn)+['lights','W03 loom','W01 loom','TK-A','TK-B','TK-C','TK-W'],real='standard')
for k,x in enumerate(XT):
    e=x+61.05; fan('Level strip plug',(e,LY,J1Z),1,'TK-'+'ABC'[k]); st=[(181,85,594),(175.5,84,612),(175.5,84,LZ-6),(184,LY,LZ)] if k==0 else [(XT[k-1]+61.05+5.6,LY,J2Z),(XT[k-1]+61.05+21,LY,J2Z),(XT[k-1]+61.05+21,LY,LZ)]
    if k: fan('Level strip plug',(XT[k-1]+61.05,LY,J2Z),1,'TK-'+'ABC'[k-1])
    lcab(('Cable LT-A','Cable LT-A to LT-B','Cable LT-B to LT-C')[k],st+[(e+14,LY,LZ),(e+14,LY,J1Z),(e+5.6,LY,J1Z)],'TK-'+'ABC'[k])
fan('Level strip plug',(498.95,554.7,472.4),-1,'TK-W'); lcab('Cable LT-W',[(493.4,554.7,472.4),(482,554.7,472.4),(478,556.9,484),(478,556.9,690),(480,518,699)],'TK-W')
# inside light: its cable from the loom, and the wires of the seven refill lights, tied into one bundle that goes up on the left and along under the deck
put('Plug LD-1',[S(ext([(0,-3.6,.4),(12,-3.6,.4),(14.5,-1.2,.4),(14.5,3.6,.4),(0,3.6,.4)],32.4,.3).cut([cyl(1.25,3,(9.5,4.6,2.2+3.5*i),'y',-1) for i in range(9)]),'plugg',.012)],(213.8,36.65,722.6),rot2((1,0,0),(0,1,0)),'lights','Lights',real='stand-in')
A('Cable LD-1',tube([(181,85,594),(183,80,612),(183,80,723),(200,66,723),(229.8,66,722.6),(229.8,51.1,722.6)],5,0,7),'cable','lights','Cables',.05,c=0,conn=['W03 loom'],real='standard')
def lwire(n,pts,off):
    "two thin wires side by side; off: half the spacing vector"
    for s_,f in((1,'redm'),(-1,'cable')): A(n,tube([(a+s_*o[0],b+s_*o[1],c+s_*o[2]) for (a,b,c),o in zip(pts,off)],1.0,0,2.5),f,'lights','Cables',.002,c=0,conn=['deck'],real='standard')
TY,TZ=45,713.5; UY,UZ=179.5,950
for x in(279,461,643,674,682,690,698):
    lwire('Refill light wire, lower end',[(x,33.7,721.2),(x,33.7,716),(x-3,TY-1,TZ)],[(.625,0,0),(.625,0,0),(.55,0,0)]); put('Refill light plug',[S(rb(-1.875,1.875,-1.6,1.6,-1.2,.05,.4,.2),'capw',.0002)],(x,33.7,722.2),None,'lights','Lights',real='standard')
A('Refill light wires, bundled',tube([(700,TY,TZ),(215,TY,TZ),(200,60,TZ),(180,72,TZ+3),(180,72,936),(196,86,UZ-3),(214,UY,UZ),(728,UY,UZ),(728,470,UZ)],5,0,9),'cable','lights','Cables',.09,c=0,conn=['deck'],real='standard')
for x,y,a in RL:
    if a==0 and x<700: lwire('Refill light wire',[(x-14,UY,UZ),(x-6,UY+1,UZ+1.5),(x,y,UZ+8),(x,y,ZD+3)],[(0,.55,0),(0,.6,0),(0,1.1,0),(0,1.1,0)])
    elif a==0: lwire('Refill light wire',[(728,y,UZ),(x-6,y,UZ+1),(x,y,UZ+8),(x,y,ZD+3)],[(0,.55,0),(0,.6,0),(0,1.1,0),(0,1.1,0)])
    else: lwire('Refill light wire',[(728,y,UZ),(x-7,y,UZ+1),(x,y,UZ+8),(x,y,ZD+3)],[(0,.55,0),(.3,.6,0),(1.1,0,0),(1.1,0,0)])
g=G['IV-01']; wire('Cable IV-01',[(g.x,g.y,g.z-3),(g.x,g.y,698)],'W01 loom',['IV-01'])
g=G['CV-01']; wire('Cable CV-01',[(g.x,g.y,g.z-3),(g.x,g.y,690),(g.x+6,512,699)],'W01 loom',['CV-01'])
g=G['FV-01']; wire('Cable FV-01',[(g.x,g.y,g.z-3),(g.x,g.y,690),(g.x+4,512,699)],'W01 loom',['FV-01'])
g=G['RV-01']; wire('Cable RV-01', [(g.x,g.y,g.z),(g.x,g.y+8,g.z),(186,g.y+8,690)],'W03 loom',['RV-01'])
g=G['SV-01']; wire('Cable SV-01',[(g.x,g.y,g.z-3),(g.x,g.y,g.z+6),(g.x,516,573)],'W01 loom',['SV-01'])
g=G['WV-01']; wire('Cable WV-01',[(g.x,g.y,g.z),(g.x-10,g.y,g.z),(201,60,606),(190,76,606),(182,87,601)],'W03 loom',['WV-01'])
for n,x,z in(('AT-01A',238,ZS+56+129),('AT-01B',303,ZS+56+129),('AT-02',368,ZS+101+44)): wire('Cable '+n,[(x,81,z),(x,81,z+14),(x,98,z+42),(x,98,570),(200,97,574),(184,90,588)],'W03 loom',['FC-01','L-06 cell feed'],5.4)
ATP={'AT-03':[(634,40,496),(634,40,512),(634,47,560),(634,47,592),(189,47,592),(189,66,592),(183,82,588)],'AT-04':[(688,40,456),(688,40,592),(228,40,592),(208,47,586),(189,47,586),(189,64,586),(184,80,583)]}
for n,x,z in(('AT-03',634,ZS+56+129),('AT-04',688,ZS+101+44)): wire('Cable '+n,[(x,40,z),(x,40,z+16),(x,60,z+50),(x,60,620-6),(x,60,PZ-60)] if 0 else ATP[n],'W03 loom',['OC-01','DB-01'],5.4)
for n,z in(('P-01',p1),('P-02',p2)): wire('Cable '+n,[(px-36,PY+75,z+20),(px-44,PY+110,z+36),(px-58,PY+178,z+30),(180.5,PY+182,z+30),(180.5,PY+182,687)],'W03 loom',[n],6)

for k,z in enumerate((20,37.5,55)): wire(('Cable B1 to WB-1','Cable WT-02','Cable WT-01')[k],[(WX-50-17,535,WZ+z),(WX-50-34,535,WZ+z),(194,524,WZ+z+22),(186,518,WZ+z+60)],'W01 loom',['WB-1'],4.2)
for sx in(-1,1):
    for sz in(-1,1): wire('Cable DB-02 to DB-01',[(800+sx*4,520,701+sz*4),(800+sx*4,547+sz*3,701+sz*4),(800+sx*4,547+sz*3,668-sx*4),(766,540+sz*3,646-sx*4),(755,524+sz*2,630-sx*4)],'W01 loom',['DB-02'],4)
# =====================================================================================================
# Revision of 24 December 2026: parts that did not exist before. They stay at the end, so every older part keeps its number.
a=25; cx,cy=(jx0+jx1)/2,(jy0+jy1)/2
for x,y in((170,0),(X9-2.5,0),(170,W-a),(X9-2.5,W-a)): A('Top rail end cap',rb(x,x+2.5,y+2.6,y+a-2.6,ZD-a+2.6,ZD-2.6,1.8,0,'x'),'ss','frame','Frame',c=0)
for x in(182.5,897.5):
    for y in(95,W-95): put('Lifting boss',[S(cyl(10,28).cut(T(thread(10.2,1.5,31,0,0),0,0,-1)),'ss',.052,cyl(10,28).cut(cyl(5,30,(0,0,-1))))],(x,y,ZD-a),None,'frame','Handles',['lift eye','deck'],False,'custom')
for x in(182,898):
    for y in(16,64,496,544): put('Handle boss',[S(cyl(6,a).cut(T(thread(6.15,1,a+4,0,0),0,0,-2)),'ss',.017,cyl(6,a).cut(cyl(3,a+2,(0,0,-1))))],(x,y,ZD-a),None,'frame','Handles',['handle screen end','handle outlet end','deck'],False,'custom')
for sg,x in((1,192),(-1,885)): A('Tray slide front bracket',rb(x,x+3,a,62,206,246,3,.5,'x'),'ss','frame','Drip tray',c=.2,conn=['tray'])
@cached
def lshcap(): return rev([(0,0),(30,0,.6),(30,5,1),(20,6.5,2),(20,17,2),(0,17)]).cut([cyl(15,8,(0,0,-1)),Part.makeCone(4.95,5.2,14,V(0,0,5)).mirror(V(0,0,12),V(0,0,1))]+[cyl(2.2,9,(24*math.cos(t),24*math.sin(t),-1)) for t in(.785,2.356,3.927,5.498)])
put('LSHH-M2 level switch',ls3(),(*LSX[1],ZM+210.5),None,'TK-M','Mixing tank',real='replica')
for x,y in LSX:
    A('Level switch cap',lshcap(),'ppw','TK-M','Mixing tank',.02,at=((x,y,ZM+205),App.Rotation()),c=0)
    for t in(.785,2.356,3.927,5.498): u,v=x+24*math.cos(t),y+24*math.sin(t); put('Screw M4x16',[S(bhs(4,16),'ss',.002,cyl(3.8,2.2))],(u,v,ZM+210),None,'TK-M','Hardware',(),False,'standard'); put('Nut M4',[S(nut(4),'ss',.001,cyl(4,3.2))],(u,v,ZM+201.4),R('x',180),'TK-M','Hardware',(),False,'standard')
for y,z in((cy-53,ZC+3),(cy+53,ZC+28)): A('WT-02 spacer',rb(cx-12.5,cx+12.5,y-11,y+11,z,z+3,2,.3).cut([cyl(3.3,6,(cx+q,y,z-1)) for q in(-7.5,7.5)]),'ss','WT-02','Adjustment bottles',c=.2)
for q in(-7.5,7.5): put('Screw M6x16',[S(bhs(6,16),'ss',.005,cyl(5.3,3.3))],(cx+q,cy-53,ZC),to((0,0,-1)),'WT-02','Hardware',['frame'],False,'standard'); drill(['Cartridge shelf'],cyl(3.3,9,(cx+q,cy-53,ZC-3))); put('Countersunk screw M6x16',[S(csk6(16),'ss',.004,cyl(3,13,(0,0,-16)))],(cx+q,cy+53,jz-.1),None,'WT-02','Hardware',(),False,'standard'); drill(['Acid scale plate'],fuse(cyl(3.3,9,(cx+q,cy+53,jz-7)),Part.makeCone(3.3,6.5,3.2,V(cx+q,cy+53,jz-3.19))))
A('Main switch cup',rb(-45,45,-45,45,-22,0,6,0).cut(rb(-43,43,-43,43,-20,5,4,0)).fuse(rb(-48,48,-48,48,0,2.4,8,.8).cut(rb(-43,43,-43,43,-5,5,4,0))).cut([cyl(29.5,9,(0,0,-25))]+[cyl(2.2,9,(sx*27.63,sy*27.63,-25)) for sx in(-1,1) for sy in(-1,1)]),'yel','EN-01','Control box',.12,at=((0,QSY,QSZ),FD),c=.3)
A('DIN rail 35 mm, relay rail',rail(56),'zinc','EN-01','Control box',.02,at=((RX2,454,ZE+395),rot2((0,-1,0),(0,0,1))),real='standard',c=.2)
for t,y in(('PS-03 converter Mean Well DDR-15G-12',323.6),('PS-04 converter Mean Well DDR-15G-12',346.4)): dev(t,y,17.9,ZE+518,90,63.4,80,45,'silver')
dev('K-6 fill valve relay, Phoenix PLC-RSC-24DC/21',400.8,6.6,ZE+395,80,39,70,50,'greyl',0,125.4)
A('Isolating hub, Waveshare RS485 HUB 2P',fuse(rb(85.9,117.9,114,195.9,483,537,3,1,'x'),rb(117.4,122.9,131,179,490,530,1,.4,'x')).cut(box(117.89,124,137.3,172.7,480,540)),'dark','EN-01','Control box',.12,real='replica')
def ffil(d,f=18.5): return [S(fuse([rb(-58.25,58.25,-58.25,58.25,0,f,6,3)]).cut([rb(-48,48,-46+i*13,-40+i*13,9,20,2.8,0) for i in range(8)]),'greyl',.08),S(rb(-46,46,-46,46,-d,.2,4,1),'dark',.11 if d>20 else .03)]
put('SF-01 filter fan, Rittal 3237.724',ffil(46),(78,165,EZ0-.3),to((0,0,-1)),'EN-01','Control box',real='replica'); put('SF-02 outlet filter, Rittal 3237.300',ffil(17,16.2),(80,EY1,901),to((0,1,0)),'EN-01','Control box',real='replica')
@cached
def ramp():
    s_=ext([(0,0,.5),(125,0,.5),(125,20,.8),(122,20),(0,3,.8)],180,0); return s_.cut([rb(8+15*i,13+15*i,3+(10.5+15*i)*17/122-2,40,-5,185,.6,0) for i in range(8)])
for y0 in(100,335):
    A('Threshold ramp, 20 mm',ramp(),'rubber','ramp','Ramp',.29,at=((422,y0,168),rot2((1,0,0),(0,1,0))),base='floor',real='custom',c=0)
    A('Threshold ramp, 20 mm',ramp(),'rubber','ramp','Ramp',.29,at=((422,y0+125,191.1),rot2((-1,0,0),(0,-1,0)).multiply(R('z',0)) if 0 else App.Rotation(App.Placement(App.Matrix(0,0,1,0, -1,0,0,0, 0,-1,0,0, 0,0,0,1)).Rotation)),base='floor',real='custom',c=0)
# ---- fan alarm: TT-P above the controller, TT-R in the air that the fan takes in (calcs/strength-and-heat/fan-alarm.md)
def ttsl(): return [S(rev([(0,0),(3,0,.4),(3,30,1.4),(0,30)]),'ss',.012),S(rev([(1.55,-7),(2.4,-7,.3),(2.4,0),(0,0),(0,-1),(1.55,-1)]),'rubber',.002)]
put('TT-P box sensor',ttsl(),(78,155,911),R('y',90),'EN-01','Control box',real='stand-in')
A('TT-P clip',fuse(cyl(5,9,(99,155,911),'x').cut(cyl(3.02,12,(98,155,911),'x')),rev([(0,0),(5,0,.5),(5,3),(2.5,3),(2.5,24.2),(0,24.2)]).transformed(App.Placement(V(133,155,911),to((-1,0,0))).toMatrix())),'pp','EN-01','Control box',.004,c=.2)
A('TT-P lead',tube([(72,155,911),(68,155,911),(68,180,911),(84,203.4,900)],3,0,6),'cable','EN-01','Cables',.01,c=0,real='standard')
put('TT-R room sensor',ttsl(),(63,93,361),R('y',90),'EN-01','Control box',real='stand-in')
A('TT-R clip',fuse(cyl(3.9,10,(73,93,361),'x'),rb(73,83,82,93.5,EZ0-1,EZ0,.4,.2,'x'),box(73,83,92.3,93.3,363.5,EZ0-.1)).cut(cyl(3.02,12,(72,93,361),'x')),'ss','EN-01','Control box',.004,c=0)
if PS01=='HEP':
    drill(['Enclosure'],cyl(10.2,6,(92,405,EZ0-2))); put('Power gland M20',[S(T(gland(20,1.5,24,9,27,9),rot=R('x',180)),'pp',.02,fuse(cyl(14,27,(0,0,-27)),cyl(10,9)))],(92,405,EZ0),None,'EN-01','Control box',['PS-01'],real='standard')
    A('Supply cable to main switch',tube([(92,405,ZE+6),(92,405,ZE+16),(72,414,ZE+24),(54,426,ZE+36),(54,429,ZE+52)],8.9,0,8),'cable','EN-01','Cables',.03,c=0,real='replica')
scr(78,86.4,EZ0-1,(0,0,-1),['Enclosure','TT-R clip'],'EN-01',False,d=4,L=12,thr=2.5)
drill(['Enclosure'],cyl(6.25,6,(42,94,EZ0-2)))
put('Cable gland M12, room sensor',[S(T(gland(12,1.5,15,3.2,19,7),rot=R('x',180)),'pp',.006,fuse(cyl(8.2,19,(0,0,-19)),cyl(6,7)).cut(cyl(1.6,40,(0,0,-25)))),S(T(nut(12.2,False,15,4,1.5),0,0,1.6),'pp',.003,cyl(8.7,4,(0,0,1.6)).cut(cyl(6.1,5,(0,0,1))))],(42,94,EZ0),None,'EN-01','Control box',real='standard')
A('TT-R lead',tube([(57,93,361),(54,93,361),(54,93,341),(42,94,341),(42,94,384),(50,88,400),(60,88,425),(60,88,775),(76,95,790),(86,109.6,790)],3,0,5),'cable','EN-01','Cables',.02,c=0,real='standard')
_y,_z=238.6,ZE+395
A('F-10 fuse holder, Phoenix ST 4-FSI/C',fuse(rb(94,118,_y,_y+8.2,_z-43.2,_z+43.2,1.2,.4,'x'),rb(82.6,95,_y,_y+8.2,_z-16,_z+16,1.2,.4,'x'),rb(117.4,122.9,_y+.6,_y+7.6,_z-24,_z+24,1,.3,'x')).cut([box(117.89,124,_y-1,_y+10,_z-17.7,_z+17.7),box(80,92,_y+1.4,_y+6.8,_z-9.8,_z+9.8)]+[cyl(2.1,9,(93,_y+4.1,_z+q*35),'x') for q in(-1,1)]+[box(93,99,_y+2.2,_y+6,_z+q*26-2,_z+q*26+2) for q in(-1,1)]),'dark','EN-01','Control box',.012,real='replica')
A('F-10 blade fuse, 2 A',rb(82,91.9,_y+1.6,_y+6.6,_z-9.5,_z+9.5,1,.5,'x'),'greyl','EN-01','Control box',.001,c=0,real='standard')
drill(['PS-02 converter Mean Well DDR-480B-24'],box(117.8,127,100,480,ZE+106.8,ZE+142.2))
# =====================================================================================================
def key(s): q=Part.Shape(s); q.Placement=App.Placement(); return q.hashCode()
BASE={}   # unique geometry: id -> [shape at origin, chamfer]
def drillall():
    n=0
    for nm,t in DR:
        b=t.BoundBox
        for q in P:
            if q['name'] in nm and q['shape'].BoundBox.intersect(b): q['cuts']=q.get('cuts',[])+[t]; n+=1
    return n
import subprocess,shutil
def farm(mode,jobs,n=4,tl=1e9):
    "run jobs in separate worker processes; returns their results in order"
    D='%s/job_%s_%d'%(CACHE,mode,os.getpid()); shutil.rmtree(D,ignore_errors=True); os.makedirs(D); json.dump(dict(mode=mode,jobs=jobs),open(D+'/jobs.json','w'))
    ps=[subprocess.Popen([sys.executable,HERE+'/worker.py',D],stdout=subprocess.DEVNULL) for _ in range(min(n,len(jobs)))]; [p.wait() for p in ps]
    o=[json.load(open('%s/%d.out'%(D,i))) if os.path.exists('%s/%d.out'%(D,i)) else dict(err='lost') for i in range(len(jobs))]; shutil.rmtree(D,ignore_errors=True); return o
def finish():
    for q in P: q['thr']='fc' not in q and q['grp'] not in('Fluids','Dosing pumps') and q['name'] not in('MX-03 static mixer','Tank cradle plate') and any(type(f.Surface).__name__=='BSplineSurface' for f in q['shape'].Faces) or (q['grp']=='Dosing pumps' and q['fin']=='ss' and any(type(f.Surface).__name__=='BSplineSurface' for f in q['shape'].Faces))
    n=drillall(); JOB={}; done={}
    for q in P:
        pm=q['shape'].Placement; o=Part.Shape(q['shape']); o.Placement=App.Placement(); inv=pm.inverse(); cuts=[]
        for t in q.get('cuts',[]): u=Part.Shape(t); u.Placement=inv.multiply(u.Placement); cuts.append(u)
        hc=o.hashCode(); h=BH_.get(hc) or hashlib.md5(o.exportBrepToString().encode()).hexdigest(); BH_[hc]=h; KEEP.append(o)
        k=hashlib.md5((h+''.join(str([round(x,3) for x in(u.BoundBox.XMin,u.BoundBox.XMax,u.BoundBox.YMin,u.BoundBox.YMax,u.BoundBox.ZMin,u.BoundBox.ZMax,u.Volume)]) for u in cuts)+str(q['c'])+'v2').encode()).hexdigest()[:16]; q['k']=k; q['pm']=pm; f='%s/fin_%s.brep'%(CACHE,k)
        if os.path.exists(f) or k in JOB: continue
        if not cuts and not q['c']: o.exportBrep(f); continue
        o.exportBrep('%s/raw_%s.brep'%(CACHE,k)); 
        if cuts: Part.makeCompound(cuts).exportBrep('%s/cut_%s.brep'%(CACHE,k))
        JOB[k]=dict(s='%s/raw_%s.brep'%(CACHE,k),cuts='%s/cut_%s.brep'%(CACHE,k) if cuts else None,c=q['c'],out=f,w=len(o.Faces)+40*len(cuts),name=q['name'])
    J=sorted(JOB.values(),key=lambda j:-j['w']); R=farm('fin',J) if J else []
    PJ={}
    for q in P:   # second pass on the edges the kernel skipped
        k=q['k']; mk='%s/pol_%s'%(CACHE,k)
        if q['grp'] in('Fluids','Labels','Tubing') or q['fin'] in('ink','labelw','screen','cable') or k in PJ or 'fc' in q or q['name'] in NOPOL or os.path.exists(mk): continue
        PJ[k]=dict(s='%s/fin_%s.brep'%(CACHE,k),mark=mk,cap=60,name=q['name'])
    if PJ: PR=farm('pol',list(PJ.values())); print('second edge pass',len(PJ),'before',sum(r.get('a',0) for r in PR),'after',sum(r.get('b',0) for r in PR),'errors',[r['err'] for r in PR if r.get('err')][:3],flush=True)
    for q in P:
        k=q['k']
        if k not in FIN: z=Part.Shape(); z.read('%s/fin_%s.brep'%(CACHE,k)); FIN[k]=z
        z=Part.Shape(FIN[k]); z.Placement=q['pm']; q['shape']=z
    THREADED.update(q['k'] for q in P if q.get('thr'))
    print('drilled',n,'finished',len(J),'unique',len(FIN),'odd',[(j['name'],r) for j,r in zip(J,R) if r.get('err') or not r.get('ok') or r.get('n')!=1][:20],'slowest',sorted([(r['t'],j['name']) for j,r in zip(J,R) if 't' in r],reverse=True)[:6],'%.0fs'%(time.time()-T0),flush=True)
FIN={};BH_={};KEEP=[]
THREADED=set()
