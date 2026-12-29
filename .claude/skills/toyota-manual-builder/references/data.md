# Data: manual, parts catalogue, torques, prices

Contents: [car.json](#carjson) · [Repair manual](#repair-manual) · [Parts catalogue](#parts-catalogue) · [Torques](#torques) · [Owner's manual](#owners-manual) · [Prices](#prices) · [Files](#files)

## car.json

`assets/car.example.json` shows every key. The important ones:

| Key | Meaning |
|---|---|
| `built` | `MM/YYYY`. Filters catalogue rows by production period |
| `dims` | For each dimension two lists: tokens that mean our car, tokens that mean another. A row naming a dimension without our token is rejected |
| `fig_yes`, `fig_no`, `fig_override` | Same idea for whole figures. Overrides by figure number, for figures whose label misleads |
| `engine`, `foreign_engines` | As printed in the manual's `sectionName` (`1ND-TV`), not as in the catalogue (`1NDTV`) |
| `manual_name`, `manual_dir` | Publication id and folder |
| `groups` | Code prefix to group title; the longest prefix wins |
| `manual_map` | Catalogue section to manual topics, exactly as in `ttlName` |
| `torque_keys` | `[regex on operation, section]`: moves a torque from a big "engine assembly" page to the right section |
| `kits`, `specs_html` | Service kits and the fluids table |
| `serve_dirs` | The only folders the server exposes |

Different gearboxes share words. "6-speed" may be a manual or a robotised one: check the token against rows you can verify (clutch actuator exists or not) before trusting it.

## Repair manual

1. List what an archive has: `http://web.archive.org/cdx/search/cdx?url=<host>/<path>*&fl=timestamp,original,mimetype,statuscode&filter=statuscode:200`. Save the output to a file.
2. `python3 -I fetch_rm.py <project> <cdx_file> <id prefixes>`. It is slow on purpose, resumable, and sorts pages by the publication id inside the page, so pages of other models land in `_other/`.
3. `build_index.py`. Tell the user how many pages exist and which systems are absent. Expect gaps: in the reference project about 110 pages survived, with **no** suspension, hub, glow-plug or injector procedures, and no illustrations at all.
4. Pictures: check the archive once per path. If they were never saved, say so and use catalogue drawings instead.

Pages of the petrol engine look just like the diesel ones. `foreign_engines` keeps them out of torques and links; when quoting by hand, check `sectionName` in `_meta.json`.

## Parts catalogue

Collect section by section, as the work needs it: service parts first, then the systems the user names. The user's own browser session is the normal way. Save three files in `EPC/`:

```json
// _bundle.json: what a section page shows
{"sections": {"1502": {"code": "1502", "slug": "oil-filter", "title": "... OIL FILTER",
  "figs": [{"label": "FIG. 1 · 151781AEngine 1NDTV ...", "file": "EPC_1502_oil-filter_151781A.webp",
            "panel": "REF\nPART\nNUMBER\n04152\nELEMENT KIT, OIL FILTER\n04152-31110\n+1\n..."}]}}}
// _variants.json: every variant of each reference, with its applicability text
{"1103": {"04111": [{"n": "04111-33182", "info": "MAIN | 11/2010 – 09/2012 | Replaces 04111-33180 | 1NDTV..NLP121"}]}}
// _hotspots.json: clickable areas in percent of the drawing: figure id -> [ref, left, top, width, height]
{"116702": [["90109-06384", 73.03, 8, 15.92, 1.71]]}
```
`panel` is the plain text of the parts table, one value per line, starting after `NUMBER`. Drawings go to `EPC/img/`. A section without a drawing still works; the page shows the table alone.

`resolve.py` picks the number for this car. Read its summary:
- `changed`: the catalogue's first number was wrong for us. This is common (about 1 in 8 here).
- `none`: the part does not exist on this car. Do not mention it in the docs.
- `unknown`: no applicability text. Say "verify by VIN".

Always take numbers from `EPC/parts.csv`, column `number`. The column `catalog_first` is there only to explain differences. Earlier versions of this guide quoted the first number and shipped superseded parts into the docs; `check_parts.py` exists because of that.

Badge twins (Subaru Trezia = Toyota Verso-S) use the Toyota catalogue by frame code.

## Torques

`torque.py` reads `<dl class="torque">` blocks from saved pages, drops foreign engines, and matches by operation name. Then look at the result: a page may give several bolts in one step (A, B, C) and the letter refers to a missing picture. Keep the letters and lengths.

If a user pastes a generic torque list from the internet, do not merge it. Offer to keep it as a separate, clearly marked document.

## Owner's manual

The user downloads the official PDF into `OwnersManual/`. It is the best source for oil grade and volume, coolant, tyre pressure, wheel-nut torque, bulbs, fuses, warning lamps and reset procedures. Note both the printed page and the PDF page; link by `#page=`. Publish the figure with its page, including conditions ("with filter").

## Prices

`serve.py` fetches one part at a time when the user clicks it, caches for a day, and pauses if the shop refuses. Bulk price collection got slow and was blocked; per-click is both faster to use and polite. Rules learned from the user:
- a price, not "search" links; red "none" when there is no offer;
- the exact number must be in the listing title;
- show the brand and its tier; budget brands never win the main price;
- shops change their HTML: if every price turns into "none", test the parser first.

## Files

| Path | Purpose |
|---|---|
| `car.json` | rules for this car |
| `EPC/_*.json` | source data, not served |
| `EPC/s/*.html`, `index.html`, `list.html`, `torque.html`, `parts.csv`, `torque.csv` | generated |
| `<manual_dir>/pages`, `_meta.json` | saved manual |
| `docs-src/diagnostics/` | templates for `Diagnostics/` |
| `index.html`, `serve.py` | site and local server |
