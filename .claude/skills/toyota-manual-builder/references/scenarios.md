# Maintenance and repair scenarios

Contents: [Method](#method) · [Step engine](#step-engine) · [Job list](#job-list-for-a-complete-guide) · [Per-job notes](#per-job-notes) · [Review](#review) · [Cabin tour](#cabin-tour)

## Method

For each job, before writing any step:

1. **Manual.** Search the saved pages for the part, then for the neighbours that must come off. Note page, torque, one-time parts, special tools.
2. **Catalogue.** Open the drawing. It gives the order of assembly, every gasket, clip and one-time nut, and shows what the maker sells only as an assembly.
3. **Owner's manual.** Jacking points, wheel-nut torque, resets, fluid.
4. **Diagnostics.** What to calibrate afterwards.
5. **General practice** fills the gaps, and the step says so: "no page in the archive; torque from TIS or a dealer".

Then write 5-12 steps: prepare (parts, tools) → access → removal → inspect or clean → new part → assembly with torques → check and reset. One action per step, one camera per step.

Say what the maker does not sell separately, because it changes the plan. Examples from the reference car: control-arm bushes come only with the arm, beam bushes only with the beam, the inner tie rod only with the rack, and the diesel has no crankcase filter, just a hose and a separator in the head cover. Users ask for the part by its usual name; check, then explain what really exists.

## Step engine

In the template:

- `G3('name', parent, x, y, z)` creates a named part. Build it with its own materials.
- `mv('key', part, [dx,dy,dz], [rx,ry,rz], hideAt)`: key 0 = installed, 1 = moved by the shift. `hideAt` hides it at the end of travel.
- `wear(material, oldColour, newColour, 'key')` switches worn to new.
- A step sets keys in `st`. Keys left out return to 0, so each step describes the full state, and Back works by itself.
- `cam` is position and target in car coordinates, so it follows the lift. `labels`, `hl`, `torque` + `src`, `parts`, `tools`, `light`.
- Unknown keys or part names are reported in the console at start.
- `parts` rows link to the catalogue (`code`, `ref`). Take `num` from `parts.csv`.

Move parts along the path a hand would: out of the stud first, then aside. An exploded view (support, bearing, seat, bump stop, spring, strut in one line) explains a strut better than text.

Hide what blocks the view (wing, arch liner, wheel) with a key rather than moving the camera inside the body.

## Job list for a complete guide

| Group | Jobs |
|---|---|
| Regular service | engine oil and filter; air and cabin filters; fuel filter with priming; wheel change with the car's own jack; tyre pressure, rotation and puncture kit; pads and discs front and rear; brake fluid and bleeding; coolant; water pump, tensioner, belt; battery; headlamps and bulbs |
| Suspension and steering | front struts with springs, bump stops, mounts; rear shocks and springs; anti-roll bar, links, bushes; tie rod and end; wheel bearings front (pressed) and rear (unit); bushes of front arms and rear beam |
| Engine (diesel) | glow plugs; injectors; MAF sensor replacement and cleaning; crankcase ventilation hose, clips, separator; EGR valve, cooler and throttle removal and cleaning |

Petrol cars swap the last group for spark plugs, coils, throttle body, PCV valve. Skip what the car lacks.

## Per-job notes

- **Struts:** loosen the top nut on the ground a little only if the design allows; never undo the rod nut before the spring is compressed. Pairs. Alignment afterwards.
- **Rear shocks:** support the beam before the lower bolt. The lower bush may be part of the shock.
- **Bushes:** final tightening at ride height, or the rubber twists and tears.
- **Tie rod:** count the turns or mark the thread; toe afterwards.
- **Bearings:** the magnetic encoder side faces the ABS sensor; press on the ring being fitted. New hub nut, staked.
- **Glow plugs:** warm engine, penetrating oil, stop at the torque limit and do not force; a broken plug means the head comes off.
- **Injectors:** wait for rail pressure to drop, absolute cleanliness, new seats and washers, new high-pressure pipes if the manual says so, keep cylinder order, enter the compensation codes, reset learned values.
- **MAF:** only MAF cleaner, no touching the wire, no compressed air, dry fully.
- **Crankcase ventilation:** check for a clogged hose and oil in the intake; look for pressure at the filler with the engine idling.
- **EGR and throttle:** coolant comes out of the cooler, so drain first; new gaskets; do not turn the throttle plate by hand against the motor; clean carbon away from the intake; reset learned values if the scan tool offers it; bleed the cooling system.
- **Brakes:** pump the pedal before driving; rear calipers with a built-in handbrake screw in rather than press in.
- **Clutch or actuator of a robotised gearbox:** initialisation afterwards, in the right order (see diagnostics).

- **Wheel change:** owner's manual only: chock table, jack points, nut order, torque, spare pressure and speed limit. Lean the car about the opposite wheels and keep everything that stands on the ground in a group that does not lean. No two-post lift in the scene.
- **Tyre pressure:** the figure from the manual plus "the label on the car wins". Check whether the factory puncture compressor may be used for topping up at all; some manuals forbid it.

## Automatic excursion

One play/pause button serves every 3D tab. It walks through all steps of all jobs in a loop, and pausing keeps the place. Rules that proved necessary:

- Step time = the step's own movement (camera, parts, pressure, driving scene) + a 2 s pause. Not reading time: the owner found that far too slow; pause is there for reading.
- While it plays, hide the job list and the next/back buttons and centre the picture in the free space (`camera.setViewOffset`). Pausing brings them back.
- Manual clicks (next, back, another job) carry on from there; closing the job or changing the 3D tab pauses; time stands still while a non-3D tab is open.
- Test the whole loop by calling the tick with large time steps and counting that every step was visited and the first one came round again.
- Look at paused frames too: ambient occlusion runs only on still pictures and drew glow sprites as dark squares until they were left out of that pass.

## Review

Open `index.html?debug` through the server and draw each job on one picture:

```js
DBG.sheet(jobIndex, 0, 12, 4)
```
Look at every frame and ask: is the named part visible, is it lit, is it the only thing highlighted, does its label touch it, is the camera outside solid bodies? Expect to change a third of the cameras. Parts under the car need `light: 1`. After adding new jobs, view a few **old** ones too: shared groups break quietly.

Finally click one job through in the real interface, leave it halfway, and confirm the car is whole again.

## Cabin tour

The same engine with a small simulation (rpm, gear, speed, lamps). Useful parts, all taken from the owner's manual with page numbers:

- each switch and stalk, labelled where it really is;
- instrument cluster drawn on a canvas; lamp self-test at ignition ON; every lamp with colour, meaning, action;
- belts, start, moving off forward, backward and on a slope;
- gearbox modes. Use the car's own names. If the user mentions a mode the car lacks (Sport on a robotised box that only has Es), say so;
- initialisation procedures (gearbox, clutch, ECM). Connector pin numbers without a surviving picture must be marked "verify on the wiring diagram".

State in the interface that the driving part is a simplified simulation.
