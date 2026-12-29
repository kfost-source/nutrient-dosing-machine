# User guide, Nutrient Dosing Machine Version 3

**This machine has only run in a simulation so far.** The steps here are how the design works on paper and on the simulated screen. They must be tried on a real machine before anyone relies on them.

![The machine with its screen](../pictures/layout-3/02-finished-screen-end.jpg)

## What the machine does by itself
It looks at every crop tank. When one needs more, it weighs water into its mixing tank, takes out the hardness with a little acid, adds nutrients A, B and C one after the other by weight, checks strength and pH, and sends the batch to that crop, thinned with plain water on the way. Then it tests its own valves and rinses. You only refill, look, and test once a month.

## Safety first
- **Never mix A and B undiluted**, dry or wet. They form a solid that ruins both.
- **Never pour bleach or anything with chlorine into the machine.** With the acid it makes a poisonous gas.
- **Not for drinking.** Nothing that comes out of the machine, the wand included, is drinking water.
- Goggles and gloves for every bottle change and for cleaner. They are in the care cabinet behind the screen.
- The key of the acid cover and the special key of the crop drums stay with an adult.
- The big red button stops all pumps and valves at once. The crop kits keep watering with what is already in their tanks.
- The plug of the machine has ground-fault protection. Press its test button once a month: it must cut the power. Then press reset. If it does not trip, do not use the machine.
- The main switch does not switch off the power supply under the control box. **Pull the wall plug** before you open or clean the screen end.
- Never use an extension cord that lies in water, and keep the plug off the floor.

**If acid gets on you:** rinse with plenty of running water for 15 minutes and take off wet clothes. Eyes: rinse for 15 minutes and get medical help at once. Swallowed: rinse the mouth, do not bring it up again, get medical help at once. **Spilled acid or pH up:** wipe up with plenty of water, one after the other, never both together.

- **Never take off the backflow preventer at the house tap** or plug its vent. It keeps water of the machine out of the house water. A few drops from the vent are normal; if it keeps running, close the tap and have it replaced.

## Lights and horn
| Light | Meaning | What to do |
|---|---|---|
| Green | All is well | Nothing |
| Amber | Notice. The machine goes on working if it safely can | Read the screen today |
| Red, horn now and then | Alarm. Something was stopped | Read the screen now |
| Red, horn all the time | Critical. Pumps and valves are off | Go to the machine, read the screen |
| Small light beside a filler, blinking | This tank or bottle wants a refill | Refill the one that is lit |

Every message on the screen gives the cause and the fix. The full list is at the end of this guide.

## Every day: a minute
1. Look at the light on top.
2. Look at the page **Overview**: every crop tank above 40%, no red box.
3. Look at the floor and at the crop drums. No puddle.

## When a stock tank is low: refill
A tank holds about a week of an average summer, or two to three days at the peak. The page **Fill and clean** shows how many packs fit.

1. Take packs of the right letter. The opening of each filler fits only its own pack.
2. Pour the packs in dry.
3. On the screen pick the tank and the number of packs, then press **Start**. It is always 1.9 L of water for each pack.
4. Hold the wand in the filler with the light on and pull the trigger. Water comes after about 8 seconds and stops by itself.
5. Air mixes the tank for 15 minutes, then it rests for 5.

**Tank A is special.** With water above about 20 mg/L alkalinity the machine does not air it: stir with the paddle until it is clear. Above about 45 mg/L the machine refuses your tap water for A. Use rain or purified water then, 1.9 L for each pack from a jug, and stir. It takes about 9 L a week.

What is in one pack, for 2 L of stock:

<!-- PACKS -->
| Pack | Salt | Grams |
|---|---|---|
| A | Calcium nitrate, fertilizer grade | 259 |
| A | Iron chelate, 6% iron as DTPA | 7.4 |
| B | Magnesium sulfate, Epsom salt | 119 |
| B | Monopotassium phosphate | 62 |
| B | Micronutrient mix without iron | by its label, for a 200x stock |
| C | Potassium nitrate | 202 |
<!-- /PACKS -->

