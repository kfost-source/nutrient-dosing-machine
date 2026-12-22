# Answers to the points the realistic 3D model raised
22 December 2026. The points are in cad/layout-3/notes-for-the-design.md. Hand calculations and makers' papers only; nothing was measured on real parts.

1. Casters: the 20 mm offset, adapter plates, sleeves and 8 mm pads are accepted. They are in the parts list and on sheets 114 and 115.
2. Controller modules in one upright column: the maker's data sheet gives -20 to 50 C and says nothing about position. Open for the prototype: measure the temperature of the top module. The production machine uses one own board, so the question ends there.
3. Vacuum breaker: enough as drawn. The house supply is protected by the open air gap at the small water tank, not by this breaker. What the breaker guards is only our own 3.5 L of clean water. For stock to be drawn back into it, the wand must be dipped in a full tank, its trigger held open, the motor valve WV-01 open with the pump off, and the check valve CV-W stuck, all at once. If it still happened, the next batch's conductivity check would see it. Rule kept: the breaker is not counted as a guard while the wand is dipped.
4. Acid cover, two hinges and keyed door latches: added to the parts list, sheet 139.
5. Hood and tray gaps: accepted. The tray stops about 460 mm out. The earlier 350 mm stop was for plastic strips and is withdrawn.
6. Slides with a 664 mm pan: accepted, because a full tray then runs straight instead of drooping 12 mm. It holds 28.6 L on a 2 degree slope, against 25 needed.
7. Order along the water line: accepted as drawn.
8. Motor valves: about 92 mm high in all by a manual of the sister model, 102 mm for the second source. Both leave 18 mm or more under the upper row. Measure one before the panels are cut.
9. Converter: the maker's manual allows only upright mounting, input terminals down, and 40 mm above, 20 mm below, 5 mm beside. Turned to the side about its upright axis it still meets that. A flat 41 mm converter (Mean Well RSD-500B-24, 420 W) is the fallback; it costs 316 instead of 217.
10. Scale: the plate is larger than the 250 x 350 mm the maker allows for a load that may stand anywhere. Our tank always stands centered between stops, so the cell never sees a corner load in use. Prove it with a corner test. A cell for 400 x 400 mm is about 40 mm high and would raise the tank, so it stays the second choice.
11. Outlet check valves: on the crop hose, just outside the panel.
12. Stop button cup, EC blocks, pH pockets, 26.9 mm outlet holes: accepted and drawn.
13. Probe transmitter boxes: a place for all five is found at the screen end (item 32 of 3D_MODEL_CHANGES.md).
14. Tube bores: the pump tubes decide. Stock 3.2 mm, all other dosing lines 1.6 mm. Pressure loss stays under 0.1 bar (1 m of line). A 1/16 to 1/8 in reducer sits before each small check valve.
15. Air pumps and their tubes: accepted as drawn.
16. Push test: 1.07 is thin. A 5 mm steel plate under the base brings it to about 1.20 (v3_push_test.py). It adds 14 kg; the weight targets were waived by the owner.

## Second round, after items 20 to 38 went into the model
The points are under "Round 2" in cad/layout-3/notes-for-the-design.md. All 15 changes are accepted as modelled.
- Outlet manifolds: sheets 202 and 208 stay as they are; the holes for them are now on sheet 134.
- Dosing manifold: the ports stay where sheet 201 has them. The two hanger plates are sheet 179. Low-height elbows (barb to 1/8 in pipe thread, 14 mm at most) join lines A, B and C.
- Bay divider, front door, tray, shelves, frame: the sheets are drawn again from this model, with nothing added by hand except the cable gland holes in the two pump boxes and plain holes in place of threads.
- Probe boxes: tray, cover and shelf are sheets 176, 177 and 178.
- Level strip: 338 mm long, not 372, with the chip on its top end. It still reaches above the full mark of 8.5 L.
- Fuse block, main switch, strainer, tray slides, motor valves: the assumed sizes are on the list "Measure before cutting" in README.md.
- Weight 161.5 kg empty and 220.9 kg full: joints and handles checked again (v3_joint_layout3.py). Joints 3.2, frame 4.7 at the threshold. A handle may not lift the full machine (2.8).

What the comparison with the parts list showed:
- The outlet fittings and the 11 check valves on the list were for 3/8 in outside tube. Our tubes are 1/2 in outside and 3/8 in inside. Now John Guest PP1216W and 1/2SCV. The holes in the model and on sheet 133 were already right.
- In the model or the diagrams but missing from the list, now added: contactors K1 and K2, breaker CB-1 (20 A), main fuse F0, hand shutoffs HV-A to HV-C, the light on top BC-01, the paddle, the mains cord, the sensors for box temperature and pump current.
- One cup too many was on the list: 3, not 4.
- Items 39 to 41 of 3D_MODEL_CHANGES.md (contactors, outlet check controller, driver boards) went into the model after that. The two driver boards add eight screw holes in the back of the stock pump box, sheet 160. They are for the prototype only; the production machine has one own board.
