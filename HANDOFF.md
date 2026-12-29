# Handoff: pick up the work here

Written 28 December 2026 (Pacific), when the project was paused and archived. It is for a person or an AI agent who has only these files.

## Where it stands

Version 3 is a finished **paper design** for a first prototype. **Nothing has been bought, built or measured, and no engineer, electrician, lab or
seller has looked at it.** All results come from calculation and simulation.

| | |
|---|---|
| Size | 997.1 x 609.5 x 1,079.5 mm |
| Weight | 168.8 kg empty, 228.1 kg full |
| 3D model | 2,205 parts, no collisions; FreeCAD, Blender and STEP files match |
| Cost estimate | about $7,780 each at 1,000 units, about $19,220 for one prototype. Nobody has quoted |
| Requirements | of 144: 66 met on paper, 53 need a physical test, 17 still to be designed, 6 not met, 2 waived |
| Controller | PROGRAM 13. 118 of 118 simulated test lines pass; never run on a real controller |
| Circuit boards | ten of our own, all laid out. **Do not order any** before an engineer has checked them |

The release number is still 3.11.0. The changes of 26 to 28 December 2026 came after it: see [CHANGELOG.md](CHANGELOG.md).

## Where things are

Read [v3/README.md](v3/README.md) first, above all "Before you build" and "Measure before cutting".

| You need | Look in |
|---|---|
| The 3D model to open | [v3/cad/matched-pair/](v3/cad/matched-pair/): FreeCAD, Blender and zipped STEP |
| The source of the 3D model | [v3/cad/layout-3/](v3/cad/layout-3/): `v3_model.py` builds everything. Never edit the finished model files by hand |
| What changed last, and what is still assumed | [27 December](v3/cad/layout-3/changes-27-december.md), [26 December](v3/cad/layout-3/changes-26-december.md) |
| Drawings, guides, wiring | [v3/drawings/](v3/drawings/), [v3/guides/](v3/guides/), [v3/diagrams/](v3/diagrams/) |
| Parts, prices, requirements | [v3/v3_bom.csv](v3/v3_bom.csv) (written by `v3/calcs/v3_bom.py`: edit the script, not the csv), [v3/v3_requirements.csv](v3/v3_requirements.csv) |
| Circuit boards | [v3/electronics/README.md](v3/electronics/README.md) |
| Programs and simulations | [v3/controls/README.md](v3/controls/README.md) |
| Strength and heat | [v3/calcs/strength-and-heat/](v3/calcs/strength-and-heat/), newest results in `next-revision-check.md` |
| Bench test | [bench-test/](bench-test/) |
| Selling in the United States | [v3/approvals/us-approvals.md](v3/approvals/us-approvals.md) |
| Version 1 (PR-02) | the other top-level folders, unchanged. Start with [PR-02.md](PR-02.md). Version 2 is a separate design study, not in these files |

## What the owner decided

- One product that joins the best of Versions 1 and 2. At most 1,000 mm long, slide-out drip tray, useful before light.
- Reliability and a model true to the real product come before price. The owner accepted about $7,580 each; the estimate is now $7,780.
- The power supply stays on the cart.
- Three strength and heat fixes: filter fan (the control box is IP54 instead of IP66), closed top tubes under the lifting eyes, and ramps for steps.
- First market: homes in the United States. The first machines are built like a sold product but are not for sale. They keep the screen computer's
  radio and the acid and fertilizer packs.
- A machine whose monthly safety test is a week late starts no new batches.
- These files, the public GitHub repository and the owner's own copies should hold the same content.

**Chosen by the design work, not by the owner,** so open to change: the sealed supply Mean Well HEP-480-24A (`PS01=GST` in the environment puts the plain
adapter back), pressure switch Gems PS61, level switches Gems LS-3 with relay K-6, fuse block Blue Sea 5032, contactors Siemens 3RT2017, the Kamoer
KCM-B253 and B196 dosing pumps, backflow preventer Watts LF9D, and the wire sizes M1 to M6.

**Ask the owner before** buying anything, contacting anyone, publishing something new, or deleting files. The owner prefers one task at a time.

## Next tasks, in this order

### 1. Bench test of the dosing pumps, stage 1
Answers the biggest question: can the pumps hold 2%? If not, the pumps and everything drawn around them change.
- **Needs first:** the owner's yes to buy about $620 of parts. All three stages cost about $2,900.
- **Do:** follow [bench-test/test-plan.md](bench-test/test-plan.md). Program and results workbook are ready. The plan has safety rules for acid: read them.
- **Done when:** tests 1 to 4 pass, or another pump is chosen.
- **Then:** stages 2 and 3. Known weak spot: the tank scale's 10 g rated error cannot confirm 2% on small doses.

