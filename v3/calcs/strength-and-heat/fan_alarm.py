"""When does the fan alarm speak? Rise of the air at the top controller above the air the fan takes in, for less and less air, and after a fan stops.
usage: python3 fan_alarm.py [out.json]"""
import json,sys,numpy as np,control_box_heat as h
E=sum(h.tri(*v) for v in h.LOSS.values())+.2; strat0=h.tri(1.05,1.2,1.35); pl=h.tri(.5,1.5,3.); out={}
def rise(Ta,m3h,busy=False,sun=0.):
    q=E+h.conv(100. if busy else 43.)+(2 if m3h else 0); T=h.solve(q,Ta,plume=pl,fan=m3h,sun=sun,stir=m3h>0); return (T-Ta)*(1.1 if m3h else strat0)-pl*.5   # the room sensor sits in the intake air: it feels about half of the adapter's warm air (a guess)
for Ta in(15,25,40):
    for m in(15,10,7.5,5,3,0):
        r=rise(Ta,m); out['room %d C, air %g m3/h'%(Ta,m)]=dict(rise_K=h.pc(r),share_over_10K=round(float((r>10).mean()),3)); print('room %2d C  air %4.1f m3/h  rise'%(Ta,m),h.pc(r),' alarm in %3.0f%%'%(100*(r>10).mean()))
for n,k in(('busy hours, full air, 40 C',dict(m3h=15.,busy=True)),('sun on the door, full air, no shield, 30 C',dict(m3h=15.,sun=600.)),('sun, white shield, 30 C',dict(m3h=15.,sun=60.))):
    r=rise(30 if 'sun' in n else 40,**k); out[n]=dict(rise_K=h.pc(r),share_over_10K=round(float((r>10).mean()),3)); print(n,h.pc(r),round(float((r>10).mean()),3))
# after the stop: one heat store, time constant from the same heat capacity as control_box_heat.py
C=(6.8+3.9)*480+3.4*480+9*800
for Ta in(25,40):
    r0=rise(Ta,15.);r1=rise(Ta,0); Q=E+h.conv(43.); tau=C/(Q/(h.solve(Q,Ta,plume=pl)-Ta))/60
    t10=-tau*np.log(np.clip((r1-10)/(r1-r0),1e-3,1)); lim=50-Ta-pl*.5; t50=np.where(r1>lim,-tau*np.log(np.clip((r1-lim)/(r1-r0),1e-3,1)),np.inf); f=lambda x:[round(float(v)) if np.isfinite(v) else None for v in np.percentile(x,(5,50,95))]
    out['fan stops, room %d C'%Ta]=dict(minutes_to_10K=f(t10),minutes_to_50C=f(t50)); print('fan stops, room',Ta,out['fan stops, room %d C'%Ta])
if len(sys.argv)>1: json.dump(out,open(sys.argv[1],'w'),indent=1)
