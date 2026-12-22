# PR-02 guides: assembly, use, calibration and maintenance

As of 22 December 2026. Draft for the first prototype.

These steps come from the design. Nobody has followed them on a real machine yet, so treat every time and torque as something to confirm. Part tags match the drawings and the parts list.

> **Before you start.** Wear goggles and gloves for every concentrate. Never pour acid and base into the same container. Never mix concentrate A with B or C undiluted. Move the full machine slowly, with two people. Do not lift it by hand: it weighs about 105 kg empty.

## Assembly

1. **Frame.** Weld FR-01 to drawing M-101. Check the diagonals. Clean and passivate the welds.
2. **Casters.** Bolt four casters (CA-01 to CA-04) to the pads with M8 bolts. Lock them.
3. **Shelves and tray.** Fit the tank shelf, tank cradle and cartridge shelf. Slide in the drip tray and check that it comes out freely.
4. **Mixing tank and pump.** Fit TK-M, then P-01 on its rubber mounts. Connect the suction hose with no high points.
5. **Valves and manifold.** Fit the outlet manifold, the eight zone valves and the drain valve. Follow the flow arrow on each body.
6. **Water inlet.** Fit in this order: hose connector, strainer, backflow preventer, flow meter, inlet valve, air gap. Local plumbing rules decide which backflow preventer is allowed.
7. **Dosing pumps.** Fit the pumps in their two dry boxes. Run each tube to its own port on MX-01, with a check valve at the port. Keep A and B tubes apart.
8. **Stock tanks and cartridges.** Fit TK-A, TK-B and TK-C with their shutoff valves. Place the four bottles in their cups. Each neck fits only its own cap.
9. **Panel.** Build the back panel to drawing E-006 and wire it from sheets E-001 to E-005. Use green and yellow wire for the ground only.
10. **Skins and handles.** Fit the panels, doors, windows, handles and lifting eyes last.

**Checks before power**

- [ ] Ground continuity from every metal part to the ground bar
- [ ] No short between plus and minus
- [ ] Breaker and fuse are in the plus lead
- [ ] Emergency stop opens both channels
- [ ] High-level switch opens the inlet valve circuit when lifted by hand
- [ ] All push-fit joints pulled and marked

**First run, water only**

- [ ] Fill to 1.5 times working pressure where possible and hold for 30 minutes without a drip
- [ ] Run one batch of plain water to each outlet
- [ ] Press the emergency stop during a delivery. Every pump and valve must stop
- [ ] Unplug the controller output for the heartbeat. Machine power must drop within 2 seconds

## Place it

- Keep it on a level floor, in shade, below 35 °C.
- Leave 600 mm free at the panel and valve ends.
- Fit a hand shutoff valve on the water supply where you can reach it quickly. This valve is your only protection if the inlet valve jams open.
- Run the drain hose to a waste container or an approved drain, never to a stream.
- Power it from a 24 V battery system through a 10 A fuse at the battery, or from a listed 24 V adapter of 190 W or more.

## Mix the concentrates

Amounts are for 7.6 L (2.0 gal) of finished concentrate, which is the fill line of each tank. Half-fill with warm water, dissolve each salt completely, then top up. These are calculated starting recipes. Have a grower or laboratory check them against your water first.

| Tank | Salt | Grams for 7.6 L |
|---|---|---|
| A (green) | Calcium nitrate, fertilizer grade | 1,345 |
| A | Potassium nitrate | 150 |
| A | Iron chelate, 6 % DTPA | 50, typical value |
| B (blue) | Potassium nitrate | 260 |
| B | Monopotassium phosphate | 335 |
| B | Magnesium sulfate, Epsom salt | 610 |
| B | Micronutrient mix without iron | follow its label for a 200x stock |
| C (orange) | Potassium sulfate | 365 |
| C | Magnesium sulfate, Epsom salt | 335 |

C is used only for fruiting crops. Fill the adjustment bottles with ready-made hydroponic pH down, pH up and EC trim products, diluted as their labels say. Do not use strong industrial acids.

## Daily use

