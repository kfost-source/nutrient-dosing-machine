# Version 3 dosing bench test plan

Written 24 December 2026, updated 27 December 2026. Nothing has been bought, built or measured.

Build the rig in three stages, for about $2,900 in parts before shipping, tax and import duty. Stage 1 costs about $620 and answers the biggest question first: can the dosing pumps hold 2%? Buy stage 2 only after stage 1 passes. Most of the parts can move into the prototype later.

**The dosing pumps were changed on 27 December 2026.** The design counts on 300 mL a minute from each stock pump. The first choice, the Kamoer KCM-B163, reaches that only at its top speed. The KCM-B253 has the same body and motor with a wider tube, so it turns less than half as fast. The acid pump had the same problem and changes the same way.

| Pump | Tube, mm | mL a turn | Turns a minute for the design flow | Same, tube worn 18% |
| --- | --- | --- | --- | --- |
| Stock, before: KCM-B163 | 3.2 x 6.4 | 0.53 | 562 | 686 |
| Stock, now: KCM-B253 | 4.8 x 8.0 | 1.20 | 250 | 305 |
| Acid, before: KCM-B146 | 1.6 x 4.8 | 0.11 | 553 | 674 |
| Acid, now: KCM-B196 | 2.4 x 5.6 | 0.23 | 256 | 312 |

