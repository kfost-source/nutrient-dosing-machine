"""Step 1 of the matched pair: the colored FreeCAD file, and one mesh for each shape in it for step 2.
Reads ../layout-3/NDM-V3_layout3_full.FCStd (all shapes and places), layout3_parts.json (finish, system, mass) and rlib.py (colors).
Run it with FreeCAD's own Python, see README.md. With the word again: only the meshes that step 3 wants finer. WORK is the folder for the meshes."""
import sys
import FreeCAD as App, Part
if len(sys.argv) == 1:
    import FreeCADGui as Gui
    Gui.showMainWindow()   # first, because it clears names from this script
import ast, json, math, os, re, struct, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pairlib
SRC = os.environ.get('LAYOUT3', os.path.join(HERE, '..', 'layout-3'))
WORK = os.environ.get('WORK', os.path.join(HERE, 'build'))
OUT = os.environ.get('OUT', HERE)
BOARDS = {'SB-1 pump and light board': 'SB-1_pump_board', 'SP-1 input guard': 'SP-1_input_guard',
          'WB-1 scale board': 'WB-1_scale_board', 'LD-1 inside light board': 'LD-1_light_board'}
PICTURE = 2101   # number of the picture on the touchscreen
# Parts of these systems get a group of their own, so a door or the tray can be hidden in one click
OWN_GROUP = {'front door': 'Front door', 'service door': 'Service door', 'tray': 'Drip tray (slides out)', 'rear skin': 'Rear skin',
             'deck': 'Deck', 'acid cover': 'Acid cover', 'outlet panel': 'Outlet panel', 'work top': 'Work top'}
BASIS = {'replica': "maker's published sizes", 'standard': 'ISO, DIN, SPI or ASME size', 'custom': 'our own part', 'stand-in': 'believable shape, no real part picked yet'}


def palette():
    "color, roughness, metallic of every finish, read from rlib.py without needing Blender; and how see-through it is"
    t = open(os.path.join(SRC, 'rlib.py')).read()
    call = next(n.value for n in ast.parse(t).body if isinstance(n, ast.Assign) and n.targets[0].id == 'C')
    clear = {k: float(a) for ks, a in re.findall(r"if k in\(([^)]*)\): I\['Alpha'\]\.default_value=([\d.]+)", t) for k in re.findall(r"'(\w+)'", ks)}
    return {k.arg: dict(zip(('linear', 'rough', 'metal'), ast.literal_eval(k.value)), alpha=clear.get(k.arg, 1.0)) for k in call.keywords}


def srgb(c):
    return tuple(12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055 for x in c)


def material(f):
    m = App.Material(); c = srgb(f['linear'])
    m.DiffuseColor = (*c, 1.0); m.AmbientColor = (*[x * .35 for x in c], 1.0)
    s = .25 + .45 * f['metal']; m.SpecularColor = (s, s, s, 1.0); m.Shininess = max(.05, 1 - f['rough']); m.Transparency = 1 - f['alpha']
    return m


def repair(s):
    "five screw shapes have a sliver of under 0.04 mm2 in the hex socket that makes the kernel call them invalid: take the sliver out"
    if s.isValid(): return s, False
    q = s.defeaturing([f for f in s.Faces if f.Area < .05 and type(f.Surface).__name__ == 'Plane'][:1])
    if not q.isValid():
        raise RuntimeError('shape cannot be repaired')
    return q, True


def fineness(s):
    "largest wanted gap between mesh and shape in mm, and largest angle between neighbors in radians"
    d = s.BoundBox.DiagonalLength
    return (.04, .4) if d < 40 else (.06, .4) if d < 150 else (.10, .4)


