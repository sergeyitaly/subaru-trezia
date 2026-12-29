#!/usr/bin/env python3
"""Local catalog server with live prom.ua prices.

Run:  python3 -I serve.py      (or double-click "Каталог.command")
Open: http://127.0.0.1:8765/

GET /api/prom?num=04152-31110 -> {"price": 267, "url": "...", "title": "...", "n": 3, "at": "..."}
Lowest price among prom.ua listings whose title contains the exact part number.
Cached for 24 h in EPC/_price_cache.json; 3 parallel slots, >=0.4 s between requests,
automatic 60 s pause if prom.ua refuses or shows a captcha.
Prices are fetched only for the part selected on the page. Background warmer (all parts) only with WARM=1.
"""
import http.server, json, os, re, subprocess, threading, time, html, urllib.parse
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
CACHE_FILE = os.path.join(ROOT, 'EPC', '_price_cache.json')
TTL = 24 * 3600
MIN_GAP = 0.4
SLOTS = threading.Semaphore(3)
cooldown = [0.0]
last_user = [0.0]
warm = {'done': 0, 'total': 0, 'paused': False}
WARM_FILE = os.path.join(ROOT, 'EPC', '_warm.json')
save_lock = threading.Lock()
PORT = 8765
try:  # folders the browser may read; everything else in the project stays private
    SERVE = json.load(open(os.path.join(ROOT, 'car.json'), encoding='utf-8'))['serve_dirs']
except (OSError, KeyError, ValueError):
    SERVE = ['EPC', 'OwnersManual']
NUM = re.compile(r'^[0-9A-Z]{5}-[0-9A-Z]{5}(-[0-9A-Z]{2})?$')

lock = threading.Lock()
last_call = [0.0]
try:
    cache = json.load(open(CACHE_FILE, encoding='utf-8'))
except Exception:
    cache = {}


KEYS_FILE = os.path.join(ROOT, '.api_keys')
AP_CACHE_FILE = os.path.join(ROOT, 'EPC', '_avtopro_api_cache.json')
ap_jwt = {'token': None, 'exp': 0}
ap_lock = threading.Lock()
try:
    ap_cache = json.load(open(AP_CACHE_FILE, encoding='utf-8'))
except Exception:
    ap_cache = {}


def api_key(name):
    """Read a key from the local .api_keys file (NAME=value lines). Never logged or sent to the page."""
    try:
        for line in open(KEYS_FILE, encoding='utf-8'):
            k, _, v = line.strip().partition('=')
            if k.strip() == name and v.strip() and not v.strip().startswith('<'):
                return v.strip()
    except FileNotFoundError:
        pass
    return None


def curl_json(url, payload, token=None):
    """POST JSON via curl; the body goes through stdin so keys never appear in the process list."""
    cmd = ['curl', '-s', '--max-time', '25', '-X', 'POST', url, '-H', 'Content-Type: application/json',
           '--data-binary', '@-', '-w', '\n%{http_code}']
    if token:
        cmd += ['-H', 'Authorization: Bearer ' + token]
    r = subprocess.run(cmd, input=json.dumps(payload).encode(), capture_output=True)
    body, _, code = r.stdout.rpartition(b'\n')
    try:
        data = json.loads(body.decode('utf-8', 'replace') or 'null')
    except ValueError:
        data = None
    return int(code or 0), data


def avtopro_stats(num, brand='Toyota'):
    key = api_key('AVTOPRO_API_KEY')
    if not key:
        return {'error': 'nokey'}
    env = api_key('AVTOPRO_ENV') or 'production'
    with ap_lock:
        if not ap_jwt['token'] or time.time() > ap_jwt['exp']:
            code, data = curl_json('https://avto.pro/api/v1/authentication/token', {'apiKey': key, 'environment': env})
            tok = (data or {}).get('jwtToken') if isinstance(data, dict) else None
            if code != 200 or not tok:
                return {'error': f'auth {code}'}
            ap_jwt.update(token=tok, exp=time.time() + 23 * 3600)
        code, data = curl_json('https://avto.pro/api/v1/price-statistics/indicatives',
                               {'Region': 'UA', 'Currency': 'UAH', 'IsUsed': False,
                                'Parts': [{'Number': num, 'ManufacturerName': brand}]}, ap_jwt['token'])
    if code == 401:
        ap_jwt['token'] = None
    if code != 200 or not isinstance(data, dict):
        return {'error': {402: 'payment', 403: 'forbidden', 429: 'limit'}.get(code, f'http {code}')}
    items = data.get('PartItems') or data.get('partItems') or []
    it = items[0] if items else {}
    st = it.get('PriceStatistics') or it.get('priceStatistics') or {}
    g = lambda k: st.get(k, st.get(k[:1].lower() + k[1:]))
    return {'status': it.get('Status') or it.get('status'), 'min': g('Min'), 'median': g('Median'), 'max': g('Max'),
            'q1': g('Q1'), 'q3': g('Q3'), 'certainty': g('Certainty')}


