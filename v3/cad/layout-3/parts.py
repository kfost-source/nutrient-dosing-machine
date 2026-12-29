"""Bought parts and repeated pieces, each modelled from published dimensions where a drawing was found (see part-sources.csv).
Every builder returns a list of (shape, finish, mass kg or None, check shape or None). Check shapes replace threads by plain cylinders."""
from lib import *
import math
def C(*a): return Part.makeCompound(list(a))
def S(s,f,m=None,c=None): return (s,f,m,c)
def spin(s,n,ax='z',c=(0,0,0)): return [T(s,*(V(*c)-App.Rotation(AX[ax],360*i/n).multVec(V(*c))),R(ax,360*i/n)) for i in range(n)]
def knurl(r,h,n,rr,z=0): return [cyl(rr,h,(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z)) for i in range(n)]
# ---------------------------------------------------------------- Blickle L-ALEV 125K class caster with stop-fix total lock: 125 x 40 elastic rubber wheel, 100x85 plate, holes 80x60 d9, 150 high, offset 40
@cached
def cas_plate():
    p=rb(-50,50,-42.5,42.5,147,150,11,.8)
    for x in(-40,40):
        for y in(-30,30): p=p.cut(cyl(4.5,8,(x,y,145)))
    return fuse(p,rev([(0,147.5),(37,147.5,.5),(36,143,2),(34,138.5,2),(0,138.5)])).cut(rev([(0,151),(24,151),(20,148.6,1),(0,148.6)]))
@cached
def cas_fork():
    prof=[(-31,136,7),(33,136,9),(56,78,12),(55,47,13),(26,47,13),(18,72,16),(-30,118,12)]; leg=ext(prof,3.5,1.1); leg.rotate(V(0,0,0),V(1,0,0),90)
    a=T(leg,0,-23.2,0); b=T(leg,0,26.7,0); top=rb(-31,33,-26.7,26.7,132.5,136.5,9,1.5); w=rb(-31,-28,-23.2,23.2,114,134,1.2,.6)
    f=fuse(a,b,top,w); f=f.cut(cyl(5.2,70,(40,-35,62.5),'y')); return fuse(f,rev([(0,136),(32,136),(32,138.4,.8),(0,138.4)]))
@cached
def cas_tyre():
    t=rev([(47,-18.5,1),(57,-18.5,5),(62.5,-10,9),(62.5,10,9),(57,18.5,5),(47,18.5,1)])
    for z in(-18.5,18.5): t=t.cut(rev([(51.2,z-.5),(52.6,z-.5),(52.6,z+.5),(51.2,z+.5)]))
    return t
@cached
def cas_rim():
    r=rev([(41,-17,1),(47.3,-17,.8),(47.3,17,.8),(41,17,1),(42.5,4,2),(17,4,3),(17,22,1),(8,22),(8,-22),(17,-22,1),(17,-4,3),(42.5,-4,2)])
    ribs=[T(rb(15,43,-2,2,-14,14,.8,.6),rot=R('z',60*i+30)) for i in range(6)]; h=rb(23,37,-6.5,6.5,-10,10,6,0); return fuse([r]+ribs).cut(spin(h,6))
@cached
def cas_pedal():
    p=[(0,0,3),(30,-3,4),(46,-13,4),(44,-17,3),(28,-9,4),(0,-6,3)]; s=ext(p,40,1.4); s.rotate(V(0,0,0),V(1,0,0),90); s=T(s,0,20,0)
    for i in range(4): s=s.cut(cyl(.9,32,(33.5+i*3.2,-16,-4.1-i*2.6),'y'))
    return s
def caster():
    w=R('x',90); c=(40,0,62.5)
    return [S(cas_plate(),'ss',.33),S(cas_fork(),'ss',.34),S(T(cas_tyre(),*c,w),'rubberg',.24),S(T(cas_rim(),*c,w),'pp',.16),
        S(T(hexb(10,60,36),40,-26.9,62.5,R('x',90)),'zinc',.05,cyl(5,58,(40,-32,62.5),'y')),S(T(nut(10,True),40,26.9,62.5,R('x',-90)),'zinc',.012,cyl(7.5,10,(40,26.9,62.5),'y')),
        S(T(cas_pedal(),62,0,121,R('y',14)),'redm',.10),S(cyl(4,52,(62,-26,118),'y'),'zinc',.02)]
# ---------------------------------------------------------------- Kamoer KCM: 74 x 64 (79 over the ports) x 88.2, holes 47 x 47. Panel front at y=0, head towards -y
@cached
def kcm_base():
    b=rb(-37,37,-32,32,0,15,8,0).common(cyl(42,20,(0,0,-1))); b=fil(b,1.2,lambda e:at('z',15)(e) or at('z',0)(e))
    b=b.cut(cyl(31.5,12,(0,0,4))).cut([box(-24.5,-11.5,18,40,4,30),box(11.5,24.5,18,40,4,30)])
    for x in(-1,1):
        for y in(-1,1): b=b.cut(cyl(1.6,20,(23.5*x,23.5*y,-1))).cut(cyl(3.1,6,(23.5*x,23.5*y,11.5)))
    return b
