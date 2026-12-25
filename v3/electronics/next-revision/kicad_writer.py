"""Writes KiCad 9 schematics from the design data in boards.py: every pin gets a short wire and a net name, so the circuit can be read block by block and checked by KiCad's own electrical rules check.
Symbols come from KiCad's library (folder given by KICAD_SYMBOLS) and from ndm3.kicad_sym in this folder."""
import re,os,uuid,math,json
H=os.path.dirname(os.path.abspath(__file__)); LIBS=[H,os.environ.get('KICAD_SYMBOLS','/usr/share/kicad/symbols')]
NS=uuid.UUID('6a0c4c4e-6e64-4d33-8000-000000000003'); uid=lambda *a:str(uuid.uuid5(NS,'/'.join(map(str,a))))
def parse(s):
    t=re.compile(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)'); st=[[]]
    for m in t.finditer(s):
        if m.group(2)=='(': st.append([])
        elif m.group(2)==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(('S',m.group(1)) if m.group(1) is not None else m.group(3))
    return st[0][0]
def dump(x): return '"'+x[1]+'"' if isinstance(x,tuple) else '('+' '.join(map(dump,x))+')' if isinstance(x,list) else x
def sub(e,k): return [x for x in e if isinstance(x,list) and x and x[0]==k]
_c={}
def lib(n):
    if n not in _c:
        p=next(os.path.join(d,n+'.kicad_sym') for d in LIBS if os.path.exists(os.path.join(d,n+'.kicad_sym'))); _c[n]={e[1][1]:e for e in parse(open(p,encoding='utf-8').read()) if isinstance(e,list) and e[0]=='symbol'}
    return _c[n]
def symbol(l,n):
    e=lib(l)[n]; ex=sub(e,'extends')
    if not ex: return e
    b=symbol(l,ex[0][1][1]); pr={p[1][1]:p for p in sub(e,'property')}; o=['symbol',('S',n)]
    for x in b[2:]:
        if isinstance(x,list) and x[0]=='property' and x[1][1] in pr: o.append(pr.pop(x[1][1]))
        elif isinstance(x,list) and x[0]=='symbol': y=list(x); y[1]=('S',n+'_'+'_'.join(x[1][1].split('_')[-2:])); o.append(y)
        else: o.append(x)
    return o
def pins(e):
    r=[]
    for s in sub(e,'symbol'):
        u,st=map(int,s[1][1].split('_')[-2:])
        if st>1: continue
        for p in sub(s,'pin'):
            at=sub(p,'at')[0]; r.append(dict(unit=u,type=p[1],num=sub(p,'number')[0][1][1],name=sub(p,'name')[0][1][1],x=float(at[1]),y=float(at[2]),a=int(float(at[3])) if len(at)>3 else 0))
    return r
def body(e,unit):
    X=[];Y=[]
    for s in sub(e,'symbol'):
        u,st=map(int,s[1][1].split('_')[-2:])
        if u not in(0,unit) or st>1: continue
        for g in s[2:]:
            if not isinstance(g,list): continue
            if g[0]=='rectangle':
                for k in('start','end'): q=sub(g,k)[0]; X.append(float(q[1])); Y.append(float(q[2]))
            elif g[0]=='polyline':
                for q in sub(sub(g,'pts')[0],'xy'): X.append(float(q[1])); Y.append(float(q[2]))
            elif g[0]=='circle': q=sub(g,'center')[0]; X.append(float(q[1])); Y.append(float(q[2]))
            elif g[0]=='pin': q=sub(g,'at')[0]; X.append(float(q[1])); Y.append(float(q[2]))
    return min(X),max(X),min(Y),max(Y)
