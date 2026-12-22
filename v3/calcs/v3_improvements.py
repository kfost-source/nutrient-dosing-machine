"""Six changes from the design review, checked by calculation, 22 December 2026. First-order estimates, not tests. Chemistry is in v3_second_acid.py.
Mass and tip angles are layout 2's (cad/layout_results.json)."""
import math
g=9.81
print('1. EC bottle: see v3_second_acid.py. +10% by potassium nitrate raises potassium 22%; +3% raises it 7%')
print('3. Voltage: battery on charge 29.2 V is %+.0f%%, coil heat x%.2f; lowest allowed 22.0 V is %+.0f%%'%(100*(29.2/24-1),(29.2/24)**2,100*(22/24-1)))
eff=.92; load=222; kits=2.1      # the kits stop their pumps and air while the machine delivers, so only their electronics add to the worst moment
print('   supply must give (%.0f + %.1f)/%.2f = %.0f W, x1.3 spare = %.0f W, so a 320 W adapter instead of 300 W; the converter gives 480 W'%(load,kits,eff,(load+kits)/eff,1.3*(load+kits)/eff))
box=2*(.6*.4+.6*.205+.4*.205)-.6*.4; UA=5.5*box; av=43
print('   converter heat: %.0f W on average, %.0f W at the short peak; box sheds %.1f W per C, so about +%.1f C on average (efficiency %.0f%% assumed)'%(av/eff-av,(load+kits)*(1/eff-1),UA,(av/eff-av)/UA,100*eff))
print('4. Cold: dissolving 1.0 mol/L potassium nitrate takes %.1f kJ/L, cooling the tank about %.0f C; air also evens out layers'%(34.9,34.9/4.1))
print('5. Tomato: 3.5/1.10/2.5 = %.2f; at 1.33 and EC 2.5 the stop limit would be %.2f, above 3.5. Limits are above the source water'%(3.5/1.1/2.5,1.33*1.1*2.5))
TL,TW,dep=674.,497.,88.5
def tray(d,lip): return TL*TW*(d-lip-TL/2*math.tan(math.radians(2)))/1e6
print('6. Tray: now %.1f L on a 2 degree slope only when brim full, %.1f L with a 10 mm lip; 10 mm deeper %.1f L with the lip (goal 25)'%(tray(dep,0),tray(dep,10),tray(dep+10,10)))
print('Open checks')
W=128*g; H=1.0705
for y0,y1,n in((42.5,517.5,'casters now'),(27.5,532.5,'casters 15 mm further out on each side')):
    t=(y1-y0-76)/2000; print('   push at the top, empty, wheels turned inward, %s: tips at %.0f N, against 250 N'%(n,W*t/H))
yw=(42.5+38)/1000; machine=(128-6)*(.280-yw); full=6+tray(dep+10,0); lever=yw-(.280-.500)
print('   tray pulled right out, brim full (%.0f kg), machine empty: holding %.0f, tipping %.0f kg m, factor %.1f; slides need %.0f kg a pair with 1.5 margin'%(full,machine,full*lever,machine/(full*lever),1.5*full))
print('   batches: 14 x 34.7 min = %.1f h, plus two stock refills at about 12 min = %.1f h (goal 9 h); with 15 min of air and 5 of rest, of which about 10 overlap the next batch, %.1f h if both refills fall inside the peak'%(14*34.7/60,14*34.7/60+.4,14*34.7/60+.4+20/60))
vol=.72
items={'second acid pump, tee and check valve, driver, 15 min':65*vol+8*vol+15+11.25,'24 V converter, 480 W (217 USD list at one US seller)':216.6*vol+6,'320 W adapter in place of 300 W (assumed)':15,'two small air pumps, tubes, check valves':28,
 'tray and shelf posts 10 mm taller':6,'vacuum breaker on the wand':9,'box temperature sensor':3}
print('Cost at 1,000 units'); 
for k,v in items.items(): print('   %-58s %4.0f'%(k,v))
s=sum(items.values()); print('   total +%.0f: machine 4,860 -> about %.0f (after savings 4,560 -> %.0f)'%(s,round((4860+s)/10)*10,round((4560+s)/10)*10))
print('   prototype +%.0f with 10%% overhead and a fourth output module: about 13,500 -> %.0f'%(1.1*(s/.72+150.8),round((13500+1.1*(s/.72+150.8))/100)*100))
print('   switched outputs: 22 + 2 air + 1 changeover relay = 25, with 20%% spare %d; prototype has 28 with three modules, 36 with four'%-(-25*1.2//1))
