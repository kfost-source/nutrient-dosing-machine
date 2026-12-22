# Notices for the programs of our own boards

These notices cover pieces of others' work in `v3/controls/boards/chip/` and `v3/controls/firmware/plc1/`. Everything else there is ours, under [MIT](MIT.txt).

## stm32-metapac

`chip_facts.json` holds register addresses and pin functions taken from [stm32-metapac](https://docs.rs/crate/stm32-metapac/latest) 16.0.0, which the
Embassy project makes from the files the chip's maker publishes. Its package file gives the license as MIT or Apache-2.0, and names no copyright
holder. We use it under MIT, with the text below.

## Zig compiler routines

The files in both `built/` folders were made with the Zig compiler. It adds small routines for arithmetic that the chips can't do by themselves.
Copyright (c) Zig contributors, under MIT, with the text below.

Zig took some of its mathematical routines from the C library musl. Copyright © 2005-2020 Rich Felker, et al., under the same MIT text. musl's
[copyright file](https://git.musl-libc.org/cgit/musl/tree/COPYRIGHT) also names Sun Microsystems (1993, 2004), David Schultz, Steven G. Kargl, Bruce D.
Evans, Stephen L. Moshier and Arm Limited for its mathematical code.

## Register addresses of PLC-1

`rp2350.h` was written for this project and compared with the chip maker's own description, which is not copied here.

## The MIT license text

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the
following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial
portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT
LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE
USE OR OTHER DEALINGS IN THE SOFTWARE.
