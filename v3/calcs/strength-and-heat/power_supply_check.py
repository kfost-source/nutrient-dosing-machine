"""Power supply PS-01, Mean Well HEP-480-24A: enough power at 40 C on a 120 V outlet, and are its output wires thick enough?
Calculation only. usage: python3 power_supply_check.py [results.txt]
M = maker's data sheet (HEP-480-SPEC 2016-12-29, curves read by eye), S = second-hand table of NEC 400.5(A)(1), P = project figure, A = assumed."""
import sys
out=[]
def say(t): out.append(t); print(t)
RATED=480.; V=24.; ETA=.92                                   # M; A converter PS-02, as in ../v3_improvements.py (its maker says 91% typical)
def temp(t): return 1. if t<=50 else max(0,1-.4*(t-50)/15) if t<=65 else 0.   # M, 110 VAC curve: 100% to 50 C, 60% at 65 C, lying flat
def mains(v): return min(1.,.8+.2*(v-90)/20)                 # M: 80% at 90 V, 100% from 110 V
def can(t,v): return RATED*min(temp(t),mains(v))             # the lower of the two curves
branches=26+4+64+12+65+65+29+35+12+20+15                      # P, wire_list.csv
need={'worst real moment':(222+8+2.1)/ETA,'design need, with 30% spare':349.,'every branch at its limit at once, not a real case':branches/ETA}
say('What the supply can give, W')
for t in (40,50,55,60,65): say('  air around it %d C: '%t+', '.join('%d V: %.0f'%(v,can(t,v)) for v in (120,110,100,90)))
say('What the machine takes from it, W')
for n,p in need.items():
    hot=next(t/10 for t in range(650,399,-1) if can(t/10,120)>=p); say('  %-52s %.0f W, %.1f A, %.0f%% of the rating; enough up to %.0f C around the supply'%(n,p,p/V,100*p/RATED,hot))
say('Warm air under the drip cover, taken as a closed box of 0.13 m2 at 6 W/m2K (A, on the safe side: it is open below)')
for n,p,l in (('average load',56,(5,9)),('busy hours',118,(8,13))):   # losses A, from 94% at 230 V
    r=[x/(.13*6) for x in l]; say('  %-42s loses %d to %d W, +%.0f to %.0f C, so %.0f to %.0f C in a 40 C room: gives %.0f W or more'%(n,*l,*r,40+r[0],40+r[1],can(40+r[1],120)))
say('  the worst real moment lasts minutes. 22 W for 10 minutes warms 2.75 kg by about %.0f C more, so at worst %.0f C: gives %.0f W, needs 252 W'%(22*600/2475,40+13/.78+22*600/2475,can(40+13/.78+22*600/2475,120)))
say('Output wires: two cables side by side, each 17 AWG x 2, 0.3 m (M)')
I17=12.; f90=.91; f60=.82; R=.0166                           # S: two wires in use, 30 C; at 40 C for a 90 C or a 60 C cord; ohm/m
say('  one cable may carry %.1f A at 40 C (90 C cord), %.1f A (60 C cord)'%(I17*f90,I17*f60))
for n,i in (('worst real moment',need['worst real moment']/V),('with 30% spare',349/V),('full 20 A of the supply, also the limit of breaker CB-1',20.)):
    say('  %-56s %.1f A in each cable, %.2f V lost; %.1f A if one cable is loose: %s'%(n,i/2,i/2*2*.3*R,i,'within the limit of a 90 C cord' if i<=I17*f90 else 'TOO MUCH'))
if len(sys.argv)>1: open(sys.argv[1],'w').write('\n'.join(out)+'\n')
