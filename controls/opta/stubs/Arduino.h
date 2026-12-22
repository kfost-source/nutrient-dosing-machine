// Minimal stand-ins so that the sketch can be syntax-checked with g++. They are NOT the real libraries.
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <math.h>
enum { LOW, HIGH, OUTPUT, D0 = 100, D1, A0, A1, A2, A3, A4, A5, A6, A7, HOLDING_REGISTERS };
uint32_t millis(); int analogRead(int); void analogReadResolution(int); void pinMode(int, int); void digitalWrite(int, int);
struct IPAddress { IPAddress(int, int, int, int); };
