# Publishing on GitHub Pages

Only when the user asks. A public push cannot be taken back: copies and history stay.

## What goes out

| Public | Stays on the owner's computer |
|---|---|
| `docs/` made by `publish.py`: 3D car, jobs, tour, fault code search | saved manual, `EPC/`, `OwnersManual/`, `TechDoc/`: material of Toyota and other sites |
| `index.html`, `i18n/`, `car.json`, `docs-src/`, this skill | `.api_keys`, scan reports and screenshots (VIN, email, device serial) |
| `README.md`, `.gitignore` | `journal.md`, `own.json`: repair history of the car; `.claude/` settings, logs, other skills |

Ask before `--with-journal`. History of this one car belongs in `journal.md` and `own.json`, never in `codes.json` or other documents: those are public.

## Steps

```bash
python3 -I <skill>/scripts/i18n.py "$PROJECT"           # only if the site has a second language
python3 -I <skill>/scripts/build_docs.py docs-src/diagnostics "$PROJECT"
python3 -I <skill>/scripts/publish.py "$PROJECT"        # writes docs/, exit 1 on VIN, email, local path, key, dead link
python3 -m http.server 8790 --bind 127.0.0.1 -d docs    # look at every tab, stop it afterwards
```

1. `.gitignore` is a **whitelist**: ignore `/*`, then allow single paths. A new private file is then safe by default.
2. Check the global git identity. A work email must not get into a public history: set `git config user.email <id>+<login>@users.noreply.github.com` for this repository only (id from `gh api user`).
3. `git add -A`, then read the whole `git diff --cached --name-only` list and scan the staged content for the VIN and emails before the commit.
4. Push, then `gh api -X POST repos/<owner>/<repo>/pages -f 'source[branch]=main' -f 'source[path]=/docs'`. Wait for `gh api repos/<owner>/<repo>/pages/builds/latest` to say `built`.
5. Open the live address: tabs, one job, one code, console. Pages paths are case sensitive.

Optional: a small icon link to the repository as the last item inside `<nav>` of `index.html` (an `<a>`, not a `button`: buttons there are tabs). On a phone the menu scrolls sideways, so check that the icon can be reached.

Visit counter (only if the user asks): the user creates a free GoatCounter account and gives you the site code, never the password; put it into `car.json` as `"goatcounter": "code"`. `publish.py` adds the script to the public copy only. Tab and job names are counted as events, typed codes are not. Keep the short notice on the page. GitHub's own traffic page counts the repository, not the site, and its clones are mostly bots.

To update: change the sources, run the same steps, commit, push. Never edit `docs/` by hand.

The public copy has no catalogue and no order list, so give readers another way to buy: a "Parts" tab built in `index.html` from the `parts` of every job (number, name, quantity, job), each with shop search links by number, plus a link to the official paid manual (toyota-tech.eu in Europe). No prices, drawings or stock data: the shop shows them.

Tell the user which tabs are absent online and why. Links to them are plain text there; part and page numbers stay.
