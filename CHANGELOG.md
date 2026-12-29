# Changelog

No version has been built, tested on hardware or certified.

## Archived, 28 December 2026

- [HANDOFF.md](HANDOFF.md) is new: where everything stands and what comes next
- added the [bench test plan](bench-test/test-plan.md) and the [approvals research](v3/approvals/us-approvals.md), which were not in these files before
- removed, because the current model replaces them: the 3D files, scripts and pictures of layout 2, and the folder `v3-blender/`. The Blender file is in [v3/cad/matched-pair/](v3/cad/matched-pair/). All removed files stay in the Git history
- the light STEP file is now zipped. No part, drawing, program or number changed

## Notice for weak stock, 27 December 2026

- the controller now says "Batches keep needing a top-up" after three weak batches in a row. Before, it filled them up with more A, B and C without telling anyone, so a badly dissolved pack or a drifting EC probe stayed hidden. It stops nothing and goes away by itself
- checked in simulation only: 118 test lines, 65 board tests, 22 with the prototype's programs, 16 on PLC-1's simulated chip and all 150 part faults were run again. The files of PLC-1 in [built/](v3/controls/firmware/plc1/built/) are new. PROGRAM is 13
- the user guide lists the new message, 48 in all. No part, drawing or 3D model changed

## Circuit boards and safety, 27 December 2026

- **restart after a stop corrected:** after an emergency stop, a leak or just after switching on, the controller held back its pulse for good, so safety relay SR-1 could never be switched on again and the machine could not have been started. Found when SR-1 was added to the simulated machine. Every program up to 3.11.0 has this fault. Reset now works 5 seconds after the stop is released, and nothing moves before a person presses it
- the monthly safety test has a fourth step: the machine stops its pulse and checks that the power really goes off. With our own boards it finds a welded watchdog relay by itself
- four boards with a new revision, [PLC-1 D, OS-1 D, SB-1 C and NB-K C](v3/electronics/README.md): a plug for the second temperature sensor TT-R, so the fan alarm works on PLC-1 too; safety relays with linked contacts on OS-1; more drive for two valve chips; lower surge clamps; current limits for the new dosing pumps. Outlines and screw holes did not change. [Changed parts](v3/electronics/changed_parts_2026-12-27.csv)
- checks, all by computer: 176 on the circuits, 177 on the layouts, 117 simulated cases, 22 with the prototype's programs, 16 on PLC-1's simulated chip. **No engineer has checked the boards. Do not order them**
- the 3D model shows the prototype with bought controllers, so PLC-1 and OS-1 are not in it. The new SB-1 has the same shapes as before

## Dosing pumps, 27 December 2026

Five dosing pumps change their model. The design counted on flows that the old ones reach only at their top speed, and the pump board's program used mL a turn that were about three times too high.

- stock pumps DP-A, DP-B, DP-C: Kamoer KCM-B253 (4.8 x 8.0 mm tube) instead of KCM-B163. 300 mL/min at about 250 turns a minute instead of 562
- acid and EC pumps DP-D, DP-E: Kamoer KCM-B196 (2.4 x 5.6 mm tube, 6 rollers) instead of KCM-B146. 60 mL/min at about 255 turns a minute instead of 553
- same body, motor and screw holes. The lines keep their size, so there are eight reducing barbs: on both ports of DP-A, DP-B and DP-C, and on the outlets of DP-D and DP-E
- program of SB-1: mL a turn, highest speed and start of all seven pumps now follow the makers' tables, also for the Boxer 9QX pumps DP-F and DP-U (0.016 mL a turn, not 0.05). [sb1.hex](v3/controls/boards/chip/built/) is new
- three more tests compare the pump table with the makers' tables and with a tube worn 18%. All 115 simulated cases pass
- numbers: [sizing](v3/calcs/v3_sizing_results.txt). They come from the makers' tables; no pump has been measured. A [bench test](bench-test/README.md) is planned

## Next 3D model, 27 December 2026

The FreeCAD, Blender and STEP files, pictures and lists now show the pumps above and seven corrected parts: contactors, fuse block with its screws, blade fuses, outlet filter, plug, level switches and the higher fill spout. No collisions, still 997.1 mm long, 168.8 kg empty and 228.1 kg full. Drawing sheet 156 has new holes. The model in Onshape is still the one of 26 December. [All changes](v3/cad/layout-3/changes-27-december.md)

