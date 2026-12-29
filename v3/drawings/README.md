# Build drawings, Version 3, 27 December 2026
- NDM-V3_build_drawings.pdf: a list of drawings and 99 sheets, A3, millimetres, third-angle views. svg/ holds the same sheets one by one
- step/: the shape of every drawn part. Use these for cutting and machining. Positions of holes and cut-outs on the sheets are read from them
- make_steps.py takes the shapes from the finished 3D model (cad/layout-3), with plain holes in place of real threads; plastic_parts.py holds the plastic and small parts; make_drawings.py draws the sheets; make_pdf.py binds them; check_drawings.py checks them against the parts list and the model (check_results.txt)
- model_parts.json: how many of each custom part the 3D model holds
- Revision B, against A: everything redrawn from the finished 3D model; new sheets 176 to 179; level strip 338 mm long; bottle neck 7.5 mm longer; new holes in sheets 112, 120, 130, 134, 141, 153 and 160
For a first prototype. Nothing has been built from these sheets. Sizes to check on the real part first: "Measure before cutting" in ../README.md.
- Revision C, sheets 160, 301, 302 and 303 only: notes changed, because the circuits of our own boards now exist (../electronics)
- Revision D, sheets 160, 161 and 180: the stock pump box is now an open tray (160) with a screwed lid (180, new) that carries the pumps and comes out toward the front, because no circuit board fitted through the pump openings. Four holes for board SB-1, bigger cable holes in both boxes
- After the layouts of the other boards: sheets 301 and 303 at D, new sheets 304 and 305 at A. The level strip has its electronics on a side head, the water tank has a short strip of its own, and the refill lights are seven small boards
- After those went into the 3D model: sheets 116, 120, 121, 132 and 173 at C, 303 at E. New holes for the refill lights (132), the inside light (116, 121) and the scale board (120), and a notch in the filler collar (173). Sheet 303 at E: the light board hangs on three screws, its third hole stays empty. All other sheets were checked against the new model and did not change
- After the real part sizes and the sealed power supply (26 December 2026): new sheets 181 to 192 at A: lifting boss, handle boss, end cap, slide bracket, level switch cap, scale spacer, main switch cup, ramp, control box and door holes, drip cover, divider. Sheet 147 is gone (the handles now screw into bosses). Changed, revision C unless said: 100 to 104, 109 to 111 (closed tubes), 122, 124, 130, 132 (D), 133, 139, 161 (E), 168 (new tray). Sheets of machine and frame, 2 and 100, show the new state
- Sheet 205, revision C, notes only (26 December 2026): the spout ends at least 40 mm above the top rim of the water tank, instead of 25 mm above the slot
- Sheet 156, revision C (27 December 2026): four tapped holes for the fuse block. All other drawn shapes are the same in the model of 27 December
Not drawn here: the inside of our own circuit boards (../electronics), door seals and gaskets, labels, and plain pieces cut from stock (on the cut list of sheet NDM3-100).
Bolted joints: M5 in 5.5 mm holes, M6 in 6.6 mm, M8 in 9 mm. A welder and a machinist should review the sheets before work starts.