1. Look at the screen. A green bar means the system is running normally.
2. Check the stock levels. At full strength a set of concentrates lasts about five average days, or one and a half very hot days.
3. Look at the plants. The sensors cannot see pests or disease.

**The buttons.** *Acknowledge* clears an alarm after you fix the cause. A held batch then goes to the drain, never to the plants. *Reset* restarts the machine after a critical alarm. After an emergency stop, also press the blue button on the door.

**Changing a recipe.** You can change the pH goal on the Recipes page, from 5.0 to 7.0. Other values are in the program for now.

## When an alarm appears

| Alarm | What to do |
|---|---|
| Emergency stop pressed | Make the machine safe, release the button, press the blue button, then Reset |
| Leak detected | Close the water supply. Empty the tray and find the leak. Then Reset |
| Mixing tank overfull | Close the water supply by hand. Press Reset, and the machine pumps the tank to the drain. Find out why it overfilled before opening the water |
| Valve stuck open | Close the water supply. Inspect the valve |
| Valve stuck closed | Check for a kinked hose, then the valve. Other zones carry on |
| Dosing pump did not deliver | Look for air in the tube, a closed shutoff or a worn pump tube |
| Stock tank low | Refill the tank shown |
| pH probes disagree | Calibrate both probes. The machine adds no acid or base until they agree |
| EC reading is not believable | Clean and check the EC probe |
| Batch too strong | The batch went to the drain. Check the dosing pump calibration |
| Pump running dry | Check the tank outlet and suction hose |
| No water supply | Open the supply and clean the strainer |
| Zone link lost | Check the zone cable. That zone gets a fixed safe schedule |
| pH dose limit reached | Check the bottle strength and probe calibration |
| Daily dose limit reached | Check the zone sensors before raising the limit |
| Low battery | Charge the battery. New batches wait |
| Power was restored | Nothing. The machine drains any batch it is unsure of |
| Controller restarted by watchdog | Reset. If it happens again, replace the controller |

**If the machine has no power and the mixing tank is full,** close the water supply and siphon the tank into a bucket.

## Calibration

| Item | How often | Method | Limit |
|---|---|---|---|
| pH probes, both | Every month | Rinse, then use pH 7.00 and 4.01 buffers. Replace buffers each time | Within 0.10 of each buffer |
| EC probe | Every month | 1.41 mS/cm standard at 25 °C | Within 3 % |
| Dosing pumps, all seven | At start, every 3 months, after a tube change | Run a 100 mL dose into a tared beaker, three times, and weigh it | Within 2 % |
| Flow meters | Every 6 months | Run 10 L into a measured bucket | Within 3 % |
| Level transmitters | Every 6 months | Compare with the tank marks | Within 0.3 L |

The program does not have a calibration screen yet. Probe calibration follows the probe maker's instructions. Pump correction values go into the settings at the top of the controller program.

Two probes can drift together without an alarm. The monthly buffer check is the only protection against that.

## Maintenance

| How often | Task |
|---|---|
| Weekly | Wipe spills, check the tray is dry, refill concentrates |
| Every 2 weeks | Send or test a sample of the solution for each nutrient |
| Monthly | Calibrate pH and EC. Lift the high-level switch and wet the leak sensor to prove both work. Clean the strainer |
| Every 3 months | Test the emergency stop and watchdog. Check pump calibration and tube wear |
| Every 6 months | Change both filters. Check hoses, clamps and casters |
| Yearly | Replace pump tubes and pH probes. Test the backflow preventer |

**Replacing a part.** Press the emergency stop, close the water, and shut the tank valve. Put a tray under the joint. Refit, run plain water, and look for leaks before using concentrate. After changing a dosing pump or its tube, calibrate it.

**Winter storage.** Rinse every line with water, drain the machine, and keep it above freezing. Store the pH probes wet in storage solution.

## Crop zone kit

This kit is specified, not designed in detail. Each zone needs:

- A covered tank of at least 6 L per m² plus 14 L, with an overflow
- Plain-water make-up through a float valve with an air gap
- Level, EC, pH and temperature sensors on an RS-485 node, addresses 10 to 17
- A circulation pump and an air pump
- A hose with a check valve at the machine

Keep the tank inlet above the water line, so solution cannot siphon back.
