"""Makes NDM-V3_machine_step.zip, the file for Onshape, from NDM-V3_machine.FCStd: the same groups, part names, places and colors.
  4_make_step.py          writes the STEP file and packs it
  4_make_step.py check    reads the STEP file back and compares every part with what step 3 read from the FreeCAD file
Run it with FreeCAD's own Python on a computer with a screen, or under xvfb-run. A STEP file made here holds no transparency and no pictures."""
import FreeCADGui as Gui
Gui.showMainWindow()
import collections, json, os, sys, zipfile
import FreeCAD as App, ImportGui

HERE = os.path.dirname(os.path.abspath(__file__))
WORK, OUT = os.environ.get('WORK', os.path.join(HERE, 'build')), os.environ.get('OUT', HERE)
STEP = os.path.join(WORK, 'NDM-V3_machine.step')


def names(d):
    "programs show the name of the shape, not of the place where it is used: a shape used once gets the part's full name, a shared one the name with its shape number"
    use = collections.defaultdict(list)
    for o in d.Objects:
        if o.TypeId == 'App::Link': use[o.LinkedObject.Name].append(o.Label)
    for k, v in use.items():
        if len(v) == 1: link = [o for o in d.Objects if o.Label == v[0]][0]; link.Label = '~' + v[0]; d.getObject(k).Label = v[0]
        else: d.getObject(k).Label = '%s (%s)' % (v[0].split(' ', 1)[1], k)


def make():
    p = App.ParamGet('User parameter:BaseApp/Preferences/Mod/Import'); p.SetBool('ExportLegacy', False); p.SetBool('ExportKeepPlacement', False)
    d = App.openDocument(os.path.join(OUT, 'NDM-V3_machine.FCStd')); names(d); ImportGui.export(d.getObjectsByLabel('NDM Version 3'), STEP)
    f = os.path.join(OUT, 'NDM-V3_machine_step.zip')
    with zipfile.ZipFile(f, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z: z.write(STEP, os.path.basename(STEP))
    print('STEP %.0f MB, packed %.1f MB' % (os.path.getsize(STEP) / 1e6, os.path.getsize(f) / 1e6), flush=True)


def leaves(o, m):
    m = m * o.Placement.toMatrix()
    if o.TypeId == 'App::Part': return [x for c in o.Group if c.TypeId in ('App::Part', 'Part::Feature') for x in leaves(c, m)]
    return [(o, m)]


def check():
    want = json.load(open(os.path.join(WORK, 'check', 'freecad.json'))); src = App.openDocument(os.path.join(OUT, 'NDM-V3_machine.FCStd'), True)
    back = os.path.join(WORK, 'step_read_back.FCStd')
    if os.path.exists(back) and os.path.getmtime(back) > os.path.getmtime(STEP): d = App.openDocument(back)
    else: ImportGui.open(STEP); d = App.ActiveDocument; d.saveAs(back)
    root = [o for o in d.Objects if o.TypeId == 'App::Part' and not o.InList][0]; got = {g.Label: [c for c in g.Group if c.TypeId in ('App::Part', 'Part::Feature')] for g in root.Group if g.TypeId == 'App::Part'}
    parts = collections.defaultdict(list); bad = []; worst = [0, 0]; n = 0
    for p in want['parts']:
        if p['kind'] == 'part': parts[p['group']].append(p)
    if set(parts) != set(got): bad.append(('groups', set(parts) ^ set(got)))
    for g in parts:
        if len(parts[g]) != len(got[g]): bad.append((g, len(parts[g]), len(got[g]))); continue
        for p, o in zip(parts[g], got[g]):
            n += 1; s = want['shapes'][p['shape']]; L = leaves(o, App.Matrix()); a = collections.Counter(); e = []; b = App.BoundBox()
            for x, m in L:
                F = x.Shape.Faces; k = x.ViewObject.ShapeAppearance; b.add(x.Shape.BoundBox)
                for i, f in enumerate(F): a[tuple(k[i if len(k) == len(F) else 0].DiffuseColor[:3])] += f.Area
            far = lambda t, b: max(abs(getattr(t, k) - getattr(b, k)) for k in ('XMin', 'YMin', 'ZMin', 'XMax', 'YMax', 'ZMax')); t = src.getObject(p['name'].split()[0]).Shape; d1 = far(t.BoundBox, b)
            if d1 > .01:   # the quick box is loose around curved faces
                b = App.BoundBox(); [b.add(x.Shape.optimalBoundingBox(False, False)) for x, m in L]; d1 = far(t.optimalBoundingBox(False, False), b)
            worst[0] = max(worst[0], d1)
            if d1 > .02: e.append('place or size %.3f' % d1)
            q = sum(len(x.Shape.Solids) for x, m in L), sum(len(x.Shape.Faces) for x, m in L)
            if q != (s['solids'], s['faces']): e.append('solids and faces %s for %s' % (q, (s['solids'], s['faces'])))
            for c, v in s['color'].items():   # up to 3 %: on 5 small parts FreeCAD reads corners of rounded edges, under 1 mm wide, back a little differently
                c = [float(x) for x in c.split(',')[:3]]; v2 = sum(w for k, w in a.items() if max(abs(x - y) for x, y in zip(k, c)) < .006); worst[1] = max(worst[1], abs(v2 / v - 1))
                if abs(v2 / v - 1) > .03: e.append('color %s: %.1f for %.1f, %s' % (c, v2, v, dict(a)))
            if e: bad.append((p['name'], *e))
    print(n, 'parts compared,', len(bad), 'differ, largest difference in place %.4f mm, in colored area %.3f %%' % (worst[0], 100 * worst[1])); print(*bad[:60], sep='\n', flush=True)


{'make': make, 'check': check}[(sys.argv + ['make'])[1]](); os._exit(0)
