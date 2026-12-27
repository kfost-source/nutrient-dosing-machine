"Folder of finished shapes for ../../drawings/make_steps.py: shapes_index.py <folder>. One .brep per different shape and index.json with every place."
import sys,os,json,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
O=sys.argv[1]; sys.argv=sys.argv[:1]; os.makedirs(O,exist_ok=True)
import v3_model as M; M.finish(); I=[]; import shutil,json,os
for q in M.P:
    if q['grp']=='Fluids': continue
    p=q['pm'] if hasattr(q['pm'],'Base') else M.App.Placement(q['pm'])
    I.append(dict(name=q['name'],k=q['k'],pl=[*p.Base,*p.Rotation.Q]))
    f='%s/%s.brep'%(O,q['k'])
    if not os.path.exists(f): shutil.copy('%s/fin_%s.brep'%(M.CACHE,q['k']),f)
json.dump(I,open(O+'/index.json','w')); print(len(I),'places')
