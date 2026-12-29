# Parameter specifications

Column "For us": **yes** means the page is for this car or shared by all; **caution** means it comes from the section of another engine and is only a rough guide.
Measure resistance with the connector unplugged and voltage with it plugged in (or as stated). The archive has no connector drawings: find the terminal number by the marking on the connector housing.

## Power supply and charging

| What | Condition | Specification | For us | Source |
|---|---|---|---|---|
| Battery, resting voltage | 20 min after switching off, 20 °C | 12.6–12.8 V full; 12.2–12.4 half; 11.8–12.0 discharged | yes | {{OM510}} |
| Battery, charging current | charging | up to 5 A | yes | {{OM510}} |
| Battery while cranking | consumers off | 9.6 V or more | caution | {{CHG}} |
| Electrolyte density | 20 °C, serviceable battery | 1.25–1.29 | caution | {{CHG}} |
| Fuses | — | below 1 ohm | caution | {{CHG}} |
| Charging without load | 2000 rpm | 10 A or less; 10.2–16.4 V (as printed) | caution | {{CHG}} |
| Charging with load | 2000 rpm, high beam, heater HI | 30 A or more; may be less with a full battery | caution | {{CHG}} |

> 10.2 V as the lower charging limit looks odd: a good alternator usually gives clearly more than the battery resting voltage. The figure is left as printed in the manual. If the voltage with the engine running is not above the resting voltage, there is in fact no charging.

## Ignition switch

Connector unplugged. Source: {{IGN}}.

| Position | Terminals | Specification | For us | Source |
|---|---|---|---|---|
| LOCK | all to each other | 10 kohm or more | caution | {{IGN}} |
| ACC | 2 (ACC) – 4 (AM1) | below 1 ohm | caution | {{IGN}} |
| ON | 1 (IG1) – 2 – 4; 5 (AM2) – 6 (IG2) | below 1 ohm | caution | {{IGN}} |
| START | 1 – 4; 5 – 6 – 7 (ST2) | below 1 ohm | caution | {{IGN}} |

## MMT gearbox

| What | Condition | Specification | For us | Source |
|---|---|---|---|---|
| Shift lock solenoid F69 2–6 | connector unplugged, 20 °C | 30–35 ohm | yes | {{SLS}} |
| Wire F68-5 – F69-2 | both connectors unplugged | below 1 ohm | yes | {{SLS}} |
| Ground F69-6 | — | below 1 ohm | yes | {{SLS}} |
| F68-5 to ground | connectors unplugged | 10 kohm or more | yes | {{SLS}} |
| TCM command, F68-5 | ON, brake pressed | 11–14 V | yes | {{SLS}} |
| TCM command, F68-5 | ON, brake released | below 1 V | yes | {{SLS}} |
| Pause before learning | ignition ON | 50 s or more | yes | {{MMTINIT}} |
| Pause after switching off | ignition OFF | 15 s or more | yes | {{MMTINIT}} |
| Learn-Clutch Standby Point | after learning, scan tool | Exec (Notexec before learning) | yes | {{MMTINIT}} |
| Gearbox oil | change | 2.4 l, GL-4 75W | yes | {{OM511}} |

## Engine: exhaust temperature sensor B1S1

| What | Condition | Specification | For us | Source |
|---|---|---|---|---|
| Exhaust Temperature B1S1 | warm, idle | 50–700 °C, close to the real one | yes | {{EGT}} |
| The same | open circuit | scan tool shows 20 °C | yes | {{EGT}} |
| The same | short in the circuit | scan tool shows 900 °C | yes | {{EGT}} |
| P0545 | sensor voltage | 0.15 V or less | yes | {{EGT}} |
| P0546 | warmed up to 80 °C or more, 11 min after starting | 3.28 V or more | yes | {{EGT}} |
| B40-1 – A59-50; B40-2 – A59-51 | connectors unplugged | below 1 ohm | yes | {{EGT}} |
| ECM reference voltage | — | 5 V | yes | {{EGT}} |

