'use strict';
(() => {
  const G = window.KANJI, P = window.STROKES, V = window.GuurVoice, ZH = window.LANG === 'zh', KEY = ZH ? 'guur-hanzi' : 'guur-kanji', DAY = 86400000, GAP = [0, 1, 3, 7, 14, 30];
  const $ = s => document.querySelector(s), app = $('#app'), all = G.flatMap(g => g.items), by = Object.fromEntries(all.map(x => [x.k, x]));
  let st = {}, deck = [], pos = 0, quiz = null, sure = false;
  try { st = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { /* first visit */ }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch { /* private window */ } };
  const today = () => new Date().setHours(0, 0, 0, 0);
  const due = () => all.filter(x => st[x.k] && st[x.k].due <= today());
  const mix = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const show = h => { V.stop(); app.innerHTML = h; scrollTo(0, 0); };
  const hear = (t, label = 'Сонсох') => `<button class="btn alt small" data-say="${t}">▶ ${label}</button>`;
  const level = k => !st[k] ? '' : st[k].box >= 4 ? 'known' : 'started';

  function home() {
    deck = []; quiz = null; sure = false; const d = due().length, n = all.filter(x => level(x.k) === 'known').length, s = all.filter(x => st[x.k]).length;
    show(`<div class="sheet single stack kwide"><h1>Ханз сурах</h1>
      <p>${ZH ? `HSK 1 түвшний албан ёсны ${all.length} ханз.` : `${window.LEVEL.toUpperCase()} түвшинд түгээмэл ${all.length} ханз.`} Үзсэн: ${s}. Сайн тогтоосон: ${n}.</p>
      <div class="note row"><span>${d ? `Өнөөдөр давтах ханз: <b>${d}</b>` : s ? 'Өнөөдрийн давталт дууссан.' : 'Эхний бүлгээс эхлээрэй. Дараа нь давтах өдрийг нь бид сануулна.'}</span>${d ? '<button class="btn" data-a="review">Давтах</button>' : ''}</div>
      ${G.map((g, i) => `<section class="kgroup"><div class="row"><h2>${g.name}</h2><button class="btn small" data-a="learn" data-i="${i}">Сурах</button><button class="btn alt small" data-a="test" data-i="${i}">Шалгах</button></div>
        <div class="kgrid">${g.items.map((x, j) => `<button class="kcell ${level(x.k)}" data-a="open" data-i="${i}" data-j="${j}"><b lang="${ZH ? 'zh-CN' : 'ja'}">${x.k}</b><span>${x.mn}</span></button>`).join('')}</div></section>`).join('')}
      <p class="soft"><span class="dot started"></span> сурч байгаа <span class="dot known"></span> сайн тогтоосон</p>
      <p><button class="link" data-a="reset">Ахицаа устгах</button> <span id="ask" class="warn" role="alert"></span></p>
      <p class="soft">Ноорог: утга, уншлага, санах аргыг хянагч шалгаагүй. ${ZH ? 'Ханз, пиньиний жагсаалт HSK-ийн албан ёсны хөтөлбөрөөс. Зурлагын дараалал: <a href="https://github.com/skishore/makemeahanzi">Make Me a Hanzi</a>, Arphic Public License.' : 'JLPT албан ёсны ханзны жагсаалт гаргадаггүй. Зурлагын дараалал: <a href="https://kanjivg.tagaini.net">KanjiVG</a>, Ulrich Apel, CC BY-SA 3.0.'}</p></div>`);
  }
  const svg = (k, c) => `<svg class="${c}" viewBox="0 0 109 109" aria-hidden="true">${P[k].map((d, i) => `<path pathLength="1" style="animation-delay:${(i * 0.55).toFixed(2)}s" d="${d}"/>`).join('')}</svg>`;
  function card() {
    const x = deck[pos], last = pos === deck.length - 1;
    show(`<div class="sheet single stack kwide"><div class="row"><span class="soft">${pos + 1} / ${deck.length}</span><button class="link" data-a="home">Бүх ханз</button></div>
      <div class="kcard"><div><div class="kbox" id="demo">${svg(x.k, 'ghost')}${svg(x.k, 'draw')}</div><p class="row"><span class="soft">${P[x.k].length} зурлага</span><button class="btn alt small" data-a="replay">Дахин үзэх</button></p></div>
      <div class="stack"><h1><span class="jp" lang="${ZH ? 'zh-CN' : 'ja'}">${x.k}</span> ${x.mn}</h1>
        <table><tbody>${ZH ? `<tr><th>Пиньинь</th><td>${x.kun}</td></tr>` : `<tr><th>Япон уншлага</th><td class="jp">${x.kun}</td></tr><tr><th>Хятад гаралтай уншлага</th><td class="jp">${x.on}</td></tr>`}</tbody></table>
        ${x.hint ? `<p><b>Санах арга:</b> ${x.hint}</p>` : ''}</div></div>
      <h2>Үгээр нь сур</h2>${x.words.map(w => `<div class="row kword"><span class="line" lang="${ZH ? 'zh-CN' : 'ja'}">${w[0]}</span><span class="kana">${w[1]}</span><span>${w[2]}</span>${hear(w[0])}</div>`).join('')}
      <h2>Өөрөө бич</h2><p>Бүдэг ханзан дээр хулгана эсвэл хуруугаараа дагуулж зур. Дарааллыг дээрх хөдөлгөөнөөс хар.</p>
      <div class="kbox write">${svg(x.k, 'ghost')}<canvas id="pad" width="440" height="440" aria-label="${x.k} ханзыг зурах талбай"></canvas></div>
      <div class="row"><button class="btn alt small" data-a="wipe">Арилгах</button><button class="btn alt small" data-a="hide">Загварыг нуух</button></div>
      <div class="foot"><button class="btn alt" data-a="prev" ${pos ? '' : 'disabled'}>Өмнөх</button>${last ? '<button class="btn" data-a="done">Шалгах</button>' : '<button class="btn" data-a="next">Дараах</button>'}</div></div>`);
    pad();
  }
  function pad() {
    const c = $('#pad'), g = c.getContext('2d'); let on = false;
    g.lineWidth = 17; g.lineCap = g.lineJoin = 'round'; g.strokeStyle = '#1b2436';
    const at = e => { const r = c.getBoundingClientRect(); return [(e.clientX - r.left) * c.width / r.width, (e.clientY - r.top) * c.height / r.height]; };
    c.onpointerdown = e => { on = true; c.setPointerCapture?.(e.pointerId); g.beginPath(); g.moveTo(...at(e)); };
    c.onpointermove = e => { if (on) { g.lineTo(...at(e)); g.stroke(); } };
    c.onpointerup = c.onpointercancel = () => { on = false; };
  }

  // Quiz: each kanji is asked twice, once for its meaning and once for a word's reading.
  function begin(items) {
    const qs = [...mix(items).map(x => ({ x, kind: 'mean' })), ...mix(items).map(x => ({ x, kind: 'read', w: x.words[Math.floor(Math.random() * x.words.length)] }))];
    quiz = { items, qs, i: 0, bad: new Set() }; ask();
  }
  function choices(q) {
    const right = q.kind === 'mean' ? q.x.mn : q.w[1], pool = q.kind === 'mean' ? all.map(x => x.mn) : all.flatMap(x => x.words.map(w => w[1]));
    const near = s => q.kind === 'mean' ? 0 : Math.abs(s.length - right.length);
    return mix([right, ...mix([...new Set(pool)].filter(s => s !== right)).sort((a, b) => near(a) - near(b)).slice(0, 3)]);
  }
  function ask() {
    const q = quiz.qs[quiz.i]; q.o = choices(q); q.right = q.kind === 'mean' ? q.x.mn : q.w[1];
    show(`<div class="sheet single stack"><p class="soft">Асуулт ${quiz.i + 1} / ${quiz.qs.length}</p>
      <p>${q.kind === 'mean' ? 'Энэ ханз ямар утгатай вэ?' : 'Энэ үгийг яаж унших вэ?'}</p><p class="kbig" lang="${ZH ? 'zh-CN' : 'ja'}">${q.kind === 'mean' ? q.x.k : q.w[0]}</p>
      <div class="kopts">${q.o.map((o, i) => `<button class="btn alt" data-a="pick" data-i="${i}">${o}</button>`).join('')}</div>
      <div id="fb" class="stack" aria-live="polite"></div><p><button class="link" data-a="home">Гарах</button></p></div>`);
  }
  function pick(i) {
    const q = quiz.qs[quiz.i], ok = q.o[i] === q.right; if (!ok) quiz.bad.add(q.x.k);
    document.querySelectorAll('.kopts button').forEach((b, j) => { b.disabled = true; if (q.o[j] === q.right) b.classList.add('right'); else if (j === i) b.classList.add('wrong'); });
    $('#fb').innerHTML = `<p><b class="${ok ? 'pass' : 'fail'}">${ok ? 'Зөв' : 'Буруу'}</b>. ${q.x.k}: ${q.x.mn}. ${q.x.hint}</p>${q.w ? `<p>${q.w[0]} (${q.w[1]}): ${q.w[2]}</p>` : ''}<div class="row">${hear((q.w || q.x.words[0])[0])}<button class="btn" data-a="on">Дараах</button></div>`;
    $('[data-a="on"]').focus();
  }
  function finish() {
    for (const { k } of quiz.items) {
      const box = quiz.bad.has(k) ? 1 : Math.min(5, (st[k]?.box || 0) + 1);
      const d = new Date(today()); d.setDate(d.getDate() + GAP[box]); st[k] = { box, due: d.getTime() };
    }
    save(); const bad = quiz.items.filter(x => quiz.bad.has(x.k));
    show(`<div class="sheet single stack"><h1>${quiz.items.length - bad.length} / ${quiz.items.length} ханзыг алдаагүй</h1>
      <p>${bad.length ? 'Алдсан ханзуудыг маргааш дахин асууна.' : 'Дараагийн давталтын өдөр улам холдоно.'}</p>
      ${bad.length ? `<div class="kgrid">${bad.map(x => `<div class="kcell"><b lang="${ZH ? 'zh-CN' : 'ja'}">${x.k}</b><span>${x.mn}</span></div>`).join('')}</div><button class="btn" data-a="relearn">Алдсанаа дахин үзэх</button>` : ''}
      <p><button class="btn alt" data-a="home">Бүх ханз</button></p></div>`);
  }
  app.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.say) return V.speak([['F', b.dataset.say]]);
    const i = +b.dataset.i, a = b.dataset.a; if (a !== 'reset') sure = false;
    ({
      home, review: () => begin(mix(due()).slice(0, 15)), learn: () => { deck = G[i].items; pos = 0; card(); }, test: () => begin(G[i].items),
      open: () => { deck = G[i].items; pos = +b.dataset.j; card(); }, prev: () => { pos--; card(); }, next: () => { pos++; card(); }, done: () => begin(deck),
      replay: () => { const x = deck[pos]; $('#demo').innerHTML = svg(x.k, 'ghost') + svg(x.k, 'draw'); },
      wipe: () => { const c = $('#pad'); c.getContext('2d').clearRect(0, 0, c.width, c.height); },
      hide: () => { const h = $('.write').classList.toggle('blank'); b.textContent = h ? 'Загварыг харуулах' : 'Загварыг нуух'; },
      pick: () => pick(i), on: () => { ++quiz.i < quiz.qs.length ? ask() : finish(); }, relearn: () => { deck = quiz.items.filter(x => quiz.bad.has(x.k)); pos = 0; card(); },
      reset: () => { if (!sure) { sure = true; $('#ask').textContent = window.LEVEL.toUpperCase() + ' ханзны ахиц устана. Дахин дарж баталгаажуулна уу.'; return; } sure = false; all.forEach(x => delete st[x.k]); save(); home(); }
    })[a]?.();
  });
  addEventListener('pagehide', V.stop);
  home();
})();
