# Trouble codes

Only the codes that **have a page** in the archived manual are described in detail here. All others (engine 1ND-TV, gearbox EC65A, ABS, steering, airbags) are in the "Diagnostics" tab → "Code search"; the base is in `docs-src/diagnostics/codes.json`.

For every code the base shows where the meaning and the causes come from. "Practice" means there is no Toyota page and the checking order is general.

## General order
1. Codes in several units: U codes (communication) first, then power supply, then the rest.
2. Record the freeze frame, then clear, then repeat the conditions in which the code appeared.
3. The code came back: follow the table. It did not: look for a poor contact, move the harness and connector while watching the Data List.

## Engine

| Code | Meaning | Condition | Check in order | Source |
|---|---|---|---|---|
| P0545 | Exhaust temperature sensor B1S1: low signal | 0.15 V or less, 2 s | Data List: 900 °C means a short. Unplug the connector: if it now shows 20 °C, the sensor; if 900 stays, the wiring or the ECM | {{EGT}} |
| P0546 | The same sensor: high signal | 3.28 V or more, engine warm | Data List: 20 °C means an open circuit. Bridge the connector terminals: if it now shows 900 °C, the sensor; if 20 stays, wiring B40–A59 or the ECM | {{EGT}} |
| P252F | Oil level too high | 2 trips in a row | Change the oil and filter → reset the reminder → drive to clear the code. Find out why the level rises | {{ECD}} |
| P2463 | Too much soot in the DPF | about 1000 km with the oil lamp on | Together with P252F: P252F first | {{ECD}} |

Temperature sensors: 89425-52031 and 89425-52021.

### Oil lamp and MIL together

| Oil lamp | MIL | Code | What it is |
|---|---|---|---|
| off | off | — | normal |
| flashing | off | — | time to change the oil: distance or soot |
| on | off | — | driven on without a change |
| flashing | off | P252F | level too high |
| on | off | P252F | another 400 km after P252F |
| on | on | P252F and P2463 | another 1000 km; the distance depends on conditions |

Source: {{ECD}}.

## Brakes

| Code | Meaning | Condition | Check in order | Source |
|---|---|---|---|---|
| C1241 | Low supply voltage | IG1 below 9.5 V | ECU-IG NO. 2 fuse → battery → charging → A54-34 → ground A54-1 → ABS unit. After the repair drive for 30 s at 20 km/h or more | {{C1241}} |

## Body and cluster

| Code | Meaning | Check in order | Source |
|---|---|---|---|
| B1500 | Fuel level sensor open circuit | Connector on the tank → wiring → sensor. The archive has no detailed page | {{METER}} |
| B1507 | Turn signal open circuit | Bulbs, fuse → wiring → junction block → cluster | {{TURN}} |
| B1508 | Short in the turn signal or hazard circuit | The same; look for a short to ground | {{TURN}} |
| B2784 | Key antenna open or short | F54–F55 → antenna amplifier → immobiliser unit | {{IMMO}} |
| B1630/23 | Rear right airbag sensor | Swap right and left: if the code becomes B1635/24, the sensor; if it stays, the central unit | {{SRS}} |

> Airbags: before unplugging anything, disconnect the battery negative and wait at least 90 s. It is better to leave this work to a workshop.

## Communication (CAN)

U codes do not show the cause by themselves: Bus Check first, then the power supply and ground of the unit that has "disappeared". Source: {{CAN}}, for the cluster also {{CANM}}.

| Code | Unit that cannot be reached | Recorded by |
|---|---|---|
| U0073 | bus off | ABS, audio unit |
| U0100 | ECM | body, ABS, EPS, cluster |
| U0124 | lateral acceleration sensor | ABS |
| U0126 | steering angle sensor | ABS |
| U0129 | ABS / VSC | ECM, EPS, cluster |
| U0131 | power steering | cluster |
| U0142 | body control unit | ABS, cluster |
| U0151 | airbags | body, cluster |
| U0155 | cluster | body |
| U0164 | climate control | body |

**Bus Check, background colour:** white means connected; yellow means it was absent before and is present now; red means it was present and is absent now; a unit missing from the list was never seen.
Units this car should have: ECM, ABS/VSC, steering angle sensor, EPS, airbags, body, cluster. The manual table does not list the TCM there.

## Codes that are NOT for this car
P0420 (petrol), P0705, P2769, P2770 (CVT), P060B and P1589 (Stop & Start), B1242 and B2799 (Entry & Start). If the scan tool shows them, check that the right model and engine are selected.
