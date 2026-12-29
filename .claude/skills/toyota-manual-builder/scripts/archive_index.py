#!/usr/bin/env python3
"""List what public web archives hold under one address, before downloading anything.
Usage: python3 -I archive_index.py <host/path/> <out_file> [--grep RM16U6] [--commoncrawl N]
Wayback Machine: writes "timestamp url mimetype status" lines, the input of fetch_rm.py.
--commoncrawl N: also ask the N newest Common Crawl indexes; hits go to <out_file>.cc.jsonl.
Resumable (finished pages are in <out_file>.state). One request at a time; stops when the archive refuses.
"""
import argparse, collections, json, os, re, subprocess, sys, time
from urllib.parse import quote, urlsplit

a = argparse.ArgumentParser()
a.add_argument('prefix')
a.add_argument('out')
a.add_argument('--grep', default='')
a.add_argument('--commoncrawl', type=int, default=0, metavar='N')
a.add_argument('--delay', type=float, default=3)
a = a.parse_args()


def get(url, tries=5):
    """Archive answers may be an "offline" HTML page with code 200: wait and ask again."""
    for i in range(tries):
        r = subprocess.run(['curl', '-s', '--max-time', '150', '-w', '\n%{http_code}', url], capture_output=True)
        body, _, code = r.stdout.decode('utf-8', 'replace').rpartition('\n')
        if code in ('403', '429'):
            sys.exit(f'{code}: the archive refuses. Stop, continue later; the state is saved.')
        if code == '404':
            return ''
        if code == '200' and '<html' not in body[:500].lower():
            time.sleep(a.delay)
            return body
        print(f'  {code or "no answer"}: waiting {15 * (i + 1)} s', flush=True)
        time.sleep(15 * (i + 1))
    sys.exit('no answer from the archive, run again later')


state_file = a.out + '.state'
done = set(open(state_file).read().split()) if os.path.exists(state_file) else set()


def step(key, url, dst):
    if key in done:
        return
    body = get(url).strip()
    with open(dst, 'a', encoding='utf-8') as f:
        f.write(body + '\n' if body else '')
    with open(state_file, 'a') as f:
        f.write(key + '\n')
    print(key, body.count('\n') + bool(body), 'lines', flush=True)


cdx = f'https://web.archive.org/cdx/search/cdx?url={quote(a.prefix)}&matchType=prefix&filter=statuscode:200'
n = int(get(cdx + '&showNumPages=true').strip() or 0)
print('index pages:', n)
for p in range(n):
    step(f'wb{p}', f'{cdx}&fl=timestamp,original,mimetype,statuscode&page={p}', a.out)
if a.commoncrawl:
    for c in json.loads(get('https://index.commoncrawl.org/collinfo.json'))[:a.commoncrawl]:
        step(c['id'], f"{c['cdx-api']}?url={quote(a.prefix)}*&output=json", a.out + '.cc.jsonl')

urls = {l.split()[1] for l in open(a.out, encoding='utf-8') if len(l.split()) > 3} if os.path.exists(a.out) else set()
cut = lambda u: '/'.join(urlsplit(u).path.split('/')[1:3])
print(f'Wayback: {len(urls)} different addresses')
for k, v in collections.Counter(map(cut, urls)).most_common(12):
    print(f'  {v:6} /{k}')
if a.grep:
    print(f'  with "{a.grep}" in the address:', sum(a.grep.lower() in u.lower() for u in urls))
if a.commoncrawl and os.path.exists(a.out + '.cc.jsonl'):
    cc = set()
    for l in open(a.out + '.cc.jsonl', encoding='utf-8'):
        try:
            cc.add(json.loads(l, strict=False)['url'])
        except (ValueError, KeyError):
            pass
    bare = lambda u: re.sub(r'^https?://|:80(?=/)', '', u)
    print(f'Common Crawl: {len(cc)} addresses, not in Wayback: {len({*map(bare, cc)} - {*map(bare, urls)})}')
