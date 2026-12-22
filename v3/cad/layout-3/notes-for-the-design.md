# What the realistic model found, for the design files
What the 3D model found for the rest of the design, newest round first. The answers are in calcs/v3_layout3_answers.md, and the design files have been changed to match.

# Round 4: items 42 to 44 and 46 to 54 are in the model
Checked here: every named place is free. 0 clashes in 2,775 pairs. Item 45 is not drawn. The z heights below are heights above the floor.

What was added, or done a little differently:
- Items 46 to 48: tray, lid and board stand where the list says. The three pump tags are now 32 x 11 mm, at z 722, right of each pump, clear of the lid screws.
- Item 49: 11 cables of 4 mm go through the entry of DB-01, in three rows. They bend down 5 to 15 mm outside the rubber and join loom W03 at z 636. W03 now runs down at y 155 instead of 120, behind the entry, and forward again below it. The four motor cables of DB-02 leave its rear end and join loom W01, 8 mm clear of the rear skin.
- AT-03 and AT-04: they run to the left just below the box at z 620 to 626, not beside the lid. That leaves the lid free. WV-01's cable ends 50 mm lower.
- Item 43: SP-1 needs a rail holder for a 100 x 62 mm open board. No part number yet. The back of the board is at x 105, 13 mm in front of the rail. It has four ring lugs M4 and their wires to the duct.
- Item 44: the lid of the WB-1 box faces the rear, so it opens once the rear skin is off. Three M12 glands on the left as seen from the front. Two M4 x 16 screws from below through the tank shelf at x 260 and 320, y 529.5, on 5 mm spacers: two 4.3 mm holes to add to the shelf's sheet. Placed further back they would hit the shelf rail.
- Items 50 and 51: free as listed. No cable is drawn at the heads of the four strips. LT-W's head stays 2.3 mm from the rear skin.
- Item 52: seven 4.5 mm holes in the deck, centers x 265.6, 447.6 and 629.6 at y 186.9; x 768.5 at y 261.6, 366.6 and 471.6; x 776.6 at y 227. The wires from the lights to LD-1 are not drawn.
- Item 53: LD-1 hangs on spacers: 5 mm and M3 x 10 screws into the cradle cross tubes at x 376 and 544, 20 mm and M3 x 30 screws with nuts through the cradle plate at x 206 and 714. Two 3.3 mm holes to add to the cradle plate at y 31.5. The nut sits in front of the stock tanks.
- Item 54: in zone-kit/cad. The kit box now is a real box: 3 mm walls, lid, seal, four M4 lid screws, four posts for the board, two cable glands. 52 parts, no clashes, 20.6 kg. The two probe cables enter 15 mm lower. In the main picture the lid is lifted; a second picture shows the board.

New small parts for the parts list: 11 leads in DB-01 (three from its own pumps come on top), rail holder for SP-1, four ring lugs M4 with screws and nuts, spacers and screws for LD-1, scale box screws and spacers.

Not on the boards: chip U1 and fuse F1 on SB-1 and choke L1 on SP-1 have no shape in the board files, so they are missing in the model too. L1 is about 17 x 17 x 7 mm and there is room for it.

Numbers that changed (old figure in brackets): 162.2 kg empty (161.5), 221.6 kg full (220.9), caster load 73.9 kg (73.6). Of the 0.7 kg, 0.4 kg are cables. Unchanged: size 997.1 x 609.5 x 1079.5 mm, tilt 20.0 degrees at worst, 312 N at the top, factor 1.25, tray volume. Frame factors: full 9.9 standing, 4.7 on three wheels, 4.7 over a threshold, 32.4 lifted; empty 12.3, 6.4, 6.3 and 50.8.
157 of 668 shapes keep a small sharp edge, most of the new ones at cable ends. The small parts on the circuit boards are not counted. The light STEP file is now 92.5 MB, close to the 95 MB limit.

The design files give the new figures too, and tools/check_numbers.py passes.

# Round 3: items 39 to 41, answered (the driver boards of item 41 are gone again, see round 4)
- K-1 and K-2 are contactors, 45 x 58 x 59 mm, at y 300 to 345 and 345 to 390. K-3 and K-4 stay at y 266 and 283. TE-1 is at y 232.
- SW-1 and PF-1 are out. OS-1 stands in PF-1's place, y 361 to 431, on the same rail.
- The two driver boards are in DB-01, on the back wall between the pump motors, centers at x 370 (stepper drivers) and x 552 (speed driver), z 704. New small parts: 8 nylon standoffs M3 x 6 mm and 16 screws M3 x 4. DB-01 gets eight 3.2 mm holes in its back wall, at x 324, 416, 524.5 and 579.5; z in layout3_parts.json. The hole pattern of the speed driver is assumed, so drill after measuring the board.
- The speed driver is 84.5 x 62 mm by a seller's page, smaller than the 100 x 100 mm reserved.
- Weight goes up 0.3 kg. Size, worst tilt (20.0 degrees), push factor (1.25) and tray volume stay the same. The design files give these numbers too, and tools/check_numbers.py passes.

