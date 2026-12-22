# What has to change in the 3D model, 22 December 2026
The realistic model in cad/layout-3 shows items 1 to 15 and 17 to 19. Items 20 to 24, and changes from cad/layout-3/notes-for-the-design.md, come in its next round. Sizes are against layout 2 (cad/v3_layout.py). Tags match diagrams/sheet1_plumbing.
Must change
1. Drip tray: pan 90 -> 100 mm deep, same footprint, still slides out. Raise the tank shelf and everything above it 10 mm. Height 1,060.5 -> about 1,070.5 mm. Holds 25.8 L on a 2 degree slope with 10 mm of rim left. No side slides (see item 22).
2. Casters: 250 kg, 125 mm, soft tread, 150 mm high, on 8 mm rubber pads if the height allows. Move each one 15 mm further out sideways (centers y 27.5 and 532.5). Wheel contacts must stay 428 mm apart or more with all wheels turned inward, so that 250 N at the top does not tip the empty machine. The machine gets wider only while a wheel points outward.
3. Steel sleeves through the base tubes at the caster bolts. Handle wall 2.5 mm with wider backing plates. Welds to full wall thickness.
4. Second acid pump DP-F: small low-flow head, 3 mL/min at most, next to DP-D. Suction tee at the acid bottle's connector, 1.6 mm tube to the dilution line L-10, joining before the pH up tee, each with a check valve.
5. Converter PS-02 in the control box: about 129 x 86 x 125 mm (seller's listing), on the rail, with 40 mm of free air above and below. PS-01 adapter grows from 300 to 360 W (Mean Well GST360A24).
6. Air: pump AP-02 with one tube each to TK-B and TK-C, pump AP-03 with one tube to TK-A. Tubes enter above the liquid with a check valve, stones on the bottom, away from the outlet. AP-01 stays.
7. Vacuum breaker VB-W between WV-01 and CV-W, at least 150 mm above the highest stock filler, or the wand holder must keep the tip above it.
8. Relays K3 and K4, a fourth output module and a temperature sensor in the control box.
Worth doing while the model is open
9. Flow cell FC-01 and outlet cell OC-01: low pockets so the pH probes stay wet after draining.
10. Three different filler shapes for A, B and C that match the packs.
11. A paddle clip near tank A, for stirring by hand when the water is above 20 mg/L.
From the hazard study, 22 December 2026
12. Key lock on the cabinet door that hides the acid bottle. Vent holes low and high in that cabinet.
13. Finger gaps of 25 mm or more at the sliding hood and the tray, and a stop on the tray strips (item 22).
14. Wand handle with its own closing trigger valve (a second shutoff after WV-01).
15. Cable glands at the bottom of the control box, with a drip loop on every cable.
16. Crop kit: a screwed or locked drum lid, no opening over 100 mm. DONE in zone-kit/cad, nothing left for the cart model.
From the parts choice, 22 December 2026
17. ZV-1 to ZV-9, and also RV-01 and WV-01: 1/2 in stainless motor ball valves with a small motor box on top, in place of the solenoid valves. The seller gives no sizes. Reserve about 70 x 45 x 110 mm each (assumed). Layout 2 has two rows, 105 mm from valve to valve, so width is no problem; check the height between the rows.
18. MX-02 mixing jet: the 1/4 in size, 31.8 mm wide and 76 mm long. MX-03 mixer: clear pipe, 6.5 in (165 mm) long, 3/8 in male threads (six elements instead of twelve, so shorter than first written here).
19. Key lock: 7/8 in stainless cam lock (22 mm long body) in the cabinet door of item 12.
From the last part numbers, 22 December 2026
20. LT-A, LT-B, LT-C level strips: one flexible circuit 30 mm wide and 0.5 mm thick on the front wall of each tank, from 270 mm down over the straight wall and on down the cone to 10 mm above the outlet. The old strip stopped at 130 mm and could not see the last 3 L. The cradle plate needs a notch 34 x 3 mm for each. The same strip, 160 mm long, on the outside of TK-W replaces its float level switch.
21. Rinse ball: same place and size, polypropylene, 24 holes of 1.2 mm.
22. Tray: two UHMW-PE strips, 21 x 3 mm, now from y = 2 to y = 530 so they carry the tray at the front edge too, with an M6 stop screw in each. The tray stops 350 mm out; lift it 6 mm to take it right out. There is no room for side slides (5 mm a side).
23. Control box: main switch QS-1, 75 x 75 mm on the outside and about 102 mm deep overall; 12-way blade fuse block; horn 26 mm behind a vent. Sizes from the sellers' pages, the fuse block's size was not given.
24. ST-01 inlet strainer: 78 mm wide, 76 mm long and 108 mm high, much bigger than the one drawn. Clean it from below.
Recheck afterwards: length 1,000 mm, height, clashes, tilt (17.2 degrees before), pump and tray service paths, push at the top, tray pulled out full (factor 2.3 by hand calculation).
