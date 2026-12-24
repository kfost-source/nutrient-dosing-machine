"""Rolling over a 20 mm threshold, step up and step down, in time: the beam frame of frame_beams.py with the real weights as masses, its
vibration modes, and four rubber wheels as springs that touch floor and step edge. usage: python3 threshold.py layout3_parts.json out.json"""
import json,sys,itertools,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
import multiprocessing as mp
import frame_beams as f
R=62.5;HB=87.5;TR=38.;g=9810.  # mm, N, tonne, s
def setup(full,panels):
    m=f.Model(panels); W=m.loads(full,(0,0,1.)); nd=6*len(m.n); mass=np.zeros(nd); w=np.maximum(W[2::6],0)*1e-3  # tonne
    for n in m.pad: w[n]+=1.33e-3
    for d in range(3): mass[d::6]=np.maximum(w,1e-7)
    for d in range(3,6): mass[d::6]=np.maximum(w,1e-6)*200.
    M=sp.diags(mass).tocsc(); vals,V=sl.eigsh(m.K0,k=70,M=M,sigma=-50.); fr=np.sqrt(np.abs(vals))/2/np.pi; V=V/np.sqrt((V*(mass[:,None]*V)).sum(0)); vals[:6]=0
    return m,mass,vals,V,fr,sl.splu((m.K0+sp.diags(np.isin(np.arange(nd),[6*n+j for n in m.pad for j in(0,1,2)])*20.)).tocsc())
def run(a):
    full,panels,k,v,h,kind,sg,both,push=a
    m,mass,lam,V,fr,lu=CACHE[(full,panels)]; nd=len(mass)
    ax=[]  # row vectors giving axle x and z from modal coordinates; travel along sg*x, trail behind
    for n in m.pad:
        r=np.array([-sg*TR,0,-HB]); vx=V[6*n]+V[6*n+4]*r[2]-V[6*n+5]*r[1]; vz=V[6*n+2]+V[6*n+3]*r[1]-V[6*n+4]*r[0]; ax.append((vx,vz))
    AX=np.array([a[0] for a in ax])*sg; AZ=np.array([a[1] for a in ax])     # x along travel
    px=np.array([m.xyz[n][0] for n in m.pad])*sg-TR; lead=px.max(); X0=px-lead
    line=np.array([1 if both or m.xyz[n][1]<280 else 0 for n in m.pad]) # which wheels meet the step
    grav=-(V[2::6]*mass[2::6,None]).sum(0)*g; hn=[m.N((f.X[0],y,996.5)) for y in f.Y]; fp=sum(V[6*n]*sg for n in hn)*push/2
    om=np.sqrt(np.maximum(lam,0)); cd=2*.03*om; meff=55e-3; c=2*.1*np.sqrt(k*meff)
    rigid=(V[0::6]*mass[0::6,None]).sum(0)*sg   # modal momentum of a unit forward speed
    H0=h if kind=='down' else 0.; gap=8.
    q=np.zeros(len(lam)); qd=np.zeros(len(lam)); 
    # settle: static solve on the floor (vertical springs), modal
    A=np.diag(np.maximum(lam,0))+k*AZ.T@AZ+1e-3*AX.T@AX+1e-3*np.outer(V[6*m.pad[0]+1],V[6*m.pad[0]+1])+1e-3*np.outer(V[6*m.pad[1]+1],V[6*m.pad[1]+1]); q=np.linalg.solve(A,grav)
    qd=rigid*v*1e3; x_off=-(np.sqrt(R*R-(R-h)**2) if kind=='up' else 0)-gap
    dt=2e-5; T=min(.35,(gap+110)/(v*1e3)+.12); N=int(T/dt); hist=[]; best=(0,);U=AX.T;Z=AZ.T; keep=[]
    for i in range(N):
        x=X0+x_off+AX@q; z=R+H0+AZ@q; vx=AX@qd; vz=AZ@qd; Fx=np.zeros(4);Fz=np.zeros(4)
        for j in range(4):
            c_=[]
            if not line[j]: c_.append((R+H0-z[j],0.,1.))
            else:
                lo,hi=(0.,h)
                before=x[j]<0
                top=hi if (kind=='up')!=before else lo   # floor straight below the axle
                c_.append((R-(z[j]-top),0.,1.))
                if top==lo:
                    dx,dz=x[j],z[j]-h; L=np.hypot(dx,dz)
                    if dz>-1e9 and L<R: c_.append((R-L,dx/L,dz/L))
            for p,nx,nz in c_:
                if p>0: fn=k*p-c*(vx[j]*nx+vz[j]*nz); fn=max(fn,0); Fx[j]+=fn*nx;Fz[j]+=fn*nz
        Q=grav+fp+U@Fx+Z@Fz; qdd=Q-lam*q-cd*qd; qd=qd+dt*qdd; q=q+dt*qd
        if i%25==0: keep.append((i*dt,Fx.copy(),Fz.copy(),qdd.copy(),x[np.argmax(X0)],float(rigid@qd)/mass[0::6].sum()/1e3,q.copy(),qd.copy()))
        s=np.hypot(Fx,Fz).max(); 
        if s>best[0]: best=(s,i*dt,Fx.copy(),Fz.copy())
    # stress by static solve with the wheel forces and inertia at each kept moment
    sm=(0,); by={}
    for t,Fx,Fz,qdd,xx,vv,qq,qqd in keep[::4]:
        F=np.zeros(nd); F[2::6]-=mass[2::6]*g; F-=mass*(V@qdd); 
        for n in hn: F[6*n]+=sg*push/2
        for j,n in enumerate(m.pad):
            fx,fz=Fx[j]*sg,Fz[j]; F[6*n]+=fx;F[6*n+2]+=fz;F[6*n+4]+=-HB*fx+sg*TR*fz
        l=m.stress(lu.solve(F))
        for nm,o in l.items():
            if o[0]>by.get(nm,(0,))[0]: by[nm]=(o[0],o[1],[round(float(y)) for y in o[2]])
    nm=max(by,key=lambda n:by[n][0])
    return dict(load='full' if full else 'empty',panels=panels,k_N_per_mm=k,speed=v,step=h,kind=kind,direction='screen end first' if sg<0 else 'outlet end first',wheels='both' if both else 'one',push_N=push,peak_wheel_N=round(best[0]),at_ms=round(1e3*best[1]),Fx=round(float(best[2][np.argmax(np.hypot(best[2],best[3]))])),Fz=round(float(best[3][np.argmax(np.hypot(best[2],best[3]))])),
        lead_wheel_x_end=round(float(keep[-1][4])),speed_end=round(keep[-1][5],2),stress=round(by[nm][0],1),member=nm,at=by[nm][1],factor=round(205/by[nm][0],2),by={n:(round(v[0],1),v[1],v[2]) for n,v in by.items()},modes_Hz=[round(x,1) for x in fr[6:10]])