Kamoer recommends running these pumps at 400 turns a minute ([catalog, page 14](https://robu-prod-media.s3.ap-south-1.amazonaws.com/products/attachments/U5pVXxrdhdB5VvOF7GuftOKIBpfSOe6Y2sKSnZbQ.pdf)). Only the new pumps stay below that with a worn tube. The largest dose takes 79 s, or 96 s with a worn tube, and the pump board stops at 150 s. All 115 simulated cases pass with them.

These figures come from the maker’s tables, and nobody has measured a pump yet. A [seller’s manual](https://manuals.plus/ae/1005004607992242) gives about 6% less for the KCM-B253. Test 1 sets the exact mL a turn.

## Tests and pass limits

Ten tests cover the dosing system. Codes such as DOS-01 are the machine’s own requirements. Limits marked “program” come from what the controller program expects, and limits marked “plan” were chosen here.

| Test | Stage | Passes when | Limit from |
| --- | --- | --- | --- |
| 1. Stock dose size | 1 | In 20 repeats, average error plus 3.62 times the spread (standard deviation) is 2% or less | DOS-01, DOS-02 |
| 2. Stock pump speed | 1 | 300 mL/min or more at 330 turns a minute, with a new tube | Program: 300 mL/min at 400 turns or fewer with an 18% worn tube |
| 3. Acid dose size | 1 | Within 0.1 mL up to 3 mL, within 3% above that; 0.1 g or less drips in 30 min at rest | DOS-03, DOS-24; drip limit: plan |
| 4. Clear mix | 1 | No cloud, crystals or sediment after 24 h at triple strength | DOS-06; 24 h: plan |
| 5. Tank scale | 2 | Within 6 g of the bench scale while the mixing pump runs | Program |
| 6. Mixing | 2 | Strength 60 s after a dose is within 1.5% of its value after 5 min | Program |
| 7. Acid step | 2 | Acid within 3% of plan; tank pH within 0.3 of the calculated pH after 5 min of air | DOS-24, program |
| 8. Delivery | 3 | Tank share within 5% of the planned third, dilution water within 3%, outlet pH reads 5.1 or higher | DOS-13, DOS-18 |
| 9. Rinse | 3 | After 10 s of plain water, outlet strength is within 0.15 mS/cm of plain water | Program rinse time; limit: plan |
| 10. Crop valves | 3 | Open within 8 s, close by themselves after a power cut, no drip in 10 min | Program; drip limit: plan |

- **Why 3.62.** It is the statistical factor for 20 repeats. It gives 95% confidence that 99% of all doses stay inside the limit, if the errors spread evenly around their average.
- **Why pH 5.1.** The requirement is 5.0, and the [pH probe](https://www.seeedstudio.com/RS485-pH-Sensor-S-pH-01B-p-4632.html) can be off by 0.1.
- **Test 5 may fail.** The tank scale’s rated error is 0.02% of 50 kg, or 10 g. A 52 mL dose weighs about 55 g, so this scale cannot confirm 2% on small doses. The pumps have to be accurate on their own.

## Shopping list

Prices are for one US buyer, in dollars. Linked prices were read on seller pages, some of them saved copies up to three months old. “List” means the Version 3 parts list, and “est.” is an estimate without a seller. Check stock before ordering.

### Stage 1: pumps and jars, about $620

| Part | Qty | Total |
| --- | --- | --- |
| Stock pump, Kamoer KCM-B253 (4.8 x 8.0 mm BPT tube, 3 rollers), 24 V stepper | 1 | 65 est. |
| Acid pump, Kamoer KCM-B196 (2.4 x 5.6 mm BPT tube, 6 rollers), 24 V stepper | 1 | 65 est. |
| Stepper driver [DM542T](https://www.omc-stepperonline.com/digital-stepper-driver-1-0-4-2a-20-50vdc-for-nema-17-23-24-stepper-motor-dm542t) | 2 | 39 |
| [Arduino Mega 2560](https://www.sparkfun.com/products/11061) | 1 | 50 |
| Closed 24 V, 5 A adapter [Mean Well GST120A24-P1M](https://www.masterelectronics.com/en/mean-well/gst120a24p1m-48209405.html) | 1 | 45 |
| [Bench scale, 2,000 g x 0.01 g](https://ussolid.com/u-s-solid-2000g-x-0-01-g-lab-scale-0-01-g-digital-analytical-balance.html) | 1 | 86 |
| Dosing check valve, U.S. Plastic 64100 | 2 | 4 list |
| Stop button, 24 V relay, fuses, wire | 1 set | 45 est. |
| Plywood, deep tray, tubing, eight 1 L jars, cups | 1 set | 60 est. |
| Ground-fault (GFCI) adapter, goggles, gloves, face shield | 1 set | 45 est. |
| [Calcium nitrate](https://customhydronutrients.com/collections/calcium-nitrate), 1 lb | 1 | 7 |
| [Potassium nitrate](https://customhydronutrients.com/products/potassium-nitrate-1-lb), 1 lb | 1 | 8 |
| [Monopotassium phosphate](https://greenwaybiotech.com/products/monopotassium-phosphate), 1 lb | 1 | 30 |
| [Iron DTPA 11%](https://customhydronutrients.com/collections/water-soluble-trace-nutrients), 1 lb | 1 | 24 |
| Epsom salt | 1 | 6 est. |
| [Potassium bicarbonate](https://homebrewing.org/products/potassium-bicarbonate-1-pound), 1 lb | 1 | 13 |
| [1 N sulfuric acid](https://zoro.com/labchem-chemical-h2so4-10-normal-1-liter-lc257702/i/G105922051), ready mixed, 1 L | 1 | 25 |

### Stage 2: mixing tank, about $1,010

| Part | Qty | Total |
| --- | --- | --- |
| Two more stock pumps with drivers and check valves | 2 | 173 est. |
| [6 gal tank](https://barndoorag.com/ace-roto-mold-6-gallon-rectangle-flat-bottom-tank-sp0006-5n), Ace Roto-Mold SP0006 | 1 | 72 |
| 50 kg scale cell, [Zemic L6D-C3](https://www.ebay.com/itm/123726362190), with shipping | 1 | 76 |
| Scale chip board, Adafruit 4538 | 1 | 7 est. |
| Mixing pump, [SHURflo 2088-474-144](https://www.freshwatersystems.com/products/shurflo-2088-474-144-delivery-pump-3-0-gpm-45-psi-24v-1-2-mpt) | 1 | 80 |
| [Speed knob for the pump](https://www.ebay.com/itm/263711678610), 12 to 40 V, 10 A | 1 | 10 |
| Mixing jet, [46550-1/4-PP](https://portal.spray.com/en-us/products/46550-1-4-pp) | 1 | 25 list |
| [pH probe](https://www.seeedstudio.com/RS485-pH-Sensor-S-pH-01B-p-4632.html) and [EC probe](https://www.seeedstudio.com/EC-RS485-p-4848.html), Seeed RS-485 | 1 each | 278 |
| [RS-485 board](https://www.sparkfun.com/sparkfun-transceiver-breakout-rs-485.html) | 1 | 13 |
| Hand pH and EC meter, [Apera PC60](https://jjstech.com/ap-pc60.html), with pH 4 and 7 buffers | 1 | 180 |
| 1.41 mS/cm standard solution | 1 | 15 est. |
| Air pump and stone | 1 | 20 est. |
| Scale plate, hose, fittings | 1 set | 60 est. |

### Stage 3: delivery and rinsing, about $1,270

| Part | Qty | Total |
| --- | --- | --- |
| Water pump, same SHURflo, with speed knob | 1 | 91 |
| Flow meter, [Gems FT-110 173934-C](https://www.zoro.com/gems-sensors-flow-rate-sensor-turbine-4-gpm-max-ft-110-173934-c/i/G2566374/) | 2 | 366 |
| Blending mixer, [Koflo 3/8-40C-4-6-2](https://www.novatech-usa.com/KOF-3-8-40C-4-6-2) | 1 | 94 |
| Second pH probe and EC probe | 1 each | 278 |
| Crop valve, [U.S. Solid 1/2 in, 2 wire, closes itself](https://ussolid.com/u-s-solid-motorized-ball-valve-1-2-stainless-steel-electrical-ball-valve-with-full-port-9-24-v-ac-dc-2-wire-auto-return.html) | 3 | 107 |
| Relay board for the valves | 1 | 12 est. |
| Pump for pH up, Boxer 9QX with stepper, 0.5 mm tube and 3 rollers, with driver and check valve | 1 | 182 est. |
| Second 24 V adapter | 1 | 45 |
| Hose check valve, John Guest 1/2SCV | 2 | 23 list |
| Buckets, hose, fittings | 1 set | 70 est. |

The parts list gives $108 for each flow meter. The one price found now is $183, so look for a second seller. The two fast safety valves, $172 each, are left out, and hand valves stand in for them.

## Safety

Water comes first: every pump and hose runs a full session on plain water before any salt or acid goes in.

- **Acid can burn.** A [safety sheet for 1 N sulfuric acid](https://neutronco.com/wp-content/uploads/2020/10/14600.sulfuric-1N-1.pdf) lists severe skin burns and eye damage. Wear goggles, a face shield, gloves and long sleeves. Work beside running water, with someone else at home.
- **If acid touches you,** rinse at once with plenty of water, take off wet clothing, and call Poison Control at 1-800-222-1222. For eyes, keep rinsing while you call.
- **Buy the acid ready mixed.** Do not dilute strong acid for this test. When acid and water meet, acid goes into the water.
- **Never mix acid with bleach or any chlorine cleaner.** They make a poisonous gas.
- **Keep A away from B and C** until each is diluted in the tank. Keep acid and pH up in separate trays.
- **Keep mains power dry.** Use only closed adapters, above and away from the water, on a ground-fault outlet. Everything on the board runs on 24 V.
- **The stop button cuts the 24 V itself.** Test it at the start of every session.
- **Stay with the rig whenever it runs.** The rig has none of the machine’s leak and overflow protection.
- **Label every bottle, and keep children and pets out.** Nobody drinks from the rig, and its cups never go back to the kitchen.
- **Waste.** Use leftover feed on plants at normal strength. Ask the local water utility before pouring stock or acid down a drain.

## Build and set up

A small program runs the rig from a laptop, because the machine’s own circuit boards do not exist yet. It runs one pump at a time, counts motor steps, and logs the scale, probes and flow meters. It passed 15 checks on a simulated Arduino, never on a real one.

The program (`bench_rig.ino`) and the results workbook (`bench_results.xlsx`) are in this folder.

*Diagram: The rig grows from two pumps to the whole dosing path (Bench rig, by stage)*

Bottles A, B, C, acid · acid in its own tray · Stage 1\
Dosing pumps · one at a time, check valves · Stage 1, two more in stage 2\
Mixing tank on its scale · jet, air stone, pH and EC probes · Stage 2\
Mixing pump · back to the tank, or to delivery · Stage 2\
Blending mixer · flow meter on the batch side · Stage 3\
Outlet probes, crop valves · three valves, three buckets · Stage 3\
pH up bottle and pump · only into flowing water · Stage 3\
Water pump · flow meter, then the pH up port · Stage 3\
Plain water buckets · open buckets, never the tap line · Stage 3

1. Screw the pumps, drivers and Arduino to a plywood board. Stand it in a deep tray, with the 24 V parts higher than any liquid.
2. Wire the stop button to a relay that cuts the 24 V to the drivers, water pumps and valves. The relay needs at least 10 A at 24 V DC. Put a 5 A fuse at each adapter.
3. Wire the button’s second contact from Arduino pin 4 to ground. It must be closed while the button is up.
4. Set every driver to 5 V signals, 1,600 steps a turn and the lowest current, 1.0 A. Raise it one step if a motor stalls, and note it. The machine’s own board will allow 1.2 A for the Kamoer pumps and 1.0 A for the Boxer pump, the makers’ figures.
5. Open `bench_rig.ino` in the free Arduino IDE, choose “Mega 2560” and upload it. In the Serial Monitor, choose 115200 baud and “Newline”, then type `?`.
6. Fit a check valve at the end of each dosing tube, and fill the tubes before any test.
7. In stage 3, power each water pump from its own adapter, and join the two 0 V wires. Connect the water pumps to the speed knobs, not to the Arduino.

| Part | Arduino pins |
| --- | --- |
| Pump A, B, C, acid (D), pH up (U): step | 22, 24, 26, 28, 30 |
| Same pumps: direction | 23, 25, 27, 29, 31 |
| Crop valves 1, 2, 3, through the relay board | 40, 41, 42 |
| Water meter, batch meter | 2, 3 |
| Scale board, powered from 5 V: SDA, SCL | 20, 21 |
| RS-485 board, powered from 3.3 V: receive, send, direction | 19, 18, 17 |

**Probe addresses.** New probes all answer at address 1. Connect one at a time and use `addr 1 3`, then switch its power off and on. Use 1 and 2 for outlet pH and EC, and 3 and 4 for tank pH and EC.

## Test steps

The results workbook has a place for every number below. It works out the averages, spread and pass or fail.

### Stage 1, with water

**Test 1, stock dose size**

1. Fill the tube, then type `A 100`. Weigh what comes out, on the bench scale. Water weighs 0.998 g per mL at 21 °C.
2. Correct the pump with `cal A 100` and the mL you measured. Repeat until it is within 0.5%.
3. Give 20 doses each of 52, 100, 260 and 395 mL. These run from the smallest allowed batch to the largest dose the simulation asked for.
4. Repeat the 52 and 395 mL sets three times: with the bottle nearly empty, with water at about 8 °C, and after 100 L has gone through the tube. The 100 L equals about three months of average use and takes about 6 hours at 300 mL a minute. Do not calibrate again between these sets.

**Test 2, stock pump speed.** Type `rpm A 330` and time a 395 mL dose. Divide mL by minutes. Then set 250 turns a minute, the machine’s normal speed, and time it again. Note both, because a slower tube lasts longer.

**Test 3, acid dose size**

1. Calibrate the small pump with 20 mL of water, the same way as pump A.
2. Give 20 doses each of 0.6, 3, 13 and 83 mL. The 0.6 mL dose is the typical small step while the machine measures its water.
3. Leave the filled tube for 30 minutes above a dry cup, with its bottle higher than the outlet. Weigh the cup.

### Stage 1, with salts

**Test 4, clear mix**

1. Mix each stock in 1.9 L of water, which makes about 2 L:
   - A: 259 g calcium nitrate and 4.0 g iron DTPA 11%
   - B: 119 g Epsom salt and 62 g monopotassium phosphate
   - C: 202 g potassium nitrate
2. Find the tap water’s alkalinity in the water company’s report, in mg/L as calcium carbonate.
3. Fill each 1 L jar with 930 mL of tap water. Stir in the acid: 0.055 mL per litre for each mg/L of alkalinity, so 5.5 mL at 100 mg/L.
4. Add 20.7 mL each of A, B and C, in that order, stirring one minute after each. This is the tomato mix, the strongest one.
5. Keep one jar at room temperature, one in a refrigerator used for no food, and one at about 40 °C. Look after 1 hour and 24 hours, against black paper with a light from the side.
6. For comparison, mix 10 mL of undiluted A with 10 mL of undiluted B in a cup. It should turn cloudy, which shows what a failure looks like.

The micronutrient mix is left out here. Repeat one jar with it once the product is chosen.

### Stage 2

**Test 5, tank scale.** Fill the tank to 15 L and start the mixing pump. Type `tare`, add water weighed on the bench scale to a total of about 4 kg, and set it with `span`. Then add 52 g and 395 g of weighed water, ten times each. Average the log for 60 s before and after each one.

**Tests 6 and 7, one full batch.** The example is a 19 L tomato batch at 100 mg/L alkalinity.

1. Calibrate the pH and EC probes against the buffers, the standard solution and the hand meter.
2. Measure the alkalinity: add 1 N acid to 1 L of tap water, 0.1 mL at a time, until the hand meter reads pH 4.5. Each mL used means 50 mg/L.
3. Fill 17.7 L of tap water and start the mixing pump. Below 20 mg/L, stir in 0.1 g of potassium bicarbonate per litre first, which adds 50 mg/L.
4. Add the acid with pump D: 104 mL in this example. This covers 91% of the need of all 57 L that the batch will make. Weigh the acid bottle before and after.
5. Run the air stone for 5 minutes. The tank should read about pH 2.4 in this example, and the workbook calculates it for other waters.
6. Add 393 mL each of A, B and C with their own pumps, waiting 5 minutes after each. Compare the strength at 60 s and at 5 minutes. The tank must end at pH 5.2 or below.
7. Repeat with a 5.4 L batch and a 4 L batch, and check that the probes stay under water. Scale every amount by the batch size.

### Stage 3

**Test 8, delivery**

1. Check both flow meters first. Pump 10 L from the tank through each, and compare the meter with the loss on the tank scale.
2. Start the water at 5.0 L a minute. Then open the batch side at 2.5 L a minute.
3. Run the pH up pump (100 g potassium bicarbonate per litre of stock) at the rate below, only while water flows.
4. Log the whole delivery, about 7 minutes. Divide what left the tank by the total. The goal is one third, so 31.7 to 35.0% passes.

| Water alkalinity | pH up for tomato | Calculated outlet pH |
| --- | --- | --- |
| 30 mg/L | 1.45 mL/min | 5.66 |
| 50 mg/L | 1.18 mL/min | 5.57 |
| 75 mg/L | 0.84 mL/min | 5.48 |
| 100 mg/L | 0.50 mL/min | 5.40 |
| 125 mg/L | 0.17 mL/min | 5.34 |

**Test 9, rinse.** Close the batch side at the end of a delivery and keep plain water running at 7.5 L a minute. Read the outlet strength after 10 s, five times in all.

**Test 10, crop valves.** Time each valve ten times. Give it at least 65 s of power, then press the stop button and check that it closes by itself. Then run the water pump against the three closed valves for 10 minutes, and look for drips into the buckets. The pump’s own switch stops it at 45 psi, so check every hose joint too.

## What the results decide

| If this fails | Do this |
| --- | --- |
| 1. Dose size | Try the six-roller head or a slower speed. If it still fails, choose another pump before the frame is drawn around this one |
| 2. Pump speed | Check the tube and the motor current first. Down to 200 mL a minute the largest dose still fits in 150 s with a worn tube; below that, choose another pump |
| 3. Acid dose | Try a smaller tube, and check the valve for drips |
| 4. Clear mix | Lower the batch strength from 3x to 2x and repeat; more batches a day follow |
| 5. Tank scale | Use a finer cell, or widen the program’s 6 g allowance and rely on calibrated pumps |
| 6. Mixing | Try a different jet or a longer wait |
| 7. Acid step | Check the acid pump and probe calibration first, then the air time |
| 8 or 9. Delivery, rinse | Try the 12-element mixer, or a longer rinse |
| 10. Crop valves | Choose another valve before the valve brackets are cut |

**What this rig cannot show.** It does not test the machine’s own boards or controller program, its safety stops, the level strips, ten years of wear, or pH in the crop tanks over a day. The very fine acid pump is not tried with acid. It is the same Boxer 9QX as the pH up pump in stage 3, so test 8 shows how that model behaves. Ask the maker for a quote while stage 1 runs.

## Where the numbers come from

- Requirements, parts, stock recipe and pH figures: [Version 3 files](../v3/).
- Dose sizes: a rerun of the machine’s simulation, one peak day in each of four waters. Main doses of A, B and C ran up to 395 mL, and the smallest batch was 5.4 L.
- Pump speeds: the makers’ tables. The machine’s program and parts list use the new pumps since 27 December 2026, and all 115 simulated cases were rerun with them.
