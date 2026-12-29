# Sources and gaps

| Source | Where | What it holds |
|---|---|---|
| Repair manual RM16U6 | `RM16U6/pages/` | 109 pages from the web archive, without drawings. This is **part** of the manual |
| Owner's manual OM52C42E | `OwnersManual/` | complete |
| EPC catalogue | `EPC/parts.csv`, `EPC/s/` | part numbers of selected systems, drawings |
| Tightening torques | `EPC/torque.csv` | only from the same 109 pages |

## Also from public pages

| Source | What was taken | How far to trust it |
|---|---|---|
| [Toyota-Club, 1ND-TV](https://www.toyota-club.net/files/techdata/dtc/ems_1ndtv.htm) | engine code list, names only | for all cars with the 1ND-TV; your car may lack some systems |
| [Toyota-Club, EC65A](https://www.toyota-club.net/files/techdata/dtc/tr_amt_ec65a.htm) | code list of your gearbox | for the EC65A itself |
| [Toyota-Club, MMT](https://toyota-club.net/files/faq/21-06-10_faq_multimode_en.htm) | conditions and fault areas | one table for 5 and 6 speeds |
| [Toyota-Club, other units](https://www.toyota-club.net/files/techdata/dtc/index.htm) | ABS / VSC, EPS, SRS, climate control | general Toyota data, not only this car |

This is an enthusiast site, not Toyota. The causes of engine codes in the base are general practice, without Toyota figures.

## What is missing (most important)
- Symptom table, step-by-step code checks and Data List for the ECD (1ND-TV).
- Step-by-step checks of MMT codes, stroke sensors, actuators and the switch, clutch bleeding, synchroniser calibration.
- Specifications for rail pressure, boost, compression, injector and glow plug resistance.
- ABS/VSC, except C1241. Airbags, except one code. Climate control, front brakes.
- Wiring diagrams and connector drawings.

What exactly to get and where to put it: [missing.md](missing.md).

## Pages that must NOT be applied
| Section in the archive | Why |
|---|---|
| SFI SYSTEM, 1NR-FE, 1NZ-FE | petrol engines |
| CONTINUOUSLY VARIABLE TRANSAXLE, K312, K411 | CVT |
| ENTRY AND START SYSTEM, STEERING LOCK | this car has an ordinary key |
| STOP AND START, STARTER (w/ Stop And Start) | the system is not fitted |
| BRAKE PEDAL (for RHD), CLUTCH MASTER CYLINDER (for RHD) | right-hand drive |
| REAR BRAKE FLEXIBLE HOSE (for Drum) | the rear brakes are discs |

## Used with caution
- {{CHG}}: filed under 1NR-FE in the archive. The alternator check is general, but the figures are not confirmed for the 1ND-TV.
- {{IGN}}: filed under 1NZ-FE. The ignition switch contacts are probably shared.
- {{CC}}: the engine is not stated, the connectors are not confirmed for the diesel.
