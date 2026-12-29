# What changed in the model on 26 December 2026
Replaced by the model of [27 December](changes-27-december.md). This page describes the version before it.
On paper only. Nothing has been built, bought or measured. This version replaced the model of 22 December.

## Changes the owner chose
- **Filter fan** SF-01 in the floor of the control box and outlet SF-02 on its side. The AT-04 probe box and its shelf moved 85 mm to the rear.
- **Closed top tubes**, 25 x 25 x 2.5 mm, with end caps, 4 welded bosses for the lifting eyes and 8 for the handles.
- **Threshold ramps**, four, stored on the steel plate under the drip tray.
- **The power supply stays on the machine** (26 December).

## Chosen by the design threads, not by the owner
- **Sealed power supply** Mean Well HEP-480-24A (IP65, 480 W) in place of the plain adapter GST360A24. The plain one is not sealed and is rated to 90%
  humidity, the machine to 95%. It costs about 154 USD more and weighs about 1.4 kg more.
- **Its protection:** mains entry box XB-1, drip cover DC-1, divider DV-1 to the wand hose, plug with ground-fault protection, earth wire to the frame,
  two cord cleats outside. The two 24 V leads go through cable glands straight into the control box: by the model each needs about 205 of its 280 to
  320 mm to reach the main switch, so no joint is needed outside.
- **Pressure switch PT-01:** Gems PS61 instead of Dwyer A6, whose maker says it is not for water.
- **High level switches LSHH-M:** two Madison M8000 on the tank lid instead of one M8700 on the side, and the small relay K-6 (Phoenix 2966171).
- **Fuse block with two feeds** (second change of the day): Blue Sea 5032 instead of 5026, and fuse F10 in a holder of its own, Phoenix ST 4-FSI/C, on
  the relay rail beside K4. The old block had one + bar for all fuses, so the pumps and valves would have stayed live after an emergency stop. The maker
  calls the two groups of the 5032 isolated, 80 A each and 100 A in all. Left group, always on: F1 to F4. Right group, after K1 and K2: F5 to F9 and F11.
- **Converter wires** of PS-02 drawn at 10 AWG, one + and one 0 V on each side as in the wire list; there were two thin ones each.
- **Fan alarm:** sensors TT-P in the box and TT-R under it. Rail unit TE-1 is gone.

**To put the plain adapter back:** run the scripts with `PS01=GST` in the environment. That group had 0 collisions in 3,029 pairs. The parts list,
sheets 168, 191 and 192 and wiring sheet 2 must then go back too.

## Real part sizes
| Part | Change |
|---|---|
| Safety relay SR-1, watchdog relay WD-1 (Dold) | on a short rail of their own straight on the back panel, clear of the screen |
| Main switch QS-1 (Blue Sea 6004) | sunk 20 mm into the door in a square cup, so the machine stays 997.1 mm long |
| Acid scale WT-02 (Laumas ALLUE) | true size, 14 mm more height. Bottle, coupler and acid cover are 14 mm higher |
| Drip tray slides (Accuride CH3832E) | studs at the maker's holes, and two front brackets on the posts |
| Fine pumps DP-F, DP-U (Boxer 9QX) | true size, three holes each, new cut-outs in box DB-02 |
| Outlet bulkheads, lamps, horn, reset button, beacon, leak sensor, breaker, relays, contactors, terminals | true sizes. 38 terminals of 5.2 mm, there were 44 |
| 12 V converters PS-03 and PS-04, isolating hub | added; they were in the parts list but not in the model |
| Module PLC-1.5 | taken out; it had already left the parts list |
| Circuit boards SB-1, WB-1, SP-1 | corrected boards. Not checked by an engineer, not ready to order |

## Why two level switches and a relay
The fill valve takes 0.42 A and the new switch may switch only 0.28 A at 24 V. So switch 1 (closed while dry) feeds the small relay K-6, and the
contact of K-6 is in the supply of valve FV-01. Switch 2 goes to controller input I4. The water still stops without any program.
**Weak point:** if the contact of K-6 welds shut, nobody notices until the tank is too full. The monthly test must check that FV-01 really closes.

## Checked
| | Before | Now |
|---|---|---|
| Collisions | 0 in 3,032 pairs of neighbors | 0 in 3,034 |
| Length x width x height, mm | 997.1 x 609.5 x 1,079.5 | the same |
| Weight empty / full, kg | 162.5 / 221.9 | 168.5 / 227.9 |
| Tips over at, worst case | 19.9 degrees | 20.0 degrees |
| Push at the top, empty | 312 N | 325 N |

**Repeated with the sealed supply:** frame strength, tipping, heat in the control box and the supply's own power. All meet the goals, except lifting with
slings to one hook, which stays forbidden: [`next-revision-check.md`](../../calcs/strength-and-heat/next-revision-check.md).

## Still assumed
Read again in makers' and sellers' data on 27 December 2026. The model has followed since: [changes-27-december.md](changes-27-december.md).
- Fuse block 5032: which + stud feeds which six fuses is not published. Check with a meter before wiring. Its hole places come from one seller.
- XB-1 and the cord cleats have no part number. The plug is proposed: Leviton GSRM1. An electrician must confirm them, and a test laboratory must
  judge the whole mains side.
- Outlet SF-02: 17 mm inside comes from one seller, not from Rittal's own drawing.
- PT-01: no price found. It has no drinking-water listing and needs none: it sits on fertilizer solution, after the air gap. The maker advises gold contacts
  for loads below 12 V and 20 mA and allows 42 V with silver ones; ours has gold and switches 5 mA at 24 V.
- Settled on 27 December 2026: the M8000's data sheet gives no smallest current, so Gems LS-3 (142505) takes its place. Its maker asks for special contacts
  only at or below 10 V or 1 mA.
- Stock tank valves, tube adapters, air pumps, motor valves and the probe box still have assumed sizes. Measure one of each.
