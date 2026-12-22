/* 16 MB of outer memory, of which the chip reads only the program, and 512 KB of its own, in which the program runs */
ENTRY(Reset_Handler)
MEMORY { FLASH (rx) : ORIGIN = 0x10000000, LENGTH = 1M   RAM (rwx) : ORIGIN = 0x20000000, LENGTH = 512K }
_estack = ORIGIN(RAM) + LENGTH(RAM);
SECTIONS {
  .boot : { KEEP(*(.boot.vectors)) KEEP(*(.boot.image)) *(.boot.text .boot.text.*) . = ALIGN(16); } > FLASH
  _sirun = LOADADDR(.run);
  .run : { . = ALIGN(512); _srun = .; KEEP(*(.vectors)) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); __init_array_start = .; KEEP(*(.init_array .init_array.*)) __init_array_end = .; *(.data .data.*) . = ALIGN(4); _erun = .; } > RAM AT> FLASH
  .ARM.exidx : { *(.ARM.exidx*) } > FLASH
  .bss (NOLOAD) : { . = ALIGN(4); _sbss = .; *(.bss .bss.* COMMON) . = ALIGN(4); _ebss = .; } > RAM
  /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