## New 3D model, 26 December 2026

The FreeCAD, Blender and STEP files, drawings, wiring diagrams, parts list and guides now describe the same new model. The model in Onshape was imported again the same day and shows it too: [what matches and what does not](v3/cad/matched-pair/README.md).

- closed 25 x 25 x 2.5 mm top tubes with welded bosses under the lifting eyes, a filter fan and an outlet filter on the control box, and ramps for steps over 6 mm
- an alarm when the control box gets much warmer than the room, with a second temperature sensor beside the fan
- sealed 24 V power supply Mean Well HEP-480-24A with its own entry box, drip cover and divider, in place of the open-air adapter
- published sizes for five parts that were assumed before, and the seven corrected circuit boards
- 99 drawing sheets instead of 88. Part numbers that changed: [list](v3/cad/layout-3/changed_part_numbers.csv)
- 168.5 kg empty and 227.9 kg full instead of 162.5 and 221.9, still 997.1 mm long
- **emergency stop corrected:** the fuse block chosen before (Blue Sea 5026) has one common feed, so pumps and valves would have stayed live after a stop. Now Blue Sea 5032 with two separate groups, and fuse F10 in a holder of its own
- **house water:** a backflow preventer at the house tap (Watts LF9D 3/4), and a larger air gap over the small water tank: 40 mm from the spout to the rim.
- level switches Gems LS-3 in place of Madison M8000, whose data sheet gives no smallest load
- about $7,780 each at 1,000 units and $19,220 for one prototype
- dosing pumps Kamoer KCM-B253 and KCM-B196 are counted at $71.09 each, the price of that pump family in a listing, instead of $65. Their eight reducing barbs now have part numbers (Eldon James). The suction tubes of the acid and EC pumps are 2.4 mm wide, so they need no reducer
- **contactors K1 and K2 changed:** Siemens 3RT2017-1BB42, whose data sheet states 20 A at 24 V direct current and wires up to 12 AWG. The maker of the earlier type publishes neither. Fuses F5 and F6 are 4 A instead of 5 A, so all fuses behind the contactors add up to 20 A

The strength and heat calculation was repeated with the sealed supply. Still to do: have an electrician or test laboratory look at the mains side. All details: [changes](v3/cad/layout-3/changes-26-december.md).

## Circuit boards, 24 December 2026

**Do not order any of our own boards yet.** A review found faults in seven of them. The corrected boards are in [`v3/electronics/`](v3/electronics/), and since 26 December 2026 in the 3D model too. No engineer has checked them.

- SB-1: the current of the water pumps is measured by a resistor and an amplifier, not by the driver chip
- WB-1, LT, LT-W, NB-K, OS-1 and PLC-1: the LM2936 supply chips get the output resistance their maker asks for
- NB-K, OS-1 and PLC-1: a faster isolator for the probe line, and 3 mm between the isolated sides
- SP-1, corrected in place: guard chip LTC4368-1 instead of LTC4368-2
- the program of SB-1 fits the new board, and also stops the pumps when it cannot read their current or when the board is too hot

## Price check, 23 December 2026

No part and no drawing changed, only prices in the parts list. The estimate goes from about $6,860 to about $7,170 each at 1,000 units, and from
about $17,730 to about $18,190 for one prototype.

- the two water pumps were counted at $80.29 each. The same seller asks $173.93 each in a box of 6, and three others ask about $239 for one
- the two low-flow pumps were an estimate of $95. The maker asks 149 to 158 euros, before tax
- the casters now follow the price of a stainless sister model with the same plate and height, $104.14 instead of $70.15
- the wall adapter costs $106.40 at the seller of the converter, not $136.33

## 3.11.0, 22 December 2026

The mistake on the later controller board PLC-1 is corrected, and its program is written. The first machine doesn't use this board.

Corrected
- **on PLC-1 in 3.1.0 to 3.10.0, the memory for saved totals and the clock answered at the same address and would have disturbed each other.**
  Revision B leaves that memory out and keeps the totals in the diary's memory chip. Never use the older PLC-1 plans

