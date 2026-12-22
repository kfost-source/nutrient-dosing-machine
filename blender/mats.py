import bpy
import os as _o
T=_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'tex','')
_M={}
def nt(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; return m,n,n.nodes['Principled BSDF']
def setv(b,**k):
    N=dict(col='Base Color',metal='Metallic',rough='Roughness',ior='IOR',trans='Transmission Weight',coat='Coat Weight',coatr='Coat Roughness',spec='Specular IOR Level',sss='Subsurface Weight',aniso='Anisotropic',ecol='Emission Color',estr='Emission Strength',alpha='Alpha')
    for a,v in k.items(): b.inputs[N[a]].default_value=(*v,1) if isinstance(v,tuple) else v
def bump(n,b,scale,strength,detail=2,stretch=None,dist=.0004,bevel=None,rough=None):
    tc=n.nodes.new('ShaderNodeTexCoord'); mp=n.nodes.new('ShaderNodeMapping'); no=n.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=detail
    if stretch: mp.inputs['Scale'].default_value=stretch
    n.links.new(tc.outputs['Object'],mp.inputs[0]); n.links.new(mp.outputs[0],no.inputs['Vector'])
    bu=n.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=strength; bu.inputs['Distance'].default_value=dist; n.links.new(no.outputs[0],bu.inputs['Height']); n.links.new(bu.outputs[0],b.inputs['Normal'])
    if bevel: be=n.nodes.new('ShaderNodeBevel'); be.samples=4; be.inputs['Radius'].default_value=bevel; n.links.new(be.outputs[0],bu.inputs['Normal'])
    if rough:
        r=n.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=rough[0]; r.inputs['To Max'].default_value=rough[1]; n.links.new(no.outputs[0],r.inputs['Value']); n.links.new(r.outputs[0],b.inputs['Roughness'])
def smudge(n,b,lo,hi,scale=9):
    tc=n.nodes.new('ShaderNodeTexCoord'); no=n.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=6; no.inputs['Roughness'].default_value=.65
    r=n.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.35;r.inputs['From Max'].default_value=.75; r.inputs['To Min'].default_value=lo; r.inputs['To Max'].default_value=hi
    n.links.new(tc.outputs['Object'],no.inputs['Vector']); n.links.new(no.outputs[0],r.inputs['Value']); n.links.new(r.outputs[0],b.inputs['Roughness'])
def clear(name,tint,rough=.03,facing=.06):
    """thin clear sheet: straight-through transparency plus fresnel reflection (no caustic noise)"""
    m,n,b=nt(name); n.nodes.remove(b); o=n.nodes['Material Output']; t=n.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*tint,1); g=n.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=rough
    f=n.nodes.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.5; x=n.nodes.new('ShaderNodeMixShader'); ge=n.nodes.new('ShaderNodeNewGeometry'); iv=n.nodes.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; mu=n.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; n.links.new(ge.outputs['Backfacing'],iv.inputs[1]); n.links.new(iv.outputs[0],mu.inputs[0]); n.links.new(f.outputs[0],mu.inputs[1]); n.links.new(mu.outputs[0],x.inputs[0]); n.links.new(t.outputs[0],x.inputs[1]); n.links.new(g.outputs[0],x.inputs[2]); n.links.new(x.outputs[0],o.inputs[0]); return m
PL={ # base colour, roughness, bevel
 'powder_white':((.80,.80,.77),.42),'powder_dark':((.018,.02,.023),.45),'powder_grey':((.60,.62,.61),.45),'powder_green':((.03,.26,.10),.4),'powder_blue':((.02,.10,.42),.4),'powder_orange':((.72,.19,.02),.4),
 'pe_black':((.012,.012,.013),.42),'pp_black':((.015,.015,.016),.38),'nylon_black':((.014,.014,.015),.5),'motor_black':((.012,.012,.013),.32),'abs_dark':((.022,.023,.025),.38),'rubber':((.012,.012,.012),.7),'loom':((.011,.011,.012),.55),'cable_black':((.012,.012,.013),.42),'gasket':((.02,.02,.02),.7),
 'pp_white':((.80,.80,.77),.3),'nylon_white':((.78,.77,.72),.4),'pvc_white':((.72,.73,.72),.4),'abs_light':((.66,.68,.67),.4),'hdpe_white':((.82,.83,.80),.35),'pp_grey':((.22,.235,.25),.4),'pvc_grey':((.13,.145,.16),.33),'tpr_grey':((.10,.105,.11),.6),'uhmw':((.7,.7,.68),.4),
 'red_plastic':((.55,.012,.015),.28),'yellow_plastic':((.80,.47,.01),.32),'green_plastic':((.03,.35,.09),.35),'abs_blue':((.012,.075,.36),.33),'bpt':((.62,.44,.20),.42),'silicone':((.72,.70,.64),.35),'cable_grey':((.3,.3,.3),.4),
 'wire_blue':((.012,.05,.42),.35),'wire_whblue':((.45,.55,.78),.35),'wire_green':((.03,.33,.07),.35),'wire_red':((.55,.02,.02),.35)}
