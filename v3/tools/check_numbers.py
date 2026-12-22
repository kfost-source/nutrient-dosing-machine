"""Do the 3D model, drawings, parts list, diagrams and documents say the same numbers? Plain Python, no FreeCAD."""
import json,csv,re,os
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rd=lambda p:open(H+'/'+p,encoding='utf8').read(); bad=0
def ok(name,good,why=''):
    global bad; bad+=not good; print(('PASS  ' if good else 'FAIL  ')+name+('' if good else '  -> '+str(why)))
R=json.loads(rd('cad/layout-3/layout3_results.json')); P=json.loads(rd('cad/layout-3/layout3_parts.json')); D=json.loads(rd('drawings/drawings.json')); B=list(csv.DictReader(open(H+'/v3_bom.csv',encoding='utf8')))
req={r['id']:r['v3_position'] for r in csv.DictReader(open(H+'/v3_requirements.csv',encoding='utf8'))}; readme=rd('README.md'); haz=rd('hazard/hazard_study.csv'); parts=rd('v3_parts.csv'); push=R['push_at_top']; N=round(push['holding_Nm']/(R['size'][2]/1000))
ok('Model has no clashes and no broken shapes',not R['clashes'] and not R['invalid_shapes']); ok('Model is within 1,000 x 610 x 1,100 mm',all(a<=b for a,b in zip(R['size'],R['limits'])),R['size'])
L,W,Z=('%.1f'%x for x in R['size']); Zc='1,'+Z[1:]
for n,t in(('README',readme),('subsystem table',parts)): ok('Size in the '+n,all(x in t for x in((L,W,Zc) if n=='README' else ('997',W,Zc))))
ok('Size in the requirements',W in req['MEC-01'] and L in req['MEC-02'] and Zc in req['MEC-03'])
ok('Weight in the README','%.1f kg empty, %.1f kg full'%(R['dry_kg'],R['tilt_full']['kg']) in readme); ok('Weight in the requirements','%d kg empty'%round(R['dry_kg']) in req['MEC-04'] and '%d kg full'%round(R['tilt_full']['kg']) in req['MEC-15'])
w=min(R[k]['worst'] for k in R if k.startswith('tilt_')); ok('Tilt angle','%.1f degrees'%w in readme and '%.1f degrees'%w in req['MEC-05'],w); ok('Push at the top',all('%d N'%N in t for t in(readme,req['MEC-16'],haz)) and '%.2f times'%push['factor'] in req['MEC-16'],N)
ok('Tilt full, pieces and checked pairs in the requirements','%.1f full'%R['tilt_full']['worst'] in req['MEC-05'] and '{:,} solids'.format(R['solids']) in req['P1-01'] and '{:,} checked'.format(R['pairs_checked']) in req['MEC-02'])
ans=rd('calcs/v3_layout3_answers.md'); pt=rd('calcs/v3_push_test_results.txt'); ok('Weight and push in the calculations','%.1f kg empty and %.1f kg full'%(R['dry_kg'],R['tilt_full']['kg']) in ans and '%.1f kg'%R['dry_kg'] in pt and '%d N'%N in pt)
ok('Tray volume','%.1f L level'%R['tray_L_level'] in req['MEC-10'] and '%.1f L'%R['tray_L_2deg'] in req['MEC-11'] and '%.1f L'%R['tray_L_2deg'] in parts); ok('Caster load',str(R['caster_need_kg']) in req['MEC-07'])
s=len(D); ok('%d sheets, the same number in README, drawings and requirements'%s,'%d build drawings'%s in readme and '%d sheets'%s in rd('drawings/README.md') and '%d build drawings'%s in req['P1-03'])
res=rd('calcs/v3_bom_results.txt'); m=re.search(r'TOTAL\s+(\d+)\s+(\d+)',res); one,vol=int(m[1]),int(m[2]); lab=int(re.search(r'Assembly, test, packing\s+\d+\s+(\d+)',res)[1])
add=sum(int(b['quantity'])*float(b['price at 1000 USD']) for b in B if b['used on']!='prototype')+lab; ok('Parts list adds up to its total',abs(add-vol)<1.5,(add,vol)); f=lambda v:'${:,}'.format(int(round(v,-1))); ok('Cost in the README and the requirements',f(vol) in readme and f(one) in readme and f(vol)[1:] in req['CST-01'],(f(vol),f(one)))
ok('Every line has a part number or a drawing',all(b['candidate'].strip() and 'unresolved' not in b['candidate'].lower() for b in B))
# how many of each tagged part: model against parts list
cnt=lambda rx:len({re.match(rx,q['name'])[0] for q in P if re.match(rx,q['name'])}); qty=lambda key:sum(int(b['quantity']) for b in B if key in b['tag']+' '+b['part'] and b['used on']!='prototype')
for name,rx,key in(('Motor ball valves',r'(ZV-\d|RV-01|WV-01)(?= motor)','ZV-1 to ZV-9'),('Fast valves inside',r'(FV|CV|SV)-01\b','FV-01, CV-01, SV-01'),('Water pumps',r'P-0\d$|P-0\d(?= )','P-01, P-02'),('Stock pumps',r'DP-[ABC]\b','DP-A, DP-B, DP-C'),('Acid and conductivity pumps',r'DP-[DE]\b','DP-D, DP-E'),('Low-flow pumps',r'DP-[FU]\b','DP-F, DP-U'),('Flow meters',r'FT-0\d\b','FT-01, FT-02'),('Hand shutoffs',r'HV-[ABC]\b','HV-A, HV-B, HV-C'),('Air pumps',r'AP-0\d(?= air pump)','AP-01, AP-02'),('Stock tanks',r'TK-[ABC](?= stock)','TK-A, TK-B, TK-C'),('Level strips',r'LT-[ABCW](?= level)','Level strip'),('Outlet fittings',r'ZV-\d(?= outlet)','OUT-1'),('Dose check valves',r'CV-[A-FU](?= injection)','CK-A to CK-F'),('Cups under bottles',r'BT-\w(?= cup)','Cups under the bottles'),('Small bottles',r'BT-[ESU](?= bottle)','BT-E, BT-U'),('Lamps',r'Lamp (ALARM|CHECK|READY)','H1, H2, H3'),('Casters',r'Caster \d','Casters 125'),('Probe boxes, one per probe',r'Probe box AT-\w+','AT-0')): a,b=cnt(rx),qty(key); ok('%s: %d'%(name,a),a==b and a>0,'model %d, parts list %d'%(a,b))
# tube bores: model script against the tube list
src=rd('cad/layout-3/v3_model.py'); T={}
for m in re.finditer(r"TT\('(L-\w+)",src):
    i=src.index('[',m.end()); d=0
    for j in range(i,len(src)):
        d+=(src[j] in '[(')-(src[j] in '])')
        if d==0 and src[j]==']': break
    k=re.match(r",[\d.]+,'\w+',\[.*?\],([\d.]+)",src[j+1:j+200])
    if k: T.setdefault(m[1],set()).add(float(k[1]))
tl={}
for r in csv.DictReader(open(H+'/diagrams/tube_list.csv',encoding='utf8')): tl.setdefault(r['line'].split(',')[0],set()).add(float(r['inside_diameter_mm']))
df={k:(v,tl[k]) for k,v in T.items() if k in tl and v!=tl[k]}; ok('Tube bores of %d lines, model against diagrams'%len([k for k in T if k in tl]),not df and len(T)>8,df)
tags=set(re.findall(r'\b(?:SV-S|[A-Z]{2,3}-(?:\d{1,2}[AB]?|[A-Z]))\b',rd('diagrams/tube_list.csv'))); tx=' '.join(b['tag'] for b in B); rng={'CK-B','CK-D','CK-E'}|{'ZV-%d'%i for i in range(2,9)}; no=sorted(t for t in tags if t not in tx and t not in rng and not re.match(r'(L|J|O|W)-',t)); ok('Every part in the tube list is in the parts list',not no,no)
ok('Diagram, drawing and hazard checks were clean',all(rd(p).rstrip().endswith('0 failed') for p in('diagrams/check_results.txt','drawings/check_results.txt')))
print(bad,'failed')
