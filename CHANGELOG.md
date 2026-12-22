# Changelog

No version has been built, tested on hardware or certified.

## 3.0.0-beta.2, 22 December 2026

Added
- realistic 3D model of the cart (layout 3), with real threads, rounded edges, fasteners, wiring and labels, in `v3/cad/layout-3/`
- twelve new pictures, in `v3/pictures/layout-3/`
- a list of which parts follow a real product, which follow a standard and which are stand-ins
- the points this model raised for the rest of the design

Changed
- size is now 997 × 609.5 × 1079.5 mm, and calculated mass 140.5 kg empty and 199.8 kg full

Known limits
- the sizes of the eleven motor valves are assumed, because the seller gives none
- a second round of model changes is coming, among them stiffer shelves
- the parts list, requirements and diagrams do not reflect the new model yet

## 3.0.0-beta.1, 22 December 2026

First upload of Version 3, in [`v3/`](v3/). It is a pre-release, because the design is not finished.

Added
- 3D model of the cart (layout 2) for FreeCAD and as STEP
- plumbing and wiring diagrams, 144 requirements with their status, and a parts list with prices
- controller program and touchscreen, with 85 simulated cases
- hazard study with 117 simulated part faults, 115 of which end safely
- a kit for each crop, with 13 simulated cases
- `PR-02.md`, the original machine's front page

Still to come before 3.0.0
- part numbers for the last 19 parts
- build drawings
- the second round of changes to the realistic 3D model, with final pictures

## 1.0.0, 22 December 2026

The original machine, PR-02. Its files stay in the main folders. [This is the repository as it was](https://github.com/kfost-source/nutrient-dosing-machine/tree/60a69491a74221d244316ca855be12d0e9bd1692)
before Version 3 was added.

Version 2 was a design study. It is not published here, and its best parts went into Version 3.
