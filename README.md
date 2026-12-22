# Nutrient Dosing Machine (PR-02)

![Front view](drawings/ga/ga_front.png)

A cart that fits through a door and acts as the central brain of a hydroponic garden. It mixes three nutrient concentrates (A, B and C),
adjusts pH and strength, and feeds up to eight crop zones, each with its own recipe. It is sized for about 40 m² of vegetables, herbs and
fruit for a family of four.

> **Status: a design, not a product. No PR-02 has been built.** Every result here is calculated or simulated. The controller program has
> only been checked for syntax, never compiled for or run on the real controller. Nothing is certified.
> The [engineering report](docs/01_engineering_report.md) starts with the targets it misses.

## At a glance

| | |
|---|---|
| Size | 999.5 × 609 × 1000.5 mm (39.4 × 24.0 × 39.4 in) |
| Mass | 105.5 kg empty, 153.8 kg full (calculated; the target was 60 kg empty) |
| Outlets | 8 crop zones, 6 in use, plus a drain |
| Batch | 19 L of concentrated feed in about 22 minutes |
| Power | 24 V DC, about 32 W on an average day |
| Controller | Arduino Opta with three expansion modules, plus a separate 10.1 inch touchscreen |
| Safety | hard-wired emergency stop, watchdog relay and high-level switch |
| Fault handling | 22 of 22 simulated cases pass |

![Touchscreen](docs/img/screen_overview.png)

## What is in this repository

| Folder | Contents |
|---|---|
| [`docs/`](docs/) | engineering report, guides for assembly, use, calibration and maintenance, the Growing Pod concept, and the engineering data workbook |
| [`drawings/`](drawings/) | [36-sheet drawing set](drawings/PR-02_drawings.pdf): flow diagram, wiring, panel layout, custom parts |
| [`controls/`](controls/) | controller logic, simulator, touchscreen and Arduino Opta program |
| [`cad/`](cad/) | parameters, build scripts, part data and check results. The 3D model files are [not included yet](cad/MODEL_FILES.md) |
| [`electrical/`](electrical/), [`calc/`](calc/) | wiring data, sizing calculations and their results |
| [`blender/`](blender/) | scene scripts and label textures |

## Try it

The simulator needs only a C++ compiler:

```sh
cd controls/sim
g++ -std=c++11 -O2 -I../core sim.cpp -o sim && ./sim
```

The touchscreen, connected to the simulator, also needs Python 3:

```sh
cd controls/hmi
python3 server.py --sim
```

Then open http://localhost:8080.

The CAD, drawing and Blender scripts use fixed paths under `/root/pr02`.

## Growing Pod

A second, untested idea: each machine's owner could list surplus produce for neighbors in an open-source app. It is only a
[concept study](docs/03_growing_pod_concept.md), kept fully separate from the machine's controls.

## Licence

Open source and permissive: CERN-OHL-P-2.0 for the design, MIT for software and CC BY 4.0 for documents and pictures.
See [LICENSING.md](LICENSING.md).
