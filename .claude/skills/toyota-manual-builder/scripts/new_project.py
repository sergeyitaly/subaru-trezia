#!/usr/bin/env python3
"""Create the skeleton of a new guide. Existing files are never overwritten.
Usage: python3 -I new_project.py <project_dir> --title "Toyota Auris 1.4 D-4D" --manual RM12345E [--subtitle "..."] [--owners-pdf name.pdf]
"""
import argparse, json, os, shutil

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('project')
ap.add_argument('--title', required=True)
ap.add_argument('--manual', required=True, help='publication id, also used as the folder name')
ap.add_argument('--subtitle', default='')
ap.add_argument('--owners-pdf', default='manual.pdf')
a = ap.parse_args()
P = a.project
for d in ('EPC/img', 'EPC/s', f'{a.manual}/pages', 'OwnersManual', 'Diagnostics', 'docs-src/diagnostics'):
    os.makedirs(f'{P}/{d}', exist_ok=True)


def put(rel, text):
    dst = f'{P}/{rel}'
    if os.path.exists(dst):
        print('kept   ', rel)
        return
    open(dst, 'w', encoding='utf-8').write(text)
    print('created', rel)


rd = lambda f: open(f'{SK}/{f}', encoding='utf-8').read()
c = json.loads(rd('assets/car.example.json'))
c.update(title=a.title, car_line=a.title, manual_name=a.manual, manual_dir=a.manual, manual_index_title=f'{a.title} - {a.manual}',
         serve_dirs=['EPC', a.manual, 'OwnersManual', 'Diagnostics', 'TechDoc'])
put('car.json', json.dumps(c, ensure_ascii=False, indent=1) + '\n')
t = rd('assets/viewer-template.html')
for k, v in (('@TITLE@', a.title), ('@SUBTITLE@', a.subtitle), ('@MANUAL_DIR@', a.manual), ('@OWNERS_PDF@', a.owners_pdf)):
    t = t.replace(k, v)
put('index.html', t)
put('docs-src/diagnostics/links.json', '{}\n')
put('docs-src/diagnostics/codes.json', '{"sources": {"p": ["Практика, не мануал Toyota", ""]}, "groups": {}, "codes": []}\n')
if not os.path.exists(f'{P}/serve.py'):
    shutil.copy(f'{SK}/scripts/serve.py', f'{P}/serve.py')
    print('created serve.py')
print('next: edit car.json (built, dims, engine, foreign_engines), then references/data.md')
