#!/usr/bin/env python3
"""Check Diagnostics/*.md: every local link and anchor exists, and the numbers in each table row
that names a source page really occur on that page (repair manual HTML or owner's manual PDF page).
Usage: python3 [-I] check_diag.py <project_dir>
PDF pages need PyMuPDF; without it (or with -I when it is a user install) they are reported as not checked.
A reported number is not always wrong (converted units, own practice notes): open the page and decide.
Exit code 1 on broken links or unexplained numbers.
"""
import glob, html, os, re, sys
from urllib.parse import unquote

P = os.path.abspath(sys.argv[1])
try:
    import pymupdf as fitz
except ImportError:
    fitz = None
cache, pdfs = {}, {}


def page_text(path, page):
    k = (path, page)
    if k not in cache:
        if path.endswith('.pdf'):
            if not fitz:
                return None
            d = pdfs.setdefault(path, fitz.open(path))
            cache[k] = d[int(page) - 1].get_text() if page else ''
        else:
            cache[k] = html.unescape(re.sub(r'<[^>]+>', ' ', open(path, encoding='utf-8', errors='replace').read()))
    return cache[k]


def slug(h):
    return re.sub(r'\s', '-', re.sub(r'[^\w\s-]', '', h.strip().lower()))


nums = lambda s: re.findall(r'(?<![\w.-])\d+(?:[.,]\d+)?(?![\w-])', s)
broken = odd = links = checked = skipped = 0
for f in sorted(glob.glob(f'{P}/Diagnostics/*.md')):
    name = os.path.basename(f)
    for ln, line in enumerate(open(f, encoding='utf-8'), 1):
        src = []
        for _, url in re.findall(r'\[([^\]]*)\]\(([^)]+)\)', line):
            if url.startswith('http'):
                continue
            links += 1
            path, _, frag = unquote(url).partition('#')
            full = os.path.normpath(os.path.join(os.path.dirname(f), path)) if path else f
            if not os.path.exists(full):
                broken += 1
                print(f'BROKEN {name}:{ln} {url}')
                continue
            if full.endswith('.md'):
                if frag and frag not in {slug(h) for h in re.findall(r'^#+ (.+)$', open(full, encoding='utf-8').read(), re.M)}:
                    broken += 1
                    print(f'ANCHOR {name}:{ln} {url}')
            elif full.endswith(('.html', '.pdf')):
                src.append((full, frag[5:] if frag.startswith('page=') else ''))
        if not src or not line.startswith('|'):
            continue
        texts = [page_text(*s) for s in src]
        if None in texts:
            skipped += 1
            continue
        have = {x.replace(',', '.').lstrip('0') or '0' for x in nums(' '.join(texts).replace('\u2212', '-'))}
        # compare plain values only: links, page references and codes such as F68-5 or P0545 are dropped
        body = re.sub(r'\[[^\]]*\]\([^)]*\)|с\. ?\d+[\d,–\- ]*|\b[A-ZА-Я]+\d[\w-]*', ' ', line).replace('–', ' ').replace('−', ' ')
        body = re.sub(r'(?<=\d)[-.](?=\D|$)', ' ', body)
        miss = [n for n in dict.fromkeys(nums(body)) if (n.replace(',', '.').lstrip('0') or '0') not in have]
        checked += 1
        if miss:
            odd += 1
            print(f'NUMBER {name}:{ln} not on the source page: {", ".join(miss)}')
print(f'links {links}, broken {broken}; table rows checked {checked}, with unexplained numbers {odd}, not checked (no PyMuPDF) {skipped}')
sys.exit(bool(broken or odd))
