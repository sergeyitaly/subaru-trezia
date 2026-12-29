#!/usr/bin/env python3
"""Put links to the parts catalogue on the repair-manual index and on every manual page (safe to rerun).
Usage: python3 -I link_manual.py <project_dir>   (run after build_index.py and build_site.py)
"""
import sys, json, re, html, os
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car

P = sys.argv[1]
C = car.load(P)
EPC, RM = f'{P}/EPC', f"{P}/{C['manual_dir']}"
e = html.escape

MAP = C['manual_map']

meta = json.load(open(f'{RM}/_meta.json'))
epc = json.load(open(f'{EPC}/_bundle.json'))['sections']
pages_by_ttl = defaultdict(list)
for rid, r in meta.items():
    fp0 = f'{RM}/pages/{rid}.html'
    if r.get('status') == 'ok' and os.path.exists(fp0):
        s0 = open(fp0, encoding='utf-8').read()
        s1 = re.sub(r'<!--xlink-->.*?<!--/xlink-->', '', s0, flags=re.S)  # clear old banners everywhere
        if s1 != s0:
            open(fp0, 'w', encoding='utf-8').write(s1)
        if car.foreign(r.get('sectionName')):
            continue  # other engines: not linked
        pages_by_ttl[r.get('ttlName', '')].append((r.get('paraName') or r.get('DC.Title') or rid, rid))

# ttl -> epc codes
ttl_codes = defaultdict(list)
for code, ttls in MAP.items():
    if code in epc:
        for t in ttls:
            if t in pages_by_ttl:
                ttl_codes[t].append(code)

def stitle(code):
    return car.short(epc[code])

MARK_S, MARK_E = '<!--xlink-->', '<!--/xlink-->'
def strip(t):
    return re.sub(re.escape(MARK_S) + '.*?' + re.escape(MARK_E), '', t, flags=re.S)

# 1) manual index: parts links after each topic summary
p = f'{RM}/index.html'
t = strip(open(p, encoding='utf-8').read())
n2 = 0
for ttl, codes in ttl_codes.items():
    links = ' · '.join(f'<a href="../EPC/s/{c}.html">{c} {e(stitle(c))}</a>' for c in codes)
    tag = f'{MARK_S}<div style="font-size:13px;margin:2px 0 4px 18px">🔧 Деталі: {links}</div>{MARK_E}'
    pat = rf'(<summary>{re.escape(e(ttl))} \(\d+\)</summary>)'
    t, k = re.subn(pat, lambda m: m.group(1) + tag, t, count=1)
    n2 += k
open(p, 'w', encoding='utf-8').write(t)

# 2) each manual page: banner at top of body
n3 = 0
for ttl, codes in ttl_codes.items():
    links = ' · '.join(f'<a href="../../EPC/s/{c}.html">{c} {e(stitle(c))}</a>' for c in codes)
    banner = (f'{MARK_S}<div style="font:14px -apple-system,Arial,sans-serif;background:#eef4ff;border:1px solid #c9dafc;'
              f'padding:8px 12px;margin:0 0 12px">🔧 Деталі для цієї процедури: {links}'
              f' · <a href="../index.html">← зміст мануалу</a></div>{MARK_E}')
    for name, rid in pages_by_ttl[ttl]:
        fp = f'{RM}/pages/{rid}.html'
        s = strip(open(fp, encoding='utf-8').read())
        s, k = re.subn(r'(<body[^>]*>|</head>)', lambda m: m.group(1) + banner, s, count=1)
        open(fp, 'w', encoding='utf-8').write(s)
        n3 += k
print(f'manual topics linked: {n2}; manual pages with banner: {n3}')
