'use strict';
(() => {
  const X = window.EXAM, LANG = window.LANG;
  const T = {
    ja: { part: n => `問題${n}　`, tag: i => i + 1, test: [['F', 'こんにちは。'], ['M', 'よく聞こえますか。']] },
    zh: { part: n => `第${'一二三四'[n - 1]}部分　`, tag: i => 'ABCDEF'[i], test: [['F', '你好！'], ['M', '你好，请听。']] },
    en: { part: n => `Part ${n}. `, tag: i => 'ABCDEFGHI'[i], test: [['F', 'Hello.'], ['M', 'Can you hear me clearly?']] }
  }[LANG];
  const KEY = 'guur-exam-' + X.id;
  // scoring parts: [name, maximum, minimum to pass]
  const PARTS = X.parts || { language: ['Хэл, уншлага', 120, 38], listening: ['Сонсгол', 60, 19] };
  const $ = (s, el = document) => el.querySelector(s);
  const app = $('#app');

  // ---------- prepare questions: number them and shuffle options the same way every time
  const ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii'];
  const byId = {}; // questions, and groups that share one recording
  const hash = s => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.codePointAt(0), 16777619); return h >>> 0; };
  function shuffle(list, seed) {
    const a = list.slice(); let r = hash(seed);
    for (let i = a.length - 1; i > 0; i--) {
      r = (Math.imul(r, 1664525) + 1013904223) >>> 0;
      const j = Math.floor(r / 4294967296 * (i + 1)); [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }
  X.sections.forEach(s => {
    let n = 0, text = null; s.qs = [];
    s.groups.forEach((g, gi) => { g.id = s.id + 'g' + gi; g.s = s; byId[g.id] = g; g.q.forEach(q => {
      n++; q.id = s.id + n; q.n = n; q.g = g; q.gi = gi; q.s = s; q.part = g.score || s.score;
      if (q.p) text = q.p; q.text = q.p || q.share ? text : null;
      if (q.ans) q.opts = []; // typed answer
      else if (q.a !== undefined) { q.opts = q.bank || g.bank; q.ok = q.a; } // shared choices in a fixed order
      else {
        const right = g.order ? q.pieces[q.star] : q.o[0];
        q.opts = shuffle(g.order ? q.pieces : q.o, (X.seed || X.id) + q.id);
        q.ok = q.opts.indexOf(right);
      }
      s.qs.push(q); byId[q.id] = q;
    }); });
  });

  // ---------- state
  let S = null, tick = null, armed = false;
  const save = () => { try { S ? localStorage.setItem(KEY, JSON.stringify(S)) : localStorage.removeItem(KEY); } catch { /* private window */ } };
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY)); } catch { return null; } };
  const sec = () => X.sections[S.secs[S.i]];
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const plain = s => esc(s).replace(/__(.+?)__/g, '<u>$1</u>').replace(/\[\]/g, '<span class="slot">&nbsp;</span>');
  const rich = s => LANG !== 'zh' || !/[\u4e00-\u9fff]/.test(s) ? plain(s) : s.split('\n').map(l => `<span class="zh" lang="zh-CN">${plain(l)}<span class="py">${esc(window.pinyin(l))}</span></span>`).join('');
  const norm = s => s.toLowerCase().replace(/’/g, "'").replace(/[£$,]|\.$/g, '').replace(/^(the|an|a) /, '').replace(/\s+/g, ' ').trim();
  const good = q => { const a = S.ans[q.id]; return a !== undefined && (q.ans ? q.ans.some(x => norm(x) === norm(a)) : a === q.ok); };
  const say = t => { $('#live').textContent = t; };
  function show(html, where = '') {
    app.innerHTML = html; $('#where').textContent = where;
    $('#quit').hidden = !S; $('#nav').hidden = !!S && S.mode === 'exam' && !S.done; scrollTo(0, 0); app.focus({ preventScroll: true });
  }

  // ---------- voice (see voice.js)
  const V = window.GuurVoice; let playing = null;
  const { speak } = V, voiceNote = V.note;
  V.onchange(() => { const w = $('#voice'); if (w) w.innerHTML = voiceNote(); if ($('#mk')) refreshPlay(); });
  function hush() { V.stop(); playing = null; }
  function script(q) {
    if (!q.g) return q.say; // a whole IELTS part
    const l = [];
    if (q.ask && !q.g.gist) l.push(['N', q.ask]);
    if (q.say) l.push(...q.say);
    if (q.g.gist) l.push(['N', q.ask]); // the question comes after the talk
    if (q.g.spoken) q.opts.forEach((o, i) => l.push(['N', ['一番。', '二番。', '三番。', '四番。'][i]], ['F', o]));
    else if (q.ask && !q.g.gist) l.push(['N', q.ask]);
    return X.twice ? [...l, ...l] : l;
  }

  // ---------- home
  function home() {
    clearInterval(tick); hush(); S = null; $('#clock').textContent = '';
    const old = load();
    show(`<div class="sheet single stack">
      <h1>${X.name || X.level + ' / ' + X.nat} жишиг шалгалт</h1>
      <p>${X.about || `JLPT ${X.level} болон NAT-TEST ${X.nat} шалгалтын бүтцээр хийсэн ${X.sections.reduce((n, s) => n + s.qs.length, 0)} асуулттай дадлага. Хоёр шалгалтын хэсэг, хугацаа, тэнцэх оноо адилхан.`}</p>
      ${old && !old.done ? `<div class="note row"><span>Дуусаагүй шалгалт байна.</span><button class="btn" data-a="resume">Үргэлжлүүлэх</button></div>` : ''}
      <div class="scroll"><table><thead><tr><th>Хэсэг</th><th class="n">Асуулт</th><th class="n">Хугацаа</th><th>Дадлага</th></tr></thead><tbody>
      ${X.sections.map((s, i) => `<tr><td><span class="jp">${s.jp}</span><br><span class="soft">${s.mn}</span></td><td class="n">${s.qs.length}</td><td class="n">${s.minutes} мин</td><td><button class="link" data-a="practice" data-i="${i}">Энэ хэсгийг дасгалжуулах</button></td></tr>`).join('')}
      </tbody></table></div>
      <div class="row"><button class="btn" data-a="exam">Бүтэн шалгалт эхлэх (${X.sections.reduce((n, s) => n + s.minutes, 0)} мин)</button><a href="guide.html?level=${window.LEVEL}">Эхлээд зааврыг унших</a></div>
      <p><b>Шалгалт:</b> цаг явна, өмнөх хэсэг рүү буцахгүй, ${X.twice ? 'бичлэг бүр хоёр удаа дуугарна' : 'сонсголыг нэг л удаа тоглуулна'}.<br><b>Дасгал:</b> цаггүй, хариулт бүрийн дараа тайлбар гарна.</p>
      <p>${X.passNote || `<b>Тэнцэх:</b> нийт 180-аас ${X.pass}, үүнээс ${Object.values(PARTS).map(p => `${p[0].toLowerCase()} ${p[1]}-аас ${p[2]}`).join(', ')}. Аль нэг нь дутвал тэнцэхгүй.`}</p>
      <div id="voice">${voiceNote()}</div>
      <p class="soft">Ноорог: асуулт, тайлбарыг хянагч шалгаагүй. Бие даасан төсөл бөгөөд ${X.org || 'JLPT, NAT-TEST'}-ийн албан ёсны материал биш.</p>
    </div>`);
  }
  function start(mode, secs) { S = { mode, secs, i: 0, g: 0, ans: {}, played: {}, end: 0, done: false }; mode === 'exam' ? intro() : begin(); }

  function intro() {
    clearInterval(tick); hush(); S.end = 0; save(); $('#clock').textContent = '';
    const s = sec();
    show(`<div class="sheet single stack"><p class="soft">${S.i + 1}-р хэсэг / ${S.secs.length}</p>
      <h1 class="jp">${s.jp}</h1><p>${s.mn}: ${s.qs.length} асуулт, ${s.minutes} минут.</p>
      ${s.audio ? '<p>Чихэвч эсвэл чанга яригчаа шалгаарай. ' + (X.audioNote || 'Асуулт бүрийг нэг удаа тоглуулна.') + '</p><button class="btn alt" data-a="sound">Дуу шалгах</button><div id="voice">' + voiceNote() + '</div>' : ''}
      <p>Товч дарахад цаг эхэлнэ.</p><button class="btn" data-a="begin">Эхлэх</button></div>`, X.title);
  }
  function begin() { S.g = 0; if (S.mode === 'exam') S.end = Date.now() + sec().minutes * 60000; save(); paper(); }

  // ---------- question paper
  function clock() {
    clearInterval(tick); const c = $('#clock'); c.classList.remove('low');
    if (S.mode !== 'exam') { c.textContent = ''; return; }
    const f = () => {
      const left = Math.max(0, Math.ceil((S.end - Date.now()) / 1000));
      c.textContent = Math.floor(left / 60) + ':' + String(left % 60).padStart(2, '0');
      c.classList.toggle('low', left <= 60);
      if (left === 60) say('Нэг минут үлдлээ');
      if (!left) { clearInterval(tick); say('Хугацаа дууслаа'); nextSection(); }
    };
    tick = setInterval(f, 500); f();
  }
  function text(q) {
    if (q.g.order) return `${q.pre} ${q.pieces.map((_, i) => `<span class="slot">${i === q.star ? '★' : '&nbsp;'}</span>`).join('')} ${q.post}`;
    return q.t ? rich(q.t) : '';
  }
  function options(q, review) {
    const a = S.ans[q.id], told = review || (S.mode === 'practice' && a !== undefined);
    if (q.ans) return `<div class="typed"><input class="fill ${told ? (good(q) ? 'right' : 'wrong') : ''}" name="${q.id}" value="${esc(a || '')}" aria-label="Асуулт ${q.n}-ийн хариулт" autocomplete="off" autocapitalize="off" spellcheck="false" ${told ? 'disabled' : ''}>${told ? `<b class="${good(q) ? 'pass' : 'fail'}">${good(q) ? 'Зөв' : 'Зөв хариулт: ' + esc(q.ans[0])}</b>` : ''}</div>${told ? why(q) : ''}`;
    const hide = (q.g.spoken || (q.g.bank && !q.bank) || q.letters) && !told;
    const long = q.opts.some(o => o.length > 13);
    return `<div class="opts ${hide ? 'numbers' : q.g.pics ? 'pics' : long || q.opts.length > 4 ? 'long' : ''} ${told ? 'locked' : ''}">${q.opts.map((o, i) => {
      const k = told ? (i === q.ok ? 'right' : i === a ? 'wrong' : '') : '';
      return `<label class="opt ${k}"><input type="radio" name="${q.id}" value="${i}" ${a === i ? 'checked' : ''} ${told ? 'disabled' : ''}><span class="b">${q.roman ? ROMAN[i] : T.tag(i)}</span>${hide ? '' : `<span>${rich(o)}</span>`}${k ? `<span class="tag">${k === 'right' ? 'Зөв' : 'Таны хариулт'}</span>` : ''}</label>`;
    }).join('')}</div>${told ? why(q) : ''}`;
  }
  function why(q) {
    const who = { F: 'Эмэгтэй:', M: 'Эрэгтэй:', T: 'Багш:', N: '' };
    const ask = q.ask ? `<span class="who">${LANG === 'zh' ? 'Асуулт:' : ''}</span> ${rich(q.ask)}<br>` : '';
    const sc = q.ask || q.say ? `<p class="script">${q.g.gist ? '' : ask}${(q.say || []).map(l => `<span class="who">${who[l[0]]}</span> ${rich(l[1])}`).join('<br>')}${q.g.gist ? '<br>' + ask : ''}</p>` : '';
    return `<div class="why note stack">${sc}${q.g.order ? `<p class="script">${q.pre} ${q.pieces.join(' ')} ${q.post}</p>` : ''}<p>${esc(q.mn)}</p></div>`;
  }
  function playBtn(q) {
    if (!q.say && !q.ask) return '';
    const used = S.mode === 'exam' && S.played[q.id];
    return `<button class="btn alt play" data-a="play" data-q="${q.id}" ${used || playing || !V.ready() ? 'disabled' : ''}>${playing === q.id ? 'Тоглож байна…' : used ? 'Тоглуулсан' : '▶ Сонсох'}</button>`;
  }
  const read = r => `<h2>${r.title}</h2>${r.paras.map((p, i) => `<p>${r.letters ? `<b>${'ABCDEFGH'[i]}</b> ` : ''}${esc(p)}</p>`).join('')}`;
  const bank = g => g.bank ? `<div class="bank ${g.pics ? 'big' : ''}">${g.bank.map((b, i) => `<div><b>${T.tag(i)}</b> <span>${rich(b)}</span></div>`).join('')}</div>` : '';
  const lines = g => g.say.map(l => `<p>${l[0] === 'N' ? '' : `<span class="who">${{ F: 'Эмэгтэй', M: 'Эрэгтэй', T: 'Багш' }[l[0]]}:</span> `}${esc(l[1])}</p>`).join('');
  const extra = (g, review) => bank(g) + (review && g.read ? `<details class="note"><summary>Эхийг харах</summary><div class="read">${read(g.read)}</div></details>` : '') + (g.say && (review || S.mode === 'practice') ? `<details class="note"><summary>Бичлэгийн текст</summary><div class="read">${lines(g)}</div></details>` : '')
    + (g.passage ? `<div class="passage">${esc(g.passage)}</div>` : '') + (g.table ? `<div class="info"><table><caption>${g.table.title}</caption>${g.table.rows.map((r, i) => `<tr>${r.map(c => i ? `<td>${c}</td>` : `<th>${c}</th>`).join('')}</tr>`).join('')}</table>${(g.table.notes || []).map(n => `<p>＊${n}</p>`).join('')}</div>` : '');
  function question(q, review, shown) {
    return `${(review ? q.text && q.text !== shown : q.p) ? `<div class="passage">${rich(q.text)}</div>` : ''}${q.h && !review ? `<div class="sub">${q.h}</div>` : ''}<fieldset class="q" id="${q.id}"><legend class="sr">Асуулт ${q.n}</legend>
      <div class="qhead"><span class="num">${q.n}</span><div class="qt">${q.scene ? `<div class="scene" aria-hidden="true">${q.scene}</div>` : ''}${text(q)}${review ? '' : `<span class="pb">${playBtn(q)}</span>`}</div></div>
      <div class="body">${options(q, review)}</div></fieldset>`;
  }
  function paper(focus) {
    armed = false; hush();
    const s = sec(), g = s.groups[S.g], last = S.g === s.groups.length - 1;
    const qs = (g.say ? `<p id="gpb">${playBtn(g)}</p>` : '') + extra(g) + g.q.map(q => question(q)).join('');
    show(`<div class="exam ${g.read ? 'reading' : ''}"><section class="sheet">
      <div class="inst"><p class="jp">${T.part(S.g + 1)}${g.jp}</p><p class="soft">${g.mn}</p></div>
      ${g.read ? `<div class="two"><div class="read" tabindex="0" role="region" aria-label="Эх">${read(g.read)}</div><div>${qs}</div></div>` : qs}
      <div class="foot"><button class="btn alt" data-a="prev" ${S.g ? '' : 'disabled'}>Өмнөх</button>
      ${last ? `<button class="btn" data-a="finish">${S.mode === 'exam' ? 'Хэсгийг дуусгах' : 'Дүн харах'}</button>` : '<button class="btn" data-a="next">Дараах</button>'}</div>
      <p id="ask" class="warn" role="alert"></p></section>
      <aside class="marks"><h2>Хариултын хуудас</h2><div id="mk"></div></aside></div>`, `${s.mn}, ${S.g + 1}/${s.groups.length}`);
    marks(); clock(); save();
    if (focus) $('#' + focus).scrollIntoView();
  }
  function marks() {
    $('#mk').innerHTML = sec().qs.map(q => `<button class="mk ${q.gi === S.g ? 'here' : ''}" data-a="go" data-q="${q.id}" aria-label="Асуулт ${q.n}, ${S.ans[q.id] === undefined ? 'хариулаагүй' : 'хариулсан'}"><span>${q.n}</span>${q.ans ? `<i class="box ${S.ans[q.id] !== undefined ? 'on' : ''}"></i>` : q.opts.map((_, i) => `<i class="${S.ans[q.id] === i ? 'on' : ''}"></i>`).join('')}</button>`).join('');
  }
  const refreshPlay = () => { const g = sec().groups[S.g]; if ($('#gpb')) $('#gpb').innerHTML = playBtn(g); g.q.forEach(q => { const p = $(`#${q.id} .pb`); if (p) p.innerHTML = playBtn(q); }); };
  function play(q) {
    playing = q.id; S.played[q.id] = 1; save(); refreshPlay();
    speak(script(q), ok => {
      playing = null;
      if (!ok) { delete S.played[q.id]; save(); say('Дуу тоглуулж чадсангүй. Дахин оролдоно уу.'); }
      refreshPlay();
    });
  }
  function nextSection() {
    hush();
    if (S.i < S.secs.length - 1) { S.i++; intro(); } else result();
  }

  // ---------- result
  const tally = qs => ({ ok: qs.filter(good).length, n: qs.length });
  // [marks, band] pairs from ielts.org; half bands between them are our estimate
  function band(raw, t) {
    if (raw < t[0][0]) return t[0][1] + '-аас доош';
    const i = t.findLastIndex(x => raw >= x[0]); if (i === t.length - 1) return t[i][1] + ' ба дээш';
    return Math.floor((t[i][1] + (raw - t[i][0]) / (t[i + 1][0] - t[i][0])) * 2) / 2;
  }
  function result() {
    clearInterval(tick); $('#clock').textContent = ''; S.done = true; save();
    const secs = S.secs.map(i => X.sections[i]), qs = secs.flatMap(s => s.qs), all = tally(qs);
    let head;
    if (S.mode === 'exam' && X.bands) {
      head = `<h1>Дүн</h1>${secs.map(s => { const t = tally(s.qs); return `<div><div class="row"><b>${s.mn}</b><span>${t.ok} / ${t.n}</span><span>Ойролцоо band: <b>${band(t.ok, X.bands[s.id])}</b></span></div><div class="meter"><b style="width:${t.ok / t.n * 100}%"></b></div></div>`; }).join('')}<p class="soft">${X.scoreNote}</p>`;
    } else if (S.mode === 'exam') {
      const got = Object.entries(PARTS).map(([k, [name, max, need]]) => { const t = tally(qs.filter(q => q.part === k)); return { name, max, need, v: Math.round(t.ok / t.n * max) }; });
      const sum = got.reduce((n, g) => n + g.v, 0), pass = sum >= X.pass && got.every(g => g.v >= g.need);
      const line = (name, v, max, need) => `<div><div class="row"><b>${name}</b><span>${v} / ${max}</span>${need ? `<span class="soft">тэнцэх ${need}</span>` : ''}</div><div class="meter"><b style="width:${v / max * 100}%"></b>${need ? `<em style="left:${need / max * 100}%"></em>` : ''}</div></div>`;
      head = `<p class="verdict ${pass ? 'pass' : 'fail'}">${pass ? 'Тэнцлээ' : 'Тэнцсэнгүй'}</p>
        ${line('Нийт', sum, X.total || 180, X.pass)}${got.map(g => line(g.name, g.v, g.max, g.need)).join('')}
        <p class="soft">${X.scoreNote || 'Энэ бол ойролцоо оноо. Жинхэнэ JLPT асуултын хүндийг тооцож оноог хөрвүүлдэг тул яг таарахгүй.'}</p>`;
    } else head = `<h1>${secs[0].mn}: ${all.ok} / ${all.n} зөв</h1>`;
    const types = secs.flatMap(s => s.groups.map(g => ({ s, g, ...tally(g.q) }))).sort((a, b) => a.ok / a.n - b.ok / b.n);
    const weak = types.filter(t => t.ok / t.n < 0.6).slice(0, 3);
    const wrong = qs.filter(q => !good(q));
    let prev = null, shown = null;
    show(`<div class="sheet single stack">${head}
      <h2>Юуг давтах вэ</h2>
      <p>${weak.length ? 'Эхлээд эдгээрийг: <b>' + weak.map(t => t.g.type).join(', ') + '</b>.' : 'Сул хэсэг алга. Бүх төрөлд 60%-иас дээш байна.'}</p>
      <table><thead><tr><th>Асуултын төрөл</th><th>Хэсэг</th><th class="n">Зөв</th></tr></thead><tbody>${types.map(t => `<tr><td>${t.g.type}</td><td class="soft">${t.s.mn}</td><td class="n">${t.ok} / ${t.n}</td></tr>`).join('')}</tbody></table>
      <div class="row"><button class="btn" data-a="home">Эхлэл рүү буцах</button></div>
      <h2>${wrong.length ? `Алдсан асуултууд (${wrong.length})` : 'Бүгд зөв байна'}</h2>
      ${wrong.map(q => { const e = q.g !== prev ? extra(q.g, true) : ''; prev = q.g; const h = e + question(q, true, shown); shown = q.text; return h; }).join('')}</div>`, 'Дүн');
  }

  // ---------- events
  app.addEventListener('change', e => {
    const q = byId[e.target.name]; if (!q || !S || S.done || (q.ans && S.mode === 'exam')) return; // typed exam answers are saved by the input event
    const typed = e.target.value.trim(); if (!q.ans) S.ans[q.id] = +typed; else if (typed) S.ans[q.id] = typed; else delete S.ans[q.id];
    save(); armed = false; $('#ask').textContent = '';
    if (q.ans) setTimeout(() => $('#mk') && marks(), 200); else marks(); // a click on the answer sheet must survive leaving the text box
    if (S.mode === 'practice' && S.ans[q.id] !== undefined) {
      $(`#${q.id} .body`).innerHTML = options(q);
      say(good(q) ? 'Зөв' : 'Буруу. Зөв хариулт: ' + (q.ans ? q.ans[0] : q.roman ? ROMAN[q.ok] : T.tag(q.ok)));
    }
  });
  // keep typed answers even when the time runs out in the middle of a word
  app.addEventListener('input', e => { if (e.target.classList.contains('fill') && S && S.mode === 'exam') { const v = e.target.value.trim(); if (v) S.ans[e.target.name] = v; else delete S.ans[e.target.name]; save(); marks(); armed = false; $('#ask').textContent = ''; } });
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-a]'); if (!b) return;
    const q = byId[b.dataset.q];
    ({
      home, begin,
      exam: () => start('exam', X.sections.map((_, i) => i)),
      practice: () => start('practice', [+b.dataset.i]),
      resume: () => { S = load(); S.mode === 'exam' && !S.end ? intro() : paper(); },
      sound: () => speak(T.test, () => {}),
      prev: () => { S.g--; paper(); }, next: () => { S.g++; paper(); },
      go: () => { if (q.gi === S.g) $('#' + q.id).scrollIntoView(); else { S.g = q.gi; paper(q.id); } },
      play: () => play(q),
      finish: () => {
        const left = sec().qs.filter(x => S.ans[x.id] === undefined).length;
        if (left && !armed) { armed = true; $('#ask').textContent = `${left} асуултад хариулаагүй байна. Дуусгах бол дахин дарна уу.`; return; }
        nextSection();
      }
    })[b.dataset.a]();
  });
  $('#quit').addEventListener('click', home);
  addEventListener('pagehide', hush);
  document.title = 'Гүүр: ' + X.level + ' жишиг шалгалт';
  home();
  const direct = location.hash.match(/^#practice-(\d)-(\d)$/);
  const saved = load(); // never overwrite an unfinished timed exam
  if (direct && X.sections[+direct[1]] && !(saved && saved.mode === 'exam' && !saved.done)) { start('practice', [+direct[1]]); S.g = Math.min(+direct[2], sec().groups.length - 1); paper(); }
})();
