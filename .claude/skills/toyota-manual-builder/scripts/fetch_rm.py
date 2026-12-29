#!/usr/bin/env python3
"""Download the saved pages of one Toyota repair manual from the Wayback Machine.

Usage: python3 -I fetch_rm.py <project_dir> <cdx_file> <id_prefixes,comma>
  cdx_file: output of http://web.archive.org/cdx/search/cdx?url=<host>/<path>*&fl=timestamp,original,mimetype,statuscode
  Pages whose pubId differs from car.json "manual_name" go to _other/.
Resumable: already-downloaded files are skipped. One request at a time, backs off on errors.
"""
import sys, os, re, json, time, html, subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car

P, CDX, PREFIXES = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
C = car.load(P)
OUT, PUB = f"{P}/{C['manual_dir']}", C['manual_name']
UA = 'Mozilla/5.0 (archive-fetch)'
DELAY = 1.2

os.makedirs(f'{OUT}/pages', exist_ok=True)
os.makedirs(f'{OUT}/img', exist_ok=True)
os.makedirs(f'{OUT}/_other', exist_ok=True)
META = f'{OUT}/_meta.json'
meta = json.load(open(META)) if os.path.exists(META) else {}


def get(url, tries=6):
    for i in range(tries):
        r = subprocess.run(['curl', '-s', '-L', '--max-time', '90', '-A', UA,
                            '-w', '\n%{http_code}', url], capture_output=True)
        body, _, code = r.stdout.rpartition(b'\n')
        code = code.decode() or '000'
        if code == '404':
            time.sleep(DELAY)
            return None
        if code == '200' and not (b'Temporarily Offline' in body[:3000] and b'Internet Archive' in body[:3000]):
            time.sleep(DELAY)
            return body
        wait = 20 * (i + 1)
        print(f'  retry {i+1} ({code}) in {wait}s: {url}', flush=True)
        time.sleep(wait)
    return None


def save_meta():
    tmp = META + '.tmp'
    json.dump(meta, open(tmp, 'w'), ensure_ascii=False, indent=0)
    os.replace(tmp, META)


# latest 200 capture per raw_content id
latest = {}
for line in open(CDX, errors='replace'):
    p = line.split()
    if len(p) < 4 or p[3] != '200' or '/raw_content/' not in p[1]:
        continue
    rid = p[1].split('/raw_content/')[1].split('?')[0]
    if not any(rid.startswith(x) for x in PREFIXES):
        continue
    if rid not in latest or p[0] > latest[rid][0]:
        latest[rid] = (p[0], p[1])
print(f'candidates: {len(latest)}', flush=True)

for n, (rid, (ts, orig)) in enumerate(sorted(latest.items()), 1):
    if rid in meta:
        continue
    data = get(f'https://web.archive.org/web/{ts}id_/{orig}')
    if not data:
        meta[rid] = {'status': 'missing'}
        continue
    t = data.decode('utf-8', 'replace')
    m = lambda k: (re.search(rf'<meta content="([^"]*)" name="{k}"', t) or [None, ''])[1]
    rec = {k: html.unescape(m(k)) for k in
           ('pubId', 'servcatName', 'sectionName', 'ttlName', 'paraName', 'DC.Title')}
    rec['ts'] = ts
    ok = rec['pubId'].startswith(PUB)
    rec['status'] = 'ok' if ok else 'other'
    # strip tracking scripts, rewrite images to local
    t = re.sub(r'<script.*?</script>', '', t, flags=re.S)
    t = re.sub(r'<noscript.*?</noscript>', '', t, flags=re.S)
    imgs = re.findall(r'src="(/img/[^"]+)"', t)
    rec['imgs'] = imgs
    t = re.sub(r'src="/img/[^"]*/([^"/]+)"', r'src="../img/\1"', t)
    t = t.replace('href="/css/assets/publications/css/', 'href="../css/')
    dest = f'{OUT}/pages/{rid}.html' if ok else f'{OUT}/_other/{rid}.html'
    open(dest, 'w', encoding='utf-8').write(t)
    meta[rid] = rec
    print(f'[{n}/{len(latest)}] {rec["status"]} {rid} {rec["pubId"]} | {rec["DC.Title"][:70]}', flush=True)
    if n % 20 == 0:
        save_meta()
save_meta()

# images
need = {}
for rid, r in meta.items():
    if r.get('status') == 'ok':
        for s in r.get('imgs', []):
            need.setdefault(s, r['ts'])
print(f'images: {len(need)}', flush=True)
for i, (src, ts) in enumerate(sorted(need.items()), 1):
    fn = f'{OUT}/img/{src.rsplit("/", 1)[1]}'
    if os.path.exists(fn) or os.path.exists(fn + '.missing'):
        continue
    data = get(f'https://web.archive.org/web/{ts}id_/{C["archive_image_host"]}{src}', tries=3)
    if data and not data.lstrip().startswith(b'<'):
        open(fn, 'wb').write(data)
        print(f'  img {i}/{len(need)} ok {src}', flush=True)
    else:
        open(fn + '.missing', 'w').close()
        print(f'  img {i}/{len(need)} MISSING {src}', flush=True)
print('done', flush=True)
