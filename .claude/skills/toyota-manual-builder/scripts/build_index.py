#!/usr/bin/env python3
"""Build index.html (table of contents) for the downloaded manual pages.
Usage: python3 -I build_index.py <project_dir>
"""
import sys, json, html, os
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car

C = car.load(sys.argv[1])
OUT = f"{sys.argv[1]}/{C['manual_dir']}"
meta = json.load(open(f'{OUT}/_meta.json'))
tree = defaultdict(lambda: defaultdict(list))
n = 0
for rid, r in meta.items():
    if r.get('status') != 'ok' or not os.path.exists(f'{OUT}/pages/{rid}.html'):
        continue
    n += 1
    cat = r.get('servcatName') or 'Other'
    ttl = r.get('ttlName') or r.get('sectionName') or '?'
    name = r.get('paraName') or r.get('DC.Title') or rid
    eng = (r.get('sectionName') or '').split(' ')[0]
    if eng in C['foreign_engines']:
        name += f" [{eng} — не для {C['engine']}]"
    elif eng == C['engine']:
        name += f' [{eng}]'
    tree[cat][ttl].append((name, rid))

e = html.escape
parts = [f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{C['title']} {C['manual_name']}</title>
<style>
body{{font-family:-apple-system,Segoe UI,Arial,sans-serif;max-width:1000px;margin:0 auto;padding:16px;background:#fff;color:#222}}
h1{{font-size:22px}} h2{{font-size:18px;border-bottom:2px solid #c00;padding-bottom:4px;margin-top:28px}}
details{{margin:4px 0 4px 8px}} summary{{cursor:pointer;font-weight:600}}
ul{{margin:4px 0 8px 0}} a{{color:#0645ad}} .note{{color:#666;font-size:14px}}
</style></head><body>
<h1>{C['manual_index_title']}</h1>
<p class="note">Restored from the Wayback Machine. {n} pages archived.
Only part of the manual was archived; missing images are not recoverable.</p>''']
for cat in sorted(tree):
    parts.append(f'<h2>{e(cat)}</h2>')
    for ttl in sorted(tree[cat]):
        items = sorted(tree[cat][ttl])
        parts.append(f'<details open><summary>{e(ttl)} ({len(items)})</summary><ul>')
        parts += [f'<li><a href="pages/{rid}.html">{e(name)}</a></li>' for name, rid in items]
        parts.append('</ul></details>')
parts.append('</body></html>')
open(f'{OUT}/index.html', 'w', encoding='utf-8').write('\n'.join(parts))
print(f'index.html: {n} pages, {len(tree)} categories')
