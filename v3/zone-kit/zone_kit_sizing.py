"""Crop-zone kit sizing: tank, level, air, irrigation, power, cable, overflow. First-order calculations and assumed efficiencies, not tests."""
import math,json
Z=[('Lettuce, spinach',4.5,'raft'),('Basil, sage',1.0,'raft'),('Tomato',10.0,'drip'),('Pepper',7.0,'drip'),('Cucumber',2.5,'drip'),('Strawberry',15.0,'drip')]
DR=dict(name='55 gal drum',d=.578,h=.927,vol=216.,kg=11.7); SM=dict(name='30 gal drum',d=.46,h=.74,vol=114.,kg=6.)
LOW,FREE=.05,.06                         # m of water that covers the pump; m kept free under the overflow
def tank(t,n):
    a=t['vol']/1000/t['h']; return a*n, a*n*(t['h']-LOW-FREE)*1000
AIR_W,AIR_Q,HCC,ETA=4.5,5.0,1.07,.6      # W and L/min at 10 kPa (assumed small 24 V diaphragm pump); CO2 gas/water ratio at 21 C; share of equilibrium a bubble reaches (assumed)
PUMP_W,PUMP_Q=18.,5.0                    # 24 V submersible, 18 W rated; L/min at the emitters (assumed)
EL=.35+.2*(.84+1.92)                      # node 0.35 W; pH 35 mA and EC 80 mA at 24 V, powered 60 s in every 300 s
out=[]; tot=0
print('zone | area | peak day L | delivery L | need L | tank | usable L | level rise per delivery mm | 3% of it mm | air h after a delivery | average W')
for n,a,k in Z:
    pk=16*a; dl=min(57,pk*.45/.55); need=pk+dl; t,c=(SM,1) if need<96 else (DR,1) if need<185 else (DR,2); A,us=tank(t,c); assert us>=need,(n,us,need)
    V=min(us,1.25*need); kk=AIR_Q*60*HCC*ETA/V; hrs=5/kk                    # five time constants
    ndel=pk/dl; hday=min(24,ndel*hrs); airduty=max(hday/24,.35 if k=='raft' else .15)
    run=(24*7.5/60) if k=='raft' else 1.3*pk/PUMP_Q/60        # raft beds circulate 7.5 min an hour, drip beds get 30% over
    w=EL+AIR_W*airduty+PUMP_W*run/24; tot+=w
    out.append(dict(zone=n,area=a,peak_L=pk,delivery_L=round(dl),need_L=round(need),tank=f"{c} x {t['name']}",usable_L=round(us),rise_mm=round(dl/1000/A*1000),air_h=round(hrs,1),pump_h_day=round(run,1),avg_W=round(w,1),full_kg=round(c*(t['vol']+t['kg'])+6)))
    o=out[-1]; print(' | '.join(str(o[q]) for q in('zone','area','peak_L','delivery_L','need_L','tank','usable_L','rise_mm')),'|',round(.03*o['rise_mm'],1),'|',o['air_h'],'|',o['avg_W'])
print(f'six kits average {tot:.1f} W on a peak day, target 60; if the pumps and air ran all the time as assumed before: {6*(EL+AIR_W)+6*7:.0f} W')
pk=PUMP_W+6*(AIR_W+.35+2.76); print(f'most at one time with one irrigation pump allowed: {pk:.0f} W; without the rule {6*(PUMP_W+AIR_W+3.1):.0f} W; while the machine delivers and kits go quiet (pumps, air and probes off): {6*.35:.0f} W')
print(f'power supply: machine worst 237 W + quiet kits {237+2.1:.0f} W; with converter loss and x1.3 = {1.3*(237+2.1)/.92:.0f} W; link lost, one pump: {237+pk:.0f} W; PS-01 is 360 W')
for L in(10,20,30): i=(PUMP_W+AIR_W+3.1)/21; print(f'cable {L} m, 18 AWG: {2*L*.021*i:.2f} V drop at 21 V')
for d in(25,32,38): print(f'overflow bore {d} mm, 25 mm of water over the centre: {.6*math.pi/4*(d/1000)**2*math.sqrt(2*9.81*.025)*6e4:.0f} L/min against 11.3 most')
json.dump(dict(zones=out,average_W=round(tot,1),peak_W=round(pk)),open('zone_kit_sizing.json','w'),indent=1)
# cost, USD each: prototype list price, price at 1,000 machines (72% bought, 50% custom; estimates marked e)
B=[('tank(s) 55 gal drum, food grade',205,95,'list 204.99'),('pH probe, RS-485',160,48,'list about 127 GBP; own electronics at volume e'),('EC and temperature probe, RS-485',175,45,'list about 139 GBP; e at volume'),('level: dip tube and dry pressure sensor',18,7,'e'),('flow meter in fill head',15,8,'e'),('float shutoff valve',18,9,'e'),('irrigation pump, 24 V submersible, 18 W',25,16,'one seller lists 7 EUR; better pump e'),('air pump, stones, tubing, check valve',35,17,'e'),('own board NB-K (circuit in electronics/), IP67 box',100,48,'e; board 40 at volume, once six are made together'),('fill head, overflow, trap, screen (moulded or printed)',45,16,'e'),('floor leak sensor',12,5,'e'),('cable 15 m, plugs',55,26,'e'),('hose 15 m and couplers',40,20,'e'),('assembly and test, 0.8 h',36,36,'e')]
p1=sum(b[1] for b in B); p2=sum(b[2] for b in B); print(f'kit with one drum: about ${p1} once, ${p2} at volume'); tot1=6*(p1-205)+6*205+2*120; tot2=6*(p2-95)+6*95+2*55
print(f'six kits (6 large drums, 2 small): about ${tot1} once, ${tot2} at volume')
json.dump([dict(item=a,prototype_usd=b,volume_usd=c,basis=d) for a,b,c,d in B],open('zone_kit_cost.json','w'),indent=1)