def norm(s):
    return re.sub(r'[\s\-_.]', '', s.upper())


def page_brand(url):
    """Read the manufacturer from a prom.ua product page (JSON-LD brand or 'Виробник - X')."""
    with SLOTS:
        with lock:
            wait = MIN_GAP - (time.time() - last_call[0])
            if wait > 0:
                time.sleep(wait)
            last_call[0] = time.time()
        r = subprocess.run(['curl', '-s', '-L', '--compressed', '--max-time', '15', url], capture_output=True)
    t = r.stdout.decode('utf-8', 'replace')
    m = re.search(r'"brand"\s*:\s*\{[^}]*?"name"\s*:\s*"([^"]+)"', t) or re.search(r'Виробник\s*-\s*([^,<]+)', t)
    return html.unescape(m.group(1)).strip() if m else ''


def fetch_prom(num):
    if time.time() < cooldown[0]:
        return {'price': None, 'error': 'pause', 'retry': True}
    with SLOTS:
        with lock:
            wait = MIN_GAP - (time.time() - last_call[0])
            if wait > 0:
                time.sleep(wait)
            last_call[0] = time.time()
        url = 'https://prom.ua/ua/search?search_term=' + urllib.parse.quote(num)
        r = subprocess.run(['curl', '-s', '-L', '--compressed', '--max-time', '20', '-w', '\n%{http_code}', url],
                           capture_output=True)
    body, _, code = r.stdout.rpartition(b'\n')
    if code != b'200' or b'data-qaid="product_name"' not in body and b'captcha' in body[:20000].lower():
        cooldown[0] = time.time() + 60
        return {'price': None, 'error': f'HTTP {code.decode() or "000"}', 'retry': True}
    t = body.decode('utf-8', 'replace')
    key = norm(num)
    offers = []
    for m in re.finditer(r'data-qaid="product_name"[^>]*>(.*?)</', t, re.S):
        title = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()
        if key not in norm(title):
            continue
        seg = t[m.end(): m.end() + 6000]
        pm = re.search(r'data-qaid="product_price"[^>]*>(.*?)</div>', seg, re.S)
        if not pm:
            continue
        digits = re.sub(r'[^\d.,]', '', re.sub(r'<[^>]+>', '', pm.group(1)).split('₴')[0]).replace(',', '.')
        try:
            price = float(digits)
        except ValueError:
            continue
        back = t[max(0, m.start() - 4000): m.start()]
        links = re.findall(r'href="(/ua/p\d+[^"]*)"', back) or re.findall(r'href="(/ua/p\d+[^"]*)"', seg)
        link = 'https://prom.ua' + html.unescape(links[-1] if links and links[-1] in back else links[0]) if links else url
        brand, tier = classify(title)
        offers.append({'price': round(price), 'url': link, 'title': title[:140], 'brand': brand, 'tier': tier})
    offers.sort(key=lambda o: o['price'])
    # unbranded titles: read the manufacturer from the product page (cheapest few only)
    for o in [o for o in offers if o['tier'] == 'other'][:4]:
        b = page_brand(o['url'])
        if b:
            br, tier = classify(b)
            if tier == 'other' and re.search(r'TOYOTA|LEXUS|ТОЙОТА', b.upper()):
                br, tier = 'Toyota', 'orig'
            o['brand'], o['tier'] = (br or b), tier
    # main price: cheapest original / OE supplier / quality brand; else mid / unbranded; budget brands never
    top_q = [o for o in offers if o['tier'] in ('orig', 'oe', 'quality')]
    good = top_q or [o for o in offers if o['tier'] in ('mid', 'other')]
    best = good[0] if good else None
    res = {'price': best['price'], 'url': best['url'], 'title': best['title'], 'brand': best['brand'], 'tier': best['tier']} if best else {'price': None}
    cheap = [o for o in offers if o['tier'] == 'budget']
    if cheap:
        res['budget'] = {'price': cheap[0]['price'], 'url': cheap[0]['url'], 'brand': cheap[0]['brand']}
    # keep the cheapest offer per brand, quality tiers first
    seen, top = set(), []
    for o in sorted(offers, key=lambda o: (TIER_ORDER.get(o['tier'], 9), o['price'])):
        k = (o['brand'] or o['title'][:30]).lower()
        if k in seen:
            continue
        seen.add(k)
        top.append(o)
    res.update({'n': len(offers), 'search': url, 'offers': top[:8], 'v': 7})
    return res


