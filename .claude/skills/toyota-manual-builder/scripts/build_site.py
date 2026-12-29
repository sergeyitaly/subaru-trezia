#!/usr/bin/env python3
"""Build EPC site: index (systems only) + one page per section with live prom.ua prices.
Usage: python3 -I build_site.py <project_dir>
Reads car.json and EPC/_*.json; writes EPC/index.html, list.html, torque.html, s/*.html, parts.csv
"""
import sys, os, re, json, html
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import car

P = sys.argv[1]
C = car.load(P)
MDIR = C['manual_dir']
D, RM = f'{P}/EPC', f'{P}/{MDIR}'
NUM, fit, group, parse, short = car.NUM, car.fit, car.group, car.parse, car.short
e = html.escape


b = json.load(open(f'{D}/_bundle.json'))
secs = sorted(b['sections'].items())
load = lambda f, d: json.load(open(f'{D}/{f}', encoding='utf-8')) if os.path.exists(f'{D}/{f}') else d
TQ, TQP, PR = load('_torque.json', {}), load('_torque_parts.json', {}), load('_prices.json', {'dok': {}, 'prom': {}})
RES = load('_resolved.json', {})

# manual links (diesel / common pages only)
MAP = C['manual_map']
meta = json.load(open(f'{RM}/_meta.json'))
pages_by_ttl = defaultdict(list)
for rid, r in meta.items():
    if r.get('status') == 'ok' and os.path.exists(f'{RM}/pages/{rid}.html') \
            and not car.foreign(r.get('sectionName')):
        pages_by_ttl[r.get('ttlName', '')].append((r.get('paraName') or r.get('DC.Title') or rid, rid))

CSS = '''
:root{--bg:#fff;--fg:#222;--mut:#666;--line:#e5e5e5;--acc:#c00;--yes:#e3f6e8;--yesf:#145a2a;--may:#fff4d6;--mayf:#7a5b00;--card:#fafafa;--link:#0645ad;--na:#fde8e8;--naf:#a11}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#161616;--fg:#e8e8e8;--mut:#9a9a9a;--line:#333;--card:#1f1f1f;--yes:#17351f;--yesf:#9be0ad;--may:#3a3214;--mayf:#f0d58a;--link:#8ab4f8;--na:#3a1717;--naf:#ff9b9b}}
:root[data-theme="dark"]{--bg:#161616;--fg:#e8e8e8;--mut:#9a9a9a;--line:#333;--card:#1f1f1f;--yes:#17351f;--yesf:#9be0ad;--may:#3a3214;--mayf:#f0d58a;--link:#8ab4f8;--na:#3a1717;--naf:#ff9b9b}
*{box-sizing:border-box}body{font-family:-apple-system,Segoe UI,Arial,sans-serif;max-width:1200px;margin:0 auto;padding:16px;color:var(--fg);background:var(--bg)}
a{color:var(--link)}h1{font-size:22px}h2{font-size:18px;border-bottom:2px solid var(--acc);padding-bottom:4px;margin-top:28px}
.note{color:var(--mut);font-size:14px}.warn{background:var(--may);color:var(--mayf);border-radius:6px;padding:8px 12px;font-size:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px}
.card{display:block;border:1px solid var(--line);border-radius:8px;padding:10px 12px;text-decoration:none;color:var(--fg);background:var(--card)}
.card:hover{border-color:var(--acc)}.card b{font-family:ui-monospace,Menlo,monospace;color:var(--acc)}.card small{color:var(--mut)}
.fig{display:flex;flex-wrap:wrap;gap:16px;margin:12px 0 24px;padding:12px;border:1px solid var(--line);border-radius:6px}
.fig.no{opacity:.45}.fig img{max-width:480px;width:100%;background:#fff;border:1px solid var(--line)}
.tw{flex:1;min-width:320px;overflow-x:auto}table{border-collapse:collapse;font-size:13px;width:100%}
td,th{border-bottom:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}th{background:var(--card)}
.num{font-family:ui-monospace,Menlo,monospace;white-space:nowrap}.price{white-space:nowrap}
.price.ok{background:var(--yes);color:var(--yesf);font-weight:600}.price.ok a{color:inherit}
.chg{color:var(--yesf)}.mut{color:var(--mut)}
.price.na{background:var(--na);color:var(--naf)}.price.na a{color:inherit}
.tag{display:inline-block;font-size:12px;padding:2px 8px;border-radius:10px;margin-left:8px}
.t-yes{background:var(--yes);color:var(--yesf)}.t-no{background:var(--line);color:var(--mut)}.t-maybe{background:var(--may);color:var(--mayf)}
.box{border:1px solid var(--line);border-radius:6px;padding:6px 10px;margin:8px 0;background:var(--card)}
.box summary{cursor:pointer;font-weight:600}.crumb{font-size:14px}
body{max-width:1500px}.fig{display:block;border:1px solid var(--line);border-radius:8px;padding:12px;margin:14px 0}
.fig h3{font-size:15px;margin:0 0 10px}.fg{display:grid;grid-template-columns:minmax(300px,1.1fr) minmax(320px,1fr);gap:16px;align-items:start}
.dia{position:sticky;top:8px}.dw{position:relative;width:100%}.dw img{display:block;width:100%;max-width:none;background:#fff;border:1px solid var(--line)}
.hs{position:absolute;padding:0;border:1.5px solid transparent;background:transparent;border-radius:3px;cursor:pointer}
.hs:hover{border-color:#1a73e8;background:rgba(26,115,232,.15)}.hs.sel{border-color:#c00;background:rgba(204,0,0,.22)}
table.parts tr[data-ref]{cursor:pointer}table.parts tr[data-ref]:hover{background:var(--card)}table.parts tr.sel{background:var(--may)!important}
table.parts td:nth-child(2){min-width:140px}
.panel{border:1px solid var(--line);border-radius:6px;padding:8px 10px;margin-bottom:10px;background:var(--card);min-height:44px}
.pi+.pi{border-top:1px dashed var(--line);margin-top:8px;padding-top:8px}.ph{font-size:14px}.tqv{font-size:13px;margin-top:3px}
.prices{display:grid;grid-template-columns:1fr;gap:6px;margin-top:6px;max-width:360px}.also{font-size:13px;margin-top:6px;color:var(--mut)}
.pc{border:1px solid var(--line);border-radius:6px;padding:6px 8px;font-size:15px;font-weight:600;display:flex;flex-direction:column}
.pc span{font-size:11px;font-weight:400;color:var(--mut)}.pc small{font-size:11px;font-weight:400}.pc.ok{background:var(--yes);color:var(--yesf)}.pc.ok a{color:inherit}
.pc.na{background:var(--na);color:var(--naf)}.pc.na a{color:inherit}.pc.wait{opacity:.7}.offers{margin-top:6px;font-size:13px}.ofh{color:var(--mut);margin-bottom:2px}.of{padding:2px 0;line-height:1.35}
.tb{display:inline-block;font-size:11px;padding:1px 6px;border-radius:8px;background:var(--line);color:var(--fg)}
.t-orig{background:#d9f2df;color:#145a2a}.t-oe{background:#dbe8ff;color:#1a3f8a}.t-quality{background:#d8f3f1;color:#0d5c57}.t-mid{background:var(--line)}.t-other{background:var(--line);color:var(--mut)}.t-budget{background:#ffe6cc;color:#8a4b00}
.add{margin-top:6px;font-size:13px;border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:6px;padding:4px 10px;cursor:pointer}.add:hover{border-color:var(--acc)}
.rf{font-size:11px;border:0;background:none;color:inherit;cursor:pointer;padding:0 0 0 4px;opacity:.8}.pc.pend{opacity:.6;font-weight:400;font-size:13px}
@media(max-width:900px){.fg{grid-template-columns:1fr}.dia{position:static}}
@media(max-width:600px){.fig img{max-width:100%}body{padding:10px}.fig{padding:8px}.fg{grid-template-columns:minmax(0,1fr)}.tw{min-width:0}.ph,.of{overflow-wrap:anywhere}}
'''