CACHE={}
if __name__=='__main__':
    for F in(1,0):
        for p in(0,.1): CACHE[(F,p)]=setup(F,p)
    J=[]
    for full,pan in((1,.1),(1,0)):
        for kind in('up','down'):
            for sg in(1,-1):
                for both in(1,0): J.append((full,pan,400.,.5,20.,kind,sg,both,300.))
    J+=[(1,.1,k,.5,20.,kind,1,1,300.) for k in(250.,600.,133.) for kind in('up','down')]
    J+=[(1,.1,400.,v,20.,kind,1,1,300.) for v in(.3,.8) for kind in('up','down')]
    J+=[(1,.1,400.,.5,h,'up',1,1,300.) for h in(6.25,10.)]
    J+=[(0,.1,400.,.5,20.,kind,1,1,300.) for kind in('up','down')]
    with mp.get_context('fork').Pool(4) as po: r=po.map(run,J,chunksize=1)
    json.dump(r,open(sys.argv[2],'w'),indent=1,default=float)
    print('modes, Hz',r[0]['modes_Hz'],'bare',[x for x in r if not x['panels']][0]['modes_Hz'])
    for x in r: print(x['load'],x['panels'],'k',x['k_N_per_mm'],'v',x['speed'],'h',x['step'],x['kind'],x['direction'][:6],x['wheels'],'| N',x['peak_wheel_N'],(x['Fx'],x['Fz']),'t',x['at_ms'],'| end x',x['lead_wheel_x_end'],'v',x['speed_end'],'|',x['stress'],x['member'],x['at'],x['factor'])
