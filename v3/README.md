# Nutrient Dosing Machine Version 3

![Version 3 from the screen end](pictures/layout-3/02-finished-screen-end.jpg)

> **Status: a design on paper, not a product. Nothing has been built or run on hardware.** The controller program has only run in
> simulation. Strength figures are hand calculations. No seller has quoted. Nothing is certified.
> Read [Before you build](#before-you-build) and [Measure before cutting](#measure-before-cutting) first.

Version 3 combines two earlier designs. The cart, the 3D model and the portable program come from the original machine
([PR-02, Version 1](../PR-02.md)). The weighing, the self-mixed acid step and the blending on the way out come from Version 2, a design
study that is not published here.

## At a glance

- **Size:** 997.1 x 609.5 x 1,079.5 mm.
- **Weight:** 168.8 kg empty, 228.1 kg full, calculated from the 3D model.
- **Stability:** tips only past 20.0 degrees at worst. The empty machine takes about 326 N sideways at the top; the goal is 250 N.
- **Cost:** about $7,780 each at 1,000 units and $19,220 for one prototype. These are estimates: see [Cost](#cost).
- **Drawings:** 99 build drawings, for a first prototype.
- **Circuits:** schematics for the ten circuit boards of our own, each with a finished layout.

## Before you build

- **Don't use the controller programs on a real machine yet.** The programs for the prototype's two bought controllers have only run on a PC.
  They were never built with the makers' real tools and never ran on a real controller.
- **The programs of our own boards have only run on a simulated chip,** never on a real one. The files to load are in
  [`controls/boards/chip/`](controls/boards/chip/). The level sensor and scale programs were compared with summaries of the maker's data sheets, not
  the full documents. The settings of the voltage converter inside the chips haven't been compared yet: they come from a sister chip.
- **Whoever builds the first machine needs someone who can read the programs and correct them at the bench.** Expect small corrections.
- **Nobody has built or used a machine with the guides.** The [building guide](guides/building_guide.md) now covers all 11 stages, because every
  program of the prototype is written.
- **Never use the PLC-1 plans of versions 3.1.0 to 3.10.0.** On this later controller board, two chips answered at the same address and would have
  disturbed each other. Revision B leaves one of them out. The prototype uses bought controllers instead.
- **A qualified person must review PLC-1 before anyone orders it.** Its program has only run on a simulated chip. The board must say "PLC-1 rev D".
- **The signature lock in PLC-1's processor is untried and can't be undone.** Lose its key, and no new program can ever go into that board. The
  USB number in its program is one for tests, so a machine that is sold needs its own.
- **Don't use any controller program from before 27 December 2026 (3.0.0 to 3.11.0).** After an emergency stop, a leak or just after switching on, the
  machine could not have been started again. This is fixed in simulation. The monthly safety test now also tests the two watchdogs.
- **Don't use the controller programs of versions 3.0.0 to 3.9.0.** A stuck EC pump could make the machine take a healthy crop for a weak one and
  feed it up to 14% too strong. After a power cut or a stop, the outlet check could also stop the next delivery for no reason. Both are fixed in
  simulation.
- **Loading a signed update onto a real controller was never tried.** The bought controller itself takes any program through its USB socket.
- **Don't use the controller or board programs of versions 3.0.0 to 3.7.0.** Joining all the parts showed more mistakes. The program for the
  probes, added in 3.5.0, asked for the wrong value and would have read the water temperature as pH. The EC stock and pH up bottles had no level
  reading. A wet tray also raised a false outlet alarm. All are fixed in simulation, and [`controls/README.md`](controls/README.md) has the full list.
- **Don't use the OS-1 plans of versions 3.1.0 to 3.7.0.** A message alone could reset this safety board, so a program running wild could have
  done it too. It is for production only. Now only the reset button can, by a wire of its own.
- **A welder, a machinist and a qualified electrician should look at the plans before work starts.** Fuse and wire sizes are first choices from
  calculated loads.
- **Don't use the controller program of versions 3.0.0 to 3.6.0.** A brand-new machine could never make its first batch, and a power cut made it
  forget its probe calibration and the dates of its safety tests. Both are fixed in simulation.
- **Never use the controller program of versions 3.0.0 to 3.4.0.** If the stop button was pressed about a minute after a crop valve got power,
  the valve could stay half open. In the simulation, the next delivery then sent 29 L to the wrong crop. This version corrects it.
- **None of our own circuit boards has been made or tried.** All ten designs have a layout. **Do not order any yet:** a review on 24 December 2026 found faults in seven of them. The corrected boards are now in [`electronics/`](electronics/), but no engineer has checked them. An electronics engineer should review them
  before anyone orders them.
- **Versions 3.1.0 to 3.3.0 had more mistakes on these two boards.** PLC-1 and OS-1 are for production only. On PLC-1, two small output chips
  would have joined 24 V to 0 V. The 24 V plug of OS-1 also fitted the screen computer's 5 V socket, and a relay plug fitted the stop
  button's socket. This version corrects all three.
- **Don't use the crop kit board of version 3.1.0 or 3.2.0.** Its pump plug also fitted a socket that is always live, so the watering pump
  could have run without a stop. Since 3.3.0 the plugs differ in size.
- **House voltage is on the machine:** the power supply PS-01, its entry box and cord sit under the control box, behind a drip cover. This is drawn, not
  built or tested, and no test laboratory has seen it. The design threads chose this supply. Going back to a plain adapter is one switch in the model script.
- **Cable sizes and paths in the 3D model are estimates.** So are the volume marks on the stock tanks: check them with measured water.
- **Some sizes are assumed,** above all the motor valves. Measure the real parts first.
- **The house supply must give at least 5 L/min.** At 4 L/min, ten of the simulated cases fail.
- **Strength is calculated by hand,** with simple beams and joints. Lifting one end of the full machine by a handle stays just under our own
  safety margin (2.7 against 3), so empty it first.
- **The mixing recipe needs jar tests,** and the acid step needs a test with real water.
- Of 144 requirements, 66 are met on paper, 53 need a physical test, 17 still have to be designed, 6 are not met and 2 were waived: see
  [`v3_requirements.csv`](v3_requirements.csv).
- One of the 150 simulated part faults does not end safely: a wand leak that needs two faults at once and spills about 3 L on the floor.

## Files

| File or folder | Contents |
|---|---|
| [`guides/`](guides/) | the [building guide](guides/building_guide.md) in 11 stages and the [user guide](guides/user_guide.md) with all 48 messages, also as PDF ([building](guides/building_guide.pdf), [use](guides/user_guide.pdf)) |
| [`drawings/`](drawings/) | [99 build drawings in one PDF](drawings/NDM-V3_build_drawings.pdf), each sheet as SVG, each part as STEP, and the scripts that make and check them |
| [`cad/layout-3/`](cad/layout-3/) | **the current 3D model:** the full model for FreeCAD, a lighter one as STEP, the scripts, and the check results |
| [`cad/matched-pair/`](cad/matched-pair/) | the same model as one FreeCAD file and one Blender file with the same parts, colors and names, and the comparison of the two |
| [`v3_bom.csv`](v3_bom.csv) | every part with candidate, price and how sure the price is |
| [`v3_parts.csv`](v3_parts.csv) | the choice made for each part of the machine, and what is open |
| [`v3_requirements.csv`](v3_requirements.csv) | 144 requirements with the status of each |
| [`v3_stock_packs.csv`](v3_stock_packs.csv) | grams of each salt in a stock pack |
| [`electronics/`](electronics/) | [schematics of our own ten boards in one PDF](electronics/NDM-V3_circuits.pdf), 31 pages, with the KiCad 9 projects, the reasons for each board, checks, parts and cost. Each board also has a PDF of its layers, a picture, a 3D shape and the files a board maker asks for |
| [`diagrams/`](diagrams/) | [plumbing, power, controller wiring and crop kit](diagrams/NDM-V3_plumbing_and_wiring.pdf), with lists and a rule check |
| [`controls/`](controls/) | controller program, [the programs of the prototype's two bought controllers](controls/firmware/) with their wiring list, [the same program for our own controller PLC-1](controls/firmware/plc1/), [the programs of our own boards](controls/boards/) with [files ready to load](controls/boards/chip/), [signed updates](controls/update/), simulated machine, 118 test lines, 65 board tests, 22 tests of the controllers' programs, 50 tests on simulated chips, [the free tools used](controls/TOOLS.md), and touchscreen |
| [`hazard/`](hazard/) | part-by-part hazard study |
| [`zone-kit/`](zone-kit/) | the kit that stands at each crop: sizes, cost, program, 13 test cases, 3D model |
| [`calcs/`](calcs/) | calculations for cost, pressure and flow, pH, shelves, joints, handles and casters, with their results |
| [`pictures/layout-3/`](pictures/layout-3/) | 17 computer renders of the current model |
| [`tools/`](tools/) | `check_numbers.py` compares sizes, weights, part counts and cost between all of these files |
| [`3D_MODEL_CHANGES.md`](3D_MODEL_CHANGES.md) | the working list behind the 3D model |
| [`cad/`](cad/) | `v3_frame_check.py`, the frame strength check that later calculations build on, with two small data files of the earlier layout 2 that they read or cite, and the [published part sizes](cad/published-part-sizes.csv) |
| [`approvals/`](approvals/us-approvals.md) | what it would take to sell the machine in the United States, open gaps and questions for a test lab |

The shapes in the 3D files were drawn for this project, except the small parts on our circuit boards, which come from
KiCad's free libraries: see [LICENSING.md](../LICENSING.md). No supplier CAD, drawing or logo is included. Many bought parts follow the maker's
published sizes, and the rest are stand-ins: [`part-sources.csv`](cad/layout-3/part-sources.csv) says which.

`calcs/v3_checks.py` is the first paper estimate. Its cost and mass are out of date: use `v3_bom.csv` and `cad/layout-3/layout3_results.json`.

## Cost

About $7,780 each at 1,000 units and $19,220 for one prototype. No seller has quoted. The first figure assumes a 28% volume discount on the
parts that have a public price; without it the figure is about $9,440. The kits at the crops are extra, about $2,490 for six at volume.

## Measure before cutting

These sizes are assumed or come from a sister part. Buy the part and measure it before any metal or plastic is cut for it.

1. Motor ball valves (ZV-1 to ZV-9, RV-01, WV-01): 92 mm high, motor box 69 x 61 mm, taken from a sister model's manual. At most 104 mm from the pipe center to the top fits under the upper row. Sheets 134, 202 and 208.
2. Tray slides, Accuride CH3832E 22 in: 550 mm long by the maker's table, which leaves 0.7 mm to the rear skin. Also the bolt holes. Sheets 101 to 104, 140 and 145.
3. Scale Zemic L6D: 130 x 30 x 22 mm and its bolt holes. Sheets 113, 120 and 123.
4. Acid scale, Laumas ALLUE: outline and bolt holes. Sheets 124 and 186.
5. Main switch QS-1: it sits 20 mm deep in the door in a cup. Measure its depth; only 2.9 mm is left to 1,000. Sheets 187 and 190.
6. Fuse block F-1, Blue Sea 5032: 186.6 x 84.2 x 38.4 mm by a seller. Four M4 screws, 63.5 x 160.8 mm apart by another seller. Check the holes, and which + stud feeds which six fuses, before the back panel is drilled. Sheet 156.
7. Casters: plate holes 80 x 60 mm, 150 mm high, wheel offset 38 mm. Sheet 114.
8. Outlet fittings, John Guest PP1216W: hole 26.9 mm. Sheet 133.
9. Elbows on the dosing manifold for lines A, B and C: only 14 mm is free under the pump box. Sheet 201.
10. Low-flow pumps DP-F and DP-U: bolt holes and motor length. Sheet 161.
11. pH and conductivity probes: must slide through 23.4 and 18 mm holes. Sheets 203 and 204.
12. Tanks: moulded tanks vary by about 2%. Sheets 120, 121 and 170 to 173.
13. Control box: corner hole pattern, door cutouts and the size of the two contactors (Siemens 3RT2017, 45 mm wide, 73 mm deep). Sheet 156.
14. Air pumps, door latches, hinges and key lock: drill from the real parts. Sheets 135, 137, 139, 154, 166 and 167.
15. Probe boxes: lid, screws and cable exits. Sheets 176 to 178.
16. Power supply HEP-480-24A: its four holes, 78 x 244.2 mm apart by the maker, +/-1 mm. Fan and outlet openings, 92 x 92 mm. Sheets 168 and 189.
17. Stock pump box: the M4 sealing rivet nuts (6.8 mm holes), the pressed M3 standoffs (5.4 mm) and the two rubber cable entries (50 and 25 mm). Sheets 160, 161 and 180. Board SB-1 is 130 x 90 mm with holes 122 x 82 mm apart, final.

## Not included in the parts list

Battery or solar supply, stock salts, acid and other chemicals, pH and conductivity buffers, two calibration weights (5 and 2 kg), gloves and goggles, crop hoses, and the kits at the crop tanks (zone-kit/).

## Names that differ

The 3D model labels the seven small check valves CV-A to CV-U; the diagrams and the parts list call them CK-A to CK-U. F-1 is fuses F1 to F9 and F11, F-10 is the holder of fuse F10, K-1 to K-4 are K1 to K4.

## Run the simulations and checks

The simulations need only a C++ compiler. From this folder:

```sh
cd controls/sim
g++ -std=c++11 -O2 -I../core sim.cpp -o sim -pthread && ./sim
```

```sh
cd zone-kit
g++ -std=c++11 -O2 -I. -I../controls/core -I../controls/sim zone_kit_sim.cpp -o kits -pthread && ./kits
```

```sh
cd controls/boards
g++ -std=c++11 -O2 -I../core -I../../zone-kit test_boards.cpp -o tb && ./tb
```

```sh
cd controls/firmware
g++ -std=c++11 -O2 -w -I. -Ipc -I../core -I../boards -I../sim -I../../zone-kit test_firmware.cpp -o tf -pthread && ./tf
```

The 50 tests on simulated chips need more: see [`controls/boards/chip/README.md`](controls/boards/chip/README.md) and
[`controls/firmware/plc1/README.md`](controls/firmware/plc1/README.md). `python3 controls/boards/chip/check_registers.py`
compares the chip's register addresses with an independent list.

The hazard run takes a while: see [`hazard/README.md`](hazard/README.md). `python3 diagrams/check.py` runs the wiring and plumbing
rules, `python3 electronics/check_boards.py` checks the circuits, and `python3 tools/check_numbers.py` compares the numbers in all the files.
`python3 guides/check_guides.py` compares both guides with the drawings, parts list, program and screens.

The touchscreen on the simulated machine also needs Python 3:

```sh
cd controls/hmi
python3 server.py --sim
```

Then open http://localhost:8080.

The CAD and drawing scripts need FreeCAD 26.3, and the picture scripts need Blender's `bpy` 5.3. The pH calculations need `phreeqpython`. The
schematics open in KiCad 9.
