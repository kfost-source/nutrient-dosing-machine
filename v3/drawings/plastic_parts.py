"""Custom plastic and electrical parts of Version 3 as solids, millimetres. Positions are local to each part."""
import FreeCAD as App, Part, math
V=App.Vector; AX=dict(x=V(1,0,0),y=V(0,1,0),z=V(0,0,1))
def cyl(r,h,c=(0,0,0),ax='z',sg=1): return Part.makeCylinder(r,h,V(*c),AX[ax]*sg)
def box(x0,x1,y0,y1,z0,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def rb(x0,x1,y0,y1,z0,z1,r,ax='z'):
    b=box(x0,x1,y0,y1,z0,z1); return b.makeFillet(r,[e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).dot(AX[ax]))>.99])
def rev(p):
    q=[V(r,0,z) for r,z in p]; return Part.Face(Part.makePolygon(q+[q[0]])).revolve(V(0,0,0),V(0,0,1),360)
def tap(sz): return dict([('1/8',(8.4,10)),('1/4',(11.1,14)),('3/8',(14.5,15)),('1/2',(18.0,19)),('3/4',(23.3,20))])[sz]   # tapping drill for tapered pipe thread, and depth
S={}
# MX-01: bore with eight side ports. Acid first, then A, B, C, EC, fine acid and pH up are not here (they meet the plain water)
d,h=tap('1/8'); b=rb(0,448,0,32,0,32,3,'x').cut(cyl(6.4,450,(-1,16,16),'x')); q,k=tap('3/8'); b=b.cut([cyl(q/2,k,(0,16,16),'x'),cyl(q/2,k,(448,16,16),'x',-1)])
MX=[('D acid',30),('A',75),('B',257),('EC',318),('C',415)]
for n,x in MX: b=b.cut([cyl(d/2,7,(x,16,32),'z',-1),cyl(1.6,16,(x,16,32),'z',-1)])   # 7 mm of thread, then a 3.2 mm neck down to the bore
b=b.cut([cyl(2.1,34,(x,-1,5),'y') for x in(22,426)]); S['MX-01']=b
# MF-01: block 34 deep, 40 high, bore 20.5 mm behind the valve face. Five 1/2 in valve ports. The lower one feeds the upper one through a 3/8 in jumper; the upper one also carries the pressure switch
def mani(up):
    b=rb(0,470,0,34,0,40,3,'x').cut(cyl(8,472,(-1,13.5,20),'x')); q,k=tap('1/2'); g,j=tap('3/8'); u,w=tap('1/4'); z,sg=(0,1) if up else (40,-1)
    b=b.cut([cyl(q/2,k,(0,13.5,20),'x'),cyl(q/2,k,(470,13.5,20),'x',-1)]+[cyl(q/2,k,(25+105*i,34,20),'y',-1) for i in range(5)]+[cyl(8,21,(25+105*i,13.5,20),'y') for i in range(5)])
    b=b.cut([cyl(g/2,j,(182.5,17,z),'z',sg)]+([cyl(u/2,14,(392.5,17,40),'z',-1)] if up else []))
    return b.cut([cyl(3.4,42,(x,-1,z),'y') for x in(77.5,287.5) for z in(6,34)])
S['MF-01L']=mani(0); S['MF-01U']=mani(1)
# Cells: pH pockets reach 21 mm below the flow axis, so the probes stay wet. The conductivity probe has a 75 mm tube, so its block is taller
def cell(L,W,ph,ec):
    b=rb(0,L,0,W,0,52,5).fuse(rb(ec-25,min(ec+25,L),0,W,0,97,5)).removeSplitter().cut(cyl(6.4,L+2,(-1,W/2,25),'x')); q,k=tap('3/8'); b=b.cut([cyl(q/2,k,(0,W/2,25),'x'),cyl(q/2,k,(L,W/2,25),'x',-1)])
    b=b.cut([cyl(11.7,48.5,(x,W/2,52),'z',-1) for x in ph]+[cyl(9,19,(ec,W/2,97),'z',-1),cyl(8.35,90,(ec,W/2,97),'z',-1)])
    return b.cut([cyl(2.1,12,(x,y,0),'z') for x in(8,L-8) for y in(8,W-8)])