@cached
def kcm_cover():
    o=rb(-36,36,-31,31,14.2,41.2,9,0).common(cyl(40.5,30,(0,0,14))); o=fil(o,9,at('z',41.2)); i=T(o,0,0,-2.2); i=rb(-34,34,-29,29,10,39,8,0).common(cyl(38.5,40,(0,0,8))); i=fil(i,7.5,at('z',39))
    o=o.cut(i); return o.cut([box(-25,-11,18,40,10,31),box(11,25,18,40,10,31)])
@cached
def kcm_rotor():
    d=rev([(0,5),(21,5,1),(21,8,1),(9,8.5,1),(9,26,1),(17,26,1),(17,29,1),(0,29)]); return d.cut(ngon(5.5,6,5,False).translated(V(0,0,26)) if hasattr(d,'translated') else T(ngon(5.5,6,5,False),0,0,26))
@cached
def kcm_roll(): return fuse([rev([(0,8.3),(6,8.3,.8),(6,26,.8),(0,26)])]+[cyl(2,20.5,(0,0,7))])
@cached
def kcm_loop(od):
    r=30.5-od/2; pts=[(-18,33,17),(-18,24,17)]+[(-r*math.sin(math.radians(a)),r*math.cos(math.radians(a)),17) for a in range(52,309,16)]+[(18,24,17),(18,33,17)]; pts=[V(*q) for q in pts]
    c=Part.BSplineCurve(); c.interpolate(pts); w=Part.Wire(c.toShape()); s=w.makePipeShell([Part.Wire(Part.makeCircle(od/2,pts[0],w.Edges[0].tangentAt(w.Edges[0].FirstParameter)))],True,False); return s if s.Volume>0 else s.reversed()
@cached
def kcm_port(od=6.4):
    b=rev([(0,-2),(5,-2),(5,1),(7.6,1,.6),(7.6,12.5,1.2),(5,12.5),(5,15,.8),(0,15)]).cut(knurl(8.0,10,14,.75,2)); return b.cut([cyl(od/2-1.6,40,(0,0,-10)),cyl(od/2,3,(0,0,12.9))])
@cached
def nema17(L):
    f=[(21.15,17.2),(17.2,21.15),(-17.2,21.15),(-21.15,17.2),(-21.15,-17.2),(-17.2,-21.15),(17.2,-21.15),(21.15,-17.2)]; e=lambda a,b,re:T(ext([(x,y,.8) for x,y in f],b-a,re),0,0,a)
    al=fuse(e(0,8,.6),e(L-10,L,1.0)); al=al.cut([cyl(1.5,L+2,(15.5*x,15.5*y,8.2)) for x in(-1,1) for y in(-1,1)]); lam=e(8,L-10,0).cut([rev([(20.2,8+k*1.9),(40,8+k*1.9),(40,8.25+k*1.9),(20.2,8.25+k*1.9)]) for k in range(1,1)] or [cyl(.1,1,(0,0,-5))]); return al,lam
def kcm(od,nr=3):
    r=R('x',90); up=lambda s:T(s,0,0,0,r)   # local z -> -y, local y -> z
    al,lam=_nema(45); mr=R('x',-90)
    o=[S(up(kcm_base()),'pp',.11),S(up(kcm_cover()),'smoke',.06),S(up(kcm_rotor()),'ppw',.03),S(up(kcm_loop(od)),'bpt',.01)]
    for i in range(nr): a=math.radians(90+360/nr*i); o.append(S(up(T(kcm_roll(),16.2*math.cos(a),16.2*math.sin(a),0)),'ppw',.004))
    for x in(-18,18): o.append(S(T(kcm_port(od),x,-17,32),'ppw',.004))
    for x in(-1,1):
        for z in(-1,1):
            o.append(S(T(rubpad(),23.5*x,2.05,23.5*z,mr),'rubber',.002)); o.append(S(T(bhs(3,12),23.5*x,8.6,23.5*z,mr),'ss',.001,cyl(3,2,(23.5*x,8.6,23.5*z),'y')))
    o+=[S(T(al,0,2,0,mr),'al',.10),S(T(lam,0,2,0,mr),'motor',.12),S(rb(-8,8,28,40,-26,-20.5,1,.5),'ppw',.003)]
    return o
@cached
def rubpad(): return rev([(1.6,0),(4.8,0,.6),(4.8,6.5,1),(1.6,6.5)])
@cached
def _nema_al(L): return nema17_(L)[0]
@cached
def _nema_lam(L): return nema17_(L)[1]
def nema17_(L):
    f=[(21.15,17.2),(17.2,21.15),(-17.2,21.15),(-21.15,17.2),(-21.15,-17.2),(-17.2,-21.15),(17.2,-21.15),(21.15,-17.2)]; e=lambda a,b,re:T(ext([(x,y,.8) for x,y in f],b-a,re),0,0,a)
    al=fuse(e(0,8,.6),e(L-10,L,1.0)); al=al.cut([cyl(1.7,6,(15.5*x,15.5*y,L-4)) for x in(-1,1) for y in(-1,1)])
    return al,e(8,L-10,0)
