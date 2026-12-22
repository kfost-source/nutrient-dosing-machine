"""Joints, caster mounts, handles and ways to soften the 20 mm threshold strike, Version 3 layout 2. Hand formulas on top of cad/v3_frame_check.py.
First-order only. Tread and pad stiffness are assumed values, not maker's data. Not a test."""
import sys,os,json,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../cad'); import v3_frame_check as f
fp=H+'/../cad/layout_parts.json'; SY=205.; W=981.; out={}
fin=dict(post=f.tubeS(25,2.5),rear=True,shelf=f.tubeS(25,2.5),cross=f.rect(25,40,3)); base=f.rect(25,40,2); P=f.parts(fp,True); PE=f.parts(fp,False)
ser=lambda *k:1/sum(1/x for x in k)
opt={'now: 125 mm wheel, firm rubber':(62.5,600e3),'125 mm, soft tread':(62.5,250e3),'125 mm, firm rubber on a rubber mounting pad':(62.5,ser(600e3,200e3)),'125 mm, soft tread on a rubber mounting pad':(62.5,ser(250e3,200e3)),'CHOSEN: 125 mm elastic rubber on a rubber mounting pad':(62.5,ser(400e3,200e3)),'125 mm elastic rubber, no pad':(62.5,400e3),'160 mm wheel, firm rubber':(80.,600e3),'160 mm, soft tread':(80.,250e3),'160 mm, soft tread on a rubber mounting pad':(80.,ser(250e3,200e3))}
print('strike at 0.5 m/s, full machine | peak N | times a 100 kg rating | frame factor full, empty'); S={}
for n,(R,k) in opt.items():
    a=f.run(P,base,True,n,ktread=k,R=R,say=False,**fin); b=f.run(PE,base,True,n,ktread=k,R=R,say=False,**fin); F=a['threshold'][4]; S[n]=dict(peak_N=round(F),times_100kg=round(F/W,2),times_250kg=round(F/2452,2),frame_full=a['threshold'][2],frame_empty=b['threshold'][2]); print(f'{n:48s} {F:5.0f} {F/W:5.2f} {a["threshold"][2]:5.1f} {b["threshold"][2]:5.1f}')
out['strike']=S
# speed at which today's caster would stay inside twice its rating (peak is proportional to speed)
F0=S['now: 125 mm wheel, firm rubber']['peak_N']; out['speed_for_2x_rating_m_s']=round(.5*2*W/F0,2); print('speed limit for 2x rating now',out['speed_for_2x_rating_m_s'])
def mount(F,R):
    th=np.arcsin((R-20)/R); h=R+32; M=F*np.cos(th)*h+F*np.sin(th)*38*R/62.5       # N mm at the plate, worst swivel position
    T=M/(2*92.5); sig_b=T/36.6; wall=lambda ts:6*.16*T/sum(t*t for t in ts)          # M8 pair 80 mm apart, heel at the plate edge; local bending of the wall over the bolt
    return dict(moment_Nm=round(M/1e3),bolt_N=round(T),bolt_factor=round(450/sig_b,1),wall_only_2mm=round(SY/wall([2]),1),wall_plus_welded_4mm_pad=round(SY/wall([2,4]),1),sleeve_through_tube=round(SY/(T/(np.pi/4*(14**2-8.5**2))),1))
out['caster_mount']={n:mount(S[n]['peak_N'],opt[n][0]) for n in S}; [print(n,v) for n,v in out['caster_mount'].items()]
# frame joints: end forces of every member for standing, three wheels and the strike
class C(f.M):
    def ends(s,u):
        r=[]
        for i,(a,b,c,nm) in enumerate(s.e):
            if c.get('rigid'): continue
            k,R,ix=s.ke(i); q=k@R@u[ix]
            for o in(0,6): r.append((nm,abs(q[o]),np.hypot(q[o+1],q[o+2]),abs(q[o+3]),np.hypot(q[o+4],q[o+5])))
        return r
KT=ser(400e3,200e3)   # joints are checked with the chosen casters
keep=[]; so=f.M.solve
def spy(s,F,fix):
    u,o=so(s,F,fix); keep.append((o[0][0] if o else 0,C.ends(s,u))); return u,o
f.M.solve=spy; env={}
for q in(P,PE):
    keep.clear(); f.run(q,base,True,'x',ktread=KT,say=False,**fin)
    # calls: standing, 4 x three wheels, 4 x (unit strike, real strike), lift. Unit strikes are skipped.
    use=[0,1,2,3,4,6,8,10,12]
    for i in use:
        for nm,N,V,T,M in keep[i][1]:
            e=env.setdefault(nm,[0,0,0,0]); 
            for j,x in enumerate((N,V,T,M)): e[j]=max(e[j],x)
f.M.solve=so
print('member | axial N, shear N, torsion Nm, bending Nm (largest of each) | weld factor | bolted factor')
def weld(nm,N,V,T,M):  # full-penetration or fillet all round with a throat equal to the wall: 2 mm base, 2.5 mm posts and rails, 316L filler; allowable shear on throat = yield/sqrt3
    a=2. if 'base' in nm else 2.5; b,h=(25,40) if 'base' in nm else (25,25); A=2*(b+h)*a; I=a*(b**3/6+b*b*h/2) ; Z=I/(b/2+.7); J=I+a*(h**3/6+h*h*b/2); s=np.sqrt((N/A+M/Z)**2+(V/A+T*np.hypot(b,h)/2/J)**2); return 205/np.sqrt(3)/s
def bolt(nm,N,V,T,M):  # two M6 A4-70, 40 mm apart on an end plate, preload ignored
    t=N/2+M/40; v=V/2+T/40; return 1/np.sqrt((t/(450*20.1))**2+(v/(.6*450*20.1))**2)
J={}
for nm,e in sorted(env.items()): J[nm]=dict(axial_N=round(e[0]),shear_N=round(e[1]),torsion_Nm=round(e[2]/1e3,1),bending_Nm=round(e[3]/1e3,1),weld_factor=round(weld(nm,*e),1),two_M6_factor=round(bolt(nm,*e),1)); print(nm,J[nm])
out['joints_with_chosen_casters']=J
# push handle: 25 mm tube, two legs 470 mm apart
def handle(up,over,Fp,Fv,tw=1.5):
    Z=np.pi/64*(25**4-(25-2*tw)**4)/12.5; M=(Fp*up+Fv*over)/2; s=M/Z; T=M/40; return dict(MPa=round(s),factor=round(SY/s,1),two_M6_per_leg_factor=round(450*20.1/T,1),deck_wall_1_5mm_factor=round(SY/(6*.16*T/1.5**2),1),with_4mm_backing_plate=round(SY/(6*.16*T/(1.5**2+4**2)),1))
UPH,OV=float(os.environ.get('HUP',55)),float(os.environ.get('HOV',122))
out['handle']={'push 300 N':handle(UPH,OV,300,0),'250 N hung on it':handle(UPH,OV,0,250),'one end lifted by it, 900 N':handle(UPH,OV,0,900),'same, 2.5 mm wall':handle(UPH,OV,0,900,2.5)}; [print(k,v) for k,v in out['handle'].items()]
json.dump(out,open(H+'/v3_joint_caster_check.json','w'),indent=1,default=float)
