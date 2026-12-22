"""Push test: 250 N sideways at the highest point, machine empty, every wheel turned inward. Numbers from cad/layout-3/layout3_results.json. Hand formula."""
import json,os
H=os.path.dirname(os.path.abspath(__file__)); R=json.load(open(H+'/../cad/layout-3/layout3_results.json')); G=9.81; kg=R['dry_kg']; y,z=R['tilt_dry']['cog'][1:]; top=R['size'][2]/1000; half=62.5   # nearest wheel contact, mm from the front face
plate=sum(q['mass_kg'] for q in json.load(open(H+'/../cad/layout-3/layout3_parts.json')) if q['name'].startswith('Ballast plate')); o=[]
def f(n,m,cy,cz):
    hold=m*G*min(cy-half,560-half-cy)/1000; o.append('%-34s %5.1f kg, center %3.0f mm high, holds %5.1f N m against %5.1f, factor %.2f, tips at about %.0f N'%(n,m,cz,hold,250*top,hold/(250*top),hold/top))
f('as modelled',kg,y,z); m=kg-plate; f('without the 14 kg steel plate',m,(kg*y-plate*280)/m,(kg*z-plate*165.5)/m)
open(H+'/v3_push_test_results.txt','w').write('\n'.join(o)+'\n'); print('\n'.join(o))