Small fix, later on 22 December 2026
- the corrected PLC-1 board said "rev A" in the first files of 3.11.0. It now says "rev B" on the board, in its layout, its picture and the files for
  the board maker. Nothing else on the board changed
- the circuit diagrams of PLC-1 and OS-1 also said A. Both are revision B, and now say so. The letter of every board is set in one place,
  [`board_revisions.json`](v3/electronics/board_revisions.json), and a check compares it
- five more checks of the circuits, 124 in all: the settings of the 24 V converters against the maker's data sheet

Added
- [the program of PLC-1](v3/controls/firmware/plc1/), with files ready to load. It is the same program as in the prototype, joined to our own board
- 14 tests that run this finished program on a simulated chip, with the whole simulated machine behind it. All pass
- signed updates can also load PLC-1, with one more check, 22 in all
- [a list of the free tools](v3/controls/TOOLS.md) used, with their versions and licenses

Known limits
- **the signature lock in PLC-1's processor is untried and can't be undone.** Lose its key, and no new program can ever go into that board
- the USB number in PLC-1's program is one for tests. A machine that is sold needs its own
- **don't use the programs on a real machine without someone who can read them and correct them at the bench.** The two bought controllers' programs
  were never built with the makers' real tools. The programs of our own boards have only run on simulated chips
- loading an update onto a real controller was never tried
- the level sensor and scale programs were compared with summaries of the maker's data sheets, not the full documents. The settings of the voltage
  converter inside the small boards' chips haven't been compared yet
- the 3D model doesn't show the two 12 V converters and the isolating hub yet, about 0.2 kg together
- nobody has built or used a machine with the guides. A welder, a machinist and a qualified electrician should look at the plans before work
  starts
- no board has been made or tried, and an electronics engineer should review them all before anyone orders them
- cable sizes and paths are estimates, and strength figures are hand calculations
- no seller has quoted
- the sizes of the motor valves are assumed: measure the real parts first

## 3.10.0, 22 December 2026

Two more controller mistakes are fixed in simulation, and the machine keeps a diary and takes signed updates.

Corrected
- **with the controller programs of 3.0.0 to 3.9.0, a pump for EC stock that never stops could make the machine feed a healthy crop up to 14% too
  strong.** A wrong reading from a batch that was thrown away made the crop look weak. The same fault now ends at 4%
- **with the same versions, the outlet check could stop the next delivery for no reason after a power cut or a stop.** The strong rest of the old
  batch was still in the outlet pipe. The machine now rinses that pipe with about a litre of plain water first

Known mistake, not corrected yet
- **don't order the later controller board PLC-1, from any version.** The memory for saved totals and the clock answer at the same address and would
  disturb each other. The prototype doesn't use this board

Added
- a diary in the controller's memory: deliveries, alarms, readings, calibrations and recipe changes of more than two years. The screen shows it, and
  the screen computer copies it into a table
- [signed updates](v3/controls/update/) for the screen computer and the main controller. Every owner makes their own key, and none comes with this
  project
- one more simulated test line, 112 in all, two more tests of the controllers' programs, 21 in all, and 21 checks of the updates. All pass
- a step in the building guide for the key and the screen computer, and the diary in the user guide

Known limits
- **don't use the programs on a real machine without someone who can read them and correct them at the bench.** The two bought controllers' programs
  were never built with the makers' real tools. The boards' programs have only run on a simulated chip
- loading an update onto a real controller was never tried. The bought controller itself takes any program through its USB socket
- the level sensor and scale programs were compared with summaries of the maker's data sheets, not the full documents. The settings of the voltage
  converter inside the chips haven't been compared yet
- the 3D model doesn't show the two 12 V converters and the isolating hub yet, about 0.2 kg together
- nobody has built or used a machine with the guides. A welder, a machinist and a qualified electrician should look at the plans before work
  starts
- no board has been made or tried, and an electronics engineer should review them all before anyone orders them
- cable sizes and paths are estimates, and strength figures are hand calculations
- no seller has quoted
- the sizes of the motor valves are assumed: measure the real parts first

## 3.9.0, 22 December 2026

The last missing program part is written, so the building guide now covers all 11 stages. Nothing has run on a real board or controller.

