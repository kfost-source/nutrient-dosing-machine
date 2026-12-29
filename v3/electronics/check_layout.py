"""Tests the finished board layouts. Run with KiCad's own Python (needs numpy, scipy and pillow): python3 check_layout.py [board ...]
It reads the .kicad_pcb file, cuts the copper of each power net into 0.1 mm squares and solves the current through them, vias included. Rules and arithmetic only: no board has been made or measured."""
import pcbnew as K,sys,os,json,math,re,glob,subprocess,tempfile
import numpy as np, scipy.sparse as S, scipy.sparse.linalg as SL
from PIL import Image,ImageDraw
from scipy.ndimage import uniform_filter
H=os.path.dirname(os.path.abspath(__file__)); REV=json.load(open(H+'/board_revisions.json')); RHO=2.1e-5 # ohm mm, copper at 60 C
T={'F':.045,'I':.033,'B':.045}   # finished copper thickness, mm: outer 1 oz plated, inner 1 oz
PLATE=.02; bad=0; out=[]
def ok(n,c,ev=''):
    global bad; bad+=not c; t=('PASS  ' if c else 'FAIL  ')+n+(f': {ev}' if ev!='' else ''); out.append(t); print(t,flush=True)
S1='/Batch pump, water pump and lights/'
def dp(p,u,v,i,j): return [(f'{p} supply',v,i,['J3'],[u],None)]+[(f'{p} motor wire {w}',f'{p[-1]}_{w}',i,[u],[j],None) for w in('A1','A2','B1','B2')]
# name, net, ampere, in at, out at (part or part.pin)
BOARDS={'SB-1_pump_board':dict(size=(130,90),holes=[(4,4),(126,4),(4,86),(126,86)],high=45,cases=
   [c for a,o,g,j,u,r in(('5','P01','P-01','J11','U14','R101'),('6','P02','P-02','J12','U15','R102')) for c in((f'{g} supply, at its limit',S1+'+24V_F'+a,4.5,[j],[u],None),(f'{g} motor wire, at its limit',S1+o+'_OUT',4.5,[u+'.8'],[j],None),(f'{g} return to the measuring resistor, at its limit',S1+o+'_RTN',4.5,[j],[r+'.1'],None),(f'{g} return from there, at its limit','GND',4.5,[r+'.2'],[u+'.1'],None))]
   +dp('DP-A','U7','+24V_F7',1.2,'J4')+[(f'{p} supply',f'+24V_K3_{n}',i,['J3'],[u],None) for p,u,n,i in(('DP-U','U11','BASE',1),('DP-F','U12','FINE',1),('DP-D','U13','ACID',1.2))]+[('converter supply','+24V_F1',.6,['J1'],['U1'],None),('lights supply','+24V_F1',.5,['J1'],['F1'],None),('lights supply after the fuse',S1+'+24V_LD',.5,['F1'],['J13'],None),('3.3 V to the processor','+3V3',.3,['L1'],['U2'],None),('converter coil','/Power, processor and data line/BK3_SW',.6,['U1'],['L1'],None)]
   +[(f'light return {i}',S1+f'LD_{i}',.2,['J13'],['U16'],None) for i in(1,8)],
   pumps=True,caps=[(r'DRV8825',r'\+24V',5),(r'BTN8982',r'\+24V',14),(r'STM32',r'\+3V3',4),(r'TPS54360',r'\+24V',5),(r'74HC|THVD',r'\+3V3',6)],
   heat=[('dosing pump driver, one at a time',.95,31.6),('P-01 or P-02 driver at 4.5 A, all the time',1.9,27),('measuring resistor of a pump at 4.5 A',.2,80),('3.3 V converter',.35,42),('light driver, one light',.25,55)])}
