import numpy as np,sys
from readfrd import *
for d in sys.argv[1:]:
    m=np.load(d+'/mesh.npz');P=dict(zip(m['T'],m['XY'])); 
    F=frd(d+'/m.frd'); u=[f for f in F if f[0]=='DISP'][-1];s=[f for f in F if f[0]=='STRESS'][-1]; x=np.array([P[i] for i in s[1]]);v=vm(s[2]);r=np.hypot(x[:,0]-182,x[:,1]-95)
    steel=x[:,2]<=1009+1e-3
    print(d,'max uz %.3f'%u[2][:,2].max()); 
    for n,k in(('r<9 at nut',r<9),('web r 9-14',(r>9)&(r<14)),('web 14-40',(r>14)&(r<40)),('joint to top rail y<32',x[:,1]<32),('rest of cross',(x[:,1]>32)&(r>40))):
        k=k&steel; i=np.where(k)[0]; j=i[np.argsort(-v[i])]; print('  %-26s max %.0f  99.5pct %.0f at %s'%(n,v[j[0]],np.percentile(v[i],99.5),x[j[0]].round(1)))
