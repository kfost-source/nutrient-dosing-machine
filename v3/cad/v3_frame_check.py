"""First-order strength check of the Version 3 frame: 3D beam model, linear, numpy only.
Folded sections are treated as 25 mm channels; panels act as light shear diagonals. Joints (rivets, bolts, bends) are NOT checked."""
import numpy as np,json,sys,os
E=193000.;G=E/2.6
def chan(b,t):   # square channel, three sides
    A=b*t+2*(b-t)*t; yc=(b*t*t/2+2*(b-t)*t*(t+(b-t)/2))/A
    I1=b*t**3/12+b*t*(yc-t/2)**2+2*(t*(b-t)**3/12+(b-t)*t*(t+(b-t)/2-yc)**2); I2=(b**4-(b-2*t)*(b)**0*(b-2*t)**3)/12 if 0 else (b*b**3-(b-t)*(b-2*t)**3)/12
    return dict(A=A,Iy=min(I1,I2),Iz=min(I1,I2),J=(b+2*(b-t))*t**3/3,Z=min(I1/(b-yc),I2/(b/2)),t=t,b=b)
def tubeS(b,t): A=b*b-(b-2*t)**2; I=(b**4-(b-2*t)**4)/12; return dict(A=A,Iy=I,Iz=I,J=(b-t)**3*t,Z=I/(b/2),t=t,b=b)
def rect(b,h,t):   # closed tube, b wide (horizontal), h high
    A=b*h-(b-2*t)*(h-2*t); Iv=(b*h**3-(b-2*t)*(h-2*t)**3)/12; Ih=(h*b**3-(h-2*t)*(b-2*t)**3)/12; Am=(b-t)*(h-t)
    return dict(A=A,Iy=Iv,Iz=Ih,J=4*Am**2*t/(2*(b+h-2*t)),Zy=Iv/(h/2),Zz=Ih/(b/2),Wt=2*Am*t,t=t,b=b)
class M:
    def __init__(s): s.n=[];s.e=[];s.idx={}
    def N(s,*p):
        k=tuple(round(x,1) for x in p)
        if k not in s.idx: s.idx[k]=len(s.n); s.n.append(k)
        return s.idx[k]
    def B(s,p,q,sec,name): s.e.append((s.N(*p),s.N(*q),sec,name))
    def line(s,pts,sec,name):
        for p,q in zip(pts,pts[1:]): s.B(p,q,sec,name)
    def ke(s,i):
        a,b,c,_=s.e[i]; p,q=map(np.array,(s.n[a],s.n[b])); d=q-p; Ln=np.linalg.norm(d); x=d/Ln; r=np.array([0,0,1.]) if abs(x[2])<.9 else np.array([0,1.,0]); y=np.cross(r,x); y/=np.linalg.norm(y); z=np.cross(x,y); R=np.zeros((12,12))
        for k in range(4): R[3*k:3*k+3,3*k:3*k+3]=np.array([x,y,z])
        A,Iy,Iz,J=c['A'],c['Iy'],c['Iz'],c['J']; k=np.zeros((12,12)); 
        k[0,0]=k[6,6]=E*A/Ln;k[0,6]=-E*A/Ln;k[3,3]=k[9,9]=G*J/Ln;k[3,9]=-G*J/Ln
        for (v,th,I,sg) in((1,5,Iz,1),(2,4,Iy,-1)):
            a12,b6,c4,d2=12*E*I/Ln**3,6*E*I/Ln**2*sg,4*E*I/Ln,2*E*I/Ln
            k[v,v]=k[v+6,v+6]=a12;k[v,v+6]=-a12;k[v,th]=k[v,th+6]=b6;k[th,v+6]=k[v+6,th+6]=-b6;k[th,th]=k[th+6,th+6]=c4;k[th,th+6]=d2
        k=np.triu(k)+np.triu(k,1).T; return k,R,[6*a+j for j in range(6)]+[6*b+j for j in range(6)]
    def solve(s,F,fix):
        nd=6*len(s.n);K=np.zeros((nd,nd));KE=[s.ke(i) for i in range(len(s.e))]
        for k,R,ix in KE: K[np.ix_(ix,ix)]+=R.T@k@R
        fr=[i for i in range(nd) if i not in fix]; u=np.zeros(nd); u[fr]=np.linalg.solve(K[np.ix_(fr,fr)],F[fr]); out=[]
        for (k,R,ix),(a,b,c,nm) in zip(KE,s.e):
            f=k@R@u[ix]
            if c.get('rigid'): continue
            for o in(0,6):
                sg=abs(f[o])/c['A']+abs(f[o+4])/c.get('Zy',c.get('Z'))+abs(f[o+5])/c.get('Zz',c.get('Z')); tau=abs(f[o+3])/c.get('Wt',c['J']/c['t']) if not c.get('rod') else 0
                out.append((np.sqrt(sg**2+3*tau**2),nm))
        return u,sorted(out,reverse=True)
