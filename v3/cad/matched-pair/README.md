# The matching FreeCAD and Blender files

Version 3 of the Nutrient Dosing Machine as one FreeCAD file and one Blender file with the same content. It is a design on paper: nothing
has been built.

![The machine, rendered from the same source](../../pictures/layout-3/02-finished-screen-end.jpg)

| File | What it is |
|---|---|
| `NDM-V3_machine.FCStd` | the machine for FreeCAD 26.3, with exact surfaces |
| `NDM-V3_machine.blend` | the same machine for Blender 5.3, with materials, lights and six cameras |
| `NDM-V3_machine_step.zip` | the same machine as a STEP file for Onshape and other CAD programs: all 2,205 parts, 40 groups and colors. Doors and tubes are see-through. It has no picture on the touch screen |
| `match_summary.txt` | the result of the comparison |
| `match_report.csv` | the comparison of every part, one line each |
| `1_make_freecad.py`, `2_make_blender.py`, `3_check_pair.py`, `4_make_step.py`, `pairlib.py` | the scripts that made and compared the files |

## What "match" means here

- Both files hold the same 2,206 objects: 2,205 parts and the picture on the touch screen. They have the same names and the same 40 groups.
- A part keeps its number from one version to the next. A removed part leaves a gap; new parts start at P2103 (26 December) and P2219 (27 December). The list is `../layout-3/part_numbers.json`, and what changed on
  27 December 2026 is in `../layout-3/changed_part_numbers_27-december.csv`.
- Every part sits in the same place, has the same colors, and carries the same data: system, source of its size, finish and mass.
- **Curved surfaces are not identical, and can't be.** FreeCAD stores exact curves, and Blender stores flat triangles. The largest gap found is
  0.1 mm. On half of the parts it is about 0.03 mm or less. For making parts, use the FreeCAD file or the drawings.
- The gap is measured at up to 6,000 points per shape in each direction, not everywhere.
- FreeCAD works in millimetres and Blender in metres. Blender shows millimetres.

The liquids in the tanks are in neither file.

## The model in Onshape

**Onshape still shows the model of 26 December.** This STEP file is newer: see [what changed](../layout-3/changes-27-december.md).

The version of 26 December is in Onshape as a [public document](https://cad.onshape.com/documents/6400a986b7bf7aa4e30c066f/w/1ce533d4e5fc6d3a2c908213/e/273a1897f3fa25fa31ae5b4a),
imported from the STEP file on 26 December 2026. `onshape.jpg` shows it. Compared with the FreeCAD file through Onshape's own numbers:

- All 2,164 parts are there, made of 4,095 solid pieces, in the same 40 groups. Every piece sits within 0.0001 mm of its place.
- The overall size is the same: 997.05 x 609.50 x 1,079.50 mm. Onshape's own bounding box may say 997.44 mm, because it draws a loose box
  around the bent mains cord. The cord itself is the same size in both.
- Colors match, and doors and tubes are see-through. The exception is 10 small components on two circuit boards inside the machine, which
  have some faces in a wrong color.
- **32 of the 888 shapes, used 100 times, are not clean copies.** Onshape marks 19 of them as faulty, mostly elbows and screws, and the wand
  hose. In 16, volume or surface differs by more than 0.5 %, at most 12 % (the lead of the power supply). Three are in both lists.
  They look right. Don't make parts from these in Onshape.
- The labels on two bottles show stripes on the screen in Onshape.
- The picture on the touch screen is missing, because STEP files can't hold pictures.
- A part used once has its full name, such as `P0000 Base rail front`. A part used often has its name and shape number, such as `Screw M6x45 (S281)`.
- Changes in the FreeCAD file don't reach Onshape by themselves. Import the new STEP file again. This import took less than an hour.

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
