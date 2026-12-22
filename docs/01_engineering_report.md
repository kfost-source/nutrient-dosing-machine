# PR-02 engineering report

As of 22 December 2026. Revision A, for review.

PR-02 is designed far enough to review and to build one prototype. It is not ready to sell. It meets the doorway width, tilt, tray, power and batch-time limits on paper. It misses the 60 kg mass target, one impact safety factor and the fruit goal. Nothing in this report has been tested on a physical machine, and no certification is claimed.

Labels used here: **measured** means read from the CAD model, **calculated** means a hand or code calculation, **simulated** means the controller code ran against a computer model, **sourced** means a page was opened, and **assumed** means engineering judgment.

## What does not meet the target

| Item | Target | Result | What to do |
|---|---|---|---|
| Dry mass | 60 kg | 105.5 kg (calculated) | Two people or a ramp for transport. An aluminum extrusion frame and lighter skins are the first options |
| 10 mm threshold at 0.8 m/s, full | Safety factor 3 | 2.4 (calculated) | Move the full machine below 0.72 m/s, or drain it first. A thicker front rail fixes it |
| Fruit for four people | 2 servings a day each | 0.28 (calculated) | About 115 m² of strawberries would be needed. Fruit trees or bought fruit are more realistic |
| Vegetables for four people | 3 servings a day each | 2.9 at good yields, 1.4 at half yield | Measure one full season |
| Panel temperature | Below 50 °C | 49 °C in a 40 °C room (calculated) | No margin. Keep the room below 35 °C and out of direct sun, or add cooling |
| Humidity | 95 % | Dosing pump motors are rated to 80 % | They sit in dry boxes. The climate test decides |
| Stock tank life | As long as possible | 5.0 average days, 1.6 peak days at full recipe strength, filled to the 7.6 L line (calculated) | Refill about every five days, and daily in peak heat |
| Crop tanks alone for 24 h | Yes | Covers an average day, not a peak day | Add plain-water make-up at each crop tank |
| Part numbers | All resolved | 23 of 63 parts-list lines are unresolved | Buy samples and close them before a prototype order |
| Jammed-open water inlet | No overflow | The switch removes valve power, but cannot close a jammed valve | Fit a second shutoff at the supply |

## Size of the machine

| Quantity | Value | Kind |
|---|---|---|
| Length x width x height | 999.5 x 609 x 1000.5 mm (39.4 x 24.0 x 39.4 in) | measured |
| Full mass | 153.8 kg | calculated |
| Smallest tilt angle before tipping, full | 19.7° (limit 15°) | calculated |
| Drip tray | 28.6 L against 25.0 L needed | calculated |
| Outlets | 8 crop zones, 6 in use, plus 1 drain | measured |
| Average power | 32 W on an average day, 43 W on a peak day | calculated |
| Most power at one time | 147 W from a 221 W supply | calculated |
| Batch | 19 L of double or triple strength in 22.4 min | calculated |
| Peak day | 14 batches with the full recipes | simulated |

**Width tolerance.** The nominal margin to 610 mm is only 1 mm. The frame is allowed ±0.8 mm by ISO 2768-m, and the skins and tray handle add about ±0.8 mm. The worst case is therefore 610.6 mm, slightly over the 24 in limit. A common 28 in door still has room. If a true 24 in opening matters, shorten the tray handle by 5 mm.

**Tank fit.** Rotomolded tanks vary by about ±2 % (assumed). Measure the real tanks before cutting the cradle.

## Food from 40 m²

| Zone | Crop | Area m² | g per person per day |
|---|---|---|---|
| 1 | Lettuce, spinach and other greens | 7 | 97 |
| 2 | Basil and sage | 1 | 7 |
| 3 | Tomato | 8 | 111 |
| 4 | Pepper | 5 | 36 |
| 5 | Cucumber | 3 | 38 |
| 6 | Strawberry | 16 | 42 |

