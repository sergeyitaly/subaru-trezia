# Symptom → suspects → check

The order in the "manual" tables is kept: the most likely cause is at the top. Always start with the fuses and relays of the system.
Part numbers come from the catalogue. Check them against the VIN before ordering.

## 1. MMT gearbox

Source of all rows: {{MMTSYM}}. The separate sensor check pages were not saved in the archive, except for the shift lock solenoid.

| Symptom | Suspects in order |
|---|---|
| Does not shift up or down | Air in the clutch line → inside the gearbox → clutch disc and cover → clutch stroke sensor → clutch actuator → shift stroke sensor → select sensor → gear actuator → lever position sensor → lever → speed signal → TCM |
| Engages no gear at all | Inside the gearbox → shift stroke sensor → select sensor → gear actuator → lever position sensor → clutch disc and cover → clutch stroke sensor → clutch actuator → TCM |
| Long pause during a shift | Inside the gearbox → clutch disc and cover → clutch stroke sensor → clutch actuator → shift and select sensors → gear actuator → lever position sensor → shift lock solenoid → lever → speed signal → TCM |
| Lever does not move | Shift lock solenoid → stop light switch → IG signal → lever → TCM |
| Paddles or +/− do not work | Paddle circuit → main switch → lever position sensor → TCM |
| Does not shift by itself in E | CAN bus → main switch → lever position sensor → TCM |
| Does not change from E to M | Main switch → lever → TCM |
| Does not engage 1st or R | Lever position sensor → TCM |
| Slow to react in M | Accelerator pedal sensor → TCM |
| Stalls when pulling away or stopping | Gearbox speed sensor → TCM |
| Starter does not crank | Engine control → starter signal circuit → stop light switch → lever position sensor → starter → TCM |
| Weak acceleration | Engine control → mode switch → TCM |
| Start assist does not work | Parking brake switch → TCM |
| MMT lamp behaves wrongly | Lamp circuit → IG signal → unit power supply → TCM |
| Lever position is not displayed | Lamp circuit → IG signal → TCM |
| Buzzer silent on a fault (buzzer in the TCM) | TCM |
| Buzzer silent on a fault (buzzer in the cluster) | Lamp circuit → IG signal → front door switch → cluster → TCM |
| Gearbox noise | Low oil level → wrong oil → gears → bearings |
| Gearbox oil leak | Level too high → gasket → oil seal → O-ring |

**Parts:** clutch actuator 31360-52044; gear actuator 33960-52035; clutch, shift and select stroke sensors 89457-52020 (one number for all three in the catalogue); disc 31250-52152; cover 31210-52110; release cylinder 31400-59005; TCM 89530-52330; lever position sensor 89451-52021.