G=1.27; sn=lambda v:round(round(v/G)*G,4); f=lambda v:('%.4f'%v).rstrip('0').rstrip('.') or '0'
CW=1.12                                                   # width of one letter at 1.27 mm text
class Part:
    def __init__(s,ref,sym,value,nets,mpn='',fp='',note='',dnp=False):
        s.ref,s.sym,s.value,s.mpn,s.fp,s.note,s.dnp=ref,sym,value,mpn,fp,note,dnp; l,n=sym.split(':'); s.e=symbol(l,n); s.pins=pins(s.e); s.net={}
        nums={p['num'] for p in s.pins}; names={}
        for p in s.pins: names.setdefault(p['name'],set()).add(p['num'])
        for k,v in nets.items():
            for q in str(k).split(','):
                if q in nums: T=[q]
                elif q in names: T=names[q]
                else: raise SystemExit(f'{ref} {sym}: no pin {q}; has {sorted(nums)} {sorted(names)}')
                for t in T:
                    if t in s.net and s.net[t]!=v: raise SystemExit(f'{ref}: pin {t} given twice')
                    s.net[t]=v
        pos={}
        for p in s.pins: pos.setdefault((p['unit'],p['x'],p['y']),[]).append(p['num'])
        for ns in pos.values():                           # pins drawn on the same spot are joined
            v={s.net[n] for n in ns if n in s.net}
            if len(v)>1: raise SystemExit(f'{ref}: stacked pins {ns} on different nets {v}')
            for n in ns:
                if v: s.net[n]=next(iter(v))
        miss=[p['num']+'='+p['name'] for p in s.pins if p['num'] not in s.net]
        if miss: raise SystemExit(f'{ref} {sym} {value}: pins left open without saying so: {miss}')
        s.units=sorted({p['unit'] for p in s.pins if p['unit']}) or [1]
REVISIONS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'board_revisions.json')))   # the one place where a board's revision letter is set: drawings, print on the board and order notes all follow it
class Board:
    def __init__(s,key,title): s.key,s.title,s.rev,s.sheets,s.n=key,title,REVISIONS[key]['revision'],[],{}; s.parts=[]
    def sheet(s,name,title): s.sheets.append(dict(name=name,title=title,blocks=[])); return s
    def block(s,title,note=''): s.sheets[-1]['blocks'].append(dict(title=title,note=note,ics=[],rows=[])); return s
    def ref(s,p): s.n[p]=s.n.get(p,0)+1; return p+str(s.n[p])
    def add(s,p,sym,value,nets,mpn='',fp='',note='',row=False,dnp=False):
        r=p if p[-1].isdigit() else s.ref(p); q=Part(r,sym,value,nets,mpn,fp,note,dnp); s.parts.append(q); s.sheets[-1]['blocks'][-1]['rows' if row else 'ics'].append(q); return r
def place(pt,unit,x,y,rot=0):
    "pins of one unit: number, net, end point, outward direction"
    c,s_=round(math.cos(math.radians(rot))),round(math.sin(math.radians(rot))); r=[]
    for p in pt.pins:
        if p['unit'] not in(0,unit): continue
        px,py=p['x']*c-p['y']*s_,p['x']*s_+p['y']*c; r.append((p,x+px,y-py,(p['a']+180+rot)%360))
    return r
