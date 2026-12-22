"""Stand-ins for supplier parts. Every shape here is modeled from basic solids and typed dimensions: outer size, mounting points
and connection points only. No supplier CAD data is read. Coordinates are the panel coordinates that build.py expects (mm)."""
from helpers import *
def _rail_clip(y0,y1,z,h,x0=126.2,x1=131.8):
    """two plain hooks above and below a 35 mm DIN rail"""
    return [box(x0,x1,y0,y1,z+18.1,z+min(h/2,24)),box(x0,x1,y0,y1,z-min(h/2,24),z-18.1)]
def _screws(x,y,z,dz,r=1.9): return [cyl((x-1,y,z+s*dz),r,2.5,'x') for s in(-1,1)]
def tank_2g5():
    """2.5 gal cone tank: 177.8 x 374.7 x 355.6, 152.4 neck, 30.4 spud with 19 bore"""
    def rect(a,b,z,r): 
        s=rbox(-a,a,-b,b,z,z+1,r,(0,0,1)); return [f for f in s.Faces if abs(f.CenterOfMass.z-z)<1e-6][0].OuterWire
    c=Part.makeLoft([rect(16,16,38,5),rect(88.9,187.35,122,12)],True,True); b=rbox(-88.9,88.9,-187.35,187.35,122,282,12,(0,0,1)); n=cyl((0,0,280),76.2,75.6); sp=cyl((0,0,0),15.2,45)
    return mv(fuse(c,b,n,sp).cut(cyl((0,0,-1),9.5,47)),265.4,209.55,487.4)
def tank_6g():
    """6 gal tank: 304.8 x 381 x 203 body with a 60 neck, total height 238.2"""
    b=rbox(0,304.8,0,381,0,203,15.75); return mv(fuse(b,cyl((76.2,76.2,200),30,25),cyl((76.2,76.2,224),27.9,14.2)),290.8,17.8,177.6)
def door():
    """panel door 395 x 595, 1.2 sheet, folded edge, stiffening and gasket frame, two lock openings"""
    y0,y1,z0,z1=12.3,407.3,181.5,776.5; o=box(5.1,21.3,y0,y1,z0,z1).cut(box(6.3,22,y0+1.2,y1-1.2,z0+1.2,z1-1.2))
    f=box(6.3,14.5,y0+9,y1-9,z0+9,z1-9).cut(box(6,15,y0+19,y1-19,z0+19,z1-19)); d=o.fuse([f])
    for z in(662.5,295.5): d=d.cut(box(-1,30,353.6,395.8,z-18.5,z+18.5))
    return d
def lock(z):
    """quarter-turn lock: 45 x 40 flange, body, cam"""
    return fuse(rbox(.1,5.1,352.1,397.3,z-20,z+20,2),box(5,15,354,395.4,z-18.1,z+18.1),cyl((14,374.7,z),9,18,'x'),box(31.5,35,366,394,z-7,z+7),cyl((30,374.7,z),4,6.8,'x')).cut(box(0,2.5,373.2,376.2,z-9,z+9))
def gland_plate():
    p=box(52.3,142.3,87.5,331.5,178,179.5).fuse([box(52.3,142.3,87.5,331.5,179.5,180.8).cut(box(53.8,140.8,89,330,179,183))])
    return p.cut(comp([cyl((x,y,177),3.5,8) for x,y in((97.3,322.5),(133.3,274.5),(61.3,274.5),(97.3,96.5),(133.3,144.5),(61.3,144.5))]))
def back_panel():
    """349 x 570, 2.5 sheet with folded rear edges, four 9.9 corner holes and M5 rail screw holes"""
    p=box(133.7,136.2,36.1,385.1,193.7,763.7).fuse([box(136.2,138.4,36.1,385.1,193.7,763.7).cut(box(136,139,38.6,382.6,196.2,761.2))])
    h=[cyl((130,y,z),4.95,12,'x') for y in(55.6,365.5) for z in(206.3,751.1)]+[cyl((130,y,z),2.5,12,'x') for y in(58.5,188,318) for z in(312.7,476.5,652.6)]
    return p.cut(comp(h))
