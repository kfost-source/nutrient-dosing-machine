"""Makes the files a board maker needs from each finished layout, a layout PDF, a picture and a STEP shape. Run with KiCad's own Python: python3 make_fabrication.py [board ...]"""
import subprocess,sys,os,glob,zipfile,csv,shutil,re,collections,tempfile
import pcbnew as K
REV={'OS-1_safety_board':'B','PLC-1_controller':'B'}       # OS-1 B: input for the reset button. PLC-1 B: one memory chip taken out that answered at the address of the clock
H=os.path.dirname(os.path.abspath(__file__)); run=lambda *a:subprocess.run(['kicad-cli',*a],check=True,capture_output=True)
FR='FR-4, 1.6 mm thick, copper 35 um outside'; FX='polyimide film circuit, two copper layers of 18 to 35 um with at least 0.1 mm of film between them, cover film on both sides, adhesive tape on the bottom under the 30 mm wide strip, FR-4 stiffener 0.8 mm on the bottom under the 46 x 34 mm head. J3 is not fitted'
NOTE={'PLC-1_controller':FR+', 18 to 35 um inside. Tracks down to 0.15 mm, gaps 0.2 mm, nine 0.2 mm holes under U3','SP-1_input_guard':'FR-4, 1.6 mm thick, copper 70 um (2 oz) on both layers. This is needed for the 25 A','LT_level_strip':FX,'LT-W_level_strip_short':FX,'LD-1_light_board':FR+', white solder mask','LR-1_refill_light':FR+', white solder mask. Seven per machine: order them as a panel. TP1 and TP2 are wire holes, not parts'}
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
        for (v,l,m),r in sorted(G.items(),key=lambda x:(x[1][0][0],-len(x[1]),x[0])): w.writerow([len(r),v,m,l,' '.join(sorted(r,key=lambda x:int(re.sub(r'\D','',x) or 0)))])
    q=b.GetBoardEdgesBoundingBox(); open(f'{d}/{key}_order_notes.txt','w').write(f'{key}, revision {REV.get(key,"A")}. Prototype, not tested. Have a qualified person review it before ordering.\n{n} copper layers, outline about {q.GetWidth()/1e6:.0f} x {q.GetHeight()/1e6:.0f} mm, all parts on the top side.\nMaterial: '+NOTE.get(key,FR+(', 18 to 35 um inside' if n==4 else ''))+'.\nFinish: lead-free tin or gold, fit for soldering. Smallest track and gap: see the job file in the zip.\n')
    print(key,n,'layers',sum(map(len,G.values())),'parts',len(G),'kinds')
