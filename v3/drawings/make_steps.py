"""Writes one STEP file per custom part. Frame, sheet-metal, tray and bottle shapes come straight from the 3D model (cad/layout-3). Plastic parts come from plastic_parts.py, and the model uses the same files (cad/layout-3/shapes).
Needs the model's finished shapes in a folder (index.json and .brep files), given as the first argument. Run with FreeCAD's Python."""
import FreeCAD as App, Part, json, sys, os
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import plastic_parts as pp
from plastic_parts import cyl,box
V=App.Vector; SH=sys.argv[1]; I=json.load(open(SH+'/index.json')); OUT=H+'/step/'; os.makedirs(OUT,exist_ok=True)
def get(n,k=0):
    q=[x for x in I if x['name']==n][k]; s=Part.Shape(); s.read(SH+'/'+q['k']+'.brep'); p=q['pl']; s.Placement=App.Placement(V(*p[:3]),App.Rotation(*p[3:])); return s
def alln(n): return [get(n,k) for k in range(len([x for x in I if x['name']==n]))]
# ---------------------------------------------------------------- what the sheets show differently from the model, in the model's own coordinates
def sleeves():
    "plain holes in place of the real threads"
    o=[]
    for q in alln('Caster sleeve, tapped M8'): b=q.optimalBoundingBox(False,False); o.append(cyl(7,40,((b.XMin+b.XMax)/2,(b.YMin+b.YMax)/2,168)).cut(cyl(3.4,42,((b.XMin+b.XMax)/2,(b.YMin+b.YMax)/2,167))))
    return o
PJ=json.load(open(H+'/../cad/layout-3/layout3_parts.json'))
def at(n): return [[(q['box'][i]+q['box'][i+3])/2 for i in range(3)] for q in PJ if q['name']==n]
def pan():
    "with its welded studs, as plain pins at the model's places"
    s=get('Drip tray pan'); return s.fuse([cyl(2.5,31,(x,30.2,z),'y',-1) for x,y,z in at('Tray front stud M5, welded')]+[cyl(2,8.2,(208.1 if x<500 else 871.9,y,z),'x',-1 if x<500 else 1) for x,y,z in at('Tray slide stud M4, welded')])
BX=(205,715,72,142,644,764); LX=[211.5,330,400,520,590,708.5]; LZ=(650.5,739.5); LT=746   # stock pump box: outside size, lid screws, top of the lid. Model coordinates
def boxtray():
    "open tray. The rim is 13 mm at the bottom and the ends and 31 mm at the top, so the lid comes out under the frame rail and the inside light"
    x0,x1,_,y1,z0,z1=BX; y0=75.5; r=lambda b,q:b.makeFillet(q,b.Edges); o=r(box(x0,x1,y0,y1,z0,z1),3.2); i=r(box(x0+2,x1-2,y0+2,y1-2,z0+2,z1-2),1.2); s=o.cut(i).cut(pp.rb(x0+13,x1-13,y0-1,y0+3,z0+13,LT-13,4,'y'))
    return s.cut([cyl(3.4,6,(x,y0-1,z),'y') for x in LX for z in LZ]+[cyl(2.7,5,(370+sx*61,y1-3,699+sz*41),'y') for sx in(-1,1) for sz in(-1,1)]+[cyl(2.75,5,(x,y1-3,670),'y') for x in(244,648)]+[cyl(25,6,(x0-1,108.5,704),'x')])
def kept(no):
    "sheet 180 was first cut from the model's old box. The model now reads this file, so it is kept as it is"
    s=Part.Shape(); s.read(OUT+'NDM3-%d.step'%no); return s
def db02():
    "the box as the model reads it (cad/layout-3/shapes), with the openings and screw holes for the two small pumps that the model adds"
    return get('DB-02 dry box')
def drilled(n,r):
    "a bar with a plain hole where the model has the thread"
    s=get(n); b=s.optimalBoundingBox(False,False); x,y=(b.XMin+b.XMax)/2,(b.YMin+b.YMax)/2; R=b.XLength/2; return cyl(R,b.ZLength,(x,y,b.ZMin)).cut(cyl(r,b.ZLength+2,(x,y,b.ZMin-1)))
def tank(): return get('TK-W break tank').fuse(get('Break tank rim')).removeSplitter()
FR=['Base rail front','Base rail rear','Inner base rail front','Inner base rail rear','Base cross 20','Base cross 170','Base cross 380','Base cross 620','Base cross 885','Shelf rail front','Shelf rail rear','Cradle rail front','Cradle rail rear','Top rail front','Top rail rear','Top cross 170','Top cross 885','Post front 170','Post front 885','Post rear 170','Post rear 885']
def cross():
    "the inside light has a screw in the left tube only. At the right one the model's hole meets the side wall of the tube, so that tube stays plain"
    a,c=alln('Cradle cross tube'); b=a.fuse(cyl(1.3,2,(376,31.5,a.BoundBox.ZMin))).removeSplitter(); b.translate(V(c.BoundBox.XMin-a.BoundBox.XMin,0,0)); assert b.isValid() and len(b.Solids)==1; return [a,b]
