#!/usr/bin/env python3
"""Make a public copy of the guide for GitHub Pages: own work only, no saved Toyota material, no personal data.
Usage: python3 -I publish.py <project_dir> [--out docs] [--with-journal]
Copied: index.html without the catalogue, order list and manual tabs; i18n/; the "Diagnostics" page.
Left out: saved manual, catalogue, owner's manual, TechDoc, price server, keys, journal.md and notes from own.json.
Links to left-out pages become plain text, so part, page and code numbers stay readable.
Stops with exit code 1 when the result holds a VIN, an email, a local path, a key or a link to a missing file.
"""
import argparse, json, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car

a = argparse.ArgumentParser()
a.add_argument('project')
a.add_argument('--out', default='docs')
a.add_argument('--with-journal', action='store_true', help='also publish the repair history of this car')
a = a.parse_args()
P, C = os.path.abspath(a.project), car.load(a.project)
OUT = os.path.join(P, a.out)
MARK = os.path.join(OUT, '.nojekyll')
if os.path.exists(OUT):
    if not os.path.exists(MARK):
        sys.exit(f'{OUT} exists and was not made by this script: choose another --out')
    shutil.rmtree(OUT)
os.makedirs(f'{OUT}/Diagnostics')
open(MARK, 'w').close()
PRIVATE = [C['manual_dir'], 'OwnersManual', 'EPC', 'TechDoc']
TABS = ['epc', 'list', 'rm', 'om']

s = open(f'{P}/index.html', encoding='utf-8').read()
for t in TABS:
    s, n = re.subn(rf'[ \t]*<button role="tab"[^>]*data-tab="{t}"[^>]*>.*?</button>\n?', '', s)
    s, m = re.subn(rf'[ \t]*<section id="{t}">.*?</section>\n?', '', s)
    assert n == m, f'tab {t}: {n} buttons, {m} sections'
if code := C.get('goatcounter'):                  # visit counter, public copy only
    assert re.fullmatch(r'[a-z0-9-]+', code), 'car.json goatcounter: only the code, as in https://CODE.goatcounter.com'
    assert s.count('</head>') == 1
    s = s.replace('</head>', f'<script data-goatcounter="https://{code}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>\n</head>')
open(f'{OUT}/index.html', 'w', encoding='utf-8').write(s)
if os.path.exists(f'{P}/i18n'):
    shutil.copytree(f'{P}/i18n', f'{OUT}/i18n', ignore=shutil.ignore_patterns('.*'))

if os.path.exists(f'{P}/Diagnostics/data.js'):
    out = open(f'{OUT}/Diagnostics/data.js', 'w', encoding='utf-8')
for raw in open(f'{P}/Diagnostics/data.js', encoding='utf-8') if os.path.exists(f'{P}/Diagnostics/data.js') else ():   # one line per language
    d = json.loads(raw[raw.index('{'):raw.rindex('}') + 1])
    d['docs'].pop('README.md', None)              # instructions for the agent, not a page of the site
    if not a.with_journal:
        d['docs'].pop('journal.md', None)
        for r in d['codes']:
            r.pop('own', None)
    gone = {k for k, l in d['links'].items() if l['k'] == 'doc' and l['v'] not in d['docs']}
    d['links'] = {k: l if 'href' not in l else dict(k=l['k'], t=l['t'], off=1) for k, l in d['links'].items() if k not in gone}
    for x in [*d['groups'].values(), *d['codes']]:
        if 'links' in x:
            x['links'] = [t for t in x['links'] if t not in gone]
    d['docs'] = {n: re.sub(rf"\[([^\]]+)\]\(\.\./(?:{'|'.join(map(re.escape, PRIVATE))})/[^)]*\)", r'\1', t) for n, t in d['docs'].items()}
    out.write(raw[:raw.index('{')] + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + ';\n')
if os.path.exists(f'{OUT}/Diagnostics/data.js'):
    out.close()
    shutil.copyfile(f'{P}/Diagnostics/index.html', f'{OUT}/Diagnostics/index.html')

BAD = {'VIN': r'(?<![A-Za-z0-9])(?=[A-HJ-NPR-Z]*\d)[A-HJ-NPR-Z0-9]{11}\d{6}(?![A-Za-z0-9])', 'email': r'[\w.+-]+@[\w-]+\.[a-z]{2,}(?![\w/])',
       'local path': r'/(?:Users|home|Volumes|private)/\w', 'key': r'(?:api[_-]?key|token|secret)["\']?\s*[:=]\s*["\'][^"\']{8,}'}
errors, size = [], 0
for root, _, files in os.walk(OUT):
    for f in files:
        p = os.path.join(root, f)
        size += os.path.getsize(p)
        text = open(p, encoding='utf-8').read()
        rel = os.path.relpath(p, OUT)
        for name, rx in BAD.items():
            errors += [f'{rel}: {name}: {m[0][:4]}...' for m in re.finditer(rx, text)]
        errors += [f'{rel}: link to private folder: {m[0]}' for m in re.finditer(rf"\.\./(?:{'|'.join(map(re.escape, PRIVATE))})/[\w%][\w./#=%-]*", text)]
        for m in re.finditer(r'(?<![\w-])(?:src|href|data-src)="([^"$#:]+)"', text):
            if not os.path.exists(os.path.join(root, m[1])):
                errors.append(f'{rel}: missing file {m[1]}')
print(f'{OUT}: {size // 1024} KB, journal ' + ('included' if a.with_journal else 'left out') + ', visit counter ' + (C.get('goatcounter') or 'off'))
if errors:
    sys.exit('NOT ready to publish:\n' + '\n'.join(errors[:40]))
print('ready to publish')