def _nema(L): return _nema_al(L),_nema_lam(L)
# ---------------------------------------------------------------- GC Valves NS201/NS211 nylon 3/8 NPT valve, 24 VDC. Flow along x, port centre at 0, bottom -14, top +88.6
@cached
def val_body():
    b=rb(-34.4,34.4,-14,14,-14,9.5,9,.9,'x'); bowl=rev([(0,-14),(17,-14,5),(23.5,-4,4),(24.5,9),(0,9)]); fl=rb(-28.05,28.05,-28.05,28.05,8.5,16.2,7,1); ribs=[rb(-20,20,-1.5,1.5,-14.0,9,1,.5)]
    b=fuse(b,bowl,fl); th=T(npt('3/8',14),0,0,0)
    for s in(1,-1): b=b.cut(T(th,s*(34.4-14),0,0,R('y',-90 if s>0 else 90)).copy()) if False else b.cut(fuse(T(npt('3/8',14),s*34.41,0,0,R('y',-90*s)),cyl(6.6,40,(0,0,0),'x',s)))
    for x in(-1,1):
        for y in(-1,1): b=b.cut(cyl(2.7,30,(21.2*x,21.2*y,0)))
    return b
@cached
def val_body_c(): return fuse(rb(-34.4,34.4,-14,14,-14,9.5,9,0,'x'),cyl(24.5,23,(0,0,-14)),rb(-28.05,28.05,-28.05,28.05,8.5,16.2,7,0)).cut([cyl(8.4,14,(s*20.4,0,0),'x',s) for s in(1,-1)])
@cached
def val_bonnet():
    fl=rb(-28.05,28.05,-28.05,28.05,17.6,23,7,1); d=rev([(0,22),(23,22),(22,25,2),(15.5,33,3),(15.5,38.4,.6),(0,38.4)]); r=[T(rb(-1.6,1.6,14,26.5,22,28,.8,.6),rot=R('z',45+90*i)) for i in range(0)]
    b=fuse([fl,d]+[T(rb(-26.5,26.5,-1.7,1.7,22,26,1,.6),rot=R('z',90*i)) for i in(0,1)])
    return b.cut([cyl(2.7,30,(21.2*x,21.2*y,5)) for x in(-1,1) for y in(-1,1)])
@cached
def val_coil():
    c=fuse(cyl(20.55,42.5,(0,0,39)),rb(-26.15,0,-17.5,17.5,47,81.5,2,0,'x')); c=c.removeSplitter(); c=fil(c,1.4,lambda e:at('z',81.5)(e)); c=fil(c,1.4,lambda e:e.CenterOfMass.x<-10 and not par('z')(e) and e.Length>8 and e.CenterOfMass.z<80 or at('z',39)(e))
    return c
@cached
def val_top(): return fuse(ngon(17.5,6,4.2),T(thread(12.7,1.27,7.1,0,1),0,0,0)).cut(box(-8,8,-.7,.7,5.4,9))
@cached
def din_plug(): 
    b=rb(-55,-26.3,-14,14,52,79.5,3,1.6,'x'); b=b.cut(rev([(0,0),(3,0),(3,1.6),(0,1.6)]).copy().transformed(App.Matrix()) if False else T(cyl(3.1,2,(0,0,0)),-55.1,0,65.6,R('y',90)))
    return b
def valve(cable=True):
    o=[S(val_body(),'nylon',.12,val_body_c()),S(rb(-27.8,27.8,-27.8,27.8,16.2,17.6,7,.3),'rubber',.004),S(val_bonnet(),'nylon',.05),S(val_coil(),'coil',.18),S(T(val_top(),0,0,81.5),'zinc',.02,cyl(8.7,7.1,(0,0,81.5)))]
    for x in(-1,1):
        for y in(-1,1): o+=[S(T(hexb(5,20),21.2*x,21.2*y,23),'zinc',.004,cyl(4.4,3.5,(21.2*x,21.2*y,23))),S(T(nut(5),21.2*x,21.2*y,3.8),'zinc',.001,cyl(4.4,4.7,(21.2*x,21.2*y,3.8)))]
    o+=[S(din_plug(),'pp',.02),S(T(rev([(0,0),(2.9,0),(2.9,1.6,.5),(0,1.6)]).cut(box(-.4,.4,-4,4,1,3)),-53.6,0,65.6,R('y',-90)),'zinc',.001)]
    return o
@cached
def din_gland(): return gland(15.2,1.41,17,5,19,1)
# ---------------------------------------------------------------- SHURflo 2088-474-144: 218 x 127 x 112, port centre 52 above the feet. Port axis on x at 0, motor towards +y
@cached
def sh_motor():
    b=rev([(0,42),(37.5,42),(37.5,158,1),(36.5,160,1),(36.5,164,4),(12,166,3),(12,170,1.5),(9,175,1.5),(0,175)]); b=T(b,0,0,0,R('x',-90)); return b
@cached
def sh_label(): return rev([(37.52,70),(37.8,70),(37.8,135),(37.52,135)],150)
@cached
def sh_head():
    lob=[cyl(39,30,(0,12,0),'y')]
    for i in range(5):
        a=math.radians(90+72*i); x,z=46*math.cos(a),46*math.sin(a); lob.append(T(rb(-8.5,8.5,-46,8.5 if i==0 else 7,0,30,7,0),0,42,0,R('x',90)).copy().rotated(V(0,0,0),V(0,1,0),0) if False else fuse(cyl(8,30,(x,12,z),'y'),T(rb(0,46,-8,8,12,42,0,0),0,0,0,R('x',-90)).copy()) if False else cyl(8,30,(x,12,z),'y'))
        d=V(x,0,z); d.normalize(); n=V(-d.z,0,d.x); pts=[V(0,12,0)+n*8,V(0,12,0)-n*8,V(x,12,z)-n*8,V(x,12,z)+n*8]; lob.append(Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,30,0)))
    h=fuse(lob); h=fil(h,1.6,lambda e:at('y',12)(e) or at('y',42)(e)); return h.cut(rev([(38,26.6),(80,26.6),(80,27.4),(38,27.4)]).copy()) if False else h
