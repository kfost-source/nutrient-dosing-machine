# What has to change in the 3D model, 22 December 2026
The working list behind the realistic model in cad/layout-3. Items 1 to 41 are in the model, except item 16, which is in the crop kit. Items 42 to 49 are open. Sizes are against layout 2 (cad/v3_layout.py). Tags match diagrams/sheet1_plumbing.
Must change
1. Drip tray: pan 90 -> 100 mm deep, still slides out. Raise the tank shelf and everything above it 10 mm. Height 1,060.5 -> about 1,070.5 mm. Holds 25.8 L on a 2 degree slope with 10 mm of rim left. Slides: see item 22.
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
13. Finger gaps of 25 mm or more at the sliding hood and the tray, and a stop on the tray slides (item 22).
14. Wand handle with its own closing trigger valve (a second shutoff after WV-01).
15. Cable glands at the bottom of the control box, with a drip loop on every cable.
16. Crop kit: a screwed or locked drum lid, no opening over 100 mm. DONE in zone-kit/cad, nothing left for the cart model.
From the parts choice, 22 December 2026
17. ZV-1 to ZV-9, and also RV-01 and WV-01: 1/2 in stainless motor ball valves with a small motor box on top, in place of the solenoid valves. The seller gives no sizes. Reserve about 70 x 45 x 110 mm each (assumed). Layout 2 has two rows, 105 mm from valve to valve, so width is no problem; check the height between the rows.
18. MX-02 mixing jet: the 1/4 in size, 31.8 mm wide and 76 mm long. MX-03 mixer: clear pipe, 6.5 in (165 mm) long, 3/8 in male threads (six elements instead of twelve, so shorter than first written here).
19. Key lock: 7/8 in stainless cam lock (22 mm long body) in the cabinet door of item 12.
From the last part numbers, 22 December 2026
20. LT-A, LT-B, LT-C level strips: one flexible circuit 30 mm wide and 0.5 mm thick on the front wall of each tank, from 270 mm down over the straight wall and on down the cone to 10 mm above the outlet. The old strip stopped at 130 mm and could not see the last 3 L. The notch 34 x 3 mm for each is in drawings/step/NDM3-121. The same strip, 160 mm long, on the outside of TK-W replaces its float level switch.
21. Rinse ball: drawings/step/NDM3-206, polypropylene, 24 holes of 1.2 mm.
22. Tray slides: KEEP them as you drew them, with the 664 mm pan and the stop at about 460 mm. The plastic strips and the 350 mm stop are withdrawn. The slide is now Accuride CH3832E, 22 in, 100 lb a pair, 0.5 in a side, with a lever that lets the tray lift out.
23. Control box: main switch QS-1, 75 x 75 mm on the outside and about 102 mm deep overall; 12-way blade fuse block; horn 26 mm behind a vent. Sizes from the sellers' pages, the fuse block's size was not given.
24. ST-01 inlet strainer: 78 mm wide, 76 mm long and 108 mm high, much bigger than the one drawn. Clean it from below.
From the build drawings and your notes, 22 December 2026. The shapes are in drawings/step/, in millimetres, each with its lowest front left corner at 0 / 0 / 0. Places below are in layout 3's coordinates as in layout3_parts.json.
25. Beam under the scale: NDM3-113, 25 x 25 x 2.5 tube, corner at x 602.9, y 25, z 317, welded between the shelf rails. Without it the 3 mm tank shelf sags 8 to 18 mm under a full mixing tank (calcs/v3_shelf_check.py). Two M6 screws go through shelf and beam into the fixed end of the scale; two countersunk ones through the weighing plate (NDM3-120 and 123).
26. Two tubes under the stock tanks: NDM3-116, 20 wide x 15 high x 2, corners at x 360 and x 542, y 25, z 767, welded between the cradle rails. Cradle plate NDM3-121 has both edges folded down 20 mm. Without them three full tanks would bend the plate for good.
27. Shelf for acid and small bottles NDM3-122: both long edges folded down 20 mm. Move the lines that pass at x 745 about 3 mm away from the fold.
28. Ballast plate NDM3-117, steel 660 x 560 x 5, corner at x 135, y 0, z 163, under the base rails with 12 M6 screws; rail holes in NDM3-112. It raises the push test from 1.07 to about 1.20 (calcs/v3_push_test.py). Please confirm with your own numbers, and check that the turning wheels clear it.
29. Tray: the front was not joined to the pan. Now four M5 studs welded on the pan's front wall, 21 mm spacers and dome nuts: NDM3-140, 141, 143. The slides sit on six welded M4 studs, because a screw hole there would be under water. Drain hole 13.6 mm at x 240, z 224.
30. Screw holes that stopped inside a sheet now go through, with nuts: tank shelf 12, bay divider 8, mounting plate 2. The care cabinet gets four M5 screws into the mounting plate. Each pump box hanger gets one M5 screw. One stray hole 4 mm from the lower edge of the front door frame (x 187, z 321) is gone.
31. Water parts: use drawings/step for MX-01 (NDM3-201, 32 mm square, same axis, side ports 3.5 mm higher), MF-01 lower and upper (202 and 208, 34 deep x 40 high, valve face where it is now, axis at x 756), FC-01 and OC-01 (203 and 204, same outside sizes, thread drill sizes corrected).
32. Five probe transmitter boxes, 140 x 63 x 42 mm. By bounding boxes there is room at the screen end, low down: four standing on edge at x 24 to 163, y 448 to 542, z 212 to 356, and the fifth lying on edge at x 28 to 95, y 140 to 284, z 278 to 324. Move the mains cord coil and loom W03 as needed. Splash cover over them.
33. Motor valves ZV-1 to ZV-9, RV-01, WV-01: 92 mm high in all, body 63.5 mm long, motor box 69 x 61 mm. Sizes from a manual of the sister model, so still to be measured on a real one. The other maker's valve (Atlantic Valves BVS4CE) publishes a drawing: 102 mm in all, 84.5 mm above the pipe center. Both fit under the 104 mm limit.
34. Nine outlet check valves: not inside. Each sits on the crop hose just outside the panel and comes with the hose. Nothing to draw, but show one if there is room in a picture. They do not count in the 1,000 mm, like the hoses.
35. Converter PS-02: leave it upright and turned to the side on its bracket. The maker's manual allows only upright mounting with the input terminals down, 40 mm free above and 20 mm below. Please check that the input side is down.
36. Pump tubes: your sizes are right. Stock lines 3.2 mm inside (6.4 outside), acid, EC, fine acid and pH up lines 1.6 mm inside (4.8 outside). diagrams/tube_list.csv now says the same.
37. Vacuum breaker VB-W: leave it where it is. Reasons are in calcs/v3_layout3_answers.md.
38. Mixing tank scale: stays the 22 mm high cell you drew, with the four overload stops.
Items 1 to 41 are in the model (item 16 is the crop kit), checked 22 December 2026.
Recheck afterwards: length 1,000 mm, width 610 mm, height, clashes, tilt, pump and tray service paths, push at the top (goal 1.15 or more), tray pulled out full.

