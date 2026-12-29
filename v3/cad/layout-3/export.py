"""Meshes for the pictures, and the FreeCAD and STEP files."""
import FreeCAD as App, Part, MeshPart
import os,json,time,multiprocessing as mp,math
def mesh(M):
    OUT=M.OUT; os.makedirs(OUT,exist_ok=True); t=time.time(); todo=[]; seen=set()
    for q in M.P:
        k=q['k']; p='%s/%s.stl'%(OUT,k)
        if 'fc' in q:   # circuit board: one mesh for each color
            for c in sorted(set(q['fc'])):
                p='%s/%s_%s.stl'%(OUT,k,c)
                if k+c in seen or os.path.exists(p): continue
                seen.add(k+c); b='%s/fin_%s_%s.brep'%(M.CACHE,k,c); Part.makeCompound([g for g,e in zip(M.FIN[k].Faces,q['fc']) if e==c]).exportBrep(b); todo.append(dict(s=b,out=p,d=.03,n=q['fc'].count(c)))
            continue
        if k in seen or os.path.exists(p): continue
        seen.add(k); L=M.FIN[k].BoundBox.DiagonalLength; todo.append(dict(s='%s/fin_%s.brep'%(M.CACHE,k),out=p,d=.03 if L<40 else .06 if L<150 else .12,n=len(M.FIN[k].Faces)))
    todo.sort(key=lambda a:-a['n']); R=M.farm('mesh',todo) if todo else []; idx=[]
    for q,fn,c in [(q,q['k']+('_'+c if c else ''),c or q['fin']) for q in M.P for c in(sorted(set(q['fc'])) if 'fc' in q else [None])]:
        m=q['pm'].toMatrix(); idx.append(dict(f=fn+'.stl',name=q['name'],fin=c,grp=q['grp'],sys=q['sys'],real=q['real'],m=[[m.A11,m.A12,m.A13,m.A14/1000],[m.A21,m.A22,m.A23,m.A24/1000],[m.A31,m.A32,m.A33,m.A34/1000],[0,0,0,1]]))
    json.dump(idx,open(OUT+'/index.json','w')); print('meshed',len(todo),'errors',[r for r in R if r.get('err')][:3],'%.0fs'%(time.time()-t),flush=True)
GROUPS=None
def cad(M,light=False,out=None):
    "one FreeCAD file and one STEP file: every different shape once, linked at each place it is used. light: plain cylinders in place of threads"
    import Import
    out=out or os.environ.get('CADOUT',os.path.join(M.HERE,'build','cad')); os.makedirs(out,exist_ok=True); t=time.time(); nm='NDM-V3_layout3'+('_light' if light else '_full'); d=App.newDocument('NDM_V3_layout3'); d.License=''; d.LicenseURL=''; lib={}; grp={}
    hold=d.addObject('App::Part','Shapes'); hold.Label='Shapes used below'; hold.Visibility=False; n=0; top=[]
    for q in M.P:
        if q['grp']=='Fluids': continue
        if light and (q['grp']=='Labels' or q['fin'] in('ink','labelw')): continue   # no labels and no printed text
        s=q['shape']; pm=q['pm']; k=q['k']
        if light and q.get('chk') is not None: s=Part.Shape(q['chk']); pm=App.Placement(q['pm']); s2=Part.Shape(s); s2.Placement=pm.inverse().multiply(s.Placement); s=s2; k+='c'
        else: s=Part.Shape(s); s.Placement=App.Placement()
        g=q['grp']
        if g not in grp: grp[g]=d.addObject('App::Part','G_'+''.join(c if c.isalnum() else '_' for c in g)); grp[g].Label=g; top.append(grp[g])
        if light:
            o=d.addObject('Part::Feature','P%d'%n); s=Part.Shape(s); s.Placement=pm.multiply(s.Placement); o.Shape=s
        else:
            if k not in lib: b=d.addObject('Part::Feature','S_'+k[:8]); b.Label='Shape of '+q['name']; b.Shape=s; hold.addObject(b); lib[k]=b
            o=d.addObject('App::Link','P%d'%n); o.LinkedObject=lib[k]; o.LinkTransform=False; o.Placement=pm
        o.Label='%s [%s]'%(q['name'],q['real']); grp[g].addObject(o); n+=1
    d.recompute(); d.saveAs('%s/%s.FCStd'%(out,nm)); print(nm,n,'parts',len(lib),'shapes','%.0fs'%(time.time()-t),flush=True)
    Import.export(top,'%s/%s.step'%(out,nm)); [print(f,round(os.path.getsize(out+'/'+f)/1e6,1),'MB') for f in sorted(os.listdir(out))]; print('%.0fs'%(time.time()-t))