Added
- [the finished programs of our own boards](v3/controls/boards/chip/), with files ready to load: pump board SB-1, scale board WB-1, the level strips,
  the crop kit board NB-K and the later safety board OS-1
- 31 tests that run these finished programs on a simulated chip. All pass
- a check of 81 register addresses against an independent list
- two steps in the building guide for loading the programs, and a list of what to check on the first real boards
- [notices](LICENSES/third-party-board-programs.md) for the small pieces of others' work in these programs

Changed
- the building guide's check of the stop button in stage 9 now runs with the controller's fuse out, because its program is loaded by then

Known limits
- **don't use the programs on a real machine without someone who can read them and correct them at the bench.** The two bought controllers' programs
  were never built with the makers' real tools. The boards' programs have only run on a simulated chip
- the level sensor and scale programs were compared with summaries of the maker's data sheets, not the full documents. The settings of the voltage
  converter inside the chips haven't been compared yet
- the later controller board PLC-1 has no finished program yet. The prototype doesn't need it
- the 3D model doesn't show the two 12 V converters and the isolating hub yet, about 0.2 kg together
- nobody has built or used a machine with the guides. A welder, a machinist and a qualified electrician should look at the plans before work
  starts
- no board has been made or tried, and an electronics engineer should review them all before anyone orders them
- cable sizes and paths are estimates, and strength figures are hand calculations
- no seller has quoted
- the sizes of the motor valves are assumed: measure the real parts first

## 3.8.0, 22 December 2026

The programs for the prototype's two bought controllers are written. Joining all the parts for them showed more mistakes, now fixed in simulation.

Corrected
- **the program for the probes, in 3.5.0 to 3.7.0, asked for the wrong value and would have read the water temperature as pH**
- **the EC stock and pH up bottles had no level reading, in every version from 3.0.0.** The machine now counts what it takes out, and the screen
  has a button for each full bottle
- **the later safety board OS-1, in 3.1.0 to 3.7.0, could be reset by a message alone.** Now only the reset button can, by a wire of its own.
  This is revision B of the board. Don't use the older plans
- a wet tray also raised a false outlet alarm, and three lost answers from an outlet probe stopped a delivery
- after a delivery, the crop tank's level was compared with a reading that could be five minutes old, which could have raised a false alarm. The
  crop kits now measure when asked, before and after

Added
- [the programs of the two bought controllers](v3/controls/firmware/), with a wiring list, the data lines, a memory that survives a power cut and
  the link to the screen
- 19 tests that run these two programs on a PC with the simulated machine and our own boards' programs. All pass
- two small 12 V converters for the prototype, because the bought tray sensor stands 18 V at most, and a few resistors
- six wiring steps for the prototype in the building guide, and the two bottle buttons in the user guide
- an output module that stops answering, or a failed memory, is now named on the screen, and nothing runs with either

Changed
- one prototype is now about $17,730, an estimate. At 1,000 units it stays about $6,860 each

Known limits
- **don't use the controller programs on a real machine yet.** They were never built with the makers' real tools and never ran on a real
  controller
- the pump, scale and level boards still lack the program part that drives their chips' pins, so the building guide can be followed only up to
  stage 9
- the 3D model doesn't show the two converters and the isolating hub yet, about 0.2 kg together
- nobody has built or used a machine with the guides. A welder, a machinist and a qualified electrician should look at the plans before work
  starts
- no board has been made or tried, and an electronics engineer should review them all before anyone orders them
- cable sizes and paths are estimates, and strength figures are hand calculations
- no seller has quoted
- the sizes of the motor valves are assumed: measure the real parts first

## 3.7.0, 22 December 2026

The controller mistakes known since 3.6.0 are fixed in simulation, and there is a building guide and a user guide.

Corrected
- **with the controller program of 3.0.0 to 3.6.0, a brand-new machine could never make its first batch.** Stock water was refused until the
  water had been measured, and measuring it needed a batch. The screen now leads through the first setup
- **with the same versions, a power cut made the machine forget its probe calibration, the dates of its safety tests, crops blocked by an alarm and
  recipe changes.** It now keeps them