def mat(fin):
    if fin in _M: return _M[fin]
    k=fin.split(':')[0]
    if k in('label','screen'):
        m,n,b=nt(fin); im=n.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(T+fin.split(':')[1]+'.png',check_existing=True); im.interpolation='Cubic'
        uv=n.nodes.new('ShaderNodeUVMap'); uv.uv_map='UVMap'; n.links.new(uv.outputs[0],im.inputs[0])
        if k=='screen': setv(b,col=(.004,.004,.005),rough=.12,estr=1.5,coat=.6); n.links.new(im.outputs[0],b.inputs['Emission Color'])
        else: n.links.new(im.outputs[0],b.inputs['Base Color']); setv(b,rough=.6,coat=0.0,spec=.08)
    elif k in PL:
        m,n,b=nt(fin); c,r=PL[k]; setv(b,col=c,rough=r)
        if k.startswith('powder'): bump(n,b,900,.12,1,dist=.0002,bevel=.0009)
        elif k=='pe_black': bump(n,b,260,.10,3,dist=.0003,bevel=.0015,rough=(.33,.52))
        elif k in('hdpe_white','bpt','silicone','pp_white','nylon_white'): setv(b,sss=.12); b.inputs['Subsurface Radius'].default_value=(.004,.004,.003); b.inputs['Subsurface Scale'].default_value=.6
        elif k in('pp_black','abs_dark','nylon_black','abs_light','abs_blue','red_plastic','yellow_plastic','motor_black'): bump(n,b,1400,.06,1,dist=.0001,bevel=.0006)
    elif k in('ss_brushed','ss_sheet','chrome','zinc','steel_grey','motor_silver','al_clear','brass'):
        m,n,b=nt(fin); C=dict(ss_brushed=(.60,.59,.57),ss_sheet=(.60,.60,.59),chrome=(.8,.8,.8),zinc=(.52,.53,.54),steel_grey=(.32,.33,.34),motor_silver=(.42,.43,.44),al_clear=(.62,.63,.64),brass=(.72,.49,.2))[k]; setv(b,col=C,metal=1.0,rough=.3)
        if k.startswith('ss'): bump(n,b,700,.05,2,dist=.0001,bevel=.0008,rough=(.24,.38))
        else: bump(n,b,500,.04,2,dist=.0001,bevel=.0004,rough=(.24,.42))
    elif k=='pc_clear': m=clear(fin,(.955,.975,.97))
    elif k=='pe_natural':
        m,n,b=nt(fin); n.nodes.remove(b); o=n.nodes['Material Output']; t=n.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.90,.94,.90,1); d=n.nodes.new('ShaderNodeBsdfPrincipled'); setv(d,col=(.76,.80,.75),rough=.36,sss=.25); d.inputs['Subsurface Scale'].default_value=.01
        x=n.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=.40; n.links.new(t.outputs[0],x.inputs[1]); n.links.new(d.outputs[0],x.inputs[2]); n.links.new(x.outputs[0],o.inputs[0])
    elif k=='liquid_mix':
        m,n,b=nt(fin); setv(b,col=(.70,.72,.42),rough=.05,trans=.25,ior=1.33)
    elif k=='liquid_stock': m,n,b=nt(fin); setv(b,col=(.35,.2,.08),rough=.1)
    elif k in('lldpe_clear','lldpe_blue'):
        m,n,b=nt(fin); setv(b,col=(.86,.92,.94) if k=='lldpe_clear' else (.03,.16,.62),rough=.22,trans=.55 if k=='lldpe_clear' else .25,ior=1.45)
    elif k=='acrylic': m,n,b=nt(fin); setv(b,col=(.93,.98,.98),rough=.03,trans=1.0,ior=1.49)
    elif k=='blue_clear':
        m,n,b=nt(fin); n.nodes.remove(b); o=n.nodes['Material Output']; t=n.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.10,.32,.86,1); d=n.nodes.new('ShaderNodeBsdfPrincipled'); setv(d,col=(.01,.08,.45),rough=.12)
        x=n.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=.45; n.links.new(t.outputs[0],x.inputs[1]); n.links.new(d.outputs[0],x.inputs[2]); n.links.new(x.outputs[0],o.inputs[0])
    elif k.startswith('led'):
        m,n,b=nt(fin); c,e=dict(led_green=((.02,.5,.08),1.2),led_amber=((.8,.32,.01),.8),led_red=((.8,.02,.02),3.0))[k]; setv(b,col=c,rough=.2,ecol=c,estr=e)
    else: m,n,b=nt(fin); setv(b,col=(.5,.5,.5)); print('NO MAT',fin)
    _M[fin]=m; return m
def uv_label(o,p):
    """planar map from the bounding box; the viewer's right and up depend on the face the label sits on"""
    import numpy as np
    me=o.data; bb=p['bb']; d=[bb[i+3]-bb[i] for i in range(3)]; ax=d.index(min(d)) if 'curved' not in p else 0
    if p['tag'].startswith('BT-'): 
        if d[2]>30: ax=0
    out=+1
    if ax==0: out=-1 if bb[0]<300 else 1
    elif ax==1: out=-1 if bb[1]<280 else 1
    vi=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)[vi]*1000
    if ax==0: u=(co[:,1]-bb[1])/d[1]; u=u if out>0 else 1-u; v=(co[:,2]-bb[2])/d[2]
    elif ax==1: u=(co[:,0]-bb[0])/d[0]; u=u if out<0 else 1-u; v=(co[:,2]-bb[2])/d[2]
    else: u=(co[:,0]-bb[0])/d[0]; v=(co[:,1]-bb[1])/d[1]
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.stack([u,v],1).astype('f4').ravel())
