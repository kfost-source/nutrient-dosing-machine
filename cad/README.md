# 3D model

| File | Contents |
|---|---|
| `PR-02_assembly.FCStd` | the full machine for FreeCAD |
| `PR-02_assembly.step` | the same assembly as STEP, without loose panel wiring and liquids |
| `run.py` | rebuilds both: `freecadcmd run.py` |
| `params.csv` | the main dimensions |
| `parts.json`, `checks.json`, `clash.json` | data for every part, and the mass, strength and clash results |
| [`STANDINS.csv`](STANDINS.csv) | every stand-in part and what it replaces |

## Stand-in parts

57 parts are simple stand-ins that we modeled ourselves, because the supplier's own CAD shapes may not be ours to share. They keep the outer
size to within 0.6 mm:

- the three nutrient tanks and the mixing tank
- the enclosure door, its two locks and the gland plate
- the panel's back plate and three DIN rails
- the breaker, fuse block and relay
- the emergency-stop guard
- all 38 terminal blocks

In the FreeCAD file they have fidelity grade `S`. The Blender files use the same stand-ins. The pictures on the front page were made before
the swap, so those parts look more detailed there. For manufacturing, use the supplier's own drawings for these parts.

The FreeCAD file holds finished shapes. To change a dimension, edit `params.csv` and run `run.py`. The Blender scripts read `cad/mesh/`, which
`run.py` creates.
