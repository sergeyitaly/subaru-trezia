# Techstream: how to work with it

Toyota's factory software (the manual calls it Intelligent Tester or GTS). It sees every unit in the car and can do Active Test, gearbox initialization and injector coding.

The menu names come from three places: the manual of this car, an overview of the GTS software and the Techstream help. Some buttons may be named a little differently in your version. Items without a link to the manual are general practice.

## 1. What to prepare
- A Windows laptop, Techstream with a valid Toyota licence and a compatible adapter (VIM / J2534). We do not recommend "cracked" builds: they can easily spoil a write to a control unit.
- Charged battery: **12.2 V or more**. Connect a charger when writing to control units.
- Laptop on mains power, sleep and updates switched off.
- Driving with a scan tool takes two people: one drives, the other watches the screen. The cable must not get in the way of the pedals, the lever or the steering wheel ({{ECD}}).

## 2. Connecting
1. Lever in N, parking brake on, ignition OFF.
2. Adapter into the DLC3 connector (under the panel by the driver's knees), then USB into the laptop.
3. First time: menu **Setup → VIM Select**, choose your adapter.
4. Ignition ON, do not start the engine.
5. **Connect to Vehicle**. The software reads the VIN or asks for the vehicle data.
6. Check the selection: market Europe, **Verso-S (NLP121)**, engine **1ND-TV**, gearbox **MMT**. Trezia may be missing from the Toyota list; it is the same car.
7. **System Select** opens with the list of units.

> A wrong engine or gearbox in the selection is a common reason for strange codes. The list of codes that do not belong to this car is in [dtc.md](dtc.md).

## 3. First reading
1. **Health Check** on the System Select screen: polls all units at once.
2. Save the report **before** clearing. Name the file with the date and the mileage.
3. Record the codes and the freeze frame (**FF Data** button on the Trouble Codes tab).
4. **CAN Bus Check**: are all units present. White background means connected, yellow means it was absent before, red means it was there and has disappeared ({{CAN}}).
5. Enter the codes in the "Code search" tab: it shows the causes and links.

Clear (**Clear DTCs**) only after a repair or to check whether a code comes back. The freeze frame disappears together with the code.

## 4. Data List: live parameters
1. Choose a unit, tab **Data List**.
2. Keep the 5–8 rows you need: they refresh faster. **New List** is your own list, **Graph** a chart, **Record** a recording.
3. Record three states: cold idle, warm idle, 2000 rpm.
4. Enter the values in the table in [scan-tools.md](scan-tools.md): they become your own reference.

| Complaint | What to show together |
|---|---|
| No pull | target and actual boost, air flow, EGR position, rail pressure |
| Hard to start | engine speed, target and actual rail pressure, coolant temperature, voltage |
| Shakes at idle | injection correction of each cylinder, EGR, rail pressure |
| Gearbox jerks or does not pull away | target and actual clutch stroke, engine and gearbox shaft speed, lever position, brake |
| DPF | differential pressure, both exhaust temperatures |

## 5. Active Test: switching parts on by command
The scan tool itself moves a valve, a relay or a motor. Read the conditions on the screen before starting.

- Lever in N, parking brake on, hands away from the belt and the fan.
- One command at a time, hold it briefly, watch the response in the Data List.
- Do not run fuel pressure or injector tests if there is a leak or a smell of fuel.
- If a command does not work: check the conditions first, then the power supply of the part.

Example from the manual: Body / Air Conditioner / Active Test / Defogger Relay (Rear) switches on the rear window heating ({{DEFAT}}).

## 6. Utility: after replacing parts

| What was replaced | Item | Source |
|---|---|---|
| Gearbox, TCM, clutch, actuators | Powertrain / Multi-Mode M/T / Utility / Initialization | {{MMTINIT}} |
| ECM | **Before** replacement Learning Values Save, after it Learning Values Write | {{ECD}} |
| Injector | Injector Compensation, then Pilot Quantity Learning Values Reset | {{ECD}} |
| DPF catalytic converter | DPF Deterioration Record Clear | {{ECD}} |
| Air-fuel ratio sensor | A/F Sensor Compensation Reset | {{ECD}} |

### Gearbox initialization with the scan tool
Source: {{MMTINIT}}. Initialization and learning follow each other.

1. Car standing still, lever in N, ignition OFF. Connect the scan tool, ON.
2. Powertrain / Multi-Mode M/T / Utility / **Initialization** → Next.
3. Choose **one** item:
   - **ECU**: the gearbox or the TCM was removed
   - **transmission**: shift and select parts were replaced
   - **clutch**: actuator, stroke sensor, disc and cover, release cylinder, flywheel
4. Next. When the software asks, switch the ignition off and wait 20 s.
5. ON, wait 50 s. For transmission at least 30 s more.
6. Exit, switch the scan tool off, OFF, wait at least 15 s.
7. ON, brake, N, start. "N" flashes. Wait at least 10 s.
8. Move the lever from N to any other position (keep the brake pressed). Learn-Clutch Standby Point should become **Exec**.
9. After ECU or transmission also do Synchronization Position Calibration.

If it failed: OFF, more than 15 s, start over. Look at the lever sensor, the engine speed signal, CAN.

> Do not erase the learned data "just in case". If a part is faulty, the car may not move at all after initialization.

## 7. Finishing
1. Clear the codes, drive for 10–15 minutes in different modes.
2. Health Check again, save the second report.
3. Leave the software, OFF, and only then unplug the adapter.

## What not to do
- Do not run ECU Reprogramming without need: a lost connection can put the unit out of action.
- Do not program keys or touch the immobiliser without a second working key.
- Do not unplug the cable during a write.

## Does not connect
Ignition ON? → diagnostic connector fuse → battery → VIM Select → another USB port → does the adapter work on another car → CAN.

## Sources outside the manual
- [GTS overview for Toyota training](https://www.slideshare.net/slideshow/toyotaotcvimgtssoftwareoverview-160525025652/74072441)
- [Techstream help](https://attachments.priuschat.com/attachment-files/2021/04/204184_Techstream_part_1.pdf): the server did not respond while this was being prepared, only short search excerpts were used