@cached
def sh_front():
    f=rev([(0,-14),(30,-14,4),(37,-4,5),(37,12.5),(0,12.5)]); f=T(f,0,0,0,R('x',-90)); f=fuse(f,rb(-46,46,-14.5,14.5,-14.5,14.5,8,1.5,'x'))
    return f
@cached
def sh_ports():
    a=T(thread(21.336,1.8143,17.6,0,1),45.9,0,0,R('y',90)); b=T(thread(21.336,1.8143,17.6,0,1),-45.9,0,0,R('y',-90)); return fuse(a,b).cut(cyl(7,140,(-70,0,0),'x'))
@cached
def sh_switch():
    b=rb(-24,24,-41.5,-13,-23,29,5,1.8,'y'); return fuse(b,rb(-14,14,-43,-38,-12,12,8,.7,'y'),rb(-30,-20,-36,-18,6,24,2,1)).cut([cyl(1.5,3,(x,-42,z),'y') for x in(-19,19) for z in(-18,24)])
@cached
def sh_base():
    p=rb(-62,62,54,142,-43.5,-41,8,.8); p=p.cut([cyl(3,6,(x*53.5,y,-46)) for x in(-1,1) for y in(67,130)]); sd=[rb(x-1.2,x+1.2,58,138,-43,-22,1,.6) for x in(-30,30)]; q=fuse([p]+sd); return q.cut(cyl(37.7,120,(0,40,0),'y'))
@cached
def sh_foot(): return rev([(2.6,0),(7.5,0,1.2),(9.6,9,1.2),(9.6,12.5,1),(6,12.5),(6,14),(2.6,14)])
def shurflo():
    o=[S(sh_motor(),'motorp',1.35),S(T(sh_label(),0,0,0,R('x',-90).multiply(R('z',195))),'labelw',.002),S(sh_head(),'pp',.33),S(sh_front(),'pp',.22),S(sh_ports(),'pp',.03,fuse(cyl(10.7,17.6,(45.9,0,0),'x'),cyl(10.7,17.6,(-63.5,0,0),'x'))),S(sh_switch(),'grey',.08),S(sh_base(),'zinc',.14)]
    for x in(-1,1):
        for y in(67,130): o+=[S(T(sh_foot(),x*53.5,y,-52),'rubber',.005),S(T(bhs(5,12),x*53.5,y,-39.9),'zinc',.002,cyl(4.8,2.8,(x*53.5,y,-39.9))),S(T(washer(5),x*53.5,y,-41),'zinc',.001)]
    for i in range(5):
        a=math.radians(90+72*i); x,z=46*math.cos(a),46*math.sin(a); o+=[S(T(bhs(5,16),x,12,z,R('x',90)),'zinc',.003,cyl(4.8,2.8,(x,12,z),'y',-1)),S(T(nut(5),x,42,z,R('x',-90)),'zinc',.001,cyl(4.4,4.7,(x,42,z),'y'))]
    for k,(x,f) in enumerate(((-22,'redw'),(-27,'pp'))): o.append(S(tube([(x,-30,24),(x,-30,38+k*3),(x,30,38+k*3),(x-14,60,20),(x-14,75,20)],2.6,0,7),f,.004))
    return o
# ---------------------------------------------------------------- Gems FT-110 turbine meter: 55 long, 17 wide, 30 high, 3/8 NPT ends. Flow along x
@cached
def ft110_b():
    b=cyl(8.1,28.8,(-14.4,0,0),'x').fuse([rb(-8.5,8.5,-8.5,8.5,-6,13.5,1.5,.8)]+[T(npt('3/8',13.3).cut(cyl(5.4,20,(0,0,-1))),s*14.2,0,0,R('y',90*s)) for s in(1,-1)]); return b.cut(cyl(5.39,28.6,(-14.3,0,0),'x'))
@cached
def ft110_t(): return fuse(rb(-8.4,8.4,-8.2,8.2,13.5,21.5,1.6,1.2),cyl(3.4,5,(8,0,17.5),'x'))
def ft110():
    return [S(ft110_b(),'nylon',.03,fuse(cyl(8.6,55,(-27.5,0,0),'x'),rb(-8.5,8.5,-8.5,8.5,-6,13.5,1.5,0))),S(ft110_t(),'smoke',.01),S(tube([(12,0,17.5),(22,0,17.5),(26,0,26),(26,0,40)],4.2,0,7),'cable',.01)]
# ---------------------------------------------------------------- Seeed S-pH-01 (160 long, 3/4 NPT) and 314990634 EC (133 long, 1/2 NPT). Cell face at z=0, tip down
@cached
def ph_body():
    t=rev([(0,-14.5),(11.6,-14.5),(11.2,-44,1),(8.4,-44,1),(8.4,-26),(0,-26)]); t=t.cut([rb(-3.4,3.4,-20,20,-50,-32,3,0,'y'),rb(-20,20,-3.4,3.4,-50,-32,3,0,'x')]); th=T(npt('3/4',20),0,0,5.5,R('x',180))
    b=rev([(0,5),(14.2,5),(15,8,1.2),(15,60,40),(13.2,95.5,1.2),(0,95.5)]); b=b.cut([rb(12.6,20,-7,7,18,80,5,0,'x')]).cut([rb(-20,-12.6,-7,7,18,80,5,0,'x')]); b=fil(b,.6,lambda e:e.Length>30 and abs(abs(e.CenterOfMass.y)-7)<.3 and 25<e.CenterOfMass.z<75)
    return fuse(t,th,b,T(npt('3/4',20),0,0,95.3))
