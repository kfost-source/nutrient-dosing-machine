#pragma once
#include <stdint.h>
enum reset_reason_t { RESET_REASON_WATCHDOG }; namespace mbed { struct ResetReason { static reset_reason_t get(); }; struct Watchdog { static Watchdog& get_instance(); bool start(uint32_t); void kick(); }; }