def page(title, body, depth):
    for k, v in (('@LIST_KEY@', C['list_key']), ('@CAR_LINE@', C['car_line']), ('@CAR_LABEL@', C['car_label'])):
        body = body.replace(k, v)
    return (f'<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)}</title><style>{CSS}</style></head><body>{body}</body></html>')

# ---------- index: systems only ----------
grp = defaultdict(list)
secs = [(c, s) for c, s in secs if any(fit(f['label']) != 'no' for f in s['figs'])]
for c, s in secs:
    grp[group(c)].append((c, s))
body = [f'<h1>{C["title"]} — каталог деталей</h1>',
        '<p class="crumb"><a href="../index.html" target="_top">← на головну</a> · <a href="torque.html">🔩 Моменти затяжки</a></p>',
        '<p class="note" id="warm"></p><script>(async()=>{if(!location.protocol.startsWith("http"))return;const el=document.getElementById("warm");'
        'const tick=async()=>{try{const j=await (await fetch("/api/warm_status")).json();el.textContent=j.done>=j.total?"💰 Кеш цін prom.ua готовий: "+j.total+" деталей (оновлюється раз на добу)":"⏳ Фоново збираю ціни prom.ua: "+j.done+" / "+j.total+(j.paused?" (пауза)":"");if(j.done<j.total)setTimeout(tick,5000);}catch(e){}};tick();})();</script>']
order = []
for c, s in secs:
    g = group(c)
    if g not in order:
        order.append(g)
for g in order:
    body.append(f'<h2>{e(g)}</h2><div class="grid">')
    for c, s in grp[g]:
        nfig = sum(1 for f in s['figs'] if fit(f['label']) != 'no')
        tq = ' · 🔩' if TQ.get(c) else ''
        body.append(f'<a class="card" href="s/{c}.html"><b>{c}</b> {e(short(s).title())}<br><small>{nfig} схем(и){tq}</small></a>')
    body.append('</div>')
