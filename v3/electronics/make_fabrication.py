"""Makes the files a board maker needs from each finished layout, a layout PDF, a picture and a STEP shape. Run with KiCad's own Python: python3 make_fabrication.py [board ...]"""
import subprocess,sys,os,glob,zipfile,csv,shutil,re,collections,tempfile
import pcbnew as K
H=os.path.dirname(os.path.abspath(__file__)); run=lambda *a:subprocess.run(['kicad-cli',*a],check=True,capture_output=True)
for f in sorted(glob.glob(H+'/*/*.kicad_pcb')):
    key=os.path.basename(f)[:-10]
    if sys.argv[1:] and key not in sys.argv[1:]: continue
    b=K.LoadBoard(f); n=b.GetCopperLayerCount(); d=f'{H}/{key}/fabrication'; t=os.path.join(tempfile.gettempdir(),'fab_'+key); shutil.rmtree(t,ignore_errors=True); os.makedirs(t); os.makedirs(d,exist_ok=True); cu=['F.Cu','In1.Cu','In2.Cu','B.Cu'] if n==4 else ['F.Cu','B.Cu']
    run('pcb','export','gerbers','--no-protel-ext','--subtract-soldermask','-l',','.join(cu+['F.Paste','B.Paste','F.Silkscreen','B.Silkscreen','F.Mask','B.Mask','Edge.Cuts']),'-o',t+'/',f); run('pcb','export','drill','--format','excellon','--excellon-separate-th','--generate-map','--map-format','gerberx2','-o',t+'/',f)
    with zipfile.ZipFile(f'{d}/{key}_gerber.zip','w',zipfile.ZIP_DEFLATED) as z:
        for g in sorted(g for g in glob.glob(t+'/*') if not g.endswith('.pdf')): z.write(g,os.path.basename(g))
    run('pcb','export','pos','--format','csv','--units','mm','--side','both','--use-drill-file-origin','-o',f'{d}/{key}_placement.csv',f)
    r=subprocess.run(['kicad-cli','pcb','export','step','--subst-models','--force','-o',f'{H}/{key}/{key}.step',f],capture_output=True,text=True); [print('  no shape in the STEP file:',l.strip()[:150]) for l in (r.stdout+r.stderr).split('\n') if 'not find' in l.lower() or 'could not' in l.lower()]; run('pcb','render','--side','top','--background','opaque','-w','1800','-h','1300','--quality','high','-o',f'{H}/{key}/{key}.png',f)
    pages=[('F.Fab,F.Courtyard,Edge.Cuts','parts and their numbers')]+[(f'{l},Edge.Cuts',l) for l in cu]+[('F.Silkscreen,F.Mask,Edge.Cuts','print and solder openings')]; o=[]
    for k,(l,_) in enumerate(pages): q=f'{t}/p{k}.pdf'; run('pcb','export','pdf','--mode-single','-l',l,'-o',q,f); o.append(q)
    subprocess.run(['pdfunite',*o,f'{H}/{key}/{key}_layout.pdf'],check=True)
    G=collections.defaultdict(list)
    for p in b.GetFootprints():
        if p.GetReference()[0]!='H': G[p.GetValue(),p.GetFPIDAsString().split(':')[-1],p.GetFieldText('MPN') if p.HasFieldByName('MPN') else ''].append(p.GetReference())
    with open(f'{d}/{key}_parts.csv','w',newline='') as h:
        w=csv.writer(h); w.writerow(['Quantity','Value','Buy as','Land pattern','Places'])
        for (v,l,m),r in sorted(G.items(),key=lambda x:(x[1][0][0],-len(x[1]))): w.writerow([len(r),v,m,l,' '.join(sorted(r,key=lambda x:int(re.sub(r'\D','',x) or 0)))])
    print(key,n,'layers',sum(map(len,G.values())),'parts',len(G),'kinds')