# Round 2: items 20 to 38 are in the model
Places are in layout 3's coordinates as in layout3_parts.json.

## The four points to confirm
- Item 28, ballast plate: the turning wheels clear it by 38 mm at every angle (wheel top 125 mm, plate from 163 mm). Push at the top is now 1.25, goal 1.15.
- Item 32, probe boxes: all five fit at the screen end, after these moves. The four standing boxes keep their place. Looms W01 and W03 went through that space, so their glands moved to y 425 and y 385 and their holes in the mounting plate to y 430, z 356 and y 405, z 332. A new loom hole for the probe boxes is at y 457, z 363. The fifth box sits higher than listed, z 334 to 376 instead of 278 to 324, so that the wall adapter under it keeps about 60 mm of free air. New parts: tray, splash cover, a slotted shelf with two M5 screws.
- Item 27, shelf fold: the tubes that ran at x 745 and 750 now run one above the other at x 748.5, 3 mm clear of the fold.
- Item 35, converter: the input side is down and the output side up, with more than 40 mm free above and below. Both are now lettered on it.

## Where a listed size or shape did not fit, and the smallest change that did
1. Outlet manifolds NDM3-202 and 208: the drawn shape is a mirror image of the layout. It is used exactly as drawn and turned to fit, so the jumper pipe is at y 332.5 (was 227) and the pressure switch at y 122.5 (was 440). Keep the sheets as they are.
2. Manifold MX-01: the ports on NDM3-201 for C and D are at x 637 and 252, not over the pumps. The tubes of A and C bend a little to suit. Check valves for A, B and C now have a side barb, because there are only 14 mm under the pump box. Nothing held the manifold before: two hanger plates 14 x 90 x 2 mm on the pump box, with M4 x 45 screws and 5 mm spacers.
3. Manifolds MF-01 sit on the bay divider with eight M6 x 45 screws, nuts and 2.5 mm spacers. Divider holes 6.6 mm at y 227.5 and 437.5, z 358, 386, 478 and 506.
4. Bay divider brackets moved to y 90, 250, 338 and 384 because of the deeper manifold, and their screws into the divider are countersunk.
5. Tube L-12 rises at y 33 instead of 40, past the end of the lower manifold.
6. Inlet strainer ST-01 (item 24): IV-01, FT-01 and the fill spout moved 58.6 mm to the right. The bowl comes off downward.
7. Fuse block (item 23): the maker lists 164 x 84 mm for 12 circuits with cover, too tall for the rail. It stands on the back panel beside the converter. The main switch is low on the door, below the stop button. Its handle sticks out 25 mm, so the length stays 997.1 mm. That split of its 102 mm depth is assumed.
8. Tray slides (item 22): the maker's table gives 550 mm for the 22 in slide. It fits with 0.7 mm to spare to the rear skin. Check on a real one.
9. Scale screws from below (item 25) must be button heads: a cap screw head would hit the tray's rim.
10. Front door: the lowest hinge was partly below the door. It moved up to z 404, which also removes the stray hole.
11. RV-01 moved 4 mm to x 204, because the wider motor box touched the mounting plate.
12. Level strip on TK-W (item 20) is on its rear face, 8 mm from the rear skin. On the front face it would come within 2 mm of the weighed tank.
13. The tray drain now runs through the front to the pan with a nut and a seal inside; before, it ended in the gap.
14. The flow cells are held by M5 x 12 screws from below through shelf and feet, four per cell.
15. Outlet check valves on the crop hoses (item 34) are not drawn.

## Results
All from the finished model (layout3_results.json, frame3_results.json, edge_check.json).

| Check | Goal | Now | Round 1 |
|---|---|---|---|
| Clashes | 0 | 0 in 2,469 pairs | 0 |
| Length x width x height, mm | 1000 x 610 x 1100 | 997.1 x 609.5 x 1079.5 | same |
| Weight empty / full, kg | none | 161.5 / 220.9 | 140.5 empty |
| Smallest angle at which it tips | 15 degrees | 20.0 degrees | 18.7 degrees |
| Push at the top | 1.15 | 1.25 | 1.07 |
| Tray out, all tanks full | 1 | 3.07 | |
| Tray volume on a 2 degree slope | 25 L | 28.6 L | |
| Most load on one caster | 250 kg | 73.6 kg | |

Frame strength with the new weight, as a factor on yield. Full: standing 10.0, on three wheels 4.7, over a threshold 4.7, lifted 32.5. Empty: 12.3, 6.4, 6.3 and 51.2. The new cross beams and the ballast plate count only as weight, not as stiffness. Welds and bolts are not checked.

