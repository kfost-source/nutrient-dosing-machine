# Frame strength and control box heat, second check
24 December 2026, for design release 3.11.0. Calculation only. Nothing was built or measured. It replaces the strength results in
`../../cad/layout-3/frame3_results.json` for lifting and for the threshold, and the control box line in `../v3_improvements_results.txt`.
The table is for the machine before the three fixes.

| Question | Earlier | Now |
|---|---|---|
| Standing full, 222 kg | factor 9.9 on yield | 10.3 |
| Full, one wheel off the floor | 4.7 | 3.9 to 4.7 |
| 20 mm threshold at 0.5 m/s, full | 1.4 to 1.6 kN on a wheel, factor 4.7 | about 2.0 to 3.1 kN, factor 1.5 to 2.8. The machine stops at the step |
| Lifting by the four eyes, full | 32 on breaking strength | 1.4 to 2.2 on yield straight up, under 1 with slings to one hook |
| Control box above room temperature, average load | about 1 C | about 13 to 23 C (goal: below 50 C in a 40 C room, not met) |

Why the numbers moved: the lifting eyes stand 82 mm from the corners on a folded 1.5 mm channel, and the earlier model held the frame at the
corners. The earlier strike left out the machine's weight on the wheel, the step down, the frame's own shaking, and counted on
a very soft rubber pad. The earlier box figure counted the converter only, not the screen, controllers and relays in the same box.

**The current model, with the fixes in it, is checked in [next-revision-check.md](next-revision-check.md)**, with the power supply.
How the machine notices a stopped fan or dirty filters: [fan-alarm.md](fan-alarm.md), calculated by `fan_alarm.py`.

| File | What it does |
|---|---|
| `frame_beams.py` | the frame as beams, member places and weights from the 3D model; standing, three wheels, push, lift |
| `threshold.py`, `threshold_fixes.py` | rolling over a step, simulated in time, with the frame's vibrations |
| `solid_details.py`, `post_eye.py`, `post_corner.py`, `readfrd.py` | detailed solid models of a lifting eye and a caster corner |
| `caster_pad.py` | stiffness of the rubber pad |
| `control_box_heat.py` | heat in the box, 20,000 draws over the uncertain values |
| `results_*` | the results |

Run: `python3 frame_beams.py ../../cad/layout-3/layout3_parts.json out.json` (add `tube` for closed top tubes); `threshold.py` and
`threshold_fixes.py` take the same two arguments; `control_box_heat.py out.json`. The solid models need gmsh and CalculiX:
`python3 solid_details.py eye web+deck folder` (also `web`, `web+plate`, `tube`) or `corner std folder`, then `post_eye.py folder`.

Assumed, not known: wheel stiffness 250 to 600 N/mm, 10% rubber damping, 300 N of push, sheets work at 0 to 10% of their full shear
stiffness, 205 MPa yield, full-strength welds. Heat: losses of parts whose makers' figures were not found, 43 W average load
(from `../v3_improvements.py`), still air. Local stress peaks at sharp corners depend on the mesh and are not used for the factors.
