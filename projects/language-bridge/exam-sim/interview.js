'use strict';
(() => {
  const T = window.TALK, V = window.GuurVoice, KEY = 'guur-interview', $ = s => document.querySelector(s);
  let f = {}, track = 'student', run = null;
  try { const o = JSON.parse(localStorage.getItem(KEY)) || {}; f = o.f || {}; track = o.track === 'work' ? 'work' : 'student'; } catch { /* first visit */ }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify({ f, track })); } catch { /* private window */ } };
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const val = k => (f[k] || '').trim() || T.fields.find(x => x[0] === k)[2];
  const plain = s => s.replace(/\{(\w+)\}/g, (_, k) => val(k));
  const fill = s => esc(s).replace(/\{(\w+)\}/g, (_, k) => `<mark>${esc(val(k))}</mark>`);
  const sets = () => T.sets.filter(s => s.id === 'common' || s.id === track), all = () => sets().flatMap(s => s.items);
  const btn = (who, text, label) => `<button class="btn alt small" data-say="${esc(plain(text))}" data-who="${who}">▶ ${label}</button>`;
  const three = (t, who, label) => `<p class="line">${fill(t[0])}</p><p class="kana">${fill(t[1])}</p><p>${esc(t[2])}</p>${btn(who, t[0], label)}`;
  const answer = x => `<div class="ans stack">${three(x.a, 'F', 'Хариултыг сонсох')}</div>${x.alt ? `<p class="soft">Эсвэл:</p><div class="ans stack">${three(x.alt, 'F', 'Хариултыг сонсох')}</div>` : ''}<p><b>Зөвлөгөө:</b> ${x.tip}</p>`;

  function side() {
    return `<form class="side" onsubmit="return false"><h2>Өөрийн мэдээлэл</h2><p class="soft">Японоор бичнэ үү. Доорх хариултууд шууд өөрчлөгдөнө. Зөвхөн энэ хөтөчид хадгалагдана.</p>
      ${T.fields.filter(x => !x[4] || x[4] === track).map(x => `<label class="field">${x[1]}${x[3] ? ` <span class="soft">(жишээ: ${x[3]})</span>` : ''}<input lang="ja" data-f="${x[0]}" value="${esc(f[x[0]] || '')}" placeholder="${x[2]}"></label>`).join('')}
      <p style="margin-top:14px"><button type="button" class="link" data-a="clear">Мэдээллээ устгах</button></p></form>`;
  }
  const list = () => sets().map(s => `<section><h2>${s.name}</h2>${s.items.map(x => `<div class="qa">${three(x.q, 'M', 'Асуултыг сонсох')}${answer(x)}</div>`).join('')}</section>`).join('');
  function page() {
    V.stop(); run = null;
    $('#app').innerHTML = `<div class="wide talk">${side()}<div class="sheet"><section><h1>Визийн ярилцлагын дадлага</h1>
      <p>Өөрийн мэдээллээ бөглөөд, хариултаа чанга дуугаар давт. Дараа нь ярилцлага дуурайж шалга.</p>
      <div class="row"><button class="btn ${track === 'student' ? '' : 'alt'}" data-a="student" aria-pressed="${track === 'student'}">Суралцах виз</button><button class="btn ${track === 'work' ? '' : 'alt'}" data-a="work" aria-pressed="${track === 'work'}">Ажлын виз</button></div>
      <div class="note"><p><b>Зөвхөн үнэнээ хэл.</b> Эдгээр нь хэл сурах жишээ. Хариулт тань өгсөн материалтайгаа таарах ёстой. Бэлэн хариулт цээжилбэл дараагийн асуултад гацна, тиймээс өөрийн үгээр хэлж сур.</p></div>
      <p>Ярилцлага болох эсэх, ямар хэлээр, юу асуух нь таны нөхцөлөөс хамаарна. Энэ бол албан ёсны асуултын жагсаалт биш. Шаардлагыг элчин сайдын яам, сургууль эсвэл компаниасаа лавлаарай.</p>
      <div id="voice">${V.note()}</div><button class="btn" data-a="mock">Ярилцлага дуурайх (8 асуулт)</button></section>
      <section><h2>Гацвал хэлэх үгс</h2><p>Ойлгоогүй байж тийм гэж хэлснээс дахин асуусан нь дээр.</p><div class="scroll"><table><tbody>${T.help.map(h => `<tr><td><span class="jp">${h[0]}</span><br><span class="kana">${h[1]}</span></td><td>${h[2]}</td><td>${btn('F', h[0], 'Сонсох')}</td></tr>`).join('')}</tbody></table></div></section>
      <div id="list">${list()}</div>
      <section><h2>Орохоос гарах хүртэл</h2><ol><li>Хаалга тогшоод 失礼します гэж хэлээд ор.</li><li>Мэндэлж, нэрээ хэл. Суу гэсний дараа суу.</li><li>Асуултыг бүтэн сонсоод, богино өгүүлбэрээр です / ます-ээр хариул.</li><li>Ойлгоогүй бол дахин асуу. Таамгаар бүү хариул.</li><li>Төгсгөлд ありがとうございました。失礼します гэж хэл.</li></ol></section>
      <p class="soft" style="margin-top:32px">Ноорог: япон, монгол өгүүлбэрийг хянагч шалгаагүй.</p></div></div>`;
  }
  function mock() {
    const pool = all().slice(2); for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }
    run = { q: [all()[1], ...pool.slice(0, 7)], i: 0, ok: [] }; ask();
  }
  function ask(open) {
    const x = run.q[run.i];
    $('#app').innerHTML = `<div class="sheet single stack"><p class="soft">Асуулт ${run.i + 1} / ${run.q.length}</p>
      ${open ? `<div>${three(x.q, 'M', 'Асуултыг сонсох')}</div>${answer(x)}<p>Та хэр сайн хариулсан бэ?</p><div class="row"><button class="btn" data-a="good">Чөлөөтэй хариулсан</button><button class="btn alt" data-a="again">Дахин давтана</button></div>`
      : `<h1>Сонсоод чанга дуугаар хариулна уу</h1><p>Асуулт бичгээр гарахгүй. Ойлгоогүй бол もう一度お願いします гэж хэлээд дахин сонсоорой.</p><div class="row">${btn('M', x.q[0], 'Асуултыг дахин сонсох')}<button class="btn" data-a="reveal">Асуулт, хариултыг харах</button></div>`}
      <p><button class="link" data-a="back">Ярилцлагаас гарах</button></p></div>`;
    scrollTo(0, 0); if (!open) V.speak([['M', x.q[0]]]); else V.stop();
  }
  function mark(ok) {
    run.ok.push(ok); if (++run.i < run.q.length) return ask();
    const weak = run.q.filter((_, i) => !run.ok[i]);
    $('#app').innerHTML = `<div class="sheet single stack"><h1>${run.q.length - weak.length} / ${run.q.length} асуултад чөлөөтэй хариулсан</h1>
      ${weak.length ? `<h2>Дахин давтах асуултууд</h2>${weak.map(x => `<div class="qa">${three(x.q, 'M', 'Асуултыг сонсох')}${answer(x)}</div>`).join('')}` : '<p>Дараагийн удаа хариултаа өөр үгээр хэлж үзээрэй.</p>'}
      <div class="row"><button class="btn" data-a="mock">Дахин хийх</button><button class="btn alt" data-a="back">Буцах</button></div></div>`; scrollTo(0, 0);
  }
  $('#app').addEventListener('input', e => { const k = e.target.dataset.f; if (k) { f[k] = e.target.value; save(); $('#list').innerHTML = list(); } });
  $('#app').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.say) return V.speak([[b.dataset.who, b.dataset.say]]);
    ({ student: () => { track = 'student'; save(); page(); }, work: () => { track = 'work'; save(); page(); }, clear: () => { f = {}; save(); page(); },
      mock, back: page, reveal: () => ask(true), good: () => mark(true), again: () => mark(false) })[b.dataset.a]?.();
  });
  V.onchange(() => { const w = $('#voice'); if (w) w.innerHTML = V.note(); });
  addEventListener('pagehide', V.stop);
  page();
})();