Keep the packs dry, locked away from children, and away from fuel. Write the letter on every pack.

## When a bottle is low
Goggles and gloves on. One bottle at a time.
| Bottle | What is in it | How |
|---|---|---|
| pH down, 4.4 L, red cap | Sulfuric acid 1 N, bought ready made. Never thin strong acid yourself | Unlock the acid cover, part the coupler, lift the bottle out, put the full one on the scale plate, couple it, lock the cover |
| pH up, 1 L | 100 g of potassium bicarbonate, filled up with water to 1 L | Part the coupler, swap, couple, then press **Full pH up bottle is in** on the page Fill and clean |
| EC, 1 L | 101 g of potassium nitrate, the salt of pack C, filled up with water to 1 L | The same, then press **Full EC bottle is in** |

The machine weighs the acid bottle by itself. It has no sensor for the two 1 L bottles: it counts what it takes out. Press the button only when a full bottle is really in, or it will run the bottle dry without a warning.

Each cap has its own shape. If a bottle ran completely dry, fill its tube again: page **Set up**, **Open service**, then **pH down**, **pH up** or **EC**. After the acid ran dry, do **Fine acid** too.

## Once a month
The machine reminds you and stops making batches when these are late: calibration at once, the safety test after one week.

**Fan of the control box.** Hold a strip of paper at the fan under the box: the air must pull it on. Take out both filter mats, under the box and high on its side, and shake or rinse them. Put them back dry. If the screen says **Control box fan or filter** in between, do this at once.

**Calibrate, page Calibrate.** Fresh buffer in the cups on the work top: pH 4, pH 7, and the EC standard of 1.41 mS/cm. Never pour used buffer back.
1. Press **Start**. Take the five probes out one at a time and rinse each in the RINSE cup.
2. pH probes: in the pH 4 cup press **Read 4**, rinse, in the pH 7 cup press **Read 7**.
3. EC probes: in the EC cup press **Read, 1.41 solution**.
4. Put them all back, tight, and press **Finish**. A pH probe must never dry out: the STORE cup holds storage solution.

**Safety test, same page.** Press **Start the safety test**, then lift both floats in the mixing tank, one after the other, wet the sensor in the drip tray and dry it again, press the red button and turn it to release. With float 1 lifted, no water may run into the mixing tank, even when the machine asks for it: that shows that relay K-6 and valve FV-01 still close. When these three say Works, wait 5 seconds and press the Reset button. The machine then switches its own power off for a moment: that tests its two watchdog relays. When the fourth line says Works too, press **Finish**. Then press Reset once more. If a message says that the power did not switch off, do not use the machine.

**Clean, page Fill and clean.**
1. Goggles, face shield and gloves. Pour a peroxide cleaner for food equipment into the mixing tank, the amount its label gives for 10 L. Which cleaner and how much still has to be proven on this machine.
2. Press **Start cleaning**. It washes, soaks, drains and rinses four times, about 35 minutes. No crop can get this water.
3. The crop hoses are not part of it. Between two crops, scrub the crop drum and rinse its hose.

**Also look at:** the strainer bowl at the water inlet, the drip tray (empty it through its valve before you pull it out), the pump tubes for cracks, all hoses for drips, and the casters.

## What happened when: the diary
Page **Alarms**. At the top are the alarms since the last start, below them the diary: **Deliveries** with amount, strength and pH, **Alarms**, **Crop tanks** hour by hour, and **Care and changes** with calibrations, tests, refills and new recipes. **Older** goes back in time.

The machine keeps more than two years by itself, also without power. The screen computer copies it into the file journal.csv, which any spreadsheet program opens. Nothing is sent anywhere.

## Changing a recipe
Page **Recipes**. **+** and **-** change the strength goal of a crop. The machine refuses anything above the limit of that crop, and it sets the pH itself. **On** and **Off** switch an outlet. Switch off an outlet whose hose is not connected.

A code of 4 to 8 digits protects every change. You choose it at first use. If you forget it on the prototype, delete the file screen_code.json on the screen computer and choose a new one.

