#!/usr/bin/env python3
"""Merge a file saved by assets/collect_epc.js into EPC/ of the project.
Usage: python3 -I import_epc.py <project_dir> <epc_sections.json>
Updates _bundle.json, _variants.json, _hotspots.json and writes drawings to EPC/img/. Sections already there are
replaced, others stay. The input is data from the web: names are checked, nothing from it is executed.
"""
import base64, json, os, re, sys

P, SRC = sys.argv[1:3]
E = f'{P}/EPC'
os.makedirs(f'{E}/img', exist_ok=True)
new = json.load(open(SRC, encoding='utf-8'))
bad = [c for c in new['sections'] if not re.fullmatch(r'\d{4}', c)]
if bad:
    sys.exit(f'unexpected section codes: {bad}')


def merge(name, part, key=None):
    path = f'{E}/{name}'
    d = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    (d.setdefault(key, {}) if key else d).update(part)
    with open(path + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False)
    os.replace(path + '.tmp', path)


n = 0
for name, uri in new.get('images', {}).items():
    m = re.fullmatch(r'data:image/(webp|png|jpeg|gif);base64,([A-Za-z0-9+/=]+)', uri)
    if not m or not re.fullmatch(r'EPC_[\w.-]+\.(webp|png|jpe?g|gif)', name):
        print('skipped image', name[:80])
        continue
    with open(f'{E}/img/{name}', 'wb') as f:
        f.write(base64.b64decode(m[2]))
    n += 1
merge('_bundle.json', new['sections'], 'sections')
merge('_variants.json', new.get('variants', {}))
merge('_hotspots.json', new.get('hotspots', {}))
for c, s in sorted(new['sections'].items()):
    have = len(new.get('variants', {}).get(c, {}))
    print(c, s['title'], '|', len(s['figs']), 'figures,', have, 'parts with variants' + ('' if have else '  <- numbers cannot be filtered, collect again'))
print(n, 'drawings. Next: resolve.py, build_site.py')
