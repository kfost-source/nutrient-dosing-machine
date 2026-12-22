"""Angled pictures of layout 3 with Blender's bpy. usage: python v3_render.py VIEW OUT.png [samples] [width] [height]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rlib import *; from rlib import _me
import re
H=os.path.dirname(os.path.abspath(__file__)); M=os.environ.get('V3OUT',os.path.join(H,'build','mesh')); view,out=sys.argv[1:3]; sm=int(sys.argv[3]) if len(sys.argv)>3 else 48; w=int(sys.argv[4]) if len(sys.argv)>4 else 1600; h=int(sys.argv[5]) if len(sys.argv)>5 else 1200
OPENV=('front door','service door','deck','work top','outlet panel','rear skin','lights')
VIEWS=dict(   # camera, target, lens, hidden systems, hidden names
 front=((2.05,-2.45,1.62),(.485,.27,.515),60,(),()),
 screen=((-1.75,-1.95,1.60),(.47,.26,.53),60,(),()),
 open=((1.75,-2.55,1.50),(.485,.27,.51),60,('front door','service door','rear skin'),()),
 openp=((1.75,-2.55,1.50),(.485,.27,.51),60,('front door','service door','rear skin','outlet panel'),()),
 rear=((-1.2,2.75,1.7),(.47,.29,.52),60,(),()),
 valves=((1.42,-.42,.80),(.86,.25,.42),62,('front door','service door','outlet panel'),('Post front 885',)),
 valve1=((1.10,-.30,.56),(.84,.10,.42),70,('front door','service door','outlet panel'),('Post front 885','Shelf rail front')),
 pumps=((.62,-.62,.92),(.46,.08,.66),58,('front door',),()),
 pump2=((.02,-.62,.62),(.30,.18,.46),52,('front door','plate','EN-01','hose','wand','CV-W','FC-01','PS-01','wand line','WV-01','L-14 wand feed'),('Post front 170',)),
 cap=((.72,-.22,1.42),(.60,.27,1.045),58,(),()),
 thread=((.93,-.19,1.115),(.813,.09,1.035),72,('handle outlet end','lift eye','acid cover','front door','service door'),()),
 probes=((.52,-.50,.66),(.42,.07,.42),55,('front door',),()),
 panel=((-.72,-.16,1.02),(.02,.29,.80),58,(),()),
 caster=((1.30,-.50,.30),(.88,.05,.12),62,(),()),
 latch=((.98,-.42,.60),(.868,0,.445),75,(),()),
 inlet=((.02,1.02,.80),(.24,.55,.585),62,(),()),
 handle=((1.28,-.36,1.28),(.90,.08,1.0),62,(),()),
 cover=((1.36,-.42,1.40),(.80,.17,1.0),62,(),()),
 glands=((-.72,.95,.52),(.10,.42,.36),60,('care cabinet',),()),
 tray=((1.55,-1.95,1.15),(.52,-.02,.33),58,(),()),
 pumpbox=((.56,-.56,.755),(.335,.11,.693),78,('front door','DP-A','DP-B','DP-C','L-SA','L-SB','L-SC','L-DA','L-DB','L-DC'),('DB-01 lid','DB-01 lid seal','Lid screw M4x12','Sealing washer M4','Tag DP-A','Tag DP-B','Tag DP-C')),
 scalebox=((.05,1.02,.62),(.285,.53,.40),64,('rear skin',),()),
 wires=((1.02,-.42,1.50),(.60,.19,.96),58,('front door','deck','work top','acid cover','paddle'),('Top rail front','TK-A lid','TK-B lid','TK-C lid','TK-A keyed filler plate','TK-B keyed filler plate','TK-C keyed filler plate','TK-A lid badge','TK-B lid badge','TK-C lid badge','TK-A lid letter','TK-B lid letter','TK-C lid letter','Rivet nut M5')),
 guard=((-.62,.02,.98),(.10,.31,.885),75,(),()),
 inside=((-1.0,-.75,1.15),(.09,.28,.70),58,(),()))
cam,tgt,lens,hs,hn=VIEWS[view]
idx=json.load(open(M+'/index.json')); scene(w,h,sm)
with bpy.data.libraries.load(M+'/pack.blend') as (a_,b_): b_.meshes=list(a_.meshes)
for me_ in bpy.data.meshes: _me[me_.name]=me_; len(me_.materials) or me_.materials.append(None)
SL_=[0]
for q in idx:
    if q['grp']=='Fluids' and not (view=='never'): continue
    if q['sys'] in hs or q['name'] in hn: continue
    if view in('valves','valve1') and q['m'][0][3]>.88 and q['m'][1][3]<.03: continue
    if view in('inside','guard') and q['name'] in('Enclosure door','Enclosure door gasket','E-stop recess cup','Lamp label','Reset label','Door lock, 3 mm double bar') : continue
    if view in('inside','guard') and (q['name'].startswith(('HMI','E-stop','Lamp','Reset','QS-1','Main switch','H4'))): continue
    m=[r[:] for r in q['m']]
    if (view=='cap' and q['name'] in('TK-C lid','TK-C lid badge','TK-C lid letter')) or (view=='thread' and q['name'] in('BT-D cap','BT-D cap text')):   # lid lifted and tipped back to show the thread
        px,py,pz=(.643,.280,.045+.600+.318+.034) if view=='cap' else (.8135,.090,.045+.930+.036); lift,tl=((-.02,.09,.12),-58) if view=='cap' else ((-.042,.040,.044),-74)
        M_=Matrix.Translation((px+lift[0],py+lift[1],pz+lift[2]))@Matrix.Rotation(math.radians(tl),4,'X')@Matrix.Translation((-px,-py,-pz)); m=[list(r_) for r_ in (M_@Matrix(m))]
    if view=='tray' and (q['sys']=='tray' or q['name']=='Tray stop lug'):
        sl=q['name']=='Tray slide, 550 mm'; SL_[0]+=sl; f_=(0,.5,1)[(SL_[0]-1)%3] if sl else 1; m[1][3]-=.40*f_
    if q['fin']=='screen' and q['name'].startswith('HMI'):
        me=bpy.data.meshes.new('scr'); zc=(370+455+34)/1000; yc=.280; x=-.00655; hw,y0,y1=.10848,zc-.0588,zc+.0768; me.from_pydata([(x,yc+hw,y0),(x,yc-hw,y0),(x,yc-hw,y1),(x,yc+hw,y1)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; o=bpy.data.objects.new('scr',me); bpy.context.scene.collection.objects.link(o)
        mt=bpy.data.materials.new('scr'); mt.use_nodes=True; nt=mt.node_tree; b=nt.nodes['Principled BSDF']; tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(H+'/screen.png'); nt.links.new(tx.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.0; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Roughness'].default_value=.12; o.data.materials.append(mt); continue
    add(q['f'][:-4],q['fin'],m,q['name'])
k=1.0
area((-.8,-2.3,2.7),(.5,.3,.5),1.7,62*k); area((2.9,-1.0,1.9),(.5,.3,.5),1.4,34*k); area((.6,2.5,2.7),(.5,.3,.7),1.5,34*k); area((-2.4,.1,1.7),(.2,.3,.6),1.3,22 if view in('front','open') else 34)
if view=='thread': area((.45,-.05,1.12),(.81,.09,1.03),.05,1.1); area((.70,-.10,1.03),(.78,.13,1.10),.03,.35)
if view in('valves','valve1','probes','pumps','pump2','latch','caster','inside','pumpbox','guard','scalebox','wires'): area(tuple(c+d for c,d in zip(cam,(-.25,-.15,.35))),tgt,.35,2.2)
sc_=bpy.context.scene; sc_.cycles.max_bounces=6; sc_.cycles.transparent_max_bounces=14; sc_.cycles.caustics_reflective=False; sc_.cycles.caustics_refractive=False
camera(cam,tgt,lens,dof={'valve1':9,'cap':13,'thread':13,'latch':11,'caster':11,'handle':12,'inlet':12}.get(view)); go(out)