def build(base,inner,ZT=962.5,wt=1.5,post=None,rear=False,cross=None,shelf=None):
    cross=cross or base; m=M(); C=chan(25,wt); PO=post or C; rig=dict(A=4000,Iy=2e6,Iz=2e6,J=2e6,Z=1e9,t=1,b=1,rigid=True)
    def rod(t,a,b): return dict(A=t*min(a,b)*.12,Iy=10,Iz=10,J=10,Z=1e9,t=1,b=1,rod=True,rigid=True)
    Y=(12.5,547.5); cx=(72.5,857.5); xs=[32.5,72.5,182.5,392.5,632.5,857.5,897.5]; z0=171.5
    yi=(72.5,487.5)
    for y in Y: m.line([(x,y,z0) for x in xs],base,'base rail')
    if inner:
        for y in yi: m.line([(x,y,z0) for x in xs],base,'inner base rail')
    for x in (32.5,182.5,392.5,632.5,897.5): m.line([(x,Y[0],z0)]+([(x,yi[0],z0),(x,yi[1],z0)] if inner else [])+[(x,Y[1],z0)],cross,'base cross')
    cas=[]
    for x in cx:
        for y,y2,yc in((Y[0],yi[0],42.5),(Y[1],yi[1],517.5)):
            p=(x,yc,157); m.B((x,y,z0),p,rig,'pad'); cas.append(p)
            if inner: m.B((x,y2,z0),p,rig,'pad')
            else: # pad also reaches the cross rails through its 105 mm length, not counted
                pass
    lev=(295.5,735.5,ZT)
    for y in Y:
        for x in(182.5,897.5): ez=z0+(20 if post else 12.5); m.B((x,y,z0),(x,y,ez),rig,'joint'); m.line([(x,y,ez)]+[(x,y,z) for z in lev],PO,'post')
        for z,n in zip(lev,('shelf rail','cradle rail','top rail')): m.line([(182.5,y,z),(392.5,y,z),(632.5,y,z),(897.5,y,z)],shelf if shelf and n!='top rail' else C,n)
    for z,n in((ZT,'top cross'),): 
        for x in(182.5,897.5): m.B((x,Y[0],z),(x,Y[1],z),C,n)
    # panels as diagonals
    zz=(z0,)+lev
    for i in range(3):
        h=zz[i+1]-zz[i]
        if i or rear: 
            for a_,b_ in((182.5,897.5),(897.5,182.5)): m.B((a_,Y[1],zz[i]),(b_,Y[1],zz[i+1]),rod(2,715,h),'rear skin')
        for a_,b_ in((Y[0],Y[1]),(Y[1],Y[0])):
            m.B((182.5,a_,zz[i]),(182.5,b_,zz[i+1]),rod(3,535,h),'plate')
            if i<2: m.B((897.5,a_,zz[i]),(897.5,b_,zz[i+1]),rod(3,535,h),'outlet panel')
    for z in lev:
        for a_,b_ in((Y[0],Y[1]),(Y[1],Y[0])): m.B((182.5,a_,z),(897.5,b_,z),rod(2,535,715),'shelf plates')
    return m,cas
g=9.81
def loads(m,parts,mult=(0,0,-1.)):
    """every part's weight goes to the nearest level's four surrounding rail nodes by lever rule"""
    F=np.zeros(6*len(m.n)); lev=(171.5,295.5,735.5,962.5)
    grid={171.5:(32.5,182.5,392.5,632.5,897.5)}
    for q in parts:
        x,y,z=q['c']; w=q['m']*g
        L_=[l for l in lev if l<=z+30]; l=L_[-1] if L_ else lev[0]
        if q['s'] in('EN-01',): l=735.5 if z>520 else 295.5
        gx=grid.get(l,(182.5,392.5,632.5,897.5)); fy=min(max((y-12.5)/535,0),1); xx=min(max(x,gx[0]),gx[-1]); i=max(j for j in range(len(gx)-1) if gx[j]<=xx); fx=(xx-gx[i])/(gx[i+1]-gx[i])
        for X,a in((gx[i],1-fx),(gx[i+1],fx)):
            for Y,b in((12.5,1-fy),(547.5,fy)):
                n=m.idx[(X,Y,l)]
                for k in range(3): F[6*n+k]+=w*a*b*mult[k]
                F[6*n+4]+=-(w*a*b*mult[2])*(x-xx) # eccentric in x -> moment about y
    return F
