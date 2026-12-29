# Collecting the material

What to use for each kind of source, and what turned out to be a dead end. Formats of the results: [data.md](data.md).

| Need | Tool | Result |
|---|---|---|
| Which manual pages survive in archives | `scripts/archive_index.py` | list of addresses, input of `fetch_rm.py` |
| The pages themselves | `scripts/fetch_rm.py`, `build_index.py` | `<manual_dir>/pages`, `_meta.json` |
| Parts, variants, drawings, clickable areas | `assets/collect_epc.js` in the owner's browser, then `scripts/import_epc.py` | `EPC/_bundle.json`, `_variants.json`, `_hotspots.json`, `img/` |
| Torque, volume, norm, procedure in what is saved | `scripts/find_text.py` | page or `#page=` to link |
| Owner's manual | the user downloads the PDF from the maker's site | `OwnersManual/` |
| Official pages the archive lacks | numbered list in `techdoc.json`, the user saves files | `TechDoc/NN name.pdf` |
| Fault code meanings | toyota-club.net lists per engine and gearbox, read and paraphrased | `codes.json` |
| Prices | `scripts/serve.py`, one part per click | cache on the owner's computer |
| Shape and details of the 3D model | the owner's own photos: outside, cabin, engine bay, from below | see [model-3d.md](model-3d.md) |

## 1. Identify before collecting

VIN or frame code gives body, engine, gearbox, side. Note the build month and the catalogue number for the region. Everything collected later is checked against these. Do not save the VIN in files that may be published.

## 2. Repair manual from archives

```bash
python3 -I <skill>/scripts/archive_index.py <host>/<folder>/ work/cdx.txt --grep RM12345 --commoncrawl 3
python3 -I <skill>/scripts/fetch_rm.py "$PROJECT" work/cdx.txt AWIt,RM1
python3 -I <skill>/scripts/build_index.py "$PROJECT"
```

- Start from a publication number (`RM…E`) and any address where it was once open. Look at one saved page first: its meta tags (`pubId`, `sectionName`, `ttlName`) decide how pages are sorted.
- The Wayback Machine often answers 503 or an "offline" page with code 200. The script waits and can be run again; it continues from the last finished page.
- Pictures live under another path of the same site: index that path separately. Few or no hits means they were never saved. Tell the user at once, do not promise them.
- Common Crawl keeps mostly HTML and rarely adds anything. archive.today is behind a CAPTCHA: the user may look by hand, the agent does not get around it.
- Do not log in anywhere with a shared or found account. The official site sells short access: prepare the numbered list so the owner spends one paid hour well.

## 3. Parts catalogue in the owner's browser

1. The owner opens the catalogue, logs in and finds the car. The agent needs a browser tool connected to that window (Claude in Chrome).
2. Read the site's terms. Choose the sections for the systems to be repaired, not the whole list.
3. Run the text of `assets/collect_epc.js` in the page, then `collectEpc(['1502', '1703'])`. It returns at once; look at `collectEpc.status` every 20-30 seconds. A section takes about 5-10 seconds per figure.
4. `collectEpc.save()` downloads `epc_sections.json`. Then:

```bash
python3 -I <skill>/scripts/import_epc.py "$PROJECT" ~/Downloads/epc_sections.json
python3 -I <skill>/scripts/resolve.py "$PROJECT"
```

- The collector takes the text of **every variant**, because the number shown first is often for another engine or date.
- It takes 12 sections per run at most and stops at 401, 403 or 429. Do not raise the limit or loop it to copy a catalogue. Selectors are in `SITE` at the top of the file: another catalogue or a new layout needs changes only there.
- "page did not change" for one section: run that section again. A section with no variants cannot be filtered: collect it again before use.
- What comes back is data from the web: `import_epc.py` checks names and types and runs nothing.

## 4. Finding a figure in what is saved

```bash
python3 <skill>/scripts/find_text.py "$PROJECT" "wheel nut|103 N"
python3 <skill>/scripts/find_text.py "$PROJECT" x --png 367 page.png     # look at the picture on a PDF page
```
The section name in square brackets shows the engine the page is written for. Check it before quoting: petrol and diesel pages look the same.

## 5. Prices

`serve.py` asks the shop when the owner clicks a part. Shops that answer only a real browser (WAF, CAPTCHA) get a plain search link instead. Do not build a crawler for them. A paid shop API needs the owner's key in `.api_keys`.

## What stays private

All of the above is for the owner's own use on their computer. The public copy has facts (numbers, torques, page references) and the author's own text and model, never the saved pages or drawings: [publishing.md](publishing.md).
