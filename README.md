# Nutrient Dosing Machine

![Version 3 of the Nutrient Dosing Machine](v3/pictures/layout-3/01-finished-outlet-end.jpg)

A cart that fits through a door and acts as the central brain of a hydroponic garden. It mixes three nutrient concentrates (A, B and C),
adjusts pH and strength, and feeds up to eight crop zones, each with its own recipe. It is sized for about 40 m² of vegetables, herbs and
fruit.

**Current version: 3.0.0**, in [`v3/`](v3/). The original machine (PR-02) is version
1.0.0: [see it as it was](https://github.com/kfost-source/nutrient-dosing-machine/tree/60a69491a74221d244316ca855be12d0e9bd1692). [What changed](CHANGELOG.md).

> **Status: a design on paper, not a product. No version has been built or run on hardware.**
>
> - The controller program has only run in simulation, and strength figures are hand calculations.
> - No seller has quoted, so every cost is an estimate.
> - The sizes of the motor valves and the holes for the driver boards are assumed. Measure the real parts first.
> - The circuits of our own boards are not designed.
> - The wiring needs review by a qualified person. Nothing is certified.
>
> See [Before you build](v3/README.md#before-you-build) and [Measure before cutting](v3/README.md#measure-before-cutting).

## At a glance

| | Version 3 |
|---|---|
| Size | 997.1 × 609.5 × 1079.5 mm (39.3 × 24.0 × 42.5 in) |
| Mass | 161.5 kg empty, 220.9 kg full (calculated) |
| Stability | tips only past 20.0 degrees, at worst (calculated) |
| Outlets | 8 crop zones, 6 in use, plus a drain |
| Batch | up to 19 L mixed at three times strength, then blended with water on the way out: 57 L in about 35 minutes |
| Power | 24 V DC, about 36 W on a peak day |
| Controller | prototype: Arduino Opta with five expansion modules, plus a separate 10.1 inch touchscreen |
| Safety | hard-wired emergency stop, watchdog, high-level switch, and a separate check of pH and strength at the outlet |
| Cost | about $6,690 each at 1,000 units, about $17,330 for one prototype (estimates) |
| Build drawings | [85 sheets](v3/drawings/NDM-V3_build_drawings.pdf) |
| Fault handling | 85 of 85 simulated cases pass; 115 of 117 part faults end safely in simulation |

## What is new in Version 3

- It weighs the water and every dose instead of trusting pump timing alone.
- It measures how much acid your water needs, using its own acid.
- It checks pH and strength again at the outlet, and stops the delivery if they are wrong.
- A water wand fills the stock tanks with measured water, so there are no jugs to lift.
- A light beside each filler shows which one to use, and calibration cups sit on a work top.
- A kit at each crop stores, airs and measures the solution, and waters the plants.

## Pictures

| | |
|---|---|
| ![From the screen end, with the water wand](v3/pictures/layout-3/02-finished-screen-end.jpg) | ![Doors and panels off](v3/pictures/layout-3/03-doors-and-panels-off.jpg) |
| From the screen end, with the water wand | Doors and panels off |
| ![Control box open](v3/pictures/layout-3/07-control-box.jpg) | ![Locked cover over the acid, with the three stock tanks behind it](v3/pictures/layout-3/09-acid-cover.jpg) |
| Control box open | Locked cover over the acid, and the three stock tanks |
| ![Motor valves for the crop zones](v3/pictures/layout-3/06-motor-valve.jpg) | ![Drip tray pulled out](v3/pictures/layout-3/10-drip-tray.jpg) |
| Motor valves for the crop zones (their size is assumed, from a sister model) | Drip tray pulled out |
| ![Rear, with the water inlet](v3/pictures/layout-3/11-rear.jpg) | ![Cutaway of the kit that stands at each crop](v3/zone-kit/pictures/NDM-V3_zone_kit_cutaway.png) |
| Rear, with the water inlet | The kit at each crop, cut open |

![Plumbing of the machine](v3/diagrams/sheet1_plumbing.png)

These are computer renders made in Blender and drawings, not photographs. [More pictures](v3/pictures/layout-3/). Many bought parts follow the
maker's published sizes. Others, the motor valves among them, are stand-ins:
[this list](v3/cad/layout-3/part-sources.csv) says which. The values on the touchscreen are examples.

## What is in this repository

| Folder | Contents |
|---|---|
| [`v3/`](v3/) | **Version 3, the current design:** build drawings, 3D model, parts list, requirements, diagrams, controller program, hazard study and calculations |
| [`PR-02.md`](PR-02.md) | the front page of the original machine, Version 1, with its pictures and turntable video |
| `docs/`, `drawings/`, `controls/`, `cad/`, `electrical/`, `calc/`, `renders/`, `blender/` | the original machine, unchanged |

## Try it

The Version 3 simulator needs only a C++ compiler:

```sh
cd v3/controls/sim
g++ -std=c++11 -O2 -I../core sim.cpp -o sim -pthread && ./sim
```

The touchscreen, connected to the simulated machine, also needs Python 3:

```sh
cd v3/controls/hmi
python3 server.py --sim
```

Then open http://localhost:8080.

## Licence

Open source and permissive: CERN-OHL-P-2.0 for the design, MIT for software and CC BY 4.0 for documents and pictures.
See [LICENSING.md](LICENSING.md).
