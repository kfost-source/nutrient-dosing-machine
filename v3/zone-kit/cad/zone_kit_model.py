"""Crop-zone kit on one 55 gal drum, FreeCAD. Bought parts are simple shapes at typical sizes. usage: fc.sh zone_kit_model.py OUTDIR MESHDIR"""
import sys; A_=sys.argv[-2:]
import FreeCAD as App,Part,MeshPart
import json,math,os
V=App.Vector; P=[]
def add(n,s,fin,grp,kg=0.,conn=(),cut=False): P.append(dict(name=n,shape=s,fin=fin,grp=grp,kg=kg,conn=list(conn),cut=cut)); return s
def cyl(c,r,h,d='z'): return Part.makeCylinder(r,h,V(*c),dict(x=V(1,0,0),y=V(0,1,0),z=V(0,0,1))[d])
def box(a,b,c,d,e,f,r=0):
    s=Part.makeBox(b-a,d-c,f-e,V(a,c,e)); 
    return s.makeFillet(r,[k for k in s.Edges if abs(k.Vertexes[0].Z-k.Vertexes[1].Z)>1]) if r else s
def rnd(s,r):
    try: return s.makeFillet(r,s.Edges)
    except Exception: return s
def fuse(l):
    s=l[0]
    for q in l[1:]: s=s.fuse(q)
    return s.removeSplitter()
def tube(pts,od,id_=0,r=20):
    p=[V(*q) for q in pts]; e=[]
    p=[q for i,q in enumerate(p) if i in(0,len(p)-1) or (p[i]-p[i-1]).getAngle(p[i+1]-p[i])>1e-3]; a=p[0]
    for i in range(1,len(p)-1):
        u=(p[i-1]-p[i]).normalize(); w=(p[i+1]-p[i]).normalize(); an=u.getAngle(w); t=r/math.tan(an/2); b=p[i]+u*t; c=p[i]+w*t; bis=(u+w).normalize(); m=p[i]+bis*(r/math.sin(an/2)-r); e+=[Part.makeLine(a,b),Part.Arc(b,m,c).toShape()]; a=c
    e.append(Part.makeLine(a,p[-1])); w=Part.Wire(e); d=(p[1]-p[0]); f=lambda q:Part.Wire(Part.makeCircle(q/2,p[0],d))
    s=w.makePipeShell([f(od)],True,False); return s.cut(w.makePipeShell([f(id_)],True,False)) if id_ else s
