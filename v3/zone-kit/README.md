# Crop-zone kit, Version 3
One kit stands at each crop. The machine sends finished solution; the kit stores it, measures it, airs it and waters the plants. It cannot add nutrients.
- zone_kit_sizing.py, zone_kit_sizing_results.txt, zone_kit_sizing.json: tanks, air, pumps, power, cable, overflow
- zone_kit_cost.json: cost lines. Only the drum and probes have a seen list price; the rest are estimates
- zone_kit.h: the kit's controller. zone_kit_sim.cpp, zone_kit_results.csv: 13 simulated cases, 13 pass
- cad/: FreeCAD script, model and STEP (52 parts, no clashes, simple shapes except the control box with its real board NB-K), Blender script. pictures/: cutaway with the box lid lifted, and the open control box
Tanks: one 55 gal drum for lettuce and pepper, two joined for tomato and strawberry, one 30 gal drum for herbs and cucumber.
Not solved: lettuce and cucumber pH in typical or hard water, food-grade certificates, pump and air pump life, joint between paired drums, a real board, tests.
