# Circuits of the own boards, Version 3, 22 December 2026
**NOT CHECKED BY AN ENGINEER. NOT READY TO ORDER.** Drawn and checked by computer only; nothing has been made.

## Corrected on 26 December 2026
A review on 24 December found faults in seven boards. The corrected boards, made that day, now stand here in place of the old ones, and the 3D model shows them.
Outlines, screw holes and plugs did not change. changed_parts.csv lists every part that was added, removed or moved.

| Board | Revision | What changed |
|---|---|---|
| SB-1 | A to B | The current of each water pump is measured by a 10 mohm resistor and an amplifier (0.5 V for each ampere). Before, it came from the driver chip, whose signal can be wrong by several ampere and can damage the processor. Bigger sense resistors for the four smaller dosing pumps, because the driver was set below the 1 V where it is exact. Light fuse for 60 V |
| WB-1, LT, LT-W | A to B | 1 ohm in series with the output capacitor of each LM2936 supply, and less bare ceramic beside it. The maker asks for 0.3 to 8 ohm. Without it the supply can swing |
| NB-K | A to B | The same 1 ohm. Probe line: a digital isolator (TI ISO7762F) in place of the light coupler, which was too slow to rely on. 3 mm between the two sides on every layer, now a rule in KiCad. Probe fuse for 60 V that holds in the heat |
| OS-1 | B to C | The same 1 ohm, isolator and 3 mm. Watchdog B needs a quarter of the current from its light coupler, so an old, weak coupler still works |
| PLC-1 | B to C | The same 1 ohm, isolator, 3 mm and fuse. Cooler diode in the 5.1 V converter |

SP-1 has been at revision B since 24 December: another version of the same guard chip, same shape, same place. LD-1 and LR-1 did not change.
**Never use an order file of an older revision of these boards.** `../controls/boards/chip/built/sb1.hex` is for SB-1 from revision B on.

## Changed on paper on 27 December 2026
Four boards got a new revision while the engineer's list below was worked through. Parts that could be made safer on paper were changed. Plugs, outlines and screw holes are the same, except one new plug on PLC-1. changed_parts_2026-12-27.csv lists every changed part; the 3D model shows SB-1, whose shapes did not change. PLC-1 and OS-1 are not in it, because it shows the prototype.

| Board | Revision | What changed |
|---|---|---|
| PLC-1 | C to D | New two-pin plug J101 for TT-R, the second temperature sensor, on pin GPIO46: the fan alarm now works on this board. Gates that run on 5 V (74AHCT1G125) drive the two valve chips ITS4141N with 3.8 V or more; they need 3.0 V. Lower surge clamps |
| OS-1 | C to D | The two watchdog relays are now safety relays with linked contacts (TE SR2M). A second contact of each tells the controller that the first one has really opened, so the monthly test finds a welded relay by itself. Larger diodes at their coils |
| SB-1 | B to C | Current limits for the pumps chosen on 27 December: 1.2 A for DP-A to DP-E, 1.0 A for DP-F and DP-U. Lower surge clamps |
| NB-K | B to C | Lower surge clamp |

**Surge clamps:** a strong pulse on the 24 V line stays below 37 V at the pump drivers BTN8982TA, which stand 40 V. Before, it could pass 45 V. This holds only while converter PS-02 stays at 24 V: never set it above 25 V.

## For the engineer to decide or confirm
1. The hole pattern of the relays K2 and K3 on OS-1. It is the 5 mm pattern that sockets for this relay use; the maker's own drawing could not be opened. Compare before ordering
2. The surge clamps: check the pulse currents assumed for them
3. The 1.1 A fuse of the screen holds about 0.7 A at 60 C. A sister screen takes 0.22 A; the figure of the chosen screen was not found, so measure it
4. The coils of K2 and K3 give about 1 W more heat than before
5. The 1 ohm and 47 uF of the LM2936 supplies: test for swinging on the first boards, hot and cold
6. Heat in the box: calculated with 55 C air

Circuit boards that cannot be bought ready-made, or cost much more that way. All have schematics and layouts. No board is made. Their programs are in ../controls/boards, tested on a PC and on a simulated chip only. The program of the controller PLC-1 is in ../controls/firmware/plc1, tested the same way. A qualified person must review everything first.
- NDM-V3_circuits.pdf: all schematics, 31 pages. Each board also has its own KiCad 9 project folder
- In the folder of each finished board: the layout (.kicad_pcb), a PDF of every layer, a picture, the shape with its parts for the 3D model (.step), and fabrication/ with the files a board maker asks for: copper layers and drill files, order notes (material, copper, finish), parts list and places of the parts
- board_revisions.json: the revision letter of each board and what changed. It is set only here. The circuit diagrams, the print on the board and the order notes take it from this file, and check_layout.py compares all of them
- check_results.txt: 176 checks of the circuits, all pass. layout_results.txt: 177 checks of the finished layouts, all pass. boards_cost.csv: cost of each board. boards_parts.csv: every part with its part number, land pattern and price

