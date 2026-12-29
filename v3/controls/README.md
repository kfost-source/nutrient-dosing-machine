# Version 3 controller code, simulated machine and screens
Reworked copy of Version 1's portable core, simulator and screens (MIT license, as the original). Checked in simulation only. It has never run on a real board.
- core/ndm3_core.h: the controller. Portable C++11, no heap. Also holds OutletStop, the separate outlet check, and WaterStop, the limit on house water. Both are meant for the processor on safety board OS-1, each with its own relay.
- sim/plant.h: simulated machine: volumes, flows, scale, simple carbonate and phosphate chemistry, faults. Flows and stock strengths are design estimates.
- boards/: the programs of our own circuit boards, with their own README and 65 tests, and in boards/chip the finished programs for their chips with 34 tests on a simulated chip. Every case below runs through them.
- sim/sim.cpp: 118 test lines. S, F and R are Version 1's 22 cases; its one random double-fault case is now four sets of 40. N cases are new. Z cases cover the crop-zone kits. W cases cover the water stop. B cases break a board or its cable. U cases are the first start. Results in sim/results.csv.
- firmware/: the programs of the prototype's two bought controllers, with their own README, wiring and 22 test cases on a PC. Also the diary: more than two years of deliveries, alarms and readings in the controller's memory.
- firmware/plc1/: the same program for our own controller PLC-1, with a finished file to load and 16 tests of the finished machine code on a simulated chip, with the whole simulated machine behind it.
- update/: signed updates of the screen computer and the main controller, 22 checks on a PC.
- TOOLS.md: the free tools and versions used.
- sim/live.cpp, hmi/server.py, hmi/index.html: the screens, on the simulated machine or, with --serial, on the real controller.
Run the tests: cd sim; g++ -std=c++11 -O2 -Wall -Wno-misleading-indentation -I../core sim.cpp -o sim -pthread; ./sim
Run the screens: cd hmi; python3 server.py --sim, then open http://localhost:8080
Not done: a first build with the real Arduino tools, a first run on real chips, a first PLC-1 board.
Process: weigh in water, titrate it with the machine's own acid, add acid to 91% of the need, air, A, B, C each by weight and EC, check strength (a weak batch gets more A, B and C together, EC stock for the last 3% at most), blend with plain water on the way out, test both valves, rinse.
Crop areas, strengths and tank sizes now follow the 40 m2 crop plan. The first run used Version 1 areas and small tanks by mistake; all cases were rerun.
First start (screen page Set up, 22 December 2026): a new machine makes nothing until seven steps are done: scales set with a known weight, small water tank, level strips set with 4 L of plain water in each stock tank, probes in the cups, pumps and tubes (every pump runs and is weighed, about an hour by itself), the house's water measured with the machine's own acid, and the safety test. The machine does about 1.3 h of it by itself in the simulation. The same page fills the tube of a new pump and sets a new scale or strip board. It also sends 10 L of plain water through one outlet to test hose, valve and meter. Outlets are switched on and off on the Recipes page, and an outlet without a kit can be given one batch from the Overview page.
Limits a person cannot switch off from the screen: one dosing pump at a time; stock and acid only into moving batch water; pH up only into flowing plain water; no concentrate without plain water; one light on at a time; crop stop limits; daily limit per zone; calibration at least every 30 days.
Stock packs: v3_stock_packs.csv gives the grams. One pack gets 1.9 L of water and makes 2.0 L of stock, because the salts take up room. With 2.0 L of water the stock came out 4 to 5% weak.
Wand: tank A is refused above about 45 mg/L alkalinity (0.9 meq/L), because PHREEQC shows chalk forming there. B and C are allowed on any accepted water by calculation; a jar test must confirm it.
After the design review (22 December 2026): N-27 to N-37.
Fine acid: a second small acid pump adds up to the last 9% of the acid to the flowing plain water, only above about 85 mg/L, where no pH up is used. It holds the outlet at pH 5.2 or above. It works only if the outlet pH probe agrees within 0.20 with the pH calculated for that mix, because it steers by the same probe that stops a bad delivery. Without that rule a probe reading 0.4 high let 106 L out below pH 4.95 in simulation.
Other new rules: acid bottle weight watched all the time, air through stock tanks for 15 min and 5 min rest after a refill, no new batch when the box is above 49 C or the water below 3 C, days left for each stock.

