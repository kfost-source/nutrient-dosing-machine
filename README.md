# Nutrient Dosing Machine

![Version 3 of the Nutrient Dosing Machine, with its newest parts in orange](v3/pictures/NDM-V3_layout2_easier_to_run.png)

A cart that fits through a door and acts as the central brain of a hydroponic garden. It mixes three nutrient concentrates (A, B and C),
adjusts pH and strength, and feeds up to eight crop zones, each with its own recipe. It is sized for about 40 m² of vegetables, herbs and
fruit.

**Current version: 3.0.0-beta.1**, in [`v3/`](v3/). The original machine (PR-02) is version
1.0.0: [see it as it was](https://github.com/kfost-source/nutrient-dosing-machine/tree/60a69491a74221d244316ca855be12d0e9bd1692). [What changed](CHANGELOG.md).

> **Status: a design in progress, not a product. No version has been built.** Every result here is calculated or simulated. The controller
> program has never run on a real board. Nothing is certified.
> Version 3 still lacks 19 part numbers and its build drawings: see [what is still open](v3/README.md#what-is-still-open).

## At a glance

| | Version 3 |
|---|---|
| Size | 979.5 × 604 × 1060.5 mm (38.6 × 23.8 × 41.8 in); the next model will be slightly larger |
| Mass | about 128 kg empty, 188 kg full (calculated) |
| Outlets | 8 crop zones, 6 in use, plus a drain |
| Batch | up to 19 L mixed at three times strength, then blended with water on the way out: 57 L in about 35 minutes |
| Power | 24 V DC, about 36 W on a peak day |
| Controller | prototype: Arduino Opta with five expansion modules, plus a separate 10.1 inch touchscreen |
| Safety | hard-wired emergency stop, watchdog, high-level switch, and a separate check of pH and strength at the outlet |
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
| ![Inside the machine, doors off, with parts new in Version 3 in orange](v3/pictures/NDM-V3_layout2_inside.png) | ![Cutaway of the kit that stands at each crop](v3/zone-kit/pictures/NDM-V3_zone_kit_cutaway.png) |
| Inside, doors off. Orange parts are new in Version 3 | The kit at each crop, cut open |

![Plumbing of the machine](v3/diagrams/sheet1_plumbing.png)

These are computer renders and drawings, not photographs. They show the current layout, in which bought parts are simple shapes. A more
realistic model is under way, and its pictures will replace these. The values on the touchscreen are examples.

## What is in this repository

| Folder | Contents |
|---|---|
| [`v3/`](v3/) | **Version 3, the current design:** requirements, parts list, 3D model, diagrams, controller program, hazard study and calculations |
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