TIER_ORDER = {'orig': 0, 'oe': 1, 'quality': 2, 'mid': 3, 'other': 4, 'budget': 5}
BRANDS = [
    ('oe', ['AISIN', 'DENSO', 'ADVICS', 'EXEDY', 'NGK', 'NTK', 'KYB', 'KAYABA', 'KOYO', 'JTEKT', 'NTN', 'NOK', 'SUMITOMO', 'TOKICO', 'AKEBONO', 'NSK', 'TOYODA', 'SEIKEN', 'MITSUBA', 'TOKAI RIKA', 'YAZAKI', 'GMB']),
    ('quality', ['BOSCH', 'MANN', 'MAHLE', 'KNECHT', 'HENGST', 'FEBI', 'LEMFORDER', 'LEMFÖRDER', 'SACHS', 'MONROE', 'BILSTEIN', 'BREMBO', 'TRW', 'ATE', 'TEXTAR', 'FERODO', 'JURID', 'VALEO', 'LUK', 'GATES', 'CONTITECH', 'CONTINENTAL', 'DAYCO', 'SKF', 'FAG', 'INA', 'CORTECO', 'ELRING', 'VICTOR REINZ', 'REINZ', 'AJUSA', 'HELLA', 'PHILIPS', 'OSRAM', 'DELPHI', 'MAGNETI MARELLI', 'ZIMMERMANN', 'PAGID', 'PIERBURG']),
    ('mid', ['TRISCAN', 'FEBEST', 'SAKURA', 'MOTRIO', 'KOLBENSCHMIDT', 'NPS', 'PARTS-MALL', 'PARTS MALL', 'NOYO', 'MEYLE', 'SWAG', 'BLUE PRINT', 'NIPPARTS', 'JAPANPARTS', 'ASHIKA', 'HERTH+BUSS', 'HERTH', 'FILTRON', 'WIX', 'PURFLUX', 'UFI', 'CHAMPION', 'BERU', 'MINTEX', 'HITACHI', 'VEMO', 'VAICO', 'CTR', '555', 'NISSHINBO', 'KAVO', 'SIDEM', 'HEPU', 'GRAF', 'METELLI', 'DOLZ', 'SNR', 'OPTIMAL', 'MAPCO', 'TOPRAN', 'MOOG']),
    ('budget', ['ABAKUS', 'NTY', 'RIDEX', 'STELLOX', 'JC PREMIUM', 'MASTER-SPORT', 'MASTER SPORT', 'ROTWEISS', 'FIL FILTER', 'AUTOFREN', 'ZENTPARTS', 'BELGUM', 'SATO TECH', 'DAINTON', 'Q-FIX', 'QFIX', 'BUGATTI', 'STARLINE', 'POLCAR', 'KAMOKA', 'FRENKIT', 'SHAFER', 'ASAM', 'MASUMA', 'PATRON', 'NEXUS', 'ABS', 'DENCKERMANN', 'MAXGEAR', 'JPN', 'BREMSI', 'LYNXAUTO', 'TOKO', 'DOMINANT', 'ALCO', 'SCT', 'CHAMPION LUBE']),
]


def classify(title):
    u = ' ' + re.sub(r'[^0-9A-ZА-ЯІЇЄҐ+\- ]', ' ', title.upper()) + ' '
    for tier, names in BRANDS:
        for n in names:
            if f' {n} ' in u or f' {n}-' in u or (len(n) > 4 and n in u):
                return n.title() if n.isalpha() else n, tier
    if re.search(r'ОРИГІНАЛ|ОРИГИНАЛ|ORIGINAL|GENUINE|\bOE\b|\bOEM\b', u):
        return 'Toyota', 'orig'
    return '', 'other'


