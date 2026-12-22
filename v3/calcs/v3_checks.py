"""Version 3 first-order checks. Inputs: Version 1 parts data/cost sheet, Version 2 G2 record and concept selection (22 Dec 2026). All results are estimates or calculations, not tests."""
import math
# cost, USD. V1 rules: bought parts x0.72 and custom x0.5 at 1,000; custom x1.9 at 1; 60 h x $45; overhead 10% + $900 at 1
v2=4301; labor_v2=607; custom=515+120; bought=v2-labor_v2-custom      # custom share: frame/panels 515 + tray etc. 120 (assumed)
ch=65*.72+(28+9)*.5+8*.72+15+.25*45                                   # one bottle channel: pump, bottle+cup, check valve, driver/wiring, 15 min
v3=v2+2*ch
def proto(b,c): m=b/.72+c/.5*1.9; l=60*45; return m+l+.1*(m+l)+900
p2=proto(bought,custom)
opta=192+3*150.80+228.70; hmi=489.50                                    # prototype uses Opta + 3 output modules + 1 analog module, 10.1 in screen
p3=proto(bought+2*(65+8+15)*.72,custom+2*37*.5)+1.1*(opta+hmi-146/.72-150)
print(f'cost 1,000: V1 7455, V2 {v2}, V3 {v3:.0f} (+{2*ch:.0f}); range {3720+2*ch:.0f}-{5208+2*ch:.0f}; after savings {4006+2*ch:.0f}')
print(f'prototype: V1 16264, V2 {p2:.0f}, V3 {p3:.0f}')
# mass, kg
dry=78+2*(.4+.1+.05); full=143+2*(.55+1.05); print(f'mass V3 dry {dry:.1f}, full {full:.1f}; with V2 growth allowance {dry+16:.0f} / {full+15:.0f}')
# tray on a 2 deg slope: V1 pan 700 x 500 mm, 28.6 L
lost=.5*math.tan(math.radians(2))*700*700*500/1e6
for h in(82,90): v=28.6+(h-82)*.35; print(f'tray {h} mm: level {v:.1f} L, 2 deg slope {v-lost:.1f} L, need 25.0')
# power, worst simultaneous, W
w=dict(controller=10,screen=9,sensors=4,switch=3,two_delivery_pumps=130,one_dosing_pump=28.8,three_valves=30,beacon=3,safety=4); s=sum(w.values())
print(f'worst load {s:.0f} W; x1.3 = {s*1.3:.0f} W; V1 adapter 221 W')
# pH up use: 0.6 meq per L dilution water (2/3 of final), 1 N
for L in(200,640): u=L*2/3*.6; print(f'{L} L day: {u:.0f} mL pH up; 1 L bottle lasts {1000/u:.1f} days')
print(f'V1 1 L acid bottle at 390 mL/day: {1000/390:.1f} days; V2 4.25 L: {4250/390:.1f} days')
# strongest delivery: stop-delivery EC / 1.10 trip margin / target EC, capped 1.5
for z,t,c in(('greens',1.5,2.1),('herbs',1.5,2.0),('tomato',2.4,3.5),('pepper',1.8,2.2),('cucumber',2.0,3.3),('strawberry',1.6,2.2)): print(f'{z}: up to {min(1.5,c/1.1/t):.2f} x')
print('outputs needed on the prototype: 20; with 20% spare 24; Opta 4 relays + 3 modules x 8 =',4+24)