- a new machine counted as calibrated and tested. Now it asks for both first
- the conductivity probes could not be calibrated, although alarms asked for it. Now they can
- an overdue safety test could look fresh after 49.7 days without a power cut
- an emptied and rinsed stock tank read like a broken sensor, so it could not be refilled

Added
- a [building guide](v3/guides/building_guide.md) in 11 stages and a [user guide](v3/guides/user_guide.md) with all 47 messages, also as PDF
- a Set up page on the screen: seven steps for a new machine, and service steps for a new pump, scale or level strip
- a water test that sends 10 L of plain water through one outlet
- 8 more simulated test lines, 111 in all, and 9 more board tests, 60 in all. All pass
- two more dangers in the hazard study. 144 of 145 simulated part faults end safely, as before. The other needs two faults at once

Known limits
- **don't use the controller program on a real machine yet.** It has only run in simulation, and the part that connects it to a real controller
  isn't written. The building guide can be followed only up to stage 9
- nobody has built or used a machine with these guides. A welder, a machinist and a qualified electrician should look at the plans before work
  starts
- no board has been made or tried, and an electronics engineer should review them all before anyone orders them
- cable sizes and paths are estimates, and strength figures are hand calculations
- no seller has quoted
- the sizes of the motor valves are assumed: measure the real parts first

## 3.6.0, 22 December 2026

The known mistakes in the 3D model and pictures are fixed.

Corrected
- **the volume marks on the three stock tanks were too high in the 3D model and pictures of 3.0.0 to 3.5.0.** They are now at 141, 173 and 205 mm
  above the outlet for 4, 6 and 8 L. Check them with measured water on a real tank
- the inside light has three screws in the model, as on the drawings. The hole for the fourth, which met a frame tube, is gone
- one wire on the input guard ran through a part of its board. Its lug now points to the side
- notes in the circuit PDF and the wiring diagram now say where the board programs are

Added
- the wires of the refill lights, the cables of the level strips and three missing board parts in the 3D model
- a picture of these wires. The other sixteen pictures of the machine are redone

Changed
- calculated mass is now 162.5 kg empty and 221.9 kg full, and the machine tips only past 19.9 degrees at worst, against 20.0
- estimated cost is now about $6,860 each at 1,000 units and $17,660 for one prototype, with the plugs and cables counted

Known limits
- **the controller program is the same as in 3.5.0 and has two known mistakes. A brand-new machine can't make its first batch, and a power cut
  makes it forget its probe calibration and the dates of its safety tests. Don't use it on a real machine. A later version will fix both**
- no program has run on a real chip, and the part that ties the board programs to the chips' pins is still missing
- no board has been made or tried, and an electronics engineer should review them all before anyone orders them
- nothing has been built or run on hardware
- cable sizes and paths are estimates, and strength figures are hand calculations
- no seller has quoted
- the sizes of the motor valves are assumed: measure the real parts first
- the wiring needs review by a qualified person

## 3.5.0, 22 December 2026

A mistake in the controller program is fixed, and our own boards have programs, in simulation.

Corrected
- **the controller program of 3.0.0, 3.1.0, 3.2.0, 3.3.0 and 3.4.0 had a mistake: if the stop button was pressed about a minute after a crop
  valve got power, the valve could stay half open. In the simulation, the next delivery then sent 29 L to the wrong crop.** A valve that lost its
  power early now always gets its full time again. Don't use the older controller program

Added
- the programs of our own boards, in [`v3/controls/boards/`](v3/controls/boards/), with 51 tests. Every simulated case now runs through them
- an alarm that names a board that stops answering. A dead scale is no longer taken for an empty tank
- 15 more simulated test lines, 103 in all, and all pass
- 12 more simulated faults, for boards, a pump driver and their cables

Changed
- 144 of 145 simulated part faults end safely. The other needs two faults at once and spills about 3 L on the floor
- one delivery under way when the house water suddenly turns harder now just stays inside the limits
- the relay of the outlet check has power only during a delivery, a drain run or a test

Known limits
- no program has run on a real chip, and the part that ties the board programs to the chips' pins is still missing
- no board has been made or tried, and an electronics engineer should review them all before anyone orders them
- some notes in the circuit PDF and the wiring diagram still say that the board programs aren't written
- the 3D model and pictures are the same as in 3.4.0, with the volume marks on the stock tanks too high (8 L is at 205 mm, not 262), a fourth
  screw at the inside light, and some thin wires and three board parts left out
