# The program of PLC-1, our own main controller
PLC-1 takes the place of the bought controller and its output modules in production (../../../electronics/PLC-1_controller). The program is the same as the prototype's (../machine.h and ../../core); the files here join it to the pins of an RP2350B processor. Written and tested 22 December 2026. **It has run on a simulated chip only. The board has never been made.**
- plc1.cpp: which output, input and data line is on which pin, and what happens when an output chip reports a fault
- chip.h: clock, pins, data lines, voltages, clock chip, memory chip, watchdog. usb.h: the socket for the screen computer. start.cpp, plc1.ld: start and memory map. rp2350.h: register addresses. tiny/: two header files for the zig compiler
- built/: the finished program, plc1.uf2 for loading by hand and plc1.elf for the update tool, with the probes at their own speeds as below
- build.sh: builds it again, with arm-none-eabi-g++ (not tried) or with a zig compiler: ZIG=path/to/zig sh build.sh OUTDIR. Add 115200 for the faster line to the machine's own boards
- plc_sim.py, test_plc1.py, peer.cpp: runs the finished machine code on an emulated processor, with the whole simulated machine behind its plugs. The small programs that make the data lines are followed step by step, the USB socket is asked the way a computer asks, and pins are found by their names in the board's circuit, so a wrong pin shows. 16 tests, all pass: results.csv
- check_registers.py: compares every address in rp2350.h with the maker's own description of the chip: 114 compared, none wrong

Run: build the simulated machine with the command at the top of test_plc1.py, then `python3 test_plc1.py OUTDIR`. About fifteen minutes on four processors.

## What is different from the bought controller
| What | PLC-1 |
|---|---|
| Machine's own boards | Line B1, 38,400 baud: SB-1 is address 1, WB-1 10, level strips 20 to 23 |
| Batch probes | Line B2, on its own isolated supply, 9,600 baud: AT-01A is address 2, AT-01B 3, AT-02 4. In the prototype they run at 38,400, so set the speed of each probe before it goes in |
| Crop kits | Line B3, 38,400 baud, addresses 40 to 47 |
| Safety board OS-1 | A line of its own, 9,600 baud, and a wire that says "all well" |
| Program and memory | The program copies itself into the processor at the start and runs there. State and diary have the second memory chip for themselves, with the same layout as in the prototype |

## What it does when something fails
- After switching on or a restart every output is off, held off by a wire of its own, until the program has looked round.
- A frozen program: the chip restarts itself after 0.3 s with every output off, and the machine waits for a person. If the chip itself is dead, the watchdog on OS-1 opens relays K1 and K2 as before.
- An output chip that reports a short circuit three times running: everything off within about half a second, the screen says so, and only the Reset button brings the outputs back. The output chips protect themselves in the meantime.
- A dead memory chip or clock chip: the screen says so. The machine finishes safely as in the prototype.

## Loading
By hand, the first time: hold the button "load program" on the board, join its USB socket to a computer, let go. The board shows up as a drive; copy plc1.uf2 onto it.
Later: ../../update sends it in a signed file (`--plc1 built/plc1.elf`, and `install FILE --port PORT --board plc1`). It opens the port at 1,200 baud, the program starts the chip's loader if the machine rests, and the free tool picotool loads the file. Without rest the program ignores the request.

## The processor's own check of signatures
Without the steps below PLC-1 loads whatever comes through its socket, like the bought controller. The processor can refuse every program that the owner did not sign. **This cannot be undone, and nobody has tried it here.** Try it on a spare board first.
1. Make a key of the kind the chip asks for, on the computer that keeps the update key: `openssl ecparam -name secp256k1 -genkey -out boot_key.pem`. It is a second key beside the update key. Keep it as safe.
2. Sign the program with `picotool seal --sign --hash`, giving plc1.elf, the name of the signed file, the key and a file for the settings of the chip.
3. Load the signed program and see that it runs. Only then write those settings into the board with `picotool otp load`. From then on the board starts signed programs only.
Lose the key, and no new program can ever go into that board.

## Open
- First board, then every terminal by hand before any pump has power
- Real supply, radio noise and heat. The simulated chip takes its behavior from the maker's documents as they were read for the program, so a mistake in reading them would be in both
- The signature steps above, and the build with arm-none-eabi-g++