R=289; H=927; W0=2.5
prof=[(0,0),(R-14,0),(R-4,8)]+[q for z in(300,600) for q in((R-5,z-16),(R,z-6),(R,z+6),(R-5,z+16))]+[(R-5,H-30),(R,H-24),(R,H-12),(R-6,H-12),(R-6,H)]
def rev(pr): return Part.Face(Part.makePolygon([V(x,0,z) for x,z in pr]+[V(pr[0][0],0,pr[0][1])])).revolve(V(0,0,0),V(0,0,1),360)
outer=rev(prof+[(0,H)]); inner=cyl((0,0,W0),R-7.5,H)
drum=outer.cut(inner)
zO=866                                                                     # centre of the overflow bore
drum=drum.cut(cyl((0,0,zO),21,320,'x')); add('Drum, 55 gal, food-grade HDPE',drum,'pe_black','tank',11.7,cut=True)
lid=fuse([cyl((0,0,H),R-4,4),cyl((0,0,H-8),R-9,8).cut(cyl((0,0,H-8),R-13,8)),]); lid=lid.cut(box(-165,-15,-95,95,H-20,H+20,12)).cut(cyl((90,110,H-20),24,60))
add('Lid',lid,'pe_black','tank',1.6,['Drum, 55 gal, food-grade HDPE'])
ring=cyl((0,0,H-11),R+4,9).cut(cyl((0,0,H-12),R+.3,12)); ring=fuse([ring,box(R+3,R+20,-22,-4,H-14,H-1,),box(R+3,R+20,4,22,H-14,H-1)]).cut(box(R-1,R+25,-4,4,H-20,H+5)).cut(cyl((R+12,-30,H-7.5),3.3,60,'y')); add('Locking ring',ring,'ss','tank',.9,['Drum, 55 gal, food-grade HDPE'])
# child guard: the ring opens only with the pin-hex key kept in the machine's care cabinet
add('Ring lock screw, M6, needs a special key',fuse([cyl((R+12,-26,H-7.5),3,52,'y'),cyl((R+12,-28.5,H-7.5),5.2,6.45,'y'),cyl((R+12,22.05,H-7.5),5,5,'y')]).cut(cyl((R+12,-29,H-7.5),2,3.2,'y').cut(cyl((R+12,-29,H-7.5),.7,3.2,'y'))),'ss','tank',.02,['Locking ring'])
# ---- head plate: everything but the drum lifts out with it ----
zt=H+4
pl=box(-185,5,-115,115,zt,zt+8,14)
for x,y in((-150,55),(-105,55),(-60,55)): pl=pl.cut(cyl((x,y,zt-1),15 if x!=-60 else 8,20))
pl=pl.cut(cyl((-60,-50,zt-1),26,20)).cut(cyl((-150,-50,zt-1),9,20)).cut(cyl((-20,0,zt-1),12,20)).cut(cyl((-20,60,zt-1),6,20)); add('Head plate',pl,'ppw','head',.5,['Lid'])
for i,(x,y) in enumerate([(-175,-105),(-175,105),(-20,-105),(-5,105)]): add('Plate screw %d, needs a special key'%(i+1),fuse([cyl((x,y,zt+8.05),5.2,3.3),cyl((x,y,H-14),3,22+.05+4)]).cut(cyl((x,y,zt+9.3),2,4).cut(cyl((x,y,zt+9.3),.7,4))),'ss','head',.02,['Head plate','Lid'])
# fill line: hose coupler, strainer, flow meter, float valve, spout with air gap
zf=zt+62
add('Fill bracket',fuse([box(-90,-30,-108,-102,zt+8,zf+24),box(-90,-30,-108,-60,zt+8,zt+12)]).cut(cyl((-60,-120,zf),11,80,'y')).cut(cyl((-60,-50,zt),26,30)),'ppw','fill',.1,['Head plate'])
add('Hose coupler',fuse([cyl((-60,-168,zf),14,34,'y'),cyl((-60,-134,zf),17,16,'y')]),'ppw','fill',.05)
add('Flow meter',rnd(box(-80,-40,-102+.0,-62,zf-20,zf+20),4).fuse(cyl((-60,-118,zf),10.5,16,'y')),'blue','fill',.08,['Fill bracket','Hose coupler'])
add('Float valve',fuse([cyl((-60,-62,zf),12,28,'y'),cyl((-60,-50,zf-26),13,40)]),'ppw','fill',.12,['Flow meter'])
add('Spout',cyl((-60,-50,zf-44),9,18).cut(cyl((-60,-50,zf-45),7,20)),'ppw','fill',.01,['Float valve'])
add('Float rod',tube([(-60,-34,zf-4),(-60,-10,zf-4),(-20,0,zf-4),(-20,0,zO+2)],5,0,8),'ss','fill',.05,['Float valve','Float ball'])
fl=rev([(0,zO-46),(38,zO-40),(42,zO-20),(38,zO),(0,zO+6)]); fl.translate(V(-20,0,0)); add('Float ball',fl,'pe_nat','fill',.08,['Float rod'])
# probes
for n,x,c,k in(('pH probe',-150,'blue',.15),('EC and temperature probe',-105,'dark',.15)):
    add(n,fuse([cyl((x,55,zt+8.05),18,16),cyl((x,55,120),13.5,zt+8.1-120),cyl((x,55,zt+24),7,40)]).fuse(cyl((x,55,96),9,25)),c,'probes',k,['Head plate'])
