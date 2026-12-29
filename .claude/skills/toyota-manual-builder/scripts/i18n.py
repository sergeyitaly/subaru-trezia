#!/usr/bin/env python3
"""Build and check the second language of the site.
Usage: python3 -I i18n.py <project_dir>
docs-src/i18n/en.json: {"source text": "English text"}. Source texts live in index.html, docs-src/diagnostics/*.md and
codes.json; the key is the source text itself, HTML is split into paragraphs (see tr() in index.html).
docs-src/i18n/diagnostics-en.json: the same for the texts of codes.json, links.json and techdoc.json (used by build_docs.py).
docs-src/diagnostics/en/X.md: the English X.md, line for line like the source, with the same {{placeholders}} and link targets.
Writes i18n/en.js. Exit code 1 when a translation has other numbers, tags or part numbers than its source,
is empty, or still has Cyrillic letters. New untranslated texts: open the site with ?lang=en, go through it, read I18N.miss.
"""
import collections, glob, json, os, re, sys

P = sys.argv[1]
CY = re.compile('[а-яіїєґ]', re.I)


def nums(s, src):
    s = re.sub(r'<[^>]*>', ' ', s)
    s = re.sub(r'(?<=\d)[  ,](?=\d{3}(?!\d))', '', s)          # 15 000 = 15,000
    if src:
        s = re.sub(r'(?<=\d),(?=\d)', '.', s)                       # 3,9 = 3.9
    return collections.Counter(re.findall(r'\d+(?:\.\d+)?', s))


def problems(d):
    out = []
    for k, v in d.items():
        why = []
        if not v.strip():
            why.append('empty')
        if CY.search(v):
            why.append('Cyrillic letters')
        a, b = nums(k, True), nums(v, False)
        if a != b:
            why.append(f'numbers: {sorted((a - b).elements())} -> {sorted((b - a).elements())}')
        ta, tb = (collections.Counter(re.findall(r'<[^>]*>', x)) for x in (k, v))
        if ta != tb:
            why.append('tags')
        for mark in ('⚠', '**', '`', '{{', ']('):
            if k.count(mark) != v.count(mark):
                why.append(f'"{mark}"')
        if why:
            out.append(f'{"; ".join(why)}\n    {k[:150]}\n    {v[:150]}')
    return out


if __name__ == '__main__':
    d = json.load(open(f'{P}/docs-src/i18n/en.json', encoding='utf-8'))
    bad = problems(d)
    n = len(d)
    if os.path.exists(f := f'{P}/docs-src/i18n/diagnostics-en.json'):
        d2 = json.load(open(f, encoding='utf-8'))
        bad += problems(d2)
        n += len(d2)
    for f in sorted(glob.glob(f'{P}/docs-src/diagnostics/en/*.md')):
        name = os.path.basename(f)
        uk, en = (open(x, encoding='utf-8').read().split('\n') for x in (f'{P}/docs-src/diagnostics/{name}', f))
        if len(uk) != len(en):
            bad.append(f'{name}: {len(uk)} lines -> {len(en)}')
            continue
        n += len(uk)
        # links and placeholders are compared whole, the rest of the line by numbers and marks
        tok = lambda x: sorted(re.findall(r'\{\{\w+\}\}|\]\((?:[^)#]+)', x))
        for i, (a, b) in enumerate(zip(uk, en), 1):
            why = [] if tok(a) == tok(b) else ['links']
            if a.count('|') != b.count('|') or re.match(r'\s*(#+|-|\d+\.|>|)', a)[0] != re.match(r'\s*(#+|-|\d+\.|>|)', b)[0]:
                why.append('layout')
            strip = lambda x: re.sub(r'\]\([^)]*\)', '](', x)
            bad += [f'{name}:{i} {x}' for x in why + (problems({strip(a): strip(b)}) if a.strip() else [])]
    os.makedirs(f'{P}/i18n', exist_ok=True)
    with open(f'{P}/i18n/en.js', 'w', encoding='utf-8') as f:
        f.write('window.I18N_EN = ' + json.dumps(d, ensure_ascii=False, indent=0).replace('</', '<\\/') + ';\n')
    print(n, 'texts and lines,', len(bad), 'to look at')
    if bad:
        sys.exit('\n'.join(bad))
