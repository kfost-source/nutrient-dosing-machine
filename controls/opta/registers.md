# Modbus TCP map, PLC-1 (server, 10.0.0.2:502) to HMI-1

Input registers, function 4. Signed 16 bit.

| Address | Content | Scale |
|---|---|---|
| 0 | Hours since start | 0.1 h |
| 1, 2 | State number, active zone (-1 = none) | 1 |
| 3 to 6 | Mixing tank level, EC, pH A, pH B | 0.01 |
| 7 to 9 | Bus voltage, pump pressure, delivery flow | 0.1 |
| 10 to 12 | Good batches, drained batches, machine power on | 1 |
| 13 to 19 | Stock A, B, C, D, E, S, U in liters | 0.01 |
| 20, 21 | Alarm bits, low and high word. Bit number = alarm number in pr02_core.h | |
| 30 + 7 x zone | Enabled, link, level %, EC x 100, pH x 100, batches today, blocked | |

Holding registers, function 6. Requests only. The controller clears each one after reading it.

| Address | Request |
|---|---|
| 200 | Acknowledge alarm number |
| 201 | Reset from SAFE. The hard-wired chain still needs the button PB-01 |
| 210 to 217 | New pH goal x 100 for zone 1 to 8. Accepted from 500 to 700 only |
