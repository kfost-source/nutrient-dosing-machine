"""Heat and air path of the current model (cad/layout-3). Same method as control_box_heat.py; changed inputs: relay K-6 added (0.2 W), filter
fan and outlet as modeled. The power supply PS-01 lies about 115 mm under the fan: its warm air counts as 0.5 to 3 C. It loses about 5 to 13 W
(assumed, see power_supply_check.py), which heats 15 m3/h by 1 to 2.6 C if the fan takes in all of it, so the range covers that.
usage: python3 recheck_next_revision.py layout3_parts.json out.json"""
import json,sys,numpy as np,control_box_heat as h
P=json.load(open(sys.argv[1])); out={'heat':{},'air_path':{}}
E=sum(h.tri(*v) for v in h.LOSS.values())+.2; Q=E+h.conv(43.); B=E+h.conv(100.); strat=h.tri(1.05,1.2,1.35); FAN=dict(stir=True)
def rep(n,q,Ta,strf,pl,**k):
    T=h.solve(q,Ta,plume=pl,**k); top=Ta+(T-Ta)*strf; out['heat'][n]=dict(top_controller_C=h.pc(top),chance_over_50C=round(float((top>50).mean()),2)); print(n.ljust(62),out['heat'][n])
no=h.tri(.5,1.5,3.); ad=h.tri(0,.5,1.)
rep('filter fan, 40 C, average load',Q+2,40,1.1,no,fan=15.,**FAN)
rep('filter fan, 40 C, busy hours (100 W)',B+2,40,1.1,no,fan=15.,**FAN)
rep('filter fan, 40 C, supply outside the cart, to compare',Q+2,40,1.1,ad,fan=15.,**FAN)
rep('filter fan, half the air (dirty filter), 40 C',Q+2,40,1.1,no,fan=7.5,**FAN)
rep('filter fan stopped, 40 C',Q,40,strat,no)
rep('filter fan, outdoors 40 C, sun 600 W/m2',Q+2,40,1.1,no,fan=15.,sun=600.,**FAN)
rep('filter fan and white sun shield, outdoors 40 C, sun 600 W/m2',Q+2,40,1.1,no,fan=15.,sun=60.,**FAN)
for n,b in {'50 mm above the fan':(32,119,449.8,124,211,499.8),'40 mm in front of the outlet, inside':(34,425.3,889,126,465.2,981),'50 mm below the fan, outside':(19.75,106.75,335,136.25,223.25,385.1),'50 mm behind the outlet, outside':(21.75,498.6,876.75,138.25,548.6,993.25)}.items():
    r=[]
    for q in P:
        x=q['box']; o=[min(x[i+3],b[i+3])-max(x[i],b[i]) for i in range(3)]
        if min(o)>0 and 'SF-0' not in q['name']: r.append([q['name'],[round(v,1) for v in x],'%d%% of the opening, bounding box'%(100*np.prod(sorted([o[0],o[1] if 'fan' in n else o[2]]))/((b[3]-b[0])*((b[4]-b[1]) if 'fan' in n else (b[5]-b[2]))))])
    out['air_path'][n]=r; print('\n'+n); [print('  ',*z) for z in r]
json.dump(out,open(sys.argv[2],'w'),indent=1)