## Which boards, and why
| Board | Used in | What it does | Could it be bought? |
|---|---|---|---|
| SP-1 input guard | prototype and production | Lets power in only between 19.8 and 31.8 V, the right way round and under 25 A. Stands 50 V | A bought reverse guard costs about 11 at volume but cannot cut off at low or high voltage |
| SB-1 pump and light board | prototype and production | Drives the seven dosing pumps, sets the speed of both water pumps and reads their current, switches the lights. Only one dosing pump can have power, and a hardware timer stops it | Seven bought drivers and a two-pump driver exist, but nothing in the old plan made their pulses, and none has the one-pump rule or the timer |
| WB-1 scale board | prototype and production | Reads both scales | Yes, at about 225 instead of 20 |
| LT level strip, 3 a machine, and LT-W, a short one | prototype and production | Feels the liquid level through the tank wall and sends it over the data line | Not in this shape. The bare chip of the old plan can talk only over a few centimeters |
| LD-1 light board | prototype and production | The inside light, and the plugs of the seven refill lights | Not in this shape |
| LR-1 refill light, 7 a machine | prototype and production | Shows which filler to use | Perhaps; this one costs about 2 |
| NB-K crop kit board | crop kits | Runs one crop kit, with or without the machine | A general controller would cost several times as much |
| PLC-1 controller | production | The main controller: 24 outputs, 14 inputs, three data lines, memory, clock | Yes: the prototype uses an Arduino Opta with four output modules, about 795 against 118 |
| OS-1 safety board | production | Outlet check, water stop and two watchdogs, apart from the controller | Yes: the prototype uses a second Opta and a bought watchdog relay, about 380 against 50 |

No own board: the tray and floor leak sensors (two contacts and one resistor), and the screen. A 7 in screen with its own HDMI link and a small bought computer cost about 70 USD more per machine than a screen board of our own, but that board would be the hardest to design and to prove.
Prices are USD each, for 1,000 machines. Most come from estimates (basis e in boards_parts.csv). Nobody has quoted.

## Layouts
| Board | Size, mm | Copper layers | Holes |
|---|---|---|---|
| SP-1 | 100 x 62 | 2, of double thickness (70 um) | four 3.2 mm, 92 x 54 apart; four M4 screws for the cables |
| SB-1 | 130 x 90 | 4 | four 3.2 mm, 122 x 82 apart |
| WB-1 | 75 x 50 | 4 | four 3.2 mm, 67 x 42 apart |
| LT | strip 30 x 338, head 46 x 34 | 2, film | none, held by its tape |
| LT-W | strip 30 x 160, head 46 x 34 | 2, film | none, held by its tape |
| LD-1 | 520 x 12 | 2 | four 3.2 mm along the middle |
| LR-1 | 32 x 6 | 2 | none, potted in clear resin and bonded down |
| NB-K | 112 x 80 | 4 | four 3.2 mm, 104 x 72 apart |
| OS-1 | 150 x 88 | 4 | four 3.2 mm, 142 x 80 apart |
| PLC-1 | 300 x 88 | 4 | four 3.2 mm, 292 x 80 apart |

What the layouts changed:
- Lights: the refill lights sit up to half a meter apart, so one board cannot carry them. LD-1 is now the inside light with a small plug for each refill light, and the refill lights are seven small boards LR-1
- Level strips: the electronics did not fit on the 18 mm wide spot planned for them. They sit on a side head at the top of the strip. The water tank has a strip of its own, because cutting the long one would cut off its lowest plate
- Level strips again: a solid sheet of copper behind the plates would load the sensing chip with about 1,000 pF, and it stands 400. The sheet is now a fine mesh, about 236 pF. This needs at least 0.1 mm of film between the copper layers
- WB-1 and NB-K have four layers instead of two, about 2 to 3 USD more each. SP-1 needs copper of double thickness
- NB-K: the pump plug would have fitted the power sockets, and the watering pump would then have run without a stop. Its plug is now of a bigger size, and the probe plugs have five poles, so none of the three kinds fits the socket of another
- PLC-1 and OS-1: many plugs had the same size. The 24 V plug would have fitted the 5 V socket of the screen computer, and the plug of the relay K4 the socket of the stop button's two channels. Plugs that could do harm in a wrong place now differ in size or poles. Plugs of the same kind are contacts and sensors, or two sockets of one line. The nine zone valves share one 12-pole plug
- OS-1, revision B: an input for the reset button by a wire of its own. Until now only a message from the controller could reset the outlet check, so a program running wild could have reset it too. Found while the prototype's program was written
- PLC-1: two small output chips (SV-01 and K3) had the wrong land pattern. Their metal tab carries 24 V and would have been soldered to 0 V. The comparison of layout and circuit found it; corrected. Tracks around the processor are 0.15 mm wide