After the hazard study (22 December 2026): H-01 to H-09, and hazard/sweep.cpp breaks 148 things one at a time.
pH plan: each delivery now gets only as much pH up as its crop's goal needs, or fine acid, never both. The old fixed pH up overshot in soft water by up to 0.9 pH (PHREEQC). Cucumber is mixed at 1.5x instead of 3x, so more of its water has been aired and can take all its acid. It costs one extra batch a day.
The simulated water chemistry is now fitted to PHREEQC. Before, it settled about 0.3 pH too high on average, so the crop tank pH figures reported before this date were too pessimistic for hard water.
Crop, drain, mixing-loop and wand valves are motor ball valves (V-01 to V-05): 3 to 7 s to move, and they need a minute of power before they can close themselves. The program waits 9 s before any liquid moves, keeps the last valve powered until it can close, and remembers over a power cut which one was open. The batch pump waits for the mixing loop, and the wand gives water about 8 s after it is started. SV-01, CV-01 and FV-01 stay the fast kind, because each of them stops a danger. PT-01 is a plain pressure switch now. With the old program this valve failed 44 of the 80 cases.
The monthly safety test stops new batches when it is a week late: the owner's choice, 22 December 2026.
Self-tests after every delivery: both zone shutoffs, the outlet stop relay K4 and the house shutoff SV-S. Monthly test by a person: high switch, tray sensor, stop button (Calibrate page).
Also new: H-10 to H-13. Cleaning cycle (wash, soak, four rinses, always to the drain, and a power cut in the middle still ends in rinsing), 8 L flush after three idle days, and a check number on the recipes.
Water stop, new with the circuits of the own boards (W-01 to W-03): relay K5 cuts both house valves when the tray is wet, after 90 L without a pause, or after 30 minutes. A refill is 17 L in 2 minutes at 8 L/min; with a tap of 4 to 5 L/min it reaches 72 L in 18 minutes, because water also leaves while it fills. The house supply must give at least 5 L/min: at 4 L/min, 10 of the 85 older cases fail and at 3 L/min 45.
Screen code: 4 to 8 digits, chosen by the owner at first use, stored as a salted hash in hmi/screen_code.json, locked again after 10 minutes, one minute of waiting after five wrong tries. To reset a forgotten code on the prototype, delete that file on the screen computer.

With the board programs (22 December 2026): B-01 to B-14 and V-06, and one new alarm, "A circuit board does not answer", that names the board. While a board is silent its last good readings stay in use, no new batch starts, and without the pumps, the scales or the water tank's level the batch is held. No water comes in while nobody sees the water tank's level.
Found by these cases and corrected in ndm3_core.h: when the stop button was pressed about a minute after a crop valve got power, the valve could close by itself, be opened a little again for a few seconds and then stay half open. The next delivery would have sent about half its water, 29 L in the simulation, to the wrong crop. It was in every version up to 3.4.0. A ball valve that lost its power early now always gets the full 65 s again (V-06).
The two scales share one converter, so each weight is up to 1.6 s old. All cases pass with that delay; board WB-1 stays as it is.
Relay K4 now has power only during a delivery, a drain run or a test, not all the time.

Found while the building guide was planned, wrong in versions 3.0.0 to 3.6.0 and corrected here (U-01 to U-08):
- A new machine could never start. Stock water was refused until the water had been measured, the water was measured only in a batch, and a batch needs stock. There was also no screen to set the scales or the level strips or to fill the tubes of the pumps.
- A new machine counted as calibrated and tested. Now it asks for both first.
- A power cut made it forget the calibration of the pH probes, the dates of calibration, safety test and cleaning, crops that were blocked by an alarm, and recipe changes. All of these are kept now. The test U-05 fails with the old code.
- Its clock started again after 49.7 days without a power cut, so an overdue safety test would have looked fresh. It now counts seconds.
- A stock tank that was emptied and rinsed read like a broken level strip, so it could not be refilled with the wand. It now reads zero.
- The EC probes could not be calibrated, although alarms asked for it. They can now, in one solution.
- Stock tanks can be pumped out by the first start only while they hold plain water, so A and B never meet undiluted.

