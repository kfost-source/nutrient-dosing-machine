"""Stock packs: what goes in one pack, how much water goes on it, and how long a full tank lasts.
Recipe: Version 2's 200x stock, in mol per litre of finished stock. Density from PHREEQC. Nothing here has been mixed for real."""
import phreeqpython,csv,os
pp=phreeqpython.PhreeqPython(); M=dict(CN=1080.71/5,KNO3=101.103,MgS=246.47,KP=136.086)
NAME=dict(CN='Calcium nitrate, fertilizer grade',KNO3='Potassium nitrate',MgS='Magnesium sulfate, Epsom salt',KP='Monopotassium phosphate')
R=dict(A=(dict(CN=.6),{'Ca':.6,'N(5)':1.32,'N(-3)':.12},1.2),B=(dict(MgS=.242,KP=.228),{'Mg':.242,'S(6)':.242,'K':.228,'P':.228},1.694),C=(dict(KNO3=1.0),{'K':1.0,'N(5)':1.0},0))
rows=[]; out=[]
def say(s): print(s); out.append(s)
for t,(salt,ion,hyd) in R.items():
    dry=sum(M[k]*c for k,c in salt.items()); kgw=.95
    for _ in range(30):
        s=pp.add_solution_raw(dict(units='mol/kgw',temp=20,pH='6',**{k:v/kgw for k,v in ion.items()})); rho=s.density; s.forget(); add=rho*1000-dry; kgw=(add+hyd*18.015)/1000
    w=add/998.2
    say('Tank %s: %.0f g/L of salts, density %.3f, %.3f L of water per litre of stock. 1.9 L of water on a 2 L pack gives %.2f L; 2.0 L would give %.2f L, %.1f%% too weak'%(t,dry,rho,w,1.9/w,2/w,100*(1-w)))
    for k,c in salt.items(): rows.append([t,NAME[k],round(2*c*M[k])])
fe=8*55.845/1000/.06; rows.insert(1,['A','Iron chelate, 6% iron as DTPA',round(fe,1)]); rows.insert(4,['B','Micronutrient mix without iron','by its label, for a 200x stock'])
say('Final solution at 5 mL/L of each: Ca %.2f, Mg %.2f, K %.2f, P %.2f, nitrate N %.2f, ammonium N %.2f mmol/L, iron %.1f mg/L'%(3,1.21,5+1.14,1.14,6.6+5,.6,.02*55.845))
Z=[('greens',1.5,4.5),('herbs',1.5,1),('tomato',2.4,10),('pepper',1.8,7),('cucumber',2.0,2.5),('strawberry',1.6,15)]
per=sum(e*a for _,e,a in Z)/40/(.144+.072+.132)
say('Average use %.1f mL of each stock per litre of finished feed: %.2f L a day at 200 L, %.2f L at 640 L'%(per,per*.2,per*.64))
say('Tank filled to the 8.9 L limit, refilled at 0.8 L: %.1f average days, %.1f peak days. Version 1 fills the same tank to 7.6 L: %.1f and %.1f'%(8.1/(per*.2),8.1/(per*.64),6.8/(per*.2),6.8/(per*.64)))
p=os.path.dirname(os.path.abspath(__file__)); open(p+'/v3_stock_packs_results.txt','w').write('\n'.join(out)+'\n')
with open(p+'/../v3_stock_packs.csv','w',newline='') as f: w=csv.writer(f); w.writerow(['Tank','Salt','Grams in one pack (add 1.9 L of water, makes 2.0 L of 200x stock)']); w.writerows(rows)