- nothing has been built or run on hardware
- strength figures are hand calculations
- no seller has quoted
- the sizes of the motor valves are assumed: measure the real parts first
- the wiring needs review by a qualified person

## 3.4.0, 22 December 2026

All ten of our own boards have a layout, and the 3D model and pictures show the current design.

Corrected
- **the plans of the main controller for production, PLC-1, had a fault in 3.1.0, 3.2.0 and 3.3.0: two small output chips would have joined
  24 V to 0 V.** They now have the right land pattern
- **on PLC-1 and the safety board OS-1, some plugs also fitted a wrong socket: the 24 V plug fitted the screen computer's 5 V socket, and a relay
  plug fitted the stop button's socket.** Those plugs now differ in size. Don't use the older plans of these two boards

Added
- layouts and board maker files for PLC-1 and OS-1, in [`v3/electronics/`](v3/electronics/), with 160 layout checks in all
- in the 3D model: our own boards, the open pump box with its lid, the new level strips, the refill lights and the box for the scale board
- three more pictures of the machine and one of the crop kit's control box
- one more danger in the hazard study: a plug in a wrong socket during service

Changed
- sheets 132 and 173 have the wire holes and notches for the refill lights, so the warning in 3.3.0 not to cut the deck and the filler collars
  no longer applies
- small holes for the inside light and the scale box on sheets 116, 120 and 121, and three screws instead of four for the inside light on
  sheet 303
- calculated mass is now 162.2 kg empty and 221.6 kg full

Known limits
- the 3D model and pictures show the volume marks on the stock tanks too high: 8 L is 205 mm above the outlet, not 262
- they also show a fourth screw at the inside light that would hit a frame tube. The drawings use three
- the 3D model leaves out some thin wires and three parts on our boards
- no board has been made or tried, no board has a program, and an electronics engineer should review them all before anyone orders them
- nothing has been built or run on hardware, and the controller program has only run in simulation
- strength figures are hand calculations
- no seller has quoted
- the sizes of the motor valves are assumed: measure the real parts first
- the wiring needs review by a qualified person

## 3.3.0, 22 December 2026

Every board for the prototype and the crop kits has a layout, and a fault in the crop kit board is fixed.

Corrected
- **the crop kit board of 3.1.0 and 3.2.0 had a fault: its pump plug also fitted a socket that is always live, so the watering pump could have
  run nonstop.** The plugs now differ in size. Don't use the older crop kit board

Added
- layouts and board maker files for the input guard, the scale board, the level strips, the light boards and the crop kit board, in
  [`v3/electronics/`](v3/electronics/), with 115 layout checks in all
- a short level strip of its own for the water tank, LT-W (sheet 304)
- two new simulated faults, for exchanged scale plugs and exchanged level strips: 131 of 133 part faults end safely

Changed
- the refill lights are now seven small boards, LR-1 (sheet 305), because they sit too far apart for one board
- the level strips carry their electronics on a side head (sheet 301)
- estimated cost is now about $6,850 each at 1,000 units and $17,640 for one prototype, and six crop kits are about $2,490 at volume

Known limits
- no board has been made or tried, and an electronics engineer should review them before anyone orders them
- the two boards for production only, PLC-1 and OS-1, are still schematics, and no board has a program
- the 3D model and pictures don't show the new boards, lights and level strips yet, nor the pump box lid
- sheets 132 and 173 don't show the wire holes and notches for the refill lights yet: don't cut the deck or the filler collars
- nothing has been built or run on hardware, and the controller program has only run in simulation
- strength figures are hand calculations
- no seller has quoted
- the sizes of the motor valves are assumed: measure the real parts first
- the wiring needs review by a qualified person

## 3.2.0, 22 December 2026

The first of our own boards has a layout, and the pump box can be opened.

Added
- layout of the pump board, SB-1 (130 x 90 mm, 4 layers), with 36 layout checks, a picture, a 3D shape and the files a board maker asks for, in
  [`v3/electronics/`](v3/electronics/)
- sheet 180, the lid of the stock pump box
- eight new simulated faults, for two dosing pump plugs exchanged by mistake: 129 of 131 part faults now end safely

