# Nutrient Dosing Machine

![Version 3 of the Nutrient Dosing Machine](v3/pictures/layout-3/01-finished-outlet-end.jpg)

A cart that fits through a door and acts as the central brain of a hydroponic garden. It mixes three nutrient concentrates (A, B and C),
adjusts pH and strength, and feeds up to eight crop zones, each with its own recipe. It is sized for about 40 m² of vegetables, herbs and
fruit.

**Current version: 3.11.0**, in [`v3/`](v3/). The original machine (PR-02) is version
1.0.0: [see it as it was](https://github.com/kfost-source/nutrient-dosing-machine/tree/60a69491a74221d244316ca855be12d0e9bd1692). [What changed](CHANGELOG.md).

**Work paused and archived on 28 December 2026.** To pick it up again, start with [HANDOFF.md](HANDOFF.md).

> **Status: a design on paper, not a product. No version has been built or run on hardware.**
>
> - The programs of the controllers and of our own boards have only run in simulation, never on a real chip.
> - Strength figures are hand calculations.
> - No seller has quoted, so every cost is an estimate.
> - The sizes of the motor valves are assumed. Measure the real parts first.
> - None of our own circuit boards has been made or tried. All ten have a layout, and an electronics engineer should review them before anyone
>   orders them.
> - **Don't use the controller programs on a real machine yet.** They were never built with the makers' real tools and never ran on a real
>   controller. The programs of our own boards have only run on a simulated chip. The [building guide](v3/guides/building_guide.md) now covers all
>   11 stages, but whoever builds the first machine needs someone who can read the programs and correct them at the bench.
> - Nobody has built or used a machine with the guides. A welder, a machinist and a qualified electrician should look at the plans before work
>   starts. Nothing is certified.
>
> **Correction to 3.1.0 through 3.10.0:** on the later controller board PLC-1, two chips answered at the same address and would have disturbed each
> other. Version 3.11.0 leaves one of them out. Never use the older PLC-1 plans: the corrected board says "PLC-1 rev D". The first machine doesn't use
> this board.
>
> **Correction to 3.0.0 through 3.9.0:** a pump for EC stock that never stops could make the machine take a healthy crop for a weak one and feed it
> up to 14% too strong, in the simulation. After a power cut or a stop, the outlet check could also stop the next delivery for no reason. Version
> 3.10.0 fixes both, in simulation. Don't use the older controller programs.
>
> **Correction to 3.0.0 through 3.7.0:** joining all the parts for the real controller showed more mistakes. The worst is in 3.5.0 through 3.7.0:
> the program for the probes asked for the wrong value and would have read the water temperature as pH. The EC stock and pH up bottles had no
> level reading, a wet tray also raised a false outlet alarm, and a message alone could reset the safety board OS-1. Version 3.8.0 fixes them, in
> simulation: see [the full list](v3/controls/README.md). Don't use the older programs or the older OS-1 plans.
>
> **Correction to 3.0.0 through 3.6.0:** with the older controller program, a brand-new machine could never make its first batch, and a power cut
> made it forget its probe calibration and the dates of its safety tests. Version 3.7.0 fixes both, in simulation.
>
> **Correction to 3.0.0 through 3.4.0:** the controller program had a mistake. If the stop button was pressed about a minute after a crop valve
> got power, the valve could stay half open, and in the simulation the next delivery sent 29 L to the wrong crop. Version 3.5.0 fixes it.
> Never use the older controller program.
>
> **Correction to 3.1.0 through 3.3.0:** the plans of the two boards for production had mistakes. Two small output chips on the main controller
> would have joined 24 V to 0 V. A 24 V plug also fitted the screen computer's 5 V socket, and a relay plug fitted the stop button's
> socket. Version 3.4.0 fixes them. Don't use the older plans of these boards.
>
> **Correction to 3.1.0 and 3.2.0:** on the crop kit board, the pump plug also fitted a socket that is always live, so the watering pump could
> have run nonstop. Version 3.3.0 fixes this with plugs of different sizes. Don't use the older crop kit board.
>
> **Correction to 3.0.0:** its plan had nothing that told the dosing pump motors when to step, and its level sensors couldn't reach the
> controller. Version 3.1.0 and later fix both.
>
> See [Before you build](v3/README.md#before-you-build) and [Measure before cutting](v3/README.md#measure-before-cutting).

## At a glance

| | Version 3 |
|---|---|
| Size | 997.1 × 609.5 × 1079.5 mm (39.3 × 24.0 × 42.5 in) |
| Mass | 168.8 kg empty, 228.1 kg full (calculated) |
| Stability | tips only past 20.0 degrees, at worst (calculated) |
| Outlets | 8 crop zones, 6 in use, plus a drain |
| Batch | up to 19 L mixed at three times strength, then blended with water on the way out: 57 L in about 35 minutes |
| Power | 24 V DC, about 36 W on a peak day |
| Controller | prototype: Arduino Opta with four output modules, our own pump and scale boards, and a separate 10.1 inch touchscreen |
| Safety | hard-wired emergency stop, watchdog, high-level switch, a limit on house water, and a separate check of pH and strength at the outlet |
| Cost | about $7,780 each at 1,000 units, about $19,220 for one prototype (estimates) |
| Guides | [building guide](v3/guides/building_guide.md) and [user guide](v3/guides/user_guide.md), not tried on a real machine |
| Build drawings | [99 sheets](v3/drawings/NDM-V3_build_drawings.pdf) |
| Circuits | [31 pages of schematics](v3/electronics/NDM-V3_circuits.pdf) and [layouts](v3/electronics/) for all ten boards of our own |
| Fault handling | 118 of 118 simulated test lines and 22 of 22 tests of the prototype's controller programs pass; 50 of 50 tests of our own boards' programs pass on simulated chips; 149 of 150 part faults end safely in simulation |

## What is new in Version 3

- It weighs the water and every dose instead of trusting pump timing alone.
- It measures how much acid your water needs, using its own acid.
- It checks pH and strength again at the outlet, and stops the delivery if they are wrong.
- A water wand fills the stock tanks with measured water, so there are no jugs to lift.
- A light beside each filler shows which one to use, and calibration cups sit on a work top.
- A new machine leads you through its first setup on the screen, in seven steps.
- It keeps a diary of more than two years, which the screen computer copies into a table.
- Updates go in only if they carry the owner's own signature.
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
| ![Stock pump box without its lid, with our own pump board](v3/pictures/layout-3/14-pump-box-open.jpg) | ![Inside the control box, with our own input guard board](v3/pictures/layout-3/15-input-guard.jpg) |
| Stock pump box without its lid, with our own pump board | Inside the control box, with our own input guard board |

![Plumbing of the machine](v3/diagrams/sheet1_plumbing.png)

These are computer renders made in Blender and drawings, not photographs. [More pictures](v3/pictures/layout-3/). Many bought parts follow the
maker's published sizes. Others, the motor valves among them, are stand-ins:
[this list](v3/cad/layout-3/part-sources.csv) says which. The values on the touchscreen are examples.

## What is in this repository

| Folder | Contents |
|---|---|
| [`v3/`](v3/) | **Version 3, the current design:** building and user guides, build drawings, 3D model, parts list, circuits, requirements, diagrams, controller programs, hazard study and calculations |
| [`HANDOFF.md`](HANDOFF.md) | **start here to continue the work:** state of the project, decisions, what is unproven and the next tasks in order |
| [`bench-test/`](bench-test/) | plan, program and results workbook for testing the dosing pumps first. Nothing bought or built yet |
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
