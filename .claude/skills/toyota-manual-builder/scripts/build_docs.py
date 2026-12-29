#!/usr/bin/env python3
"""Expand source placeholders in the diagnostics templates and build the "Diagnostics" page.
Usage: python3 -I build_docs.py <templates_dir> <project_dir>
<templates_dir>/links.json: {"MMTSYM": ["link text", "RM100000000N2TT.xml"], ...}
In *.md:  {{MMTSYM}} -> link to that manual page;  {{OM430}} -> link to page 430 of the owner's manual PDF.
<templates_dir>/codes.json (optional): fault code base, see references/diagnostics.md.
  Link tokens in it: rm:KEY  om:430  doc:file.md  cat:SECTION[/REF]  to:Job_name  tour:Tour_name
  An unknown token stops the build. Output: Diagnostics/index.html + data.js.
<templates_dir>/own.json (optional, private): {"P1229": "what happened on this very car"}; shown on the code card with a
  link to journal.md. publish.py leaves own.json, journal.md and these notes out of the public copy.
<templates_dir>/techdoc.json (optional): numbered list of official pages still wanted; {{TECHDOC}} -> table that is
  ticked off by files TechDoc/NN*.pdf saved by the owner.
Edit the templates, never the generated files in Diagnostics/.
"""
import csv, glob, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import car

T, P = sys.argv[1:3]
C = car.load(P)
K = json.load(open(f'{T}/links.json', encoding='utf-8'))
pdf = [os.path.basename(x) for x in glob.glob(f'{P}/OwnersManual/*.pdf')]


def techdoc():
    from urllib.parse import quote
    want = json.load(open(f'{T}/techdoc.json', encoding='utf-8'))
    have = sorted(os.path.basename(x) for x in glob.glob(f'{P}/TechDoc/*') if re.search(r'\.(pdf|png|jpe?g|webp)$', x, re.I))
    ref = lambda f: f"[{re.sub(r'[|]', ' ', f)}](../TechDoc/{quote(f)})"
    num = lambda f: int(m[1]) if (m := re.match(r'(\d{1,2})(?!\d)', f)) else 0
    rows = [f"| {w['n']} | {w['t']} | {w['where']} | {w['why']} | " + ('є: ' + ', '.join(got) if (got := [ref(f) for f in have if num(f) == w['n']]) else 'немає') + ' |' for w in want]
    rest = [ref(f) for f in have if num(f) not in {w['n'] for w in want}]
    return '\n'.join(['| № | Що | Розділ на сайті Toyota | Навіщо | Файл |', '|---|---|---|---|---|', *rows]) + ('\n\nБез номера пункту: ' + ', '.join(rest) if rest else '')


def link(m):
    k = m[1]
    if k == 'TECHDOC':
        return techdoc()
    if re.fullmatch(r'OM\d+', k):
        return f'[посібник, с. {k[2:]}](../OwnersManual/{pdf[0]}#page={k[2:]})'
    text, page = K[k]  # KeyError = unknown placeholder: fix the template
    return f"[{text}](../{C['manual_dir']}/pages/{page}.html)"


os.makedirs(f'{P}/Diagnostics', exist_ok=True)
docs = {}
for f in sorted(glob.glob(f'{T}/*.md')):
    out = re.sub(r'\{\{(\w+)\}\}', link, open(f, encoding='utf-8').read())
    name = os.path.basename(f)
    open(f'{P}/Diagnostics/{name}', 'w', encoding='utf-8').write(out)
    docs[name] = out
    print(name)
if not os.path.exists(f'{T}/codes.json'):
    sys.exit()

B = json.load(open(f'{T}/codes.json', encoding='utf-8'))
site = open(f'{P}/index.html', encoding='utf-8').read()
parts = {}
if os.path.exists(f'{P}/EPC/parts.csv'):
    for r in csv.DictReader(open(f'{P}/EPC/parts.csv', encoding='utf-8-sig'), delimiter=';'):
        if r['fits'] != 'no':
            parts.setdefault((r['section'], r['ref']), r['number'])
title = lambda n: re.search(r'^# (.+)$', docs[n], re.M)[1]


def resolve(tok):
    kind, _, v = tok.partition(':')
    if kind == 'rm':
        text, page = K[v]
        href = f"../{C['manual_dir']}/pages/{page}.html"
        assert os.path.exists(f'{P}/Diagnostics/{href}'), tok
        return dict(k=kind, t=text, href=href)
    if kind == 'om':
        return dict(k=kind, t=f'с. {int(v)}', href=f'../OwnersManual/{pdf[0]}#page={v}')
    if kind == 'doc':
        return dict(k=kind, t=title(v), v=v)
    if kind == 'cat':
        sec, _, ref = v.partition('/')
        assert os.path.exists(f'{P}/EPC/s/{sec}.html'), tok
        num = parts[(sec, ref)] if ref else ''
        return dict(k=kind, t=num or f'розділ {sec}', href=f'../EPC/s/{sec}.html' + (f'#ref={ref}' if ref else ''))
    if kind in ('to', 'tour'):
        name = v.replace('_', ' ')
        assert f"n: '{name}'" in site, f'no such job on the site: {tok}'
        return dict(k=kind, t=name, v=name)
    raise ValueError(f'unknown link token {tok}')


OWN = json.load(open(f'{T}/own.json', encoding='utf-8')) if os.path.exists(f'{T}/own.json') else {}
assert not (lost := OWN.keys() - {r['c'] for r in B['codes']}), f'own.json: no such codes: {lost}'
for r in B['codes']:
    if r['c'] in OWN:
        r['own'] = OWN[r['c']]
        if 'journal.md' in docs:
            r['links'] = ['doc:journal.md', *r.get('links', B['groups'][r['g']].get('links', []))]
toks = {t for x in [*B['groups'].values(), *B['codes']] for t in x.get('links', [])}
for r in B['codes']:
    assert r['g'] in B['groups'], r
    assert re.fullmatch(r'[PCBU][0-9A-F]{4}(/\d\d)?', r['c']), r['c']
    assert all(s in B['sources'] for s in r['s']), r['c']
data = dict(title=C.get('title', ''), links={t: resolve(t) for t in sorted(toks)}, docs=docs, **B)
js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
open(f'{P}/Diagnostics/data.js', 'w', encoding='utf-8').write('window.DIAG = ' + js + ';\n')
shutil.copyfile(f'{HERE}/../assets/diagnostics.html', f'{P}/Diagnostics/index.html')
print(f"index.html, data.js: {len(B['codes'])} code records, {len(toks)} link targets")
