#!/usr/bin/env python3
"""Find a word in the saved manual pages and in PDF files, with the page to link to.
Usage: python3 find_text.py <project_dir> <regex> [--png PAGE out.png]
  python3 find_text.py . "wheel nut|103 N"            pages of the manual, PDF pages of OwnersManual/ and TechDoc/
  python3 find_text.py . x --png 367 page.png          look at a PDF page of the owner's manual as a picture
PDF needs PyMuPDF (run without -I if it is a user install). PDF numbers are for #page=, the printed number may differ.
"""
import glob, html, os, re, sys

P, rx = sys.argv[1], re.compile(sys.argv[2], re.I)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car

try:
    import pymupdf
except ImportError:
    pymupdf = None
pdfs = sorted(glob.glob(f'{P}/OwnersManual/*.pdf')) + sorted(glob.glob(f'{P}/TechDoc/*.pdf'))
if '--png' in sys.argv:
    page, out = sys.argv[sys.argv.index('--png') + 1:][:2]
    if not pymupdf or not pdfs:
        sys.exit('needs PyMuPDF and a PDF in OwnersManual/')
    pymupdf.open(pdfs[0])[int(page) - 1].get_pixmap(dpi=110).save(out)
    sys.exit(print(out))
show = lambda t, m: t[max(0, m.start() - 60):m.end() + 90].strip()
total = 0
for f in sorted(glob.glob(f"{P}/{car.load(P)['manual_dir']}/pages/*.html")):
    raw = open(f, encoding='utf-8', errors='replace').read()
    sec = re.search(r'content="([^"]*)" name="sectionName"', raw)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', raw)))
    if m := rx.search(t):
        total += 1
        print(f"{os.path.relpath(f, P)} [{sec[1] if sec else '?'}] ...{show(t, m)}...")
for f in pdfs:
    if not pymupdf:
        print('not searched (no PyMuPDF):', os.path.relpath(f, P))
        continue
    for i, p in enumerate(pymupdf.open(f), 1):
        t = re.sub(r'\s+', ' ', p.get_text())
        if m := rx.search(t):
            total += 1
            print(f'{os.path.relpath(f, P)}#page={i} ...{show(t, m)}...')
print(total, 'pages')