@cached
def ph_body_c(): return fuse(cyl(13.4,20,(0,0,-14.5)),cyl(11.6,30,(0,0,-44.5)),cyl(15,90.5,(0,0,5)),cyl(13.4,20,(0,0,95.3)))
def ph_probe(ring='blue'):
    return [S(ph_body(),'dark',.16,ph_body_c()),S(fuse(cyl(3,8,(0,0,-34)),Part.makeSphere(4.6,V(0,0,-36))),'glassb',.01),S(rev([(13,86,.5),(14.7,86,.5),(14.7,91,.5),(13,91,.5)]),ring,.002),S(rev([(2.9,115,.4),(6.5,115,.8),(4.2,131,.8),(2.9,131)]),'rubber',.005)]
@cached
def ec_body():
    b=fuse(T(npt('1/2',18),0,0,6,R('x',180)),T(ngon(27,6,9),0,0,6),rev([(0,14.5),(12.5,14.5),(15.5,17,1.5),(15.5,30,1.5),(11,34,1),(11,37,.8),(0,37)])); return b
def ec_probe():
    return [S(ec_body(),'dark',.05,fuse(cyl(10.7,18,(0,0,-12)),cyl(15.6,31,(0,0,6)))),S(rev([(4.6,-87,.3),(6.35,-87,.4),(6.35,-11.5),(4.6,-11.5)]).cut([cyl(2.5,20,(-10,0,-72),'x')]),'ss',.05),S(rev([(2.9,36.5),(8.5,36.5,.8),(5,46,1),(2.9,46)]),'redm',.004)]
# ---------------------------------------------------------------- 22 mm panel devices. Panel face at z=0, front is +Z
@cached
def es_head(): return rev([(0,9),(9.5,9),(9.5,16,1),(12.5,24,2),(18.6,27,1.5),(20,30,2),(20,39,3.5),(13,45.3,5),(0,45.3)])
@cached
def es_arrows():
    o=[]
    for k in(0,180):
        a=rev([(8.2,45.2),(10.6,45.2),(10.6,45.55),(8.2,45.55)],95); h=Part.Face(Part.makePolygon([V(6.6,0,45.2),V(12.2,0,45.2),V(9.4,-4.4,45.2),V(6.6,0,45.2)])).extrude(V(0,0,.35)); o+=[T(a,rot=R('z',k)),T(h,rot=R('z',k))]
    return C(*o)
@cached
def ringtext(s,r,size,a0,step,h=.25):
    o=[]
    for i,ch in enumerate(s):
        if ch==' ': continue
        t=T(ftxt(ch,size,h),0,r,0); o.append(T(t,rot=R('z',a0-step*i)))
    return C(*o)
def estop():
    return [S(rev([(11.3,0),(37,0,.5),(37,1.6,.7),(11.3,1.6)]),'yel',.01),S(T(ringtext('EMERGENCY',27,6,68,17),0,0,1.55),'ink',0),S(T(ringtext('STOP',-33.5,5.5,-20,-13.5),0,0,1.55),'ink',0),S(rev([(11,1.6),(15.5,1.6,.4),(15,9,1.5),(9,9.5,.5),(9,1.6)]),'pp',.02),S(es_head(),'redm',.04),S(es_arrows(),'labelw',0),
        S(fuse(T(thread(22,1.5,14,0,0),0,0,-14.5),rb(-15,15,-20,20,-26.3,-13,4,1)),'pp',.03,rb(-15,15,-20,20,-26.3,0,4,0)),S(fuse(rb(-14.6,-.4,-19,19,-48,-26.4,1.5,.8),rb(.4,14.6,-19,19,-48,-26.4,1.5,.8)),'absl',.03)]
def lamp(col):
    return [S(rev([(11.2,0),(14.75,0,.3),(14.75,2.4,.8),(12.6,4.6,.8),(11.2,4.6)]),'chrome',.01),S(rev([(0,.2),(11.1,.2),(11.1,6,.5),(9.5,12.4,2.5),(0,13.4)]).cut([rev([(3+2*i,12.6),(3.7+2*i,12.6),(3.7+2*i,14.2),(3+2*i,14.2)]) for i in range(3)]),col,.01),S(fuse(T(thread(22,1.5,11,0,0),0,0,-11),rev([(0,-50.3),(10.1,-50.3,1),(10.1,-11),(0,-11)])),'pp',.02,cyl(11,50.3,(0,0,-50.3)))]
def button(col,txt=None):
    o=[S(rev([(10.2,0),(14.75,0,.3),(14.75,4,1),(12.2,9.4,1),(10.2,9.4)]),'chrome',.012),S(rev([(0,.2),(10,.2),(10,10.6,1.2),(0,11)]),col,.008),S(fuse(T(thread(22,1.5,11,0,0),0,0,-11),rb(-15,15,-20,20,-49.7,-11,2,1)),'pp',.03,fuse(cyl(11,12,(0,0,-12)),rb(-15,15,-20,20,-49.7,-11,2,0)))]
    if txt: o.append(S(T(ftxt(txt,5),0,0,10.9),'labelw',0))
    return o
