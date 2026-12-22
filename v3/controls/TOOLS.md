# Tools behind the programs, circuits and tests
All of them are free. Keep a copy of the ones you use with the machine's papers, so that a program can still be built when a download is gone. These versions were used on 22 December 2026.
| Tool | Version | Licence | For |
|---|---|---|---|
| zig (Python package ziglang) | 0.17.1 | MIT | builds the programs of all own boards and of PLC-1 |
| g++ | 13.3 | GPL with the runtime exception | tests and simulations on a PC |
| Python | 3.13 | PSF | tests, screens, updates |
| Unicorn (Python package unicorn) | 2.1.4 | GPL 2 | the emulated processors in the tests; not in any program of the machine |
| OpenSSL | 3.0 | Apache 2.0 | signatures of updates |
| KiCad | 9.0.3 | GPL 3 | circuits and layouts |

Needed for the real machine but not used yet: PlatformIO or arduino-cli with the Arduino Opta package, an ST-LINK with its free loader for the small boards, and picotool for PLC-1. Write down their versions at the first build.
The finished programs are in the folders built/, so a board can be loaded without any compiler.