open(f'{D}/index.html', 'w', encoding='utf-8').write(page(C['title'] + ' parts', '\n'.join(body), 0))

# ---------- torque page ----------
allt = sorted(((c, t) for c, l in TQ.items() for t in l), key=lambda x: (x[0], x[1]['op']))
tb = [f'<h1>🔩 Моменти затяжки ({C["engine"]})</h1><p class="crumb"><a href="index.html">← до систем</a></p>',
      f'<p class="note">Джерело — збережені сторінки мануалу {C["manual_name"]} для {C["engine"]}. Для інших вузлів моментів в архіві немає.</p>',
      '<div class="tw"><table><tr><th>Вузол</th><th>Операція</th><th>Що затягується</th><th>N·m</th><th>kgf·cm</th><th></th></tr>']
for c, t in allt:
    what = e(t['step']) + (f' — <b>{e(t["sub"])}</b>' if t['sub'] else '')
    tb.append(f'<tr><td class="num"><a href="s/{c}.html">{c}</a></td><td>{e(t["op"])}</td><td>{what}</td>'
              f'<td class="num"><b>{e(t["nm"])}</b></td><td class="num">{e(t["kgf"])}</td>'
              f'<td><a href="../{MDIR}/pages/{e(t["rid"])}.html">мануал</a></td></tr>')
tb.append('</table></div>')
open(f'{D}/torque.html', 'w', encoding='utf-8').write(page('Torque specs', '\n'.join(tb), 0))

# ---------- section pages ----------
HS = load('_hotspots.json', {})

