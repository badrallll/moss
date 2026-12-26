/* Renders index.html to an MP4 with headless Chrome.
   node render-video.js out.mp4                  whole film
   node render-video.js out-dir 0 200 900 ...    only these frames, as JPG (for checking)
   LOOKS='[[[x,y,z],[tx,ty,tz]],...]' tries camera positions on the first frame given.
   PAGE=../square-3d/index.html renders another page with the same film interface.
   ARGS='&lang=en' adds to the page address; CRF=23 makes a smaller file (default 19).
   Needs Chrome, and ffmpeg (FFMPEG=/path, or on PATH). WORKERS=n sets parallel Chrome tabs. */
const { spawn, execFileSync } = require('child_process'), fs = require('fs'), os = require('os'), path = require('path');
const [out, ...only] = process.argv.slice(2);
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'junction-'));
const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${tmp}/profile`, '--no-first-run', '--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const wsUrl = new Promise((ok, no) => { let b = ''; chrome.stderr.on('data', d => { b += d; const m = b.match(/ws:\/\/\S+/); if (m) ok(m[0]); }); setTimeout(() => no(new Error('Chrome did not start: ' + b)), 20000); });
async function tab(port) {
  const t = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json();
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const wait = new Map();
  const send = (method, params = {}) => new Promise((ok, no) => { wait.set(++id, [ok, no]); ws.send(JSON.stringify({ id, method, params })); });
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { const [ok, no] = wait.get(m.id); wait.delete(m.id); m.error ? no(new Error(m.error.message)) : ok(m.result); } else if (m.method === 'Runtime.exceptionThrown') console.error('PAGE:', m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); else if (m.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(m.params.type)) console.error('PAGE:', m.params.args.map(a => a.value).join(' ')); };
  const run = async x => { const r = await send('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value; };
  await send('Runtime.enable'); await send('Page.navigate', { url: 'file://' + path.resolve(process.env.PAGE || path.join(__dirname, 'index.html')) + '?capture' + (process.env.ARGS || '') });
  for (let i = 0; !(await run('!!window.ready').catch(() => false)); i++) { if (i > 150) throw new Error('page did not load'); await new Promise(r => setTimeout(r, 200)); }
  return run;
}
(async () => {
  const port = new URL(await wsUrl).port, t0 = Date.now();
  const n = only.length ? 1 : +(process.env.WORKERS || 3), tabs = await Promise.all(Array.from({ length: n }, () => tab(port)));
  const info = await tabs[0]('({length: film.length, seg: film.seg, fps: film.fps})'); console.log(JSON.stringify(info));
  if (only.length) {
    fs.mkdirSync(out, { recursive: true });
    if (process.env.LOOKS) { for (const [i, l] of JSON.parse(process.env.LOOKS).entries()) { await tabs[0](`film.look(${JSON.stringify(l)})`); fs.writeFileSync(path.join(out, `look${i}.jpg`), Buffer.from(await tabs[0](`film.frame(${+only[0]})`), 'base64')); } }
    else for (const f of only) fs.writeFileSync(path.join(out, `f${f.padStart(4, '0')}.jpg`), Buffer.from(await tabs[0](`film.frame(${+f})`), 'base64'));
  } else {
    const ff = spawn(process.env.FFMPEG || 'ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', info.fps, '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', process.env.CRF || '19', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = 0; f < info.length; f += n) {   // each tab draws one frame; written in order
      const got = await Promise.all(tabs.map((run, k) => f + k < info.length ? run(`film.frame(${f + k})`) : null));
      for (const g of got) if (g && !ff.stdin.write(Buffer.from(g, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end(); const code = await new Promise(r => ff.on('close', r)); if (code) throw new Error('ffmpeg failed');
  }
  console.log(`done in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
})().catch(e => { console.error(e); process.exitCode = 1; }).finally(() => { chrome.kill(); chrome.on('exit', () => fs.rmSync(tmp, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 })); });
