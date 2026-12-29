# What changed in the model on 27 December 2026
On paper only. Nothing has been built, bought or measured. This version replaced the model of [26 December](changes-26-december.md). All parts were
chosen by the design threads, not by the owner. Millimetres, finished model coordinates.

| Part | Before | Now | Source |
|---|---|---|---|
| K-1, K-2 | Carlo Gavazzi CGMS-9D, 45 x 58 x 69 | Siemens 3RT2017-1BB42, 45 x 58 x 73, with its own shape, terminals and marks. 14 stay free to the screen electronics | [Siemens data sheet](https://docs.rs-online.com/ab70/0900766b814bb735.pdf) |
| F-1 fuse block | screws in typical places | four M4 screws, 63.5 x 160.8 apart; holes in the back panel to match | [Powerwerx](https://powerwerx.com/blue-sea-5032-12-circuit-split-fuse-block) |
| Fuses in F-1 | F5 and F6 in the 5 A color, others in like colors | the usual blade fuse colors: 1 A black, 2 A gray, 3 A violet, 4 A pink. F1, F3, F5, F6 are 4 A | wire_list.csv |
| SF-02 outlet filter | 14.7 inside, 18.5 outside | 17 inside, 16.2 outside. 27 stay free to controller OS-1 | [DamenCNC](https://www.damencnc.com/en/sk-3237-300-blue-e-outlet-filter/a1802); Rittal's part description also says 16 |
| Wall plug | plain block, 43 x 114 x 42.5 | Leviton GSRM1: body 42.5 x 115.1 x 43.9, with blades, face, cord nut, four screws and buttons; yellow. Two loops of the coiled cord move apart to make room for the blades | [Leviton drawing](https://leviton.com/products/gsrm1) |
| PS-01 supply | holes 78 x 244.2 | the maker's drawing confirms them. Two oval slots midway in the flanges added | [Mean Well data sheet](https://www.meanwell.com/Upload/PDF/HEP-480/HEP-480-SPEC.PDF) |
| Fill spout over TK-W | its end at z 566, 35 above the tank rim (z 531) | end at z 571, 40 above the rim: the last straight piece 5 shorter, 23 instead of 28 from the pipe axis to the end | [Air gap table of a plumbing code](https://ecode360.com/14384869): 1.5 in (38.1) for an opening up to 1/2 in near a wall. The wall is 28 from the opening, near means under 28.5 |
| LSHH-M, both switches | Madison M8000: hexagon 14.3, 47.7 below the lid seat | Gems LS-3 142505: thread 1/8 NPT 13.4 long, hexagon 12.7, float 25.4 across, 39.7 below the seat. Places and caps (sheet 185) stay. **The switching height suits the batch:** it switches 20.6 below the seat, which is 190 above the tank bottom. A 19 L batch stands at 174.5, so it trips at about 20.7 L, 15 above the normal level and 12 below the tank's roof. Nominal values for water | [Gems drawing at Branom](https://www.branom.com), [data sheet](https://www.farnell.com/datasheets/257019.pdf) |
| DP-A, DP-B, DP-C | Kamoer KCM-B163, pump tube 3.2 x 6.4 | Kamoer KCM-B253, pump tube 4.8 x 8.0. Body, motor, cutout and holes stay | pump work, 27 December 2026 |
| DP-D, DP-E | Kamoer KCM-B146, pump tube 1.6 x 4.8, three rollers | Kamoer KCM-B196, pump tube 2.4 x 5.6, six rollers. | pump work |
| Reducers at DP-A, DP-B, DP-C | none | Eldon James C3-2NK7, 4.8 to 3.2, 33 long, 6.3 across: six, behind both ports. The pump tube 4.8 x 8.0 makes the bend and the reducer sits in the level stretch; the smallest gap is 1.4, between the tube and the lid edge of the pump box | [C3-2NK7](https://eldonjames.com/product/c3-2nk7/) |
| Reducers at DP-D, DP-E | none | Eldon James C1.5-1-200NK7, 2.4 to 1.6, 19.6 long, 3.6 across: two, behind the outlets. Above the inlets there is no room, so the suction lines L-SD and L-SE are 2.4 x 5.6 tube, with 2.4 barbs on the bottle couplers and a tee 2.4 x 2.4 x 1.6 for L-SF. Eight reducers in all, not ten. | [C1.5-1-200NK7](https://eldonjames.com/product/c1-5-1-200nk7/) |
| Rail devices PLC-1, OS-1, PS-02 | their housings run through the rail | a slot for the rail in their backs | seen while checking |

BF-1 (Watts LF9D 3/4, about 114 x 65 x 65) sits at the house tap, outside the machine, so the model does not show it.

## Circuit boards
- **SB-1** (revision C) and, in the crop kit, **NB-K** (revision C): only part values changed. All 205 and 100 shapes of the new boards were compared with the
  old ones and are the same.
- **PLC-1 and OS-1 are not in this model.** It shows the prototype, which uses bought controllers (Arduino Opta) in their place. So the new plug J101 on PLC-1
  and the taller safety relays K2 and K3 on OS-1 are not drawn, and the lead of sensor TT-R ends at the bought controller.
- **Not confirmed:** the hole pattern of those relays (TE SR2M) on OS-1. It is the usual 5 mm pattern; the maker's own drawing could not be opened.
  Compare before ordering.

## Checked
| | 26 December | Now |
|---|---|---|
| Collisions | 0 in 3,034 pairs of neighbors | 0 in 3,092 |
| Parts | 2,164 | 2,205 |
| Length x width x height, mm | 997.1 x 609.5 x 1,079.5 | the same |
| Weight empty / full, kg | 168.5 / 227.9 | 168.8 / 228.1 |
| Center of gravity, full, height | 561 | 561 |
| Tips over at, worst case | 20.0 degrees | 20.0 degrees |
| Push at the top, empty | 325 N | 326 N |
| Top controller in a 40 C room | 46 to 48 C | the same: no heat source changed |

The frame is unchanged and carries 0.1% more weight, so the frame figures in [next-revision-check.md](../../calcs/strength-and-heat/next-revision-check.md) stay valid.
The outlet filter reaches 2.3 deeper into the box: 27 stay free in front of controller OS-1, 29 before.

## Drawings
Sheet 156 (back panel) got four tapped holes for the fuse block. No other drawn part changed.

## Part numbers
New parts are P2219 to P2264. All changes: [changed_part_numbers_27-december.csv](changed_part_numbers_27-december.csv).

## Still assumed
Mains entry box XB-1 (an electrician picks it), and the parts under "Still assumed" in [changes-26-december.md](changes-26-december.md).
