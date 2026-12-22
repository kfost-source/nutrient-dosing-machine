// Start of the program: the chip begins in the outer memory, copies everything into its own and goes on there
#include "chip.h"
extern "C" { extern uint32_t _sirun, _srun, _erun, _sbss, _ebss, _estack; typedef void (*Fn)(); extern Fn __init_array_start[], __init_array_end[]; extern const Fn vectors[];
void* memcpy(void* d, const void* s, size_t n) { uint8_t* a = (uint8_t*)d; const uint8_t* b = (const uint8_t*)s; while (n--) { *a++ = *b++; __asm volatile(""); } return d; } void* memset(void* d, int v, size_t n) { uint8_t* a = (uint8_t*)d; while (n--) { *a++ = (uint8_t)v; __asm volatile(""); } return d; } int memcmp(const void* x, const void* y, size_t n) { const uint8_t* a = (const uint8_t*)x; const uint8_t* b = (const uint8_t*)y; for (; n--; a++, b++) if (*a != *b) return *a - *b; return 0; }
int strncmp(const char* a, const char* b, size_t n) { for (; n--; a++, b++) { if (*a != *b) return (uint8_t)*a - (uint8_t)*b; if (!*a) return 0; } return 0; } float expf(float); float logf(float); __attribute__((weak)) float powf(float x, float y) { return x > 0 ? expf(y * logf(x)) : 0; }   // zig has none; only positive numbers are raised here
int strcmp(const char* a, const char* b) { while (*a && *a == *b) a++, b++; return (uint8_t)*a - (uint8_t)*b; } size_t strlen(const char* s) { size_t n = 0; while (s[n]) { n++; __asm volatile(""); } return n; }
__attribute__((section(".boot.text"), used, noreturn)) void Reset_Handler() { __asm volatile("cpsid i"); for (volatile uint32_t *s = &_sirun, *d = &_srun; d < &_erun;) *d++ = *s++; for (volatile uint32_t* d = &_sbss; d < &_ebss;) *d++ = 0; REG(VTOR) = (uint32_t)(uintptr_t)vectors; void (*volatile go)() = []() { plc::begin(); for (Fn* f = __init_array_start; f < __init_array_end; f++) (*f)(); main(); for (;;) {} }; go(); for (;;) {} }
// any fault: all outputs off at once, and the watchdog starts the chip again
void Stuck() { plc::high(30, true); for (;;) {} }
#define S Stuck
void PIO0_Handler(); void PIO1_Handler(); void IO_Handler();
__attribute__((section(".vectors"), used)) const Fn vectors[16 + 52] = {(Fn)(uintptr_t)&_estack, Reset_Handler, S, S, S, S, S, S, 0, 0, 0, S, S, 0, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, PIO0_Handler, S, PIO1_Handler, S, S, S, IO_Handler, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S};
// what the chip's own loader looks for: a program for this chip, for its ARM processors, in secure state
__attribute__((section(".boot.vectors"), used)) const Fn bootVectors[4] = {(Fn)(uintptr_t)&_estack, Reset_Handler, 0, 0};
__attribute__((section(".boot.image"), used)) const uint32_t image[5] = {0xFFFFDED3, 0x10210142, 0x000001FF, 0x00000000, 0xAB123579};
}
