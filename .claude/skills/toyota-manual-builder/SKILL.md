---
name: toyota-manual-builder
description: Build a complete offline repair-and-parts guide for one Toyota (or badge twin such as Subaru Trezia) from scratch - saved repair manual pages, parts catalogue filtered to the exact car, torque table, order list with live prices, owner's manual, a tabbed site with a 3D car model, step-by-step 3D maintenance and repair scenarios (oil, filters, brakes, suspension, bushes, wheel bearings, tie rods, glow plugs, injectors, MAF, crankcase ventilation, EGR), a cabin tour, a fault code search with causes and links, scan tool procedures and fault-finding documents. Use when the user wants a manual, service guide, parts lookup, maintenance or repair scenario, or diagnostics reference for a Toyota model, gives a VIN or frame number and asks what fits, wants to add a new repair job, 3D scenario or system to an existing guide of this kind, or asks to rebuild or check one. Also use for requests in Ukrainian or Russian such as "створи керівництво по ремонту", "додай сценарій заміни", "підбери запчастини по VIN".
---

# Toyota manual builder

Result: a folder that works offline from `http://127.0.0.1:8765` and answers four questions about **one exact car**: which part, what torque, how to do the job, what is broken.

Two rules decide the quality of the whole thing:

1. **One car, not one model.** A model line mixes engines, gearboxes and steering sides. The first number a catalogue shows is often for another variant. Everything passes through the filter in `car.json`.
2. **Every number has a source.** Torque, volume, resistance: link to the page, or write that the archive has no page. A plausible invented torque can break a bolt or a brake.

## Start

Ask only for what you cannot find: VIN or frame code, build month, engine, gearbox, steering side, and photos of the real car if a 3D model is wanted. Read the frame code before asking (it usually gives engine and body).

```bash
python3 -I <skill>/scripts/new_project.py <project_dir> --title "Toyota Auris 1.4 D-4D" --manual RM12345E
```
This creates the folders, `car.json`, `index.html` (from the template), `serve.py` and `docs-src/diagnostics/`. It never overwrites existing files. Fill in `car.json` next; see [references/data.md](references/data.md).

If the project already exists, look at what it has and do only the missing stage. For "add a repair job", go straight to stage 6.

## Stages

Show the user a working result after every stage. Do not build everything and reveal it at the end.

| # | Stage | How | Done when |
|---|---|---|---|
| 1 | Identify the car | VIN/frame, `car.json` | dims, build date and foreign engines are filled in |
| 2 | Repair manual | `archive_index.py`, `fetch_rm.py`, `build_index.py` | index opens; user told what share was saved and that pictures may be missing |
| 3 | Parts catalogue | `collect_epc.js` in the owner's browser, `import_epc.py`, `resolve.py` | `none` and `unknown` rows reviewed, not ignored |
| 4 | Torques, links, site | `torque.py`, `build_site.py`, `link_manual.py` | catalogue opens, manual and parts link to each other |
| 5 | Owner's manual, fluids | user downloads the PDF; `specs_html`, `kits` | each figure has its page number |
| 6 | 3D model and scenarios | [model-3d.md](references/model-3d.md), [scenarios.md](references/scenarios.md) | contact sheet of every job viewed |
| 7 | Cabin tour | end of [scenarios.md](references/scenarios.md) | each lamp and button matches the owner's manual |
| 8 | Diagnostics | [diagnostics.md](references/diagnostics.md) | `check_diag.py` clean; code search opens every link type |
| 9 | Final check | below | all green, report written |
| 10 | Second language (if asked) | [localization.md](references/localization.md), `i18n.py` | nothing left in `I18N.miss`; source language unchanged |
| 11 | Publish (only if the user asks) | [publishing.md](references/publishing.md), `publish.py` | `publish.py` says ready; live site opened and checked |

How to collect the material, with a tool for each source: [references/collecting.md](references/collecting.md). Formats and rules for stages 2-5: [references/data.md](references/data.md).

Rebuild after any data change, in this order (all scripts are safe to rerun):

```bash
for s in resolve torque build_index build_site link_manual; do python3 -I <skill>/scripts/$s.py "$PROJECT" || break; done
```

## Final check

```bash
python3 -I <skill>/scripts/check_parts.py "$PROJECT"   # superseded or foreign part numbers in scenarios and docs
python3    <skill>/scripts/check_diag.py  "$PROJECT"   # links, anchors, numbers against the source page (needs PyMuPDF for the PDF)
```
Then in a browser: every tab opens; every job steps to the end and closing it restores the car; no console errors; `/car.json`, `/.api_keys` and `/EPC/_bundle.json` return 404. Look at screenshots yourself. "No errors in the console" does not mean the picture is right.

## Boundaries

- Collect only the catalogue sections needed for this car. Do not copy a whole paid or protected catalogue, even if asked: explain and offer the per-section way.
- Stop at 429, 403 or a CAPTCHA. No bypassing. Slow down, or let the user open the page in their own browser.
- The user logs in, pays and downloads. Never ask for passwords or API keys in chat: keys go into `.api_keys`, which `serve.py` never serves.
- Keep VIN, name and address out of the pages, the docs and requests to other sites. Only the catalogue lookup itself needs the VIN.
- Never publish the saved manual, catalogue drawings, owner's manual or photos from the web: they belong to others. Only the public copy made by `publish.py` goes online.
- Do not buy anything. The order list is as far as it goes.
- Safety-critical steps (springs under load, lifted car, fuel rail pressure, airbags, brakes) carry a visible warning in the step.

## Report to the user

In their language, short: what was added, what was checked, and what is **missing**: systems with no manual pages, torques without a source, simplified geometry, parts the maker does not sell separately. When the user asked for a counted list ("find 50 differences"), number the list and save it as a file.
