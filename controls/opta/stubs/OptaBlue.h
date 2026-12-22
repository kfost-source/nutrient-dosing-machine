#pragma once
#include "Arduino.h"
namespace opta { struct Expansion {}; struct DigitalStSolidExpansion { DigitalStSolidExpansion() {} DigitalStSolidExpansion(const Expansion&) {} int digitalRead(int, bool = false); void digitalWrite(int, int); void updateDigitalOutputs(); };
struct AnalogExpansion { AnalogExpansion() {} AnalogExpansion(const Expansion&) {} void setPwm(int, uint32_t, uint32_t); void pinVoltage(int, float, bool); }; struct Ctl { void begin(); void update(); Expansion& getExpansion(int); }; }
extern opta::Ctl OptaController;
