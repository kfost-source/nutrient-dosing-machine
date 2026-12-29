# Version 3 dosing bench test

Files for a small bench rig that tests the dosing system of Version 3 before the machine is built. Nothing has been built or measured yet.

- [`test-plan.md`](test-plan.md): the ten tests, pass limits, shopping list, safety rules, build steps and what each result decides.
- `bench_rig/bench_rig.ino`: runs the rig from an Arduino Mega 2560. It drives one dosing pump at a time and logs the tank scale, probes and flow meters. The commands and pins are listed in the file. It needs no extra libraries.
- `bench_results.xlsx`: results workbook. Type readings in the yellow cells, and it works out amounts, averages, spread, and pass or fail.

The program was compiled for the Mega 2560 and passed 15 checks on a simulated chip with stand-in probes and scale. It has never run on a real board. It is a test tool without the machine's leak, overflow or dosing protections, so stay with the rig while it runs, and use a stop button that cuts the 24 V power itself.

License: MIT for the program, like the other programs in this project.
