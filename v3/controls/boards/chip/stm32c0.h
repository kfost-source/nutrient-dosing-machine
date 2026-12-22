// The registers of the STM32C011 and STM32C031 that our boards use. Offsets and bits were compared one by one with an independent register list made from ST's own files (check_registers.py).
#pragma once
#include <stdint.h>
#define REG(a) (*(volatile uint32_t*)(uintptr_t)(a))
enum : uint32_t { RCC = 0x40021000, FLASHR = 0x40022000, GPIO = 0x50000000, USART1 = 0x40013800, USART2 = 0x40004400, I2C1 = 0x40005400, ADC1 = 0x40012400, IWDG = 0x40003000, SYSCFG = 0x40010000, EXTI = 0x40021800, TIM3 = 0x40000400, TIM14 = 0x40002000, SYSTICK = 0xE000E010, NVIC = 0xE000E100 };
enum : uint32_t { RCC_CR = 0x00, RCC_CFGR = 0x08, RCC_GPIOENR = 0x34, RCC_APBENR1 = 0x3C, RCC_APBENR2 = 0x40, RCC_CSR2 = 0x60 };
enum : uint32_t { FLASH_ACR = 0x00, FLASH_KEYR = 0x08, FLASH_SR = 0x10, FLASH_CR = 0x14 };
enum : uint32_t { GPIO_MODER = 0x00, GPIO_OTYPER = 0x04, GPIO_OSPEEDR = 0x08, GPIO_PUPDR = 0x0C, GPIO_IDR = 0x10, GPIO_BSRR = 0x18, GPIO_AFR = 0x20 };
enum : uint32_t { US_CR1 = 0x00, US_CR2 = 0x04, US_CR3 = 0x08, US_BRR = 0x0C, US_ISR = 0x1C, US_ICR = 0x20, US_RDR = 0x24, US_TDR = 0x28 };
enum : uint32_t { TIM_CR1 = 0x00, TIM_EGR = 0x14, TIM_CCMR1 = 0x18, TIM_CCER = 0x20, TIM_PSC = 0x28, TIM_ARR = 0x2C, TIM_CCR1 = 0x34, TIM_CCR2 = 0x38 };
enum : uint32_t { ADC_ISR = 0x00, ADC_CR = 0x08, ADC_CFGR1 = 0x0C, ADC_CFGR2 = 0x10, ADC_SMPR = 0x14, ADC_CHSELR = 0x28, ADC_DR = 0x40 };
enum : uint32_t { I2C_CR1 = 0x00, I2C_CR2 = 0x04, I2C_TIMINGR = 0x10, I2C_ISR = 0x18, I2C_ICR = 0x1C, I2C_RXDR = 0x24, I2C_TXDR = 0x28 };
enum : uint32_t { WD_KR = 0x00, WD_PR = 0x04, WD_RLR = 0x08, WD_SR = 0x0C, EXTI_RTSR1 = 0x00, EXTI_FTSR1 = 0x04, EXTI_RPR1 = 0x0C, EXTI_FPR1 = 0x10, EXTI_EXTICR1 = 0x60, EXTI_IMR1 = 0x80 };
enum { IRQ_EXTI0_1 = 5, IRQ_USART1 = 27, IRQ_USART2 = 28 };