S['FC-01']=cell(190,58,(30,95),160); S['OC-01']=cell(112,54,(30,),84)
# Rinse ball: hollow, 24 holes on three rings, 3/8 in tube stem
b=Part.makeSphere(13).fuse(cyl(6.35,24,(0,0,8))).cut(Part.makeSphere(10.6)).cut(cyl(3.2,40,(0,0,0)))
for t,n,o in((60,8,0),(95,8,22.5),(130,8,0)):
    for i in range(n):
        a=math.radians(o+i*360/n); e=math.radians(t); w=V(math.sin(e)*math.cos(a),math.sin(e)*math.sin(a),math.cos(e)); b=b.cut(Part.makeCylinder(.6,20,V(0,0,0),w))
S['RB-01']=b
# Wand: straight spout that fits all three fillers, body for a spring trigger valve
b=cyl(16,120,(0,0,0),'z').fuse([cyl(7,190,(0,0,-190),'z'),rb(8,36,-10,10,20,110,4)]).cut([cyl(5,190,(0,0,-191),'z'),cyl(11,96,(0,0,16),'z'),cyl(5,18,(0,0,-1),'z'),cyl(7.25,20,(0,0,101),'z'),rb(12,40,-4,4,30,100,2)]); b=b.cut(cyl(2.05,30,(24,-15,96),'y')); S['WD-02']=b
# 1 L bottle, cup
bo=rev([(0,0),(37,0),(44,7),(44,152),(38,170),(24.5,189),(22.35,192),(22.35,227.5),(0,227.5)]); bi=rev([(0,2.4),(36.6,2.4),(41.6,7.4),(41.6,151),(36,168.4),(18,190),(17.6,228.5),(0,228.5)]); S['BT-01']=bo.cut(bi)
# Caster plate and sleeve
S['CA-AP']=rb(0,110,0,106,0,10,8).cut([cyl(3.4,12,(x,y,-1)) for x in(15,95) for y in(13.5,73.5)]+[cyl(4.25,12,(x,y,-1)) for x in(33,77) for y in(33.5,93.5)]+[Part.makeCone(8.8,4.25,4.55,V(x,y,-.01),V(0,0,1)) for x in(33,77) for y in(33.5,93.5)])   # caster plate, threads left plain
S['CA-SL']=cyl(7,40).cut(cyl(3.4,42,(0,0,-1)))
# Level strip (flat), leak probe, light board

def strip(L):
    "film 0.5 mm with its tape; side head 46 x 34 mm at the top, stiffened by 0.8 mm on the wall side; the block on it is the room for its parts"
    p=[(0,0),(30,0),(30,L-38),(34,L-34),(76,L-34),(76,L),(0,L)]; o=Part.Face(Part.makePolygon([V(x,y,0) for x,y in p+p[:1]])).extrude(V(0,0,.5))
    return o.fuse([rb(34,76,L-34,L,-.8,.01,1),rb(35.5,75.5,L-33,L-1,.49,4.8,1)]).removeSplitter()
S['LT-01']=strip(338); S['LT-W']=strip(160)
S['LR-01']=rb(0,32,0,6,0,1.6,1).fuse(rb(.3,31.7,.3,5.7,1.59,3.5,.8)).cut([cyl(.5,2,(2.1,y,-1)) for y in(1.45,4.55)]).removeSplitter()   # refill light: board, clear resin, two wire holes
S['LS-01']=rb(0,46,0,26,0,14,3).cut([cyl(2.1,16,(x,13,-1)) for x in(6,40)]+[cyl(2.55,16,(x,13,-1)) for x in(16,30)]+[rb(12,34,8,18,6,15,2)])
b=rb(0,520,0,12,0,1.6,2).cut([cyl(1.6,4,(x,6,-1)) for x in(6,176,344,514)]); S['LD-01']=b
if __name__=='__main__':
    for k,s in S.items(): print(k,s.isValid(),len(s.Solids),'%.1f cm3'%(s.Volume/1e3),[round(x,1) for x in(s.BoundBox.XLength,s.BoundBox.YLength,s.BoundBox.ZLength)])
