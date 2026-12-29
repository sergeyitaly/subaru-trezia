# Diagnostics documents

Readers: an agent or a mechanic with a symptom, a code or a measured value. Write in the user's language, short, tables first.

## Files

Templates live in `docs-src/diagnostics/*.md`, output in `Diagnostics/`. In templates write `{{KEY}}` for a manual page (listed in `links.json`) and `{{OM430}}` for page 430 of the owner's manual PDF, then run:

```bash
python3 -I <skill>/scripts/build_docs.py docs-src/diagnostics "$PROJECT"
python3    <skill>/scripts/check_diag.py "$PROJECT"
```

| File | Content |
|---|---|
| `README.md` | the car in two lines, what it does **not** have, file table, work order, rules |
| `symptoms.md` | symptom → suspects in the manual's order → check; links to the repair job |
| `dtc.md` | only codes with a saved page: meaning, condition, order of checks |
| `parameters.md` | value, condition, norm, "ours or caution", source |
| `warning-lamps.md` | lamp → can I drive → what first |
| `after-replacement.md` | part replaced → initialise, register, calibrate, in order |
| `scan-tools.md` | which tool for which task, menu paths printed in the manual, empty table for values measured on this car |
| `techstream.md`, `ap200.md` | one numbered procedure per tool: prepare, connect, choose the car, read and **save before clearing**, live data, active test, utilities, finish, what not to do |
| `journal.md` | what really happened on this car: dates, codes, freeze frame read line by line, cause, what is still open. No VIN, email or device serial from the reports |
| `codes.json` | the fault code base behind the site's code search |
| `missing.md`, `techdoc.json` | numbered shopping list for a short paid access to the official site; `{{TECHDOC}}` ticks items off when `TechDoc/NN name.pdf` appears. Log in, payment and saving are the owner's job; then move torques, norms and steps from the files into the guide |
| `sources-and-gaps.md` | what the archive lacks and which saved pages belong to another variant |

## Fault code search (tab "Діагностика")

`build_docs.py` turns `codes.json` and all `*.md` into `Diagnostics/index.html` + `data.js` (page source: `assets/diagnostics.html`; do not edit the output). The page accepts Cyrillic look-alikes, spaces, sub-codes, several codes at once, part of a code or a word.

```json
{"sources": {"rm": ["Repair manual", ""], "l1": ["Engine code list", "https://..."], "p": ["Practice", ""]},
 "groups": {"raillow": {"sys": "Двигун", "drive": "ok|care|stop", "causes": ["..."], "check": ["..."], "links": ["to:Паливний_фільтр", "om:441"], "tip": "safety"}},
 "codes": [{"c": "P0087", "t": "meaning", "g": "raillow", "s": ["l1"], "cs": "rm", "cond": "when it sets", "note": "", "fit": "maybe|no"}]}
```

- What happened on this very car goes into `own.json` (`{"P1229": "..."}`), not into `note`: the card shows it with a link to `journal.md`, and `publish.py` leaves it out of the public copy.
- A code inherits causes, checks and links from its group and may override any of them. The same code may occur in several units (P0562, U0100): one record each.
- `s` = where the **meaning** comes from. `cs` = where the **causes** come from; without it the page says "practice". Never set `cs: rm` unless the saved page gives them.
- Link tokens: `rm:KEY om:430 doc:file.md cat:SECTION/REF to:Job_name tour:Tour_name`. The build stops on a page, part, or job that does not exist or does not fit the car.
- Meanings: first the saved manual, then a list for this exact engine and gearbox (toyota-club.net has `files/techdata/dtc/` pages per engine and transmission), then general lists marked as such. Paraphrase and link, do not copy text. Use `fit` for systems the car lacks.
- `Diagnostics` must be in `serve_dirs`, otherwise the tab gives 404.

## Scan tool procedures

- Read the tool's own manual and name its model. If only a sister model's manual is available, say so on top of the page and mark what is unconfirmed.
- Menu paths come from the repair manual ("Enter the following menus"). Take them only from pages for this engine and gearbox.
- The owner's screenshots and saved reports beat a generic tool manual: take menu names and the selected model period from them, and compare the period with the build date. In a freeze frame read engine speed, vehicle speed and starter signal first: they tell when the code was stored, which may not be the moment the owner describes.
- Do not promise coding, initialization or regeneration with a cheap tool until its menu for this car shows it. Give the no-scanner route if the manual has one.
- No links to cracked software.

## Order of work for the agent (put it in README)

symptom and conditions → safety → battery voltage, fuses → codes from all units with freeze frame → suspects in the manual's order → one measurement at a time against the norm → part number from `parts.csv` → actions after replacement → road test and recheck.

## Rules

- Three levels, always visible: **manual** (page), **catalogue** (number), **practice** (no Toyota figure).
- A norm taken from another engine's page is marked "caution".
- Odd printed values stay as printed, with a remark. Do not silently correct the manual.
- Suspect order in manual tables is by probability. Keep it.
- Never advise replacing a control unit before power, ground and wiring are checked.
- Without the picture, give connector and pin numbers from the text and say the drawing is missing.
- Control units differ by variant too. A shift-lock computer in the catalogue belonged to the CVT car; `check_parts.py` caught it.