JS = r'''
<script>
(function(){
 const API = location.protocol.startsWith('http') ? '' : 'http://127.0.0.1:8765';
 let live = true;
 const cache = {};
 const fmt = p => Number(p).toLocaleString('uk-UA') + ' ₴';
 const promGet = (n, fresh) => (!fresh && cache[n]) || (cache[n] = fetch(API + '/api/prom?num=' + encodeURIComponent(n) + (fresh ? '&fresh=1' : '')).then(r => r.json()).catch(() => ({retry: true, down: true})));
 function cell(kind, html){ return '<div class="pc ' + kind + '">' + html + '</div>'; }
 async function show(fig, ref, fresh){
   const rows = [...fig.querySelectorAll('tr[data-ref="' + CSS.escape(ref) + '"]')];
   fig.querySelectorAll('tr.sel').forEach(r => r.classList.remove('sel'));
   fig.querySelectorAll('.hs.sel').forEach(h => h.classList.remove('sel'));
   rows.forEach(r => r.classList.add('sel'));
   fig.querySelectorAll('.hs[data-ref="' + CSS.escape(ref) + '"]').forEach(h => h.classList.add('sel'));
   const panel = fig.querySelector('.panel');
   if(!rows.length){ panel.innerHTML = '<p class="note">Позиція ' + ref + ' — не для вашої комплектації або без номера.</p>'; return; }
   if(rows[0]) rows[0].scrollIntoView({block: 'nearest', behavior: 'smooth'});
   panel.innerHTML = rows.map(r => {
     const d = r.dataset; const num = d.num;
     let h = '<div class="pi"><div class="ph"><b class="num">' + (num || '—') + '</b> ' + d.name + (d.qty && d.qty !== '1' ? ' · ' + d.qty + ' шт.' : '') + '</div>';
     if(d.note) h += '<div class="chg">' + d.note + '</div>';
     if(d.tq) h += '<div class="tqv">🔩 ' + d.tq + '</div>';
     if(num) h += '<button class="add" data-add="' + num + '" data-name="' + d.name.replace(/"/g, '&quot;') + '" data-qty="' + (d.qty || '1') + '">➕ до списку замовлення</button>';
     if(num){
       h += '<div class="prices">';
       h += '<div class="pc wait" data-prom="' + num + '"><span>prom.ua · ціна наживо</span>⏳</div>';
       h += '<div class="pc wait" data-ap="' + num + '" style="display:none"><span>avtopro.ua · статистика цін (API)</span>⏳</div>';
       h += '</div><div class="offers"></div><div class="also">Шукати також: '
         + '<a target="_blank" rel="noopener" href="' + (d.doku || ('https://dok.ua/result2/query?q=' + num.replace(/-/g, ''))) + '">dok.ua</a> · '
         + '<a target="_blank" rel="noopener" href="' + (d.apu || ('https://www.google.com/search?q=site%3Aavtopro.ua+' + num)) + '">avtopro.ua</a>';
       h += '</div>';
     }
     return h + '</div>';
   }).join('');
   if(!live) return;
   for(const pc of panel.querySelectorAll('[data-ap]')){
     fetch(API + '/api/avtopro?num=' + encodeURIComponent(pc.dataset.ap)).then(r => r.json()).then(j => {
       if(j.error === 'nokey') return;  // API key not configured: keep the card hidden
       pc.style.display = '';
       if(j.error){ pc.className = 'pc na'; pc.innerHTML = '<span>avtopro.ua · API</span>' + ({payment:'потрібна оплата тарифу', forbidden:'немає доступу (тариф/ключ)', limit:'ліміт запитів'}[j.error] || 'помилка ' + j.error); return; }
       if(j.min){ pc.className = 'pc ok'; pc.innerHTML = '<span>avtopro.ua · ' + (j.at || '') + '</span>від ' + fmt(Math.round(j.min)) + '<small>медіана ' + fmt(Math.round(j.median || j.min)) + ' · до ' + fmt(Math.round(j.max || j.min)) + '</small>'; }
       else { pc.className = 'pc na'; pc.innerHTML = '<span>avtopro.ua · API</span>немає даних<small>' + (j.status || '') + '</small>'; }
     }).catch(() => {});
   }
   for(const pc of panel.querySelectorAll('[data-prom]')){
     const n = pc.dataset.prom; const j = await promGet(n, fresh);
     const upd = '<button class="rf" data-rf="' + ref + '" title="оновити ціну зараз">↻ ' + (j.at || '') + '</button>';
     const box = pc.parentElement.parentElement.querySelector('.offers');
     if(box){ const TL = {orig:'оригінал', oe:'OE-постачальник Toyota', quality:'якісний аналог', mid:'середній клас', other:'бренд не вказано', budget:'бюджет'};
       const of = (j.offers || []);
       box.innerHTML = of.length ? '<div class="ofh">Пропозиції prom.ua за цим номером (' + of.length + '):</div>' + of.map(o => '<div class="of"><span class="tb t-' + o.tier + '">' + TL[o.tier] + '</span> <b>' + (o.brand || '') + '</b> <a target="_blank" rel="noopener" href="' + o.url + '">' + fmt(o.price) + '</a> <small class="mut">' + o.title.replace(/</g, '&lt;').slice(0, 90) + '</small></div>').join('') : ''; }
     const TLs = {orig:'оригінал', oe:'OE-постачальник', quality:'якісний аналог', mid:'середній клас', other:'бренд не вказано'};
     if(j.price){ pc.className = 'pc ok'; pc.innerHTML = '<span>prom.ua ' + upd + '</span><a target="_blank" rel="noopener" title="' + (j.title || '').replace(/"/g, '&quot;') + '" href="' + j.url + '">' + fmt(j.price) + '</a><small>' + (j.brand ? j.brand + ' · ' : '') + (TLs[j.tier] || '') + ' · без бюджетних брендів</small>'; }
     else if(j.budget){ pc.className = 'pc na'; pc.innerHTML = '<span>prom.ua ' + upd + '</span>немає якісних<small>лише бюджет: ' + j.budget.brand + ' ' + fmt(j.budget.price) + '</small>'; }
     else if(j.down){ pc.className = 'pc na'; pc.innerHTML = '<span>prom.ua</span>сервер не запущено — відкрийте Каталог.command'; delete cache[n]; }
     else if(j.retry){ pc.className = 'pc pend'; pc.innerHTML = '<span>prom.ua</span><a target="_blank" rel="noopener" href="https://prom.ua/ua/search?search_term=' + n + '">спробуйте пізніше</a>'; delete cache[n]; }
     else { pc.className = 'pc na'; pc.innerHTML = '<span>prom.ua ' + upd + '</span><a target="_blank" rel="noopener" href="' + (j.search || '') + '">немає</a>'; }
   }
 }
 function addItem(it){ let L = []; try{ L = JSON.parse(localStorage.getItem('@LIST_KEY@') || '[]'); }catch(e){}
   const x = L.find(y => y.num === it.num); if(x) x.qty += it.qty; else L.push(it);
   try{ localStorage.setItem('@LIST_KEY@', JSON.stringify(L)); }catch(e){} }
 const m = location.hash.match(/ref=([^&]+)/);
 if(m){ const ref = decodeURIComponent(m[1]); const fig = [...document.querySelectorAll('.fig')].find(f => f.querySelector('tr[data-ref="' + CSS.escape(ref) + '"]'));
   if(fig){ setTimeout(() => { fig.scrollIntoView(); show(fig, ref); }, 200); } }
 document.querySelectorAll('.fig').forEach(fig => {
   fig.addEventListener('click', ev => {
     const ad = ev.target.closest('.add'); if(ad){ ev.preventDefault(); addItem({num: ad.dataset.add, name: ad.dataset.name, qty: +ad.dataset.qty || 1, sec: document.title}); ad.textContent = '✔ додано — див. список'; return; }
     const rf = ev.target.closest('.rf'); if(rf){ ev.preventDefault(); show(fig, rf.dataset.rf, true); return; }
     const t = ev.target.closest('.hs, tr[data-ref]');
     if(!t || ev.target.closest('a')) return;
     show(fig, t.dataset.ref);
   });
 });
})();
</script>'''

