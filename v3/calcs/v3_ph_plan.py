"""pH plan for every water, checked with PHREEQC (same limits as v3_second_acid.py: phreeqc.dat, ammonium as potassium, simple waters; not a jar test).
Old rule: fixed pH up of 0.6 - 0.3 x alkalinity mL per L of dilution water. New rule: only as much pH up as the crop's goal needs, fine acid when there is too little acid, weaker batches (1.5x) for cucumber."""
import os,math
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'v3_second_acid.py')).read().split("C=[(")[0]; exec(src)
P=lambda f:1.14*f
def at(ct,p,x): h=10**-x; return ct*4.8e-7/(h+4.8e-7)+p/(1+10**(6.75-x))-1000*h
def plan(f,t,alk,conc):
    ct=alk*1.05*(1-1/conc)+.02; left=.006+P(f)/(1+10**(6.75-t)); r9=.09*alk; add=max(left,at(ct,P(f),5.35))-r9
    return (add,0) if add>.004 else (0,min(r9,r9-left))
print('water mg/L, crop, goal | old: outlet, settled | new: outlet, settled, with 3% too much acid | mL/L: pH up, fine acid')
for alk in(.05,.3,.6,1.,1.5,2.,2.5):
    for n,f,t,conc in(("lettuce",.86,5.8,3),("pepper",1.03,5.8,3),('tomato',1.4,6.,3),('cucumber',1.15,5.5,1.5)):
        old=max(0,.6-.3*alk)*2/3*(max(0,.6-.3*alk)>.1); a=.91*alk
        so=lambda ac,b,c,aer: sol(f,alk,ac,aer,strip=1/c,base=b)
        b,fi=plan(f,t,alk,conc)
        while fi>0 and so(a+fi,b,conc,False)<5.2: fi-=.005
        fi=max(fi,0); print(f'{alk*50:4.0f} {n:9} {t} | {so(a,old,3,False):.2f} {so(a,old,3,True):.2f} | {so(a+fi,b,conc,False):.2f} {so(a+fi,b,conc,True):.2f} {so((a)*1.03+fi,b,conc,False):.2f} | {b:.3f} {fi:.3f}')