The total is 331 g per person per day at good yields and 166 g at half yield (calculated from assumed yields). It supplies about 102 % of the daily value of vitamin C, 122 % of vitamin K, 61 % of vitamin A, 46 % of folate, 19 % of fiber and 15 % of potassium. It is not a complete diet. The daily values come from FDA. The nutrient content per 100 g and the yields are approximate values from general knowledge and still need a source check.

Water use is 200 L on an average day and 640 L on a hot peak day (assumed 5 and 16 L/m²).

## How it makes a batch

1. Fill the mixing tank with 19 L of water and check the water.
2. Dose concentrate A, mix, dose B, mix, then dose C for fruiting crops. A and B never meet undiluted, because together they form gypsum (saturation index +1.44, calculated with PHREEQC).
3. Compare the measured EC with the EC expected from the metered doses and from the drop in the stock tanks. All three must agree.
4. Adjust pH with small doses of acid or base. Two pH probes must agree within 0.30.
5. Send the batch to one crop tank, where plain water brings it to final strength.
6. Rinse the lines.

EC trim tops up nutrient strength, and plain water lowers it. EC does not show which nutrient is missing. A laboratory test of the solution every two weeks closes that gap.

Tomato is mixed at double strength and all others at triple strength, so that gypsum stays dissolved.

## Controller

The Arduino Opta RS485 with three expansion modules replaces the EZLogix PLC. The scores are engineering judgment.

| | Arduino Opta | P1AM-200 | CLICK PLUS |
|---|---|---|---|
| Weighted score out of 10 | 7.85 | 7.45 | 7.10 |
| Open programming tools | Arduino IDE, PLC IDE, OpenPLC target | Arduino IDE, CircuitPython | Free but closed, Windows only |
| Reason to pick it | Smallest set, serial bus and Ethernet on board | Sound fallback | Long supply life |

The screen is a separate 10.1 inch computer. It can only send requests, and the controller checks each one. The machine keeps working without the screen, a network or any cloud service.

## Safety and faults

The emergency stop, watchdog relay and high-level switch are hard-wired. They act even if the program has stopped.

The controller code passed 22 of 22 simulated cases, including every fault in the prompt, 60 runs with two random faults at once, and a peak day with all eight outlets. These are simulations, not physical tests. The results are in the *Simulated faults* sheet of the engineering data file, and the failure analysis has 22 entries.

Still unproven in the controller program:

- The version for the real controller was checked only for syntax, against stand-in libraries. It has not been compiled with the Arduino tools or run on hardware.
- The flow meters pulse 279 times a second. Counting them in software may be too slow, so they may need to move to fast inputs.
- Pump calibration values are constants in the program. A calibration screen is not built.
- The recipe screen changes only the pH goal. Other recipe values are edited in the program.
- One restart test is missing on hardware: the safety relay must reset only when the button is released.

## Cost

| Units | Estimated cost each |
|---|---|
| 1 | $16,264 |
| 100 | $9,530 |
| 1,000 | $7,455 |

Material for one machine is $9,397. The volume discounts and labor hours are assumed. Tooling, certification, engineering, warranty and profit are not included. The six crop-zone kits (about $260 each, estimate) are also separate.

## How exact the parts are

The model has 832 parts. Custom parts are modeled to be made. Parts taken from the PR-01 CAD files or built from published dimensions are close replicas. The rest, graded C in the *Tags* sheet, have the right size and connection points but a simplified shape. That includes many fittings, probes, check valves, casters and the beacon. They are not exact replicas.

Hinge and latch holes and the fixing holes of the small pump box are not cut in the model yet. The strength figures are hand calculations, not a finite element study.

## The 13 problems found in PR-01