# ---------------------------------------------------------------- 1/2 in push-fit bulkhead (John Guest PP1216W pattern, 1.06 in hole). Panel outer face z=0, outside +Z
@cached
def jgb_body(): 
    b=fuse(rev([(0,0),(17,0,.4),(17,4,.8),(0,4)]),rev([(0,3.5),(12.2,3.5),(12.2,17,1.5),(0,17)]),T(thread(26.5,1.5,29.2,0,1),0,0,.2,R('x',180)).common(box(-12,12,-20,20,-40,5))); return b.cut([cyl(6.4,80,(0,0,-50)),rev([(0,13.5),(9.6,13.5),(9.6,18),(0,18)]),rev([(0,-25.2),(9.6,-25.2),(9.6,-30),(0,-30)])])
@cached
def collet(): 
    c=rev([(6.45,-3),(8.2,-3),(8.2,1.6),(9.4,1.8,.3),(9.4,4.2,.7),(6.45,4.2,.5)]); return c.cut([T(box(6,10,-.5,.5,-4,.5),rot=R('z',60*i)) for i in range(6)])
def jgb(col='blue'): return [S(jgb_body(),'ppw',.02,fuse(cyl(17,4),cyl(12.2,17),cyl(13.3,29.2,(0,0,-29.2)).common(box(-12,12,-20,20,-40,5))).cut(cyl(6.4,80,(0,0,-50)))),S(T(nut(26.5,False,33,6.5,1.5),0,0,-9.6),'ss',.03,cyl(19,6.5,(0,0,-9.6)).cut(cyl(13.4,8,(0,0,-10)))),S(rev([(13.4,-3.95,.1),(16.9,-3.95,.3),(16.9,-3.05,.3),(13.4,-3.05,.1)]),'rubber',.001),S(T(collet(),0,0,15),col,.002),S(T(collet(),0,0,-27.2,R('x',180)),col,.002)]
# ---------------------------------------------------------------- push-fit adaptors on 3/8 NPT ports for 1/2 in tube. Valve face at z=0, outwards +Z
@cached
def jgs_b(): return fuse(T(npt('3/8',10.3),0,0,0,R('x',180)) if False else T(npt('3/8',10.3),0,0,.2,R('x',180)),ngon(22,6,7),rev([(0,6.8),(10.8,6.8),(10.8,24,1.2),(0,24)])).cut([cyl(6.4,20,(0,0,8)),cyl(5,30,(0,0,-12)),rev([(0,20.5),(9.4,20.5),(9.4,25),(0,25)])])
def jgs(col='labelw'): return [S(jgs_b(),'ppw',.015,fuse(cyl(8.5,10.2,(0,0,-10)),cyl(12.6,7),cyl(10.8,24)).cut(cyl(6.4,30,(0,0,7.5)))),S(T(collet(),0,0,22.2),'grey',.002)]
@cached
def jge_b():
    b=fuse(T(npt('3/8',10.3),0,0,.2,R('x',180)),ngon(20,6,6),cyl(9.6,17,(0,0,5)),Part.makeSphere(10.6,V(0,0,16.6)),rev([(0,0),(10.6,0),(10.6,21,1.2),(0,21)]).copy() if False else T(rev([(0,0),(10.6,0),(10.6,22,1.2),(0,22)]),0,0,16.6,R('y',90))); return b.cut([cyl(5,28,(0,0,-12)),cyl(6.4,30,(6,0,16.6),'x'),cyl(9.4,6,(18.5,0,16.6),'x')])
def jge(): return [S(jge_b(),'ppw',.02,fuse(cyl(8.5,10.2,(0,0,-10)),cyl(11.5,6),cyl(10.6,16.6),Part.makeSphere(10.6,V(0,0,16.6)),cyl(10.6,22,(0,0,16.6),'x')).cut(cyl(6.4,30,(6,0,16.6),'x'))),S(T(collet(),20.2,0,16.6,R('y',90)),'grey',.002)]
@cached
def elbow(r=10.6,b=6.4,L=22):
    "push-fit elbow, ends along +x and +z, centre at the origin"
    e=lambda:rev([(0,0),(r,0),(r,L,1.2),(0,L)]); return fuse([Part.makeSphere(r,V(0,0,0)),T(e(),rot=R('y',90)),e()]).cut([cyl(b,L,(b,0,0),'x'),cyl(b,L,(0,0,b)),cyl(b*.75,L,(0,0,0),'x'),cyl(b*.75,L)])
@cached
def tee(r=10.6,b=6.4,L=22):
    "run along x, branch along +z"
    return fuse([T(rev([(0,-L),(r,-L,1.2),(r,L,1.2),(0,L)]),rot=R('y',90)),rev([(0,0),(r,0),(r,L,1.2),(0,L)])]).cut([cyl(b,2*L+2,(-L-1,0,0),'x'),cyl(b,L+2)])
