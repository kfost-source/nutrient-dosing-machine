# The matching FreeCAD and Blender files

Version 3 of the Nutrient Dosing Machine as one FreeCAD file and one Blender file with the same content. It is a design on paper: nothing
has been built.

![The same view in FreeCAD and in Blender](side_by_side.jpg)

| File | What it is |
|---|---|
| `NDM-V3_machine.FCStd` | the machine for FreeCAD 26.3, with exact surfaces |
| `NDM-V3_machine.blend` | the same machine for Blender 5.3, with materials, lights and six cameras |
| `NDM-V3_machine_step.zip` | the same machine as a STEP file for Onshape and other CAD programs: all 2,101 parts, 39 groups and colors. It has no picture on the touch screen |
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

## The model in Onshape

The same machine is in Onshape as a [public document](https://cad.onshape.com/documents/565ec85134cf242235818f8d/w/669a0ecbc554dbd287f2c6ec/e/680f4db224644bc14c1c04b0),
imported from the STEP file on 23 December 2026. Compared with the FreeCAD file through Onshape's own numbers:

- All 2,101 parts are there, made of 4,069 solid pieces, in the same 39 groups. Every piece sits within 0.0001 mm of its place.
- The overall size is the same: 997.05 x 609.50 x 1,079.50 mm.
- Colors match, and doors and tubes are see-through. The exception is 10 small components on two circuit boards inside the machine, which are partly light blue.
- **33 of the 862 shapes, used 111 times, are not clean copies.** Onshape marks 22 of them as faulty, mostly elbows, screws and three top
  frame tubes. In 13, volume or surface differs by more than 0.5 %, at most 7 %. They look right. Don't make parts from these in Onshape.
- The labels on two bottles show stripes, because the label and the bottle share one surface.
- A part used once has its full name, such as `P0000 Base rail front`. A part used often has its name and shape number, such as `Screw M6x45 (S287)`.
- Changes in the FreeCAD file don't reach Onshape by themselves. Import the new STEP file again. The first import took more than 40 minutes.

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