## Cooling

| What | Condition | Specification | For us | Source |
|---|---|---|---|---|
| Pressure test | cap tester | 137 kPa, does not drop | yes | {{COOL}} |
| Level | cold engine | between LOW and FULL | yes | {{COOL}} |

## ABS / VSC

| What | Condition | Specification | For us | Source |
|---|---|---|---|---|
| Battery | — | 11–14 V | yes | {{C1241}} |
| IG1, A54-34 | connector unplugged, ON | 11–14 V | yes | {{C1241}} |
| Ground A54-1 | connector unplugged | below 1 ohm | yes | {{C1241}} |
| Threshold of code C1241 | from 3 km/h, 10 s | below 9.5 V | yes | {{C1241}} |

## Immobiliser (car with an ordinary key)

| What | Condition | Specification | For us | Source |
|---|---|---|---|---|
| F54-14 – F55-1 (VC5) | connectors unplugged | below 1 ohm | yes | {{IMMO}} |
| F54-15 – F55-4 (CODE) | connectors unplugged | below 1 ohm | yes | {{IMMO}} |
| F54-4 – F55-5 (TXCT) | connectors unplugged | below 1 ohm | yes | {{IMMO}} |
| F54-5 – F55-7 (AGND) | connectors unplugged | below 1 ohm | yes | {{IMMO}} |
| Each of them to ground | connectors unplugged | 10 kohm or more | yes | {{IMMO}} |

## Cluster, turn signals, speed signal

| What | Condition | Specification | For us | Source |
|---|---|---|---|---|
| +S, F1-6 to ground | cluster connector F1 unplugged, ON | 4.5–14 V | yes | {{SPD}} |
| Left F3-13 – 3B-24 | connectors unplugged | below 1 ohm | yes | {{TURN}} |
| Right F3-7 – 3B-25 | connectors unplugged | below 1 ohm | yes | {{TURN}} |
| Front left A8-1 – 3C-28; ground A8-2 | connectors unplugged | below 1 ohm | yes | {{TURN}} |
| Front right A7-1 – 3C-38; ground A7-2 | connectors unplugged | below 1 ohm | yes | {{TURN}} |
| Rear left K5-4 – 3D-18; ground K5-3 | connectors unplugged | below 1 ohm | yes | {{TURN}} |
| Rear right K6-4 – 3D-5; ground K6-3 | connectors unplugged | below 1 ohm | yes | {{TURN}} |
| The same signal wires to ground | connectors unplugged | 10 kohm or more | yes | {{TURN}} |

## Rear lamp, relay

| What | Condition | Specification | For us | Source |
|---|---|---|---|---|
| Rear lamp, bulb holders | "+" to 1, "−" to 3 | stop light | yes | {{REARL}} |
| The same | "+" to 2, "−" to 3 | tail light | yes | {{REARL}} |
| The same | "+" to 4, "−" to 3 | turn signal | yes | {{REARL}} |
| DEF relay, 3–5 | battery voltage on 1 and 2 | below 1 ohm | yes | {{DEF}} |
| DEF relay, 3–5 | no voltage | 10 kohm or more | yes | {{DEF}} |

## ECM terminals: rough guide only

The cruise control page describes connector A58 and ground B22-16 but does not name the engine. **Not confirmed for the 1ND-TV**: check the marking on the connector housing first. Source: {{CC}}.

| Terminal | Condition | Specification | For us | Source |
|---|---|---|---|---|
| A58-1 (BATT) | always | 11–14 V | caution | {{CC}} |
| A58-37 (IGSW) | ON | 11–14 V | caution | {{CC}} |
| A58-9 (STP) | brake pressed | 11–14 V; released: below 1 V | caution | {{CC}} |
| A58-10 (ST1-) | ON, brake released | 11–14 V; pressed: below 1 V | caution | {{CC}} |
| B22-16 (E1) to ground | always | below 1 ohm | caution | {{CC}} |
