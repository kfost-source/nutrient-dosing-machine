# What the realistic model found, for the design files
Open points for the parts list, the requirements and the diagrams. They are being worked through, and those files do not reflect them yet. All items 1 to 15 and 17 to 19 of 3D_MODEL_CHANGES.md are in the model.

## Where the list did not fit as written
1. Casters (item 2). Moving them 15 mm out leaves the wheel contacts 425 mm apart with braked casters (offset 40 mm), short of the 428 mm asked for. They are 20 mm further out (centers y 22.5 and 537.5), which gives 435 mm. The caster holes then miss the frame tubes, so each caster bolts to a 110 x 106 x 10 mm steel adapter plate, and the plate to four tapped sleeves in the tubes. The rubber pad is 8 mm. Together this lifts the machine 9 mm. New parts: 4 plates, 16 countersunk M8 x 34 screws.
2. Control box (items 5 and 8). Six controller modules side by side are 420 mm, wider than the 400 mm box. They now stand in one upright column. Ask the maker whether the controller may be mounted that way and at what temperature. The converter has more than 40 mm of free air above and below.
3. Vacuum breaker (item 7). 150 mm above the highest filler would be about 1,185 mm, over the 1,100 mm limit. It sits as high as fits, just under the deck, and the wand clip now holds the wand tip 9 mm above the stock tank lids. When the wand is dipped into a filled tank the breaker is below the tank rim, so the check valve and the trigger valve are the protection then. Please judge whether that is enough.
4. Acid cabinet (items 12 and 19). The acid cap stood above the deck, so a lock on the door alone would not have hidden it. A hinged cover with the cam lock now covers it. The two doors nearby also have a key-lock latch each. New part for the parts list: cover, two hinges.
5. Hood and tray (item 13). The hood is 8.5 mm shorter for a 25 mm gap behind it; its pull has 38 mm under the handle. The tray handle has 26 mm inside. Tray stops let it out about 460 mm.
6. Tray slides (item 1). 45 mm ball slides fit beside the pan only if the pan is about 16 mm narrower (664 mm). It still holds more than 25 L on a 2 degree slope; see layout3_results.json.
7. Mixer (item 18). At 165 mm it fits. Order along L-10: wand branch, fine acid, pH up, mixer.
8. Motor valves (item 17). Modelled 69 x 45 x 110 mm, sizes assumed. The lower row clears the upper row by about 8 mm. A valve more than about 104 mm from the pipe center to its top would not fit under the upper row. RV-01 and WV-01 fit too.
9. Converter PS-02. The Mean Well DDR-480B-24 is 129.2 mm deep. Only about 114 mm is free between the rail and the door of the 150 mm deep box, so it cannot stand on the rail the normal way. It is drawn turned sideways on a side bracket, with more than 40 mm of air above and below. Its data sheet does not say that this is allowed. Smallest changes if it is not: a 200 mm deep box, or a flatter converter.

## Other things to pick up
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
