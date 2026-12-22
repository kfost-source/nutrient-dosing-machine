# builds the FreeCAD document (groups, tags, materials, master spreadsheet) and STEP. Runs after build.py in the same process.
import FreeCAD as App, Part, Import, re, csv
doc=App.newDocument('PR02_Nutrient_Dosing_Machine')
ss=doc.addObject('Spreadsheet::Sheet','Master'); 
for c,h in zip('ABCD',('Parameter','Value','Unit','Note')): ss.set(c+'1',h)
for r,row in enumerate(csv.DictReader(open(HERE+'/params.csv')),2):
    ss.set('A%d'%r,row['name']); ss.set('B%d'%r,'='+row['value']); ss.set('C%d'%r,row['unit']); ss.set('D%d'%r,row['note']); ss.setAlias('B%d'%r,row['name'] if len(row['name'])>2 else row['name']+'_') 
COLR=dict(ss=(.75,.75,.77),powder_white=(.93,.93,.9),powder_dark=(.12,.12,.13),powder_grey=(.8,.82,.82),pe_black=(.05,.05,.05),pe_natural=(.85,.9,.85),pp_black=(.08,.08,.08),blue_clear=(.1,.35,.9),lldpe_clear=(.8,.9,.95),lldpe_blue=(.1,.35,.85),bpt=(.85,.7,.45),red=(.8,.05,.05),yellow=(.95,.75,.05),liquid=(.6,.75,.5),wire_red=(.8,.1,.1),wire_green=(.1,.6,.2),wire=(.2,.35,.8),cable=(.1,.1,.1),abs_dark=(.12,.12,.13),abs_blue=(.1,.3,.75),brass=(.8,.65,.3),pvc_grey=(.35,.38,.42),label=(.95,.95,.9),screen=(.1,.3,.6),zinc=(.7,.72,.75))
# fastener holes: clearance 5.5 mm in sheet parts, 7.0 mm (M5 rivet nut) in frame tube, 9.0 mm for the M8 caster bolts. Cut here so that the solids match the drawings.
log=open(HERE+'/drill.log','w')
def drill():
    n=0; F=[(p,p['shape'].BoundBox) for p in PARTS if p['grp']=='Fasteners' or 'bolt' in p['name'] and p['grp']=='Casters']
    T=[p for p in PARTS if p['grp'] in('Skins','Frame') or p['name'].endswith('dry box')]
    for t in T:
        tb=t['shape'].BoundBox; cut=[]
        for f,b in F:
            if not tb.intersect(b): continue
            d=[b.XLength,b.YLength,b.ZLength]; k=d.index(max(d)); c=[b.Center.x,b.Center.y,b.Center.z]; m8='bolt' in f['name']
            r=4.5 if m8 else 3.5 if t['name'].split()[0] in('Base','Top','Shelf','Cradle','Post') and 'plate' not in t['name'] and 'deck' not in t['name'] else 2.75
            c[k]-=d[k]/2+3; ax=[0,0,0]; ax[k]=1; cut.append(Part.makeCylinder(r,d[k]+6,App.Vector(*c),App.Vector(*ax)))
        if cut:
            q=t['shape'].cut(cut)
            if q.isValid() and q.Volume>0 and q.Volume<t['shape'].Volume: t['shape']=q; n+=len(cut)
            else: log.write('drill failed '+t['name']+chr(10))
    log.write('fastener holes cut: %d'%n+chr(10))
drill(); log.close()
grp={}
for p in PARTS:
    if p['grp'] not in grp: g_=doc.addObject('App::Part',re.sub(r'\W','_',p['grp'])); g_.Label=p['grp']; grp[p['grp']]=g_
    o=doc.addObject('Part::Feature',re.sub(r'\W','_',p['name'])); o.Label=p['name']; o.Shape=p['shape']
    for k,v in(('Tag',p['tag']),('PartNumber',p['pn']),('Finish',p['fin']),('FidelityGrade',p['grade'])): o.addProperty('App::PropertyString',k,'PR02'); setattr(o,k,str(v))
    o.addProperty('App::PropertyFloat','MassKg','PR02'); o.MassKg=float(p['mass'])
    c=next((v for k,v in COLR.items() if p['fin'].startswith(k)),(.8,.8,.8))
    if hasattr(o,'ViewObject') and o.ViewObject: o.ViewObject.ShapeColor=c
    grp[p['grp']].addObject(o)
doc.CreatedBy=''; doc.LastModifiedBy=''; doc.recompute(); doc.saveAs(HERE+'/PR-02_assembly.FCStd')
Import.export([grp[k] for k in grp if k not in('Panel wiring','Fluids')],HERE+'/PR-02_assembly.step')

