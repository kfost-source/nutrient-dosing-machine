# Version 3: approvals needed to sell in the United States

Written 24 December 2026, updated 27 December 2026. Desk research, not legal advice. No lab or authority was contacted.

No single US approval covers this machine. Plan for four things: a test lab’s safety listing for the whole machine, FCC radio-noise testing, a water connection that plumbing inspectors accept, and separate rules for any acid or fertilizer sold with it.

The design isn’t ready to submit. The wall adapter stays on the cart (decided 26 December 2026), so house voltage is on board a wet machine. That can still be approved, but the lab will judge the cord, the adapter, their protection from water and the earthing. Those protections are in the design since 26 December 2026, but nothing is built or tested.

**First market:** homes in the United States, with the machine used indoors or under cover. Release 3.11.0 was checked on paper; no lab or authority was contacted. This is research, not legal advice.

**Decided by the owner, 27 December 2026:** the first machines are built to the standard of a sold product but will not be sold. They keep the screen computer’s radio and the acid and fertilizer packs. The approvals below matter for later sales.

## What applies

| Area | What likely applies | How firm is it | Who decides | Version 3 today |
| --- | --- | --- | --- | --- |
| Electrical safety | Listing of the whole machine by a nationally recognized testing laboratory (NRTL), such as UL, Intertek (ETL) or CSA | **Workplaces:** OSHA says [the end product needs the approval](https://obis.osha.gov/dts/shib/shib021610.html), not just its parts. **Homes:** I found no federal rule requiring it. State rules vary, and shops and insurers may ask | Lab picks the standard; state or local inspector accepts it | Not started |
| Radio noise | FCC Part 15, shown by a [Supplier’s Declaration of Conformity](https://www.law.cornell.edu/cfr/text/47/15.101) with a [US contact](https://www.law.cornell.edu/cfr/text/47/2.1077) | Required before sale, unless the lab confirms an exemption | You declare it, based on test results | No emissions plan (REG-02) |
| Wi-Fi and Bluetooth | A pre-approved radio, plus [testing of the finished machine and a “Contains FCC ID” label](https://www.nemko.com/hubfs/Radio%20-%20Testing%20Strategies%20and%20best%20practice%20for%20using%20approved%20modules%20per%20FCC%20KDB99369.pdf) | Required if a radio is inside | Lab, from the radio’s FCC grant | The production screen computer, a Raspberry Pi 4, has both radios |
| Water connection | Backflow protection: an [air gap](https://www.iccsafe.org/building-safety-journal/bsj-technical/codenotes-backflow-preventers-and-protection-of-water-supply/) at the machine and a protected hose tap | Set by the local plumbing code | Local plumbing inspector or water supplier | Air gap designed; backflow preventer at the tap in the parts list |
| Lead in water parts | Federal “lead free” rule | Parts [only for irrigation or outdoor watering](https://epa.gov/sdwa/use-lead-free-pipes-fittings-fixtures-solder-and-flux-drinking-water) are exempt | You, with the part makers’ papers | Several parts are already certified for drinking water |
| Household product safety | [Reporting serious defects](https://cpsc.gov/Business--Manufacturing/Recall-Guidance/Duty-to-Report-to-CPSC-Rights-and-Responsibilities-of-Businesses) to the Consumer Product Safety Commission (CPSC) | Applies to consumer products. A product certificate is [probably not needed](https://www.cpsc.gov/FAQ/General-Certificate-of-Conformity): the [list of rules](https://www.cpsc.gov/Business--Manufacturing/Testing-Certification/Lab-Accreditation/Rules-Requiring-a-General-Certificate-of-Conformity) names nothing like this machine | CPSC | No reporting plan yet |
| Online security | State laws for connected home devices, for example [Oregon’s](https://oregon.public.law/statutes/ors_646A.813) | Applies if the machine goes online | State | Fits on paper: no factory password, signed updates |
| Acid, if sold with it | Hazard labels, safety data sheet, shipping rules | Required | You classify it, with a specialist | Unclassified (SAF-11) |
| Fertilizer packs, if sold | State registration. In Oregon, [each product before sale, 35 USD a year](https://oregon.gov/oda/Documents/Publications/PesticidesPARC/FertilizerProgramGuide.pdf) | State by state | State agriculture department | Recipes only; no labels |

State electrical rules differ. Oregon bars a business from [installing uncertified electrical products](https://oregon.public.law/statutes/ors_479.610). Washington requires equipment to [meet standards or a lab’s acceptance](https://lawfilesext.leg.wa.gov/law/RCWPDF/RCW%20%2019%20%20TITLE/RCW%20%2019%20.%2028%20%20CHAPTER/RCW%20%2019%20.%2028%20.010.pdf). Whether these reach a plug-in home machine is a question for each state.

## What to change before a lab sees it

Gaps 6 and 7 were settled in the parts list, drawings and guides on 26 December 2026. The design work chose those changes, not the owner. The others are proposals or still need a lab, an engineer or a prototype.

| # | Gap | Why it matters | Proposed change |
| --- | --- | --- | --- |
| 1 | Adapter PS-01 and its mains cord sit inside the cart, about 225 mm above the floor and beside the drip tray | The wand hose hangs about 7 mm from the coiled cord, now with a divider between them. House voltage stays inside the cart. The maker says this adapter family is [not for outdoor use and is judged inside the end product](https://expo.meanwell.com/upload/data/SafetyNews/EN/Safety_2021.07.20%20The%20requirement%20of%2062368%20outdoor%20use%20for%20HEP%20and%20GST%20family.pdf) | Drawn, and SAF-14 rewritten: see “House voltage on the cart”. An electrician must still choose the entry box, and the lab judges the rest |
| 2 | Without a fan the control box reaches about 55 to 67 °C in a 40 °C room; the goal is 50 °C. With the filter fan now chosen, the calculation gives 46 to 47 °C | Labs test heat at the highest rated room temperature | Measure it on the prototype. The fan opening also needs a new water-tightness check |
| 3 | The pump motors allow [70% humidity and 45 °C, and list CE and RoHS, not UL](https://funduinoshop.com/media/pdf/8e/f4/3b/3WK082.pdf); the machine is meant for 95% humidity | A part used outside its rating can fail the review | Prove the dry box stays below 70%, or choose another pump |
| 4 | Ten own circuit boards, none built or reviewed | The lab will want board material, spacing, heat and single-fault results | Engineer’s review, flame-rated board material, then a fault-test plan |
| 5 | Breaker CB-1 is the [supplementary kind (UL 1077)](https://www.elliottelectric.com/P/Item/CHC/FAZC201SP/) | It [can’t act as the branch breaker or as the disconnect](https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/fuses/solution-center/bus-ele-tech-lib-supplementary-protectors-ul1077-mini-circuit-breakers-2.pdf) | Ask the lab if fuse F0 is enough. The higher-rated breaker costs about 63 USD instead of 30 |
| 6 | The drawing of tank TK-W asked for an air gap of “at least 25 mm” | A typical code table asks for [1 in (25.4 mm), or 1.5 in (38 mm) near a wall](https://ecode360.com/14384869). The 3D model has 52 mm to the bottom of the overflow slot but 35 mm to the tank rim | Done on sheet NDM3-205 and in the guide: at least 40 mm above the rim. The 3D model has the shorter spout since 27 December 2026 |
| 7 | No backflow device was listed at the house tap | The hose stays under pressure while the tap is open. A common hose vacuum breaker allows [no more than 12 hours of that](https://webstore.ansi.org/preview-pages/ASSE-Sanitary/preview_ASSE+Standard+1011-2017.pdf) | Added as BF-1: [Watts LF9D 3/4](https://www.ferguson.com/product/watts-series-lf9d-3%2F4-in.-forged-brass-union-dual-check-valve-with-intermediate-atmospheric-vent-wlf9df/8431761.html), ASSE 1012, made for constant pressure, [126 USD](https://www.supplyhouse.com/Watts-88006832-3-4-LF9D-Female-Union-Forged-Brass-Dual-Check-w-Intermediate-Atmospheric-Vent-Lead-Free). It is for low-hazard water, so the air gap stays the main protection. The inspector decides if both together are enough |
| 8 | No clause-by-clause safety file and no performance level for the safety functions (REG-01, SAF-24) | The lab may ask how the safety circuit was judged | Write both once the lab names the standard |

The frame may also need its lifting eyes and threshold strength fixed first, as the [strength and heat report](../calcs/strength-and-heat/README.md) describes.

## House voltage on the cart

The adapter’s own certificate doesn’t cover the way it is built in. These protections were my proposals and are now in the drawings, parts list and guides. The last column shows the design before that. The lab decides what is enough.

| Protection | Why | Before 26 December 2026 |
| --- | --- | --- |
| Drip cover over the adapter and its plug, open below for air | Spray and leaks must not reach house voltage | None; the tray is open |
| Divider between the wand hose and the cord | They hang side by side | None |
| Wall cord clamped, ending in a small sealed box; plug clipped into the adapter | A pull on the cord must not loosen a live connection | Loose cord, plain plug |
| Earth wire from the cord straight to the frame | If the cord is damaged, the metal frame must not become live. The adapter’s [24 V minus is joined to earth](https://meanwellaustralia.com.au/sites/default/files/2025-04/MEAN%20WELL%20GST360A%20DATA%20SHEET.pdf), but that thin wire is no substitute | Frame parts are joined together; no link to the wall’s earth is written down |
| Ground-fault protection in the machine’s own plug | The model code asks for protected outlets in [garages, basements, kitchens, outdoors and near sinks](https://www.mikeholt.com/files/PDF/23UNEC1_210.8.pdf), not in every room. One example plug [trips at about 5 mA](https://leviton.com/products/gsrm1) | The user guide only asks for a protected outlet |
| Unplug before opening: label and user guide | The main switch does not switch off the adapter | Missing |

**Humidity is a separate problem.** The maker allows this adapter [20 to 90% humidity, without condensation](https://meanwellaustralia.com.au/sites/default/files/2025-04/MEAN%20WELL%20GST360A%20DATA%20SHEET.pdf). The machine is meant for 95%, and a cover does not fix that. Either lower the machine’s limit to 90%, or choose a sealed supply made for damp places. I recommend the sealed supply below.

### Sealed supply: Mean Well HEP-480-24A

**Status, 26 December 2026:** the design work picked this supply, and it is in the current 3D model. The owner has not decided on it, and it can be undone. It stays on the cart, as the owner chose, and keeps the 95% humidity goal.

|  | Present adapter, GST360A24 | Sealed supply, HEP-480-24A |
| --- | --- | --- |
| Power; the design asks for 338 W | 360 W | [480 W](https://www.trcelectronics.com/products/mean-well-hep-480-24a) |
| Humidity, no condensation | 20 to 90% | [20 to 95%](https://www.meanwell.com/Upload/PDF/HEP-480/HEP-480-SPEC.PDF) |
| Water rating | None stated | IP65 |
| US safety standard, per the maker | UL 62368-1 | UL 62368-1 |
| Size, mm | 220 x 95 x 46 | 262 x 125 x 43.8 |
| Weight | 1.4 kg | About 2.8 kg |
| Price for one | 106 USD | [203 USD](https://www.mouser.com/en/ProductDetail/MEAN-WELL/HEP-480-24A?qs=Mv7BduZupUgsiuEWuk9r8w%3D%3D), import tariff may be extra |

By a simple box check it fits in the same bay, and the machine stays 997.1 mm long. The 3D model shows no collisions with it.

It has open wire ends instead of a plug, so the sealed box, cord clamp and earth wire are still needed, and the lab judges that wiring. Its earth wire joins the frame’s directly. The maker’s own note says HEP cables and gaskets need extra proof [when exposed outdoors](https://expo.meanwell.com/upload/data/SafetyNews/EN/Safety_2021.07.20%20The%20requirement%20of%2062368%20outdoor%20use%20for%20HEP%20and%20GST%20family.pdf), so “indoors or under cover” stays. By its data sheet it gives the full 480 W on a US outlet with up to 50 °C around it.

The similar HLG-480H-24 has the same size and humidity limit, but its listed standard, [UL 8750](https://www.farnell.com/datasheets/2682096.pdf), is for LED lighting.

Expect the lab to test earthing, leakage current, insulation at high voltage, humidity and spilled water. Expect a short earthing and insulation test on every machine at the factory too. I did not read the paid standards, so the exact limits must come from the lab.

## What already fits

- **Stop circuit:** the safety relay is [cULus listed and rated to the highest performance level](https://cdn.automationdirect.com/static/specs/safetyrelay1chestop.pdf), under the maker’s conditions.
- **Control box:** the bare enclosure is [UL and cUL certified and IP66](https://docs.rs-online.com/5be7/A700000015093552.pdf). Our door cutouts and holes can void that.
- **Fast water valves:** the NS201 model is [certified for drinking water and UL recognized](https://cdn.automationdirect.com/static/specs/cutsheet/NS201YH16CPCG4_cutsheet.pdf), up to 73 °F.
- **Motor valves:** the seller claims [drinking-water certification and IP65](https://ussolid.com/products/motorized-ball-valve-1-2-stainless-steel-ball-valve-with-manual-function-full-port-9-24v-ac-dc-and-2-wire-auto-return-setup-by-u-s-solid-html), but shows no UL mark. Ask for the certificate.
- **Adapter and converter:** the makers list UL 62368-1 for [both](https://meanwellaustralia.com.au/sites/default/files/2025-04/MEAN%20WELL%20GST360A%20DATA%20SHEET.pdf) [parts](https://cdn.shopify.com/s/files/1/0562/7228/9881/files/DDR-480-spec.pdf).
- **Fault evidence:** 40 dangers and 145 part faults are already studied. It is simulation, so the lab will still want real tests.

Listed parts make the lab’s work easier. They don’t make the machine listed.

## Acid and fertilizer

**Decided: the acid and fertilizer packs stay with the machine.** The first machines are not for sale, so the rules for selling packs come later. Before a sale, the acid needs a hazard class, labels, a safety data sheet and a shipping class, and the fertilizer needs state registration.

- **Strength:** 1 N sulfuric acid is about 4.8% by weight. That is below the [10% that triggers child-resistant packaging](https://www.law.cornell.edu/cfr/text/16/1700.14).
- **Hazard class:** without other data, OSHA treats a liquid at [pH 2 or lower as corrosive to skin](https://www.osha.gov/index%2Ephp/laws-regs/regulations/standardnumber/1910/1910.1200AppA). This acid is well below pH 2, so requirement SAF-11, “classed not corrosive”, is not safe to assume.
- **Shipping:** the small-package exception allows bottles up to [1 L in packing group II and 5 L in group III](https://www.law.cornell.edu/cfr/text/49/173.154). The 4.4 L bottle fits only if the acid qualifies for group III.

## Radio noise details

- **Exemption:** the FCC exempts digital devices used [only in an appliance](https://www.law.cornell.edu/cfr/text/47/15.103), but every device in the machine must qualify. The screen computer probably breaks that, so plan on testing to the stricter home limits (Class B).
- **Choice of lab:** from 1 December 2028, FCC-recognized labs must be [in the US or a partner country](https://www.gmalabs.com/post/fcc-test-lab-reciprocity-rules-adopted-2028-cutoff-set). In April 2026 the FCC [chose not to require accredited labs](https://docs.fcc.gov/public/attachments/FCC-26-28A1.pdf) for a supplier’s declaration.
- **Early customers:** pre-orders need a clear notice, and [no machine may go to a customer before FCC authorization](https://www.law.cornell.edu/cfr/text/47/2.803).
- **Decided:** the screen computer keeps its radio. Before a sale, plan for testing the finished machine with the radio and a “Contains FCC ID” label.

## Questions for the test lab

1. Which standard fits a machine with a built-in 120 V adapter that mixes and pumps fertilizer solution at home? My candidates are UL 60335-1 for [household appliances](https://www.ul.com/services/iec-60335-1-standard-safety-household-and-similar-electrical-appliances) and UL 61010-1 for [control equipment](https://standards.globalspec.com/std/14549768/ul-61010-1). Its part 2-201 is written for [industrial settings](https://webstore.ansi.org/standards/ul/ul610102012026).
2. We sell to homes first. Would a home greenhouse, or commercial growers later, change the answer?
3. A certified adapter is built into the cart, with its cord. Which cover, cord clamp, earthing and spill tests do you need, and would a sealed supply reduce them?
4. Which parts must have their own UL recognition? Please check the dosing pumps, motor valves, air pumps, water pumps and probes.
5. What do you need for the ten own boards and their programs, above all the safety board OS-1?
6. Which water, humidity and heat tests apply for 5 to 40 °C, 95% humidity and splashing?
7. Do battery and solar inputs need separate tests?
8. Is the machine exempt from FCC testing, and if not, which limits apply with and without a radio?
9. Can one visit cover safety and radio noise? How many machines do you need, and are any destroyed?
10. Do you offer a paid design review before the prototype is built?
11. For a small first batch, is there a [limited production certification](https://ul.com/insights/limited-production-certification-ess-installation)? UL describes one for energy storage. A [field evaluation](https://www.sgs.com/en-us/news/2025/07/cc-2025-q2-safety-meets-customization-navigating-field-equipment-approval-in-the-us) is done on site and, by that source, not for portable equipment.
12. What are the price, the duration, and the yearly cost of factory inspections?

**For the plumbing inspector or water supplier:** is the built-in air gap enough for fertilizer and acid, which device is needed at the hose tap, and how must the drain hose connect to the sewer?

## Suggested order

1. Read the FCC grant of the screen computer’s radio, since the radio stays.
2. Settle gaps 1, 2 and 3, because they change parts and layout.
3. Ask two or three labs the questions above and compare quotes. I found no public price worth quoting.
4. Pay for a design review before the prototype’s metal and boards are ordered.
5. Build the prototype, run our own heat, leak and noise checks, then submit it.

## Not checked

- Some sources were read as summaries, and the paid UL and ASSE standards were not read in full.
- The FCC grant of the Raspberry Pi 4 could not be opened. It decides whether the radio can be reused without more testing.
- Part approvals come from maker and seller pages, not from the labs’ own databases.
- The main switch, water pumps, probes, air pumps and screen have no confirmed approval yet. The separate kits at the crop drums were not reviewed.
- Pressure switch PT-01 has no drinking-water listing that I could find. I kept it: it sits after the air gap, in fertilizer solution for crops, and its steel and rubber parts are suited to that by the maker’s data.
