"""Control box temperature, Version 3 prototype. Every loss and every surface with a low, likely and high value; 20,000 random draws give the range.
Each wall is solved with its own natural convection and radiation. Steady state, still air. usage: python3 control_box_heat.py out.json"""
import json,sys,numpy as np
rng=np.random.default_rng(3);N=20000
tri=lambda a,b,c: rng.triangular(a,b,c,N) if c>a else np.full(N,float(a))
# watts turned into heat inside the box: low, likely, high.   S = maker's figure, A = assumed
LOSS={
 'touch screen computer (S 6 W typical, 9 W most; part leaves through the glass)':(4.,5.,8.),
 'controller Opta (S 0.6 to 2.2 W)':(.8,1.5,2.2),
 'four output modules (S 3 W at most each)':(3.,6.,12.),
 'outlet check controller, a second Opta (S 0.6 to 2.2 W)':(.8,1.5,2.2),
 'safety relay (S 3.5 VA)':(2.,2.8,3.5),
 'watchdog relay (A)':(.7,1.2,2.),
 'contactors K1 and K2 (A: 2.3 W each, as a like part)':(3.,4.6,6.),
 'relays K3 and K4 (A)':(.5,1.,1.8),
 'two small converters and data hub (A)':(.8,1.5,2.5),
 'input guard, breaker, fuses, wires at the average current (A)':(.3,.7,2.)}
P0=(2.5,5.,8.)            # converter running empty, W (A: the sheet gives none)
def conv(P): p0=tri(*P0); return p0+(480*(1/.91-1)-p0)/480*P   # S: 91% typical at full load
sig=5.67e-8
def solve(q,Ta,sun=0.,gapback=None,fan=0.,stir=False,alpha=None,plume=None,extra=None):
    """air temperature inside; q W inside; sun W/m2 on front and free side"""
    dHI=tri(4.5,6.,8.) if not stir else tri(8.,10.,12.); eps=tri(.85,.9,.95); a=alpha if alpha is not None else tri(.35,.5,.65)
    pl=tri(.5,1.5,3.) if plume is None else plume
    # area m2, shading of radiation and convection, height, sun share. Box 600 x 400 x 150; one side 6 mm from the care cabinet; hood 7 mm above the top; rear 17 mm from the plate
    sc=tri(.8,1.,1.2)
    S={'front':(.191,1.,.6,1.),'free side':(.09,.95,.6,.6),'side by care cabinet':(.09,tri(.15,.3,.45),.6,0.),'rear, 17 mm gap':(.24,(tri(.3,.45,.6) if gapback is None else gapback),.6,0.),'top under hood':(.06,tri(.3,.5,.7),.2,0.),'bottom':(.06,tri(.4,.55,.7),.2,0.)}
    Ti=np.full(N,Ta+12.);Tw={k:np.full(N,Ta+6.) for k in S}; A0=Ta+pl
    for it in range(200):
        num=q+0.;den=np.full(N,fan*.33)+0.; num=num+fan*.33*Ta
        for k,(A,f,L,ss) in S.items():
            d=np.abs(Tw[k]-A0)+.3; ho=sc*f*(1.42*(d/L)**.25+eps*sig*4*((Tw[k]+A0)/2+273.15)**3); g=a*sun*ss
            Tw[k]=(dHI*Ti+ho*A0+g)/(dHI+ho); U=dHI
            num=num+A*dHI*Tw[k]; den=den+A*dHI
        new=num/den
        if np.abs(new-Ti).max()<1e-4: break
        Ti=new
    return Ti
def pc(x): return [round(float(v),1) for v in np.percentile(x,(5,50,95))]
if __name__=='__main__':
    el={k:tri(*v) for k,v in LOSS.items()}; E=sum(el.values()); out=dict(electronics_W=pc(E)); strat=tri(1.05,1.2,1.35)  # top module against the mean rise
    av=conv(43.); busy=conv(100.); out['converter_W_average_load_43W']=pc(av); out['converter_W_busy_100W']=pc(busy); out['converter_W_peak_222W_minutes']=pc(conv(222.))
    Q=E+av; out['total_W_average']=pc(Q)
    def rep(n,q,Ta,strf=strat,**k):
        T=solve(q,Ta,**k); top=Ta+(T-Ta)*strf; out[n]=dict(air_mean_C=pc(T),air_at_top_module_C=pc(top),rise_mean_K=pc(T-Ta),chance_top_over_50C=round(float((top>50).mean()),2),hottest_room_for_top_50C=pc(50-(top-Ta))); print(n.ljust(66),out[n])
    print({k:out[k] for k in list(out)})
    rep('as designed, room 25 C, average load',Q,25); rep('as designed, room 40 C, average load',Q,40); rep('as designed, room 40 C, busy hours (100 W)',E+busy,40)
    rep('as designed, outdoors 30 C, sun 600 W/m2 on door and side',Q,30,sun=600.); rep('as designed, outdoors 40 C, sun 600 W/m2',Q,40,sun=600.)
    rep('fix A: small fan stirring inside only, 40 C',Q+1.5,40,stir=True,strf=1.03)
    rep('fix B: converter moved out of the box, 40 C',E,40)
    rep('fix A+B, 40 C',E+1.5,40,stir=True,strf=1.03)
    rep('fix A+B and 40 mm more air behind the box, 40 C',E+1.5,40,stir=True,strf=1.03,gapback=tri(.65,.8,.9))
    rep('fix C: filter fan 15 m3/h through the box, 40 C',Q+2,40,stir=True,strf=1.1,fan=15.)
    rep('fix B+C, 40 C',E+2,40,stir=True,strf=1.1,fan=15.)
    rep('fix C, outdoors 40 C, sun 600 W/m2',Q+2,40,stir=True,strf=1.1,fan=15.,sun=600.)
    rep('fix C and a white sun shield, outdoors 40 C, sun 600 W/m2',Q+2,40,stir=True,strf=1.1,fan=15.,sun=60.)
    # production electronics: own boards instead of the bought controllers and watchdog
    pr=tri(3.,5.,8.)+tri(2.,2.8,3.5)+tri(3.,4.6,6.)+tri(5.,7.,10.)*.8+tri(.3,.7,2.); rep('production boards, 40 C (rough)',pr+av,40); rep('production boards, stirring fan, converter outside, 40 C (rough)',pr+1.5,40,stir=True,strf=1.03)
    # warm-up time
    T=solve(Q,40.); UA=Q/(T-40); C=6.8*2700/2700*0+ (6.8+3.9)*480+3.4*480+9*800; tau=C/UA/60; out['warm_up_minutes_to_63pct']=pc(tau); print('time constant min',pc(tau),'share of the rise after 2 h',pc(1-np.exp(-120/tau)),'after 6 h',pc(1-np.exp(-360/tau))); out['share_of_rise_after_2h']=pc(1-np.exp(-120/tau))
    print('UA W/K',pc(UA)); out['UA_W_per_K']=pc(UA)
    # V1 method (IEC 60890 surface weighting, 5.5 W/m2K) as a cross-check
    Ae=.9*(.24+.09+.09*.55)+.5*.24+.7*.06; out['cross_check_60890_like']=dict(area_m2=round(Ae,3),rise_K=pc(Q/(5.5*Ae))); print(out['cross_check_60890_like'])
    json.dump(out,open(sys.argv[1],'w'),indent=1)