os.makedirs(f'{D}/s', exist_ok=True)
WARM = []
ALL = []
dokdate = PR.get('date', '')
SMALL = re.compile(r'^(BOLT|NUT|SCREW|WASHER|CLIP|CLAMP|PIN|STUD|RING|PLUG|GROMMET|RIVET|BAND|HOLE|RETAINER|SPRING NUT|CUSHION|KEY)\b')
for c, s in secs:
    o = [f'<p class="crumb"><a href="../index.html">← до систем</a> · {e(group(c))}</p>',
         f'<h1>{c} — {e(short(s))}</h1>',
         '<p class="note">👆 Натисніть номер на схемі або рядок у таблиці — над таблицею з\'явиться ціна prom.ua (наживо) і посилання на dok.ua та avtopro.ua. '
         f'Номери перевірено для {C["fit_line"]}.</p>']
    items = [(ttl, name, rid) for ttl in MAP.get(c, []) for name, rid in sorted(pages_by_ttl.get(ttl, []))]
    if items:
        o.append(f'<details class="box"><summary>📘 Ремонтний мануал ({len(items)})</summary><ul>' +
                 ''.join(f'<li><a href="../../{MDIR}/pages/{e(rid)}.html">{e(t)} — {e(n)}</a></li>' for t, n, rid in items) +
                 '</ul></details>')
    if TQ.get(c):
        o.append(f'<details class="box"><summary>🔩 Моменти затяжки ({len(TQ[c])})</summary><div class="tw"><table>'
                 '<tr><th>Операція</th><th>Що затягується</th><th>N·m</th></tr>' +
                 ''.join(f'<tr><td>{e(t["op"])}</td><td>{e(t["step"])}{" — <b>"+e(t["sub"])+"</b>" if t["sub"] else ""}</td>'
                         f'<td class="num"><b>{e(t["nm"])}</b></td></tr>' for t in TQ[c]) + '</table></div></details>')
    for f in s['figs']:
        fz = fit(f['label'])
        if fz == 'no':
            continue
        lab = re.sub(r'^(FIG\. \d+ · [0-9A-Z]+?)([A-Z][a-z]|[0-9]?[A-Z]{2,}|W/O|MANUAL|AUTO)', r'\1 — \2', f['label'])
        tag = '' if fz == 'yes' else '<span class="tag t-maybe">кілька варіантів — уточніть за VIN</span>'
        o.append(f'<section class="fig"><h3>{e(lab)} {tag}</h3><div class="fg"><div class="dia">')
        imgid = (f.get('file') or '').rsplit('_', 1)[-1].replace('.webp', '')
        if f.get('file'):
            o.append(f'<div class="dw"><img src="../img/{e(f["file"])}" alt="">')
            for ref, l, t, w, h in HS.get(imgid, []):
                o.append(f'<button class="hs" data-ref="{e(ref)}" style="left:{l}%;top:{t}%;width:{w}%;height:{h}%" title="{e(ref)}"></button>')
            o.append('</div>')
        o.append('</div><div class="side"><div class="panel"><p class="note">Оберіть деталь на схемі або в таблиці.</p></div>'
                 '<div class="tw"><table class="parts"><tr><th>Ref</th><th>Деталь</th><th>К-сть</th><th>Номер</th></tr>')
        for ref, name, qty, num, alt in parse(f['panel']):
            rs = RES.get(f'{c}|{ref.replace("-", "")}')
            if rs and rs['status'] == 'none':
                continue
            note = ''
            if rs and rs['status'] == 'changed' and rs['num']:
                num = rs['num']
                note = f'✔ для {C["car_label"]} · {rs["note"] or "не " + rs["orig"]}'
            elif rs and rs['status'] == 'ok' and rs.get('note'):
                note = '✔ ' + rs['note']
            alts = [x for x in (rs or {}).get('alts', []) if x not in (rs or {}).get('note', '')]
            if rs and alts and rs['status'] in ('ok', 'changed'):
                note += (' · ' if note else '') + 'або ' + ', '.join(alts)
            elif alt and not rs:
                note += f'+{alt[1:]} альт. — звіряйте за VIN'
            isnum = bool(NUM.match(num))
            tq = TQP.get(f'{c}|{ref}', '')
            attrs = {'data-ref': ref, 'data-name': name, 'data-qty': qty, 'data-note': note, 'data-tq': tq}
            if isnum:
                attrs['data-num'] = num
                dp = PR.get('dok', {}).get(num)
                if dp and dp.get('url'):
                    attrs['data-doku'] = dp['url']
                    if dp.get('price'):
                        attrs['data-dokp'] = str(dp['price'])
                    else:
                        attrs['data-dokna'] = '1'
                ap = PR.get('avtopro', {}).get(num)
                if ap and ap.get('url'):
                    attrs['data-apu'] = 'https://avtopro.ua' + ap['url']
                    if ap.get('price'):
                        attrs['data-app'] = str(ap['price'])
                elif ap is not None:
                    attrs['data-apna'] = '1'
                if not SMALL.match(name.upper()) and num not in WARM:
                    WARM.append(num)
            if isnum and not any(x['c'] == c and x['ref'] == ref for x in ALL):
                ALL.append({'c': c, 'ref': ref, 'name': name, 'num': num, 'qty': qty, 'sec': short(s)})
            a = ' '.join(f'{k}="{e(v)}"' for k, v in attrs.items() if v)
            numcell = (f'<b>{e(num)}</b>' if note.startswith('✔ для') else e(num)) + (f'<br><small class="chg">{e(note)}</small>' if note else '')
            ms = re.match(r'→ see section (\d{4})', num)
            if ms:
                numcell = f'<a href="{ms.group(1)}.html">→ розділ {ms.group(1)}</a>' if os.path.exists(f'{D}/s/{ms.group(1)}.html') or ms.group(1) in b['sections'] else f'→ розділ {ms.group(1)} (немає в каталозі)'
            o.append(f'<tr {a}><td class="num">{e(ref)}</td><td>{e(name)}</td><td>{e(qty)}</td><td class="num">{numcell}</td></tr>')
        o.append('</table></div></div></div></section>')
    o.append(JS)
    open(f'{D}/s/{c}.html', 'w', encoding='utf-8').write(page(f'{c} {short(s)}', '\n'.join(o), 1))