## More about SB-1
All 186 parts are on one side. Plugs stand upright, so the board fits behind the lid of the pump box and cables come off toward the front. The seven dosing pumps plug in along the top, each with its driver right behind it. The two water pumps have their own thick copper areas at the lower left.
- Plugs: the two water pump plugs are a bigger size than all others and differ from each other in poles, and power, data and light plugs differ too, so none of these fits a wrong place. The seven dosing pump plugs are the same. If two are exchanged, the machine still ends safely in simulation (eight cases, ../hazard); add coding pins and labels all the same
- Current: each power path was solved numerically from the finished copper. At 4.5 A a water pump path loses 11 mV at most and its copper gets about 14 C warmer; the farthest dosing pump supply loses 60 mV at 1.2 A
- Heat, calculated with 55 C air in the box: water pump driver about 106 C inside at 4.5 A all the time, dosing driver about 85 C, limit 150 C
- KiCad's layout rules: 0 errors. Four notes stay: the printed outline of the two big plugs ends at the board edge
- Two parts (the converter chip U1 and the light fuse F1) have no shape in the .step file, because KiCad's library has none

## Safety paths stay apart
- Emergency stop: contacts and the bought safety relay SR-1 only. No program and no own board can close K1 or K2; the watchdogs can only open the chain
- Watchdog: two different circuits, one in each stop channel, with separate supplies. They share only the pulse from the controller. Each lets go within 1 s; a resting watchdog lights the red lamp without any program
- High-level switch: its contact carries the current of fill valve FV-01 itself. PLC-1 has two terminals for it
- Outlet check: own processor, own probes, own fuse F2, own relay K4. Joined to the controller by light only. K4 stays on only while the processor pulses it 1,000 times a second, so a frozen program lets it drop, and only while the controller says what the series valve is for
- Water stop, new: the same safety board opens relay K5, in series with both house valves, on a wet tray, after 90 L without a pause, or after 30 minutes
- Pump timer, new: made of parts, not program. Stops the pumps for A, B, C, D and E after 160 to 217 s. The longest real dose in simulation is 96 s

## What was checked
KiCad's electrical rules check on all ten circuits: no errors or warnings. Own checks on the netlists KiCad exported: every wire goes somewhere, land patterns, voltage ratings, separation of the safety paths, plugs that fit each other and the wiring lists in ../diagrams, and values recalculated (supplies, limits, timers, motor currents). The settings of the five 24 V converters were compared with the maker's data sheet: voltage, speed, shortest pulse, coil current and the stability of the control loop. One watchdog was simulated in ngspice with 512 combinations of part tolerances: it lets go after 0.62 to 0.91 s and never by mistake. The other one is calculated: 0.63 to 0.89 s.
Layouts: KiCad's layout rules (0 errors on all ten), every connection against the schematic, sizes and holes, capacitors close to their chips, and the currents in the finished copper, solved from the layout itself. SP-1 at 20 A: copper at most 18 C warmer. Heat is calculated with assumed values for each chip, not measured.
The checks found four mistakes before the first release: a watchdog that could hold on for seconds, a cut-off voltage above what the converter stands, two isolated sides joined by one name, and a data line chip that cannot reach the controller. All are corrected.

## Not checked, not done
Heat on a real board, radio noise, real parts. Pin tables were read from the makers' data and KiCad's libraries, but every new symbol needs a second pair of eyes. The level strip must be tried on the real black tank wall. On WB-1 the plugs of the two scales are the same size: label them. 
The output chip on PLC-1 and NB-K is now ITS724G, in stock at two sellers on 22 December 2026. The first choice, ITS716G, has the same pins but is on back order until mid 2027.
**PLC-1 is revision B since 22 December 2026.** Revision A had a mistake that writing its program brought to light: a memory chip for saved totals (FM24CL16B, U7) sat on the same two wires as the clock and also answered at the clock's address. It is taken out with its capacitor C45, and the totals are kept in the memory chip of the diary, in blocks used in turn. All other parts and tracks are where they were. Do not use the files of revision A (every release up to 3.10.0).

Still open: the charge controller for solar panels, a trial of PLC-1's own check of signatures, and a safety performance level.

## Run
python3 make_boards.py writes the projects from boards.py (set KICAD_SYMBOLS to KiCad's symbols folder). Then, for each board, with KiCad 9: kicad-cli sch erc --format json --severity-all -o erc.json <board>.kicad_sch and kicad-cli sch export netlist -o <board>.net <board>.kicad_sch
With KiCad's own Python: python3 check_layout.py tests the layouts (needs numpy, scipy and pillow) and python3 make_fabrication.py writes the board maker's files. make_boards.py also writes the project file again and with it KiCad's standard layout rules, so keep the .kicad_pro file of a board that has a layout.
python3 check_boards.py tests the schematics; python3 cost_boards.py adds up the cost and needs KICAD_SYMBOLS too; python3 spice_watchdog.py needs ngspice.
Change boards.py, not the .kicad_sch files, because make_boards.py writes those again.
Symbols come from KiCad's libraries, or from ndm3.kicad_sym here. That file holds ten symbols, some of them adapted from KiCad's, so it stays under KiCad's own license, CC BY-SA 4.0: see LICENSES/KiCad-libraries.md in the main folder. Land patterns and part shapes come from KiCad's libraries too. KiCad's exception leaves the schematics and layouts themselves free of that license.
