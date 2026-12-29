#!/usr/bin/env python3
"""Check every part number used in the 3D scenarios and diagnostics against EPC/parts.csv.
Usage: python3 -I check_parts.py <project_dir> [file ...]      (default: index.html and Diagnostics/*.md)
Reports: OLD   superseded or other-variant number, with the one chosen for this car
         ALT   valid alternative (fine, but say so in the text)
         NONE  number absent from the collected catalogue - verify by hand
Exit code 1 if anything is OLD or NONE.
"""
import csv, glob, os, re, sys

P = sys.argv[1]
files = sys.argv[2:] or [f'{P}/index.html'] + sorted(glob.glob(f'{P}/Diagnostics/*.md'))
mine, alt, first = set(), set(), {}
for r in csv.DictReader(open(f'{P}/EPC/parts.csv', encoding='utf-8-sig'), delimiter=';'):
    if r['fits'] == 'no':
        first.setdefault(r['catalog_first'], set())
        continue
    mine.add(r['number'])
    alt.update(r['alternatives'].split())
    first.setdefault(r['catalog_first'], set()).add(r['number'])
bad = 0
for f in files:
    t = re.sub(r'https?://\S+|data:[^"\')]+', ' ', open(f, encoding='utf-8').read())
    for n in sorted(set(re.findall(r'(?<![\w-])\d[0-9A-Z]{4}-[0-9A-Z]{5}(?![\w-])', t))):
        if n in mine or n.startswith('09'):  # 09xxx = special service tools, not in the parts catalogue
            continue
        kind = 'OLD' if n in first else 'ALT' if n in alt else 'NONE'
        bad += kind != 'ALT'
        print(f'{kind:5}{n}  {os.path.basename(f)}  {"-> " + ", ".join(sorted(first[n])) if first.get(n) else ""}')
print('problems:', bad)
sys.exit(bool(bad))
