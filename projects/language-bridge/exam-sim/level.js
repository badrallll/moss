'use strict';
// Chooses the language and level for the page. Load after the data files and before the page script.
(() => {
  const LANGS = { ja: ['n5', 'n4', 'n3'], zh: ['hsk1'], en: ['ielts'] }, ALL = Object.values(LANGS).flat();
  const NAV = {
    ja: [['index.html', 'Шалгалт'], ['kanji.html', 'Ханз'], ['notes.html', 'Дэвтэр'], ['guide.html', 'Заавар'], ['interview.html', 'Визийн ярилцлага']],
    zh: [['index.html', 'Шалгалт'], ['kanji.html', 'Ханз'], ['notes.html', 'Дэвтэр'], ['guide.html', 'Заавар']],
    en: [['index.html', 'Шалгалт'], ['write.html', 'Бичих, ярих'], ['notes.html', 'Дэвтэр'], ['guide.html', 'Заавар']]
  };
  const page = location.pathname.split('/').pop() || 'index.html', langOf = l => Object.keys(LANGS).find(k => LANGS[k].includes(l));
  const fits = l => ALL.includes(l) && NAV[langOf(l)].some(n => n[0] === page); // for example, English has no kanji page
  let old = null; try { old = localStorage.getItem('guur-level'); } catch { /* private window */ }
  const L = [new URLSearchParams(location.search).get('level'), old, ...ALL].find(fits), lang = langOf(L);
  try { localStorage.setItem('guur-level', L); } catch { /* private window */ }
  window.LEVEL = L; window.LANG = lang; document.documentElement.dataset.lang = lang;
  if (window.EXAMS) window.EXAM = window.EXAMS[L];
  if (window.GUIDES) window.GUIDE = window.GUIDES[L];
  if (window.KANJIS) window.KANJI = window.KANJIS[L].map(([name, rows]) => ({ name, items: rows.trim().split('\n').map(r => {
    const [k, kun, on, mn, w, hint] = r.split('|');
    return { k, kun, on, mn, hint, words: w.split(';').map(x => x.split(':')) };
  }) }));
  const switcher = LANGS[lang].length > 1 && (window.EXAMS || window.KANJIS || page === 'notes.html');
  document.getElementById('nav').innerHTML = (switcher ? `<span class="lv">${LANGS[lang].map(l => `<a href="?level=${l}" ${l === L ? 'aria-current="true"' : ''}>${l.toUpperCase()}</a>`).join('')}</span>` : '')
    + NAV[lang].map(([h, t]) => `<a href="${h}?level=${L}" ${h === page ? 'aria-current="page"' : ''}>${t}</a>`).join('');
})();
