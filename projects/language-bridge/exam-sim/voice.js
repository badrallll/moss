'use strict';
// Speaks Japanese, Chinese or English with voices on the computer. Offline voices come first, so text stays on the device when possible.
window.GuurVoice = (() => {
  const LANG = window.LANG || 'ja';
  const C = {
    ja: { code: 'ja-JP', is: /^ja/i, name: 'япон', M: /otoya|hattori|reed|eddy|keita|ichiro/i, F: /kyoko|o-ren|nanami|haruka/i, T: /kyoko/i, rate: 0.88 },
    zh: { code: 'zh-CN', is: /^(zh[-_]cn|cmn)/i, name: 'хятад', M: /li-?mu|yunxi|yunyang|kangkang|reed|eddy|rocko/i, F: /tingting|ting-ting|yu-?shu|xiaoxiao|huihui|yaoyao|google/i, T: /tingting/i, rate: 0.8 },
    en: { code: 'en-GB', is: /^en/i, name: 'англи', M: /daniel|oliver|arthur|george|ryan|google uk english male|lee|alex|david/i, F: /kate|serena|martha|hazel|sonia|libby|google uk english female|samantha|zira/i, T: /karen|moira|tessa|catherine|susan/i, rate: 0.95 }
  }[LANG];
  const synth = window.speechSynthesis; let voices = [], run = 0, keep = []; const subs = [];
  const read = () => {
    const mine = synth ? synth.getVoices().filter(v => C.is.test(v.lang)) : [], local = mine.filter(v => v.localService);
    voices = local.length ? local : mine; subs.forEach(f => f());
  };
  if (synth) { read(); synth.addEventListener('voiceschanged', read); }
  // names are listed best first; the system's own order is random
  const named = re => { for (const n of re.source.split('|')) { const v = voices.find(x => new RegExp('\\b' + n, 'i').test(x.name)); if (v) return v; } };
  function pick(who) {
    const male = named(C.M), female = named(C.F) || voices[0];
    if (who === 'M') return { v: male || female, pitch: male ? 1 : 0.7 };
    if (who === 'T') { const t = named(C.T); return { v: t || female, pitch: t && t !== female ? 1 : 0.85 }; }
    return { v: female, pitch: LANG === 'en' ? 1 : who === 'N' ? 0.95 : 1.1 };
  }
  function stop() { run++; if (synth) synth.cancel(); }
  function speak(lines, done = () => {}, rate = C.rate) {
    stop(); const me = run; keep = []; let i = 0;
    const next = () => {
      if (me !== run) return;
      if (i >= lines.length) return done(true);
      const [who, text] = lines[i++], u = new SpeechSynthesisUtterance(text), v = pick(who);
      u.lang = C.code; u.voice = v.v || null; u.pitch = v.pitch; u.rate = rate;
      u.onend = () => setTimeout(next, 550);
      u.onerror = () => { if (me === run) { run++; done(false); } };
      keep.push(u); synth.speak(u);
    };
    setTimeout(next, 120);
  }
  const ready = () => voices.length > 0;
  const note = () => ready() ? '' : `<p class="warn">Энэ компьютерт ${C.name} хоолой олдсонгүй, тиймээс дуу гарахгүй. macOS: System Settings → Accessibility → Spoken Content хэсгээс ${C.name} хоолой нэмнэ үү.</p>`;
  return { speak, stop, ready, note, onchange: f => subs.push(f) };
})();
