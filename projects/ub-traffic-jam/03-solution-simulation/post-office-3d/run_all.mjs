// Runs every fix many times and saves the numbers. Needs only node (no packages).
// The junction comes first: nothing = Central Post Office (J13); j16 = the south-east corner of the Square (results/j16, data/j16).
//   node run_all.mjs j16 fixes 12
//   node run_all.mjs fixes [runs]   every fix, same traffic for each (default 12 runs)   -> results/fixes.csv
//   node run_all.mjs bad [runs]     bad days: snow, ice, a crash, a shut exit (6 runs)       -> results/bad.csv
//   node run_all.mjs guess [runs]   the same fixes when my guesses are wrong (3 runs)     -> results/guess.csv
//   node run_all.mjs mix [runs]     all 128 mixes of the seven cheap fixes, short runs (2)   -> results/mix.csv
//   node run_all.mjs mixturn [runs] the same with the left turn from the east closed: 64 mixes  -> results/mixturn.csv
//   node run_all.mjs fixes 12 smart,cheap  only these fixes; the other rows of the file stay
//   node run_all.mjs start [seed]   the jam that the 3D page starts from                  -> data/start.json
// Each run: 500 s to fill the streets, then 1,800 s are measured (1,000 s for the mixes).
import { fork } from 'node:child_process'; import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url'; import { dirname, join } from 'node:path'; import { cpus } from 'node:os';
import { Sim } from './src/sim.js';
const arg = process.argv.slice(2), site = /^j\d+$/.test(arg[0]) ? arg.shift() : 'j13', own = site === 'j13' ? '' : site;
const { FIXES, BAD, GUESS, CHEAP, SITE, byId, combine, clash } = await import(own ? `./src/fixes_${own}.js` : './src/fixes.js');
const WARM = 500, TIME = 1800, here = dirname(fileURLToPath(import.meta.url));
const NUM = ['pcu', 'people', 'carPeople', 'busPeople', 'walkers', 'buses', 'lost', 'lostCar', 'lostBus', 'lostWalk', 'blocked', 'exitFull', 'knots', 'knotTime', 'hard', 'contacts', 'waiting', 'still', 'pushed', 'turned', 'last'];
if (arg[0] === 'child') process.on('message', j => { const s = new Sim(j.cfg, j.seed); s.run(WARM); s.resetStats(); s.run(j.time); const r = s.report(); process.send({ i: j.i, r }); });
else if (arg[0] === 'start') { // 15 minutes of today's traffic, saved; and four short runs of today, to compare a mix that is tested in the page
  const z = new Sim({}, +(arg[1] || 11)).run(900).save(), Q = [1, 2, 3, 4].map(seed => { const s = new Sim({}, seed); s.run(500); s.resetStats(); s.run(900); return s.report(); }); z.quick = { lost: Q.reduce((a, r) => a + r.lost, 0) / 4, people: Q.reduce((a, r) => a + r.people, 0) / 4 }; mkdirSync(join(here, 'data', own), { recursive: true }); writeFileSync(join(here, 'data', own, 'start.json'), JSON.stringify(z)); console.log(`${z.V.length} vehicles saved, today in four short runs: ${z.quick.lost.toFixed(2)} min lost per person`);
} else {
  const set = arg[0] || 'fixes', PACKS = SITE.packs, few = { snow: ['clear', ...PACKS], ice: ['clear', ...PACKS], crash3: SITE.crash3 }, runs = +(arg[1] || { fixes: 12, bad: 6, guess: 3, mix: 2, mixturn: 2 }[set]), only = arg[2]?.split(','), time = set.startsWith('mix') ? 1000 : TIME, every = [], W = Math.max(1, Math.min(5, cpus().length - 1));
  const add = (day, id, cfg) => { for (let seed = 1; seed <= runs; seed++) every.push({ day, id, seed, cfg, time }); };
  if (set === 'fixes') for (const f of FIXES) add('normal', f.id, f.cfg); if (set === 'bad') for (const b of BAD) for (const id of ['today', ...(few[b.id] || [...CHEAP, ...PACKS])]) add(b.id, id, { ...byId[id].cfg, ...b.cfg(byId[id].cfg) });
  if (set === 'guess') for (const g of GUESS) for (const id of ['today', ...SITE.compare]) { const k = SITE.gate, c = { ...g.cfg, ...byId[id].cfg }, e = c.gate && c.gate[k]; if (g.cfg.dwell && byId[id].cfg.dwell) c.dwell = g.cfg.dwell.map(x => x / 2); // boarding through all doors halves the time, whatever it is today
     if (g.cfg.gate && e.C !== undefined && byId[id].cfg.gate) c.gate = { [k]: { ...e, g: Math.round(e.C * g.cfg.gate[k].g / g.cfg.gate[k].C) } }; add(g.id, id, c); } // a matched next signal keeps the share of green that this guess gives it
  if (set.startsWith('mix')) { const first = set === 'mixturn' ? SITE.turn : [], C = CHEAP.filter(a => !first.some(b => clash(a, b))); for (let m = 0; m < 2 ** C.length; m++) { const ids = [...first, ...C.filter((_, i) => m >> i & 1)]; add('mix', ids.join('+') || 'today', combine(ids)); } }
  const jobs = every.filter(j => !only || only.includes(j.id)); jobs.forEach((j, i) => { j.i = i; });
  mkdirSync(join(here, 'results', own), { recursive: true }); const file = join(here, 'results', own, set + '.csv'), old = new Map(only && existsSync(file) ? readFileSync(file, 'utf8').trim().split('\n').slice(1).map(l => [l.split(',', 3).join(), l]) : []); const R = []; let next = 0, done = 0; const t0 = Date.now();
  const save = last => { const row = j => { const r = R[j.i]; return [j.day, j.id, j.seed, ...NUM.map(k => +r[k].toFixed(3)), ...['W', 'E', 'N', 'S'].map(k => +r.queue[k].toFixed(1))].join(','); }; writeFileSync(file, ['day,fix,run,' + NUM.join(',') + ',queueW,queueE,queueN,queueS', ...every.map(j => R[j.i] ? row(j) : old.get([j.day, j.id, j.seed].join())).filter(Boolean)].join('\n') + '\n'); if (last) { console.log(`${jobs.length} runs saved in ${file} after ${Math.round((Date.now() - t0) / 60000)} min`); process.exit(); } };
  for (let w = 0; w < Math.min(W, jobs.length); w++) { const p = fork(fileURLToPath(import.meta.url), [site, 'child']), go = () => { if (next < jobs.length) p.send(jobs[next++]); else p.kill(); }; p.on('message', m => { R[m.i] = m.r; done++; if (done % 25 === 0) { console.log(`${done} of ${jobs.length}, ${Math.round((Date.now() - t0) / 60000)} min`); save(); } if (done === jobs.length) save(true); else go(); }); go(); }
}
