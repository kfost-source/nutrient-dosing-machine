# Check of the current model, with the three fixes
26 December 2026, on the final parts list `../../cad/layout-3/layout3_parts.json` with the sealed supply PS-01 (168.5 kg empty, 227.9 kg full).
Calculation only. Nothing was built or measured. Same methods as the other files here. All three fixes work in the model as they did on paper.
Factor = 205 MPa yield divided by stress; the goal is 3.

| Check | Before the fixes | Now | Goal met |
|---|---|---|---|
| Standing, full | 10.3 | 10.2 | yes |
| Full, one wheel off the floor | 3.9 to 4.7 | 4.2 to 4.7 | yes |
| 300 N push at the top, full | 2.7 bare frame, 8.9 with panels | 4.8 and 8.0 | yes |
| Lifted straight up by the eyes, one sling slack, full | 1.4 to 1.6 | 4.2 to 4.5 | yes |
| Slings at 45 degrees to one hook, one slack, full | 0.7 to 0.9 | 1.8 to 2.7 | **no**: use a spreader frame |
| 20 mm threshold with the ramp, 0.5 m/s, full | no ramp: 1.5 to 2.8 in nearly all cases | 3.8 to 4.6 | yes, with the ramp only |
| Tips over at, worst filling | 19.9 degrees | 20.0 degrees | yes (15) |
| Sideways push at the top that tips it, empty | 312 N | 325 N | yes (250) |
| Top controller in a 40 C room | 59 to 67 C | 46 to 48 C, 48.3 C at most in busy hours | yes (50) |

The tipping figures come from `../../cad/layout-3/layout3_results.json`.

## Power supply PS-01, Mean Well HEP-480-24A
From the maker's data sheet (curves read by eye) and `power_supply_check.py`.
- **Power: enough.** On 110 to 120 V it gives its full 480 W up to 50 C around it, 60% at 65 C. At 90 V it still gives 80%. The machine takes
  252 W at its worst real moment and 349 W with 30% spare. That is covered up to about 60 C around the supply. Under the drip cover, in a 40 C
  room, about 46 to 57 C is expected (losses and air flow assumed). Measure it in the hot-day test.
- **Output wires: thick enough, if both cables are connected.** It has two output cables, each 17 AWG with two wires. Each carries about 5 A at the
  worst real moment and 10 A at the supply's full 20 A. One may carry about 10.9 A at 40 C, if the cord is a 90 C type. With one cable loose the
  other carries 10.5 A at the worst moment, just inside the limit. So give each cable its own terminals and pull on both after fitting.
- **Main 24 V wires, M1 to M6 in `../../diagrams/wire_list.csv`: 10 AWG as far as Bus 1.** 12 AWG was the first idea and falls short: one 90 C wire
  carries 24.6 A in a 50 C box, but PS-02 limits itself only at 27 A, the guard SP-1 cuts off at 20 to 30 A, and fuse F0 is 30 A. 10 AWG carries
  32.8 A. 12 AWG is enough through K1 and K2 (the fuses after them add up to 20 A) and 14 AWG at K4. An electrician must confirm all of it.
  Terminals: CB-1 takes 18 to 4 AWG and PS-02 takes 10 AWG by their makers. The socket of K4 takes 20 to 12 AWG at its contacts. K1 and K2 take 12 AWG and carry 20 A at 24 V direct current (Siemens 3RT2017 data sheet).
- **Found on the way: the fuse block does not fit the safety chain.** Blue Sea 5026 has one common + bar for all 12 fuses. Bus 2 and 3 must go off
  after an emergency stop while Bus 1 stays on, so they need separate feeds: a split block such as Blue Sea 5032 (two groups of six) and one
  separate holder for F10. **Changed later on 26 December 2026:** Blue Sea 5032 and Phoenix ST 4-FSI/C are in the parts list, the wiring and the model.

## Done since the first check
1. **A stopped fan is now noticed**, and so are dirty filters: [fan-alarm.md](fan-alarm.md). Without the fan the top controller reaches 61 to 69 C in a
   40 C room. The machine now stops new batches at 49 C, measured right at that controller, and asks to be switched off above 55 C.
2. **Dirty filter.** At half the air: 49 to 51 C. The user guide now asks for a look at the fan and both filter mats once a month.

**Heat and supply repeated on 27 December 2026** with the new contactors K1 and K2. Their coils take 4 W each by the data sheet; 2.3 W was assumed before.
The top controller gets about 0.5 C warmer. All goals are still met. The figures above are the new ones.

**Model of 27 December 2026:** 168.8 kg empty and 228.1 kg full, 0.1% more, same center of gravity, frame and heat sources. The heat calculation gives the same
figures with its parts list. The frame calculation was not repeated.

## Written down for later
3. **Sun.** Outdoors at 40 C with sun on the door: 51 to 53 C without a white shield, 47 to 48 C with one. The shield is not in the model.
4. **Outlet.** Controller OS-1 stands 27 mm in front of about half of the outlet opening, inside. Measure the real air flow on the first box.
5. **Slings to one hook** stay forbidden. The warning belongs on the machine as a label by the eyes.

Not repeated: the solid models of the lifting eye and caster corner (the boss and tube are as calculated before), and the drawings check.
Files: `results_next_revision_frame.txt`, `results_next_revision_ramp.txt`, `results_next_revision_heat.json`, `results_power_supply.txt`. Run:
`frame_beams.py` (add `tube`) and `ramp.py` with `../../cad/layout-3/layout3_parts.json`, `recheck_next_revision.py` for the heat and the air path,
`power_supply_check.py` for the supply. The file names keep "next_revision" from the time before the switch-over.
