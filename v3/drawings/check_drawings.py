"""Checks the drawings: every sheet has its shape and its size, every custom line of the parts list has a sheet, and every custom part in the 3D model is drawn in the right number or listed as not needing a sheet. Run with FreeCAD's Python after make_drawings.py."""
import FreeCAD as App, Part, json, csv, os, sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import make_drawings as D
J=json.load(open(H+'/drawings.json')); bad=0
def t(ok,m):
    global bad; bad+=not ok; print(('PASS  ' if ok else 'FAIL  ')+m)
miss=[p['no'] for p in D.L if not all(os.path.exists(H+f) for f in('/step/NDM3-%d.step'%p['no'],'/svg/NDM3-%03d.svg'%p['no'])) or 'NDM3-%03d'%p['no'] not in J]; t(not miss,'%d sheets, each with a shape file and a drawing %s'%(len(D.L),miss or ''))
extra=[f for f in os.listdir(H+'/step') if int(f[5:-5]) not in [p['no'] for p in D.L]]; t(not extra,'No shape file without a sheet %s'%(extra or ''))
off=[];inv=[]
for p in D.L:
    s=Part.Shape(); s.read(H+'/step/NDM3-%d.step'%p['no']); b=s.optimalBoundingBox(False,False); z=J['NDM3-%03d'%p['no']]['size']
    if max(abs(a-c) for a,c in zip(z,(b.XLength,b.YLength,b.ZLength)))>.05: off.append(p['no'])
    if not s.isValid(): inv.append(p['no'])
t(not off,'Sizes on the sheets match the shapes %s'%(off or '')); t(not inv,'All shapes are sound %s'%(inv or ''))
# custom lines of the parts list -> sheets
B={'TK-W':[205],'wand':[207],'MX-01':[201],'MF-01':[202,208],'LT-A, LT-B, LT-C':[301],'LT-W':[304],'LS-T':[302],'FC-01':[203],'OC-01':[204],'BT-E, BT-U, spare':[211],'BT-D':[213],'EN-02':[156,155,174,187,189,190],'RP-01':[188],'DC-1, DV-1':[191,192],'LD-1':[303],'LR-1':[305],'FR, SK':list(range(100,113))+[120,121,122,123,124,130,131,132,133,134,135,136,137,138,148,183,184],'FR-02':[113,116],'FR-03':[117],'TR-01':[140,141,142,143,144,145],'CA-02':[114,115],'HD-01, LE-01':[146,150,151,181,182],'DB-01, DB-02':[160,161,180]}
W={'Rinse ball':[206],'Cups under':[212],'Work top':[152,153,154,157,162],'Acid cover':[139],'Brackets, hangers':[163,164,165,166,167,168,169,175,179,185,186],'Tray, splash cover':[176,177,178],'Keyed filler':[170,171,172,173]}
OWN='own board, circuit in electronics/'     # own circuit boards: the schematic is in electronics/, a sheet here shows only an outline
used=set([2]); lack=[]; op=[]
for r in csv.DictReader(open(H+'/../v3_bom.csv')):
    own=r['candidate'].startswith(OWN)
    if own: op.append(r['tag'])
    if own and not os.path.isdir(H+'/../electronics/'+r['candidate'][len(OWN):]): lack.append(r['candidate'])
    if r['candidate']!='custom drawing' and not own: continue
    k=B.get(r['tag']) or next((v for a,v in W.items() if r['part'].startswith(a)),None)
    if k: used|=set(k)
    elif not own: lack.append(r['part'][:50])