**Updates** go in only if they carry the owner's signature, and only while the machine waits. How to make a key and an update is in controls/update/README.md, a job for the person who looks after the programs.

## After a power cut
The machine does not start by itself. Press **OK** on the message. A half-made batch goes to the drain, and the outlet pipe is rinsed with about a litre of plain water. It remembers calibration, test dates, recipes and blocked crops.

## Moving it
1. Page Fill and clean, **Park to move it**. It works only when the mixing tank is empty.
2. Close the house tap, take off the house hose, unplug the machine, hang the cord on its two cleats, empty the drip tray and push it in.
3. Take off the crop hoses and the cable to the kits.
4. Unlock all four casters. Two people, slowly, by the handles, and over thresholds straight on. For any step above 6 mm lay the four ramps from under the drip tray, two before it and two behind it, one pair in each wheel track. Full, it weighs about 228 kg: move it with empty stock tanks if you can. Never on a slope or stairs, never lift it by a handle.
5. Lock all four casters, connect everything, press **End parking**.

## Winter or a long break
The machine must not freeze with water in it, and it makes nothing below 3 C. The best place for the winter is a room that stays above 5 C. If it has to stay in the cold, drain it. How well this empties the pumps, meters and valves has not been tried, so the warm room is the safer choice.
1. Plan ahead and let the stock run low.
2. Page Recipes: switch all outlets **Off**.
3. Run the cleaning cycle.
4. Stock left in a tank: close the hand shutoff under it, pull the tube off below the shutoff, hold a bucket under it and open the shutoff. One tank and one bucket at a time. Rinse with the wand and let it run out too.
5. Close the house tap, take off the house hose and drain it. Press **Rinse with the wand** and hold it over a bucket until no more water comes. This empties the small water tank. The message that there is no water supply is right then.
6. Page Set up, **Open service**, **Empty the mixing tank**.
7. Unscrew the strainer bowl, let it run out, put it back. Open the drain valve of the tray.
8. Take out all bottles, close them, store them upright, locked and free of frost.
9. Put the five probes into storage solution and keep them indoors.
10. Main switch off and locked. Leave the lids of the stock tanks a little open so they dry.

**Start again in spring:** put it together, tap open, look for leaks, calibrate, safety test, cleaning cycle. If the bottles were out, fill their tubes again on the page Set up. The machine then runs 8 L of standing water to the drain before the first batch.

## Changing parts
Main switch off, house tap closed, and press the red button first.
| New part | What to do afterwards, page Set up, **Open service** |
|---|---|
| Pump tube or dosing pump | Press its letter: the machine fills the tube and starts measuring the pump again. Use the same tube, BPT: 4.8 x 8.0 mm for A, B and C, 2.4 x 5.6 mm for pH down and EC |
| Scale, or scale board WB-1 | Step 1: empty, then the known weight, for both scales |
| Level strip | Step 2 or 3. That tank must be empty and dry |
| Probe | Step 4, the calibration |
| Valve or meter | Water test of the outlets behind it |
| Battery, adapter or fuse | Nothing. Use the same kind and size |

Only one cable at a time. The seven pump plugs look alike: check the letter.

If the message "A circuit board does not answer" names an output module or the memory of the controller, pull no cables while the power is on. Switch off, check the module's plug, switch on. If it comes back, that module or controller needs replacing.

## Crops, harvest and what goes down the drain
- Keep the solution at the roots and off the leaves you eat. Wash everything you harvest.
- The machine adds only fertilizer salts, a little acid and a little potassium bicarbonate, so there is no waiting time before harvest. If you put anything else into a crop drum, follow the waiting time on its label.
- Rejected batches, rinse water and cleaning water leave through the drain hose. Rejected batches are thinned with water and are not acidic. They contain fertilizer: use them on a lawn or bed that needs it, or lead them where your local rules allow. Never into a storm drain, a ditch or a pond.
- Old stock: thin it with at least 100 parts of water before you pour it out, A and B apart.
- Empty the crop drums and scrub them between two crops.

