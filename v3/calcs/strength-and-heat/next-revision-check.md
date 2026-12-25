# Check of the next model version (`cad/next-revision`)
24 December 2026. Calculation only. Nothing was built or measured. Same methods as the other files here, on the new parts list
(164.9 kg empty, 224.3 kg full). All three fixes work in the model as they did on paper. Factor = 205 MPa yield divided by stress; the goal is 3.

| Check | Current model | Next version | Goal met |
|---|---|---|---|
| Standing, full | 10.3 | 10.2 | yes |
| Full, one wheel off the floor | 3.9 to 4.7 | 4.2 to 4.7 | yes |
| 300 N push at the top, full | 2.7 bare frame, 8.9 with panels | 4.8 and 8.0 | yes |
| Lifted straight up by the eyes, one sling slack, full | 1.4 to 1.6 | 4.3 to 4.6 | yes |
| Slings at 45 degrees to one hook, one slack, full | 0.7 to 0.9 | 1.9 to 2.8 | **no**: use a spreader frame |
| 20 mm threshold with the ramp, 0.5 m/s, full | no ramp: 1.5 to 2.8 in nearly all cases | 3.8 to 4.6 | yes, with the ramp only |
| Tips over at, worst filling | 19.9 degrees | 19.8 degrees | yes (15) |
| Sideways push at the top that tips it, empty | 312 N | 318 N | yes (250) |
| Top controller in a 40 C room | 59 to 67 C | 45 to 47 C | yes (50) |
| The same, with the wall adapter back in the cart | | 46 to 47 C | yes |

The tipping figures come from `layout3_results.json` of the new version; its weights and centers were added up again from the parts list and agree.

## Written down for later, nothing changed
1. **The fan is a single point of failure.** Fan stopped, 40 C room: 58 to 66 C at the top controller. Nothing reports a stopped fan. The box
   sensor TE-1 sits lower than the top controller and its stop is still 50 C. Proposed: stop at about 47 C, or a fan with a speed signal.
2. **Dirty filter.** At half the air: 48 to 50 C. The filter mats need a cleaning interval in the user guide.
3. **Sun.** Outdoors at 40 C with sun on the door: 50 to 53 C without a white shield, 46 to 47 C with one. The shield is not in the model.
4. **Outlet.** Controller OS-1 stands 29 mm in front of about half of the outlet opening, inside. Measure the real air flow on the first box.
5. **Slings to one hook** stay forbidden. The warning belongs on the machine as a label by the eyes.

Not repeated: the solid models of the lifting eye and caster corner (the boss and tube are as calculated before), and the drawings check.
Files: `results_next_revision_frame.txt`, `results_next_revision_ramp.txt`, `results_next_revision_heat.json`. Run: `frame_beams.py` and `ramp.py` with
`../../cad/next-revision/layout-3/layout3_parts.json`, and `recheck_next_revision.py` for the heat and the air path.
