"""Layout 3 frame strength: the layout 2 beam model (cad/v3_frame_check.py) with this layout's weights, wheel positions and softer casters. Linear beams; welds and bolts are not checked here."""
import os,json,sys
H=os.path.dirname(os.path.abspath(__file__)); F=os.environ.get('FRAME',os.path.join(H,'..','v3_frame_check.py'))
s=open(F).read(); assert '42.5),(Y[1],yi[1],517.5)' in s; s=s.replace('42.5),(Y[1],yi[1],517.5)','22.5),(Y[1],yi[1],537.5)').split("if __name__=='__main__'")[0]; G={}; exec(compile(s,F,'exec'),G)
run,parts,rect,tubeS=G['run'],G['parts'],G['rect'],G['tubeS']; P=H+'/layout3_parts.json'; K=float(sys.argv[1]) if len(sys.argv)>1 else 250e3; out={}
for t,full in(('full',1),('empty',0)): out[t]=run(parts(P,full),rect(25,40,2),True,'LAYOUT 3 '+t,ktread=K,post=tubeS(25,2.5),rear=True,shelf=tubeS(25,2.5),cross=rect(25,40,3))
json.dump(dict(tread_stiffness_N_per_m=K,results=out),open(H+'/frame3_results.json','w'),indent=1,default=float)
