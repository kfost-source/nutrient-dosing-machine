# Corrected circuit boards, waiting to replace the ones in the folder above
**NOT CHECKED BY AN ENGINEER. NOT READY TO ORDER.** Made 24 December 2026, drawn and checked by computer only. Nothing has been made or measured.

Seven boards with the faults corrected that a review found. They have the same outlines, screw holes and plugs as before. They are kept apart because the FreeCAD, Blender and Onshape models still show the boards of the folder above, and all three have to change together. [changed_parts.csv](changed_parts.csv) lists every part that was added, removed, turned or given another shape, with its place.

| Board | Revision | What changed |
|---|---|---|
| SB-1 | A to B | The current of each water pump is measured by a 10 mohm resistor and an amplifier (0.5 V for each ampere). Before, it came from the driver chip, whose signal can be wrong by several ampere and can damage the processor. Bigger sense resistors for the four smaller dosing pumps, because the driver was set below the 1 V where it is exact. Light fuse for 60 V |
| WB-1, LT, LT-W | A to B | 1 ohm in series with the output capacitor of each LM2936 supply, and less bare ceramic beside it. The maker asks for 0.3 to 8 ohm. Without it the supply can swing |
| NB-K | A to B | The same 1 ohm. Probe line: a digital isolator (TI ISO7762F) in place of the light coupler, which was too slow to rely on. 3 mm between the two sides on every layer, now a rule in KiCad. Probe fuse for 60 V that holds in the heat |
| OS-1 | B to C | The same 1 ohm, isolator and 3 mm. Watchdog B needs a quarter of the current from its light coupler, so an old, weak coupler still works |
| PLC-1 | B to C | The same 1 ohm, isolator, 3 mm and fuse. Cooler diode in the 5.1 V converter |

SP-1 (revision B), LD-1 and LR-1 are in the folder above. The programs in ../../controls match the boards of this folder.

## Checked
- KiCad's electrical and layout rules: 0 errors on all seven
- check_results.txt: 151 checks of the circuits, all pass. 27 of them are new. On the boards of the folder above 19 of the new ones failed, so they do find these faults
- layout_results.txt: 148 checks of the layouts, all pass. They found one weak place in the first draft of SB-1, copper that would have become 41 C warmer; it is now 14 C at most
- Watchdog B in ngspice, 1,024 combinations, now with a weak and a strong coupler: lets go after 0.62 to 0.91 s, never by mistake
- The programs on a simulated chip: 34 tests of the small boards and 14 of PLC-1, all pass

## For the engineer to decide or confirm
1. The valve chips ITS4141N on PLC-1 switch on at 3.0 V at most, and get about 3.15 V. It works on paper with little to spare
2. The surge clamps on the 24 V lines against the ratings of the chips behind them
3. The 1.1 A fuse of the screen holds only about 0.7 A at 60 C
4. A welded relay contact on OS-1 shows only in the monthly test
5. The 1 ohm and 47 uF of the LM2936 supplies: test for swinging on the first boards, hot and cold
6. Heat in the box: calculated with 55 C air

## For the 3D models
No outline, screw hole, plug or tall part changed. Only small flat parts did, and the printed revision letters. When the models change, use the .step file of each board here.

Run as described in ../README.md. check_boards.py takes SP-1, LD-1 and LR-1 from the folder above.
