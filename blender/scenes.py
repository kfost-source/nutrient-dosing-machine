"""Exploded view, doorway with scale figure, greenhouse. usage: python3 scenes.py names WxHxSPP outdir threshold"""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from studio import *
import random,bmesh
def link(o): bpy.context.scene.collection.objects.link(o); return o
def simple(name,col,rough=.5,metal=0,bumpy=None,**k):
    m,n,b=mats.nt(name); mats.setv(b,col=col,rough=rough,metal=metal,**k)
    if bumpy: mats.bump(n,b,*bumpy)
    return m
def box(name,a,b,m,bev=0):
    v=[(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(m); o=link(bpy.data.objects.new(name,me))
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3
    return o
def rod(name,p,q,r,m,r2=None,seg=20):
    p,q=Vector(p),Vector(q); d=q-p; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r2 if r2 is not None else r,depth=d.length)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [setattr(x,'use_smooth',True) for x in me.polygons]
    try: me.set_sharp_from_angle(angle=.7)
    except Exception: pass
    me.materials.append(m); o=link(bpy.data.objects.new(name,me)); o.location=(p+q)/2; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
def tube(name,pts,r,m):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for b,p in zip(s.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    c.materials.append(m); return link(bpy.data.objects.new(name,c))
# ---------- exploded ----------
EX={'Frame':(0,0,0),'Casters':(0,0,-.28),'Drip tray':(0,-.70,-.30),'Handles':(0,0,.95),'Stock tanks':(0,0,.42),'Fluids':(0,0,0),'Instruments':(0,0,.0),'Dosing pumps':(0,-.50,.16),'Tubing':(0,0,0),
 'Adjustment cartridges':(.52,0,.42),'Mixing tank':(0,-.62,-.02),'Delivery pump':(0,.42,-.02),'Fittings':(0,0,0),'Valves':(.36,0,0),'Water inlet':(0,.62,0),'Outlet manifolds':(.36,0,0),'AC adapter':(-.35,0,-.12),'Enclosure':(-.62,0,0),'Control panel':(-.62,0,0),'Panel wiring':(-.62,0,0),'Cables':(0,0,0),'Fasteners':(0,0,0)}
def off(p):
    g=p['grp']; n=p['name']; c=p['cog']; z=c[2]
    if n.startswith(('Enclosure door','Door lock','HMI','ES-01','Lamp','Lens','Reset','Nameplate','Hazard','E-stop','BZ-01')) or p['bb'][3]<62 and g in('Enclosure','Labels') : return (-1.05,0,0)
    if n=='Bay divider': return (0,0,0)
    if n.startswith('Rear'): return (0,1.05,0)
    if n.startswith('Top deck') or n.startswith('Deck label') : return (0,0,.78)
    if n.startswith('Front door') or n=='Front door frame': return (0,-1.75,0)
    if n.startswith('Service'): return (1.0,0,.42)
    if n.startswith('Outlet panel'): return (.72,0,0)
    if n.startswith(('LT-A','LT-B','LT-C')): return (0,0,.42)
    if g=='Labels':
        t=p['tag'] or ''; b=p['bb']
        if n.startswith('BT-'): return EX['Adjustment cartridges']
        if n.startswith('Label pump'): return EX['Dosing pumps']
        if b[2]>920: return (0,0,.78)
        if b[0]>920: return (.72,0,0)
        if b[1]>540: return (0,1.05,0)
        return (0,-1.75,0) if b[1]<5 else (0,0,0)
    if g=='Fluids':
        if n.startswith('Nutrient'): return EX['Stock tanks']
        if n.startswith('Reagent'): return EX['Adjustment cartridges']
        return EX['Mixing tank']
    if g=='Instruments' and n.startswith(('LT-M','LSHH')): return EX['Mixing tank']
    if g=='Fasteners':
        if n.startswith('Rear'): return (0,1.05,0)
        return (0,0,.78) if n.startswith('Deck') else (.72,0,0) if n.startswith('Outlet') else (0,0,0)
    if g=='Skins': return (0,0,.78) if p['bb'][2]>920 else (-.3,0,0) if p['bb'][3]<200 else (.72,0,0) if p['bb'][0]>900 else (0,1.05,0) if p['bb'][1]>540 else (0,-1.05,0)
    return EX.get(g,(0,0,0))
def exploded():
    ob=machine(lambda p:p['grp'] in('Tubing','Cables') and not p['name'].startswith('JB-'))
    for o,p in ob.values():
        d=off(p); o.location=(d[0],d[1],d[2]+.32)
        if p['grp']=='Handles': o.location=(0,0,1.12)
    cyc((.12,.13,.14)); c=(.4,.2,.8)
    area((-2.6,-4.6,3.8),c,2.6,330,(1,.97,.93)); area((4.4,-2.4,2.6),c,1.6,150,(.92,.96,1),2.4); area((.5,.4,5.0),c,3.4,230); area((-3.6,2.6,2.4),c,1.2,120)
    world(); return (3.7,-6.3,4.2),(.50,-.13,.98),58,22
# ---------- scale figure ----------
def figure(at,face=1,hands=((0,0,0),(0,0,0))):
    """generic 1.75 m scale figure. at=(x,y) feet centre, faces +X when face=1. hands in world coordinates"""
    X,Y=at; f=face
    def P(x,y,z): return Vector((X+f*x,Y+y,z))
    parts=dict(skin=[],shirt=[],pants=[],shoe=[],hair=[])
    def cap(g,a,b,r1,r2,sx=1): parts[g].append((a,b,r1,r2))
    lean=.10
    hipL,hipR=P(-.02,.095,.93),P(-.02,-.095,.93); kL,kR=P(.16,.10,.50),P(-.10,-.10,.49); aL,aR=P(.16,.105,.095),P(-.36,-.105,.13)
    for h,k,a in((hipL,kL,aL),(hipR,kR,aR)): cap('pants',h,k,.092,.062); cap('pants',k,a,.063,.050)
    for a,toe in((aL,P(.33,.115,.045)),(aR,P(-.20,-.115,.045))): cap('shoe',a-Vector((f*.03,0,.045)),toe,.050,.042)
    cap('pants',P(-.02,.06,.97),P(-.02,-.06,.97),.115,.115)
    chest=1.30
    cap('shirt',P(0,.045,1.04),P(lean*.8,.075,chest),.112,.128); cap('shirt',P(0,-.045,1.04),P(lean*.8,-.075,chest),.112,.128); cap('shirt',P(lean,.14,1.405),P(lean,-.14,1.405),.066,.066)
    cap('shirt',P(lean*.9,.05,1.36),P(lean*.9,-.05,1.36),.10,.10)
    cap('skin',P(lean+.01,0,1.42),P(lean+.035,0,1.54),.056,.052)
    hd=P(lean+.055,0,1.645); cap('skin',hd+Vector((0,0,.03)),hd+Vector((f*.022,0,-.055)),.083,.058); cap('skin',hd+Vector((f*.075,0,-.01)),hd+Vector((f*.092,0,-.028)),.012,.013)
    cap('hair',hd+Vector((-f*.014,0,.042)),hd+Vector((-f*.034,0,.0)),.087,.078)
    for s,h in zip((1,-1),hands):
        sh=P(lean,s*.185,1.395); h=Vector(h); mid=(sh+h)/2+Vector((-f*.05,s*.05,-.10)); cap('shirt',sh,mid,.056,.044); w=h+(mid-h).normalized()*.085; cap('skin',mid,w,.040,.028); cap('skin',w,h,.030,.034); cap('skin',h+Vector((f*.012,-.035,.006)),h+Vector((f*.012,.035,.006)),.026,.026)
    col=dict(skin=simple('fig_skin',(.46,.27,.19),.48,sss=.12),shirt=simple('fig_shirt',(.045,.13,.17),.85,0,(420,.5,4)),pants=simple('fig_pants',(.035,.04,.055),.9,0,(380,.6,4)),shoe=simple('fig_shoe',(.02,.02,.02),.55),hair=simple('fig_hair',(.03,.02,.014),.6,0,(200,.9,6)))
    for g,L in parts.items():
        V=[];F=[]
        for a,b,r1,r2 in L:
            d=(b-a); D=d.length; q=d.to_track_quat('Z','Y'); n0=len(V); S=28; rings=[]
            for i in range(9): t=-math.pi/2+math.pi/2*i/8; rings.append((r1*math.cos(t),r1*math.sin(t)))
            for i in range(9): t=math.pi/2*i/8; rings.append((r2*math.cos(t),D+r2*math.sin(t)))
            for r,z in rings: V+=[a+q@Vector((max(r,1e-4)*math.cos(2*math.pi*j/S),max(r,1e-4)*math.sin(2*math.pi*j/S),z)) for j in range(S)]
            for i in range(len(rings)-1): F+=[(n0+i*S+j,n0+i*S+(j+1)%S,n0+(i+1)*S+(j+1)%S,n0+(i+1)*S+j) for j in range(S)]
            F.append(tuple(n0+j for j in reversed(range(S)))); F.append(tuple(n0+(len(rings)-1)*S+j for j in range(S)))
        me=bpy.data.meshes.new('Scale figure '+g); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(col[g]); o=link(bpy.data.objects.new('Scale figure '+g,me))
        r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.007; r.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.factor=.6; s.iterations=9 if g in('skin','hair') else 16
        if g in('shirt','pants'):
            t=bpy.data.textures.new('fold'+g,'CLOUDS'); t.noise_scale=.11; d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=.016; d.mid_level=.5; d.texture_coords='GLOBAL'
def doorway():
    machine()
    # opening 813 mm clear (32 in), 2032 high, wall across the travel direction at x=.62
    wall=simple('wall',(.62,.60,.56),.75,0,(300,.15,3)); trim=simple('trim',(.78,.77,.74),.4); fl=simple('floor',(.36,.35,.335),.36); mats.smudge(fl.node_tree,fl.node_tree.nodes['Principled BSDF'],.28,.5,2)
    c=.28; h=.4065; x0,x1=.95,1.07
    box('floor',(-6,-5,-.05),(6,5,0),fl); box('wall L',(x0,c+h+.03,0),(x1,5,2.9),wall); box('wall R',(x0,-5,0),(x1,c-h-.03,2.9),wall); box('wall top',(x0,c-h-.03,2.062),(x1,c+h+.03,2.9),wall)
    for s in(1,-1):
        box('jamb',(x0-.012,c+s*h if s>0 else c-h-.03,0),(x1+.012,c+h+.03 if s>0 else c-h,2.062),trim,.002)
        for xx in(x0-.018,x1): box('casing',(xx,min(c+s*h,c+s*(h+.075)),0),(xx+.018,max(c+s*h,c+s*(h+.075)),2.0315),trim,.003)
    box('head',(x0-.012,c-h,2.032),(x1+.012,c+h,2.062),trim,.002)
    for xx in(x0-.018,x1): box('casing top',(xx,c-h-.075,2.032),(xx+.018,c+h+.075,2.107),trim,.003)
    box('skirt L',(x0-.014,c+h+.075,0),(x0,5,.1),trim,.003); box('skirt R',(x0-.014,-5,0),(x0,c-h-.075,.1),trim,.003); box('side wall',(-6,3.2,0),(6,3.3,2.9),wall); box('far wall',(-3.4,-5,0),(-3.3,5,2.9),wall); box('ceiling',(-6,-5,2.9),(6,5,3),trim)
    figure((-.46,.28),1,((.028,.44,1.0),(.028,.12,1.0)))
    # machine moves into the opening: shift everything built by machine() so its nose is through the door
    for o in bpy.data.objects:
        if 'fin' in o or o.name.startswith('Scale figure'): o.location.x+=.80
    t=(.7,.2,1.0); area((-1.6,-3.2,2.7),t,2.2,120,(1,.95,.88)); area((3.6,-2.6,2.7),(1.3,.2,.7),2.0,120,(1,.96,.9)); area((3.4,2.4,2.5),(1.3,.28,.7),1.4,60,(.88,.94,1)); area((4.4,.2,1.5),(1.5,.28,.7),1.2,22)
    world((.8,.85,.9),.22); return (4.9,-1.35,1.60),(1.12,.36,.97),33,11
# ---------- greenhouse ----------
def leafmesh(name,L,W,curl,m,seg=7,wavy=.0,rnd=None):
    v=[];f=[]
    for i in range(seg+1):
        t=i/seg; w=W*math.sin(math.pi*min(1,.06+t*.94))**.7*(1-.25*t); x=L*t*math.cos(curl*t); z=L*t*math.sin(curl*t)*(1 if curl>0 else 1)
        for j,s in enumerate((-1,-.5,0,.5,1)): v.append((x,s*w/2,z+abs(s)*w*.18+wavy*w*math.sin(i*2.3+s*3)*abs(s)))
    for i in range(seg):
        for j in range(4): a=i*5+j; f.append((a,a+1,a+6,a+5))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); [setattr(p,'use_smooth',True) for p in me.polygons]; me.materials.append(m); return me
def join(name,L):
    """L: list of (mesh, matrix); returns one mesh"""
    bm=bmesh.new(); ms=[]
    for me,M in L:
        t=me.copy(); t.transform(M)
        k=[ms.index(x) if x in ms else (ms.append(x) or len(ms)-1) for x in me.materials]
        t.polygons.foreach_set('material_index',[k[0]]*len(t.polygons)); bm.from_mesh(t); bpy.data.meshes.remove(t)
    o=bpy.data.meshes.new(name); bm.to_mesh(o); bm.free(); [o.materials.append(x) for x in ms]; [setattr(p,'use_smooth',True) for p in o.polygons]; return o
def leafmat(name,c1,c2):
    m,n,b=mats.nt(name); oi=n.nodes.new('ShaderNodeObjectInfo'); tc=n.nodes.new('ShaderNodeTexCoord'); no=n.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=28; r=n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
    n.links.new(tc.outputs['Object'],no.inputs['Vector']); n.links.new(no.outputs[0],r.inputs[0]); n.links.new(r.outputs[0],b.inputs['Base Color']); mats.setv(b,rough=.42)
    tr=n.nodes.new('ShaderNodeBsdfTranslucent'); n.links.new(r.outputs[0],tr.inputs[0]); x=n.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=.35; n.links.new(b.outputs[0],x.inputs[1]); n.links.new(tr.outputs[0],x.inputs[2]); n.links.new(x.outputs[0],n.nodes['Material Output'].inputs[0]); return m
def stain(m):
    n=m.node_tree; b=n.nodes['Principled BSDF']; tc=n.nodes.new('ShaderNodeTexCoord'); no=n.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.7; no.inputs['Detail'].default_value=12; no.inputs['Roughness'].default_value=.68; r=n.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.36; e[1].position=.66; e[0].color=(.235,.225,.205,1); e[1].color=(.42,.41,.385,1)
    n.links.new(tc.outputs['Object'],no.inputs['Vector']); n.links.new(no.outputs[0],r.inputs[0]); n.links.new(r.outputs[0],b.inputs['Base Color'])
def twinwall():
    m,n,b=mats.nt('twin'); n.nodes.remove(b); t=n.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.9,.94,.93,1); d=n.nodes.new('ShaderNodeBsdfTranslucent'); d.inputs[0].default_value=(.86,.90,.89,1); g=n.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.12
    tc=n.nodes.new('ShaderNodeTexCoord'); sp=n.nodes.new('ShaderNodeSeparateXYZ'); ad=n.nodes.new('ShaderNodeMath'); fr=n.nodes.new('ShaderNodeMath'); fr.operation='PINGPONG'; fr.inputs[1].default_value=.02; mr=n.nodes.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value=.004; mr.inputs['To Min'].default_value=.96; mr.inputs['To Max'].default_value=.86
    L=n.links.new; L(tc.outputs['Object'],sp.inputs[0]); L(sp.outputs[0],ad.inputs[0]); L(sp.outputs[1],ad.inputs[1]); L(ad.outputs[0],fr.inputs[0]); L(fr.outputs[0],mr.inputs['Value'])
    x=n.nodes.new('ShaderNodeMixShader'); L(mr.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(d.outputs[0],x.inputs[2]); em=n.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(.86,.93,.84,1); em.inputs[1].default_value=.42; ads=n.nodes.new('ShaderNodeAddShader'); L(em.outputs[0],ads.inputs[1]); y=n.nodes.new('ShaderNodeMixShader'); y.inputs[0].default_value=.05; L(x.outputs[0],ads.inputs[0]); L(ads.outputs[0],y.inputs[1]); L(g.outputs[0],y.inputs[2]); L(y.outputs[0],n.nodes['Material Output'].inputs[0]); return m
def greenhouse():
    from mathutils import Matrix,Euler
    rng=random.Random(4); PLb=[]; machine()
    alu=simple('alu',(.62,.63,.64),.38,1.0); white=simple('chan',(.80,.81,.80),.35); conc=simple('conc',(.36,.35,.33),.75,0,(60,.5,8)); mats.smudge(conc.node_tree,conc.node_tree.nodes['Principled BSDF'],.45,.85,1.5); stain(conc); steel=simple('bench',(.5,.51,.52),.4,1.0); glass=mats.clear('gh_glass',(.93,.965,.95),.02); twin=twinwall(); blk=simple('blktube',(.012,.012,.014),.45); blue=simple('bluetube',(.03,.16,.62),.3); soil=simple('ground',(.10,.13,.05),.95,0,(14,.9,8)); coir=simple('pot',(.03,.03,.032),.5)
    G=[leafmat('leaf_let',(.12,.30,.03),(.26,.46,.07)),leafmat('leaf_red',(.10,.03,.03),(.17,.22,.04)),leafmat('leaf_tom',(.035,.13,.02),(.08,.22,.035))]
    box('ground',(-30,-30,-.2),(30,30,-.06),soil); box('slab',(-4.2,-3.4,-.06),(6.2,3.9,0),conc)
    for x in(-1.4,1.1,3.6): box('joint',(x-.003,-3.4,-.01),(x+.003,3.9,.0006),blk)
    hm=simple('hedge',(.05,.10,.03),.9); stain(hm); e=[q for q in hm.node_tree.nodes if q.type=='VALTORGB'][0].color_ramp.elements; e[0].color=(.02,.045,.012,1); e[1].color=(.12,.20,.05,1)
    for i in range(70):
        a=-.55+i*.034; d=17+rng.uniform(-2,2); me=PLb[0] if PLb else None
        if me is None:
            bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1); me=bpy.data.meshes.new('tree'); bm.to_mesh(me); bm.free(); me.materials.append(hm); PLb.append(me)
        o=link(bpy.data.objects.new('tree',me)); o.location=(-2+d*math.sin(a),-3+d*math.cos(a),1.2); o.scale=(1.7,1.7,rng.uniform(2.6,5.0)); o.rotation_euler[2]=rng.random()*6
        t=bpy.data.textures.get('tr') or bpy.data.textures.new('tr','CLOUDS'); t.noise_scale=.45; q=o.modifiers.new('d','DISPLACE'); q.texture=t; q.strength=.7; q.texture_coords='GLOBAL'
    # bay: x -4..6, y -3.2..3.7, eave 2.6 ridge 3.7
    xs=[-4+i*1.25 for i in range(9)]; y0,y1,ym=-3.2,3.7,.25; ev,rg=2.6,3.75
    for x in xs:
        rod('post',(x,y1,0),(x,y1,ev),.025,alu); rod('raf1',(x,y1,ev),(x,ym,rg),.022,alu); rod('raf2',(x,y0,ev),(x,ym,rg),.022,alu); rod('tie',(x,y0,ev),(x,y1,ev),.014,alu)
        if x>1.5 or x<-2: rod('post',(x,y0,0),(x,y0,ev),.025,alu)
    for y,z in((y1,ev),(y0,ev),(ym,rg),(y1,1.0),((y1+ym)/2,(ev+rg)/2),((y0+ym)/2,(ev+rg)/2),(y1,.05)): rod('purlin',(xs[0],y,z),(xs[-1],y,z),.022,alu)
    for y in [y0+i*(y1-y0)/6 for i in range(7)]: z=ev+(rg-ev)*(1-abs(y-ym)/(y1-ym if y>ym else ym-y0)); rod('end',(xs[-1],y,0),(xs[-1],y,z),.02,alu)
    def pane(n,vs):
        me=bpy.data.meshes.new(n); me.from_pydata(vs,[],[(0,1,2,3)]); me.materials.append(twin if n in('gl back','gl end') else glass); link(bpy.data.objects.new(n,me))
    X0,X1=xs[0],xs[-1]; pane('gl back',[(X0,y1+.02,0),(X1,y1+.02,0),(X1,y1+.02,ev),(X0,y1+.02,ev)]); pane('gl r1',[(X0,y1,ev+.03),(X1,y1,ev+.03),(X1,ym,rg+.03),(X0,ym,rg+.03)]); pane('gl r2',[(X0,y0,ev+.03),(X1,y0,ev+.03),(X1,ym,rg+.03),(X0,ym,rg+.03)]); pane('gl end',[(X1+.02,y0,0),(X1+.02,y1,0),(X1+.02,y1,ev),(X1+.02,y0,ev)])
    # plants
    def lettuce(m,n):
        L=[]; lm=[leafmesh('lf',.15,.115,c,m,wavy=.16) for c in(.5,.95,1.3)]
        for i in range(n):
            t=i/n; k=0 if t<.4 else 1 if t<.75 else 2; s=1.0-.45*t; L.append((lm[k],Matrix.Rotation(i*2.399+rng.random()*.3,4,'Z')@Matrix.Rotation(-(.15+.75*t),4,'Y')@Matrix.Scale(s*rng.uniform(.88,1.12),4)))
        return join('lettuce',L)
    PL=[lettuce(G[0],26) for _ in range(3)]+[lettuce(G[1],24) for _ in range(2)]
    tl=leafmesh('tl',.10,.062,-.5,G[2],5,.08); st=simple('stem',(.10,.22,.05),.6); fr=[simple('tomR',(.62,.03,.015),.18,coat=.4),simple('tomG',(.25,.38,.06),.2,coat=.4),simple('tomO',(.75,.20,.02),.2,coat=.4)]
    def frond():
        L=[];
        for i in range(4):
            for s in(1,-1): L.append((tl,Matrix.Translation((.07+.075*i,0,-.02*i*i*.5))@Matrix.Rotation(s*1.0,4,'Z')@Matrix.Scale(1.1-.1*i,4)))
        L.append((tl,Matrix.Translation((.34,0,-.09))@Matrix.Scale(1.2,4)))
        bm=bmesh.new(); bmesh.ops.create_cone(bm,segments=6,radius1=.004,radius2=.002,depth=.34); me=bpy.data.meshes.new('rach'); bm.to_mesh(me); bm.free(); me.materials.append(st); L.append((me,Matrix.Translation((.17,0,-.03))@Matrix.Rotation(1.7,4,'Y'))); return join('frond',L)
    FR=frond(); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=12,radius=.03); balls=[]
    for q in fr: me=bpy.data.meshes.new('fruit'); bm.to_mesh(me); me.materials.append(q); [setattr(p,'use_smooth',True) for p in me.polygons]; balls.append(me)
    bms=bmesh.new(); bmesh.ops.create_cone(bms,cap_ends=True,segments=10,radius1=.009,radius2=.006,depth=2.1); sm=bpy.data.meshes.new('vine'); bms.to_mesh(sm); sm.materials.append(st)
    def vine():
        L=[(sm,Matrix.Translation((0,0,1.05)))]
        for i in range(21): L.append((FR,Matrix.Translation((0,0,.40+i*.083))@Matrix.Rotation(i*2.4+rng.random()*.5,4,'Z')@Matrix.Rotation(rng.uniform(.0,.45),4,'Y')@Matrix.Scale(rng.uniform(1.15,1.5) if i<17 else .8,4)))
        for i in range(5):
            a=rng.random()*6.28; z=.42+i*.27; k=0 if i<2 else 2 if i==2 else 1
            for j in range(5): L.append((balls[k],Matrix.Translation((.07*math.cos(a)+rng.uniform(-.03,.03),.07*math.sin(a)+rng.uniform(-.03,.03),z-.042*j))@Matrix.Scale(rng.uniform(.8,1.1)*(1 if i<3 else .75),4)))
        return join('vine',L)
    VN=[vine() for _ in range(4)]
    def put(me,loc,s=1): o=link(bpy.data.objects.new(me.name,me)); o.location=loc; o.rotation_euler=(rng.uniform(-.05,.05),rng.uniform(-.05,.05),rng.random()*6.28); o.scale=(s,s,s)
    # NFT bench behind the machine
    def bench(xa,xb,ya,yb,red):
        for x in(xa+.1,(xa+xb)/2,xb-.1):
            for y in(ya+.08,yb-.08): rod('leg',(x,y,0),(x,y,.80),.017,steel)
            rod('cross',(x,ya,.81),(x,yb,.81),.016,steel)
        n=round((yb-ya)/.2)
        for i in range(n):
            y=ya+.1+i*(yb-ya-.1)/(n-1) if n>1 else ya; box('NFT channel',(xa,y-.05,.83),(xb,y+.05,.88),white,.006); x=xa+.13+(i%2)*.1
            while x<xb-.08: put(PL[rng.choice([3,4] if i in red else [0,1,2])],(x,y,.875),rng.uniform(.85,1.12)); x+=.215
        rod('feed',(xa-.02,ya,.90),(xa-.02,yb,.90),.0125,blk); rod('return',(xb+.03,ya,.80),(xb+.03,yb,.80),.025,white)
    bench(-1.7,1.6,1.75,2.95,(1,4)); bench(2.6,5.6,-2.6,-1.4,(2,))
    for yy in(1.6,2.6):
        box('gutter',(2.5,yy-.1,.30),(5.7,yy+.1,.42),white,.008)
        for i in range(8): put(VN[i%4],(2.7+i*.40,yy,.40),rng.uniform(.92,1.02)); rod('string',(2.7+i*.40,yy,.4),(2.7+i*.40,yy,2.6),.0015,white,seg=6)
        for x in(2.7,4.1,5.5): rod('gl',(x,yy,0),(x,yy,.3),.02,steel)
    # feed tubes from the zone outlets
    ys=[.12,.21,.30,.39]; 
    d=json.load(open(R+'/cad/parts.json'))['parts']; zo=[p for p in d if p['name'].startswith('Zone')]
    outs=sorted([p for p in d if p['name'].startswith('L_out')],key=lambda p:p['cog'][1])
    fit=[p for p in d if p['bb'][3]>945 and p['grp'] in('Fittings',) ]; pts=sorted({(round((p['bb'][1]+p['bb'][4])/2),round((p['bb'][2]+p['bb'][5])/2)) for p in fit}); print('fit pts',pts)
    i=0
    for y,z in pts:
        if z>500 or i>6: continue
        y/=1000; z/=1000; k=i; i+=1; L=.012+.0045
        tube('Zone feed',[(.965,y,z),(1.03,y,z-.004),(1.16+.02*k,y+.02,z*.55),(1.26+.03*k,y+.10+.02*k,.010),(1.36+.02*k,1.0+.03*k,.008),(1.75+.03*k if k<4 else 2.3+.03*k,1.45+.03*k,.008),(1.9 if k<4 else 2.45,1.62+.04*k,.12 if k<4 else .2),(1.68 if k<4 else 2.52,1.72+.04*k,.86 if k<4 else .40)],.00475,blue)
    # sun and sky
    w=bpy.data.worlds.new('sky'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree; s=n.nodes.new('ShaderNodeTexSky'); print([e.identifier for e in s.bl_rna.properties['sky_type'].enum_items])
    try: s.sky_type='MULTIPLE_SCATTERING'
    except Exception: pass
    s.sun_disc=False; s.sun_elevation=math.radians(38); s.sun_rotation=math.radians(205); n.links.new(s.outputs[0],n.nodes['Background'].inputs[0]); n.nodes['Background'].inputs[1].default_value=.10
    l=bpy.data.lights.new('Sun','SUN'); l.energy=3.2; l.angle=math.radians(1.2); l.color=(1,.94,.85); o=link(bpy.data.objects.new('Sun',l)); o.rotation_euler=Euler((math.radians(48),math.radians(8),math.radians(-28)))
    area((-1.8,-3.0,2.0),(.4,.2,.6),2.2,35,(1,.98,.95)); return (-1.95,-2.75,1.55),(.80,.62,.72),39,8
if __name__=='__main__':
    W,H,S=map(int,sys.argv[2].split('x')); out=sys.argv[3]; tr=float(sys.argv[4]) if len(sys.argv)>4 else .03
    import time
    for nm in sys.argv[1].split(','):
        reset(); mats._M.clear(); t=time.time(); loc,tgt,lens,fs=globals()[nm](); s=setup(W,H,S,tr); s.camera=cam(loc,tgt,lens); d=s.camera.data.dof; d.use_dof=True; d.aperture_fstop=fs; d.focus_distance=(Vector(loc)-Vector(tgt)).length-(.15 if nm!='exploded' else 0)
        if len(sys.argv)>5: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[5]+'/'+nm+'.blend',compress=True)
        s.render.filepath='%s/%s.png'%(out,nm); bpy.ops.render.render(write_still=True); print('DONE',nm,round(time.time()-t),flush=True)