### Procedure for "lever does not move"
1. Ignition ON, press the brake. Do the stop lights come on? No: switch 84340-19026, its fuse and adjustment.
2. The stop lights work: measure F68-5 at the TCM (see [parameters.md](parameters.md#mmt-gearbox)). If there is 11–14 V with the brake pressed, the TCM gives the command. If not: brake signal, TCM power supply, then the TCM itself.
3. The command is there but the lock does not open: resistance of solenoid F69 2–6, then wiring F68-5–F69-2 and ground F69-6.
4. To drive off right now: parking brake, key at ACC, brake pedal, press the SHIFT LOCK button with a screwdriver (owner's manual, p. 476).

### Procedure for "jerks, reacts late, stalls"
1. Is the hot clutch lamp flashing: N, let it cool for about 15 minutes (p. 430–431).
2. Was the clutch, an actuator or the TCM replaced without learning: first [initialization](after-replacement.md).
3. Fluid and air in the clutch line. After bleeding, repeat the clutch learning.
4. Codes, then stroke sensors, then actuators. Clutch disc and cover only when the electrics are good.

## 2. Engine 1ND-TV

The archive has **no** symptom table for the ECD (diesel). The logic here is "practice"; figures appear only where a source is given.

| Symptom | Check in order | Basis |
|---|---|---|
| Starter does not crank | Battery voltage while starting (specification in [parameters.md](parameters.md#power-supply-and-charging)) → terminals → lever in N and brake pressed → the row "starter does not crank" above → starter relay → starter 28100-33121 | manual + practice |
| Cranks slowly | Battery, terminals, engine ground → starter | manual + practice |
| Cranks, does not start, key lamp flashes | Immobiliser: another key → code B2784 → ignition switch antenna | manual |
| Cranks, does not start | Is there fuel → air in the system, prime it ({{OM492}}) → water in the filter → glow plugs (in frost) → rail pressure codes → crankshaft sensor | practice |
| Stalled after running out of fuel | Refuel, work the pump until it resists, crank for up to 30 s, pause 10 s, repeat | manual |
| No pull | Codes → air filter → boost hoses and clamps → DPF (lamp) → EGR → boost pressure sensor 89421-20200 → turbo | practice |
| Black smoke | Air filter → boost leak → EGR open → injectors | practice |
| White smoke when cold, shakes | Glow plugs 19850-33020 → glow relay → injectors → compression | practice |
| Blue smoke | Oil level above normal → turbo → crankcase ventilation → rings, seals | practice |
| Shakes at idle | After an injector replacement: compensation code ({{ECD}}) → injectors → EGR → mounts | manual + practice |
| Oil level rises | Unfinished DPF regenerations, fuel in the oil: change the oil, then the P252F row in [dtc.md](dtc.md) | manual |
| DPF lamp | 65 km/h or more for 20–30 minutes. Still on: workshop. Do not delay: after another 100–300 km the MIL may come on | manual, p. 435, 441 |
| Fuel filter lamp | Do not drive. Drain the water, replace filter 23390-33060 | manual, p. 433, 441 |

### Procedure for "cranks but does not start"
1. Fuel gauge and key lamp. 2. Prime with the hand pump: a soft stroke without resistance means air or an empty tank. 3. Drain the sediment into a clear container and look for water. 4. Read the codes. 5. From here you need a scan tool: engine speed while cranking, target and actual rail pressure. The archive has no specifications for this car, so compare target with actual, not with a figure from the internet.

### Where the repair is shown
The site, "Service" tab. Torques without a manual page are plainly marked there.

| Suspicion | Job in the "Service" tab |
|---|---|
| EGR, diesel throttle | "Cleaning the EGR, cooler and throttle" |
| Air flow meter | "Air flow meter" |
| Glow plugs | "Glow plugs" |
| Injectors | "Injectors", then [compensation codes](after-replacement.md) |
| Crankcase pressure, oil in the intake | "Crankcase ventilation" |
| Fuel, water in the filter | "Fuel filter" |
| Water pump, tensioner, belt | "Water pump, tensioner and belt" |
| Knocks, play, hum in the running gear | Group "Suspension and steering" |

## 3. Cooling

| Symptom | Check in order | Source |
|---|---|---|
| Overheating, steam | Switch off, do not open the bonnet while steam is coming out | {{OM489}} |
| Overheating, no steam, fan running | Let it run until the lamp goes out, then switch off; level and hoses when cold | {{OM489}} |
| Overheating, fan not running | Switch off at once. Fuse → relays 90987-02027 and 90987-04004 → motor 16363-28160 → temperature sensor 89422-33030 | {{OM489}} + practice |
| Level drops, no traces | Pressure-test the system; pressure drops: hoses, radiator, water pump; dry outside: heater core, block and cylinder head | {{COOL}} |
| Oil in the coolant | Do not drive. Gasket, heat exchanger, cylinder head | {{COOL}} + practice |
| Slow to warm up | Thermostat open | practice |

## 4. Battery and charging

| Symptom | Check in order | Source |
|---|---|---|
| Battery lamp while driving | Stop: without the belt the water pump does not turn and the engine will overheat. Is the belt in place (on this car it came off because the water pump bearing seized) → connector and terminal B → fuses → charging test without and with load | {{CHG}}, p. 430 |
| Battery goes flat overnight | Resting voltage → charging → current drain. The archive has no drain specification | p. 510 + practice |
| Belt squeal | Belt 90916-02684 → tensioner → alternator pulley clutch | practice |
| Odd behaviour after charging | Redo: "Auto" windows, clock, clear low voltage codes | practice |

## 5. ABS, VSC, steering

| Symptom | Check | Source |
|---|---|---|
| ABS lamp, code C1241 | ECU-IG NO. 2 fuse → battery → charging → IG1 and unit ground | {{C1241}} |
| EPS lamp, heavy steering | System voltage; may have come on temporarily after a voltage drop | p. 440–441 |
| Speedometer and several other systems do not work | +S signal: a short in one unit takes all of them down | {{SPD}} |

## 6. Doors and locks

Source: {{LOCK}}. This car has no Entry & Start.

| Symptom | Suspects in order |
|---|---|
| None of the doors lock together | Front left door lock → wiring → window switch unit → main body control unit → instrument panel junction block |
| Driver door only | Lock → wiring → body control unit → junction block |
| Passenger door only | Lock → wiring → body control unit → junction block |
| Tailgate only | Opening button → tailgate lock → wiring → body control unit → junction block |

## 7. Turn signals, lights, glass

| Symptom | Check | Source |
|---|---|---|
| One side does not flash | Bulbs, fuse → F3-13 (left) or F3-7 (right) → junction block | {{TURN}} |
| Only the front ones do not flash | A8 (left) or A7 (right) → junction block | {{TURN}} |
| Only the rear ones do not flash | K5 (left) or K6 (right) → junction block | {{TURN}} |
| Rear lamp does not light | Apply battery voltage to the lamp connector, go terminal by terminal | {{REARL}} |
| Rear window does not heat | DEF relay → fuse → heating wires → active test from the scan tool | {{DEF}}, {{DEFAT}} |

## 8. Key and ignition switch

| Symptom | Check | Source |
|---|---|---|
| Key turns, instruments stay dead | Battery → fuses → ignition switch contacts 84450-52020 | {{IGN}} |
| Key not recognised | Another key → B2784 → resistance F54–F55 → antenna amplifier → control unit | {{IMMO}} |
