# Licensing

Copyright © 2026 Kurt Foster. The Nutrient Dosing Machine is open source. You may use, build, change, share and sell it, or products
based on it, under these licences:

| What | Licence | In short |
|---|---|---|
| **The design**: CAD and Blender models, part data, drawings, wiring data, parts list, design and result data (`cad/`, `calc/`, `drawings/`, `electrical/`, `docs/PR-02_engineering_data.xlsx`, `blender/`, except scripts) | [CERN-OHL-P-2.0](LICENSE) | keep the notices |
| **Software**: `controls/` and every script and program (`*.py`, `*.h`, `*.cpp`, `*.ino`, `*.html`) | [MIT](LICENSES/MIT.txt) | keep the notice |
| **Documents and pictures**: the other files in `docs/`, `renders/`, and the README files | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) | give credit |

The same split applies in [`v3/`](v3/): the 3D files, drawings, diagrams, circuits, lists and result data are design, every script and program is
software, and the README files, guides and pictures are documents.

**One file has another licence.** `v3/electronics/ndm3.kicad_sym` holds circuit symbols, some of them adapted from the KiCad libraries by the KiCad
community. The whole file is under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode): if you share a changed version of
it, use the same licence. The schematics and board layouts also use KiCad's symbols, land patterns and part shapes, and the 3D models show the boards with those shapes.
KiCad's exception for designs lets us share them under CERN-OHL-P-2.0. See
[KiCad's licence note](LICENSES/KiCad-libraries.md).

**The programs of our own boards hold small pieces from others,** all under licences as permissive as ours. The register list in
`v3/controls/boards/chip/chip_facts.json` comes from stm32-metapac. The finished programs in `v3/controls/boards/chip/built/` and
`v3/controls/firmware/plc1/built/` also hold a few arithmetic routines that the Zig compiler adds. Keep [these notices](LICENSES/third-party-board-programs.md) when you pass those files on.

None of these requires you to publish your own changes. The one file above only asks for the same licence if you share it.

Notes in the drawing set and on the model's nameplate mention the MIT license. You may use the drawings and models under either MIT or
CERN-OHL-P-2.0.

Everything is provided as is, without warranty. The design has not been built, tested or certified.

Product and company names in the parts list belong to their owners. Mentioning them does not imply any endorsement, and these licences do
not cover the bought parts themselves. Supplier CAD
models are not included. Simple stand-ins take their place: see [cad/README.md](cad/README.md#stand-in-parts).