frame=lambda: Part.makeCompound([s for n in FR+['Scale beam'] for s in alln(n)]+cross()+sleeves())
def ga():
    o=[s for n in FR for s in alln(n)]+[get(n) for n in('Rear skin','Top deck','Outlet panel','Enclosure mounting plate','Front door frame','Service door frame','Drip tray front','Tray handle','Push handle outlet end','Push handle screen end','Care cabinet door','Acid cover, key locked')]
    for n in('Care cabinet','Enclosure','Enclosure door','E-stop recess cup'): b=get(n).optimalBoundingBox(False,False); o.append(Part.makeBox(b.XLength,b.YLength,b.ZLength,V(b.XMin,b.YMin,b.ZMin)))   # plain blocks, so the sheet stays readable
    o.append(get('Ballast plate, 5 mm steel'))
    for q in alln('Caster adapter plate, 10 mm steel'): b=q.optimalBoundingBox(False,False); o.append(Part.makeBox(b.XLength,b.YLength,b.ZLength,V(b.XMin,b.YMin,b.ZMin)))
    return Part.makeCompound(o)
N=lambda n,k=0:(lambda: get(n,k)); P=lambda n:(lambda: pp.S[n])
JOB={2:ga,100:frame,101:N('Post front 170'),102:N('Post front 885'),103:N('Post rear 170'),104:N('Post rear 885'),105:N('Shelf rail front'),106:N('Shelf rail rear'),107:N('Cradle rail front'),108:N('Cradle rail rear'),109:N('Top rail front'),110:N('Top rail rear'),111:N('Top cross 170'),112:N('Base rail front'),113:N('Scale beam'),114:P('CA-AP'),115:P('CA-SL'),116:N('Cradle cross tube'),117:N('Ballast plate, 5 mm steel'),
 120:N('Tank shelf'),121:N('Tank cradle plate'),122:N('Cartridge shelf'),123:N('WT-01 weighing plate'),124:N('Acid scale plate'),130:N('Enclosure mounting plate'),131:N('Rear skin'),132:N('Top deck'),133:N('Outlet panel'),134:N('Bay divider'),135:N('Front door frame'),136:N('Front door window'),137:N('Service door frame'),138:N('Service door window'),139:N('Acid cover, key locked'),
 140:pan,141:N('Drip tray front'),142:N('Tray handle'),143:N('Tray front spacer'),144:N('Tray end stop'),145:N('Tray stop lug'),146:N('Handle flange'),148:N('Divider bracket'),
 150:N('Push handle outlet end'),151:N('Push handle screen end'),152:N('Work top mat'),153:N('Care cabinet'),154:N('Care cabinet door'),155:N('Sun hood, slides out over the screen'),157:N('Care cabinet shelf'),
 160:boxtray,161:db02,162:N('Calibration cup pH 4'),163:N('DB-01 hanger'),164:N('DB-02 hanger'),165:N('P-02 rack'),166:N('AP-01 bracket'),167:N('AP-02 and AP-03 bracket'),168:N('PS-01 tray'),169:N('PS-02 side bracket'),
 170:N('TK-A keyed filler plate'),171:N('TK-B keyed filler plate'),172:N('TK-C keyed filler plate'),173:N('Fill collar A'),174:N('Wall standoff'),175:N('E-stop recess cup'),176:N('Probe box tray'),177:N('Probe box splash cover'),178:N('Probe box shelf'),179:N('MX-01 hanger plate'),180:lambda: kept(180),181:lambda: drilled('Lifting boss',4.25),182:lambda: drilled('Handle boss',2.5),183:N('Top rail end cap'),184:N('Tray slide front bracket'),185:N('Level switch cap'),186:N('WT-02 spacer'),187:N('Main switch cup'),188:N('Threshold ramp, 20 mm'),189:N('Enclosure'),191:N('Drip cover'),192:N('DV-1 divider, wand hose and cord'),190:N('Enclosure door'),
 201:P('MX-01'),202:P('MF-01L'),203:P('FC-01'),204:P('OC-01'),205:tank,206:P('RB-01'),207:P('WD-02'),208:P('MF-01U'),211:P('BT-01'),212:N('BT-E cup'),213:N('BT-D pH down jug, 4.4 L'),301:P('LT-01'),302:P('LS-01'),303:P('LD-01'),304:P('LT-W'),305:P('LR-01'),
 156:lambda: pp.rb(0,360,0,560,0,2.5,6).cut([cyl(4.3,5,(x,y,-1)) for x in(15,345) for y in(15,545)]+[cyl(1.65,5,(x,y,-1)) for x in(20.25,83.75) for y in(32.6,193.4)])}   # the last four: fuse block F-1, tapped M4
if __name__=='__main__':
    want=[int(a) for a in sys.argv[2:]] or sorted(JOB)
    for no in want:
        s=JOB[no]().copy(); b=s.optimalBoundingBox(False,False); s.translate(V(-round(b.XMin,1),-round(b.YMin,1),-round(b.ZMin,1))); s.exportStep(OUT+'NDM3-%d.step'%no); print(no,len(s.Solids),s.isValid(),[round(x,1) for x in(b.XLength,b.YLength,b.ZLength)],flush=True)
    if len(want)>5:
        import collections; json.dump(dict(sorted(collections.Counter(q['name'] for q in PJ if q['basis'].startswith('custom')).items())),open(H+'/model_parts.json','w'),indent=0)
