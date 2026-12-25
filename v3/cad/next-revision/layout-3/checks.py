"""Fit, clash, weight, tilt, tray and service checks on layout 3. Same methods as layout 2, plus an edge check. Threads are checked as plain cylinders of the full thread diameter."""
import FreeCAD as App, Part
import json,math,time,os
from lib import *
import json,math,time,os
def go(M):
    P=M.P; t0=time.time(); res={}; RHO=M.RHO; SKIP=('Fluids',)
    # shape used for clash: check shape where there is one
    for q in P:
        q['cs']=q['chk'] if q['chk'] is not None else q['shape']; q['bb']=q['cs'].BoundBox
        if q['mass'] is None: q['mass']=sum(x.Volume for x in q['shape'].Solids)*1e-9*RHO.get(q['fin'],1100)
    def ob(q): b=q['bb']; return q['cs'].optimalBoundingBox(False,False) if (b.XMin<0 or b.XMax>955 or b.YMin<-10 or b.YMax>570 or b.ZMin<3 or b.ZMax>1030) else b
    O=[(q['name'],ob(q)) for q in P]; e=[]
    for ax in 'XYZ':
        lo=min(O,key=lambda o:getattr(o[1],ax+'Min')); hi=max(O,key=lambda o:getattr(o[1],ax+'Max')); e+=[getattr(lo[1],ax+'Min'),getattr(hi[1],ax+'Max')]; res['extreme_'+ax]=[lo[0],hi[0]]
    res['envelope']=[round(x,1) for x in e]; res['size']=[round(e[i+1]-e[i],1) for i in(0,2,4)]; res['limits']=[1000,610,1100]
    res['solids']=len(P); res['unique_shapes']=len({q['k'] for q in P}); res['threaded_pieces']=sum(1 for q in P if q['k'] in M.THREADED)
    res['invalid_shapes']=sorted({q['name'] for q in P if not q['shape'].isValid()})
    # clashes
    f={}; 
    def path(q):
        s=Part.Shape(q['cs']); pm=s.Placement; s.Placement=App.Placement(); h=(s.hashCode(),q['chk'] is not None)
        if h not in f:
            p=('%s/fin_%s.brep'%(M.CACHE,q['k'])) if q['chk'] is None else '%s/chk_%d_%d.brep'%(M.CACHE,os.getpid(),len(f))
            if q['chk'] is not None: s.exportBrep(p)
            f[h]=p; KEEP.append(s)
        return f[h],list(pm.toMatrix().A)
    KEEP=[]; pairs=[]; J=[]
    for i,p in enumerate(P):
        if p['grp']=='Fluids' or p['grp']=='Labels': continue
        for q in P[i+1:]:
            if p['sys']==q['sys'] or q['grp'] in('Fluids','Labels') or not p['bb'].intersect(q['bb']): continue
            jn=q['sys'] in p['conn'] or p['sys'] in q['conn'] or q['name'] in p['conn'] or p['name'] in q['conn']; a,b=path(p),path(q); pairs.append((p['name'],q['name'],jn,p['sys'],q['sys'])); J.append(dict(a=a[0],b=b[0],ma=a[1],mb=b[1]))
    R=M.farm('clash',J); cl=[];ex=[];er=[]
    for (a,b,jn,sa,sb),r in zip(pairs,R):
        if 'v' not in r: er.append((a,b,r.get('err','')[:60])); continue
        if jn:
            if r['v']>250: ex.append((round(r['v']),a,b))
        elif r['v']>2: cl.append((round(r['v']),a,b,sa,sb))
    res['pairs_checked']=len(J); res['clashes']=sorted(cl,reverse=True); res['joined_overlaps_over_250mm3']=sorted(ex,reverse=True); res['pairs_not_computed']=er
    print('clash pairs',len(J),'clashes',len(cl),'errors',len(er),'%.0fs'%(time.time()-t0),flush=True)
    for c in res['clashes'][:60]: print('  ',c)
    print('joined'); [print('  ',c) for c in res['joined_overlaps_over_250mm3'][:25]]
    # service paths
    OPEN={'front door','service door','rear skin','deck','work top','lights'}
    def way(tags,dr,far):
        b=None
        for q in P:
            if q['sys'] in tags and q['grp'] not in('Fluids','Hardware'): b=App.BoundBox(q['bb']) if b is None else b.united(q['bb'])
        x=[b.XMin+1,b.XMax-1,b.YMin+1,b.YMax-1,b.ZMin+1,b.ZMax-1]; k,sg='xyz'.index(dr[0]),dr[1]; x[2*k+(sg=='+')]=far; v=box(*x); o=set()
        for q in P:
            if q['sys'] in tags or q['name'] in('Tray end stop','Tray rear bumper') or q['sys'] in OPEN or q['grp'] in('Fluids','Labels','Welds') or not q['bb'].intersect(v.BoundBox): continue
            n=q['sys'] if q['grp']!='Frame' else q['name']
            if n in o or (q['grp']=='Hardware' and q['sys']=='frame'): continue
            if q['cs'].common(v).Volume>50: o.add(n)
        return sorted(o)
    res['in_the_way']={n:way(t,d,f_) for n,t,d,f_ in(('P-01 batch pump',['P-01'],'y-',-30),('P-02 water pump',['P-02'],'y-',-30),('DP-A nutrient pump',['DP-A'],'y-',-30),('DP-D acid pump',['DP-D'],'x+',1000),('IV-01 inlet valve',['IV-01'],'y+',600),('ZV-1 zone valve',['ZV-1'],'x+',1000),('ZV-9 zone valve',['ZV-9'],'y-',-30),('SV-01 series valve',['SV-01'],'x+',1000),('Air pump',['AP-01'],'y+',600),('Drip tray',['tray'],'y-',-600),('Mixing tank',['TK-M'],'y-',-400),('Flow cell',['FC-01'],'y-',-150),('Outlet cell',['OC-01'],'y-',-150))}
    # weight and tilt
    def com(s):
        v=[(x.Volume,x.CenterOfMass) for x in s.Solids]; m=sum(a for a,_ in v); return [sum(a*getattr(c,k) for a,c in v)/m for k in 'xyz'] if m else [0,0,0]
    dry=[(q['mass'],com(q['shape'])) for q in P if q['grp']!='Fluids' and q['mass']]; liq=[(q['mass'],com(q['shape']),q['shape'].BoundBox,q['name']) for q in P if q['grp']=='Fluids']
    md=sum(x[0] for x in dry); UN=5.0; M0=md+UN; res['modelled_dry_kg']=round(md,1); res['allowance_kg']=UN; res['dry_kg']=round(M0,1); g={}
    for q in P: 
        if q['grp']!='Fluids': g[q['grp']]=g.get(q['grp'],0)+q['mass']
    res['kg_by_group']={k:round(v,2) for k,v in sorted(g.items(),key=lambda x:-x[1])}
    def tilt(full,fill=1.0,skip=()):
        it=dry+[(UN,[450,280,485])]; lq=[(m*fill if b.ZLength>50 else m,[c[0],c[1],b.ZMin+(c[2]-b.ZMin)*fill],b) for m,c,b,n in liq if not any(k in n for k in skip)] if full else []; out={}
        for nm,ax,edge,sg in(('+X',0,M.CX[1]-M.OFFS,1),('-X',0,M.CX[0]+M.OFFS,-1),('+Y',1,M.W-M.CY-M.OFFS,1),('-Y',1,M.CY+M.OFFS,-1)):
            th=0
            while th<45:
                tn=math.tan(math.radians(th)); m_=Z=C=0
                for m,c in it: m_+=m;C+=m*c[ax];Z+=m*c[2]
                for m,c,b in lq: w=(b.XLength,b.YLength)[ax]; h=max(b.ZLength*fill,1); k=min(tn,2*h/w); d=w*w*k/(12*h); m_+=m;C+=m*(c[ax]+sg*d);Z+=m*(c[2]+w*w*k*k/(24*h))
                if sg*(edge-C/m_)<=Z/m_*tn: break
                th+=.05
            out[nm]=round(th,1)
        a=it+[(x[0],x[1]) for x in lq]; m_=sum(x[0] for x in a); return dict(kg=round(m_,1),cog=[round(sum(x[0]*x[1][i] for x in a)/m_) for i in range(3)],tilt=out,worst=min(out.values()))
    low=('Mixed','Dilution')
    for nm,a in dict(dry=(False,),full=(True,),half=(True,.5),top_full_bottom_empty=(True,1.0,low),top_half_bottom_empty=(True,.5,low)).items(): res['tilt_'+nm]=tilt(*a)
    d=res['tilt_dry']; y0,y1=M.CY+M.OFFS,M.W-M.CY-M.OFFS; mr=9.81*d['kg']*min(d['cog'][1]-y0,y1-d['cog'][1])/1000; H=res['size'][2]/1000; res['push_at_top']=dict(rule='250 N sideways at the highest point, empty machine, all wheels turned inward',overturning_Nm=round(250*H,1),holding_Nm=round(mr,1),factor=round(mr/(250*H),2),wheel_contacts_apart_mm=y1-y0)
    mt=sum(q['mass'] for q in P if q['sys']=='tray'); lq=0.001*(M.TX[1]-M.TX[0]-3)*497*98.5*1e-3; tr=(mt+lq)*(500-(280-y0)); rs=d['kg']*(d['cog'][1]-y0)-mt*(280-y0); res['tray_out_full']=dict(rule='tray pulled out 500 mm and brim full, everything else empty',tray_kg=round(mt+lq,1),factor=round(rs/tr,2))
    res['caster_need_kg']=round(res['tilt_full']['kg']/3,1); res['caster_rating_kg']=250; res['litres']={q['name']:round(q['shape'].Volume*1e-6,2) for q in P if q['grp']=='Fluids'}
    # gap round the weighed tank
    sc=[q for q in P if q['sys']=='TK-M' or q['name']=='WT-01 weighing plate']; G=[]
    for q in P:
        if q['sys'] in('TK-M','WT-01') or q['grp'] in('Fluids','Tubing','Labels'): continue
        for w in sc:
            if w['grp'] in('Fluids','Labels') or q['sys'] in w['conn'] or w['name'].startswith('Grommet'): continue
            b,c=w['bb'],q['bb']
            if max(b.XMin-c.XMax,c.XMin-b.XMax,b.YMin-c.YMax,c.YMin-b.YMax,b.ZMin-c.ZMax,c.ZMin-b.ZMax)<8: G.append((round(w['cs'].distToShape(q['cs'])[0],1),w['name'],q['name']))
    res['closest_to_weighed_tank']=sorted(G)[:6]
    TL=M.TX[1]-M.TX[0]-3; dep=98.5; sl=math.tan(math.radians(2)); res['tray_L_level']=round(TL*497*dep*1e-6,1); res['tray_L_2deg']=round(TL*497*(dep-TL*sl/2)*1e-6,1); res['tray_need_L']=25.0; res['seconds']=round(time.time()-t0)
    json.dump(res,open(M.HERE+'/layout3_results.json','w'),indent=1)
    json.dump([dict(name=q['name'],system=q['sys'],group=q['grp'],finish=q['fin'],basis=q['real'],mass_kg=round(q['mass'],4),box=[round(x,1) for x in(q['bb'].XMin,q['bb'].YMin,q['bb'].ZMin,q['bb'].XMax,q['bb'].YMax,q['bb'].ZMax)]) for q in P],open(M.HERE+'/layout3_parts.json','w'),indent=0)
    print({k:res[k] for k in('size','envelope','extreme_X','extreme_Y','extreme_Z','dry_kg','solids','unique_shapes','threaded_pieces','invalid_shapes','kg_by_group','tilt_dry','tilt_full','tilt_top_full_bottom_empty','push_at_top','tray_out_full','litres','closest_to_weighed_tank','tray_L_2deg')}); print(json.dumps(res['in_the_way']))
def edges(M):
    "sharp convex edges left on any part, threads aside"
    seen={}; 
    for q in M.P:
        if q['grp'] in('Fluids','Labels') or q['fin'] in('ink','labelw','screen') or 'fc' in q: continue
        seen.setdefault(q['k'],q['name'])
    ks=list(seen); R=M.farm('sharp',[dict(s='%s/fin_%s.brep'%(M.CACHE,k)) for k in ks]); o=sorted([(round(r.get('l',-1)),r.get('n'),seen[k],r.get('w')) for k,r in zip(ks,R) if r.get('n',1)],key=lambda x:-x[0])
    json.dump(dict(rule='convex edge turning more than 52 degrees, longer than 1 mm, helical thread faces left out',unique_shapes=len(ks),shapes_with_any=len(o),list=o),open(M.HERE+'/edge_check.json','w'),indent=0); print('shapes',len(ks),'with sharp edges',len(o)); [print('  ',x) for x in o[:45]]
