# Next version of the 3D model, waiting to replace the current one
**A design on paper. Nothing has been built, bought or measured.** Made 24 December 2026.

This folder holds the changed machine as FreeCAD and Blender files. The current model in [`../layout-3/`](../layout-3/) and
[`../matched-pair/`](../matched-pair/) stays in use until the FreeCAD, Blender and Onshape models can all change together. The parts list,
drawings, wiring diagrams and weights of the machine still describe the current model.

| Folder or file | What it is |
|---|---|
| `matched-pair/` | FreeCAD file, Blender file and STEP files of the new version, and the comparison of the two |
| `layout-3/` | the scripts, the full model and the list of parts they were made from |
| [`changes.md`](changes.md) | every change, and what has to follow in the lists, drawings and diagrams |
| `changed_part_numbers.csv` | which numbers left, came, or changed shape or place |

A part keeps its number: P0004 is the same part in the old and in the new version. A removed part leaves a gap. New parts have numbers from P2102.

## Checked
| | Current model | This version |
|---|---|---|
| Collisions | 0 in 3,032 pairs of neighbors | 0 in 3,027 |
| Length x width x height, mm | 997.1 x 609.5 x 1,079.5 | the same |
| Weight empty / full, kg | 162.5 / 221.9 | 164.9 / 224.3 |
| Tips over at, worst direction, empty / full | 22.5 / 20.5 degrees | 22.3 / 20.4 degrees |

Strength, tipping and heat were repeated on this version: [results](../../calcs/strength-and-heat/next-revision-check.md). Not repeated yet: the check of the drawings.
