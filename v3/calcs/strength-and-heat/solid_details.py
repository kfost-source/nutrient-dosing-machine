"""Detailed solid models of two places, meshed with gmsh, solved with CalculiX: python3 solid.py eye|corner outdir"""
import gmsh,sys,os,subprocess,json,numpy as np
which,opt,out=sys.argv[1],sys.argv[2],sys.argv[3]; os.makedirs(out,exist_ok=True)
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',1); o=gmsh.model.occ
box=lambda x0,x1,y0,y1,z0,z1:(3,o.addBox(x0,y0,z0,x1-x0,y1-y0,z1-z0))
cyl=lambda x,y,z,h,r:(3,o.addCylinder(x,y,z,0,0,h,r))
def cut(a,b): return o.cut(a if isinstance(a,list) else [a],b)[0]
def tube(x0,x1,y0,y1,z0,z1,t,ax):
    i=[[x0+t,x1-t],[y0+t,y1-t],[z0+t,z1-t]]; i['xyz'.index(ax)]=[[x0,x1],[y0,y1],[z0,z1]]['xyz'.index(ax)]; return cut(box(x0,x1,y0,y1,z0,z1),[box(*i[0],*i[1],*i[2])])
S=205.;mats={}
if which=='eye':
    # half of the screen-end top cross (y 25..280), top rail stub, post stub. web of the cross up, top rail open inward
    ch=cut(box(169.8,195.2,25,280,984,1009),[box(171.3,193.7,25,280,983,1007.5)])
    tr=cut(box(170,400,0,25,984,1009),[box(169,401,1.5,26,985.5,1007.5)]); post=tube(170,195,0,25,860,984,2.5,'z')
    fr=o.fuse(ch,tr+post)[0]; ho=[cyl(182,95,1000,20,5.4)]+[cyl(182,y,1000,20,3.3) for y in(16,64)]
    if 'tube' in opt:
        ch=tube(170,195,25,280,984,1009,2.5,'y'); tr=tube(170,400,0,25,984,1009,2.5,'x'); fr=o.fuse(ch,tr+post)[0]; fr=cut(fr,[cyl(182.5,95,980,40,10)]); fr=o.fuse(fr,[cyl(182.5,95,984,25,10)])[0]; ho=[cyl(182.5,95,980,40,4.25)]
    if 'tube' in opt: pass
    if 'plate' in opt: # fix: 6 mm steel plate 21 x 150 inside the channel under the web, welded, eye nut under it
        pl=box(172.5,192.5,30,170,1001.5,1007.5); fr=o.fuse(fr,[pl])[0]
    fr=cut(fr,ho); zn=1001.5 if 'plate' in opt else 984. if 'tube' in opt else 1007.5
    nut=cut(cyl(182,95,zn-8.4,8.4,8.4),[]) if 0 else None
    parts=[fr]
    if 'deck' in opt:
        dk=cut(box(170,400,0,280,1009,1012),[cyl(182,95,1000,20,5.4)]); fr,mp_=o.fragment(fr,dk)
    # load ring: underside of web (or plate) under the M10 nut, 16 mm across
    ring=o.addAnnulus if 0 else None
    xh=182.5 if 'tube' in opt else 182; ri=4.25 if 'tube' in opt else 5.4; d1=o.addDisk(xh,95,zn,8.2,8.2); d2=o.addDisk(xh,95,zn,ri,ri); rg=o.cut([(2,d1)],[(2,d2)])[0]
    v=[e for e in o.getEntities(3)]; o.fragment(v,rg); o.synchronize()
    P=1000.; sz=(2.2 if 'plastic' in opt else 1.6,8.)