Found by joining all parts for the real controller, wrong in every version up to 3.7.0 and corrected here (firmware cases L-01 to L-19):
- The program for the probes asked for the wrong value and would have read the temperature as pH.
- The EC stock and pH up bottles had no level reading at all. The machine now counts what it takes out, and the page Fill and clean has a button for each full bottle.
- After a delivery the crop tank's level was compared with a reading that could be five minutes old, which could have raised a false alarm. The kits now measure when asked, before and after, and do not water meanwhile.
- A wet tray also raised a false "outlet check" alarm, and three lost answers from an outlet probe stopped a delivery.
- Later safety board OS-1 could be reset by a message only. It now has a wire of its own from the reset button, and no message can reset it.
- A dead output module or a failed memory is now named on the screen, and nothing runs with either.

Found by the diary's power cut test, wrong in every version up to 3.9.0 and corrected here (N-38, L-09, L-10):
- After a power cut or a stop, the strong rest of the old batch stayed in the outlet pipe. If the next crop wanted a weaker solution, the outlet check stopped that delivery and waited for a person, although nothing was broken. The check did its job; the machine now rinses that pipe with ten seconds of plain water to the drain first, about a litre. The new case fails with the old code.
- A pump for EC stock that never stops spoiled the measurement of the plain water in a batch that was then thrown away. The machine kept that wrong number, took a healthy crop for a weak one and sent it a stronger mix, up to 114% in the simulation. It now uses only the number of the last good batch, and the same fault ends at 104%. Until now the needless stop above had hidden this.

Fan alarm of the control box, 26 December 2026 (N-39 to N-41, L-22): the fan has no alarm of its own, so the program compares the air at the top controller (TT-P) with the air the fan takes in (TT-R). More than 10 C apart for ten minutes gives "Control box fan or filter". Above 49 C no new batch starts, above 55 C the red light and the horn ask to switch off. Places and numbers: ../calcs/strength-and-heat/fan-alarm.md. Board PLC-1 has a plug for TT-R since its revision D.

Found on 27 December 2026 while the watchdogs were added to the monthly safety test, wrong in every version before (H-14, H-15):
- **After a stop the machine could not have been started again.** After an emergency stop, a leak or just after switching on, the program held back its pulse for good. Without the pulse both watchdog relays stay open, and safety relay SR-1 cannot be switched on again by the Reset button. The simulated machine had no SR-1 in it, so no test could show it. Now it has one. The pulse now rests for 3 seconds, or as long as the drip tray is wet, and then returns; pumps and valves still get no power until a person presses Reset.
- After switching on, the message "Emergency stop pressed" is normal: SR-1 always waits for a person. Wait 5 seconds, then press Reset.
- The monthly safety test has a fourth step that runs by itself: the program holds back its pulse for 2 seconds and the power must go off. On PLC-1 with OS-1 each of the two watchdog relays reports by itself, so one welded relay is found. In the prototype the test shows only that SR-1 drops, so one welded contact can stay hidden while the other still works.

Notice for weak stock, 27 December 2026 (N-31, N-42), from checking the design review again: a batch that is 3 to 12% weak is filled up with more A, B and C. The program counted these batches but told nobody, so a badly dissolved pack or a drifting EC probe stayed hidden. Three such batches in a row now give "Batches keep needing a top-up". It stops nothing, and it goes away by itself after a batch that needs no top-up. In the hazard run it now shows three faults that were hidden before: stock 6% weak, tank A alone 15% weak, and the tank EC probe reading 5% low. PROGRAM is 13.
