"""Shared helpers: loads <project>/car.json and answers "does this belong to our car?".
Every other script does: sys.path.insert(0, dir of this file); import car; car.load(project_dir)
"""
import json, re

C = {}
NUM = re.compile(r'^[0-9A-Z]{5}-[0-9A-Z]{5}(-[0-9A-Z]{2})?$')


def load(project):
    C.clear()
    C.update(json.load(open(f'{project}/car.json', encoding='utf-8')))
    return C


def foreign(section):
    """Manual page that belongs to another engine of the same model line."""
    return any((section or '').startswith(x) for x in C['foreign_engines'])


def short(s):
    return s['title'].replace(C['title_strip'], '')


def fit(label):
    L = label.upper()
    m = re.match(r'FIG\. \d+ · ([0-9A-Z]+?)(?=[A-Z][A-Z ]|[0-9]?[A-Z]{2,})', label)
    for k, v in C['fig_override'].items():
        if label.startswith('FIG.') and f'· {k}' in label and not label.split('· ')[1].startswith(k + 'A'):
            return v
    if any(k in L for k in C['fig_no']):
        return 'no'
    if label == 'single' or any(k in L for k in C['fig_yes']):
        return 'yes'
    return 'maybe'


def group(code):
    best = ''
    name = 'Інше'
    for p, n in C['groups']:
        if code.startswith(p) and len(p) > len(best):
            best, name = p, n
    return name


def parse(panel):
    lines = [l.strip() for l in panel.split('\n') if l.strip()]
    try:
        i = lines.index('NUMBER') + 1
    except ValueError:
        return []
    rows, cur = [], None
    while i < len(lines):
        l = lines[i]
        if re.match(r'^\d+ more parts', l):
            break
        ref, name = l, lines[i + 1] if i + 1 < len(lines) else ''
        i += 2
        qty, num, alt = '1', '', ''
        while i < len(lines):
            x = lines[i]
            if x.startswith('×'):
                qty = x[1:].strip(); i += 1; continue
            if x == 'drawn in its own section':
                num = '→ see section ' + ref; i += 2 if i + 1 < len(lines) and lines[i + 1] == 'see section' else 1; break
            if NUM.match(x):
                num = x; i += 1
                if i < len(lines) and re.match(r'^\+\d+$', lines[i]):
                    alt = lines[i]; i += 1
                break
            break
        rows.append((ref, name, qty, num, alt))
    return rows