@cached
def coupler(r=11,b=6.4,L=20,af=20): return fuse(ngon(af,6,L*.45,both=True),rev([(0,L*.4),(r*.92,L*.4),(r*.92,L,1),(0,L)])).cut(cyl(b,L+2,(0,0,-1)))
def rot2(z,x):
    "rotation taking local z to z and local x to x"
    z,x=V(*z),V(*x); y=z.cross(x); return App.Rotation(App.Placement(App.Matrix(x.x,y.x,z.x,0,x.y,y.y,z.y,0,x.z,y.z,z.z,0,0,0,0,1)).Rotation)
@cached
def swivel(id_=12.7,L=16): return fuse(ngon(27,6,14,both=True),rev([(0,13),(9.5,13),(9.5,16),(0,16)]),T(barb(id_,L),0,0,15.5)).cut([cyl(10.75,12.5,(0,0,-1)),cyl(id_/2-1.7,60,(0,0,-1))])
def swivel_c(id_=12.7,L=16): return fuse(cyl(15.6,14),cyl(id_/2+1,L+2,(0,0,14))).cut(cyl(10.75,12.5,(0,0,-1)))
def hinge(l=60,la=30,lb=30):
    "corner hinge: pin along z at the origin, leaf A along +x with its outer face at y=-4.5, leaf B along +y with its outer face at x=-4.5"
    k=[];n=5;g=.35
    for i in range(n): k.append(rev([(0,-l/2+i*l/n+g/2),(4.5,-l/2+i*l/n+g/2,.5),(4.5,-l/2+(i+1)*l/n-g/2,.5),(0,-l/2+(i+1)*l/n-g/2)]))
    A_=rb(0,la,-4.5,-2.5,-l/2,l/2,3,.5,'y').cut([box(-1,5.2,-5,5,-l/2+i*l/n-.2,-l/2+(i+1)*l/n+.2) for i in(1,3)]); B_=rb(-4.5,-2.5,0,lb,-l/2,l/2,3,.5,'x').cut([box(-5,5,-1,5.2,-l/2+i*l/n-.2,-l/2+(i+1)*l/n+.2) for i in(0,2,4)])
    return fuse([A_]+[k[i] for i in(0,2,4)]),fuse([B_]+[k[i] for i in(1,3)])
# ---------------------------------------------------------------- lift eye DIN 580 M10
@cached
def eye580(): 
    a=Part.makeTorus(17.5,5,V(0,0,27.5),V(1,0,0)); b=rev([(0,0),(12.5,0,1),(12.5,5,1.5),(8,10,3),(0,10)]); return fuse(a,b,cyl(6.5,7,(0,0,6)),T(thread(10,1.5,17,1,0),0,0,-16.9))
def eye(): return [S(eye580(),'ss',.11,fuse(Part.makeTorus(17.5,5,V(0,0,27.5),V(1,0,0)),cyl(12.5,10),cyl(5,17,(0,0,-17))))]
# ---------------------------------------------------------------- wing-knob compression latch, Southco E3-10-504-50 size: 47.5 x 37.5 x 22, 22.5 hole. Door face z=0, outside +Z
@cached
def e3_wing():
    w=ext([(-23.75,-5,4.5),(-10,-8,6),(10,-8,6),(23.75,-5,4.5),(23.75,5,4.5),(10,8,6),(-10,8,6),(-23.75,5,4.5)],13.2,2.4); return T(w,0,0,8.8)
@cached
def e3_cam(): return fuse(rb(-8,8,-8,34,-32,-28.5,5,1),rb(-8,8,28,34,-30,-25,2.5,1))
def e3():
    return [S(rev([(0,0),(18.75,0,.6),(18.75,2.6,1.5),(14.5,7.4,1.5),(14.5,9,.4),(0,9)]),'chromeb',.05),S(e3_wing(),'chromeb',.05),S(T(thread(22,1.5,24,0,1),0,0,.2,R('x',180)),'zinc',.05,cyl(11,24,(0,0,-24))),S(T(nut(22.3,False,27,5,1.5),0,0,-14.3),'zinc',.01,cyl(15,5,(0,0,-14.3))),S(fuse(cyl(4,14,(0,0,-37)),T(nut(8),0,0,-39)),'zinc',.01),S(e3_cam(),'zinc',.03),S(rev([(11.4,-.9),(18.3,-.9,.3),(18.3,0),(11.4,0)]),'rubber',.001)]
# ---------------------------------------------------------------- Mean Well GST360A24-C6P: 220 x 95 x 46, IEC 320-C14. Long axis y, base z=0
@cached
def psu_case():
    b=rb(-47.5,47.5,0,220,0,46,9,2.5,'y'); g=[]
    for i in range(23): y=24+i*7.6; g.append(rb(-60,60,y,y+3.6,44.4,50,0,0)); 
    for i in range(23): y=24+i*7.6; g+=[rb(-50,-46.1,y,y+3.6,9,37,0,0),rb(46.1,50,y,y+3.6,9,37,0,0)]
    b=b.cut(g); b=b.cut(rb(-14,14,-1,14,12,34,3.5,0,'y')).cut(rev([(0,45),(2.6,45),(2.6,47),(0,47)]).copy()) if False else b.cut(rb(-14,14,-1,14,12,34,3.5,0,'y'))
    return b
