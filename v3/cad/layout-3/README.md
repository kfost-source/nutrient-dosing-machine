# Layout 3: the realistic model of Version 3
Layout 2's arrangement with real part shapes, real threads, rounded edges, fasteners, seals, wiring and labels, plus the changes in ../../3D_MODEL_CHANGES.md (items 1 to 54, except 16 and 54, which are the crop kit in ../../zone-kit, and 45, which is for production only). Design model, not built and not certified.

- NDM-V3_layout3_full.FCStd: full detail, every real thread. Open this one in FreeCAD.
- NDM-V3_layout3_light_step.zip: a STEP file, zipped, of the same machine with plain cylinders in place of most threads and no labels, for slower computers and other CAD programs.
- part-sources.csv: which parts follow a real product, which follow a standard, which are stand-ins.
- layout3_results.json, layout3_parts.json, edge_check.json, frame3_results.json: check results.
- changes-27-december.md: what changed on 27 December 2026. changes-26-december.md: the version before it, and what is still assumed. changed_part_numbers.csv and changed_part_numbers_27-december.csv: which part numbers left, came or changed each time. part_numbers.json: the number of every part, so numbers stay the same from version to version.
- notes-for-the-design.md: what the drawings, parts list and requirements should pick up from this model.
- shapes/: twelve parts taken from the build drawings (drawings/step). boards.py reads our own circuit boards from ../../electronics.
- v3_model.py builds it (PS01=GST in the environment puts the plain wall adapter back); run.py runs the checks and exports (arguments: check edges mesh cad light); v3_render.py makes the pictures; inside.py checks the packed control box; shapes_index.py writes every finished shape for drawings/make_steps.py; board_colors.json keeps the part colors of the circuit boards; frame3.py reruns the frame strength. Working files go to build/ beside the scripts, or where V3CACHE, V3OUT and CADOUT point.

In every part's name: [replica] = the maker's published sizes, [standard] = an ISO, DIN, SPI or ASME size, [custom] = our own part, [stand-in] = a believable shape, no real part picked yet.
Sharing: nothing in this folder is a maker's own CAD, drawing, photo or logo. Every shape was modelled here from published sizes, and the screen picture is our own. The one exception: the small parts on our circuit boards are shapes from KiCad's free libraries (CC-BY-SA 4.0, with KiCad's exception for designs made with them). Some makers' names and model numbers appear as plain text, on a few parts and in the parts lists, only to say which product a part follows.
