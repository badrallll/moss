'use strict';
// Adds pinyin to Chinese text from the word list in data/hsk1-words.js (longest word first).
window.pinyin = text => {
  const W = window.ZH_WORDS, out = []; let i = 0;
  while (i < text.length) {
    let n = Math.min(5, text.length - i);
    while (n > 1 && !W[text.slice(i, i + n)]) n--;
    const w = text.slice(i, i + n); i += n;
    if (W[w]) out.push(' ' + W[w]); else if (/[，。？！：、★（）]/.test(w)) out.push({ '，': ',', '。': '.', '？': '?', '！': '!', '：': ':', '、': ',', '（': ' (', '）': ')', '★': '★' }[w]); else out.push(w);
  }
  return out.join('').replace(/\( /g, '(').trim();
};
