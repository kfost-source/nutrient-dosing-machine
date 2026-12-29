"""Pump, line, valve and eductor sizing for Version 3, 22 December 2026. First-order pressure losses, smooth tubes, water at 20 C. Not a test.
Pump curve: SHURflo 2088-474-144 data sheet at 24 V. Valve Cv 4.3: maker's catalog (NS201 series). Items marked e are assumed."""
import math
RHO,NU=998.,1.0e-6
def pipe(lpm,d,L,k=0):       # bar; k = sum of bend and fitting losses
    q=lpm/60000; v=q/(math.pi*d*d/4); re=v*d/NU; f=64/re if re<2300 else .3164/re**.25
    return (f*L/d+k)*RHO*v*v/2/1e5
valve=lambda lpm,cv:(lpm/3.785/cv)**2*.0689
PC=[(0,11.3),(.69,10.6),(1.38,8.5),(2.07,6.6),(2.76,4.7),(3.45,2.8)]                       # bar, L/min
def flow(p):
    for (p0,q0),(p1,q1) in zip(PC,PC[1:]):
        if p<=p1: return q0+(q1-q0)*(p-p0)/(p1-p0)
    return 0
out=[]
def say(s): out.append(s); print(s)
T=7.5
for name,hose in(('13 mm (1/2 in)',.0127),('10 mm (3/8 in)',.0095)):
    com={'outlet line 9.5 mm, 1.2 m, bends':pipe(T,.0095,1.2,6),'static mixer (e)':.10,'outlet cell (e)':.03,'SV-01, Cv 4.3':valve(T,4.3),'crop valve, full-bore ball':pipe(T,.0127,.1,.5),'outlet check valve (e)':.07,
     'crop hose %s, 15 m'%name:pipe(T,hose,15,8),'hose couplers and kit strainer (e)':.10,'kit flow meter (e)':.10,'float valve and spout (e)':.10,'lift 0.9 m':.088}
    c=sum(com.values())
    say('Shared path at %.1f L/min with a %s hose: %.2f bar'%(T,name,c))
    if hose>.01:
        for k,v in com.items(): say('   %-42s %.2f'%(k,v))
    for lab,qw,qc in(('3x batch, normal strength',5,2.5),('1.5x batch, cucumber',2.5,5),('strongest blend the program allows, 80% from the tank',1.5,6)):
        w=c+pipe(qw,.0095,1.5,8)+.08; b=c+pipe(qc,.0095,1.0,8)+valve(qc,4.3)+.08+.07
        say('   %-44s water pump %.1f L/min at %.2f bar (can do %.1f); batch pump %.1f at %.2f (can do %.1f)'%(lab,qw,w,flow(w),qc,b,flow(b)))
say('Smallest pressure drop a pilot valve must have to stay open is 4 psi = 0.28 bar (NS211 series). Across SV-01 at %.1f L/min there is only %.3f bar, across CV-01 at 2.5 L/min %.4f bar.'%(T,valve(T,4.3),valve(2.5,4.3)))
say('   So the pilot type fits only on house pressure (SV-S, IV-01). Everywhere else a valve that opens at zero pressure is needed.')
for d in(4.75,7.9): 
    A=math.pi*(d/1000)**2/4; say('Eductor with a %.2f mm opening at 9 L/min: %.2f bar'%(d,RHO*(9/60000/A/.9)**2/2/1e5))
say('Fine acid, 3 mL/min at most: 0.5 mm tube gives 0.016 mL a turn with 3 rollers, so %.0f rpm at most and %.0f rpm at 0.1 mL/min; the motor could reach 500 rpm = %.1f mL/min, so the driver has to be limited'%(3/.016,.1/.016,500*.016))
# dosing pumps, from the makers' tables: (tag, model, rollers, mL a turn at the two published speeds, highest order mL/min, speed the program allows). Kamoer KCM table at 24 V, 550 rpm, and 12 V, 350 rpm; KCM-B253 as sold: 420 mL/min at 350 rpm
for tag,mod,rol,pts,q,lim in(('DP-A, B, C','KCM-B253, 4.8 mm tube',3,((670,550),(420,350)),300,400),('   chosen before','KCM-B163, 3.2 mm tube',3,((300,550),(190,350),(160,300)),300,400),('DP-D, E','KCM-B196, 2.4 mm tube',6,((130,550),(82,350)),60,400),('   chosen before','KCM-B146, 1.6 mm tube',6,((60,550),(38,350)),60,400),('DP-F, U','Boxer 9QX, 0.5 mm tube',3,((4.8,300),(1.6,100)),3,240)):
    ml=min(a/n for a,n in pts); r=q/ml; say('%-16s %-24s %.3f mL a turn, %.3f a roller; %g mL/min needs %.0f rpm, %.0f with a tube worn 18%%; limit %d: %s'%(tag,mod,ml,ml/rol,q,r,r/.82,lim,'fits' if r/.82<lim else 'too slow'))
say('Largest simulated dose, 395 mL at 300 mL/min: %.0f s, %.0f s with a tube worn 18%%; the pump board stops at 150 s. Smallest, 52 mL: one roller of the KCM-B253 is %.2f%% of it'%(395/5,395/5/.82,1.19/3/52*100))
say('Mixing scale: 19 L batch, tank and fittings about %.0f kg (e) on one 50 kg cell; 40 mL dose = 44 g = 1 part in %.0f of the range'%(24,50000/44))
open(__file__.replace('.py','_results.txt'),'w').write('\n'.join(out)+'\n')
