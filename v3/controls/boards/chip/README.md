# The programs of our own boards on their real chips
../boards.h and ../boards2.h decide what each board does. The files here join those decisions to the pins of the STM32C011 and STM32C031 chips. Written and tested 22 December 2026, changed 24 December 2026. **They have run on a simulated chip only, never on a real one.**
- sb1.cpp pumps and lights, wb1.cpp scales, lt.cpp all four level strips, os1.cpp safety board (production), nbk.cpp crop kit
- chip.h: clock, pins, data lines, voltages, calibration memory, watchdog. start.cpp and chip.ld: start and memory map. stm32c0.h: register addresses
- built/: the finished programs, ready to load, for the prototype's line speed of 38,400 baud. **sb1.hex is for SB-1 from revision B on** (../../../electronics/next-revision), which measures the pump currents another way. sb1_revA.hex is the old program for revision A, which should not be built
- build.sh: builds them again. With arm-none-eabi-g++ (not tried), or with a zig compiler: ZIG=path/to/zig sh build.sh OUTDIR. Add 115200 for production
- chip_sim.py, test_chips.py: runs the finished machine code on an emulated processor. The pins, the parts of the chip, the scale converter, the level sensor and the probes are simulated. Pins are found by their names in the board's circuit, so a wrong pin shows. 34 tests, all pass, with the circuits of electronics/next-revision: results.csv. Run: pip install unicorn; python3 test_chips.py OUTDIR
- check_registers.py: compares every register address with an independent list, chip_facts.json, which comes from stm32-metapac 16.0.0 (MIT or Apache-2.0), made from the chip maker's own files

## Loading a board
1. Board on a laboratory supply, 24 V, limit 0.3 A, nothing else plugged in.
2. An ST-LINK or a like programmer on the five-pole header: 3.3 V sense, SWDIO, 0 V, SWCLK, reset.
3. Load the .hex file of that board with the chip maker's free programmer software. A new chip needs no other setting.
4. The green light blinks fast: the program runs and nobody talks to it. In the machine it blinks slowly. The crop kit's light blinks once a second, and stays on when the machine talks to it. OS-1's light stays on while its probes answer.

Solder bridges before loading: level strips, none = tank A, first = B, second = C, both = water tank. The other boards need none. Loading a new program keeps the calibration only if the programmer does not erase the whole chip.

## What was found with it
- Now and then a message would have been cut in two, because a byte could arrive between reading the clock and reading the time of the last byte. Corrected
- On the crop kit the power of the floor sensor could stay on for too long and give a false leak alarm. Corrected
- The scale converter was switched on without the order its data sheet asks for: on, off, on. It would probably have started at the second try, 1.5 s later. Corrected, and a test watches the order now
- OS-1 sees the tray sensor only for a moment twice a second, because the controller gives it power only then. A cut wire passes through the "dry" voltage on its way up, so dry now counts only when the voltage stands still for 4 ms

Each program takes 8 to 10 KB of the chip's 32 KB and under 0.6 KB of its memory. The pump board also passes on a chip four times slower, so there is time to spare.

## To check on the first real boards
- Pump direction: if a dosing pump runs backwards, exchange the two wires of one coil. All seven are taken to turn the same way
- Motor current of P-01 and P-02: 2 A for each volt, from a 10 mohm resistor and an amplifier of 50 times. Compare with a meter at 1 A and 4 A
- mL for one turn of each pump, and pulses for one litre of the kit's flow meter
- The level sensor FDC1004 and the scale converter ADS1232 were compared with summaries of their maker's data sheets, by eye, not with the full documents side by side. Compared for the FDC1004: address, device number, the fields that choose plates and offset, rate, start and done bits, order of the bytes and size of one step. For the ADS1232: ready signal, order and number of bits, the 25th pulse, negative values, waiting after a change of channel, pulse widths and the start-up order. The start-up order was wrong and is corrected. No real part has been connected
- The converter inside the chip is not compared yet: its registers are those of a sister chip, the STM32G0
- PLC-1, the later main controller, has another kind of chip. Its program is in ../../firmware/plc1