### 2. Buy and measure the parts whose size is assumed
- **Do:** one U.S. Solid 1/2 in motor valve first; its maker publishes no drawing and eleven are used. Backup that fits all eleven places: Atlantic BVS4CE.
  Then tray slides, stock tank valves, tube adapters, air pumps and a probe box: full list under "Measure before cutting" in [v3/README.md](v3/README.md).
- **Done when:** each size is confirmed, or `v3_model.py` is changed and the model rebuilt.

### 3. An electronics engineer checks the circuit boards
- **Do:** give them [v3/electronics/](v3/electronics/) with its list "For the engineer to decide or confirm". Start with
  SB-1. The prototype also needs SP-1, WB-1, the level strips LT and LT-W, and the light boards LD-1 and LR-1.
  PLC-1 and OS-1 are for production only.
- **Look hardest at:** the pump current circuit on SB-1; every LM2936 supply; the isolated probe line; the hole pattern of the TE SR2M relays on OS-1; the
  surge clamps, which work only if PS-02 stays at 24 V; and the ten hand-made symbols in `ndm3.kicad_sym`, pin by pin.
- **Done when:** the engineer signs off. Only then order first boards.

### 4. An electrician and a test lab look at the house-voltage side
- **Do:** let an electrician choose entry box XB-1 and cord cleats, and confirm the plug (Leviton GSRM1), earthing and the 24 V wire sizes. Find out with a
  meter which + stud of fuse block 5032 feeds which six fuses. Then send the questions in [us-approvals.md](v3/approvals/us-approvals.md) to two or three labs.
- **Done when:** the standard is known and gaps 1 to 5 and 8 in that file have an answer.

### 5. Close the open points on paper
- 17 requirements marked "Still to be designed" and 6 "Not met" in [v3_requirements.csv](v3/v3_requirements.csv).
- No price yet for pressure switch Gems PS61. The dosing pump price ($71.09) is a family price, not a quote.
- Eight single-source parts were counted for Version 2; Version 3 was never recounted.
- Frame weights rose 0.1% on 27 December; the frame calculation was not run again.
- Lifting needs a spreader frame, never slings to one hook. The warning label by the eyes is not drawn. Outdoors in full sun the box needs a white shield,
  which is not in the model.

### 6. Update the model in Onshape
- [The Onshape document](https://cad.onshape.com/documents/6400a986b7bf7aa4e30c066f) still shows the model of 26 December (2,164 parts). The owner paused
  the import until the design is nearly final, because it takes long. Do it last.
- **Do:** import `v3/cad/matched-pair/NDM-V3_machine_step.zip`. Needs the owner signed in to Onshape in a browser. Options used last time: single document,
  import appearances, composite part. It took from under one hour to three. [Known flaws of the last import](v3/cad/matched-pair/README.md#the-model-in-onshape).

### 7. Build the first prototype
Only after tasks 1 to 4. A welder, a machinist and an electrician look at the [drawings](v3/drawings/) and the
[building guide](v3/guides/building_guide.md) first. Someone who can read the programs must be at the bench: they were never built with the makers' tools.

## When you change something

1. Change the script, not its output. For the 3D model: rebuild `layout-3`, then `matched-pair` (steps in both READMEs), then drawings, parts list and guides.
   Needs FreeCAD 26.3, Blender's `bpy` 5.3, and KiCad 9 for boards.
2. From `v3/`, run `python3 tools/check_numbers.py`, `python3 guides/check_guides.py`, `python3 diagrams/check.py` and
   `python3 electronics/check_boards.py`. All should end with 0 failed. Then the simulations under "Run the simulations and checks" in [v3/README.md](v3/README.md).
3. Before publishing, run `python3 tools/check_publish.py`. It reports false alarms in files that hold random-looking data, such as the .blend.
4. GitHub refuses files over 100 MB. The .blend is 93 MB: give parts of the same shape one shared shape and leave hidden threads out.
5. Add a line to [CHANGELOG.md](CHANGELOG.md) and update this file.

Older files that were removed, such as layout 2 and earlier model versions, are in the Git history of the
[GitHub repository](https://github.com/kfost-source/nutrient-dosing-machine).
