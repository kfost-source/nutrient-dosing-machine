# Circuits of the own boards, Version 3, 22 December 2026
Eight circuit boards that cannot be bought ready-made, or cost much more that way. All eight have schematics; SB-1 also has its layout. No board is made and no program is written. A qualified person must review everything first.
- NDM-V3_circuits.pdf: all schematics, 27 pages. Each board also has its own KiCad 9 project folder
- SB-1_pump_board/: the finished layout (.kicad_pcb), a PDF of every layer, a picture, the shape with its parts for the 3D model (.step), and fabrication/ with the files a board maker asks for: copper layers and drill files, parts list and places of the parts
- check_results.txt: 100 checks, all pass. layout_results.txt: 36 checks of the finished layout, all pass. boards_cost.csv: cost of each board. boards_parts.csv: every part with its part number, land pattern and price

## Which boards, and why
| Board | Used in | What it does | Could it be bought? |
|---|---|---|---|
| SP-1 input guard | prototype and production | Lets power in only between 19.8 and 31.8 V, the right way round and under 25 A. Stands 50 V | A bought reverse guard costs about 11 at volume but cannot cut off at low or high voltage |
| SB-1 pump and light board | prototype and production | Drives the seven dosing pumps, sets the speed of both water pumps and reads their current, switches the lights. Only one dosing pump can have power, and a hardware timer stops it | Seven bought drivers and a two-pump driver exist, but nothing in the old plan made their pulses, and none has the one-pump rule or the timer |
| WB-1 scale board | prototype and production | Reads both scales | Yes, at about 225 instead of 19 |
| LT level strip, 4 a machine | prototype and production | Feels the liquid level through the tank wall and sends it over the data line | Not in this shape. The bare chip of the old plan can talk only over a few centimeters |
| LD-1 light board | prototype and production | Seven guide lights and one inside light | Not in this shape |
| NB-K crop kit board | crop kits | Runs one crop kit, with or without the machine | A general controller would cost several times as much |
| PLC-1 controller | production | The main controller: 24 outputs, 14 inputs, three data lines, memory, clock | Yes: the prototype uses an Arduino Opta with four output modules, about 795 against 122 |
| OS-1 safety board | production | Outlet check, water stop and two watchdogs, apart from the controller | Yes: the prototype uses a second Opta and a bought watchdog relay, about 380 against 48 |

No own board: the tray and floor leak sensors (two contacts and one resistor), and the screen. A 7 in screen with its own HDMI link and a small bought computer cost about 70 USD more per machine than a screen board of our own, but that board would be the hardest to design and to prove.
Prices are USD each, for 1,000 machines. Most come from estimates (basis e in boards_parts.csv). Nobody has quoted.

## Layout of SB-1
130 x 90 mm, 4 layers, all 186 parts on one side, four 3.2 mm holes 122 x 82 mm apart. Plugs stand upright, so the board fits behind the lid of the pump box and cables come off toward the front. The seven dosing pumps plug in along the top, each with its driver right behind it. The two water pumps have their own thick copper areas at the lower left.
- Plugs: the two water pump plugs are a bigger size than all others and differ from each other in poles, and power, data and light plugs differ too, so none of these fits a wrong place. The seven dosing pump plugs are the same. If two are exchanged, the machine still ends safely in simulation (eight cases, ../hazard); add coding pins and labels all the same
- Current: each power path was solved numerically from the finished copper. At 4.5 A a water pump path loses 11 mV at most and its copper gets about 14 C warmer; the farthest dosing pump supply loses 60 mV at 1.2 A
- Heat, calculated with 55 C air in the box: water pump driver about 106 C inside at 4.5 A all the time, dosing driver about 85 C, limit 150 C
- KiCad's layout rules: 0 errors. Four notes stay: the printed outline of the two big plugs ends at the board edge
- Two parts (the converter chip U1 and the light fuse F1) have no shape in the .step file, because KiCad's library has none

## Safety paths stay apart
- Emergency stop: contacts and the bought safety relay SR-1 only. No program and no own board can close K1 or K2; the watchdogs can only open the chain
- Watchdog: two different circuits, one in each stop channel, with separate supplies. They share only the pulse from the controller. Each lets go within 1 s; a resting watchdog lights the red lamp without any program
- High-level switch: its contact carries the current of fill valve FV-01 itself. PLC-1 has two terminals for it
- Outlet check: own processor, own probes, own fuse F2, own relay K4. Joined to the controller by light only. K4 stays on only while the processor pulses it 1,000 times a second, so a frozen program lets it drop
- Water stop, new: the same safety board opens relay K5, in series with both house valves, on a wet tray, after 90 L without a pause, or after 30 minutes
- Pump timer, new: made of parts, not program. Stops the pumps for A, B, C, D and E after 160 to 217 s. The longest real dose in simulation is 96 s

## What was checked
KiCad's electrical rules check on all eight boards: no errors or warnings. Own checks on the netlists KiCad exported: every wire goes somewhere, land patterns, voltage ratings, separation of the safety paths, plugs that fit each other and the wiring lists in ../diagrams, and values recalculated (supplies, limits, timers, motor currents). One watchdog was simulated in ngspice with 512 combinations of part tolerances: it lets go after 0.62 to 0.91 s and never by mistake. The other one is calculated: 0.63 to 0.89 s.
The checks found four mistakes before release: a watchdog that could hold on for seconds, a cut-off voltage above what the converter stands, two isolated sides joined by one name, and a data line chip that cannot reach the controller. All are corrected.

## Not checked, not done
The layouts of the other seven boards, heat on a real board, radio noise, real parts. Pin tables were read from the makers' data and KiCad's libraries, but every new symbol needs a second pair of eyes. The level strip must be tried on the real black tank wall. Sizes of the seven boards without a layout are guesses for the cost.
The output chip on PLC-1 and NB-K is now ITS724G, in stock at two sellers on 22 December 2026. The first choice, ITS716G, has the same pins but is on back order until mid 2027.
Still open: the charge controller for solar panels, signed updates, the two-year log program, and a safety performance level.

## Run
python3 make_boards.py writes the projects from boards.py (set KICAD_SYMBOLS to KiCad's symbols folder). Then, for each board, with KiCad 9: kicad-cli sch erc --format json --severity-all -o erc.json <board>.kicad_sch and kicad-cli sch export netlist -o <board>.net <board>.kicad_sch
With KiCad's own Python: python3 check_layout.py tests the layouts (needs numpy, scipy and pillow) and python3 make_fabrication.py writes the board maker's files. make_boards.py also writes the project file again and with it KiCad's standard layout rules, so keep the .kicad_pro file of a board that has a layout.
python3 check_boards.py tests the schematics; python3 cost_boards.py adds up the cost and needs KICAD_SYMBOLS too; python3 spice_watchdog.py needs ngspice.
Change boards.py, not the .kicad_sch files, because make_boards.py writes those again.
Symbols come from KiCad's libraries, or from ndm3.kicad_sym here. That file holds ten symbols, some of them adapted from KiCad's, so it stays under KiCad's own license, CC BY-SA 4.0: see LICENSES/KiCad-libraries.md in the main folder. Land patterns and part shapes come from KiCad's libraries too. KiCad's exception leaves the schematics and layouts themselves free of that license.