else:
    y=0
    A=[tube(20,520,0,25,168,208,2,'x'),tube(20,520,60,85,168,208,2,'x')]
    for x in(20,170,380): A+=[tube(x,x+25,25,60,168,208,3,'y'),tube(x,x+25,85,280,168,208,3,'y')]
    A+=[tube(170,195,0,25,208,360,2.5,'z')]
    if 'gusset' in opt:
        A+=[[box(195,255,11,14,208,268)]]; g=[ (3,o.addWedge(195,0,208,60,25,60)) ]
        o.remove(A.pop(),True); w=o.addPoint(195,10.5,208),o.addPoint(265,10.5,208),o.addPoint(195,10.5,278); l=[o.addLine(w[0],w[1]),o.addLine(w[1],w[2]),o.addLine(w[2],w[0])]; s=o.addPlaneSurface([o.addCurveLoop(l)]); o.remove(g,True); A+=[[e for e in o.extrude([(2,s)],0,4,0) if e[0]==3]]
    sl=[cyl(72.5+dx,yy,168,40,7) for dx in(-22,22) for yy in(12.5,72.5)]
    fl=[e for a in A for e in a]; fl=o.cut(fl,[cyl(72.5+dx,yy,160,60,7) for dx in(-22,22) for yy in(12.5,72.5)])[0]; fr=o.fuse(fl[:1],fl[1:]+sl)[0]
    pl=cut(box(17.5,127.5,-21,85,157.8,167.8),[])if 0 else [box(17.5,127.5,-21,85,157.8,167.8)]
    # screws: 8 mm steel stubs through a 0.2 mm gap so that plate and tubes touch only at the four screws (contact pressure on the rails ignored)
    st=[cyl(72.5+dx,yy,167.0,30,4.) for dx in(-22,22) for yy in(12.5,72.5)]
    fr=o.fuse(fr,pl+st)[0]; o.synchronize(); P=1.; sz=(3.0,9.)
ent=o.getEntities(3); print('volumes',len(ent))
for d,t in ent:
    b=gmsh.model.getBoundingBox(3,t); mats[t]='AL' if b[2]>1008.5 else 'ST'
fz=gmsh.model.mesh.field
if which=='eye':
    a=fz.add('Ball'); [fz.setNumber(a,k,v) for k,v in dict(XCenter=182,YCenter=95,ZCenter=1008,Radius=22,Thickness=50,VIn=sz[0],VOut=sz[1]).items()]
    b=fz.add('Box'); [fz.setNumber(b,k,v) for k,v in dict(XMin=165,XMax=210,YMin=-1,YMax=45,ZMin=970,ZMax=1015,Thickness=40,VIn=2.4,VOut=sz[1]).items()]; L=[a,b]
else:
    a=fz.add('Box'); [fz.setNumber(a,k,v) for k,v in dict(XMin=30,XMax=120,YMin=-5,YMax=90,ZMin=163,ZMax=212,Thickness=60,VIn=sz[0]+.6,VOut=sz[1]).items()]
    b=fz.add('Box'); [fz.setNumber(b,k,v) for k,v in dict(XMin=160,XMax=225,YMin=-2,YMax=30,ZMin=195,ZMax=235,Thickness=40,VIn=sz[0],VOut=sz[1]).items()]; L=[a,b]
mn=fz.add('Min');fz.setNumbers(mn,'FieldsList',L);fz.setAsBackgroundMesh(mn)
for k,v in {'Mesh.MeshSizeFromPoints':0,'Mesh.MeshSizeExtendFromBoundary':0,'Mesh.MeshSizeFromCurvature':0,'Mesh.ElementOrder':2,'Mesh.HighOrderOptimize':1,'Mesh.Algorithm3D':1}.items(): gmsh.option.setNumber(k,v)
gmsh.model.mesh.generate(3); T,XY,_=gmsh.model.mesh.getNodes(); XY=XY.reshape(-1,3); order=np.argsort(T);T=T[order];XY=XY[order]
E=[]; 
for d,t in ent:
    et,el,en=gmsh.model.mesh.getElements(3,t); E.append((t,el[0],en[0].reshape(-1,10)))
