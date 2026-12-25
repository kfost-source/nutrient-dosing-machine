"""Triangle meshes of FreeCAD shapes, checked against the exact area. Used by steps 1 and 3."""
import Part, MeshPart
import numpy as np
from FreeCAD import Vector


def area(p, f):
    return np.linalg.norm(np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]), axis=1).sum() / 2


def one(s, d, a):
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=d, AngularDeflection=a, Relative=False); p, f = m.Topology
    return np.array([(v.x, v.y, v.z) for v in p], 'f8').reshape(-1, 3), np.array(f, 'i4').reshape(-1, 3)


def join(parts):
    P, F, n = [], [], 0
    for p, f in parts:
        P.append(p); F.append(f + n); n += len(p)
    return np.concatenate(P), np.concatenate(F)


def slices(s, d, a, n=7):
    "for a face the mesher leaves out: cut the shape into slices, mesh each one without the cut planes, and put them together"
    b = s.BoundBox; L = max(b.XLength, b.YLength, b.ZLength); ax = [b.XLength, b.YLength, b.ZLength].index(L); lo = (b.XMin, b.YMin, b.ZMin); o = []
    cuts = [lo[ax] - 1] + [lo[ax] + L * (i + .37) / n for i in range(n)] + [lo[ax] + L + 1]; big = b.DiagonalLength + 2
    for x0, x1 in zip(cuts, cuts[1:]):
        size = [2 * big] * 3; size[ax] = x1 - x0; at = [(b.Center.x, b.Center.y, b.Center.z)[i] - big for i in range(3)]; at[ax] = x0
        c = s.common(Part.makeBox(*size, Vector(*at))); keep = []
        for f in c.Faces:
            q = f.BoundBox; u, v = (q.XMin, q.YMin, q.ZMin)[ax], (q.XMax, q.YMax, q.ZMax)[ax]
            if not (type(f.Surface).__name__ == 'Plane' and v - u < 1e-6 and min(abs(u - x) for x in cuts) < 1e-6): keep.append(f)
        if keep: o.append(one(Part.makeCompound(keep), d, a))
    return join(o)


def mesh(read, d, a, log=None):
    "read() gives a fresh copy of the shape. The first mesh whose area is within 0.8 % of the exact area wins, else the best one"
    exact = sum(f.Area for f in read().Faces); best = None
    for how, dd, aa in ((one, d, a), (one, d / 2, a), (one, d / 2, .5), (one, .02, .5), (one, .01, .35), (one, .01, .5), (one, .01, .18), (slices, d, a), (slices, d / 2, .5)):
        try: p, f = how(read(), dd, aa)
        except Exception: continue
        e = abs(area(p, f) / exact - 1)
        if best is None or e < best[0]: best = e, p, f, how.__name__, dd, aa
        if e < .008: break
    if log is not None: log.append((round(100 * best[0], 2), best[3], best[4], best[5]))
    return best[1], best[2]
