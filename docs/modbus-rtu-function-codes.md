# Modbus RTU Function Codes

Reference for the function codes that actually appear in industrial IO modules. Everything below is Modbus RTU over RS485 (serial), not Modbus TCP.

## Address space

| Type | Address range | Read with | Write with |
|---|---|---|---|
| Coils (discrete outputs) | 00001–09999 | 01 | 05 / 0F |
| Discrete inputs | 10001–19999 | 02 | — |
| Input registers | 30001–39999 | 04 | — |
| Holding registers | 40001–49999 | 03 | 06 / 10 |

The wire protocol sends a zero-based address: coil 00001 goes on the wire as `0x0000`. This off-by-one is the single most common source of "reads zero" bugs.

## Function codes

| FC | Name | Request payload | Response payload |
|---|---|---|---|
| 01 | Read Coils | start addr (2), quantity (2) | byte count (1), bits |
| 02 | Read Discrete Inputs | start addr (2), quantity (2) | byte count (1), bits |
| 03 | Read Holding Registers | start addr (2), quantity (2) | byte count (1), registers |
| 04 | Read Input Registers | start addr (2), quantity (2) | byte count (1), registers |
| 05 | Write Single Coil | addr (2), `FF00` = on / `0000` = off | echo |
| 06 | Write Single Register | addr (2), value (2) | echo |
| 0F | Write Multiple Coils | addr (2), qty (2), bc (1), bits | addr (2), qty (2) |
| 10 | Write Multiple Registers | addr (2), qty (2), bc (1), values | addr (2), qty (2) |

All values big-endian. Maximum 125 registers (FC 03/04/10) or 2000 coils (FC 01/0F) per transaction.

An 8-channel analog input module typically returns all eight channels in one FC 04 block. Request 8 registers from the base address; do not issue eight separate transactions.

## Exception codes

The response to an error has the function code with the high bit set (`FC | 0x80`) plus one exception byte.

| Code | Name | What it actually means |
|---|---|---|
| 01 | Illegal Function | Device does not implement this FC at all |
| 02 | Illegal Data Address | Address out of range, or register does not exist |
| 03 | Illegal Data Value | Value out of range — often a quantity of 0 or > 125 |
| 04 | Slave Device Failure | Device was addressed correctly but the operation failed |
| 05 | Acknowledge | Long operation accepted, poll again later |
| 06 | Slave Device Busy | Device is still processing the previous request |
| 08 | Memory Parity Error | Rare, usually genuine hardware fault |
| 0A | Gateway Path Unavailable | Modbus TCP→RTU gateway cannot reach the RTU side |
| 0B | Gateway Target No Response | Gateway reached the RTU bus but the slave did not answer |

Exception 02 on a register you are sure exists is almost always the off-by-one described above.

## Timing

| Baud | Character time (11 bit) | Minimum silent gap (3.5 char) |
|---|---|---|
| 9600 | 1.15 ms | 4.0 ms |
| 19200 | 0.57 ms | 2.0 ms |
| 38400 | 0.29 ms | 1.75 ms |
| 115200 | 0.096 ms | 1.75 ms |

Modbus RTU defines the frame gap as 3.5 character times, but at baud rates above 19200 the fixed 1.75 ms minimum in the specification governs. Implement a timer-based gap detection, not a character-count one, or the last byte gets dropped at high baud.

## CRC-16

Polynomial `0xA001` (reflected form of `0x8005`), init `0xFFFF`. Transmitted little-endian — low byte first, high byte second. That byte order is the second most common implementation bug after the address offset.

See [rtu_crc16.py](../examples/rtu_crc16.py) for a reference implementation with test vectors.

Known-good vectors:

```text
01 03 00 00 00 01  ->  CRC = 0x0A84  (on wire: 84 0A)
01 03 00 00 00 08  ->  CRC = 0x0C44  (on wire: 44 0C)
01 03 00 00 00 0A  ->  CRC = 0xCDC5  (on wire: C5 CD)
```

## Reading a 4-20 mA input as a scaled value

A 12-bit module reading 4–20 mA typically maps:

```text
raw = 4 mA   -> 0     (or 4000 if scaled to microamps)
raw = 20 mA  -> 4095  (12 bit full scale)
```

Two practical notes:

- **Broken wire** drives the reading to 0 mA, below the live range. Scale the register so under-range is flagged separately rather than read as a valid zero. Otherwise a failed transmitter looks like a genuine zero reading.
- **Word order** on 32-bit values (energy meters, flow totalisers) varies by vendor. Read two registers, then try both orders against a known value before building the parser around an assumption.
