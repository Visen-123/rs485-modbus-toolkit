# RS485 Wiring and Termination

## The four rules

1. **A/B polarity** — A = D+ / TR+, B = D− / TR−. Reversing the pair gives *silence*, not garbage. This is why a reversed bus reads as a dead link rather than a wiring error.
2. **120 Ω at both physical ends only** — the two devices furthest apart. Measure with power off: ~60 Ω across A–B (two 120 Ω in parallel). 120 Ω means one terminator is missing; 40 Ω means a third one is somewhere in the middle.
3. **Shield grounded at one end only** — both ends grounded forms a loop between two earth potentials. The circulating current rides on the signal pair and appears as intermittent CRC errors, worse in humid weather.
4. **Stubs under 20 cm** — daisy-chain the trunk. Star-wiring creates reflections that show up long before the bus fails outright.

## Twisted pair selection

| Parameter | Minimum | Notes |
|---|---|---|
| Characteristic impedance | 100–120 Ω | Must match the terminators |
| Conductor | 24 AWG | 22–18 AWG for runs over 500 m |
| Shielding | Foil + drain | Braid for high-EMI plant floors |
| Capacitance | < 60 pF/m | Higher capacitance cuts usable length |

Do not use Cat5/Cat6 for a trunk with many drops — the pair-to-pair capacitance unbalances the line when only one pair is used.

## Fail-safe bias

Only when no device on the bus has bias built in. Fit on **one** node only:

- A pulled up to +5 V through 560 Ω
- B pulled down to GND through 560 Ω

Bias holds the idle differential so receivers do not report spurious start bits. Fitting bias on several nodes loads the bus and *reduces* the differential — the opposite of what people expect.

## Bus limits

| Limit | Value |
|---|---|
| Unit loads per segment | 32 UL (1 UL = one 75176-class transceiver) |
| Cable length at ≤ 93.75 kbaud | 1200 m |
| Cable length at 115200 baud | ~400 m practical |
| Stub length | < 20 cm |

Beyond 32 UL or the length limit: add an RS485 repeater rather than pushing a single segment.

## Common ground

A common ground reference between devices is recommended, not optional. With isolated transceivers (2.5 kV+) you can run without it, but the isolation is there to survive ground faults, not to remove the need for a reference.

If two cabinets sit at genuinely different earth potentials, measure the DC difference first. Above about 7 V you are outside the common-mode range of most transceivers — that is when you need isolated ports on both ends.

## Commissioning checklist

```text
1. Continuity: A-to-A and B-to-B end to end, no cross
2. Termination: 60 ohm across A-B with power off
3. Common ground: DC between device grounds, under 1 V
4. Idle state: A-B sits at a defined differential (bias working)
5. Stub length: physically measure the longest branch
6. Baud / parity: all nodes identical and matching the master
7. Poll each address individually before polling the whole segment
```

Step 7 catches address collisions that a full-segment poll hides — two devices on the same address both answer, the master sees garbage, and it looks like a wiring fault.
