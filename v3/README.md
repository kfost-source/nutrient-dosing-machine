# Nutrient Dosing Machine Version 3

![Version 3 from the screen end, with the newest parts in orange](pictures/NDM-V3_layout2_easier_to_run.png)

> **Status: a design in progress, not a product. Nothing here has been built.** Every result is calculated or simulated. The controller
> program has never run on a real board. Nothing is certified. Do not build from these files yet.

Version 3 combines two earlier designs. The cart, the 3D model and the portable program come from the original machine
([PR-02, Version 1](../PR-02.md)). The weighing, the self-mixed acid step and the blending on the way out come from Version 2, a design
study that is not published here.

## What is still open

- 19 parts have no part number yet, and no supplier has quoted. [`v3_bom.csv`](v3_bom.csv) marks each price as public or estimated.
- There are no build drawings yet.
- The 3D model is layout 2, with simple shapes for the bought parts. [`3D_MODEL_CHANGES.md`](3D_MODEL_CHANGES.md) lists what it does not
  show yet. A more realistic model is under way.
- Six requirements are not met, 44 need a physical test and 29 still have to be designed: see [`v3_requirements.csv`](v3_requirements.csv).
- Two of the 117 simulated part faults do not end safely: a wand leak that needs two faults at once, and one delivery under way when the
  house water suddenly changes.

## Files

| File or folder | Contents |
|---|---|
| [`v3_requirements.csv`](v3_requirements.csv) | 144 requirements with the status of each |
| [`v3_parts.csv`](v3_parts.csv) | the choice made for each part of the machine, and what is open |
| [`v3_bom.csv`](v3_bom.csv) | every part with candidate, price and how sure the price is |
| [`v3_stock_packs.csv`](v3_stock_packs.csv) | grams of each salt in a stock pack |
| [`cad/`](cad/) | layout 2 for FreeCAD and as STEP, the script that builds and checks it, frame strength check, Blender script |
| [`diagrams/`](diagrams/) | [plumbing, power, controller wiring and crop kit](diagrams/NDM-V3_plumbing_and_wiring.pdf), with lists and a rule check |
| [`controls/`](controls/) | controller program, simulated machine, 85 test cases and touchscreen |
| [`hazard/`](hazard/) | part-by-part hazard study |
| [`zone-kit/`](zone-kit/) | the kit that stands at each crop: sizes, cost, program, 13 test cases, 3D model |
| [`calcs/`](calcs/) | calculations for cost, pressure and flow, pH, frame joints and casters, with their results |
| [`pictures/`](pictures/) | computer renders of layout 2 |

Every shape in the 3D files was drawn for this project. No supplier CAD is included, so bought parts are simple stand-ins. Use the
supplier's own drawings for those.

`calcs/v3_checks.py` is the first paper estimate. Its cost and mass are out of date: use `v3_bom.csv` and `cad/layout_results.json`.

## Cost

About $6,540 each at 1,000 units and about $16,100 for a single prototype. These are estimates. The first assumes a 28% volume discount
on the parts that have a public price. Without it the figure is about $7,920. The kits at the crops are extra, about $2,380 for six at volume.

## Run the simulations

They need only a C++ compiler. From this folder:

```sh
cd controls/sim
g++ -std=c++11 -O2 -I../core sim.cpp -o sim -pthread && ./sim
```

```sh
cd zone-kit
g++ -std=c++11 -O2 -I. -I../controls/core -I../controls/sim zone_kit_sim.cpp -o kits -pthread && ./kits
```

The hazard run takes a few minutes: see [`hazard/README.md`](hazard/README.md). `python3 diagrams/check.py` runs the wiring and plumbing rules.

The touchscreen on the simulated machine also needs Python 3:

```sh
cd controls/hmi
python3 server.py --sim
```

Then open http://localhost:8080.

`cad/v3_layout.py` needs FreeCAD 26.3, and the picture scripts need Blender's `bpy` 5.3. The pH calculations need `phreeqpython`.
