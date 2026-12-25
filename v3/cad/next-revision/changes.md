# What changed in the model, and what has to follow
24 December 2026. On paper only. "Follow" means it is still to be changed when this version takes over.

## Changes the owner chose
- **Filter fan** SF-01 in the floor of the control box and outlet SF-02 on its side. The AT-04 probe box and its shelf moved 85 mm to the rear.
- **Closed top tubes**, 25 x 25 x 2.5 mm, with end caps, 4 welded bosses for the lifting eyes and 8 for the handles.
- **Threshold ramps**, four, stored on the steel plate under the drip tray.

## Real part sizes
| Part | Change |
|---|---|
| Safety relay SR-1, watchdog relay WD-1 (Dold) | on a short rail of their own straight on the back panel, clear of the screen |
| Main switch QS-1 (Blue Sea 6004) | sunk 20 mm into the door in a square cup, so the machine stays 997.1 mm long. Both supply cables moved |
| Acid scale WT-02 (Laumas ALLUE) | true size, 14 mm more height. Bottle, coupler and acid cover are 14 mm higher |
| Drip tray slides (Accuride CH3832E) | studs at the maker's holes, and two front brackets on the posts |
| Fine pumps DP-F, DP-U (Boxer 9QX) | true size, three holes each, new cut-outs in box DB-02 |
| Pressure switch PT-01 | **another part:** Gems PS61, stainless, instead of Dwyer A6, whose maker says it is not for water |
| High level switch LSHH-M | **another part:** two Madison M8000 in raised caps on the tank lid, instead of the side-mounted M8700 |
| Fill valve relay K-6 | **new:** Phoenix PLC-RSC-24DC/21 (2966171), 6.2 x 80 x 94 mm |
| Outlet bulkheads (John Guest PP1216W), lamps, horn, reset button, beacon, leak sensor, breaker, relays, contactors, terminals | true sizes. 38 terminals of 5.2 mm, there were 44 |
| 12 V converters PS-03 and PS-04, isolating hub | added; they were in the parts list but not in the model |
| Module PLC-1.5 | taken out; it had already left the parts list |
| Labels of the 1 L bottles | 0.1 mm clear of the bottle, so programs show no stripes |
| Circuit boards SB-1, WB-1, SP-1 | corrected boards from `electronics/next-revision`. Not checked by an engineer, not ready to order |

## Not chosen by the owner yet, and easy to undo
**The wall adapter PS-01 leaves the cart** and hangs at the wall. In its place the cart has the supply inlet XS-1 (Bulgin PX0931/02/P) with bracket and cap.
Only 24 V then comes to the machine, which looks easier to get approved for homes. To undo it, put the group `PS-01` of the current `v3_model.py`
back and leave out the `XS-1` lines. The adapter stays part of the product and of its price.

## Why two level switches and a relay
The fill valve takes 0.42 A and the new switch may switch only 0.28 A at 24 V. So switch 1 (closed while dry) feeds the small relay K-6, and the
contact of K-6 is in the supply of valve FV-01. Switch 2 goes to controller input I4. The water still stops without any program.
**Weak point:** if the contact of K-6 welds shut, nobody notices until the tank is too full. The regular level test must check that FV-01 really closes.

## Has to follow
- **Parts list:** PT-01 to Gems PS61 (no price yet). LSHH-M to two Madison M8000, about 27 USD each. K-6 added (no price yet). XS-1 with plug, cap and
  bracket. Screws, spacers and the switch cup.
- **Wiring list and diagrams:** LSHH-M, K-6, FV-01 and I4 as above. SF-01 on branch F1. XS-1 between adapter and main switch.
- **Changed drawings:** 101, 102 (post holes), 109, 110, 111 (top tubes), 122, 124 (acid scale), 130 (box mounting plate), 132 (deck holes), 133 (outlet panel),
  139 (acid cover), 161 (DB-02). 100 and 002 show the whole frame and machine. 178 is the moved shelf, same shape.
- **Drawings no longer needed:** 147 (handle backing plate), 168 (adapter tray, if XS-1 stays).
- **New drawings:** top rail end cap, lifting boss, handle boss, tray slide front bracket, level switch cap, scale spacer, main switch cup, supply inlet
  bracket, ramp. Holes in the mixing tank lid. Cut-outs in the control box and its door.
- **Building guide:** steps 5.4, 5.8, 7.3, 7.6, 8.5, 9.3.
- **README of Version 3:** weights, and the line "Model behind the parts list".

## Still assumed
- Hole for XS-1, 37 mm: the maker's drawing decides.
- Outlet SF-02 is 33.2 mm deep in all; that 18.5 mm of it stands outside is assumed.
- PT-01: the width of its hexagon, 22.2 mm, is read off the drawing. No drinking-water listing was found for it: ask Gems.
- Whether the M8000 still switches safely at the 9 mA of the relay: ask Madison.
- Stock tank valves, tube adapters, air pumps, motor valves and the probe box still have the sizes of the current model. Measure one of each.
