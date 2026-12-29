# After replacement: initialization and registration

## MMT gearbox
Source: {{MMTINIT}}. The learned data is kept in the TCM memory: disconnecting the battery **does not erase** it.

| Replaced or removed | What to do, in order |
|---|---|
| Gearbox, its internals, TCM | **ECU** initialization → learning → synchroniser calibration |
| Gear actuator, shift and select sensors | **transmission** initialization → learning → synchroniser calibration |
| Clutch actuator or stroke sensor, disc and cover, release cylinder, flywheel, crankshaft | **clutch** initialization → learning |

- Replace the disc and cover together.
- If the clutch line was opened: bleed first, then initialize.
- Do not erase more than needed: only the item from your row.
- The pages "Synchronization Position Calibration" and "clutch bleeding" are not in the archive.

### Without a scan tool
You need a TC–CG jumper on DLC3 (SST 09843-18040). A wrong jumper can damage the electronics. **The connector drawing was not saved**: check the terminal positions against a diagram, do not guess.

1. N, ignition OFF, connect TC and CG, wait 10 s, ignition ON.
2. Within 3 s press the brake 7 times or more. Buzzer: 2 beeps.
3. Holding the brake, move the lever:
   - **ECU:** N → E → M → − → M → − → M → − → M → − → M → E → N
   - **clutch:** N → E → M → + → M → − → M → + → M → − → M → E → N
   - **transmission:** N → E → M → − → M → − → M → + → M → + → M → E → N
4. Release the brake and press it once. Buzzer every 0.5 s: 2 beeps mean ECU, 3 clutch, 4 transmission. Beeps once a second mean failure: OFF, 15 s, start over.
5. Within 2 s press the brake 3 times or more. Buzzer: 2 beeps. OFF, 15 s, remove the jumper.

### Learning without a scan tool
N, ON, wait 50 s → OFF, 15 s → ON, brake, start. "N" flashes. Wait 10 s until it stays on.

### If it fails
The manual advises checking the lever position sensor, the NE speed signal and the CAN bus.

## Engine
Source: {{ECD}}. All of this needs a scan tool.

| Replaced | Action |
|---|---|
| ECM | **Before** replacement Learning Values Save; after it Learning Values Write |
| Injector | Injector Compensation (the 12-character code on the injector) + Pilot Quantity Learning Values Reset |
| DPF catalytic converter | DPF Deterioration Record Clear |
| Air-fuel ratio sensor | A/F Sensor Compensation Reset |
| Complete engine | Injector Compensation + Pilot Quantity Learning Values Reset |

A wrong injector code causes knocking and a rough idle and shortens the life of the engine.

## Other

| Replaced or done | Action | Source |
|---|---|---|
| Engine oil | Reset the reminder: trip "A", OFF, hold the button, ON without starting, wait for 000000 | {{OM367}} |
| ABS / VSC unit | Zero Point Calibration; the procedure is not in the archive | {{C1241}} |
| Immobiliser unit | According to a Toyota service bulletin; not in the archive | {{IMMO}} |
