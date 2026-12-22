// Start of every board program: vector table, memory, interrupts
#include "chip.h"
extern "C" { extern uint32_t _sidata, _sdata, _edata, _sbss, _ebss, _estack; typedef void (*Fn)(); extern Fn __init_array_start[], __init_array_end[]; int main();
void* memcpy(void* d, const void* s, size_t n) { uint8_t* a = (uint8_t*)d; const uint8_t* b = (const uint8_t*)s; while (n--) *a++ = *b++; return d; } void* memset(void* d, int v, size_t n) { uint8_t* a = (uint8_t*)d; while (n--) *a++ = (uint8_t)v; return d; } int memcmp(const void* x, const void* y, size_t n) { const uint8_t* a = (const uint8_t*)x; const uint8_t* b = (const uint8_t*)y; for (; n--; a++, b++) if (*a != *b) return *a - *b; return 0; }
void Reset_Handler() { for (uint32_t *s = &_sidata, *d = &_sdata; d < &_edata;) *d++ = *s++; for (uint32_t* d = &_sbss; d < &_ebss;) *d++ = 0; chip::begin(); for (Fn* f = __init_array_start; f < __init_array_end; f++) (*f)(); main(); for (;;) {} }
void Stuck() { for (;;) {} }                                                                 // any fault ends here, and the watchdog starts the chip again within its time
void SysTick_Handler() { chip::msCount = chip::msCount + 1; }
void USART1_IRQHandler() { chip::line1.interrupt(); }
void USART2_IRQHandler() { chip::line2.interrupt(); }
void EXTI0_1_IRQHandler() { static uint32_t at = 0; REG(EXTI + EXTI_FPR1) = 1; uint32_t t = chip::us(); if (t - at > 900) { chip::pulseCount = chip::pulseCount + 1; at = t; } }
#define S Stuck
__attribute__((section(".vectors"), used)) const Fn vectors[16 + 32] = {(Fn)(uintptr_t)&_estack, Reset_Handler, S, S, 0, 0, 0, 0, 0, 0, 0, S, 0, 0, S, SysTick_Handler, S, S, S, S, S, EXTI0_1_IRQHandler, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, USART1_IRQHandler, USART2_IRQHandler, S, S, S};
}
namespace chip { volatile uint32_t msCount = 0, pulseCount = 0; Line line1(USART1, IRQ_USART1), line2(USART2, IRQ_USART2); }
