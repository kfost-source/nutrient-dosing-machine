"""Version 3 frame as 3D beams, written new from the member positions in the 3D model (not from cad/v3_frame_check.py).
Units N, mm, MPa. Linear. Welds are rigid. usage: python3 frame_beams.py layout3_parts.json out.json"""
import json,sys,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
E=193000.;G=74200.;g=9.81;SY=205.;STEP=20.
import os
P=json.load(open(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","cad","layout-3","layout3_parts.json"))); X=(182.5,897.5); Y=(12.5,547.5)
def rect(b,h,t):  # b horizontal, h vertical
    A=b*h-(b-2*t)*(h-2*t);Iv=(b*h**3-(b-2*t)*(h-2*t)**3)/12;Ih=(h*b**3-(h-2*t)*(b-2*t)**3)/12;Am=(b-t)*(h-t)
    return dict(A=A,Iy=Iv,Iz=Ih,J=4*Am**2*t/(2*(b+h-2*t)),Wy=Iv/(h/2),Wz=Ih/(b/2),Wt=2*Am*t)
def chan(b=25,t=1.5):
    A=b*t+2*(b-t)*t;c=(b*t*t/2+2*(b-t)*t*(t+(b-t)/2))/A;I1=b*t**3/12+b*t*(c-t/2)**2+2*(t*(b-t)**3/12+(b-t)*t*(t+(b-t)/2-c)**2);I2=(b**4-(b-t)*(b-2*t)**3)/12
    I=min(I1,I2);J=A*t*t/3; return dict(A=A,Iy=I,Iz=I,J=J,Wy=min(I1/(b-c),I2/12.5),Wz=min(I1/(b-c),I2/12.5),Wt=J/t)
RIG=dict(A=5000,Iy=3e6,Iz=3e6,J=3e6,Wy=1e12,Wz=1e12,Wt=1e12,rigid=1)
S=dict(base=rect(25,40,2),cross=rect(25,40,3),post=rect(25,25,2.5),rail=rect(25,25,2.5),scale=rect(25,25,2.5),cradle=rect(20,15,2),top=chan())
class Model:
    def __init__(s,panels): 
        s.n=[];s.ix={};s.e=[];zb,zs,zc,zt=188.,329.5,769.5,996.5
        inner=(72.5,487.5)
        xs=[20,32.5,50.5,72.5,94.5,182.5,392.5,632.5,835.5,857.5,879.5,897.5,910]
        for y in Y+inner: s.line([(x,y,zb) for x in xs],'base')
        for x in(32.5,182.5,392.5,632.5,897.5): s.line([(x,y,zb) for y in(12.5,72.5,487.5,547.5)],'cross')
        for x in X:
            for y in Y: s.bar((x,y,zb),(x,y,208),RIG,'joint'); s.line([(x,y,z) for z in(208,zs,zc,984)],'post'); s.bar((x,y,984),(x,y,zt),RIG,'joint')
        for y in Y:
            s.line([(x,y,zs) for x in(X[0],615.4,X[1])],'rail','shelf rail'); s.line([(x,y,zc) for x in(X[0],370,552,X[1])],'rail','cradle rail'); s.line([(x,y,zt) for x in X],'top','top rail')
        s.line([(615.4,y,zs) for y in Y],'scale'); [s.line([(x,y,zc) for y in Y],'cradle') for x in(370,552)]
        for x in X: s.line([(x,y,zt) for y in(12.5,95,465,547.5)],'top','top cross')
        s.pad=[]
        for x in(72.5,857.5):
            for y,ys in((22.5,(12.5,72.5)),(537.5,(547.5,487.5))):
                p=(x,y,150.); s.bar(p,(x,y,163.),RIG,'pad')
                for dx in(-22,22):
                    for yy in ys: s.bar((x,y,163.),(x+dx,yy,zb),RIG,'pad')
                s.pad.append(s.N(p))
        # screwed sheets as crossed struts, sized to panels*G*t shear stiffness
        if panels:
            def pan(a,b,c,d,t,EE):  # corners in order
                a,b,c,d=map(np.array,(a,b,c,d)); L=np.linalg.norm(c-a); w=np.linalg.norm(b-a);h=np.linalg.norm(d-a); A=panels*(EE/2.6)*t*L**3/(2*w*h*E)
                for p,q in((a,c),(b,d)): s.bar(tuple(p),tuple(q),dict(A=A,Iy=1,Iz=1,J=1,Wy=1e12,Wz=1e12,Wt=1e12,rigid=1),'sheet')
            AL=70000.
            for z0,z1 in((208,zs),(zs,zc),(zc,zt)):
                pan((X[0],Y[1],z0),(X[1],Y[1],z0),(X[1],Y[1],z1),(X[0],Y[1],z1),2,AL); pan((X[0],Y[0],z0),(X[0],Y[1],z0),(X[0],Y[1],z1),(X[0],Y[0],z1),3,AL)
                if z1<700: pan((X[1],Y[0],z0),(X[1],Y[1],z0),(X[1],Y[1],z1),(X[1],Y[0],z1),3,AL)
            for z in(zs,zt): pan((X[0],Y[0],z),(X[1],Y[0],z),(X[1],Y[1],z),(X[0],Y[1],z),3,AL)
        s.xyz=np.array(s.n); s.K0=s.asm()
    def N(s,p):
        k=tuple(round(float(v),2) for v in p)
        if k not in s.ix: s.ix[k]=len(s.n); s.n.append(k)
        return s.ix[k]
    def bar(s,p,q,sec,name): s.e.append((s.N(p),s.N(q),sec,name))
    def line(s,pts,sec,name=None):
        for p,q in zip(pts,pts[1:]):
            p,q=np.array(p,float),np.array(q,float); m=max(1,int(np.ceil(np.linalg.norm(q-p)/STEP)))
            for i in range(m): s.bar(p+(q-p)*i/m,p+(q-p)*(i+1)/m,S[sec],name or sec)
    def ke(s,i):
        a,b,c,_=s.e[i];d=s.xyz[b]-s.xyz[a];L=np.linalg.norm(d);x=d/L;r=np.array([0,0,1.]) if abs(x[2])<.9 else np.array([0,1.,0]);y=np.cross(r,x);y/=np.linalg.norm(y);z=np.cross(x,y);R=np.kron(np.eye(4),np.array([x,y,z]));k=np.zeros((12,12))
        def p(i,j,v): k[i,j]=k[j,i]=v
        for o,v in((0,E*c['A']/L),(3,G*c['J']/L)): p(o,o,v);p(o+6,o+6,v);p(o,o+6,-v)
        for v,t,I,q in((1,5,c['Iz'],1),(2,4,c['Iy'],-1)):
            f=E*I; p(v,v,12*f/L**3);p(v+6,v+6,12*f/L**3);p(v,v+6,-12*f/L**3);p(v,t,q*6*f/L**2);p(v,t+6,q*6*f/L**2);p(t,v+6,-q*6*f/L**2);p(v+6,t+6,-q*6*f/L**2);p(t,t,4*f/L);p(t+6,t+6,4*f/L);p(t,t+6,2*f/L)
        return k,R,np.r_[6*a:6*a+6,6*b:6*b+6]
    def asm(s):
        s.k=[s.ke(i) for i in range(len(s.e))]; I=[];J=[];V=[]
        for k,R,ix in s.k: q=R.T@k@R; I+=list(np.repeat(ix,12));J+=list(np.tile(ix,12));V+=list(q.ravel())
        return sp.csc_matrix((V,(I,J)),shape=(6*len(s.n),)*2)
    def solve(s,F,spr):
        K=s.K0+sp.csc_matrix(([v for _,v in spr],([d for d,_ in spr],)*2),shape=s.K0.shape); return sl.spsolve(K,F)
    def stress(s,u):
        out={}; ends={}
        for (k,R,ix),(a,b,c,nm) in zip(s.k,s.e):
            if c.get('rigid'): continue
            f=k@R@u[ix]
            for o,n in((0,a),(6,b)):
                sg=abs(f[o])/c['A']+abs(f[o+4])/c['Wy']+abs(f[o+5])/c['Wz'];v=np.sqrt(sg**2+3*(abs(f[o+3])/c['Wt'])**2)
                if v>out.get(nm,(0,))[0]: out[nm]=(v,s.n[n],[abs(f[o]),np.hypot(f[o+1],f[o+2]),abs(f[o+3]),np.hypot(f[o+4],f[o+5])])
        return out
    def near(s,p,names):
        if not hasattr(s,'_c'): s._c={}
        if names not in s._c: s._c[names]=np.array(sorted({n for e in s.e if e[3] in names for n in e[:2]}))
        c=s._c[names]; return c[np.argmin(np.linalg.norm(s.xyz[c]-p,axis=1))]
    def loads(s,full,acc):
        """every part's weight or inertia force, put on the member that carries it, moments about it included"""
        F=np.zeros(6*len(s.n)); a=np.asarray(acc,float); M=0
        def at(p,m,names):
            n=s.near(np.array(p),names); f=m*a; F[6*n:6*n+3]+=f
        def pt(c,m,names,ys=Y):  # lever rule front to rear, moment kept
            t=(c[1]-ys[0])/(ys[1]-ys[0]); t=min(max(t,0),1); at((c[0],ys[0],names[1]),m*(1-t),names[0]); at((c[0],ys[1],names[1]),m*t,names[0])
        lev=((('base',),188.),(('shelf rail',),329.5),(('cradle rail',),769.5),(('top rail',),996.5))
        for q in P:
            m=q['mass_kg'];b=q['box'];c=[(b[i]+b[i+3])/2 for i in range(3)];gname=q['group'];M_=q['name']
            if gname=='Casters' or m==0 or(gname=='Fluids' and not full): continue
            M+=m
            if gname=='Control box' or 'Enclosure mounting' in M_: # hangs on the mounting plate, plate screwed to both posts
                for y,t in((Y[0],1-min(max((c[1]-12.5)/535,0),1)),(Y[1],min(max((c[1]-12.5)/535,0),1))):
                    arm=(c[0]-X[0])*1.; 
                    for z in(420.,960.): at((X[0],y,z),m*t/2,('post',))
                    # couple about y from the offset, as two horizontal forces 540 mm apart: M=-arm*Fz + (dz)*Fx
                    zc_=c[2]; Mq=t*m*((zc_-690)*a[0]-arm*a[2]); 
                    for z,sg in((960.,1),(420.,-1)): F[6*s.near(np.array((X[0],y,z)),('post',))]+=sg*Mq/540.
            elif 'Mixed batch' in M_ or gname in('Mixing tank','Scale'): 
                for y in(210,280,350): at((615.4,y,329.5),m/3,('scale',))
            elif M_.startswith('Stock ') and gname=='Fluids' or gname=='Stock tanks':
                t=min(max((c[0]-370)/182,0),1)
                for y in(130,205,280,355,430): at((370,y,769.5),m*(1-t)/5,('cradle',)); at((552,y,769.5),m*t/5,('cradle',))
            elif 'Ballast' in M_:
                for x in(155,465,775):
                    for y in(12.5,72.5,487.5,547.5): at((x,y,188),m/12,('base',))
            elif M_.startswith('Post'): [at((c[0],c[1],z),m/4,('post',)) for z in(250,450,650,900)]
            else:
                L=[l for l in lev if l[1]<=c[2]+30] or [lev[0]]; pt(c,m,L[-1])
        for x in(300,600): 
            for y in Y: at((x,y,329.5),5/4,('shelf rail',))
        s.mass=M+5; return F
def spring(m,kv=400.,only=(0,1,2,3),kh=60.):
    r=[]
    for i in only: r+=[(6*m.pad[i]+2,kv),(6*m.pad[i],kh),(6*m.pad[i]+1,kh)]
    return r
def lab(o,sy=SY): 
    k=max(o,key=lambda n:o[n][0]); return dict(max_MPa=round(o[k][0],1),member=k,at=o[k][1],factor_on_yield_205=round(sy/o[k][0],2),by_member={n:[round(v[0],1)]+[round(float(q),0) for q in v[2]] for n,v in o.items()})
def wheel_load(m,i,Fx,Fz,trail=38.,h=87.5,Fy=0):
    """force at the axle of wheel i carried to the bottom of the caster plate (z 150); trail along the travel direction"""
    F=np.zeros(6*len(m.n)); n=6*m.pad[i]; F[n]+=Fx;F[n+1]+=Fy;F[n+2]+=Fz; r=np.array([-np.sign(Fx or 1)*0-np.sign(-Fx or 1)*trail,0,-h]); F[n+3:n+6]+=np.cross(r,[Fx,Fy,Fz]); return F
def relief(m,Fw,full):
    """balance a wheel impact with the inertia of the whole machine: rigid-body acceleration field from the parts list"""
    c=[];w=[]
    for q in P:
        if q['group']!='Casters' and(full or q['group']!='Fluids'): b=q['box'];c.append([(b[i]+b[i+3])/2 for i in range(3)]);w.append(q['mass_kg'])
    c=np.array(c);w=np.array(w); return c,w
if __name__=='__main__':
    out={}
    if len(sys.argv)>3: S['top']=S['post']   # proposed change: top members in closed 25 x 25 x 2.5 tube
    for nm,pan in(('bare frame',0),('with panels at 10% shear stiffness',.1)):
        m=Model(pan);r=out[nm]={}
        for t,full in(('full',1),('empty',0)):
            W=m.loads(full,(0,0,-g)); r.setdefault('mass_on_frame_kg',{})[t]=round(m.mass,1)
            u=m.solve(W,spring(m)); r[t+' standing']=lab(m.stress(u)); rz=[-(400*u[6*n+2]) for n in m.pad]; r[t+' standing']['wheel_N']=[round(x) for x in rz]; dz=u[2::6]; r[t+' standing']['deflection_mm_scale_mid_minus_ends']=round(float(u[6*m.near(np.array((615.4,280,329.5)),('scale',))+2]-(u[6*m.N((615.4,12.5,329.5))+2]+u[6*m.N((615.4,547.5,329.5))+2])/2),3)
            for i in range(4):
                o=[j for j in range(4) if j!=i]; u=m.solve(W,spring(m,only=o)); l=lab(m.stress(u)); l['wheel_N']={j:round(-400*u[6*m.pad[j]+2]) for j in o}
                # settle: with this wheel lifted off, does the opposite pair hold? negative means it rocks to the 4th wheel
                if l['max_MPa']>r.get(t+' three wheels',{}).get('max_MPa',0): r[t+' three wheels']=l
            # push sideways at the handle, wheels locked
            for ax,k in((1,'sideways'),(0,'lengthwise')):
                F=W.copy()
                for x in(X[0],): 
                    for y in Y: F[6*m.N((x,y,996.5))+ax]+=150
                u=m.solve(F,spring(m,kh=2000.)); u0=m.solve(W,spring(m,kh=2000.)); du=u-u0; l=lab(m.stress(u)); l['top_moves_mm_relative_to_base']=round(float(du[6*m.N((X[0],12.5,996.5))+ax]-du[6*m.N((X[0],12.5,188))+ax]),2); r[t+' 300 N push at the top '+k]=l
            # lifting
            eyes=[(x,y,996.5) for x in X for y in(95,465)]
            # lifting: four eyes sharing by stiffness; then one sling slack (rigid four-leg slings: at worst three legs hold, two of them nearly everything)
            for k,sets,ang in(('all four eyes, spreader frame, straight up',((0,1,2,3),),0),('one sling slack, straight up',((0,1,2),(0,1,3),(0,2,3),(1,2,3)),0),('one sling slack, slings at 45 deg to one hook',((0,1,2),(0,1,3),(0,2,3),(1,2,3)),45)):
                worst=None
                for use in sets:
                    n=[6*m.N(eyes[i]) for i in use]; sp_=[(d+2,1e6) for d in n]+[(d+j,1.) for d in n for j in(0,1)]; u=m.solve(W,sp_); V=[-1e6*u[d+2] for d in n]
                    if ang:
                        F=W.copy()
                        for d,i,v_ in zip(n,use,V): q=np.array([540,280])-np.array(eyes[i][:2]);q=q/np.linalg.norm(q); F[d:d+2]+=q*v_*np.tan(np.radians(ang))
                        u=m.solve(F,sp_)
                    l=lab(m.stress(u)); l['eyes']=use; l['eye_vertical_N']=[round(x) for x in V]; l['sum_N']=round(sum(V))
                    if worst is None or l['max_MPa']>worst['max_MPa']: worst=l
                r[t+' lift, '+k]=worst
    json.dump(out,open(sys.argv[2],'w'),indent=1,default=float)
    for a in out:
        print('##',a,out[a]['mass_on_frame_kg'])
        for k,v in out[a].items():
            if k!='mass_on_frame_kg': print(f"{k:62s} {v['max_MPa']:7.1f} MPa {v['member']:12s} {v['at']} factor {v['factor_on_yield_205']:.1f}",{q:v[q] for q in v if q not in('max_MPa','member','at','factor_on_yield_205','by_member')})
