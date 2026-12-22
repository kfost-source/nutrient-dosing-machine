# Layout 3: the realistic model of Version 3
Layout 2's arrangement with real part shapes, real threads, rounded edges, fasteners, seals, wiring and labels, plus the changes in ../../3D_MODEL_CHANGES.md (items 1 to 15 and 17 to 19). Design model, not built and not certified.

- NDM-V3_layout3_full.FCStd: full detail, every real thread. Open this one in FreeCAD.
- NDM-V3_layout3_light.step: the same machine with plain cylinders in place of most threads and no labels, for slower computers and other CAD programs.
- part-sources.csv: which parts follow a real product, which follow a standard, which are stand-ins.
- layout3_results.json, layout3_parts.json, edge_check.json, frame3_results.json: check results.
- notes-for-the-design.md: what the drawings, parts list and requirements should pick up from this model.
- v3_model.py builds it; run.py runs the checks and exports (arguments: check edges mesh cad light); v3_render.py makes the pictures; inside.py checks the packed control box; frame3.py reruns the frame strength.

In every part's name: [replica] = the maker's published sizes, [standard] = an ISO, DIN, SPI or ASME size, [custom] = our own part, [stand-in] = a believable shape, no real part picked yet.
Sharing: nothing in this folder is a maker's own CAD, drawing, photo or logo. Every shape was modelled here from published sizes, and the screen picture is our own. Some makers' names and model numbers appear as plain text, on a few parts and in the parts lists, only to say which product a part follows.
