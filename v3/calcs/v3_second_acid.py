"""Checks a small second acid step in the dilution water with PHREEQC. phreeqc.dat, ammonium carried as potassium, simple waters: not a jar test.
100% acid = the amount that lands on the crop's target pH once the solution is in balance with air."""
from phreeqpython import PhreeqPython
import json,os
pp=PhreeqPython(database='phreeqc.dat')
def sol(f,alk,acid,aer,T=25,strip=1/3,base=0.0):
    a=alk; ct=a*1.05+.02
    d=dict(units='mmol/kgw',temp=T,pH='6 charge',Ca=3*f+.35*a,Mg=1.21*f+.15*a,K=6.14*f+.6*f+base,P=1.14*f,Cl=.0001); d['S(6)']=1.21*f+acid/2; d['N(5)']=(6.6+5)*f
    d['C(4)']=ct*(1-strip)+base+.005 if not aer else .02
    s=pp.add_solution_raw(d)
    if aer: s.equalize(['CO2(g)'],[-3.38])
    r=s.pH; s.forget(); return r
def solve(fn,lo,hi,goal):
    for _ in range(40):
        m=(lo+hi)/2
        if fn(m)>goal: lo=m
        else: hi=m
    return m
C=[('lettuce',.86,5.8),('pepper',1.03,5.8),('cucumber',1.15,5.5),('tomato',1.4,6.0),('strawberry',.92,5.8)]; out=[]
print('water mg/L | crop | target | 91%: outlet, final | 100%: outlet, final | share that leaves at pH 5.2 | its final pH | miss now, then')
for alk in(.4,1.,2.,2.5):
    for n,f,t in C:
        A=solve(lambda x:sol(f,alk,x,True),0,alk+.6,t); o=lambda s:sol(f,alk,A*s,False); g=lambda s:sol(f,alk,A*s,True)
        s52=min(1.0,solve(o,.5,1.2,5.2)); r=dict(water=round(alk*50),crop=n,target=t,need=round(A,3),out91=round(o(.91),2),fin91=round(g(.91),2),out100=round(o(1),2),fin100=round(g(1),2),share52=round(s52,3),fin52=round(g(s52),2)); out.append(r)
        print(r['water'],n,t,'|',r['out91'],r['fin91'],'|',r['out100'],r['fin100'],'|',r['share52'],r['fin52'],'|',round(r['fin91']-t,2),round(r['fin52']-t,2))
json.dump(out,open(os.path.splitext(os.path.abspath(__file__))[0]+'.json','w'),indent=1)
f=1.0; k=1.0
def ec(x):
    s=pp.add_solution_raw(dict(units='mmol/kgw',temp=25,pH='5.8',Ca=3,Mg=1.21,K=6.74+x,P=1.14,**{'S(6)':1.21,'N(5)':11.6+x})); r=s.sc/1000; s.forget(); return r
e0=ec(0); x=solve(lambda q:-ec(q),0,6,-1.1*e0); print(f'EC trim: base {e0:.2f} mS/cm; +10% by KNO3 needs {x:.2f} mmol/L K, {100*x/6.14:.0f}% more potassium; K:Ca {6.14*39.1/120.2:.2f} -> {(6.14+x)*39.1/120.2:.2f}; +3%: {100*solve(lambda q:-ec(q),0,6,-1.03*e0)/6.14:.0f}%')
def full(m,f=.86):
    s=pp.add_solution_raw(dict(units='mmol/kgw',temp=25,pH='5.0',Ca=3*f*m,Mg=1.21*f*m,K=6.74*f*m,P=1.14*f*m,**{'S(6)':1.21*f*m,'N(5)':11.6*f*m})); r=s.sc/1000; s.forget(); return r
print('EC at 1x and 3x, lettuce:',round(full(1),2),round(full(3),2),'ratio',round(full(3)/full(1),2))
