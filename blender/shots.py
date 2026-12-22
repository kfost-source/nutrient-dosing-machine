import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from studio import *
# name: (camera, target, lens, hidden prefixes/groups, extra)
V=dict(
 front34=((2.55,-2.75,1.62),(.50,.25,.485),56,()),
 rear34=((-1.75,3.0,1.55),(.46,.30,.475),55,()),
 panel34=((-2.25,-2.35,1.45),(.42,.27,.51),60,()),
 side_front=((.49,-4.4,.95),(.49,.28,.50),75,()),
 side_valves=((4.6,.28,.95),(.49,.28,.475),64,()),
 open_panel=((-1.35,.02,.95),(.08,.285,.615),52,('Enclosure door','Door lock','HMI','ES-01','Lamp','Lens','Reset','Nameplate','Hazard','E-stop label','BZ-01','Handles')),
 valve_bank=((1.75,-.42,.72),(.84,.27,.42),62,('Outlet panel','Service','ZV-01 label','Zone','Handles','L_out')),
 wet_bay=((.33,-1.05,.63),(.40,.12,.475),42,('Front door',)),
 tanks_top=((1.45,-.75,1.75),(.56,.27,.86),55,()),
 screen=((-.62,.02,.90),(.0,.285,.735),50,()),
)
if __name__=='__main__':
    names=sys.argv[1].split(','); W,H,S=map(int,sys.argv[2].split('x')); out=sys.argv[3]; tr=float(sys.argv[4]) if len(sys.argv)>4 else .03
    import time
    for nm in names:
        loc,tgt,lens,hide=V[nm]; reset(); mats._M.clear()
        lab=nm=='valve_bank'
        machine(lambda p:any(p['name'].startswith(h) or p['grp']==h for h in hide) or (lab and p['mate']=='label' and p['name'][:2] in('ZV','DV')))
        w=cyc()
        if nm in('rear34',): w.rotation_euler[2]=math.pi; w.location=(1,.56,0)
        if nm in('side_valves','valve_bank'): w.rotation_euler[2]=math.pi/2
        if nm in('panel34','open_panel','screen'): w.rotation_euler[2]=-math.pi/3; w.location=(.3,.3,0)
        lights(); world(); s=setup(W,H,S,tr)
        if nm=='open_panel': area((-1.6,-.5,1.5),(.1,.28,.6),.7,14); area((-1.5,.9,.9),(.1,.28,.6),.6,8)
        if nm=='wet_bay': area((.2,-1.3,1.1),(.45,.2,.45),.8,16)
        if nm=='valve_bank': area((1.9,.2,1.2),(.85,.3,.4),.6,14)
        if nm=='screen': area((-1.2,.9,1.6),(0,.28,.7),.6,8)
        s.camera=cam(loc,tgt,lens); s.camera.data.dof.use_dof=True; s.camera.data.dof.focus_distance=(Vector(loc)-Vector(tgt)).length-.2 if nm in('front34','rear34','panel34','side_front','side_valves') else (Vector(loc)-Vector(tgt)).length; s.camera.data.dof.aperture_fstop=16 if 'side' in nm or '34' in nm else 11
        s.render.filepath='%s/%s.png'%(out,nm); t=time.time(); bpy.ops.render.render(write_still=True); print('DONE',nm,round(time.time()-t),flush=True)
