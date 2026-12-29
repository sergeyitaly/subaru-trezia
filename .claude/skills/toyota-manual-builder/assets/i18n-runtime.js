// language: Ukrainian text in this file is the source and the key; i18n/en.js holds the English text. A missing key stays Ukrainian and is listed in I18N.miss
const I18N = {lang: 'uk', miss: new Set(), ui: new Map()};
try{ I18N.lang = new URLSearchParams(location.search).get('lang') || localStorage.getItem('lang') || 'uk'; }catch(e){}
if(I18N.lang !== 'en' || !window.I18N_EN) I18N.lang = 'uk';
function tr(s){ if(I18N.lang === 'uk' || typeof s !== 'string') return s; const t = window.I18N_EN[s]; if(t !== undefined) return t; if(!/[а-яіїєґ]/i.test(s)) return s;
  if(BLOCK.test(s)) return s.split(BLOCK).map(x => x[0] === '<' && BLOCK.test(x) ? x.replace(/title="([^"]+)"/, (_, v) => `title="${tr(v)}"`) : tr2(x)).join('');
  I18N.miss.add(s); return s; }
const BLOCK = /(<\/?(?:p|ul|ol|li|table|tr|td|div|button)\b[^>]*>)/, tr2 = x => { const m = x.match(/^(\s*)([^]*?)(\s*)$/); return m[1] + tr(m[2]) + m[3]; };      // HTML is translated paragraph by paragraph
// text of a fixed element: remembered, so that it can be shown again in the other language; s = source text or a function
function ui(el, s, attr = ''){ let m = I18N.ui.get(el); if(!m) I18N.ui.set(el, m = {}); m[attr] = s; const t = typeof s === 'function' ? s() : tr(s); if(attr) el.setAttribute(attr, t); else el.textContent = t; }
document.querySelectorAll('header *, main *').forEach(el => { if(!el.children.length && /[а-яіїєґ]/i.test(el.textContent)) ui(el, el.textContent); for(const a of ['title', 'aria-label']) if(/[а-яіїєґ]/i.test(el.getAttribute(a) || '')) ui(el, el.getAttribute(a), a); });
const langBtn = document.getElementById('lang');
function setLang(l){ I18N.lang = l; try{ localStorage.setItem('lang', l); }catch(e){} document.documentElement.lang = l; langBtn.textContent = l === 'en' ? 'UA' : 'EN'; langBtn.title = l === 'en' ? 'Українською' : 'In English'; langBtn.setAttribute('aria-label', langBtn.title);
  for(const [el, m] of I18N.ui) for(const a in m) ui(el, m[a], a);
  window.dispatchEvent(new CustomEvent('langchange3d')); document.querySelectorAll('#diag iframe').forEach(f => f.contentWindow && f.contentWindow.postMessage({lang: l}, '*')); }
langBtn.onclick = () => { try{ const u = new URL(location.href); if(u.searchParams.has('lang')){ u.searchParams.delete('lang'); history.replaceState(null, '', u); } }catch(e){} setLang(I18N.lang === 'en' ? 'uk' : 'en'); };      // a ?lang= in the address must not win after a reload
setLang(I18N.lang);
