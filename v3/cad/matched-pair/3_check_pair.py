"""Compares NDM-V3_machine.FCStd and NDM-V3_machine.blend part by part, from the two saved files alone. No result of steps 1 and 2 is used.
  FreeCAD's Python:  3_check_pair.py freecad      reads the FreeCAD file and makes a finer mesh of its own from every shape
  Blender's bpy:     3_check_pair.py blender      reads the Blender file and compares
  FreeCAD's Python:  3_check_pair.py report       measures the doubtful points against the exact shapes, writes match_report.csv and match_summary.txt"""
import sys
MODE = sys.argv[1]
if MODE != 'blender':
    import FreeCAD as App, Part
if MODE == 'freecad':
    import FreeCADGui as Gui
    Gui.showMainWindow()
import csv, json, os, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if MODE == 'fine':
    sys.path.insert(0, HERE)
    import pairlib
LIMIT = .1   # mm, largest gap allowed between a FreeCAD surface and its Blender mesh
WORK = os.path.join(os.environ.get('WORK', os.path.join(HERE, 'build')), 'check')
OUT = os.environ.get('OUT', HERE)


def freecad():
    os.makedirs(WORK, exist_ok=True); d = App.openDocument(os.path.join(OUT, 'NDM-V3_machine.FCStd')); R, S = [], {}
    root = d.getObjectsByLabel('NDM Version 3')[0]
    for g in root.Group:
        for o in g.Group:
            r = dict(name=o.Label, group=g.Label, m=list(o.Placement.toMatrix().A), visible=o.ViewObject.Visibility)
            if o.TypeId == 'App::Link':
                q = o.LinkedObject; r.update(shape=q.Name, kind='part', basis=o.Basis, system=o.System, finish=o.Finish, mass=o.Mass_kg)
                if q.Name not in S:
                    s = q.Shape; a = q.ViewObject.ShapeAppearance; a = list(a) if len(a) == len(s.Faces) else [a[0]] * len(s.Faces); area = {}
                    for f, c in zip(s.Faces, a):
                        k = '%.3f,%.3f,%.3f,%.2f' % (*c.DiffuseColor[:3], c.Transparency); area[k] = area.get(k, 0) + f.Area
                    S[q.Name] = dict(valid=s.isValid(), solids=len(s.Solids), faces=len(s.Faces), color=area, d=s.BoundBox.DiagonalLength); s.exportBrep('%s/%s.brep' % (WORK, q.Name))
            else: r.update(kind='picture', w=float(o.XSize), h=float(o.YSize))
            R.append(r)
    json.dump(dict(parts=R, shapes=S), open(WORK + '/freecad.json', 'w')); n = os.cpu_count()
    ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), 'fine', str(i), str(n)]) for i in range(n)]; assert not any(p.wait() for p in ps)
    print(len(R), 'objects', len(S), 'shapes read from the FreeCAD file', flush=True); os._exit(0)


def fine(n, k):
    S = json.load(open(WORK + '/freecad.json'))['shapes']
    for q in sorted(S, key=lambda q: -S[q]['faces'])[n::k]:
        def read(): s = Part.Shape(); s.read('%s/%s.brep' % (WORK, q)); return s
        L = S[q]['d']; p, f = pairlib.mesh(read, .012 if L < 40 else .025 if L < 150 else .05, .2); np.savez('%s/%s.npz' % (WORK, q), p=p, f=f)