json.dump(WARM, open(f'{D}/_warm.json', 'w'))
print(f'site: {len(secs)} section pages, index + torque; parts {len(WARM)}; hotspot figs {len(HS)}')

# ---------- search, service kits, order list ----------
def find(c, ref=None, name=None):
    for x in ALL:
        if x['c'] == c and ((ref and x['ref'] == ref) or (name and name in x['name'])):
            return x
KITS = C['kits']  # [title, [[section, ref or null, name part or null], ...], note]
kits = []
for title, refs, note in KITS:
    items = [x for x in (find(c, r, n) for c, r, n in refs) if x]
    kits.append({'t': title, 'note': note, 'items': [{'num': x['num'], 'name': x['name'], 'qty': int(x['qty']) if str(x['qty']).isdigit() else 1, 'c': x['c'], 'ref': x['ref']} for x in items]})
search_data = [[x['c'], x['ref'], x['name'], x['num'], x['sec']] for x in ALL]

SPECS = C['specs_html']  # fluids, torques, pressures from the owner's manual, with page numbers
INDEX_EXTRA = SPECS + """<div class="tools">
<input id="q" type="search" placeholder="🔎 Пошук деталі: назва або номер (напр. фільтр, колодки, 04152, pump)" autocomplete="off">
<a class="listbtn" href="list.html">🧾 Список замовлення <b id="lc"></b></a></div>
<div id="res"></div>
<h2>🧰 Набори для ТО та ремонту</h2><div class="grid" id="kits"></div>
<script>
const DATA = %s, KITS = %s;
const UA = {'FILTER':'фільтр','OIL':'олива масло','BRAKE':'гальм','PAD':'колодки','PUMP':'помпа насос','WATER':'вод','BELT':'ремінь','CHAIN':'ланцюг грм','TENSIONER':'натягувач','CLUTCH':'зчеплення','GLOW':'свічк розжар','PLUG':'свічка пробка','INJECTOR':'форсунк','NOZZLE':'форсунк','WIPER':'двірник','BLADE':'щітк двірник','SHOCK':'амортизатор','ABSORBER':'амортизатор','BEARING':'підшипник','HUB':'маточина','LAMP':'лампа фара','BULB':'лампа','BATTERY':'акумулятор','ALTERNATOR':'генератор','STARTER':'стартер','GASKET':'прокладка','SEAL':'сальник','SPRING':'пружина','ARM':'важіль','LINK':'тяга стійка','STABILIZER':'стабілізатор','RADIATOR':'радіатор','THERMOSTAT':'термостат','SENSOR':'датчик','MIRROR':'дзеркало','BUMPER':'бампер','DOOR':'двері','LOCK':'замок','HOSE':'шланг патрубок','EXHAUST':'вихлоп глушник','MANIFOLD':'колектор','ACTUATOR':'актуатор mmt','DISC':'диск','CYLINDER':'циліндр','TIE ROD':'наконечник рульов','ENGINE MOUNTING':'опора подушка двигуна','FUEL':'паливн'};
const norm = s => s.toLowerCase().replace(/[\\s-]/g, '');
const tr = t => { t = t.toUpperCase(); let ua = ''; for(const k in UA) if(t.includes(k)) ua += ' ' + UA[k]; return ua; };
const hay = DATA.map(r => ({r, h: (r[2] + ' ' + r[4] + tr(r[2] + ' ' + r[4])).toLowerCase(), hn: (r[2] + tr(r[2])).toLowerCase(), n: norm(r[3])}));
const box = document.getElementById('res');
document.getElementById('q').addEventListener('input', ev => {
  const q = ev.target.value.trim().toLowerCase(); if(q.length < 2){ box.innerHTML = ''; return; }
  const words = q.split(/\\s+/), qn = norm(q);
  const sc = x => (x.n.includes(qn) ? 10 : 0) + (words.every(w => x.hn.includes(w)) ? 4 : 0) + (/ASSY|KIT|ELEMENT|PAD|BLADE/.test(x.r[2]) ? 2 : 0) + (/WATER|ENGINE/.test(x.r[2]) ? 1 : 0) - (/^(BOLT|NUT|CLIP|SCREW|WASHER|KEY|PIN|RING)/.test(x.r[2]) ? 3 : 0);
  const hits = hay.filter(x => x.n.includes(qn) || words.every(w => x.h.includes(w))).sort((a, b) => sc(b) - sc(a)).slice(0, 40);
  box.innerHTML = hits.length ? '<table class="srch">' + hits.map(x => '<tr><td class="num"><a href="s/' + x.r[0] + '.html#ref=' + encodeURIComponent(x.r[1]) + '">' + x.r[3] + '</a></td><td>' + x.r[2] + '</td><td class="mut">' + x.r[0] + ' ' + x.r[4] + '</td></tr>').join('') + '</table>' : '<p class="note">Нічого не знайдено.</p>';
});
function getL(){ try{ return JSON.parse(localStorage.getItem('@LIST_KEY@') || '[]'); }catch(e){ return []; } }
function setL(L){ try{ localStorage.setItem('@LIST_KEY@', JSON.stringify(L)); }catch(e){} document.getElementById('lc').textContent = L.length ? '(' + L.length + ')' : ''; }
setL(getL());
document.getElementById('kits').innerHTML = KITS.map((k, i) => '<div class="card kit"><b class="kt">' + k.t + '</b><ul>' + k.items.map(x => '<li><a href="s/' + x.c + '.html#ref=' + encodeURIComponent(x.ref) + '">' + x.num + '</a> ' + x.name.toLowerCase() + (x.qty > 1 ? ' × ' + x.qty : '') + '</li>').join('') + '</ul>' + (k.note ? '<small class="mut">' + k.note + '</small><br>' : '') + '<button class="add" data-kit="' + i + '">➕ додати набір до списку</button></div>').join('');
document.getElementById('kits').addEventListener('click', ev => { const b = ev.target.closest('[data-kit]'); if(!b) return; const L = getL();
  for(const it of KITS[+b.dataset.kit].items){ const x = L.find(y => y.num === it.num); if(x) x.qty += it.qty; else L.push({num: it.num, name: it.name, qty: it.qty, sec: KITS[+b.dataset.kit].t}); }
  setL(L); b.textContent = '✔ додано — відкрийте список'; });
</script>""" % (json.dumps(search_data, ensure_ascii=False), json.dumps(kits, ensure_ascii=False))