def write(b,out,date='2026-12-22'):
    os.makedirs(out,exist_ok=True); net_sheets={}
    for i,sh in enumerate(b.sheets):
        for bl in sh['blocks']:
            for p in bl['ics']+bl['rows']:
                for v in p.net.values(): net_sheets.setdefault(v,set()).add(i)
    framed=set(n for n,v in net_sheets.items() if len(v)>1); more=True
    while more:
        more=False
        for sh in b.sheets:
            for bl in sh['blocks']:
                for p in bl['ics']:
                    for u in p.units:
                        for d in(0,180):
                            side={p.net[q['num']] for q in p.pins if q['unit'] in(0,u) and (q['a']+180)%360==d}-{'NC','GND'}
                            if side&framed and side-framed: framed|=side; more=True
    root=uid(b.key,'root'); proj=b.key
    def emit(i,sh):
        sid=uid(b.key,'sheet',i); path=f'/{root}/{sid}'; o=[]; used={}; k=[0]
        U=lambda *a:uid(b.key,i,*a)
        def txt(x,y,t,size=1.27,bold=False): k[0]+=1; o.append(f'(text "{t}" (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""}) (justify left bottom)) (uuid "{U("t",k[0])}"))')
        def wire(x1,y1,x2,y2): k[0]+=1; o.append(f'(wire (pts (xy {f(x1)} {f(y1)}) (xy {f(x2)} {f(y2)})) (stroke (width 0) (type default)) (uuid "{U("w",k[0])}"))')
        def label(n,x,y,d):
            k[0]+=1; g=n in framed; rot={0:0,90:90,180:180,270:270}[d]; j={0:'left',90:'left',180:'right',270:'right'}[d]
            o.append((f'(global_label "{n}" (shape passive) (at {f(x)} {f(y)} {rot}) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify {j})) (uuid "{U("l",k[0])}"))') if g else f'(label "{n}" (at {f(x)} {f(y)} {rot}) (effects (font (size 1.27 1.27)) (justify {j} bottom)) (uuid "{U("l",k[0])}"))')
        def inst(p,unit,x,y,rot,rx,ry,vx,vy,just='left'):
            l=p.sym; used[l]=p.e; e=p.e; hid='(hide yes)'
            pr=[('Reference',p.ref,rx,ry,''),('Value',p.value,vx,vy,''),('Footprint',p.fp,x,y,hid),('Datasheet','',x,y,hid),('Description',p.note,x,y,hid),('MPN',p.mpn,x,y,hid)]
            a=(360-rot)%360 if rot in(90,270) else 0
            o.append(f'(symbol (lib_id "{l}") (at {f(x)} {f(y)} {rot}) (unit {unit}) (exclude_from_sim no) (in_bom yes) (on_board {"yes" if p.fp else "no"}) (dnp {"yes" if p.dnp else "no"}) (uuid "{U("s",p.ref,unit)}") '+' '.join(f'(property "{n}" "{v}" (at {f(px)} {f(py)} {90 if rot in(90,270) else 0}) (effects (font (size 1.27 1.27)) (justify {just}) {h}))' for n,v,px,py,h in pr)+' '+' '.join(f'(pin "{q["num"]}" (uuid "{U("p",p.ref,unit,q["num"])}"))' for q in p.pins if q['unit'] in(0,unit))+f' (instances (project "{proj}" (path "{path}" (reference "{p.ref}") (unit {unit})))))')
        def power(kind,x,y,d):
            k[0]+=1; l='power:'+kind; e=symbol('power',kind); used[l]=e; rot={270:0,0:90,90:180,180:270}[d] if kind=='GND' else {90:0,180:90,270:180,0:270}[d]; r=f'#PWR{i+1}{k[0]:03d}'
            o.append(f'(symbol (lib_id "{l}") (at {f(x)} {f(y)} {rot}) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{U("g",k[0])}") (property "Reference" "{r}" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) (property "Value" "{kind}" (at {f(x)} {f(y+(3.4 if d==270 else 0))} 0) (effects (font (size 1 1)) (hide yes))) (property "Footprint" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) (hide yes))) (pin "1" (uuid "{U("gp",k[0])}")) (instances (project "{proj}" (path "{path}" (reference "{r}") (unit 1)))))')
        def term(p,q,x,y,d,L=2.54):
            n=p.net[q['num']]
            if n=='NC': k[0]+=1; o.append(f'(no_connect (at {f(x)} {f(y)}) (uuid "{U("n",k[0])}"))'); return
            dx,dy={0:(L,0),180:(-L,0),90:(0,-L),270:(0,L)}[d]; wire(x,y,x+dx,y+dy)
            if n=='GND': power('GND',x+dx,y+dy,d)
            else: label(n,x+dx,y+dy,d)
        LW=lambda n:(len(n)*CW+(4 if n in framed else 1)) if n not in('NC','GND') else 3
        # ---- lay out: chips of a block side by side, then its two-pin parts as rows, then the blocks on shelves
        geo=[]
        for bl in sh['blocks']:
            items=[]
            for p in bl['ics']:
                for u in p.units:
                    x0,x1,y0,y1=body(p.e,u); ps=[q for q in p.pins if q['unit'] in(0,u)]
                    ext=lambda d:max([LW(p.net[q['num']])+2.54 for q in ps if (q['a']+180)%360==d]+[1.27])
                    l=max(-min([q['x'] for q in ps]+[x0])+ext(180),0); r=max([q['x'] for q in ps]+[x1])+ext(0); t=max([q['y'] for q in ps]+[y1])+ext(90)+4.5; bt=-min([q['y'] for q in ps]+[y0])+ext(270)
                    r=max(r,x0+len(p.value)*CW+2); items.append((p,u,l,r,t,bt,x0,y1))
            geo.append((bl,items))
        PAGES=[('A4',297,210),('A3',420,297),('A2',594,420),('A1',841,594)]
        def layout(W,Hh):
            X0=12.7; Y0=25.4; CELL=(68.58,8.89); res=[]; put=[]
            for bl,items in geo:
                rows=[]; cur=[]; w=0; lim=W-2*X0-5; nt=len(bl['rows'])
                for it in items:
                    ww=it[2]+it[3]+3
                    if cur and w+ww>min(lim,300): rows.append(cur); cur=[]; w=0
                    cur.append(it); w+=ww
                if cur: rows.append(cur)
                iw=max([sum(a[2]+a[3]+3 for a in r) for r in rows]+[0]); nc=max(1,int((max(iw,60)+3)//CELL[0]),-(-nt//8))
                while nc*CELL[0]>lim: nc-=1
                nc=min(nc,max(nt,1)); nr=-(-nt//nc); notes=bl['note'].split('\n') if bl['note'] else []
                bw=max(iw,nc*CELL[0] if nt else 0,len(bl['title'])*1.9+6,*[len(n)*1.18+4 for n in notes]) +6; hh=[max(a[4] for a in r)+max(a[5] for a in r)+4 for r in rows]; bh=9+3*len(notes)+sum(hh)+(nr*CELL[1]+5 if nt else 0)+2
                best=None                                 # lowest free place, then the leftmost
                for y in sorted({Y0}|{q[1]+q[3]+5 for q in put}):
                    for x in sorted({X0}|{q[0]+q[2]+5 for q in put}):
                        if x+bw>W-X0 or y+bh>Hh-12 or (y+bh>Hh-50 and x+bw>W-125): continue
                        if any(x<q[0]+q[2]+4.9 and q[0]<x+bw+4.9 and y<q[1]+q[3]+4.9 and q[1]<y+bh+4.9 for q in put): continue
                        best=(x,y); break
                    if best: break
                if not best: return None
                put.append((*best,bw,bh)); res.append((bl,rows,hh,nc,*best,bw,bh,notes))
            return res
        for pg,W,Hh in PAGES:
            L=layout(W,Hh)
            if L: break
        else: raise SystemExit(f'{b.key} sheet {sh["name"]} does not fit')
        sh['page']=pg; txt(14,21,sh['title'],3,True)
        for bl,rows,hh,nc,x,y,bw,bh,notes in L:
            x,y=sn(x),sn(y); k[0]+=1; o.append(f'(rectangle (start {f(x)} {f(y)}) (end {f(sn(x+bw))} {f(sn(y+bh))}) (stroke (width 0.15) (type dash) (color 120 130 140 1)) (fill (type none)) (uuid "{U("r",k[0])}"))')
            txt(x+2,y+5,bl['title'],2,True); yy=y+6
            for n in notes: yy+=3; txt(x+2,yy+1,n,1.27)
            yy+=3
            for r,h in zip(rows,hh):
                xx=x+3; top=max(a[4] for a in r)
                for p,u,l,rr,t,bt,x0,y1 in r:
                    cx,cy=sn(xx+l),sn(yy+top); inst(p,u,cx,cy,0,cx+x0,cy-max(y1,max([q['y'] for q in p.pins if q['unit'] in(0,u) and (q['a']+180)%360!=90]+[-99]))-3.2-(max([LW(p.net[q['num']])+2.54+q['y']-y1 for q in p.pins if q['unit'] in(0,u) and (q['a']+180)%360==90]+[0])),cx+x0,cy-max(y1,max([q['y'] for q in p.pins if q['unit'] in(0,u) and (q['a']+180)%360!=90]+[-99]))-1.2-(max([LW(p.net[q['num']])+2.54+q['y']-y1 for q in p.pins if q['unit'] in(0,u) and (q['a']+180)%360==90]+[0])))
                    for q,px,py,d in place(p,u,cx,cy): term(p,q,round(px,4),round(py,4),d)
                    xx+=l+rr+3
                yy+=h
            seen=set()
            for j,p in enumerate(bl['rows']):
                cx,cy=sn(x+3+(j%nc)*68.58+34.29),sn(yy+5+(j//nc)*8.89); ps=p.pins; vert=ps[0]['a'] in(90,270); rot=90 if vert else 0
                tx=cx-(len(p.ref)+len(p.value)+2)*.56; inst(p,1,cx,cy,rot,tx,cy-4,tx+(len(p.ref)+1.6)*CW,cy-4,'right' if rot else 'left')
                for q,px,py,d in place(p,1,cx,cy,rot): term(p,q,round(px,4),round(py,4),d)
        ls=[]
        for l,e in used.items(): y=list(e); y[1]=('S',l); ls.append(dump(y))
        t=sh['title']; open(f'{out}/{sh["name"]}.kicad_sch','w',encoding='utf-8').write(f'(kicad_sch (version 20250114) (generator "ndm3") (generator_version "9.0") (uuid "{sid[:-1]+"f"}") (paper "{pg}") (title_block (title "{b.title}") (date "{date}") (rev "{b.rev}") (company "Nutrient Dosing Machine, Version 3") (comment 1 "{t}") (comment 2 "Circuit design, checked by rules only. No board has been made or tested.")) (lib_symbols {" ".join(ls)}) '+'\n'.join(o)+' (embedded_fonts no))')
        return sid
    ids=[emit(i,sh) for i,sh in enumerate(b.sheets)]; o=[]
    for i,(sid,sh) in enumerate(zip(ids,b.sheets)):
        x,y=25.4+(i%3)*76.2,50.8+(i//3)*45.72
        o.append(f'(sheet (at {f(x)} {f(y)}) (size 63.5 25.4) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced yes) (stroke (width 0.15) (type solid)) (fill (color 235 242 247 1)) (uuid "{sid}") (property "Sheetname" "{sh["title"]}" (at {f(x)} {f(y-.8)} 0) (effects (font (size 1.5 1.5)) (justify left bottom))) (property "Sheetfile" "{sh["name"]}.kicad_sch" (at {f(x)} {f(y+26.2)} 0) (effects (font (size 1.27 1.27)) (justify left top))) (instances (project "{proj}" (path "/{root}" (page "{i+2}")))))')
    intro=getattr(b,'intro','').split('\n'); tt=''.join(f'(text "{t}" (exclude_from_sim no) (at 25.4 {f(25.4+3.6*j)} 0) (effects (font (size {2.4 if j==0 else 1.6} {2.4 if j==0 else 1.6}){" (bold yes)" if j==0 else ""}) (justify left bottom)) (uuid "{uid(b.key,"intro",j)}"))' for j,t in enumerate([b.title]+intro))
    open(f'{out}/{proj}.kicad_sch','w',encoding='utf-8').write(f'(kicad_sch (version 20250114) (generator "ndm3") (generator_version "9.0") (uuid "{root}") (paper "A4") (title_block (title "{b.title}") (date "{date}") (rev "{b.rev}") (company "Nutrient Dosing Machine, Version 3")) (lib_symbols) {tt} '+'\n'.join(o)+' (sheet_instances (path "/" (page "1"))) (embedded_fonts no))')
    if not os.path.exists(f'{out}/{proj}.kicad_pro'): open(f'{out}/{proj}.kicad_pro','w').write(json.dumps({"board":{},"meta":{"filename":proj+".kicad_pro","version":3},"schematic":{"legacy_lib_dir":"","legacy_lib_list":[]},"sheets":[[root,"Root"]]+[[i,s['title']] for i,s in zip(ids,b.sheets)],"text_variables":{}},indent=1)+'\n')
    open(f'{out}/sym-lib-table','w').write('(sym_lib_table (version 7) (lib (name "ndm3") (type "KiCad") (uri "${KIPRJMOD}/../ndm3.kicad_sym") (options "") (descr "Symbols that KiCad 9 does not have")))\n')
