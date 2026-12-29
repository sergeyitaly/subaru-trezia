// Catalogue sections -> one JSON file. Paste into the page of a parts catalogue that the OWNER has opened and
// logged in to (toyotaepc.com layout, 2026; other catalogues: change the selectors in SITE).
// Usage:  collectEpc(['1502', '1703'])      then  collectEpc.status   and at the end  collectEpc.save()
// Limits on purpose: named sections only, 12 per run, pauses, stop at the first refusal. It is not a tool for copying
// a catalogue: read the site's terms, take the systems you are going to repair.
// The file holds no VIN, frame or account data. Next step: scripts/import_epc.py
window.collectEpc = (() => {
  const SITE = {
    sectionLinks: () => [...document.querySelectorAll('a')].map(a => [(a.textContent.replace(/\s+/g, ' ').match(/(\d{4}) ?\d+ fig/) || [])[1], a.href]).filter(x => x[0]),
    figButtons: () => [...document.querySelectorAll('button,a,[role=tab]')].filter(b => /^FIG\. \d/.test(clean(b))),
    image: () => [...document.querySelectorAll('main img')].map(i => i.currentSrc || i.src).find(s => /\/diagrams\//.test(s)),
    panel: () => { let c = [...document.querySelectorAll('main span,main div,main th')].find(e => !e.children.length && e.textContent.trim() === 'NUMBER'); while(c && !/On figure/.test(c.innerText || '')) c = c.parentElement; return c ? c.innerText : ''; },
    variants: () => { const o = {}; document.querySelectorAll('div[id^="part-"]').forEach(d => { const v = [...d.querySelectorAll('div.border')].map(b => { const n = b.querySelector('span.font-mono')?.textContent.trim(); return n && {n, info: [...b.querySelectorAll('span,p')].map(x => x.textContent.trim()).filter(x => x && x !== n && x !== 'Copy').join(' | ')}; }).filter(Boolean); if(v.length) o[d.id.slice(5)] = v; }); return o; },
    hotspots: () => [...document.querySelectorAll('main [aria-label^="Show part"]')].map(h => [h.getAttribute('aria-label').slice(10), ...['left', 'top', 'width', 'height'].map(k => +parseFloat(h.style[k]).toFixed(2))]),
  };
  const MAX = 12, clean = e => e.textContent.replace(/\s+/g, ' ').trim(), sleep = ms => new Promise(r => setTimeout(r, ms));
  const until = async (f, ms = 12000) => { for(let t = 0; t < ms; t += 250){ if(f()) return true; await sleep(250); } return false; };
  const b64 = b => new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(b); });
  const out = {sections: {}, variants: {}, hotspots: {}, images: {}};
  const run = async codes => {
    if(codes.length > MAX) throw Error(`at most ${MAX} sections in one run`);
    const st = run.status = {done: [], errors: [], finished: false}, q = location.search, paths = Object.fromEntries(SITE.sectionLinks().map(([c, h]) => [c, new URL(h).pathname]));
    (async () => {
      for(const code of codes){
        const path = paths[code]; if(!path){ st.errors.push(code + ': no such section on this page'); continue; }
        const before = SITE.image(), slug = path.split('/').pop();
        if(window.next?.router) await window.next.router.push(path + q); else { st.errors.push('the page router is gone: collect by hand or adapt SITE'); break; }
        if(!await until(() => location.pathname === path && SITE.image() && SITE.image() !== before)){ st.errors.push(code + ': page did not change'); continue; }
        await sleep(1500);
        const sec = {code, slug, title: document.title.replace(/ \(.*/, ''), figs: []}, vars = {}, btns = SITE.figButtons();
        for(const b of btns.length ? btns : [null]){
          if(b && b.getAttribute('aria-selected') !== 'true'){ b.click(); await until(() => b.getAttribute('aria-selected') === 'true', 6000); }
          await sleep(1500);
          const src = SITE.image(), p = src && new URL(src).pathname, name = p && p.split('/').pop(), file = name && `EPC_${code}_${slug}_${name}`;
          if(file && !out.images[file]){
            const r = await fetch(p);
            if([401, 403, 429].includes(r.status)){ st.errors.push(`${r.status}: the site refuses, stopped`); st.finished = true; return; }
            if(r.ok) out.images[file] = await b64(await r.blob()); else st.errors.push(`${file}: ${r.status}`);
          }
          sec.figs.push({label: b ? clean(b) : 'single', file: file || null, panel: SITE.panel()});
          if(name) out.hotspots[name.replace(/\.\w+$/, '')] = SITE.hotspots();
          Object.assign(vars, SITE.variants());
        }
        out.sections[code] = sec; out.variants[code] = vars; st.done.push(`${code}: ${sec.figs.length} figures, ${Object.keys(vars).length} parts`);
        await sleep(2000);
      }
      st.finished = true;
    })().catch(e => { st.errors.push(String(e)); st.finished = true; });
    return 'started';
  };
  run.data = out;
  run.save = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(out)], {type: 'application/json'})); a.download = 'epc_sections.json'; a.click(); return Object.keys(out.sections); };
  return run;
})();