idx = open(f'{D}/index.html', encoding='utf-8').read()
idx = re.sub(r'<p class="note" id="warm"></p><script>.*?</script>', '<p class="note" id="warm"></p>', idx, count=1, flags=re.S)
idx = idx.replace("<p class=\"note\" id=\"warm\"></p>", "<p class=\"note\" id=\"warm\"></p>" + INDEX_EXTRA, 1)
idx = idx.replace('</style>', '.tools{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0}#q{flex:1;min-width:260px;font-size:16px;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg)}'
                  '.listbtn{padding:10px 14px;border:1px solid var(--acc);border-radius:8px;text-decoration:none;color:var(--fg);white-space:nowrap}'
                  '.srch{margin:6px 0 14px}.srch td{padding:5px 8px}.mut{color:var(--mut)}.kit ul{margin:6px 0 6px 18px;padding:0;font-size:13px}.kt{color:var(--fg)!important;font-family:inherit!important}'
                  '.add{margin-top:6px;font-size:13px;border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:6px;padding:4px 10px;cursor:pointer}</style>', 1)
open(f'{D}/index.html', 'w', encoding='utf-8').write(idx.replace('@LIST_KEY@', C['list_key']))

LIST = """<h1>🧾 Список замовлення</h1>
<p class="crumb"><a href="index.html">← до систем</a></p>
<p class="note">@CAR_LINE@ · номери перевірено для @CAR_LABEL@. Ціни prom.ua — наживо: найнижча серед оригіналу та якісних аналогів за точним номером; бюджетні бренди (Q-Fix, Dainton тощо) не враховуються.</p>
<div class="tw"><table id="lt"><tr><th>Номер</th><th>Деталь</th><th>К-сть</th><th>prom.ua</th><th>Шукати також</th><th></th></tr></table></div>
<p id="sum" class="ph"></p>
<p><button id="cp" class="add">📋 Скопіювати список (для магазину / майстра)</button> <button id="clr" class="add">🗑 Очистити</button> <span id="msg" class="note"></span></p>
<script>
const API = location.protocol.startsWith('http') ? '' : 'http://127.0.0.1:8765';
const fmt = p => Number(p).toLocaleString('uk-UA') + ' ₴';
function getL(){ try{ return JSON.parse(localStorage.getItem('@LIST_KEY@') || '[]'); }catch(e){ return []; } }
function setL(L){ try{ localStorage.setItem('@LIST_KEY@', JSON.stringify(L)); }catch(e){} }
const prices = {};
async function render(){
  const L = getL(); const t = document.getElementById('lt');
  t.innerHTML = '<tr><th>Номер</th><th>Деталь</th><th>К-сть</th><th>prom.ua</th><th>Шукати також</th><th></th></tr>' + (L.length ? '' : '<tr><td colspan="6" class="note">Список порожній. Додавайте деталі кнопкою «➕» у вузлах або наборами на головній.</td></tr>');
  L.forEach((it, i) => { const q = it.num.replace(/-/g, '');
    t.insertAdjacentHTML('beforeend', '<tr><td class="num"><b>' + it.num + '</b></td><td>' + it.name + '<br><small class="mut">' + (it.sec || '') + '</small></td>'
      + '<td><input type="number" min="1" value="' + it.qty + '" data-i="' + i + '" class="qty"></td><td class="price" id="p' + i + '">⏳</td>'
      + '<td class="also"><a target="_blank" rel="noopener" href="https://dok.ua/result2/query?q=' + q + '">dok.ua</a> · <a target="_blank" rel="noopener" href="https://www.google.com/search?q=site%%3Aavtopro.ua+' + it.num + '">avtopro.ua</a> · <a target="_blank" rel="noopener" href="https://prom.ua/ua/search?search_term=' + it.num + '">prom.ua</a></td>'
      + '<td><button class="add" data-del="' + i + '">✕</button></td></tr>'); });
  let sum = 0, have = 0;
  for(let i = 0; i < L.length; i++){ const it = L[i]; const td = document.getElementById('p' + i);
    try{ const j = prices[it.num] || (prices[it.num] = await fetch(API + '/api/prom?num=' + encodeURIComponent(it.num)).then(r => r.json()));
      if(j.price){ td.className = 'price ok'; td.innerHTML = '<a target="_blank" rel="noopener" title="' + (j.title || '').replace(/"/g, '&quot;') + '" href="' + j.url + '">' + fmt(j.price) + '</a><br><small>' + (j.brand || 'бренд не вказано') + '</small>'; sum += j.price * it.qty; have++; }
      else if(j.budget){ td.className = 'price na'; td.innerHTML = 'немає якісних<br><small>бюджет: ' + j.budget.brand + ' ' + fmt(j.budget.price) + '</small>'; }
      else { td.className = 'price na'; td.innerHTML = 'немає'; }
    }catch(e){ td.className = 'price na'; td.textContent = 'сервер не запущено'; }
    document.getElementById('sum').innerHTML = 'Разом за знайденими цінами prom.ua: <b>' + fmt(sum) + '</b> (' + have + ' з ' + L.length + ' позицій)'; }
  if(!L.length) document.getElementById('sum').textContent = '';
}
document.addEventListener('change', ev => { const q = ev.target.closest('.qty'); if(!q) return; const L = getL(); L[+q.dataset.i].qty = Math.max(1, +q.value || 1); setL(L); render(); });
document.addEventListener('click', ev => { const d = ev.target.closest('[data-del]'); if(d){ const L = getL(); L.splice(+d.dataset.del, 1); setL(L); render(); } });
document.getElementById('clr').onclick = () => { if(getL().length){ setL([]); render(); } };
document.getElementById('cp').onclick = async () => { const L = getL();
  const txt = '@CAR_LINE@\\n' + L.map(it => it.num + ' — ' + it.name + ' — ' + it.qty + ' шт.').join('\\n');
  try{ await navigator.clipboard.writeText(txt); document.getElementById('msg').textContent = '✔ скопійовано'; }catch(e){ document.getElementById('msg').textContent = txt; } };
render();
</script>"""
LIST = LIST.replace('%%', '%')
open(f'{D}/list.html', 'w', encoding='utf-8').write(page('Order list', LIST, 0).replace('</style>', '.qty{width:60px;padding:4px;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:4px}.add{font-size:13px;border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:6px;padding:4px 10px;cursor:pointer}.also{font-size:13px}.mut{color:var(--mut)}.ph{font-size:15px}</style>', 1))
print('search rows', len(ALL), 'kits', [(k['t'][:12], len(k['items'])) for k in kits])

# ---------- parts.csv: every row, with the number chosen for this car ----------
csv = ['section;figure;fits;ref;part;qty;number;alternatives;torque_Nm;catalog_first;status']
for c, s in sorted(b['sections'].items()):
    for f in s['figs']:
        fz = fit(f['label'])
        figure = f['label'].split(' · ')[1][:12] if ' · ' in f['label'] else 'single'
        for ref, name, qty, num, alt in parse(f['panel']):
            rs = RES.get(f'{c}|{ref.replace("-", "")}') or {}
            st = rs.get('status', '') if fz != 'no' else ''
            mine = num if fz == 'no' or st == '' else (rs.get('num') or '')
            alts = ' '.join(rs.get('alts', [])) if fz != 'no' else ''
            csv.append(';'.join([c, figure, 'no' if st == 'none' else fz, ref, name.replace(';', ','), qty, mine, alts,
                                 TQP.get(f'{c}|{ref}', '') if fz != 'no' else '', num, st]))
open(f'{D}/parts.csv', 'w', encoding='utf-8-sig').write('\n'.join(csv) + '\n')
print('parts.csv rows', len(csv) - 1)
