# RS485 / Modbus RTU Toolkit

Reference material for engineers wiring and commissioning RS485 networks and Modbus RTU devices.

Written from field commissioning work: the numbers here are the ones that actually decide whether a segment works — unit-load budgets, termination resistance measured with a meter, and the voltage-drop arithmetic that catches a run everyone assumed was fine.

No dependencies beyond Python's standard library (plus `pyserial` for the polling example). Every code sample runs as-is.

## Contents

- [RS485 wiring and termination](docs/rs485-wiring-and-termination.md) — A/B polarity, 120 Ω termination, shield grounding, twisted-pair selection
- [Modbus RTU function codes](docs/modbus-rtu-function-codes.md) — function codes 01/02/03/04/05/06/0F/10, exception codes, CRC-16 reference
- [Bus length and node budgeting](docs/bus-length-and-node-budget.md) — how baud rate, cable gauge and unit loads interact
- Examples
  - [modbus_rtu_poll.py](examples/modbus_rtu_poll.py) — minimal RTU master, no external dependencies
  - [rtu_crc16.py](examples/rtu_crc16.py) — CRC-16/MODBUS reference implementation with test vectors

## Frequently hit problems

| Symptom | Usual cause |
|---|---|
| No communication at all | A/B reversed, or no common ground reference |
| Works at 9600, fails at 115200 | Missing termination, or stub length too long |
| Intermittent CRC errors | Shield grounded at both ends (ground loop) |
| Only first 16 of 32 nodes respond | Exceeded unit-load budget, needs a repeater |
| Reads a fixed meaningless value | Voltage signal fed into a current input |
| One channel plausible but wrong | VFD output cable sharing the same duct |

## Field notes

Observations from DIN-rail RS485 networks: hubs and repeaters, serial device servers, IO acquisition modules, environmental sensors, all TS35-mounted, native Modbus RTU over RS485 and Modbus TCP over Ethernet.

Maintained by [Allxiya Communication](https://allxiya.com). The same material is online, with diagrams and a bus calculator: [RS485 wiring and termination](https://allxiya.com/rs485-wiring-termination-reference/), [bus length and node budgeting](https://allxiya.com/rs485-bus-length-node-budget/), [Modbus RTU function codes](https://allxiya.com/modbus-rtu-function-codes-reference/). Corrections and additions welcome via issues.

## License

MIT — see [LICENSE](LICENSE).

## Live engineering references

- [HVAC Controller RS485: Modbus RTU Wiring & Hardware Selection](https://allxiya.com/hvac-controller-rs485/) — topology, register map, node budget and fault table
- [RS485 Data Logger Hardware & Modbus RTU Logging Guide](https://allxiya.com/rs485-data-logging/) — active polling vs passive tap, storage and specification checklist
- [Modbus RS485: How the Pair Works and What Hardware You Need](https://allxiya.com/modbus-rs485/) — hardware selection for the bus
- [RS485 Bus Length & Node Calculator](https://allxiya.com/rs485-bus-calculator/) — interactive unit-load, length and DC drop check
- [RS485 Wiring & Termination Diagram](https://allxiya.com/rs485-wiring-diagram/) — A/B polarity, 120 Ω, shield grounding
- [Serial Device Server / RS485 to Ethernet Converter](https://allxiya.com/product-category/serial-port-server/) — Modbus TCP gateway hardware
