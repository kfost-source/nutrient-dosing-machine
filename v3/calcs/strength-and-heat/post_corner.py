import numpy as np,json,sys
from readfrd import *
d=sys.argv[1]; m=np.load(d+'/mesh.npz');F=[f for f in frd(d+'/m.frd') if f[0]=='STRESS']; P=dict(zip(m['T'],m['XY'])); x=np.array([P[i] for i in F[0][1]]); B=dict(zip(['FZ','FX','MY','MX','FY'],[f[2] for f in F]))
H=157.8-62.5
def case(Fx,Fz,phi,tx=1): # force in travel direction angle phi, trail behind
    c,s=np.cos(phi),np.sin(phi); fx,fy=Fx*c,Fx*s; r=np.array([-38*c,-38*s,-H]); M=np.cross(r,[fx,fy,Fz]); return (Fz*B['FZ']+fx*B['FX']+fy*B['FY']+M[1]/1e2/1e3*B['MY']+M[0]/1e2/1e3*B['MX'])/1e3
# units: MY,MX cases are 1e5 N mm, F cases 1e3 N -> scale M/1e5
def case(Fx,Fz,phi):
    c,s=np.cos(phi),np.sin(phi); fx,fy=Fx*c,Fx*s; M=np.cross([-38*c,-38*s,-H],[fx,fy,Fz]); return Fz/1e3*B['FZ']+fx/1e3*B['FX']+fy/1e3*B['FY']+M[1]/1e5*B['MY']+M[0]/1e5*B['MX']
reg={'caster plate and screws':x[:,2]<168-.05,'rails within 3 mm of a sleeve':(x[:,2]>=168)&(np.min([np.hypot(x[:,0]-72.5-dx,x[:,1]-y) for dx in(-22,22) for y in(12.5,72.5)],0)<10.5),'rail walls beside the sleeves':(x[:,2]>=168)&(np.min([np.hypot(x[:,0]-72.5-dx,x[:,1]-y) for dx in(-22,22) for y in(12.5,72.5)],0)>=10.5)&(x[:,0]<140),'cross tube joints':(x[:,0]>160)&(x[:,1]>25)&(x[:,2]<=208)&(x[:,0]<240),'post foot':(x[:,2]>206)&(x[:,2]<235),'base rail under the post':(x[:,2]<=206)&(x[:,1]<25.1)&(x[:,0]>150)&(x[:,0]<240)}
print('case'.ljust(44),{k:'99.5% / max' for k in reg})
for n,a in (('standing, 555 N up, trail outward',(0,555,0)),('step up 0.5 m/s, screen end first',(-1766,2183,np.pi)),('step up 0.5 m/s, wheel trailing other way',(-1813,2205,0)),('step down 0.5 m/s 2,580 N',(0,2580,np.pi)),('earlier check 1,140/1,056 N',(-1141,1056,np.pi)),('sideways strike',(-1813,2205,np.pi/2))):
    v=vm(case(*a)); print(n.ljust(44),*['%s %.0f / %.0f @%s |'%(k,np.percentile(v[r],99.5),v[r].max(),x[r][v[r].argmax()].round(0)) for k,r in reg.items()],sep='\n    ')
