"""Drip tray on two plastic strips with a stop, instead of side slides. Hand calculation, 22 December 2026."""
import os
out=[]
def say(s): print(s); out.append(s)
g=9.81; full=35.0; empty=2.9; L=500.0   # kg brim full, kg empty (from the 3D model, plus 0.2 for the deeper pan), mm deep
say('Frame leaves (690-680)/2 = 5 mm a side; common 100 to 250 lb side slides need 13 to 19 mm. Narrowing the pan 28 mm would cut it from 25.8 to about %.1f L, under the 25 L goal.'%(25.8*(680-28)/680))
y0=2.0          # front end of the strips; pan runs from y=30 to 530
for pull in (200,300,350,400):
    cg=280-pull                         # y of the centre of the pan; the strips end at y0
    over=y0-cg; back=530-pull-y0        # mm the centre hangs past the strip, and arm to the rear rim
    r=max(0,full*over/back); say('pulled out %d mm: %3.0f mm of pan still on the strips; brim full the rear rim pushes up with %4.0f N on the shelf rail above it'%(pull,back,r*g))
pull=350; cg=280-pull; say('Tipping the empty cart with the tray out %d mm and brim full: %.1f kg m, against 11 kg m pulled right out'%(pull,full*(20-cg)/1000))
say('Stop: two M6 screws through the strips catch the front edge of the rear wall. Lift the empty tray 6 mm to take it out for washing.')
say('Rear rim to shelf rail: 6 mm, so a full tray at the stop droops about %.0f mm at its front before the rail holds it.'%(6*pull/(530-pull-y0)))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'v3_tray_stop_results.txt'),'w').write('\n'.join(out)+'\n')
