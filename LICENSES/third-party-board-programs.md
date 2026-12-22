# Notices for the programs of our own boards

These notices cover pieces of others' work in `v3/controls/boards/chip/`. Everything else there is ours, under [MIT](MIT.txt).

## stm32-metapac

`chip_facts.json` holds register addresses and pin functions taken from [stm32-metapac](https://docs.rs/crate/stm32-metapac/latest) 16.0.0, which the
Embassy project makes from the files the chip's maker publishes. Its package file gives the license as MIT or Apache-2.0, and names no copyright
holder. We use it under MIT, with the text below.

## Zig compiler routines

The files in `built/` were made with the Zig compiler. It adds small routines for arithmetic that the chip can't do by itself.
Copyright (c) Zig contributors, under MIT, with the text below.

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