t(not lack,'Every custom line of the parts list has a sheet, and every own circuit board (%s) has a circuit in electronics/ %s'%(', '.join(op),lack or '')); un=[p['no'] for p in D.L if p['no'] not in used]; t(not un,'Every sheet belongs to a line of the parts list %s'%(un or ''))
# model parts
N={'Base rail front':112,'Base rail rear':112,'Inner base rail front':112,'Inner base rail rear':112,'Shelf rail front':105,'Shelf rail rear':106,'Cradle rail front':107,'Cradle rail rear':108,'Top rail front':109,'Top rail rear':110,'Top cross 170':111,'Top cross 885':111,'Post front 170':101,'Post front 885':102,'Post rear 170':103,'Post rear 885':104,'Caster adapter plate, 10 mm steel':114,'Caster sleeve, tapped M8':115,'Tank shelf':120,'Tank cradle plate':121,'Cartridge shelf':122,'WT-01 weighing plate':123,'Acid scale plate':124,'Enclosure mounting plate':130,'Rear skin':131,'Top deck':132,'Outlet panel':133,'Bay divider':134,'Front door frame':135,'Front door window':136,'Service door frame':137,'Service door window':138,'Acid cover, key locked':139,'Drip tray pan':140,'Drip tray front':141,'Tray handle':142,'Tray end stop':144,'Tray stop lug':145,'Handle flange':146,'Divider bracket':148,'Push handle outlet end':150,'Push handle screen end':151,'Work top mat':152,'Care cabinet':153,'Care cabinet door':154,'Sun hood, slides out over the screen':155,'Care cabinet shelf':157,'DB-01 tray':160,'DB-01 lid':180,'DB-02 dry box':161,'Calibration cup pH 4':162,'Calibration cup pH 7':162,'Calibration cup EC':162,'Calibration cup RINSE':162,'Calibration cup STORE':162,'DB-01 hanger':163,'DB-02 hanger':164,'P-02 rack':165,'AP-01 bracket':166,'AP-02 and AP-03 bracket':167,'PS-01 tray':168,'PS-02 side bracket':169,'TK-A keyed filler plate':170,'TK-B keyed filler plate':171,'TK-C keyed filler plate':172,'Fill collar A':173,'Fill collar B':173,'Fill collar C':173,'Wall standoff':174,'E-stop recess cup':175,'Probe box tray':176,'Probe box splash cover':177,'Probe box shelf':178,'MX-01 hanger plate':179,'Scale beam':113,'Cradle cross tube':116,'Ballast plate, 5 mm steel':117,'Tray front spacer':143,'Rinse ball':206,'MX-01 injection manifold':201,'MF-01 lower manifold':202,'MF-01 upper manifold':208,'FC-01 batch flow cell':203,'OC-01 outlet check cell':204,'TK-W break tank':205,'BT-E bottle':211,'BT-U bottle':211,'BT-S bottle':211,'BT-E cup':212,'BT-U cup':212,'BT-S cup':212,'BT-D pH down jug, 4.4 L':213,'Lifting boss':181,'Handle boss':182,'Top rail end cap':183,'Tray slide front bracket':184,'Level switch cap':185,'WT-02 spacer':186,'Main switch cup':187,'Threshold ramp, 20 mm':188,'Drip cover':191,'DV-1 divider, wand hose and cord':192}
FREE=('Weld','weld','label','Label','badge','marks','number','Rating plate','Name on','Stock ','Reagent','Acid 1 N','Mixed batch','water','loom','wire','cable','Cable','gasket','seal','Grommet','grommet','bumper','foot','strap','spacer','Spacer','cap text','lid letter','OS-1','Lamp','pad','Supply cable','level strip','End plug','rubber pad','clip','Base cross','rim','jumper','hood pull','PLC','Enclosure','HMI','slide','load cell','Tag','screw','ink','LD-1','Refill light','Cord cleat','SB-1','SP-1','WB-1')   # the last ones are own circuit boards, drawn in electronics/
M=json.load(open(H+'/model_parts.json')); q={}; un=[]
for n,k in M.items():
    if n in N: q[N[n]]=q.get(N[n],0)+k
    elif not any(f in n for f in FREE): un.append(n)
t(not un,'Every custom part in the 3D model has a sheet, or is cut from stock, a seal, a label or a weld %s'%(un or ''))
Q={p['no']:p['qty'] for p in D.L}; w=[(n,k,Q[n]) for n,k in q.items() if Q[n]!=k]; t(not w,'Numbers per machine match the 3D model %s'%(w or ''))
G={'LT-A, LT-B, LT-C':301,'LT-W':304,'LR-1':305,'BT-E, BT-U, spare':211,'BT-D':213,'TK-W':205,'MX-01':201,'FC-01':203,'OC-01':204,'LD-1':303,'LS-T':302,'wand':207}; Z={'Cups under':212,'Rinse ball':206,'Acid cover':139}; ba=[]
for r in csv.DictReader(open(H+'/../v3_bom.csv')):
    n=(G.get(r['tag']) or next((v for a,v in Z.items() if r['part'].startswith(a)),None)) if r['candidate']=='custom drawing' or r['candidate'].startswith(OWN) else None
    if n and Q[n]!=int(r['quantity']): ba.append((n,Q[n],r['quantity']))
t(not ba,'Numbers per machine match the parts list where one line is one part %s'%(ba or ''))
kg=sum(J['NDM3-%03d'%p['no']]['mass_kg']*p['qty'] for p in D.L if p['no'] in range(101,117) and p['no']!=114); print('Drawn frame tubes and sleeves without cross pieces: %.1f kg'%kg); print(bad,'failed')