## Labels that belong on the machine
| Where | Words |
|---|---|
| Acid cover and acid bottle | Sulfuric acid 1 N. Wear goggles and gloves. Keep locked. |
| Wand and every outlet | Not drinking water |
| Fillers A, B, C | A only, B only, C only. Never mix packs. |
| Mixing tank lid | Never bleach or chlorine |
| Stop button | Emergency stop |
| Main switch | Switch off and lock before you open the box |
| Handles | Push only. Do not lift the machine here. |
| Drip tray | Empty before you pull it out |
| Crop drums | Keep closed. Danger for children. |
| Care cabinet | Goggles and gloves |

## All messages
<!-- ALARMS -->
### Critical: everything is off until you press **Reset**
| Message | Why | What to do |
|---|---|---|
| Acid is leaving the bottle | The acid bottle got lighter while both acid pumps were off. | Close the acid valve. Look for a loose tube or a pump that keeps turning, then press Reset. |
| Controller restarted by watchdog | The controller stopped responding. All outputs were switched off. | If this repeats, save the log and replace the controller. |
| Delivery stopped by the outlet check | The solution leaving the machine was too strong or too acidic. | The rest of the batch goes to drain. Calibrate the outlet probes. |
| Emergency stop pressed | Hard-wired power to pumps and valves is off. After switching the machine on this message is normal. | Make the machine safe and release the button. Wait 5 seconds, then press Reset. |
| Leak detected | There is water in the drip tray. | Water and pumps are off. Open the tray drain, then find the leak. |
| Mixing tank overfull | The separate high-level switch closed the filling valve. | Press Reset to drain it, then check the scale. |
| The outlet stop did not close | The daily self-test found flow after the outlet stop was told to cut it. | Do not use the machine. Relay K4 or valve SV-01 needs replacing. |
| Valve stuck open | Water moved while every valve was told to close. | Close the manual water supply, then inspect the valve shown. |
| Wand valve is leaking | Water flows in the wand while the trigger is released. | Close the manual water supply and replace the wand valve. |
| Water tank level looks stuck | Much more water went in than the small water tank can hold. | Close the manual water supply. Clean the level sensor in the water tank, then press Reset. |
| Water went into the wrong tank | Another tank rose during the refill. | Do not use that tank. Empty and rinse it, then press Reset. |
| Zone hose may be off | Water left the machine but did not reach the zone tank. | Check the hose of the zone shown, then press Reset. |