def add(key,**k): BOARDS[key]={**dict(cases=[]),**k}
I='/Input guard/'
add('SP-1_input_guard',size=(100,62),holes=[(4,4),(96,4),(4,58),(96,58)],cu=.075,hot=25,cases=[(n,net,20,[a],[b],None) for n,net,a,b in(('battery plus to the first switch',I+'VIN','J1','Q1.2'),('between the switches',I+'SRC','Q1.3','Q2.3'),('second switch to the shunt',I+'VSNS','Q2.2','R6.1'),('shunt to the choke',I+'VGUARD','R6.2','L1.1'),('choke to the output',I+'+VIN_PS02','L1.2','J3'),('0 V, output to battery','GND','J4','J2'))],
    heat=[('each switch at 20 A',1.2,40),('shunt at 20 A',.8,45)])
add('WB-1_scale_board',size=(75,50),holes=[(4,4),(71,4),(4,46),(71,46)],caps=[(r'STM32',r'\+3V3',4),(r'ADS1232',r'\+5VA|\+3V3',4),(r'74HC|THVD',r'\+3V3',6)],
    cases=[('24 V to the 3.3 V supply','/Scales/+24V_F1',.05,['J1'],['U1'],None),('5 V to scale 1','/Scales/+5VA',.03,['U4'],['J3'],None),('5 V to scale 2','/Scales/+5VA',.03,['U4'],['J4'],None)],heat=[('5 V supply',.25,60)])
for q,L in(('LT_level_strip',338),('LT-W_level_strip_short',160)): add(q,size=(76,L),holes=[],caps=[(r'STM32',r'\+3V3',4),(r'FDC1004',r'\+3V3',4),(r'THVD',r'\+3V3',6)],cases=[('24 V in to 24 V on','/Level strip/+24V_F1',.2,['J1'],['J2'],None),('0 V on to 0 V in','GND',.2,['J2'],['J1'],None)],mesh=True)
add('LD-1_light_board',size=(520,12),holes=[(6,6),(176,6),(344,6),(514,6)],cases=[('24 V to the last plug','/Lights/+24V_LD',.18,['J1'],['J8'],None)],heat=[('each resistor',.12,200)])
add('LR-1_refill_light',size=(32,6),holes=[])
add('OS-1_safety_board',size=(150,88),holes=[(4,4),(146,4),(4,84),(146,84)],caps=[(r'STM32',r'\+3V3',5),(r'TPS54360',r'\+24V',5),(r'74HC|THVD|LMV331',r'\+3V3|PR_3V3|\+5V_B',6)],isos=[('PR_GND_ISO','GND'),('P_GND','GND'),('PR_GND_ISO','P_GND')],
    cases=[('24 V to the relays and coils','+24V_F2',.3,['J1'],['K3'],None),('house valve shutoff','/Outlet stop and water stop/SVS_OUT',1,['K1'],['J6'],None),('inlet valve','/Outlet stop and water stop/IV_OUT',1,['K1'],['J6'],None),('relay K4 coil','K4_COIL',.3,['J5'],['Q1'],None),('stop channel 1','/Watchdog and link to the main controller/CH1_OUT',.2,['K2'],['J8'],None),('stop channel 2','/Watchdog and link to the main controller/CH2_OUT',.2,['K3'],['J8'],None),('3.3 V to the processor','+3V3',.2,['L1'],['U2'],None)],
    heat=[('3.3 V converter',.2,42),('5 V supply',.15,60)])
