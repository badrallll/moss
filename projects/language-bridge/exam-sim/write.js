'use strict';
(() => {
  const D = window.WRITE, V = window.GuurVoice, KEY = 'guur-write', $ = s => document.querySelector(s), app = $('#app');
  let draft = {}, cur = 't1', tick = null;
  try { draft = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { /* first visit */ }
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const count = s => (s.match(/[A-Za-z0-9’'%-]+/g) || []).length;
  const mmss = s => Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
  const hear = (t, label = 'Сонсох') => `<button class="btn alt small" data-say="${esc(t)}">▶ ${label}</button>`;
  const task = () => D.tasks.find(t => t.id === cur), talk = () => D.talks.find(t => t.id === cur);
  function stop() { clearInterval(tick); tick = null; V.stop(); }
  function timer(sec, el, done) {
    clearInterval(tick); const end = Date.now() + sec * 1000;
    const f = () => { const left = Math.max(0, Math.ceil((end - Date.now()) / 1000)); el.textContent = mmss(left); if (!left) { clearInterval(tick); tick = null; done(); } };
    tick = setInterval(f, 250); f();
  }
  const side = () => `<nav class="side" aria-label="Даалгавар"><h2>Writing</h2>${D.tasks.map(link).join('')}<h2>Speaking</h2>${D.talks.map(link).join('')}</nav>`;
  const link = t => `<a href="#${t.id}" ${t.id === cur ? 'aria-current="true"' : ''}>${t.name}</a>`;
  function writing(t) {
    const text = draft[t.id] || '';
    return `<h1>${t.name}</h1><div class="note stack">${t.html}${t.table ? `<div class="scroll"><table><thead><tr>${t.table[0].map(c => `<th>${c}</th>`).join('')}</tr></thead><tbody>${t.table.slice(1).map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div><p class="soft">${t.source}</p>` : ''}</div>
      <div class="row"><button class="btn" data-a="time">${t.min} минутын цаг эхлүүлэх</button><b id="time" class="time" role="timer"></b></div>
      <label class="field">Таны хариулт<textarea id="text" rows="16" lang="en" spellcheck="false">${esc(text)}</textarea></label>
      <p><b id="n">${count(text)}</b> / ${t.words} үг <span class="soft">Зөвхөн энэ компьютерт хадгална.</span></p>
      <h2>Өөрөө шалга</h2><ul class="checks">${t.check.map(c => `<li><label><input type="checkbox"> ${c}</label></li>`).join('')}</ul>
      <p>Шалгагч дөрвөн зүйлээр үнэлдэг: даалгаварт хариулсан байдал, бүтэц ба холбоос, үгийн сан, дүрэм. Компьютер эсээг найдвартай үнэлж чадахгүй тул бид оноо өгөхгүй. Багш, найздаа уншуул.</p>
      <details class="note"><summary>Жишиг хариулт (${count(t.sample.join(' '))} үг). Эхлээд өөрөө бич.</summary><div class="stack sample" lang="en">${t.sample.map(p => `<p>${p}</p>`).join('')}</div></details>`;
  }
  const qa = x => `<details class="qa"><summary><b lang="en">${x[0]}</b></summary><div class="ans stack"><p lang="en">${x[1]}</p>${hear(x[1], 'Хариултыг сонсох')}</div></details><div>${hear(x[0], 'Асуултыг сонсох')}</div>`;
  function speaking(t) {
    return `<h1>Speaking, ${t.name}</h1><p>Асуултыг сонсоод чангаар хариул. Дараа нь л жишээг нээ. Утсаараа өөрийгөө бичээд сонсвол их тустай.</p><div id="voice">${V.note()}</div>
      <section><h2>Part 1: танилцах</h2>${t.part1.map(qa).join('')}</section>
      <section><h2>Part 2: картаар ярих</h2><div class="cue" lang="en"><p><b>${t.card[0]}</b></p><p>${t.card[1]}</p><ul>${t.card.slice(2, -1).map(c => `<li>${c}</li>`).join('')}</ul><p>${t.card.at(-1)}</p></div>
        <div class="row"><button class="btn" data-a="cue">1 минут бэлдээд 2 минут ярих</button><b id="time" class="time" role="timer"></b><span id="phase" aria-live="assertive"></span></div>
        <details class="note"><summary>Жишиг яриа (${count(t.sample)} үг)</summary><div class="stack sample"><p lang="en">${t.sample}</p>${hear(t.sample)}</div></details></section>
      <section><h2>Part 3: хэлэлцүүлэг</h2>${t.part3.map(qa).join('')}</section>`;
  }
  function page() {
    stop(); const h = location.hash.slice(1); if ([...D.tasks, ...D.talks].some(t => t.id === h)) cur = h;
    app.innerHTML = `<div class="wide guide">${side()}<div class="sheet stack">${task() ? writing(task()) : speaking(talk())}<p class="soft">Ноорог: даалгавар, жишиг хариултыг багш, шалгагч үзээгүй. Жишиг хариултад band тогтоогоогүй. Бие даасан төсөл бөгөөд IELTS-ийн албан ёсны материал биш.</p></div></div>`;
    scrollTo(0, 0);
  }
  app.addEventListener('input', e => { if (e.target.id !== 'text') return; draft[cur] = e.target.value; $('#n').textContent = count(e.target.value); try { localStorage.setItem(KEY, JSON.stringify(draft)); } catch { /* private window */ } });
  app.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.say) return V.speak(b.dataset.say.match(/[^.?!]+[.?!]+/g).map(s => ['F', s.trim()]));
    if (b.dataset.a === 'time') { timer(task().min * 60, $('#time'), () => { $('#time').textContent = 'Хугацаа дууслаа'; }); $('#text').focus(); }
    if (b.dataset.a === 'cue') { $('#phase').textContent = 'Бэлдэж байна: түлхүүр үгээ тэмдэглэ'; timer(60, $('#time'), () => { $('#phase').textContent = 'Одоо ярь'; timer(120, $('#time'), () => { $('#phase').textContent = 'Боллоо'; }); }); }
  });
  V.onchange(() => { const w = $('#voice'); if (w) w.innerHTML = V.note(); });
  addEventListener('hashchange', page); addEventListener('pagehide', stop); page();
})();
