# Version 3 controller code, simulated machine and screens
Reworked copy of Version 1's portable core, simulator and screens (MIT license, as the original). Checked in simulation only. It has never run on a real board.
- core/ndm3_core.h: the controller. Portable C++11, no heap. Also holds OutletStop, the separate outlet check, meant for its own small processor and its own power switch.
- sim/plant.h: simulated machine: volumes, flows, scale, simple carbonate and phosphate chemistry, faults. Flows and stock strengths are design estimates.
- sim/sim.cpp: 85 test lines. S, F and R are Version 1's 22 cases; its one random double-fault case is now four sets of 40. N cases are new. Z cases cover the crop-zone kits. Results in sim/results.csv.
- sim/live.cpp, hmi/server.py, hmi/index.html: the screens running on the simulated machine.
Run the tests: cd sim; g++ -std=c++11 -O2 -Wall -Wno-misleading-indentation -I../core sim.cpp -o sim -pthread; ./sim
Run the screens: cd hmi; python3 server.py --sim, then open http://localhost:8080
Not done: the link to a real board, the input and output map, wiring checks, a stored recipe checksum, two years of logs, the 30-day proof test, hardware limits on dose time and water volume.
Process: weigh in water, titrate it with the machine's own acid, add acid to 91% of the need, air, A, B, C each by weight and EC, check strength (a weak batch gets more A, B and C together, EC stock for the last 3% at most), blend with plain water on the way out, test both valves, rinse.
Crop areas, strengths and tank sizes now follow the 40 m2 crop plan. The first run used Version 1 areas and small tanks by mistake; all cases were rerun.
Limits a person cannot switch off from the screen: one dosing pump at a time; stock and acid only into moving batch water; pH up only into flowing plain water; no concentrate without plain water; one light on at a time; crop stop limits; daily limit per zone; calibration at least every 30 days.
Stock packs: v3_stock_packs.csv gives the grams. One pack gets 1.9 L of water and makes 2.0 L of stock, because the salts take up room. With 2.0 L of water the stock came out 4 to 5% weak.
Wand: tank A is refused above about 45 mg/L alkalinity (0.9 meq/L), because PHREEQC shows chalk forming there. B and C are allowed on any accepted water by calculation; a jar test must confirm it.
After the design review (22 December 2026): N-27 to N-37.
Fine acid: a second small acid pump adds up to the last 9% of the acid to the flowing plain water, only above about 85 mg/L, where no pH up is used. It holds the outlet at pH 5.2 or above. It works only if the outlet pH probe agrees within 0.20 with the pH calculated for that mix, because it steers by the same probe that stops a bad delivery. Without that rule a probe reading 0.4 high let 106 L out below pH 4.95 in simulation.
Other new rules: acid bottle weight watched all the time, air through stock tanks for 15 min and 5 min rest after a refill, no new batch when the box is above 50 C or the water below 3 C, days left for each stock.

After the hazard study (22 December 2026): H-01 to H-09, and hazard/sweep.cpp breaks 117 things one at a time.
pH plan: each delivery now gets only as much pH up as its crop's goal needs, or fine acid, never both. The old fixed pH up overshot in soft water by up to 0.9 pH (PHREEQC). Cucumber is mixed at 1.5x instead of 3x, so more of its water has been aired and can take all its acid. It costs one extra batch a day.
The simulated water chemistry is now fitted to PHREEQC. Before, it settled about 0.3 pH too high on average, so the crop tank pH figures reported before this date were too pessimistic for hard water.
Crop, drain, mixing-loop and wand valves are motor ball valves (V-01 to V-05): 3 to 7 s to move, and they need a minute of power before they can close themselves. The program waits 9 s before any liquid moves, keeps the last valve powered until it can close, and remembers over a power cut which one was open. The batch pump waits for the mixing loop, and the wand gives water about 8 s after it is started. SV-01, CV-01 and FV-01 stay the fast kind, because each of them stops a danger. PT-01 is a plain pressure switch now. With the old program this valve failed 44 of the 80 cases.
The monthly safety test stops new batches when it is a week late: the owner's choice, 22 December 2026.
Self-tests after every delivery: both zone shutoffs, the outlet stop relay K4 and the house shutoff SV-S. Monthly test by a person: high switch, tray sensor, stop button (Calibrate page).
Also new: H-10 to H-13. Cleaning cycle (wash, soak, four rinses, always to the drain, and a power cut in the middle still ends in rinsing), 8 L flush after three idle days, and a check number on the recipes.
Screen code: 4 to 8 digits, chosen by the owner at first use, stored as a salted hash in hmi/screen_code.json, locked again after 10 minutes, one minute of waiting after five wrong tries. To reset a forgotten code on the prototype, delete that file on the screen computer.