| No. | Problem | How PR-02 closes it |
|---|---|---|
| 1 | Pump is 115 VAC in CAD, 12 VDC in the wiring | One 24 VDC pump everywhere |
| 2 | Gravity feed is below the valve minimum pressure | Seven metering pumps move the concentrates |
| 3 | Acid attacks the valve bodies | Concentrates touch only chosen plastics and rubber. Soak test needed |
| 4 | 24 V supply too small | 147 W load on a 221 W supply |
| 5 | Air pump relay switches the neutral | No mains wiring in the machine |
| 6 | Protection in the negative lead | Breaker and fuse in the positive lead |
| 7 | Ground wire is blue | Green and yellow |
| 8 | No disconnect | Breaker used as the disconnect |
| 9 | Emergency stop on no wiring sheet | Two-channel hard-wired chain |
| 10 | pH and EC boards unwired, no flow or leak sensing | All sensors wired and tagged |
| 11 | Tag counts disagree | One tag list, checked against the CAD |
| 12 | Tubes, wires and handles missing | Modeled |
| 13 | Plywood frame | Welded stainless frame |

## Pictures: what looked artificial and how it was fixed

![Front, with the wet side behind a clear door](img/front34.jpg)

![In a greenhouse](img/greenhouse.jpg)

![Control panel, open](img/open_panel.jpg)

![Valve bank with the outlet panel removed](img/valve_bank.jpg)

![Exploded view](img/exploded.jpg)

![Touchscreen with an active alarm. The values are illustrative](img/screen.jpg)

All values on the pictured screen are illustrative.

| What looked artificial | Fix |
|---|---|
| Labels shone like glass | Rougher label finish and less shine |
| Clear panel reflected like a mirror | Corrected the panel material |
| Backdrop too bright, edges lost | Darker backdrop and softer key light |
| Exploded parts overlapped, and some screws floated in the air | New spacing, a darker floor, and screws that move with their parts |
| Door trim overlapped at the corners, camera on the wrong side | Trim rebuilt, camera moved |
| Greenhouse had a flat horizon | Hazy twin-wall panels close the view |
| Floor too clean | Stains and joints added |
| Plants too thin | Denser tomato leaves |
| A wheel was cut off at the picture edge | Camera moved back |

Still artificial: simplified fittings, very clean metal, and little wear. The person in the doorway picture is a plain mannequin for scale.

## Tests needed before any sale

The *Test plan* sheet lists 16 tests with limits. The most important ones are electrical safety by an accredited laboratory, a leak and back-siphon test, dose accuracy, a 14-day hot and humid test, a tilt test, a 90-day chemical soak, a food-safety review of every wetted part, and one growing season.

## Files

| Folder | Contents |
|---|---|
| cad | FreeCAD project, STEP assembly, parameters and build scripts |
| drawings | 36 sheets: flow diagram, wiring, panel layout and custom parts |
| blender, renders | Scenes, textures, pictures and turntable |
| controls | Controller code, simulator and touchscreen |
| docs | Reports, guides and the engineering data file |
| calc, electrical | Calculation scripts and results |

The CAD model is rebuilt from a parameter file by script. The FreeCAD file itself holds finished shapes, so changing a number there does not move the parts.

## Sources

All opened on 22 December 2026. The *Sources* sheet lists the price pages.

- [FDA daily values](https://www.fda.gov/food/nutrition-facts-label/daily-value-nutrition-and-supplement-facts-labels)
- [Oklahoma State University on the 2025 to 2030 dietary guidelines](https://extension.okstate.edu/fact-sheets/the-new-dietary-guidelines-for-americans-2025-2030): 3 vegetable and 2 fruit servings a day
- [Arduino Opta at DigiKey](https://www.digikey.ca/en/products/detail/arduino/AFX00001/17051271)
- [SHURflo pump at Fresh Water Systems](https://www.freshwatersystems.com/products/shurflo-2088-474-144-delivery-pump-3-0-gpm-45-psi-24v-1-2-mpt)
- [CLICK PLUS CPU data sheet](https://cdn.automationdirect.com/static/specs/cutsheet/c2-03cpu_cutsheet.pdf) and [P1AM-200 data sheet](https://cdn.automationdirect.com/static/specs/p1am200specs.pdf)
