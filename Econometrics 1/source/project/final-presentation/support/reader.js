const byId = id => document.getElementById(id);
const slides = JSON.parse(byId('slide-data').textContent);
const img = byId('slide-img'), frame = byId('slide-frame'), list = byId('slide-list');
const search = byId('slide-search'), backs = byId('show-backups'), jump = byId('jump');
const pos = byId('slide-pos'), prev = byId('prev'), next = byId('next');
let active = 1;
const store = 'a6-econometrics-1:reader-v1';
const get = key => { try { return localStorage.getItem(store + key); } catch { return null; } };
const set = (key,val) => { try { localStorage.setItem(store + key, val); } catch { /* file storage may be disabled */ } };
const filtered = () => {
  const terms = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  return slides.filter(s => (backs.checked || !s.hidden) && terms.every(t=>s.keywords.includes(t)));
};
function render(pick = active, focusList = false) {
  const result = filtered();
  active = result.some(s => s.i === pick) ? pick : result[0]?.i ?? null;
  const at = result.findIndex(s=>s.i===active);
  prev.disabled = at <= 0; next.disabled = at < 0 || at === result.length-1;
  byId('empty').hidden = at >= 0;
  frame.hidden = byId('slide-caption').hidden = byId('notes').hidden = at < 0;
  list.replaceChildren(...result.map(s=>{
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = s.label; b.title = s.title;
    b.setAttribute('aria-label',`${s.label}: ${s.title}`);
    b.setAttribute('aria-current',String(s.i === active));
    b.onclick=()=>render(s.i,true); return b;
  }));
  pos.textContent = at < 0 ? '0 matches' : `${at+1} / ${result.length} shown`;
  if (at < 0) return;
  const s = result[at];
  img.src = `data:image/png;base64,${byId('preview-'+s.i).textContent}`;
  img.alt = `Slide ${s.label}: ${s.title}`;
  byId('slide-caption').textContent = s.hidden ? `Backup ${s.label}; file slide ${s.i}` : `Main show · slide ${s.i} of 10`;
  byId('notes-title').textContent = s.title;
  byId('notes-meta').textContent = `${s.who} · ${s.time}`;
  byId('cue').textContent = s.cue;
  byId('script').replaceChildren(...s.script.split('\n\n').map(str=>{const p=document.createElement('p');p.textContent=str;return p;}));
  byId('locate').href = `#${s.chapter}`;
  byId('notes-source').textContent = s.source;
  jump.value = s.i;
  set(':slide', s.i);
  if (focusList) list.querySelector('[aria-current="true"]')?.focus();
}
function move(delta) {
  const found = filtered();
  const s = found[found.findIndex(s=>s.i===active)+delta];
  if (s) render(s.i, list.contains(document.activeElement));
}
function go(n, scroll=false) {
  if (!Number.isInteger(n) || n < 1 || n > slides.length) return;
  search.value = '';
  if (slides[n-1].hidden) { backs.checked = true; set(':back', '1'); }
  render(n);
  if (scroll) location.hash = 'slides';
}
prev.onclick = () => move(-1); next.onclick = () => move(1);
search.oninput = () => render(active);
backs.onchange = () => {set(':back',backs.checked?'1':'0');render(active);};
byId('slide-jump').onsubmit = ev => {ev.preventDefault();go(Number(jump.value));};
for(const link of document.querySelectorAll('[data-go]')) link.onclick = () => go(Number(link.dataset.go));
byId('viewer').addEventListener('keydown', ev=>{
  if (['INPUT','TEXTAREA','SELECT'].includes(ev.target.tagName) || ev.altKey || ev.ctrlKey || ev.metaKey) return;
  if(ev.key==='ArrowLeft' || ev.key==='ArrowRight'){ev.preventDefault();move(ev.key==='ArrowLeft'?-1:1);}
});
if (!document.fullscreenEnabled) byId('fullscreen').disabled = byId('zoom-img').disabled = true;
async function zoom() {
  try { if(document.fullscreenElement) await document.exitFullscreen(); else await frame.requestFullscreen(); }
  catch { byId('fullscreen-status').textContent = 'Full screen is not available in this browser.'; }
}
byId('zoom-img').onclick = byId('fullscreen').onclick = zoom;
document.addEventListener('fullscreenchange',()=>{ byId('fullscreen').textContent=document.fullscreenElement?'Exit full screen':'Full screen'; });
for (const b of document.querySelectorAll('[data-download]')) b.onclick = () => {
  const src = byId(b.dataset.download);
  const bytes = Uint8Array.from(atob(src.textContent), c=>c.charCodeAt(0));
  const href = URL.createObjectURL(new Blob([bytes],{type:src.dataset.mime}));
  const a = document.createElement('a'); a.href=href; a.download=src.dataset.name;
  document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(href),10000);
};
const trend = byId('trend');
const signed = v => v>0?`+${v}`:v<0?`−${Math.abs(v)}`:'0';
trend.oninput = () => {const val=Number(trend.value);byId('trend-result').textContent=`Comparison change: ${signed(val)} pp. Counterfactual: ${6+val}%. DiD: ${signed(3-val)} pp.`;};
backs.checked = get(':back') === '1';
render(Number(get(':slide')) || 1);