Next small round, control box only, from comparing the model with the parts list. DONE. Item 41 added eight holes to sheet 160.
39. K1 and K2: replace the two 16 mm relays at y 232 and 249 with two contactors, 45 mm wide, 58 mm high, 59 mm deep (Carlo Gavazzi CGMS-9D-24S-01). On the same rail there is room from y 300 to 390 once the network switch SW-1 is gone.
40. Take out SW-1 (controller and screen are joined by one cable) and the buffer module PF-1 (not in the wiring; all valves close without power and the totals are stored). Move the temperature sensor TE-1 to y 232.
41. In PF-1's place show OS-1, the outlet check processor of the prototype: a second controller like PLC-1, 70 mm wide. Not placed yet for the prototype: the board with seven stepper drivers and the two-pump speed driver. They fit between the pump motors inside dry box DB-01 (gaps about 125 mm wide, 116 mm high); show them as two boxes of 100 x 100 x 30 mm.

From the circuits of our own boards, 22 December 2026. OPEN. Item 42 and items 46 to 49 are final: board SB-1 has its layout. The sizes in 43 to 45 are still guesses.
42. Dry box DB-01: take out both driver boards of item 41 and their eight holes. Put in board SB-1: electronics/SB-1_pump_board/SB-1_pump_board.step, 130 x 90 x 1.6 mm, tallest part 13.6 mm above the underside. Center x 370, z 699, between pump motors A and B (4.8 mm free on each side). Back of the board at y 132, parts toward the front, the row of seven small plugs at the top. In the file the board lies flat with its parts up and its left edge at x 30, upper edge at y -30.
43. Control box: input guard SP-1, about 100 x 70 x 25 mm, in place of the bought reverse guard, close to the breaker CB-1.
44. Scale board WB-1, about 70 x 45 x 20 mm, in a splash-proof box near the scale.
45. Production only, not to be drawn for the prototype: controller PLC-1 (about 300 x 88 mm on the rail) and safety board OS-1 (about 150 x 88 mm) in place of the two bought controllers, their modules and the watchdog relay; screen of 7 in instead of 10.1.
46. DB-01 becomes a tray and a lid, because no board goes in through the 43.5 mm pump openings. Shapes: drawings/step/NDM3-160 (tray, x 205 to 715, y 75.5 to 142, z 644 to 764, opening 484 x 76) and NDM3-180 (lid with the three pumps, x 205 to 715, y 72 to 74, z 644 to 746). The box keeps its place and outer size. The lid is lower than the tray because the front cradle rail and the inside light stand in front of the top 18 mm. Foam seal between them, 13 mm wide, 1.5 mm thick when closed.
47. 12 button head M4 x 12 screws with sealing washers through the lid at x 211.5, 330, 400, 520, 590 and 708.5, z 650.5 and 739.5, and 12 M4 rivet nuts in the rim (body 6.7 mm, 11.8 mm deep behind the rim). Move the three pump tags down onto the lid, clear of the screws at x 330, 520 and 708.5.
48. Four pressed standoffs M3 x 8 on the rear wall at x 309 and 431, z 658 and 740, flush at the back, so no screw heads behind the box. The M5 screws of the manifold hangers stay.
49. Cable entries: 50 mm hole in the left end of DB-01 at y 108.5, z 704, with a rubber entry 60 mm wide that stands out 12 mm (35 mm are free up to the mounting plate); 25 mm hole in the rear end of DB-02 at x 800, z 735, entry 32 mm wide, 12 mm out. About 11 cables run into DB-01: fuses F5, F6 and F7 with K3, F1 with data line B1, both water pumps, the lights and the four motors of DB-02. Let them hang below the entry. Loom W03 passes there and needs to move a little.
Checked against layout 3: nothing but the front door and the two loose cables of AT-03 and AT-04 is in the way of the lid when it comes 80 mm forward, a screwdriver reaches all 12 screws once the tags are moved, no part is closer than 4 mm to the board, and the board can be tilted in through the opening. Lead AT-03 and AT-04 beside the lid, not in front of it.
Recheck afterwards: clashes, and the weight (the box gains about 0.1 kg with its screws, seal and cable entries).