Changed
- the stock pump box is now an open tray with a screwed lid that carries the three stock pumps, because no board fitted through the old
  openings. Sheets 160, 161 and 180 are revision D
- the eight driver board holes on sheet 160 are gone, and four holes for SB-1 take their place, so the warning about them no longer applies
- the back-ordered output chip is replaced by ITS724G, which has the same pins and was in stock at two sellers on 22 December 2026
- estimated cost is now about $6,840 each at 1,000 units and $17,490 for one prototype

Known limits
- SB-1 has not been made or tried, and an electronics engineer should review it before anyone orders it
- the other seven boards are schematics only, and no board has a program
- the 3D model and pictures still show the old closed pump box
- nothing has been built or run on hardware, and the controller program has only run in simulation
- strength figures are hand calculations
- no seller has quoted
- the sizes of the motor valves are assumed: measure the real parts first
- the wiring needs review by a qualified person

## 3.1.0, 22 December 2026

The circuits of our own boards, and a correction to 3.0.0.

Corrected
- the plan in 3.0.0 had nothing that told the dosing pump motors when to step. A new pump board, SB-1, now does
- the level sensors in 3.0.0 couldn't reach the controller, because their chip can only talk over a few centimeters. Each level strip now has
  its own small processor and sends its reading over the data line

Added
- schematics for eight boards of our own, as KiCad 9 projects and a 27-page PDF, in [`v3/electronics/`](v3/electronics/), with a rule check
- an independent limit on house water, a second watchdog, a hardware timer on the five large dosing pumps, and an input guard against wrong
  battery voltage
- three new simulated cases, 88 in all, and six new part faults: 121 of 123 end safely in simulation

Changed
- **don't drill the eight driver board holes on sheet 160 yet**, because SB-1 replaces the two boards they were for. Sheets 160, 301, 302 and
  303 are now revision C
- estimated cost is now about $6,810 each at 1,000 units and $17,390 for one prototype, and six crop kits are about $2,460 at volume
- parts list, requirements, diagrams, hazard study and controller program match the new boards. The 3D model and pictures are unchanged, so
  they don't show the new boards yet

Known limits
- the circuits are schematics only: nothing has been laid out, built or programmed, and an electronics engineer should review them first
- the output chip ITS716G and its second source BTS716G are on back order until mid 2027
- nothing has been built or run on hardware, and the controller program has only run in simulation
- strength figures are hand calculations
- no seller has quoted
- the sizes of the motor valves are assumed: measure the real parts first
- the wiring needs review by a qualified person

## 3.0.0, 22 December 2026

First full release of the Version 3 design, with build drawings.

Added
- 85 build drawings as one PDF, with every sheet as SVG and every drawn part as STEP, in `v3/drawings/`
- a part number or a drawing for every line of the parts list
- a list of 16 things to measure on real parts before cutting, in [`v3/README.md`](v3/README.md#measure-before-cutting)
- calculations for the shelves, the push test, and the joints and handles at the real weight
- a script that compares sizes, weights, part counts and cost between all files

Changed
- the 3D model has stiffer shelves, a steel plate low in the base, places for the probe boxes, and a new control box layout, with 13 new
  pictures
- calculated mass is now 161.5 kg empty and 220.9 kg full, and the machine tips only past 20.0 degrees
- estimated cost is now about $6,690 each at 1,000 units and $17,330 for one prototype, up from $6,540 and $16,100, because the finished
  model showed parts that were missing from the list
- parts list, requirements, diagrams and hazard study now match the model

Known limits
- nothing has been built or run on hardware, and the controller program has only run in simulation
- strength figures are hand calculations
- no seller has quoted
- the sizes of the motor valves and the holes for the driver boards are assumed: measure the real parts first
- the circuits of our own boards are not designed
- the wiring needs review by a qualified person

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

## 1.0.0, 22 December 2026

The original machine, PR-02. Its files stay in the main folders. [This is the repository as it was](https://github.com/kfost-source/nutrient-dosing-machine/tree/60a69491a74221d244316ca855be12d0e9bd1692)
before Version 3 was added.

Version 2 was a design study. It is not published here, and its best parts went into Version 3.