def save_cache():
    with save_lock:
        tmp = CACHE_FILE + '.tmp'
        json.dump(cache, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False)
        os.replace(tmp, CACHE_FILE)


def warmer():
    """Background: keep prices for all main parts of the car fresh (one at a time, user requests first)."""
    time.sleep(5)
    while True:
        try:
            nums = json.load(open(WARM_FILE))
        except Exception:
            nums = []
        warm['total'] = len(nums)
        fresh = lambda n: n in cache and time.time() - cache[n].get('ts', 0) <= TTL
        for n in nums:
            warm['done'] = sum(1 for x in nums if fresh(x))
            if fresh(n):
                continue
            while time.time() - last_user[0] < 3 or time.time() < cooldown[0]:
                warm['paused'] = time.time() < cooldown[0]
                time.sleep(1)
            warm['paused'] = False
            c = fetch_prom(n)
            if c.get('retry'):
                time.sleep(60)
                continue
            c['ts'] = time.time()
            c['at'] = datetime.now().strftime('%d.%m %H:%M')
            cache[n] = c
            save_cache()
            time.sleep(1.0)
        warm['done'] = sum(1 for x in nums if fresh(x))
        time.sleep(3600)


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass

    def end_headers(self):
        if not self.path.startswith('/api/'):
            self.send_header('Cache-Control', 'no-store')  # always show the latest rebuilt pages
        super().end_headers()

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == '/':
            self.send_response(302); self.send_header('Location', '/index.html'); self.end_headers(); return
        if u.path == '/api/avtopro':
            num = (urllib.parse.parse_qs(u.query).get('num') or [''])[0].strip().upper()
            if not NUM.match(num):
                return self._json({'error': 'bad number'}, 400)
            c = ap_cache.get(num)
            if not c or time.time() - c.get('ts', 0) > TTL:
                c = avtopro_stats(num)
                if not c.get('error'):
                    c['ts'] = time.time(); c['at'] = datetime.now().strftime('%d.%m %H:%M')
                    ap_cache[num] = c
                    with save_lock:
                        json.dump(ap_cache, open(AP_CACHE_FILE, 'w', encoding='utf-8'), ensure_ascii=False)
            return self._json(c)
        if u.path == '/api/warm_status':
            return self._json(warm)
        if u.path == '/api/prom_cached':
            nums = (urllib.parse.parse_qs(u.query).get('nums') or [''])[0].upper().split(',')
            now = time.time()
            return self._json({n: cache[n] for n in nums if n in cache and now - cache[n].get('ts', 0) <= TTL})
        if u.path != '/api/prom':
            path = urllib.parse.unquote(u.path)
            parts = [x for x in path.split('/') if x]
            allowed = path in ('/index.html', '/i18n/en.js') or (parts and parts[0] in SERVE)
            if not allowed or any(x.startswith('.') or x.startswith('_') and x.endswith('.json') for x in parts):
                self.send_error(404)  # only catalogue pages are served; keys, code and data files stay private
                return
            return super().do_GET()
        num = (urllib.parse.parse_qs(u.query).get('num') or [''])[0].strip().upper()
        if not NUM.match(num):
            return self._json({'error': 'bad number'}, 400)
        last_user[0] = time.time()
        fresh = (urllib.parse.parse_qs(u.query).get('fresh') or [''])[0] == '1'
        c = cache.get(num)
        if fresh or not c or c.get('v') != 7 or time.time() - c.get('ts', 0) > TTL:
            c = fetch_prom(num)
            if c.get('retry'):
                return self._json(c)
            c['ts'] = time.time()
            c['at'] = datetime.now().strftime('%d.%m %H:%M')
            cache[num] = c
            save_cache()
        self._json(c)

    def _json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')  # pages opened as local files can ask for prices
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)


if __name__ == '__main__':
    if os.environ.get('WARM') == '1':  # optional background refresh of all parts
        threading.Thread(target=warmer, daemon=True).start()
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), H)
    print(f'Каталог: http://127.0.0.1:{PORT}/  (Ctrl+C — зупинити)')
    srv.serve_forever()
