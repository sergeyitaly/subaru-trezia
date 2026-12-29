#!/usr/bin/env python3
"""Extract torque specs from the saved manual pages and match them to EPC sections/parts.
Usage: python3 -I torque.py <project_dir>
Writes EPC/_torque.json, EPC/_torque_parts.json, EPC/torque.csv
"""
import sys, os, re, json, html
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car

P = sys.argv[1]
C = car.load(P)
MDIR = C['manual_dir']
RM, EPC = f'{P}/{MDIR}', f'{P}/EPC'
MAP = C['manual_map']  # EPC code -> manual topic names


meta = json.load(open(f'{RM}/_meta.json'))
txt = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()

TOK = re.compile(r'<p class="s1-heading">(.*?)</p>|<p class="s2-heading">(.*?)</p>|<p class="s3-heading">(.*?)</p>'
                 r'|<dl class="torque">(.*?)</dl>', re.S)
entries = []
for rid, r in meta.items():
    fp = f'{RM}/pages/{rid}.html'
    if r.get('status') != 'ok' or not os.path.exists(fp):
        continue
    if car.foreign(r.get('sectionName')):
        continue  # other engines of this model line
    t = open(fp, encoding='utf-8').read()
    s1 = s2 = ''
    for m in TOK.finditer(t):
        if m.group(1) is not None:
            s1, s2 = txt(m.group(1)), ''
        elif m.group(2) is not None or m.group(3) is not None:
            s2 = txt(m.group(2) or m.group(3))
        else:
            dl = m.group(4)
            sub = ''
            for dm in re.finditer(r'<dd class="(torque-subtitle|torque)">(.*?)</dd>', dl, re.S):
                kind, val = dm.group(1), txt(dm.group(2))
                if kind == 'torque-subtitle':
                    sub = val
                    continue
                nm = re.match(r'([\d.]+)\s*N\*m', val)
                kgf = re.search(r'([\d.]+)\s*kgf\*cm', val)
                entries.append({'rid': rid, 'topic': r.get('ttlName', ''), 'para': r.get('paraName', ''),
                                'op': s1, 'step': s2, 'sub': sub,
                                'nm': nm.group(1) if nm else val, 'kgf': kgf.group(1) if kgf else ''})

by_topic = defaultdict(list)
for e in entries:
    by_topic[e['topic']].append(e)

sec = defaultdict(list)
seen = set()
for code, topics in MAP.items():
    for tp in topics:
        for e in by_topic.get(tp, []):
            k = (e['rid'], e['op'], e['step'], e['sub'], e['nm'])
            if k not in seen:
                seen.add(k); sec[code].append(e)

# re-home entries by operation keywords to the most relevant EPC section
KEYS = C['torque_keys']
bundle_codes = set(json.load(open(f'{EPC}/_bundle.json'))['sections'])
moved = defaultdict(list)
for code, lst in sec.items():
    for e in lst:
        tgt = code
        for rx, c in KEYS:
            if re.search(rx, e['op']) and c in bundle_codes:
                tgt = c; break
        moved[tgt].append(e)
sec = dict(moved)
json.dump(sec, open(f'{EPC}/_torque.json', 'w'), ensure_ascii=False, indent=0)

# match EPC part rows to torque context by part name
STOP = {'ASSY', 'SUB-ASSY', 'SUB', 'NO.1', 'NO.2', 'NO.3', 'RH', 'LH', 'FRONT', 'REAR', 'W/', 'THE', 'FOR', 'AND'}
def phrase(name):
    n = re.sub(r'\(.*?\)', '', name).upper()
    parts = [p.strip() for p in n.split(',') if p.strip()]
    if not parts:
        return None
    words = [w for w in (' '.join(parts[1:] + parts[:1])).split() if w not in STOP and len(w) > 2]
    return words if words else None

bundle = json.load(open(f'{EPC}/_bundle.json'))['sections']
parse = car.parse
matches = {}
for code, lst in sec.items():
    if code not in bundle:
        continue
    for f in bundle[code]['figs']:
        for ref, name, qty, num, alt in parse(f['panel']):
            if re.match(r'^(BOLT|NUT|SCREW|STUD|WASHER|CLIP)\b', name.upper()) and '(' not in name:
                continue  # generic fasteners: no context to match
            w = phrase(name.split('(FOR ')[-1] if '(FOR ' in name.upper() else name)
            if not w or len(w) < 2:
                continue  # single-word names (RADIATOR, BATTERY...) are too vague
            hits = []
            for e in lst:
                ctx = f"{e['op']} {e['step']} {e['sub']}".upper()
                if all(x in ctx for x in w):
                    hits.append(f"{e['nm']} N·m" + (f" ({e['sub']})" if e['sub'] else ''))
            if hits:
                matches[f'{code}|{ref}'] = '; '.join(dict.fromkeys(hits))
json.dump(matches, open(f'{EPC}/_torque_parts.json', 'w'), ensure_ascii=False, indent=0)

with open(f'{EPC}/torque.csv', 'w', encoding='utf-8-sig') as fh:
    fh.write('epc_section;manual_topic;operation;step;bolt;N_m;kgf_cm;manual_page\n')
    for code, lst in sorted(sec.items()):
        for e in lst:
            fh.write(';'.join([code, e['topic'], e['op'], e['step'].replace(';', ','), e['sub'], e['nm'], e['kgf'],
                               f"{MDIR}/pages/{e['rid']}.html"]) + '\n')
print(f'torque specs: {len(entries)} on {len({e["rid"] for e in entries})} pages; '
      f'EPC sections with torque: {len(sec)}; part rows matched: {len(matches)}')