def run(P,base,inner,label,Sy=205.,wt=1.5,v=.5,ktread=600e3,say=True,R=62.5,step=20.,**kw):
    m,cas=build(base,inner,wt=wt,**kw); W=sum(q['m'] for q in P); r={'mass':round(W,1)}
    nid=[m.idx[tuple(round(c,1) for c in p)] for p in cas]
    F=loads(m,P); fix4=[6*n+2 for n in nid]+[6*nid[0],6*nid[0]+1,6*nid[1]]
    u,s=m.solve(F,fix4); r['standing']=(round(s[0][0]),s[0][1],round(Sy/s[0][0],1))
    # reactions
    # one wheel off the ground (uneven floor): support on three
    worst=0
    for k in range(4):
        u3,s3=m.solve(F,[6*n+2 for i,n in enumerate(nid) if i!=k]+[6*nid[(k+1)%4],6*nid[(k+1)%4]+1,6*nid[(k+2)%4]+1,6*nid[(k+3)%4]+0]); 
        if s3[0][0]>worst: worst,wn=s3[0]
    r['on_three_wheels']=(round(worst),wn,round(Sy/worst,1))
    # threshold strike on one front wheel, 20 mm step: the contact line rises asin((R-step)/R) from horizontal, 42.8 deg for R 62.5
    # (corrected 21 Dec 2026: 47.1 deg was the angle from vertical, which gave a strike about 12% too low)
    th=np.arcsin((R-step)/R); best=None
    for k,sg in((2,-1),(3,-1),(0,1),(1,1)):
        fix=[]
        Fu=np.zeros(6*len(m.n)); n=nid[k]; h=94.5
        Fu[6*n]=sg*np.cos(th); Fu[6*n+2]=np.sin(th); Fu[6*n+4]=-sg*np.cos(th)*h   # force at the axle moved to the pad
        # body resists by inertia: balance with distributed inertia approximated by mass-proportional loads
        I=loads(m,P,(-1,0,0)); Iz=loads(m,P,(0,0,-1)); wt_=W*g
        Fb=Fu+I*(sg*np.cos(th)/wt_)+Iz*(np.sin(th)/wt_)
        # residual moments go to the other casters
        o=[nid[i] for i in range(4) if i!=k]; fx=[6*q+2 for q in o]+[6*o[0],6*o[0]+1,6*o[1]+1]
        us,ss=m.solve(Fb,fx); defl=abs(us[6*n]*np.cos(th)*sg+us[6*n+2]*np.sin(th)-sg*np.cos(th)*0+us[6*n+4]*(-sg*np.cos(th)*h)*1)
        kf=1e3/max(defl,1e-9); kk=1/(1/kf+1/ktread); r2=.235**2; Ib=W*(.9**2+.55**2)/12/W; me=W/(1+r2/Ib)
        Fp=v*np.cos(th)*np.sqrt(kk*me)   # only the speed along the contact line is stopped
        uu,sx=m.solve(Fb*Fp+F,fx)
        if best is None or sx[0][0]>best[0]: best=(sx[0][0],sx[0][1],Fp,kf)
    r['threshold']=(round(best[0]),best[1],round(Sy/best[0],1),'peak force N',round(best[2]),'frame N/mm',round(best[3]/1e3))
    # lift by two diagonal eyes at the deck corners (ultimate 515, factor 5) with 1.0 g
    top=[m.idx[(x,y,962.5)] for x,y in((182.5,12.5),(897.5,547.5),(182.5,547.5),(897.5,12.5))]
    ul,sl=m.solve(F,[6*q+2 for q in top]+[6*top[0],6*top[0]+1,6*top[1]+1]); r['lift_four_eyes']=(round(sl[0][0]),sl[0][1],'factor on 515 MPa',round(515/sl[0][0],1))
    if say: print(label,json.dumps(r,default=float))
    return r
def parts(fp,full,skip=()):
    P=[dict(m=q['mass_kg'],c=[(q['box'][i]+q['box'][i+3])/2 for i in range(3)],s=q['system']) for q in json.load(open(fp)) if q['group'] !='Casters' and (full or q['group']!='Fluids')]
    P.append(dict(m=5,c=[450,280,470],s='allow')); return P
if __name__=='__main__':
    fp=sys.argv[1]
    fin=dict(post=tubeS(25,2.5),rear=True,shelf=tubeS(25,2.5),cross=rect(25,40,3))
    old=os.path.join(os.path.dirname(fp),'layout-1','layout_parts.json')
    out={}
    for t,full in(('full',1),('empty',0)):
        if os.path.exists(old): out['layout 1 '+t]=run(parts(old,full),chan(25,2.5),False,'LAYOUT 1 '+t)
        out['layout 2 '+t]=run(parts(fp,full),rect(25,40,2),True,'LAYOUT 2 '+t,**fin)
        out['layout 2 '+t+', soft tread']=run(parts(fp,full),rect(25,40,2),True,'LAYOUT 2 soft tread '+t,ktread=250e3,**fin)
    json.dump(out,open(os.path.join(os.path.dirname(fp),'frame_results.json'),'w'),indent=1,default=float)
