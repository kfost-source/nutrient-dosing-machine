# The three fixes: geometry for the 3D model
24 December 2026. Chosen by the owner. For the next revision of `cad/layout-3`. Millimetres, finished model coordinates, the same as
`layout3_parts.json`. Weights are calculated. Fan and filter sizes are the maker's; everything else is our own design. Not built.

## 1. Filter fan and outlet filter (Control box)
The outlet cannot stand on the y 80 side: the wand hose is 9 mm from the wall and the frame of the fan stands out about 18.5 mm.
The fan goes under the box, the outlet high on the opposite side, so the air crosses the whole box.

| | Fan `SF-01 filter fan, Rittal 3237.724` | Outlet `SF-02 outlet filter, Rittal 3237.300` |
|---|---|---|
| Wall | box floor, outside face z 403.7 | side y 480 (care cabinet side, above the cabinet) |
| Center | x 78, y 165 | x 80, z 935 |
| Square cut-out | 92 x 92: x 32 to 124, y 119 to 211 | 92 x 92: x 34 to 126, z 889 to 981 |
| Frame outside | 116.5 x 116.5, 18.5 out: x 19.75 to 136.25, y 106.75 to 223.25, z 385.2 to 403.7 | 116.5 x 116.5, 18.5 out: x 21.75 to 138.25, z 876.75 to 993.25, y 480 to 498.5 |
| Body inside | 92 x 92, 46 deep: up to z 449.7 | 92 x 92, 14.7 deep: down to y 465.3 |
| Total depth | 64.5 | 33.2 |
| Weight | 0.21 kg | 0.12 kg |
| Color | RAL 7035 | RAL 7035 |

How the outlet's 33.2 mm divides between outside and inside is assumed (18.5 out, as on the fan). The maker's drawing decides.
Air path: keep 40 mm free above the fan (z 450 to 490) except the lower ends of the converter bracket and the door lock bar.
Wire: two single wires, 24 V, 0.06 A, from the always-on branch F1, always running. No program is needed.

Has to move or go:
- **Probe box AT-04** with its shelf, two straps and labels: 85 mm toward the rear, to y 227 to 367. Otherwise it closes the fan. Its cables
  get shorter: they leave the box at y 364 to 371 and join loom W04 at y 456 as before.
- **Wall plug, mains cord and hook** (top at z 381, y 115 to 145): out with the adapter if PS-01 leaves the cart, otherwise below z 340.
- **PLC-1.5, the A0602 module**, with its screws, name and lights: not in the parts list any more ("The analog module is no longer needed").
  Please confirm with the wiring list, then take it out. The fan fits either way.

Check: panel stud nut at y 120, z 434 (x 126.2 and up) is 2 mm from the fan body. Stud nut at y 440, z 974 is behind the outlet, 18 mm away.

## 2. Closed top tubes and lifting bosses (Frame, Handles)
| Part | Box | Section | Weight |
|---|---|---|---|
| `Top rail front` | x 170 to 910, y 0 to 25, z 984 to 1009 | closed 25 x 25 x 2.5 tube, was a folded channel | 1.32 kg |
| `Top rail rear` | x 170 to 910, y 535 to 560, z 984 to 1009 | same | 1.32 kg |
| `Top cross 170` | x 170 to 195, y 25 to 535, z 984 to 1009 | same | 0.91 kg |
| `Top cross 885` | x 885 to 910, y 25 to 535, z 984 to 1009 | same | 0.91 kg |
| 4 `Top rail end cap` | in the rail ends at x 170 and x 910, flush | 20 x 20 x 2.5 plate, welded all round | 0.008 kg each |
| 4 `Lifting boss` | centers x 182.5 and 897.5, y 95 and 465, z 984 to 1012 | bar 20 mm, 28 long, tapped M10 right through, welded to the tube top and bottom | 0.052 kg each |
| 8 `Handle boss` | at the handle bolts: x 182 and 898, y 16, 64, 496, 544, z 984 to 1009 | bar 12 mm, 25 long, tapped M6, welded top and bottom | 0.017 kg each |

- Material 316. The crosses are welded all round to the rails, full wall thickness; the posts all round to the underside of the rails.
- The lifting boss passes the deck and ends flush with it (z 1012), so the eye's collar sits on steel and not on aluminium. Deck holes 21 mm.
- Move the four eyes 0.5 mm, from x 182 to 182.5 and from 898 to 897.5. The 4 M10 nuts go.
- The 4 handle backing plates and 8 handle nuts go: a closed tube has no way to reach them. The M6 x 25 bolts go into the handle bosses.
- Bosses at y 16 and 544 stand in the rail at its joint with the cross: weld the boss first, then the cross.
- Rivet nuts for skins, doors and hinges stay where they are; the wall under them is 2.5 instead of 1.5 mm.
- Net weight: about +2.5 kg on top.

## 3. Threshold ramps (new group, `Ramp`)
Four loose wedges `Threshold ramp, 20 mm`, one before and one after the threshold in each wheel track.
- Solid rubber, 65 to 75 Shore A: 180 wide, 125 long, 3 mm high at the foot, then a straight slope to 20 mm at 122 mm, flat for the last
  3 mm. 5 mm wide grooves 2 mm deep across the slope every 15 mm. About 0.29 kg each, 1.2 kg together.
- Stored under the drip tray, on the steel base plate (z 168) between the base cross tubes at x 380 and x 620: two stacks of two, each pair
  lying slope on slope: x 422 to 602, y 100 to 225 and y 335 to 460, z 168 to 191. The tray pan starts at z 211. The gap from y 225 to 335
  and the plate's drain holes at y 180 and 380 (x 315 and 615) stay open.
- Pull the empty tray out to reach them.

## Numbers with the fixes
- Lifting straight up, one sling slack, full: factor 4.3 to 4.6 (was 1.4 to 1.6). One eye with boss: 38 to 102 MPa for each 1,000 N.
- Slings at 45 degrees to one hook, full: 1.9 to 2.8. Use a spreader frame.
- Threshold with the ramp, full, 0.5 m/s: about 1.3 to 1.5 kN on a wheel, factor 3.8 to 4.6. Pushing one axle up it takes about 150 N.
- Control box in a 40 C room: 46 to 47 C at the top controller.
