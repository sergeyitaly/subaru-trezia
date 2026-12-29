#!/usr/bin/env python3
"""Pick the part number that fits this car (rules in car.json) from the catalogue variants.
Usage: python3 -I resolve.py <project_dir>
Reads EPC/_variants.json, writes EPC/_resolved.json:
  {"code|ref": {"num", "orig", "status": "ok|changed|none|unknown", "note", "alts"}}
"""
import sys, os, json, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car

P = sys.argv[1]
C = car.load(P)
D = f'{P}/EPC'
V = json.load(open(f'{D}/_variants.json', encoding='utf-8'))

def ym(s):
    m = re.match(r'(\d{2})/(\d{4})', s)
    return int(m.group(2)) * 12 + int(m.group(1)) if m else None


BUILT = ym(C['built'])
DIMS = {k: (set(g), set(b)) for k, (g, b) in C['dims'].items()}  # fits us / does not


def applies(info):
    """True / False / None (catalogue gives no model hint) for this car."""
    u = info.upper()
    m = re.search(r'(\d{2}/\d{4})\s*[–-]\s*(\d{2}/\d{4})', info)
    if m and not (ym(m.group(1)) <= BUILT <= ym(m.group(2))):
        return False
    m = re.search(r'FROM\s+(\d{2}/\d{4})', u)
    if m and ym(m.group(1)) > BUILT:
        return False
    # tokens from applicability fields, ignoring part numbers like 48510-52F30
    clean = re.sub(r'[0-9A-Z]{5}-[0-9A-Z]{5}(-[0-9A-Z]{2})?', ' ', u)
    toks = set(re.split(r'[^0-9A-Z]+', clean.replace('..', ' '))) - {''}
    seen = False
    for good, bad in DIMS.values():
        if toks & (good | bad):
            seen = True
            if not toks & good:
                return False
    return True if seen else None


out = {}
stat = {'ok': 0, 'changed': 0, 'none': 0, 'unknown': 0}
for code, sec in V.items():
    for ref, vs in sec.items():
        if not vs:
            continue
        orig = vs[0]['n']
        app = [(v, applies(v['info'])) for v in vs]
        good = [v for v, a in app if a]
        unknown = [v for v, a in app if a is None]
        if good:
            main = [v for v in good if 'MAIN' in v['info']]
            pick = (main or good)[-1] if main else good[0]
            # if a MAIN replaces the picked one, prefer it
            for v in good:
                if 'MAIN' in v['info'] and f"Replaces {pick['n']}" in v['info']:
                    pick = v
            st = 'ok' if pick['n'] == orig else 'changed'
            rep = re.search(r'Replaces ([0-9A-Z-]+)', pick['info'])
            note = f"замінює {rep.group(1)}" if rep else ''
            alts = [v['n'] for v in good if v['n'] != pick['n']]
            out[f'{code}|{ref}'] = {'num': pick['n'], 'orig': orig, 'status': st, 'note': note, 'alts': alts}
        elif unknown and len(vs) == 1:
            out[f'{code}|{ref}'] = {'num': orig, 'orig': orig, 'status': 'unknown', 'note': ''}
            st = 'unknown'
        elif unknown:
            out[f'{code}|{ref}'] = {'num': orig, 'orig': orig, 'status': 'unknown', 'note': 'варіанти без позначки моделі'}
            st = 'unknown'
        else:
            out[f'{code}|{ref}'] = {'num': None, 'orig': orig, 'status': 'none', 'note': f"немає варіанту для {C['car_label']}"}
            st = 'none'
        stat[st] += 1
json.dump(out, open(f'{D}/_resolved.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(stat)
