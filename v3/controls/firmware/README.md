# Programs of the prototype's two bought controllers
They join the controller code (../core) to the terminals, data lines, memory and screen of two Arduino Opta RS485. Written and tested on a PC, 22 December 2026. **Never built with the real Arduino tools and never run on a real controller.** The calls to the makers' libraries were written from their documents; check each one at the first build.
- main/main.cpp: main controller with four output modules. Its first lines are the wiring list
- safety/safety.cpp: second controller in place of our board OS-1: outlet check and water stop, with its own probes and its own relays
- machine.h: what the main controller does: data line, memory, crop kits, link to the safety controller, clock, status
- safety.h: the same for the safety controller. store.h: what survives a power cut. journal.h: the diary. screen.h: what the screen may ask, and what it is told
- platformio.ini: loads both programs. Not tried
- test_firmware.cpp, cases.h, pc/: both programs, unchanged, on a PC. Behind their terminals stand the simulated machine, the programs of our own boards, six crop kits, five probes and a memory chip. Every message goes byte by byte at its real speed. 22 cases, all pass: results.csv
- check_screen_link.py: the real screen server on a simulated USB cable: 14 checks, all pass

Run: g++ -std=c++11 -O2 -w -I. -Ipc -I../core -I../boards -I../sim -I../../zone-kit test_firmware.cpp -o tf -pthread && ./tf; python3 check_screen_link.py ./tf

## How the prototype is joined up
| What | Where | Note |
|---|---|---|
| One data line, 38,400 baud | RS-485 of the main controller | The bought controller has a single one. Pump board SB-1 is address 1, scale board WB-1 is 10, level strips 20 to 23. 38,400 is the highest speed of the probes, so every board is set to it |
| Isolating hub | at the end of that line | Branch 1: probes AT-01A, AT-01B and AT-02, addresses 2, 3 and 4. Branch 2: crop kits, addresses 40 to 47, socket X20 |
| Outlet probes AT-03 and AT-04 | RS-485 of the safety controller, alone | Addresses 1 and 2, 9,600 baud |
| Network cable | straight from one controller to the other | Never into a network. Each side has a fixed number |
| "All well" | relay 4 of the safety controller to module 1, input 1 | A wire of its own beside the cable, so a stop is seen even if the cable is out |
| Screen | USB of the main controller | python3 ../hmi/server.py --serial and the name of the USB port |

**Set each probe before it goes in**, one at a time on a USB adapter: address and speed as above. They come with address 1 and 9,600 baud, so two new ones on a line answer together. A new speed counts after the probe was without power.

**Parts the makers' data ask for** (all in the parts list): 2.2 kohm from each flow meter's signal to 24 V; 4.7 kohm in the wire of the wand trigger; 2.2 kohm in series and 2.2 kohm to 0 V for the supply voltage at module 1, input 3; 2.2 kohm to 0 V at input 4 for the box sensor TT-P and another at input 5 for the room sensor TT-R. The meters feed two controllers from one wire, FT-01 only, with one resistor.

**12 V.** The bought tray sensor stands 18 V at most, so 24 V would destroy it. Converter PS-03 feeds it and the two box sensors. Use the sensor contact that is closed while dry, and lead the 24 V of that loop through it, so a cut wire, a dead sensor or a lost 12 V supply reads as wet. PS-04 feeds only the three batch probes, and its 0 V touches nothing else: if the probes shared the machine's 0 V, the hub would isolate nothing.

## What it does when something fails
- The order to the pumps goes out about six times a second and is never held up by a slow neighbour. The longest gap on the busiest simulated day was 0.16 s; the pump board stops everything after 0.5 s.
- An output module that stops answering: everything off after 0.85 s. A frozen program: everything off after 1.0 s, by the watchdog relay.
- With 2% of all messages damaged the machine still made 18 batches in 12 hours.
- A probe that misses three questions in a row counts as silent. Single lost answers are asked again.
- Memory: 64 blocks used in turn, two good copies at any time, each with a check sum. Ten years of use come to about 8,200 of the 100,000 erasures the chip stands. If the memory fails, the machine says so and starts no new batch.
- The diary takes 5 MB behind those blocks, 32 bytes for each entry with its own check sum, written round and round. It holds 874 of the busiest days. Room is made only while no valve or pump has power, and if there is none the entry is dropped and counted: the diary never delays the machine. A power cut costs one entry at most.
- The screen computer copies new entries into journal.csv beside its program, or where --history says: number, local time, machine hours, event, crop, details, with semicolons between. After it was off it fetches what it missed. If it cannot save, the screen goes on.
- The controller's own clock runs about ten days without power. The screen computer sets it; an impossible time is refused.

## Open
- First build with the real tools, then every terminal by hand, before any pump has power
- The programs of our own boards are ready to load (../boards/chip) and have run on a simulated chip only
- Whether the memory library takes 32 bytes at a time, as the diary and the state need. By the chip's data it can
- PLC-1, our own controller for production, runs the same program: plc1/ has the part for its own chip
- Whether the reason for a restart can be read on this controller. If not, a restart by the watchdog shows as a power cut, which is handled the same safe way
