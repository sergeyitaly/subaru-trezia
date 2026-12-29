# Scan tools: which one for what

How to work with them: [techstream.md](techstream.md) and [ap200.md](ap200.md). Look codes up in the "Diagnostics" tab of the site or in [dtc.md](dtc.md).

## Which one to use

| Task | Autel AP200 | Techstream |
|---|---|---|
| Read engine codes quickly | yes | yes |
| Gearbox, ABS and airbag codes | yes, the Toyota software is installed | yes |
| Live data | yes | yes, more rows and recording |
| CAN bus check | no | yes, Bus Check |
| Active Test | not confirmed | yes |
| Gearbox initialization | not confirmed | yes |
| Injector codes, ECM learning | not confirmed | yes |
| DPF regeneration | check in the menu | check in Utility |

In practice: carry the AP200 in the car for a first reading; use Techstream for the gearbox, injectors and control unit replacement.

## Menu paths given in the manual

The manual describes the factory scan tool (Intelligent Tester / GTS). The names in Autel differ.

| Task | Path in the manual | Source |
|---|---|---|
| Engine codes | Powertrain / Engine and ECT / DTC | {{ECD}} |
| Exhaust temperature | Powertrain / Engine and ECT / Data List / Exhaust Temperature B1S1 | {{EGT}} |
| Gearbox initialization | Powertrain / Multi-Mode M/T / Utility / Initialization | {{MMTINIT}} |
| Rear window heating | Body / Air Conditioner / Active Test / Defogger Relay (Rear) | {{DEFAT}} |
| CAN bus | System Select / Bus Check | {{CAN}} |

## Two scan tools disagree
1. Check the vehicle selection: engine 1ND-TV, gearbox MMT.
2. Compare the units: kPa, bar, MPa; absolute or gauge pressure.
3. Trust the one that agrees with a direct measurement (multimeter, pressure gauge, thermometer).

## Reference values of this car
Fill in with measurements while the car is healthy. The archive has no ready Toyota specifications for these rows.

| Parameter | Cold, idle | Warm, idle | 2000 rpm | Date, mileage, device |
|---|---|---|---|---|
| Engine speed | | | | |
| Coolant temperature | | | | |
| Rail pressure, target / actual | | | | |
| Injector correction 1–4 | | | | |
| Boost pressure | | | | |
| Air flow | | | | |
| DPF differential pressure | | | | |
| Exhaust Temperature B1S1 | | | | |
| Clutch stroke, target / actual | | | | |
| System voltage | | | | |
