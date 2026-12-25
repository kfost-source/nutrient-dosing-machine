# Programs of our own circuit boards
Everything a board decides, in portable C++11 without heap. Tested on a PC and in the simulated machine only. No board has run any of it.
- boards.h: data line B1 with its check sums, pump and light board SB-1 (Sb1), scale board WB-1 (Wb1), level strips LT and LT-W (Strip), and the controller's side of the line (B1Master)
- boards2.h: safety board OS-1 with its link to the controller (Os1, OsLink), crop kit board NB-K (NbK, round ../../zone-kit/zone_kit.h)
- test_boards.cpp: 62 tests of the boards on their own
- bridge.h: turns the controller's orders and readings into messages and back; shared by the simulation and the real program in ../firmware
- rig.h: puts the board programs between the controller and the simulated machine, so every case in ../sim and ../../hazard goes through real messages, with the delays of the real boards

What each board refuses by itself, whatever the controller asks:
- SB-1: more than one dosing pump; stock or acid while the batch pump stands; pH up or fine acid while the water pump stands; one pump for more than 150 s (15 min for the two small ones); a water pump over 6 A for 0.2 s, or a current that cannot be read; every pump while the board itself is over 95 C; two refill lights. No order for half a second stops everything.
- WB-1 and LT: they never send a doubtful reading as a good one. A silent converter, a broken wire, an uncalibrated scale, a strip that peels off: each has its own mark. They are set over the data line, each step once: empty, then a known weight or a metered amount of water. A step is refused when the reading is not steady, when the weight does not fit the scale's design, or when the two parts of a strip disagree.
- OS-1: relay K4 has power only while the controller says what the series valve is for, so a delivery nobody announced gets no power. Only the reset button's own wire can reset it, no message can. No message can raise the strength limit above 5 mS/cm, bend the pH calibration beyond its limits or close a relay that has tripped.
- NB-K: no output for a valve or a dosing pump exists. It waters by its own clock when the machine is silent.

When a board is silent or ill, the controller keeps the last good reading (a dead scale is not an empty tank), holds the batch where it matters, and shows which board it is.

The part that joins these programs to the pins of the boards' chips is in chip/, with ready-made files to load and 34 tests on a simulated chip.
Still to do, on real boards: find out the numbers marked "to be measured", like mL for one pump turn and pulses for one litre, and everything on the list at the end of chip/README.md.
Speed: the data lines are made for 115,200 baud. The prototype runs all of them at 38,400, because its bought controller has a single line and the probes go no faster.
Run: g++ -std=c++11 -O2 -Wall -I../core -I../../zone-kit test_boards.cpp -o tb && ./tb