def psu():
    pins=fuse([rb(-.9+x,.9+x,2,14,z-2,z+2,.5,.3) for x,z in((-7,22),(0,26),(7,22))])
    plug=fuse(rb(-13.2,13.2,-26,12,13,33,3.3,1,'y'),rb(-10,10,-34,-25,15,31,4,1.5,'y')); lead=tube([(0,-32,23),(0,-46,23),(0,-60,8),(0,-60,-20)],8.6,0,14)
    return [S(psu_case(),'pp',1.45),S(pins,'brass',.01),S(rev([(0,0),(2.5,0),(2.5,.6,.2),(0,.6)]).copy() if False else T(rev([(0,0),(2.5,0),(2.5,.8,.3),(0,.8)]),30,210,46-.1),'lens_g',0),S(rb(-34,34,195,205,45.9,46.15,2,0),'labelw',0),
        S(T(rev([(0,0),(9,0,1),(8,6,1),(5.6,22,1),(0,22)]).cut([rev([(6.3,6+4*i),(12,6+4*i),(12,8+4*i),(6.3,8+4*i)]) for i in range(4)]),0,219.8,22,R('x',-90)),'rubber',.01)]
# ---------------------------------------------------------------- Seeed reTerminal DM front, 259.4 x 191 x 42.2. Panel face z=0, x width, y height
@cached
def dm_frame():
    f=rb(-129.7,129.7,-95.5,95.5,0,6.5,9,2.2); f=f.cut(rb(-119,119,-69,87,5.2,8,5,0)); 
    for x0 in(-112,): f=f.cut(rb(x0,x0+20,-84.6,-81.4,5.9,8,1.5,0))
    for x0,w in((22,22),(56,22),(90,22)): f=f.cut(rb(x0,x0+w,-84.6,-81.4,5.9,8,1.5,0))
    for x in(-78,-68,-58): f=f.cut(cyl(1.5,3,(x,-83,5.7)))
    return f
def reterm():
    o=[S(dm_frame(),'silver',.55),S(rb(-118.7,118.7,-68.7,86.7,5.25,6.35,4.8,.4),'glassk',.1),S(rb(-108.48,108.48,-58.8,76.8,6.36,6.40,1,0),'screen',0),S(rb(-122,122,-88,88,-35.7,-.05,6,2),'silver',1.15),S(rb(-125,125,-91,91,-2.4,-.9,6,.3).cut(rb(-121.5,121.5,-87.5,87.5,-3,0,5,0)),'rubber',.01)]
    for i,c in enumerate(('lens_g','lens_a','lens_b')): o.append(S(cyl(1.3,.5,(-78+10*i,-83,5.9)),c,0))
    for x in(-121.8,121.8):
        for y in(-50,50): o.append(S(fuse(rb(min(x,x*1.02)-4,max(x,x*1.02)+4,y-8,y+8,-20,-8,2,1)),'zinc',.01))
    return o
# ---------------------------------------------------------------- small ball valve with lever, flow along x. d: body radius
@cached
def bv_body(r,L): return fuse(cyl(r*.72,L,(-L/2,0,0),'x'),T(ngon(r*1.75,6,L*.2,both=True),-L/2,0,0,R('y',90)),T(ngon(r*1.75,6,L*.2,both=True),L*.3,0,0,R('y',90)),Part.makeSphere(r,V(0,0,0)),rev([(0,0),(r*.55,0),(r*.55,r*1.25,.4),(0,r*1.25)]))
@cached
def bv_lever(r,l): return fuse(rb(-r*.8,l,-r*.45,r*.45,r*1.25,r*1.25+2.2,r*.42,.8),rev([(0,r*1.25),(r*.62,r*1.25),(r*.62,r*1.25+3.6,.6),(0,r*1.25+3.6)]),rb(l-6,l,-r*.45,r*.45,r*1.25,r*1.25+4.4,min(r*.42,2.6),1.0))
def ballvalve(r,L,l,col='redm',f='pp',cross=False): return [S(bv_body(r,L),f,.03),S(T(bv_lever(r,l),rot=R('z',90 if cross else 0)),col,.01)]
# ---------------------------------------------------------------- caps, necks and bottles
@cached
def capk(ro,h,T_,p,turns,n=40,rr=.9,top=2.2,dish=1.2):
    "ribbed screw cap: open end at z=0, real internal thread for a bead of diameter T_"
    c=rev([(0,0),(ro,0,.5),(ro,h,1.8),(ro*.72,h,.8),(ro*.7,h-dish,.6),(0,h-dish)]).cut(knurl(ro+rr*.45,h-4.2,n,rr,1.6)); r=T_/2-1.0; g=_ridge_in(r,p,turns+.4); b=cyl(r,h-dish-top+2,(0,0,-2)); t=b.fuse(g); assert t.Volume>b.Volume+10,'cap thread lost'; c=c.cut(t).cut(rev([(0,-1),(T_/2+.4,-1),(T_/2+.4,.8),(r-.03,1.6),(0,1.6)])); return c
def _ridge_in(r,p,turns):
    "helical groove cut into the bore of a cap, so the ridge left between turns is the cap thread"
    d=1.35; hw=p*.33; q=r+.05; h=Part.makeHelix(p,p*turns,q,0); h.translate(V(0,0,1.2+hw)); w=Part.makePolygon([V(r-.6,0,1.2),V(q,0,1.2),V(r+d,0,1.2+.55),V(r+d,0,1.2+2*hw-.55),V(q,0,1.2+2*hw),V(r-.6,0,1.2+2*hw),V(r-.6,0,1.2)]); s=Part.Wire(h).makePipeShell([w],True,True); return s if s.Volume>0 else s.reversed()