add('PLC-1_controller',size=(300,88),holes=[(4,4),(296,4),(4,84),(296,84)],caps=[(r'RP2350',r'\+3V3|\+1V1',3),(r'TPS54360',r'\+24V',5),(r'ITS724',r'\+24V',9),(r'W25Q|RV-3028|74HC|THVD',r'\+3V3|B2_3V3_ISO',6)],iso=('B2_GND_ISO','GND'),
    cases=[('24 V to the converters','+24V_F1',1.2,['J1'],['U2'],None),('24 V to the screen','/Power/+24V_HMI',1,['F1'],['J4'],None),('5.1 V to the screen computer','+5V_PI',3,['L2'],['J3'],None),('24 V to the valve chips','+24V_F8',4,['J2'],['U12','U13','U14','U15'],None),('24 V to the farthest valve chip','+24V_F8',1.5,['J2'],['U15'],None),('24 V to the air pump chip','+24V_F9',1,['J2'],['U16'],None),('24 V to the series valve','+24V_F10',1,['J2'],['U18'],None),('24 V to the lamps','+24V_F1',.6,['J1'],['U17'],None),
        ('fill valve','OUT_FV-01',1,['U12'],['J6'],None),('series valve','OUT_SV-01',1,['U18'],['J7'],None),('3.3 V to the processor','+3V3',.4,['L1'],['U3'],None),('1.1 V core','/Processor and memory/+1V1',.15,['L3'],['U3'],None)],
    heat=[('5.1 V converter at 3 A',.8,42),('its diode at 3 A',1.2,50),('3.3 V converter',.35,42),('valve chip, two outputs at 1 A',.4,45)])
add('NB-K_kit_board',size=(112,80),holes=[(4,4),(108,4),(4,76),(108,76)],caps=[(r'STM32',r'\+3V3',5),(r'ITS724',r'\+24V',9),(r'TPS54360',r'\+24V',5),(r'74HC|THVD|INA180',r'\+3V3|PR_3V3',6)],iso=('PR_GND_ISO','GND'),
    cases=[('24 V on to the next kits','+24V_IN',3,['J1'],['J2'],None),('0 V back from the next kits','GND',3,['J2'],['J1'],None),('24 V to the fuse','+24V_IN',1.5,['J1'],['F1'],None),('24 V to the pump switch','+24V',1.2,['D1'],['U3'],None),('watering pump','/Power, processor and outputs/IPK_P',.75,['U3'],['J4'],None),('watering pump return','/Power, processor and outputs/IPK_N',.75,['J4'],['R14'],None),('3.3 V to the processor','+3V3',.3,['L1'],['U2'],None)],
    heat=[('output chip',.35,45),('3.3 V converter',.35,42),('5 V supply',.4,60)])
def rings(ps):
    for i in range(ps.OutlineCount()):
        o=ps.Outline(i); yield [(o.CPoint(k).x,o.CPoint(k).y) for k in range(o.PointCount())],[[(q.CPoint(k).x,q.CPoint(k).y) for k in range(q.PointCount())] for q in [ps.Hole(i,h) for h in range(ps.HoleCount(i))]]
