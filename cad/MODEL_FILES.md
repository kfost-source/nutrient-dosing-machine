# Where the 3D model files are

The FreeCAD, STEP and Blender files of the full machine are not in this repository yet. They contain shapes from supplier CAD models
(for example the enclosure, breaker, relays, terminals and tanks), and permission to share those has not been confirmed.

What is here: the build scripts, the parameter file, the measured data for every part (`parts.json`), the clash and strength results, and
drawings of the custom parts.

`build.py` reads supplier shapes from a folder called `pr01_parts`, which is also not included, so it does not run from this repository alone.
