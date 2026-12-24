# The matching FreeCAD and Blender files

Version 3 of the Nutrient Dosing Machine as one FreeCAD file and one Blender file with the same content. It is a design on paper: nothing
has been built.

![The same view in FreeCAD and in Blender](side_by_side.jpg)

| File | What it is |
|---|---|
| `NDM-V3_machine.FCStd` | the machine for FreeCAD 26.3, with exact surfaces |
| `NDM-V3_machine.blend` | the same machine for Blender 5.3, with materials, lights and six cameras |
| `NDM-V3_machine_step.zip` | the same machine as a STEP file for Onshape and other CAD programs: all 2,101 parts, 39 groups and colors. It has no see-through materials and no picture on the touch screen |
| `match_summary.txt` | the result of the comparison |
| `match_report.csv` | the comparison of every part, one line each |
| `1_make_freecad.py`, `2_make_blender.py`, `3_check_pair.py`, `4_make_step.py`, `pairlib.py` | the scripts that made and compared the files |

## What "match" means here

- Both files hold the same 2,102 objects: 2,101 parts and the picture on the touch screen. They have the same names and the same 39 groups.
- Every part sits in the same place, has the same colors, and carries the same data: system, source of its size, finish and mass.
- **Curved surfaces are not identical, and can't be.** FreeCAD stores exact curves, and Blender stores flat triangles. The largest gap found is
  0.1 mm. On half of the parts it is about 0.03 mm or less. For making parts, use the FreeCAD file or the drawings.
- The gap is measured at up to 6,000 points per shape in each direction, not everywhere.
- FreeCAD works in millimetres and Blender in metres. Blender shows millimetres.

The liquids in the tanks are in neither file. Two 12 V converters and the isolating hub, about 0.2 kg together, are missing from the
design's 3D model and so from both files.

## Make them again after a design change

The source is the full model in [`../layout-3/`](../layout-3/). Rebuild that first, then run these in this folder. `FC` is the Python inside
FreeCAD, and `BL` is a Python with Blender's `bpy` 5.3.

```
FC 1_make_freecad.py
BL 2_make_blender.py
FC 3_check_pair.py freecad
BL 3_check_pair.py blender
FC 3_check_pair.py report
```

For the STEP file, run these last. They need a screen, or `xvfb-run` in front. The check takes about ten minutes.

```
FC 4_make_step.py
FC 4_make_step.py check
```

If the report ends with NO MATCH because of a shape, run `FC 1_make_freecad.py again`, then steps 2, 4 and 5 of the first list again. The first pass normally
needs this about five times, because only the shapes with too large a gap get a finer mesh.

Never edit one of the two files by hand. The next rebuild would overwrite the change, and until then the files would no longer match.