add('Level dip tube',cyl((-60,55,55),6,zt+40-55).cut(cyl((-60,55,54),4,zt+50)),'pc2','probes',.05,['Head plate'])
# node box and air pump box on the head plate, dry side up
nb=box(-10,140,-105,-5,zt+30,zt+90,10); add('Kit control box, IP67',nb,'absl','node',.35)
add('Box stand',fuse([box(-9,-1,-100,-10,zt+8,zt+30),box(-9,139,-100,-10,zt+26,zt+30),box(131,139,-100,-10,zt,zt+30)]),'ppw','node',.12,['Head plate','Kit control box, IP67','Lid'])
add('Status light',cyl((30,-55,zt+90),7,5),'green','node',.01,['Kit control box, IP67']); add('Reset button',cyl((60,-55,zt+90),9,6),'dark','node',.01,['Kit control box, IP67'])
add('Machine cable',tube([(141,-55,zt+60),(200,-55,zt+60),(330,-55,zt+60),(330,-55,8),(330,-420,8)],8,0,30),'dark','node',.6,['Cable plug']); add('Cable plug',cyl((140,-55,zt+60),9,40,'x'),'ss','node',.03,['Kit control box, IP67','Machine cable'])
add('Air pump box',box(25,125,15,100,zt+0.05,zt+70,10),'pp','air',.45,['Lid','Air line'])
add('Air line',tube([(90,101,zt+30),(90,130,zt+30),(90,130,75),(90,58,75),(90,58,63)],8,5,8),'pc2','air',.05,['Air pump box','Lid','Air stone'])
add('Air stone',rnd(cyl((90,58,38),45,24),4),'stone','air',.3,['Air line'])
add('Dip air line',tube([(-60,55,zt+40),(-60,55,zt+60),(24,55,zt+60)],5,0,8),'pc2','air',.01,['Level dip tube','Air pump box'])
for n,x in(('pH cable',-150),('EC cable',-105)): add(n,tube([(x,55,zt+64),(x,55,zt+85),(x,-20 if x==-105 else -8-20,zt+85),(-11,-20 if x==-105 else -28,zt+(85 if x==-105 else 85))],5,0,7) if x==-105 else tube([(x,55,zt+64),(x,55,zt+84),(x,-32,zt+84),(-11,-32,zt+84)],5,0,7),'dark','probes',.03,['pH probe','EC and temperature probe','Kit control box, IP67'])
# watering pump and outlet
add('Watering pump, 24 V submersible',fuse([rnd(cyl((-60,-120,6),42,70),5),cyl((-60,-120,76),12,14)]),'dark','pump',.6,['Drum, 55 gal, food-grade HDPE'])
add('Pump riser',tube([(-60,-120,90),(-60,-120,300),(-110,-190,430),(-110,-190,H+70),(-110,-330,H+70),(-110,-330,560),(-110,-560,560)],19,15,28),'tubeb','pump',.3,['Watering pump, 24 V submersible','Lid','Hose grommet'])
# overflow with trap, floor sensor
add('Overflow fitting',fuse([cyl((R-24,0,zO),20.5,62,'x'),cyl((R-24,0,zO),27,14,'x'),cyl((R+2,0,zO),27,12,'x')]).cut(cyl((R-30,0,zO),16,90,'x')),'ppw','overflow',.12,['Drum, 55 gal, food-grade HDPE'])
add('Overflow drain with trap',tube([(R+38,0,zO),(R+75,0,zO),(R+75,0,700),(R+75,90,700),(R+75,90,790),(R+75,180,790),(R+75,180,22),(R+75,430,22)],40,33,34),'pvcg','overflow',.9,['Overflow fitting'])
add('Floor leak sensor',box(-40,40,-380,-345,2,16,6),'yel','leak',.06,['Leak wire']); add('Leak wire',tube([(0,-346,10),(0,-315,10),(0,-315,zt+45),(40,-315,zt+45),(40,-106,zt+45)],5,0,10),'dark','leak',.05,['Floor leak sensor','Kit control box, IP67'])
add('Zone hose from the machine',tube([(-60,-168,zf),(-60,-240,zf),(-60,-430,zf-200),(-60,-430,30),(260,-560,30)],19,13,50),'hose','fill',.8,['Hose coupler'])
grom=cyl((-110,-190,H-2),16,10).cut(cyl((-110,-190,H-3),9.6,14)); lid2=P[1]['shape'].cut(cyl((-110,-190,H-20),16.2,40)); 
P[1]['shape']=lid2.cut(cyl((90,130,H-20),7,40)); add('Hose grommet',grom,'rubber','pump',.01,['Lid','Pump riser'])
lev=cyl((0,0,W0+.1),R-8,780); add('Nutrient solution',lev,'water','Fluids',0,[q['name'] for q in P])
# checks
bad=[]; by={q['name']:q for q in P}; S=[q for q in P if q['grp']!='Fluids']
nul=[q['name'] for q in P if q['shape'].isNull() or not q['shape'].Solids or q['shape'].Volume<=0]; assert not nul,nul
for i,a in enumerate(S):
    assert a['shape'].isValid(),a['name']
    for b in S[i+1:]:
        if a['name'] in b['conn'] or b['name'] in a['conn'] or not a['shape'].BoundBox.intersect(b['shape'].BoundBox): continue
        v=a['shape'].common(b['shape']).Volume
        if v>2: bad.append((a['name'],b['name'],round(v)))
out,mesh=A_; doc=App.newDocument('zone_kit'); idx=[]
for i,q in enumerate(P):
    o=doc.addObject('Part::Feature','p%02d'%i); o.Label=q['name']; o.Shape=q['shape']; s=q['shape']
    if q['cut']: s=s.cut(Part.makeBox(700,700,1000,V(-420,-700,60)))
    if q['grp']=='Fluids': s=s.cut(Part.makeBox(1000,700,1000,V(-420,-700,-1)))
    if q['name']=='Lid' or q['name']=='Locking ring': pass
    MeshPart.meshFromShape(Shape=s,LinearDeflection=.4,AngularDeflection=.2).write(mesh+'/%02d.stl'%i); idx.append(dict(f='%02d.stl'%i,name=q['name'],fin=q['fin'],grp=q['grp']))
doc.recompute(); doc.saveAs(out+'/NDM-V3_zone_kit.FCStd'); Part.export([o for o in doc.Objects if o.Label!='Nutrient solution'],out+'/NDM-V3_zone_kit.step')
json.dump(idx,open(mesh+'/index.json','w'))
bb=App.BoundBox()
for q in S:
    if q['name'] not in('Machine cable','Zone hose from the machine','Overflow drain with trap','Pump riser','Leak wire','Floor leak sensor'): bb.add(q['shape'].BoundBox)
r=dict(parts=len(S),clashes=bad,kit_kg=round(sum(q['kg'] for q in S),1),height_mm=round(bb.ZMax),width_mm=[round(bb.XLength),round(bb.YLength)],air_gap_spout_above_overflow_mm=round(zf-44-(zO+16)),float_shut_level_mm=zO-20,overflow_edge_mm=zO-16); json.dump(r,open(out+'/zone_kit_model_results.json','w'),indent=1); print(r)