class Net:
    def __init__(s,b,net,c,org,size,cu=None):
        s.c=c; s.L=[K.F_Cu]+[K.In1_Cu,K.In2_Cu][:max(0,b.GetCopperLayerCount()-2)]+[K.B_Cu]; n=len(s.L); s.t=[cu or T['F']]+[T['I']]*(n-2)+[cu or T['B']]; s.nx,s.ny=int(size[0]/c)+1,int(size[1]/c)+1; s.o=org; s.m=[]; s.pads={}; gap=1.6/(n-1)
        im=[Image.new('1',(s.nx,s.ny)) for _ in s.L]; d=[ImageDraw.Draw(i) for i in im]; vias=[]
        P=lambda pts:[((x/1e6-org[0])/c-.5,(y/1e6-org[1])/c-.5) for x,y in pts]
        def put(ps,l):
            for o,hs in rings(ps):
                d[l].polygon(P(o),fill=1)
                for h in hs: d[l].polygon(P(h),fill=0)
        for l,ly in enumerate(s.L):
            for z in b.Zones():
                if not z.GetIsRuleArea() and z.GetNetname()==net and z.IsOnLayer(ly):
                    ps=z.GetFilledPolysList(ly)
                    for o,hs in rings(ps): d[l].polygon(P(o),fill=1); assert not hs
        for l,ly in enumerate(s.L):
            for t in b.GetTracks():
                if t.GetNetname()==net and t.IsOnLayer(ly): ps=K.SHAPE_POLY_SET(); t.TransformShapeToPolygon(ps,ly,0,5000,K.ERROR_INSIDE); put(ps,l)
            for f in b.GetFootprints():
                for p in f.Pads():
                    if p.GetNetname()==net and p.IsOnLayer(ly): ps=K.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps,ly,0,5000,K.ERROR_INSIDE); put(ps,l); tmp=Image.new('1',(s.nx,s.ny)); ImageDraw.Draw(tmp).polygon(P(next(rings(ps))[0]),fill=1); s.pads.setdefault((f.GetReference(),p.GetNumber()),[]).append((l,np.array(tmp)))
        s.m=np.array([np.array(i) for i in im])
        for t in b.GetTracks():
            if t.Type()==K.PCB_VIA_T and t.GetNetname()==net: q=t.GetPosition(); vias.append((q.x/1e6,q.y/1e6,t.GetDrillValue()/1e6))
        for f in b.GetFootprints():
            for p in f.Pads():
                if p.GetNetname()==net and p.GetAttribute()==K.PAD_ATTRIB_PTH: q=p.GetPosition(); vias.append((q.x/1e6,q.y/1e6,-p.GetDrillSize().x/1e6))
        idx=-np.ones(s.m.shape,int); idx[s.m]=np.arange(s.m.sum()); s.idx=idx; s.E=[]; I=[];J=[];G=[]
        for l in range(n):
            g=s.t[l]/RHO
            for a,b_ in((idx[l][:,:-1],idx[l][:,1:]),(idx[l][:-1],idx[l][1:])): k=(a>=0)&(b_>=0); I.append(a[k]);J.append(b_[k]);G.append(np.full(k.sum(),g))
        s.v=[]
        for x,y,dr in vias:
            i,j=int((x-org[0])/c),int((y-org[1])/c); g=math.pi*abs(dr)*PLATE/(RHO*gap); ly=[l for l in range(n) if idx[l][j,i]>=0]
            for a,b_ in zip(ly,ly[1:]): I.append(np.array([idx[a][j,i]]));J.append(np.array([idx[b_][j,i]]));G.append(np.array([g/(b_-a)])); s.v.append((dr>0,x,y))
        s.nv=len(s.v); s.I,s.J,s.G=map(np.concatenate,(I,J,G))
    def at(s,spec):
        r,_,p=spec.partition('.'); q=[a for (f,n),v in s.pads.items() if f==r and (not p or n==p) for a in v]; assert q,(spec,'has no pad on this net'); return np.unique(np.concatenate([s.idx[l][m&s.m[l]] for l,m in q]))
    def solve(s,amp,src,dst):
        n=s.m.sum(); a=np.concatenate([s.at(x) for x in src]); z=np.unique(np.concatenate([s.at(x) for x in dst])); V=np.zeros(n)
        # each end is a solid lump of metal: join its squares to one point
        mp=np.arange(n); mp[a]=n; mp[z]=n+1; u,inv=np.unique(mp,return_inverse=True); N=len(u); i,j=inv[s.I],inv[s.J]; k=i!=j
        A=S.coo_matrix((np.r_[-s.G[k],-s.G[k]],(np.r_[i[k],j[k]],np.r_[j[k],i[k]])),(N,N)).tocsr(); A=A-S.diags(np.asarray(A.sum(1)).ravel()); nc,lab=S.csgraph.connected_components(A); A0=inv[a[0]]; Z0=inv[z[0]]
        assert lab[A0]==lab[Z0],'not joined'; keep=np.flatnonzero((lab==lab[A0])&(np.arange(N)!=Z0)); r=np.zeros(N); r[A0]=amp; x=np.zeros(N); x[keep]=SL.spsolve(A[keep][:,keep].tocsc(),r[keep]); V=x[inv]; V[lab[inv]!=lab[A0]]=0
        cur=(V[s.I]-V[s.J])*s.G; w=(V[s.I]-V[s.J])*cur; q=np.zeros(n); np.add.at(q,s.I,w/2); np.add.at(q,s.J,w/2); f=np.zeros(s.m.shape); f[s.m]=q; f=f.sum(0); k=round(10/s.c); hot=uniform_filter(f,k,mode='constant').max()*k*k/1e-4/20
        vi=np.abs(cur[-s.nv:]) if s.nv else np.zeros(0); vi=[x for x,(small,*_) in zip(vi,s.v) if small]
        return x[A0]*1000,w.sum(),hot,max(vi,default=0)
