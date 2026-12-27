"""Step 2 of the matched pair: the Blender file, from the meshes and the table that step 1 wrote. Needs Blender's bpy 5.3 and numpy."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get('LAYOUT3', os.path.join(HERE, '..', 'layout-3'))
WORK = os.environ.get('WORK', os.path.join(HERE, 'build'))
OUT = os.environ.get('OUT', HERE)
sys.path.insert(0, SRC)
import bpy, rlib
import numpy as np
from mathutils import Matrix, Vector
NOTE = """Nutrient Dosing Machine Version 3: the Blender half of the matched pair. The FreeCAD half is NDM-V3_machine.FCStd.

- Every part has the same number, name, group, place, shape and color in both files. P0004 here is P0004 there.
- Both files come from the same scripts. To change the machine, change the FreeCAD side and run the scripts again.
- 1 Blender unit = 1 m, lengths are shown in mm. X = length, Y = width (0 = front door), Z = up.
- Doors, skins, deck and drip tray have their own collections, so you can hide them.
- System, basis, finish and mass are under Object Properties > Custom Properties.
- Shapes here are fine meshes of the exact FreeCAD shapes. Take dimensions for making parts from FreeCAD.
- The liquids in the tanks are in neither file. The floor, lights and cameras are only in this one.
A design on paper: nothing has been built, tested on hardware or certified.
"""


def main():
    J = json.load(open(WORK + '/pair.json')); rlib.scene(1600, 1200, 48); sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.length_unit = 'MILLIMETERS'; sc.unit_settings.scale_length = 1.0
    studio = bpy.data.collections.new('Studio (lights, floor, cameras)'); fl = bpy.context.object; fl.name = 'Floor'
    top = bpy.data.collections.new('NDM Version 3'); sc.collection.children.link(top); sc.collection.children.link(studio)
    me = {}
    for j in J['shapes']:
        z = np.load('%s/%s.npz' % (WORK, j['s'])); p, f, c = z['p'], z['f'], z['c']; m = bpy.data.meshes.new(j['s'])
        m.vertices.add(len(p)); m.vertices.foreach_set('co', (np.round(p / 1000 * 2 ** 18) / 2 ** 18).astype('f4').ravel())   # steps of 0.004 mm: a much smaller file
        m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.ravel()); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype='i4'))
        m.polygons.foreach_set('material_index', c); m.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); m.update(calc_edges=True); m.set_sharp_from_angle(angle=math.radians(28))
        for k in z['fins']: m.materials.append(rlib.mat(str(k)))
        me[j['s']] = m
    col = {}
    def group(g):
        if g not in col: col[g] = bpy.data.collections.new(g); top.children.link(col[g])
        return col[g]
    for q in J['parts']:
        o = bpy.data.objects.new(q['name'], me[q['shape']]); m = [q['m'][i:i + 4] for i in range(0, 16, 4)]
        for r in m[:3]: r[3] /= 1000
        o.matrix_world = Matrix(m); group(q['group']).objects.link(o)
        for k in ('id', 'system', 'basis', 'finish', 'mass_kg'): o[k] = q[k]
    s = J['screen']; w, h = s['w'] / 2000, s['h'] / 2000; x, y, z = [v / 1000 for v in s['at']]; m = bpy.data.meshes.new('Touchscreen picture')
    m.from_pydata([(x, y + w, z - h), (x, y - w, z - h), (x, y - w, z + h), (x, y + w, z + h)], [], [(0, 1, 2, 3)]); uv = m.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    a = bpy.data.materials.new('screen picture'); a.use_nodes = True; nt = a.node_tree; b = nt.nodes['Principled BSDF']; tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = bpy.data.images.load(os.path.join(SRC, 'screen.png')); tx.image.pack(); tx.image.filepath = tx.image.filepath_raw = '//screen.png'; nt.links.new(tx.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = .12; m.materials.append(a)
    o = bpy.data.objects.new(s['name'], m); o['id'] = s['id']; group(s['group']).objects.link(o)
    for c in list(fl.users_collection): c.objects.unlink(fl)
    studio.objects.link(fl)
    for q in (((-.8, -2.3, 2.7), (.5, .3, .5), 1.7, 62), ((2.9, -1, 1.9), (.5, .3, .5), 1.4, 34), ((.6, 2.5, 2.7), (.5, .3, .7), 1.5, 34), ((-2.4, .1, 1.7), (.2, .3, .6), 1.3, 22)):
        l = rlib.area(*q); l.name = 'Studio light'; sc.collection.objects.unlink(l); studio.objects.link(l)
    for n, at, to, lens in (('front', (2.05, -2.45, 1.62), (.485, .27, .515), 60), ('screen', (-1.75, -1.95, 1.60), (.47, .26, .53), 60), ('rear', (-1.2, 2.75, 1.7), (.47, .29, .52), 60),
                            ('valves', (1.42, -.42, .80), (.86, .25, .42), 62), ('pumps', (.62, -.62, .92), (.46, .08, .66), 58), ('tray', (1.55, -1.95, 1.15), (.52, -.02, .33), 58)):
        l = rlib.camera(at, to, lens); l.name = 'Camera ' + n; sc.collection.objects.unlink(l); studio.objects.link(l)
    sc.camera = bpy.data.objects['Camera front']; bpy.data.texts.new('READ ME FIRST').write(NOTE)
    f = os.path.join(OUT, 'NDM-V3_machine.blend'); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False)
    print(len(J['parts']), 'parts', len(me), 'meshes', sum(len(m.polygons) for m in me.values()), 'triangles', '%.1f MB' % (os.path.getsize(f) / 1e6))


main()
