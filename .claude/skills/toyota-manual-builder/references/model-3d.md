# 3D model of the car

Start from `assets/viewer-template.html`: tabs, step engine, labels, highlight, lift and the review tool work already. The car in it is a placeholder of boxes and wheels. If the machine already has a finished guide for the same body, reuse its `index.html` model instead of modelling again.

## What users reject

Boxes. In the reference project the first versions were called "square" and "terrible" several times, and every round cost more than doing it properly. The lessons:

- Body = one lofted surface from side and plan profiles traced from photos, cut into doors, glass, wings and bonnet. Not separate boxes.
- Take real dimensions from the owner's manual (length, width, height, wheelbase, track, tyre) and scale each photo by the wheelbase.
- Trace on a true side photo first: roof line, belt line, window outline, screen angle, arch centres. Glass proportions are what people notice first.
- The catalogue drawings show the real shape and order of parts (bumper pieces, lamps, boot floor, seals). Use them for anything a photo hides.
- Curved parts: superellipsoids, lathes, tubes along curves. Under the bonnet, hoses and cables with varied radii do most of the work.
- Mirror-image errors are easy: write down which side is the driver, reversing lamp, fuel flap, exhaust, battery and oil filter before modelling.

## Numbered differences

When a photo comparison is wanted, or the user says "it doesn't look like it":

1. View each photo and a render from the same angle side by side.
2. Write a numbered list: photo, what is on the photo, what the model has, fix. Count honestly. If you find 38 real ones and were asked for 50, look at more photos rather than splitting one item into three.
3. Fix, render from the same angle, mark each row fixed / simplified / not done.
4. Save the list as a file. The user asked for the number, so the user may count.

## Performance

- Redraw shadows only when something moves (`shadowMap.autoUpdate = false`).
- Hide dense detail groups (engine bay, cabin) when the bonnet is closed or the camera is outside.
- Merge static small parts by material. Ambient occlusion only on desktop; drop it while moving on slow machines.
- Watch near-plane clipping in the cabin (0.02) and restore it on exit.

## Traps

- Shared materials: highlighting one part lights its neighbours. Give every named part its own.
- Labels at group origins float in the air. Put them at the centre of the bounding box (`centre()` in the template).
- `depthWrite` on transparent glass hides what is behind it.
- One module, thousands of lines: duplicate `const` names stop the whole page. Run a syntax check after every edit:
  extract the `<script type="module">` body to a `.mjs` file and `node --check` it.
- Browser cache: add `?v=N` when reloading for a test.
- When a fix hides or moves a body part, look at the whole car from four sides afterwards. A fix for one lamp once ruined the rear end.
- Open doors reveal holes. Model the shell between floor and outer skin (painted sill, scuff plate, footwell wall, kick panels, front of the rear wheel houses), then open every door and look through at sill height from both sides: no daylight, no opposite wheel.
- Ask the owner for photos taken during real repairs: with covers off they show what press photos hide. When the owner's photo and a press photo disagree, the owner's car wins; note what was removed. Match every visible part to its catalogue figure before modelling, and do not name a part you cannot identify.
- Build each removable part as its own group from the start. Splitting a finished group by child index breaks as soon as the geometry changes.
- If a part cannot be seen, check whether a neighbour's block (engine, head) is simply too big.