def exact(p, A, B, C):
    "distance from one point to the nearest of many triangles, in full precision"
    ab, ac, ap = B - A, C - A, p - A; n = np.cross(ab, ac); nn = np.maximum((n * n).sum(1), 1e-30)
    def seg(a, d): t = np.clip(((p - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-30), 0, 1); return np.linalg.norm(p - a - d * t[:, None], axis=1)
    w = (np.cross(ab, ap) * n).sum(1) / nn; v = (np.cross(ap, ac) * n).sum(1) / nn; edge = np.minimum(np.minimum(seg(A, ab), seg(A, ac)), seg(B, C - B))
    return np.where((nn > 1e-20) & (v >= 0) & (w >= 0) & (v + w <= 1), np.minimum(edge, np.abs((ap * n).sum(1)) / np.sqrt(nn)), edge).min()


def blender():
    import bpy
    from mathutils.bvhtree import BVHTree
    srgb = lambda x: 12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'NDM-V3_machine.blend')); bpy.context.view_layer.update()
    A = json.load(open(WORK + '/freecad.json')); top = bpy.data.collections['NDM Version 3']; B = {o.name: (o, c.name) for c in top.children for o in c.objects}
    F = {r['name']: r for r in A['parts']}; bad = []; rng = np.random.default_rng(1)
    onlyF, onlyB = sorted(set(F) - set(B)), sorted(set(B) - set(F)); M = {}; pair = {}; doubts = {}; gaps = {}
    def geo(me):
        p = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', p); f = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', f); return p.reshape(-1, 3).astype('f8') * 1000, f.reshape(-1, 3)
    def cross(p, f): a, b, c = (p[f[:, i]] for i in range(3)); return np.cross(b - a, c - a), a, b, c
    def shape(q, me):
        "gap between the two shapes both ways, volume difference and color areas. Points of the finer mesh lie on the exact shape, but its triangles do not, so doubtful points of the Blender mesh go to the report step"
        p, f = geo(me); z = np.load('%s/%s.npz' % (WORK, q)); P, G = z['p'], z['f']
        n, a, b, c = cross(p, f); N, a2, b2, c2 = cross(P, G); ar, AR = np.linalg.norm(n, axis=1) / 2, np.linalg.norm(N, axis=1) / 2
        gap = []; doubt = []
        for pts, tri, V in ((P, f, p), (np.concatenate([p, (a + b + c) / 3]), G, P)):
            t = BVHTree.FromPolygons(V.tolist(), tri.tolist())
            if len(pts) > 6000: pts = pts[rng.choice(len(pts), 6000, replace=False)]
            d = np.array([t.find_nearest(x)[3] for x in pts.tolist()]); T = [V[tri[:, i]] for i in range(3)]; g = 0
            if gap: far = np.nonzero(d > .04)[0]; doubt = pts[far].tolist(); d[far] = 0; gap.append(d.max()); break
            for i in np.argsort(-d):   # Blender's search is only roughly right on long thin triangles, so the largest gaps are measured again
                if d[i] <= max(g, .01): break
                g = max(g, exact(pts[i], *T))
            gap.append(max(g, .001))
        mi = np.empty(len(me.polygons), 'i4'); me.polygons.foreach_get('material_index', mi); col = {}
        for i, m in enumerate(me.materials):
            I = m.node_tree.nodes['Principled BSDF'].inputs; k = (*[srgb(x) for x in I['Base Color'].default_value[:3]], 1 - I['Alpha'].default_value); col[k] = col.get(k, 0) + ar[mi == i].sum()
        off = 0; left = dict(col)   # every color of the FreeCAD shape must be here on the same area
        for k, s in A['shapes'][q]['color'].items():
            k = [float(x) for x in k.split(',')]; h = min(left, key=lambda c: sum(abs(x - y) for x, y in zip(c, k)), default=None)
            if h is None or max(abs(x - y) for x, y in zip(h, k)) > .011: off = 1; break
            off = max(off, abs(left.pop(h) - s) / s if s > 1 else 0)
        if left: off = 1
        vol = [np.einsum('ij,ij->i', x, np.cross(y, w)).sum() / 6 for x, y, w in ((a, b, c), (a2, b2, c2))]
        doubts[q] = doubt; gaps[q] = [float(x) for x in gap]
        return dict(gap=max(gap), area=ar.sum() / AR.sum() - 1, vol=vol[0] / vol[1] - 1, color=off, box=(P.min(0), P.max(0)), pts=p, full=P)
    rows = []; lo, hi = [np.full(3, 1e9), np.full(3, 1e9)], [np.full(3, -1e9), np.full(3, -1e9)]
    for n, r in F.items():
        if n not in B: continue
        o, g = B[n]; m = np.array(r['m']).reshape(4, 4); w = np.array(o.matrix_world); e = []
        if g != r['group']: e.append('group')
        if o.modifiers: e.append('modifier')
        if r['kind'] == 'picture':
            v = np.array([o.matrix_world @ x.co for x in o.data.vertices]) * 1000; c = np.array([(x * r['w'] / 2, y * r['h'] / 2, 0, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) @ m.T
            gap = max(min(np.linalg.norm(x - y) for y in v) for x in c[:, :3]); rows.append([n, g, 'picture', '%.5f' % gap, '', '', '', '', 'yes' if gap < .01 and not e else 'NO']); continue
        key = r['shape'], o.data.name
        if pair.setdefault(key[0], key[1]) != key[1]: e.append('other mesh')
        if key not in M: M[key] = shape(r['shape'], o.data)
        s = M[key]; c = np.array([[(s['box'][i][0]), s['box'][j][1], s['box'][k][2], 1] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
        w2 = w.copy(); w2[:3, 3] *= 1000; place = np.abs((c @ m.T - c @ w2.T)[:, :3]).max()
        for i, (pts, mm) in enumerate(((s['full'], m), (s['pts'], w2))): q = pts @ mm[:3, :3].T + mm[:3, 3]; lo[i] = np.minimum(lo[i], q.min(0)); hi[i] = np.maximum(hi[i], q.max(0))
        if place > .001: e.append('place')
        if s['color'] > .02: e.append('color')
        if not A['shapes'][r['shape']]['valid']: e.append('invalid in FreeCAD')
        if any(o.get(a) != r[b] for a, b in (('basis', 'basis'), ('system', 'system'), ('finish', 'finish'))) or abs(o['mass_kg'] - r['mass']) > 1e-9: e.append('data')
        rows.append([n, g, r['shape'], '%.5f' % place, '%.4f' % s['gap'], '%.3f' % (100 * s['area']), '%.3f' % (100 * s['vol']), '%.3f' % (100 * s['color']), 'yes' if not e else 'NO: ' + ', '.join(e)])
    json.dump(dict(rows=rows, doubts=doubts, gaps=gaps, onlyF=onlyF, onlyB=onlyB, n=[len(F), len(B)], groups=[len({r['group'] for r in F.values()}), len(top.children)], meshes=len({k[1] for k in M}), size=[(hi[i] - lo[i]).tolist() for i in (0, 1)]), open(WORK + '/compare.json', 'w'))
    print(len(rows), 'objects compared', flush=True)


def points(n, k):
    "largest true distance from the doubtful points to the exact shape"
    D = json.load(open(WORK + '/compare.json'))['doubts']; o = {}
    for q in sorted((q for q in D if D[q]), key=lambda q: -len(D[q]))[n::k]:
        s = Part.Shape(); s.read('%s/%s.brep' % (WORK, q)); s = Part.makeCompound(s.Faces); g = 0
        for x in D[q]: g = max(g, s.distToShape(Part.Vertex(*x))[0])
        o[q] = g
    json.dump(o, open('%s/points%d.json' % (WORK, n), 'w'))


def report():
    n = os.cpu_count(); ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), 'points', str(i), str(n)]) for i in range(n)]; assert not any(p.wait() for p in ps)
    C = json.load(open(WORK + '/compare.json')); A = json.load(open(WORK + '/freecad.json')); true = {}; [true.update(json.load(open('%s/points%d.json' % (WORK, i)))) for i in range(n)]
    rows, worse, onlyF, onlyB = C['rows'], set(), C['onlyF'], C['onlyB']
    for r in rows:
        if r[2] == 'picture': continue
        g = max(C['gaps'][r[2]] + [true.get(r[2], 0)]); r[4] = '%.4f' % g
        if g > LIMIT: r[-1] = 'NO: shape' if r[-1] == 'yes' else r[-1] + ', shape'; worse.add(r[2])
    with open(os.path.join(OUT, 'match_report.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['part', 'group', 'shape', 'place differs by mm', 'surface differs by mm at most', 'area differs by %', 'volume differs by %', 'colored area differs by %', 'match']); w.writerows(rows)
    f = os.path.join(os.path.dirname(WORK), 'finer.json'); L = json.load(open(f)) if os.path.exists(f) else {}
    for q in worse: L[q] = L.get(q, 0) + 1
    json.dump(L, open(f, 'w'))   # for step 1, with the word again
    P = [r for r in rows if r[2] != 'picture']; no = [r for r in rows if r[-1] != 'yes']; g = sorted(float(r[4]) for r in P)
    T = ['Match check of NDM-V3_machine.FCStd and NDM-V3_machine.blend', '',
         'Objects in FreeCAD / Blender: %d / %d' % tuple(C['n']), 'Only in FreeCAD: %d, only in Blender: %d' % (len(onlyF), len(onlyB)), 'Groups in FreeCAD / Blender: %d / %d' % tuple(C['groups']),
         'Different shapes in FreeCAD / Blender: %d / %d, valid in FreeCAD: %d' % (len(A['shapes']), C['meshes'], sum(s['valid'] for s in A['shapes'].values())), 'Objects that match in name, group, place, shape, color and data: %d of %d' % (len(rows) - len(no), C['n'][0]),
         'Largest difference in place: %.5f mm' % max(float(r[3]) for r in rows), 'Largest gap between a FreeCAD surface and its Blender mesh: %.3f mm (half of the parts under %.3f mm)' % (g[-1], g[len(g) // 2]),
         'Size in FreeCAD: %.2f x %.2f x %.2f mm' % tuple(C['size'][0]), 'Size in Blender: %.2f x %.2f x %.2f mm' % tuple(C['size'][1]), '', 'RESULT: ' + ('MATCH' if not no and not onlyF and not onlyB else 'NO MATCH, %d objects differ' % (len(no) + len(onlyF) + len(onlyB)))]
    open(os.path.join(OUT, 'match_summary.txt'), 'w').write('\n'.join(T) + '\n'); print('\n'.join(T)); print(no[:25]); sys.exit(bool(no or onlyF or onlyB))


{'freecad': freecad, 'blender': blender, 'report': report, 'fine': lambda: fine(int(sys.argv[2]), int(sys.argv[3])), 'points': lambda: points(int(sys.argv[2]), int(sys.argv[3]))}[MODE]()