used=np.unique(np.concatenate([e[2].ravel() for e in E])); k=np.isin(T,used); T=T[k];XY=XY[k]; print('nodes',len(T),'elements',sum(len(e[1]) for e in E),flush=True)
def ns(f,c): w.write('*NSET,NSET=%s\n'%f); [w.write(', '.join(map(str,c[i:i+12]))+',\n') for i in range(0,len(c),12)]
w=open(out+'/m.inp','w'); w.write('*NODE,NSET=ALL\n'); [w.write('%d,%.6f,%.6f,%.6f\n'%(n,*p)) for n,p in zip(T,XY)]
for t,el,en in E:
    w.write('*ELEMENT,TYPE=C3D10,ELSET=V%d\n'%t); [w.write('%d,'%e+','.join(map(str,[n[0],n[1],n[2],n[3],n[4],n[5],n[6],n[7],n[9],n[8]]))+'\n') for e,n in zip(el,en)]
w.write('*MATERIAL,NAME=ST\n*ELASTIC\n193000,.3\n'); 
if 'plastic' in opt: w.write('*PLASTIC\n205,0\n240,.02\n320,.12\n480,.4\n')
w.write('*MATERIAL,NAME=AL\n*ELASTIC\n70000,.33\n'); [w.write('*SOLID SECTION,ELSET=V%d,MATERIAL=%s\n'%(t,mats[t])) for t in mats]
sel=lambda m:list(map(int,T[m])); x,y,z=XY.T; e=1e-3
if which=='eye':
    ns('SYM',sel(y>280-e)); ns('CUT',sel((abs(z-860)<e)|((x>400-e)))); r2=(x-182)**2+(y-95)**2; lm=(abs(z-zn)<e)&(r2<8.2**2+.1); ns('LOAD',sel(lm)); nl=int(lm.sum())
    w.write('*BOUNDARY\nSYM,2,2\nCUT,1,3\n'); Q=float(opt.split('@')[1]) if '@' in opt else 1000.
    # nut stiff: all ring nodes move together vertically
    c=sel(lm); w.write('*EQUATION\n'); [w.write('2\n%d,3,1,%d,3,-1\n'%(n,c[0])) for n in c[1:]]
    w.write('*STEP%s\n*STATIC\n%s*CLOAD\n%d,3,%g\n'%((',NLGEOM,INC=60','.1,1,1e-4,.2\n',c[0],Q) if 'plastic' in opt else ('','',c[0],Q))); w.write('*NODE FILE,FREQUENCY=1\nU\n*EL FILE\nS\n*NODE PRINT,NSET=LOAD\nU\n*END STEP\n')
else:
    ns('SYM',sel(y>280-e)); ns('CUT',sel((x>520-e)|(z>360-e))); lm=abs(z-157.8)<e; ns('LOAD',sel(lm)); w.write('*BOUNDARY\nSYM,2,2\nCUT,1,3\n')
    # unit cases on the caster plate: Fz=1000 N up; Fx=1000 N; My=100 Nm; Mx=100 N m, spread over the plate's nodes
    bx=(abs(abs(x-72.5)-40)<9)&(abs(abs(y-22.5)-30)<9)&lm; id_=T[bx]; X_=x[bx]-72.5;Yb=y[bx]-22.5; n=len(id_); X_-=0; Ix=(Yb**2).sum()-Yb.mean()**2*n;Iy=((X_-X_.mean())**2).sum()
    cases={'FZ':[(int(i),3,1000/n) for i in id_],'FX':[(int(i),1,1000/n) for i in id_],'MY':[(int(i),3,-1e5*(a-X_.mean())/Iy) for i,a in zip(id_,X_)],'MX':[(int(i),3,1e5*(a-Yb.mean())/Ix) for i,a in zip(id_,Yb)],'FY':[(int(i),2,1000/n) for i in id_]}
    json.dump({'offs':[float(X_.mean()),float(Yb.mean())]},open(out+'/o.json','w'))
    for nme,c in cases.items(): w.write('*STEP\n*STATIC\n*CLOAD,OP=NEW\n'); [w.write('%d,%d,%.8g\n'%q) for q in c]; w.write('*EL FILE\nS\n*END STEP\n')
w.close(); np.savez(out+'/mesh.npz',T=T,XY=XY); gmsh.finalize()
r=subprocess.run(['ccx','m'],cwd=out,capture_output=True,text=True,env=dict(os.environ,OMP_NUM_THREADS=os.environ.get('NT','2'))); print(r.stdout[-300:] if 'Job finished' not in r.stdout else 'solved')