### Alarm
| Message | Why | What to do |
|---|---|---|
| A circuit board does not answer | The board shown stopped answering, or it found a fault in what it drives. | Check its cable and plugs, then press OK. If it comes back, replace the board or the part it drives. |
| A recipe or limit has changed by itself | The stored crop settings do not match their check number. | Do not press OK until you have checked every line on the Recipes page. |
| Acid amount not confirmed | The acid bottle's weight or the pH does not match the dose. | Check the acid bottle and its tube. The batch was not delivered. |
| Batch came out too weak | It was still too weak after topping up A, B and C together. | Check that the packs dissolved and were filled to the right line. Then calibrate the EC probe. |
| Batch too strong | The scale saw more stock arrive than was asked for. | The batch goes to drain. If it repeats, replace that pump's tube. |
| Cleaner may still be inside | The last rinse did not read like plain water. | Run the cleaning cycle again with no cleaner. |
| Control box is too hot | The air at the controller is above 55 C. Its parts are made for 50 C. | Switch the machine off at the main switch and let it cool. Then check the fan and both filter mats. |
| Crop tank did not rise as expected | The crop tank's level does not match the amount sent. | Look for a slow leak at the hose, then check the dip tube. |
| Daily limit reached | The zone has had its largest safe amount today. | Look at the plants and the zone sensors before raising the limit. |
| Dilution water stopped | Concentrate was shut off because plain water stopped. | Check the water pump and the water tank. |
| Dosing pump did not deliver | The scale did not see the dose arrive, even after one retry. | Check for air in the suction tube, a closed shutoff valve or a worn pump tube. |
| EC reading is not believable | The EC probe disagrees with the weighed doses. | Clean and calibrate the EC probe. The batch was not delivered. |
| House water shutoff does not close | Water still came through valve SV-S after it was told to close. | Close the water by hand after each use until SV-S is replaced. Valve IV-01 still protects the room. |
| Monthly safety test is due | The high switch, tray sensor and stop button were last tested more than 30 days ago. | Open Calibrate and follow the steps. No new batch starts a week after the due date. |
| No water supply | The water tank is not filling. | Open the supply and clean the inlet strainer. |
| Probe calibration is due | A probe was last calibrated more than 30 days ago. | Put the probes in the cups on the work top and follow the steps. |
| Pump running dry | Pump current is low and there is no flow. | Check the tank outlet and suction hose. |
| Safety test: the power did not switch off | When the controller held back its pulse, a watchdog relay or the safety relay stayed on, or did not report. One of them may be welded. | Do not use the machine. Have an electrician replace the safety board OS-1, or in the prototype the watchdog relay, then do the safety test again. |
| Scale reading is wrong | The scale disagrees with the water meter or the dose. | Check that nothing touches the mixing tank, then press OK. |
| Tank probes look stuck | Plain water did not read like plain water. | Clean the flow cell and its thin tube, then calibrate both probes. |
| The blend was wrong | What left the machine was not the strength or pH that was asked for. | Check valve CV-01, both pumps and the two flow meters. The rest of the batch goes to drain. |
| Valve stuck closed | The pump is pushing but nothing flows. | Check the hose for a kink, then inspect the valve shown. Other zones continue. |
| Wand water did not reach the tank | The tank's level did not rise while the wand was running. | Check where the wand is pointing. Wipe up any spill. |
| Water on the floor at a crop tank | The floor sensor beside the crop tank is wet, or its wire is cut. | Check that tank and its hose. Dry the sensor, then press OK. |
| Your water has changed | The water needs a different amount of acid than last time. | If you changed the supply, press OK to accept it. |
| pH probes disagree | The two tank pH probes differ by more than 0.30. | Calibrate both probes in the cups on the work top. |

### Notice
| Message | Why | What to do |
|---|---|---|
| Batches keep needing a top-up | Three batches in a row came out weak and were filled up with more A, B and C. | Check that the packs dissolved and that each got 1.9 L of water. Then calibrate the EC probe. |
| Calibration was not accepted | The reading was too far from the buffer's value. | Use fresh buffer and rinse the probe. Replace it if this repeats. |
| Cleaning is due | The mixing tank and lines were last cleaned more than 30 days ago. | Open Fill and clean, then Cleaning cycle. It takes about 35 minutes, mostly by itself. |
| Control box fan or filter | The control box is warmer than it should be for this room, or one of its two temperature sensors does not answer. | Check that the fan under the box turns and clean both filter mats. Keep the sun off the door. The message goes away by itself. |
| Fine acid pump needs a look | It moved a different amount of acid than it was told to. | Check its tube, then press OK. Until then the pH ends a little high, as it would without this pump. |
| First start is not finished | This machine has not been set up completely, or a new board was put in. | Open First start and do the steps that are still open. |
| Low battery | Supply is below 22.0 V. | New batches are paused until the battery recovers. |
| Outlet pH probe looks wrong | Twice in a row it did not match the pH worked out for this mix. | Calibrate the outlet probe in the cups. Until then the fine acid pump stays off. |
| Power was restored | Power was lost during a batch. | Press OK to continue. The unfinished batch goes to drain. |
| Pump tube is wearing | The scale shows this pump moves less than it should. | Doses are corrected. Replace the pump tube this week. |
| Stock is low | Less than two batches are left in the tank or bottle shown. | Follow the light on top of the machine and refill it. |
| Too hot or too cold to run | The control box or the water is outside its limits. | Shade the machine or warm the room. It carries on by itself. |
| Zone link lost | No message from the zone sensors. | Check the zone cable. The zone gets a small timed schedule. |
<!-- /ALARMS -->
