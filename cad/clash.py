"""Pairwise interference on the exported meshes (0.05 mm deviation) with exact mesh booleans. python3 clash.py"""
import json,struct,numpy as np,manifold3d as m3,trimesh,time,sys,os
R=os.path.dirname(os.path.abspath(__file__)); t0=time.time()
P=[p for p in json.load(open(R+'/parts.json'))['parts'] if p['mate'] not in('label','weld','wire','fluid')]
def load(p):
    b=open(R+'/mesh/%04d.bin'%p['i'],'rb').read(); nv,nf=struct.unpack('<II',b[:8]); v=np.frombuffer(b,'<f4',nv*3,8).reshape(-1,3); f=np.frombuffer(b,'<u4',nf*3,8+nv*12).reshape(-1,3)
    t=trimesh.Trimesh(v,f,process=True,merge_tex=True); 
    def mk(t): return m3.Manifold(m3.Mesh(np.asarray(t.vertices,'f4'),np.asarray(t.faces,'u4')))
    q=mk(t)
    if q.status()!=m3.Error.NoError or q.volume()<=0:
        t.merge_vertices(digits_vertex=3); t.update_faces(t.nondegenerate_faces()); trimesh.repair.fix_normals(t); trimesh.repair.fill_holes(t); q=mk(t)
    ok=q.status()==m3.Error.NoError and q.volume()>0
    if not ok:                       # fall back to convex hull and flag it
        q=mk(t.convex_hull)
    return q,ok
M=[load(p) for p in P]; bad=[p['name'] for p,(q,ok) in zip(P,M) if not ok]
B=np.array([p['bb'] for p in P]); OKP={frozenset(x) for x in [('tube','tubefit'),('hose','tubefit'),('tube','pump'),('hose','pump'),('cable','pump'),('cable','valve'),('cable','tubefit'),('valve','tubefit'),('tankfit','tank'),('tubefit','pump'),('hose','tankfit'),('tube','tankfit'),('tubefit','tubefit'),('tankfit','tankfit'),('tank','tubefit'),('tubefit','tankfit'),('loom','cable'),('loom','jb'),('cable','jb'),('loom','tubefit'),('cable','tankfit')]}
hits=[];n=0
for i in range(len(P)):
    o=np.where((B[i+1:,:3]<B[i,3:]).all(1)&(B[i+1:,3:]>B[i,:3]).all(1))[0]+i+1
    for j in o:
        a,b=P[i],P[j]
        if a['tag'] and a['tag']==b['tag'] and a['tag'] not in('PF','TB'): continue
        n+=1; v=(M[i][0]^M[j][0]).volume()
        if v>3: hits.append((round(v,1),a['name'],b['name'],a['mate'],b['mate'],'designed fit' if frozenset((a['mate'],b['mate'])) in OKP or 'fastener' in(a['mate'],b['mate']) else 'vendor DIN snap' if 'DIN rail' in a['name'] and b['tag']=='TB' else 'CLASH'))
hits.sort(key=lambda h:-h[0]); json.dump(dict(parts=len(P),pairs_tested=n,hull_fallback=bad,hits=hits),open(R+'/clash.json','w'),indent=0)
C=[h for h in hits if h[5]=='CLASH']; print('parts',len(P),'pairs',n,'fits',len(hits)-len(C),'CLASH',len(C),'hull',len(bad),bad[:12],'%.0fs'%(time.time()-t0))
for h in C[:int(sys.argv[1]) if len(sys.argv)>1 else 90]: print(*h[:3],sep=' | ')