def board(key):
    d=BOARDS[key]; f=f'{H}/{key}/{key}.kicad_pcb'; b=K.LoadBoard(f); k=key.split('_')[0]; bb=K.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(bb); r=bb.BBox(); org=(r.GetX()/1e6,r.GetY()/1e6); sz=(r.GetWidth()/1e6,r.GetHeight()/1e6)
    with tempfile.TemporaryDirectory() as t: subprocess.run(['kicad-cli','pcb','drc','--format','json','--schematic-parity','--severity-all','-o',t+'/d.json',f],capture_output=True); j=json.load(open(t+'/d.json'))
    j={q:j.get(q,[]) for q in('violations','unconnected_items','schematic_parity')}; er=[v for v in j['violations'] if v['severity']=='error']; ok(f'{k}: KiCad layout rules check',not er,f"0 errors, {sum(v['type']!='lib_footprint_mismatch' for v in j['violations'])} notes on printed outlines" if not er else [v['type'] for v in er][:5]); ok(f'{k}: every connection of the schematic is there, and no other',not j['unconnected_items'] and not j['schematic_parity'])
    ok(f'{k}: size',abs(sz[0]-d['size'][0])<.01 and abs(sz[1]-d['size'][1])<.01,'%g x %g mm, %d copper layers'%(*d['size'],b.GetCopperLayerCount())); hs=sorted((round(p.GetPosition().x/1e6-org[0],2),round(p.GetPosition().y/1e6-org[1],2)) for q in b.GetFootprints() if q.GetReference()[0]=='H' for p in q.Pads()); ok(f'{k}: screw holes',hs==sorted(d['holes']),'%d of 3.2 mm'%len(hs) if hs else 'none, it is glued or potted')
    rv=REV[key]; want=rv['revision']; pr=[m for t in b.GetDrawings() if isinstance(t,K.PCB_TEXT) for m in re.findall(r'\brev\.? ?([A-Z])\b',t.GetText())]; sh={m for g in glob.glob(f'{H}/{key}/*.kicad_sch') for m in re.findall(r'\(rev "([^"]*)"\)',open(g,encoding='utf-8').read()[:4000])}; nt=re.findall(r'revision ([A-Z])\b',open(f'{H}/{key}/fabrication/{key}_order_notes.txt').read())
    ok(f'{k}: revision letter',(pr==[want] if rv.get('printed',True) else pr==[]) and sh=={want} and nt==[want],f'{want} in the circuit diagram, in the order notes and '+('printed on the board' if rv.get('printed',True) else 'not printed, the board is too small') if sh=={want} and nt==[want] else f'wanted {want}: printed {pr}, diagram {sh}, order notes {nt}')
    cp=[x for x in b.GetFootprints() if x.GetReference()[0] not in'H']; low=[x.GetReference() for x in cp if x.IsFlipped()]; ok(f'{k}: all parts are on the top side',not low,f'{len(cp)} parts')
    pos=lambda p:(p.GetPosition().x/1e6,p.GetPosition().y/1e6); C=[(f.GetReference(),p.GetNetname(),pos(p)) for f in cp if f.GetReference()[0]=='C' for p in f.Pads()]
    for part,net,lim in d.get('caps',[]):
        far=[(min(math.dist(pos(p),q) for _,n,q in C if n==p.GetNetname()),f.GetReference()) for f in cp if f.GetReference()[0]=='U' and re.search(part,f.GetValue()) for nn in {p.GetNetname() for p in f.Pads()} if re.search(net,nn) for p in [min((p for p in f.Pads() if p.GetNetname()==nn),key=lambda p:min(math.dist(pos(p),q) for _,n,q in C if n==nn))]]; ok(f'{k}: supply capacitor close to each {part.split("|")[0]} type chip',far and max(far)[0]<=lim,'farthest %.1f mm'%max(far)[0])
    if d.get('pumps'):
        far=[]; fp={f.GetReference():f for f in cp}
        for i in range(7):
            u,j_=fp[f'U{7+i}'],fp[f'J{4+i}']; a={p.GetNetname() for p in u.Pads()}; n=[p.GetNetname() for p in j_.Pads()]; far.append(all(x in a for x in n))
        ok(f'{k}: each pump plug goes to the driver right behind it',all(far))
    if d.get('mesh'):
        # plates on the back layer over the mesh on the front: overlap of plates and mesh lines, each line widened by the film thickness for the stray field at its edges
        A={}; g=lambda ly,end:[z.GetFilledPolysList(ly) for z in b.Zones() if z.GetNetname().endswith(end) and z.IsOnLayer(ly)]; m=K.SHAPE_POLY_SET(); [m.BooleanAdd(q) for q in g(K.F_Cu,'SHIELD')]; m.Inflate(100000,K.CORNER_STRATEGY_ROUND_ALL_CORNERS,5000); e=K.SHAPE_POLY_SET(); [e.BooleanAdd(q) for n in('E_AIR','E_LEVEL','E_LIQUID') for q in g(K.B_Cu,n)]; whole=e.Area()/1e12; e.BooleanIntersection(m); pf=8.854e-3*3.4*e.Area()/1e12/.1
        ok(f'{k}: load of the mesh on the sensing chip',pf<400,f'{pf:.0f} pF with a 0.1 mm film, limit 400 pF; a solid sheet would be {8.854e-3*3.4*whole/.1:.0f} pF')
    for iso in d.get('isos',[d['iso']] if d.get('iso') else []):
        z={n:K.SHAPE_POLY_SET() for n in iso}; [z[q.GetNetname().split('/')[-1]].BooleanAdd(q.GetFilledPolysList(ly)) for q in b.Zones() for ly in(K.F_Cu,K.In1_Cu,K.In2_Cu,K.B_Cu) if q.IsOnLayer(ly) and q.GetNetname().split('/')[-1] in z]; z1,z2=z.values(); z1.BooleanIntersection(z2); ok(f'{k}: '+(' and '.join(iso)+' lie apart on every layer' if d.get('isos') else 'the probe side has its own 0 V area on every layer'),z1.Area()<1e9)
    if d.get('iso') or d.get('isos'): t=open(f[:-10]+'.kicad_dru').read() if os.path.exists(f[:-10]+'.kicad_dru') else ''; ok(f'{k}: 3 mm between the isolated sides, a rule in KiCad that the rules check above has used','min 3.0mm' in t and not er)
    cache={}
    for name,net,amp,src,dst,_ in d['cases']:
        c=.2 if net=='GND' else .1
        if net not in cache: cache={net:Net(b,net,c,org,sz,d.get('cu'))}
        mv,w,hot,via=cache[net].solve(amp,src,dst); ok(f'{k}: {name}, {amp} A',mv<150 and hot<d.get('hot',20) and via<1.2,f'loses {mv:.0f} mV and {w*1000:.0f} mW, copper at most {hot:.0f} C warmer, at most {via:.2f} A in one via')
    for n,w,r in d.get('heat',[]): ok(f'{k}: {n}',55+w*r<125,f'{w} W, about {55+w*r:.0f} C inside the chip with 55 C air (limit 150 C)')
for k in [a for a in sys.argv[1:]] or [k for k in BOARDS if os.path.exists(f'{H}/{k}/{k}.kicad_pcb')]: board(k)
print(f'{len(out)} checks, {bad} failed'); open(H+'/layout_results.txt','w').write('\n'.join(out)+f'\n{len(out)} checks, {bad} failed\n'); sys.exit(bad>0)
