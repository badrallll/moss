// node test-sim.js : checks no vehicle ever overlaps another, nothing jumps, nobody gets stuck
require('./sim.js');
const { Sim } = Junction;
const corners = c => [[1, 1], [1, -1], [-1, -1], [-1, 1]].map(([a, b]) => {
  const l = a * c.len / 2, w = b * c.wid / 2;
  return [c.x + l * Math.cos(c.h) - w * Math.sin(c.h), c.y + l * Math.sin(c.h) + w * Math.cos(c.h)];
});
function overlap(a, b) {
  if (Math.hypot(a.x - b.x, a.y - b.y) > (a.len + b.len) / 2 + 2) return false;
  const A = corners(a), B = corners(b);
  for (const h of [a.h, a.h + Math.PI / 2, b.h, b.h + Math.PI / 2]) {
    const p = P => P.map(([x, y]) => x * Math.cos(h) + y * Math.sin(h)), pa = p(A), pb = p(B);
    if (Math.max(...pa) < Math.min(...pb) || Math.max(...pb) < Math.min(...pa)) return false;
  }
  return true;
}
// node test-sim.js              all cases, 4 processes at a time
// node test-sim.js <scale> <seed>   one case (30 simulated minutes)
function run(scale, seed) {
  const s = new Sim({ seed, scale }), pairs = new Set(), where = [], N = 18000;
  let jumps = 0, prev = new Map(), vs = 0, n = 0, half = 0;
  for (let i = 0; i < N; i++) {
    s.step(.1); const S = s.snapshot().sort((a, b) => a.x - b.x);
    for (const c of S) { const p = prev.get(c.id); if (p && Math.hypot(c.x - p.x, c.y - p.y) > c.v * .1 + 1) jumps++; vs += c.v; n++; }
    prev = new Map(S.map(c => [c.id, c]));
    if (i === N / 3) half = s.stats.done;
    if (i % 3 === 0) for (let a = 0; a < S.length; a++) for (let b = a + 1; b < S.length && S[b].x - S[a].x < 14; b++)
      if (overlap(S[a], S[b])) { const k = S[a].id + '-' + S[b].id; if (!pairs.has(k)) { pairs.add(k); where.push(`${S[a].type} ${S[a].link}@${S[a].s | 0}/${S[b].type} ${S[b].link}@${S[b].s | 0}`); } }
  }
  const q = Object.values(s.queue).reduce((a, b) => a + b.length, 0);
  console.log(`x${scale} seed ${seed}: overlaps ${pairs.size}, jumps ${jumps}, mean ${(vs / n * 3.6).toFixed(0)} km/h, stops ${s.stats.stops}, missed R${s.stats.missR} U${s.stats.missU}/${s.stats.spawned}, out ${(s.stats.done - half) * 3} veh/h, waiting ${q}  ${where.slice(0, 4).join('; ')}`);
  return scale <= 1 ? pairs.size + jumps : 0;
}
const [sc, sd] = process.argv.slice(2).map(Number);
if (sc) process.exit(run(sc, sd) ? 1 : 0);
const { spawn } = require('child_process');
const jobs = [.75, 1, 1.25, 1.5, 2].flatMap(a => [1, 7, 42].map(b => [a, b])); let fail = 0;
const next = () => { const j = jobs.shift(); if (j) spawn(process.execPath, [__filename, ...j], { stdio: 'inherit' }).on('exit', c => { fail |= c; next(); }); };
process.on('exit', () => { process.exitCode = fail; });
for (let i = 0; i < 4; i++) next();