def main():
    t = time.time(); os.makedirs(WORK, exist_ok=True)
    pal = palette(); mats = {k: material(v) for k, v in pal.items()}
    rows = [p for p in json.load(open(os.path.join(SRC, 'layout3_parts.json'))) if p['group'] != 'Fluids']
    # numbers stay with a part from one design version to the next: a removed part leaves a gap, new parts come after the picture
    ids = json.load(open(os.path.join(SRC, 'part_numbers.json'))); assert len(ids) == len(rows) == len(set(ids)) and PICTURE not in ids
    src = App.openDocument(os.path.join(SRC, 'NDM-V3_layout3_full.FCStd'))
    links = sorted((o for o in src.Objects if o.TypeId == 'App::Link'), key=lambda o: int(o.Name[1:]))
    assert len(links) == len(rows), (len(links), len(rows))
    sys.path.insert(0, SRC); import boards
    doc = App.newDocument('NDM_V3_machine'); doc.License = ''; doc.LicenseURL = ''
    doc.Comment = 'Matched pair with NDM-V3_machine.blend: same part numbers, names, groups, places, shapes and colors. A design on paper, nothing built or certified.'
    root = doc.addObject('App::Part', 'Machine'); root.Label = 'NDM Version 3'
    hold = doc.addObject('App::Part', 'Shapes'); hold.Label = 'Shapes used by the parts (hidden)'
    groups, shapes, table, jobs, repaired = {}, {}, [], [], []
    for i, l, r in zip(ids, links, rows):
        assert l.Label.startswith('%s [%s]' % (r['name'], r['basis'])), (l.Label, r['name'])
        g = OWN_GROUP.get(r['system'], r['group'])
        if g not in groups:
            groups[g] = doc.addObject('App::Part', 'G_' + re.sub(r'\W+', '_', g)); groups[g].Label = g; root.addObject(groups[g])
        key = l.LinkedObject.Name[2:] + '_' + r['finish']
        if key not in shapes:
            s, fixed = repair(l.LinkedObject.Shape); fins = [r['finish']]
            if fixed: repaired.append(key)
            if r['name'] in BOARDS:
                b, fins, _, bad, _ = boards.load(BOARDS[r['name']])
                same = [abs(x.Area - y.Area) < 1e-3 * max(1, x.Area) for x, y in zip(b.Faces, s.Faces)]
                assert len(b.Faces) == len(s.Faces) and all(same), (r['name'], same.count(False))
            o = doc.addObject('Part::Feature', 'S%03d' % len(shapes)); o.Label = 'Shape %03d, %s' % (len(shapes), r['name']); o.Shape = s; hold.addObject(o)
            o.ViewObject.ShapeAppearance = tuple(mats[f] for f in fins)
            o.ViewObject.LineColor = tuple(x * .45 for x in srgb(pal[r['finish']]['linear'])); o.ViewObject.LineWidth = 1.0
            o.ViewObject.Deviation = .2
            if r['group'] == 'Labels' or r['basis'] == 'standard': o.ViewObject.DisplayMode = 'Shaded'   # black edges would hide small lettering and threads
            shapes[key] = o.Name, o; s.exportBrep('%s/%s.brep' % (WORK, o.Name))
            jobs.append(dict(s=o.Name, fins=fins, d=fineness(s), n=len(s.Faces)))
        pid = 'P%04d' % i; name = '%s %s' % (pid, r['name'])
        o = doc.addObject('App::Link', pid); o.LinkedObject = shapes[key][1]; o.LinkTransform = False; o.Placement = l.Placement; o.Label = name; groups[g].addObject(o)
        for k, v, tip in (('System', r['system'], 'What it belongs to'), ('Basis', r['basis'], BASIS[r['basis']]), ('Finish', r['finish'], 'Color and surface')):
            o.addProperty('App::PropertyString', k, 'NDM', tip); setattr(o, k, v)
        o.addProperty('App::PropertyFloat', 'Mass_kg', 'NDM', 'Calculated or estimated'); o.Mass_kg = r['mass_kg']
        m = o.Placement.toMatrix()
        table.append(dict(id=pid, name=name, group=g, shape=shapes[key][0], m=list(m.A), system=r['system'], basis=r['basis'], finish=r['finish'], mass_kg=r['mass_kg']))
    # the picture on the touchscreen
    w, h, x, y, z = 216.96, 135.6, -6.56, 280.0, 868.0
    im = doc.addObject('Image::ImagePlane', 'P%04d' % PICTURE); im.Label = 'P%04d Touchscreen picture' % PICTURE
    im.ImageFile = os.path.join(SRC, 'screen.png'); im.XSize = w; im.YSize = h
    im.Placement = App.Placement(App.Vector(x, y, z), App.Rotation(App.Vector(0, -1, 0), App.Vector(0, 0, 1), App.Vector(-1, 0, 0), 'ZXY')); groups['Control box'].addObject(im)
    doc.recompute()
    hold.ViewObject.Visibility = False
    for _, o in shapes.values(): o.ViewObject.Visibility = False
    for v in (root, *groups.values()): v.ViewObject.Visibility = True
    f = os.path.join(OUT, 'NDM-V3_machine.FCStd'); doc.saveAs(f)
    json.dump(dict(palette=pal, parts=table, shapes=jobs, screen=dict(id=im.Name, name=im.Label, group='Control box', w=w, h=h, at=[x, y, z]), repaired=repaired),
              open(WORK + '/pair.json', 'w'))
    print(len(table), 'parts,', len(shapes), 'shapes,', len(groups), 'groups, repaired', repaired, '%.1f MB' % (os.path.getsize(f) / 1e6), '%.0f s' % (time.time() - t), flush=True)


def mesh(n, k):
    """every k-th shape from n: a triangle mesh, points in mm in the shape's own coordinates, one color number for each triangle.
    Step 3 lists the shapes that need a finer mesh in finer.json; only those are done again"""
    J = json.load(open(WORK + '/pair.json'))['shapes']; J.sort(key=lambda j: -j['n']); L = WORK + '/finer.json'; L = json.load(open(L)) if os.path.exists(L) else {}
    for j in J[n::k]:
        out, v = '%s/%s.npz' % (WORK, j['s']), L.get(j['s'], 0)
        if os.path.exists(out) and int(np.load(out)['level']) == v: continue
        parts, C, log = [], [], []; use = sorted(set(j['fins']))
        for i, c in enumerate(use):
            def read():
                s = Part.Shape(); s.read('%s/%s.brep' % (WORK, j['s']))
                return s if len(use) == 1 else Part.makeCompound([f for f, e in zip(s.Faces, j['fins']) if e == c])
            q = pairlib.mesh(read, j['d'][0] / 2 ** v, j['d'][1], log); parts.append(q); C.append(np.full(len(q[1]), i, 'i4'))
        p, f = pairlib.join(parts); np.savez(out, p=p, f=f, c=np.concatenate(C), fins=np.array(use), level=v)
        if max(e[0] for e in log) > .8 or any(e[1] != 'one' for e in log): print(j['s'], 'level', v, 'area off by %, method, settings:', max(log), flush=True)


if len(sys.argv) > 2 and sys.argv[1] == 'mesh':
    mesh(int(sys.argv[2]), int(sys.argv[3]))
else:
    if 'again' not in sys.argv:
        main(); [os.remove(os.path.join(WORK, f)) for f in os.listdir(WORK) if f.endswith('.npz') or f == 'finer.json']
    n = os.cpu_count(); ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), 'mesh', str(i), str(n)]) for i in range(n)]
    assert not any(p.wait() for p in ps); print('meshed', flush=True)
    os._exit(0)
