ENTRY(_start)
MEMORY {
 FLASH(rx) : ORIGIN = 0x08000000, LENGTH = 32K
 RAM(rwx) : ORIGIN = 0x20000000, LENGTH = 8K
}
SECTIONS {
 .text : { KEEP(*(.vectors)) *(.text*) *(.rodata*) } > FLASH
 .data : { *(.data*) } > RAM AT> FLASH
 .bss (NOLOAD) : { *(.bss*) *(COMMON) } > RAM
 /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) }
}
ASSERT(SIZEOF(.data) == 0 && SIZEOF(.bss) == 0, "Add data/bss startup before using globals")