def estop_guard():
    """83.4 x 83.4 flange, 66.7 recessed cup, 22 mounting hole, four 5 mm screw holes"""
    c=(119.6,662.5); fl=rbox(3.5,5.1,c[0]-41.7,c[0]+41.7,c[1]-41.7,c[1]+41.7,8,(1,0,0)).cut(cyl((0,)+c,31.75,10,'x')); cup=ring((3.5,)+c,33.3,31.75,27,'x').fuse(ring((28.5,)+c,33.3,11.2,2,'x'))
    return fl.fuse(cup).cut(comp([cyl((0,c[0]+a,c[1]+b),2.5,10,'x') for a in(-29.2,29.2) for b in(-29.2,29.2)]))
def din_rail(z):
    """EN 60715 rail 35 x 7.5, 305 long, slots at a 25 pitch"""
    y0,y1=36.3,341.1; r=box(132.7,133.7,y0,y1,z-13.5,z+13.5).fuse([box(126.3,133.7,y0,y1,z+s*13-.5,z+s*13+.5) for s in(-1,1)]+[box(126.3,127.3,y0,y1,z+s*15.25-2.3,z+s*15.25+2.3) for s in(-1,1)])
    return r.cut(comp([rbox(130,135,y0+12.4+25*i-7.5,y0+12.4+25*i+7.5,z-3.1,z+3.1,3,(1,0,0)) for i in range(12)]))
def breaker():
    y0,y1,z=306.7,324.4,652.6; b=[rbox(82,126.2,y0,y1,600.1,705.1,1),rbox(62.5,84,y0,y1,z-23,z+23,1)]
    return fuse(b).fuse(_rail_clip(y0,y1,z,105)).cut(comp([box(62,77,y0+3,y1-3,z-12,z+12)]+[cyl((80,315.55,z+s*42),3.4,9,'x') for s in(-1,1)]))
def breaker_lever(): return rbox(66,76.1,307.1,323.6,642.5,655,1).fuse([rbox(56.7,68,307.1,323.6,650,657.2,1)])
def fuse_block():
    y0,y1,z=289.2,306.9,652.35; b=[rbox(86,126.2,y0,y1,610.3,694.4,1),rbox(62.5,88,y0,y1,z-24,z+24,2)]
    return fuse(b).fuse(_rail_clip(y0,y1,z,84)).cut(comp([cyl((84,298,z+s*34),3.2,9,'x') for s in(-1,1)]+[box(62,64,y0+6,y1-6,z-14,z+14)]))
def relay_socket():
    y0,y1,z=257.7,277.7,652.6; b=[rbox(102.2,126.2,y0,y1,613.6,z+33.7,1)]
    return fuse(b).fuse(_rail_clip(y0,y1,z,72,x1=130.6)).cut(comp([box(100,107,260.2,275.2,z-14.4,z+15.6)]+[cyl((101,267.7,z+s*26),2.8,8,'x') for s in(-1,1)]))
def relay_top(): return rbox(61.9,64.9,260.7,274.7,640,667.5,.8)
def relay_body(): return rbox(64.9,94.3,260.6,274.7,640,667.5,.8).fuse([box(94.3,100.4,263.5+4*i,264.5+4*i,z-2,z+2) for i in range(3) for z in(645,662)])
def terminal(w,x0,h,x1=132.5):
    """rail terminal: stepped body, wire entries and screw or lever windows. Centered on z=652.6"""
    z=652.6; s=fuse(box(x0+14,126.2,0,w,z-h/2,z+h/2),box(x0,x0+15,0,w,z-h/3.2,z+h/3.2)).fuse(_rail_clip(0,w,z,h,x1=x1)); r=min(w*.3,1.9)
    return s.cut(comp([cyl((x0+13,w/2,z+k*(h/2-5)),r,9,'x') for k in(-1,1)]+[cyl((x0-1,w/2,z+k*h/5),r,9,'x') for k in(-1,1)]+[box(x0-1,x0+3,w*.25,w*.75,z-4,z+4)]))
