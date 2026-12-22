'use strict';
(() => {
  const N = window.NOTES[window.LEVEL], V = window.GuurVoice, L = window.LEVEL, ZH = window.LANG === 'zh', JA = window.LANG === 'ja', KEY = 'guur-notes', app = document.getElementById('app');
  const code = { ja: 'ja', zh: 'zh-CN', en: 'en' }[window.LANG], $ = s => document.querySelector(s);
  let done = {}; try { done = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { /* first visit */ }
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  // every row becomes [text, reading, Mongolian]
  const rows = s => (s || '').trim().split('\n').filter(Boolean).map(r => { const p = r.split('|'); return JA ? p : [p[0], ZH ? window.pinyin(p[0]) : '', p[1]]; });
  const turns = s => s.trim().split('\n').map(r => { const p = r.split('|'); return [p[0], p[1], JA ? p[2] : ZH ? window.pinyin(p[1]) : '']; });
  const hear = t => `<button class="btn alt small" data-say="${esc(t)}" aria-label="Сонсох: ${esc(t)}">▶</button>`;
  const text = (t, r) => `<span class="fl" lang="${code}">${esc(t)}</span>${r ? `<span class="rd" lang="${ZH ? 'zh-Latn' : code}">${esc(r)}</span>` : ''}`;
  const line = r => `<li><div>${text(r[0], r[1])}<span class="mn">${esc(r[2])}</span></div>${hear(r[0])}</li>`;
  let cur = 0;
  function page() {
    V.stop(); const h = +location.hash.slice(1); cur = h >= 1 && h <= N.length ? h - 1 : 0; const x = N[cur], id = L + '-' + (cur + 1);
    app.innerHTML = `<div class="wide guide"><nav class="side" aria-label="Лекц"><h2>${L.toUpperCase()} дэвтэр</h2>${N.map((n, i) => `<a href="#${i + 1}" ${i === cur ? 'aria-current="true"' : ''}>${i + 1}. ${n.t}${done[L + '-' + (i + 1)] ? ' ✓' : ''}</a>`).join('')}</nav>
      <div class="stack"><p class="how">Мөр бүрийг сонс, чангаар унш, дэвтэртээ гараар хуулж бич. Дуусаад дэвтрээ хааж, санаанаасаа дахин бич.</p><div id="voice">${V.note()}</div>
      <article class="paper"><h1>${cur + 1}. ${x.t}</h1><p>${x.idea}</p>
      ${x.grid ? `<div class="kana" lang="ja">${x.grid.split(/[; ]/).map(c => c === '-' ? '<span></span>' : `<button data-say="${c[0]}"><b>${c[0]}</b><i>${c.slice(1)}</i></button>`).join('')}</div>` : ''}
      <h2>Дүрэм</h2><ul class="rules">${x.rule.map(r => `<li>${esc(r)}</li>`).join('')}</ul>
      <h2>Хуулж бич</h2><ol class="copy">${rows(x.lines).map(line).join('')}</ol>
      ${x.words ? `<h2>Шинэ үг</h2><ul class="copy">${rows(x.words).map(line).join('')}</ul>` : ''}
      <h2>Өөрөө бич</h2><ol class="copy own">${turns(x.turn).map(t => `<li><div><span class="mn">${esc(t[0])}</span><span class="blank"></span><details><summary>Хариу харах</summary>${text(t[1], t[2])}</details></div></li>`).join('')}</ol></article>
      <div class="row tools"><label><input type="checkbox" id="done" ${done[id] ? 'checked' : ''}> Дэвтэртээ бичсэн</label><button class="btn alt" data-a="print">Хэвлэх</button>${cur < N.length - 1 ? `<a class="btn" href="#${cur + 2}">Дараагийн лекц</a>` : ''}</div>
      <p class="soft foot3">Ноорог: өгүүлбэр, орчуулгыг хянагч шалгаагүй.</p></div></div>`;
    scrollTo(0, 0);
    $('#done').addEventListener('change', e => { if (e.target.checked) done[id] = 1; else delete done[id]; try { localStorage.setItem(KEY, JSON.stringify(done)); } catch { /* private window */ } $('.side a[aria-current]').textContent = `${cur + 1}. ${x.t}${done[id] ? ' ✓' : ''}`; });
  }
  app.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.say) V.speak([['F', b.dataset.say]]); else if (b.dataset.a === 'print') print();
  });
  V.onchange(() => { const w = $('#voice'); if (w) w.innerHTML = V.note(); });
  addEventListener('hashchange', page); addEventListener('pagehide', V.stop); page();
})();
