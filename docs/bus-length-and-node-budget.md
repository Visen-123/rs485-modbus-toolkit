# Bus Length and Node Budgeting

Three budgets have to hold at once. Failing any one of them produces the same symptom — "it works for six devices and the seventh times out" — so size all three before pulling cable.

## 1. Unit load budget

The RS485 standard defines 1 UL as the load of one 75176-class transceiver. A segment drives 32 UL.

| Transceiver class | Unit load | Max nodes per segment |
|---|---|---|
| Standard | 1 UL | 32 |
| Half-load | ½ UL | 64 |
| Quarter-load | ¼ UL | 128 |
| Eighth-load | ⅛ UL | 256 |

**Count unit loads, not nodes.** A mix of ¼-load meters and 1 UL IO modules needs the sum, not the count. A segment with 30 quarter-load devices plus 5 standard modules is 12.5 UL and fine; a segment with 33 standard modules is over budget even though 33 is "about 32".

## 2. Length budget

| Baud | Practical max | Standard limit |
|---|---|---|
| 1200–38400 | 1200 m | 1200 m at ≤ 93.75 kbaud |
| 57600 | ~1000 m | interpolated |
| 115200 | ~400 m | attenuation-limited |

The 1200 m figure is driven by cable attenuation at the bit frequency, not by DC resistance. Above 93.75 kbaud the same cable attenuates more per unit length because the signal energy is concentrated in a higher band.

## 3. DC drop budget

Long runs on thin cable lose volts. A receiver needs the differential to stay inside its common-mode window; a 200 mA bus current through a thin conductor eats that margin.

| AWG | mm² | Loop resistance | 200 mA over 300 m |
|---|---|---|---|
| 24 | 0.20 | ~85 Ω/km | 5.1 V |
| 22 | 0.32 | ~55 Ω/km | 3.3 V |
| 20 | 0.52 | ~35 Ω/km | 2.1 V |
| 18 | 0.82 | ~22 Ω/km | 1.3 V |
| 16 | 1.31 | ~14 Ω/km | 0.8 V |

Rule of thumb: keep the DC drop under 2 V. Above that, either go up a gauge or add a repeater that regenerates the differential.

## 4. Working the numbers

```text
Inputs:  nodes, unit load per node, baud, cable gauge, run length
Check 1: nodes x UL           <= 32
Check 2: run length           <= length limit for that baud
Check 3: 200 mA x R_loop x L  <= 2 V
Check 4: longest stub         <= 0.2 m
```

Worked example — 16 nodes, standard transceivers, 9600 baud, 20 AWG, 300 m:

```text
UL:    16 x 1.0  = 16.0 UL       pass (limit 32)
Len:   300 m                     pass (limit 1200)
Drop:  0.035 x 300 x 0.2 = 2.1 V fail (limit 2.0)
Stub:  0.15 m                    pass
```

The drop fails by 0.1 V. Either move to 18 AWG (drops to 1.3 V) or shorten the run. This is the case that bites people: everything looks fine on paper at 9600 baud until the last node on the far end stops answering in winter when the supply sags.

## 5. When to add a repeater

Add one when:

- Unit load exceeds 32, even with high-impedance transceivers
- Length exceeds the baud-rate limit
- A segment has to cross into a different building or a different earth potential

A repeater counts as one node on each side and resets both budgets for the segment beyond it. It does not fix a shielding or termination problem — those have to be right first.
