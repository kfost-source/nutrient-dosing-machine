#pragma once
#include "Ethernet.h"
struct RTU { int begin(long); int requestFrom(int, int, int, int); long read(); }; extern RTU ModbusRTUClient;
struct ModbusTCPServer { int begin(int = 0xff); void accept(EthernetClient&); int poll(); int configureInputRegisters(int, int); int configureHoldingRegisters(int, int); int inputRegisterWrite(int, uint16_t); long holdingRegisterRead(int); int holdingRegisterWrite(int, uint16_t); };