Edges: panels, doors, frame, caps, handles and tray are rounded or beveled, the hinge clearances in the two doors included. 133 of 636 shapes still hold a small sharp edge (edge_check.json). Most are inside or behind a panel: cable ends, pump feet and ribs, manifold bores, flats inside locks and lamps, the edge of the level strip film. What can be seen from outside: the thin straps on the probe boxes, the ribs on the beacon, and edges under 5 mm long on the caps and at the hinge clearances.

What is a real part and what is a stand-in: part-sources.csv. Still to be measured on a real part first: the motor ball valves, because their size is taken from a sister model.

# Round 1, answered in calcs/v3_layout3_answers.md
### Where the list did not fit as written
1. Casters (item 2). Moving them 15 mm out leaves the wheel contacts 425 mm apart with braked casters (offset 40 mm), short of the 428 mm asked for. They are 20 mm further out (centers y 22.5 and 537.5), which gives 435 mm. The caster holes then miss the frame tubes, so each caster bolts to a 110 x 106 x 10 mm steel adapter plate, and the plate to four tapped sleeves in the tubes. The rubber pad is 8 mm. Together this lifts the machine 9 mm. New parts: 4 plates, 16 countersunk M8 x 34 screws.
2. Control box (items 5 and 8). Six controller modules side by side are 420 mm, wider than the 400 mm box. They now stand in one upright column. Ask the maker whether the controller may be mounted that way and at what temperature. The converter has more than 40 mm of free air above and below.
3. Vacuum breaker (item 7). 150 mm above the highest filler would be about 1,185 mm, over the 1,100 mm limit. It sits as high as fits, just under the deck, and the wand clip now holds the wand tip 9 mm above the stock tank lids. When the wand is dipped into a filled tank the breaker is below the tank rim, so the check valve and the trigger valve are the protection then. Please judge whether that is enough.
4. Acid cabinet (items 12 and 19). The acid cap stood above the deck, so a lock on the door alone would not have hidden it. A hinged cover with the cam lock now covers it. The two doors nearby also have a key-lock latch each. New part for the parts list: cover, two hinges.
5. Hood and tray (item 13). The hood is 8.5 mm shorter for a 25 mm gap behind it; its pull has 38 mm under the handle. The tray handle has 26 mm inside. Tray stops let it out about 460 mm.
6. Tray slides (item 1). 45 mm ball slides fit beside the pan only if the pan is about 16 mm narrower (664 mm). It still holds more than 25 L on a 2 degree slope; see layout3_results.json.
7. Mixer (item 18). At 165 mm it fits. Order along L-10: wand branch, fine acid, pH up, mixer.
8. Motor valves (item 17). Modelled 69 x 45 x 110 mm, sizes assumed. The lower row clears the upper row by about 8 mm. A valve more than about 104 mm from the pipe center to its top would not fit under the upper row. RV-01 and WV-01 fit too.
9. Converter PS-02. The Mean Well DDR-480B-24 is 129.2 mm deep. Only about 114 mm is free between the rail and the door of the 150 mm deep box, so it cannot stand on the rail the normal way. It is drawn turned sideways on a side bracket, with more than 40 mm of air above and below. Its data sheet does not say that this is allowed. Smallest changes if it is not: a 200 mm deep box, or a flatter converter.

### Other things to pick up
- Casters are drawn as the Blickle LX-POEV 125 stop-top. Its page gives 38 mm offset, 250 kg, 65 Shore A and 150 mm height.
- Mixing tank scale. The Zemic L6D data sheet allows a platform of 250 x 350 mm at most. The plate under the mixing tank is 305 x 381 mm. Pick a larger single-point cell or go back to four small cells. Four overload stops are drawn at the corners.
- The nine outlet check valves in the cost list are not drawn. There is only about 17 mm of tube between each valve and its outlet, so use check cartridges inside the fittings or say if the panel should move.
- The emergency stop sticks out 45 mm and would make the machine about 1,017 mm long, so it sits in a yellow 20 mm deep cup.
- The EC probe tube is 75 mm, longer than the flow cells were deep, so both cells have a taller block at that probe.
- pH probes sit 13 mm lower in pockets, about 9 mm under the lowest outflow, so the tips stay wet.
- Each Seeed probe comes with a 140 x 63 x 42 mm transmitter box. Five of them are not placed anywhere yet and would not fit in the control box.
- Bulkhead outlets need 26.9 mm holes, not 22.4 mm.
- tube_list.csv gives 4.8 mm bore for the stock lines and 3.2 mm for acid, EC and pH up lines. The pump tubes in the model are 6.4 x 3.2 mm and 4.8 x 1.6 mm. Please settle which is right for the Kamoer heads.
- Air pumps AP-02 and AP-03 stand upright at the rear next to AP-01. Their tubes rise above the liquid before they enter the tanks.
- There is little to spare: width 609.5 of 610 mm, length 997 of 1,000 mm.
