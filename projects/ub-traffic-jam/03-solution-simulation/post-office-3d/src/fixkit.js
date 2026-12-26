// Shared by the fixes of the other corners: turns a list of fixes into everything that the page and the run script need.
import { TODAY } from './sim.js';

export function makeFixes({ fixes, cheap, shut, guess, site }) {
  const FIXES = fixes, byId = Object.fromEntries(FIXES.map(f => [f.id, f])), CHEAP = cheap;
  const lasts = P => P.reduce((a, p) => a + p.g + TODAY.yellow + TODAY.allRed, 0);
  function combine(ids) { // settings for several fixes at once; a matched next signal gets the length of our cycle
    const c = {}; for (const id of ids) Object.assign(c, byId[id].cfg); if (ids.includes('wave')) { const C = lasts(c.plan || TODAY.plan), w = byId.wave.cfg.gate, k = Object.keys(w)[0], g = w[k]; c.gate = { ...w, [k]: { C, g: Math.round(C * g.g / g.C), o: C - (g.C - g.o) } }; } return c;
  }
  for (const f of FIXES) if (f.parts) f.cfg = combine(f.parts);
  const clash = (a, b) => a !== b && !!byId[a].group && byId[a].group === byId[b].group; // these two cannot be used together
  const movedCars = cfg => { let n = 0; for (const mv in TODAY.flows) { const car = TODAY.flows[mv] - 2 * (TODAY.bus[mv] || 0); if ((cfg.noTurn || []).includes(mv)) n += car; else if (cfg.flows) n += TODAY.flows[mv] - cfg.flows[mv]; } return Math.round(n * (cfg.cars ?? 1)); }; // cars per hour that go somewhere else
  const BAD = [
    { id: 'snow', mn: 'Цастай зам', en: 'Snow on the road', cfg: () => ({ mu: .3 }) }, { id: 'ice', mn: 'Мөстэй зам', en: 'Ice on the road', cfg: () => ({ mu: .15 }) },
    { id: 'crash', mn: 'Голд осол гарч 15 минут зогсоно', en: 'A crash in the middle stays for 15 minutes', cfg: () => ({ events: [{ t: 700, kind: 'crash', len: 900 }] }) },
    { id: 'crash3', mn: 'Голд осол гарч 3 минутын дараа холдоно', en: 'A crash in the middle, gone after 3 minutes', cfg: () => ({ events: [{ t: 700, kind: 'crash', len: 180 }] }) },
    { id: 'shut', mn: shut.mn, en: shut.en, cfg: c => ({ events: [{ t: 700, kind: 'set', cfg: { gate: { ...(c.gate || TODAY.gate), [shut.to]: { C: 180, g: 0, o: 0 } } } }, { t: 1300, kind: 'set', cfg: { gate: c.gate || TODAY.gate } }] }) }];
  const scale = (k, list) => ({ flows: Object.fromEntries(Object.entries(TODAY.flows).map(([m, n]) => [m, Math.round(list.includes(m) ? n * k : n)])) }), buses = k => ({ bus: Object.fromEntries(Object.entries(TODAY.bus).map(([m, n]) => [m, n * k])) });
  const GUESS = [{ id: 'base', en: 'As assumed', cfg: {} }, { id: 'demand-', en: '10% fewer cars', cfg: { demand: .9 } }, { id: 'demand+', en: '10% more cars', cfg: { demand: 1.1 } }, { id: 'obey-', en: 'Nobody keeps the middle clear today', cfg: { obey: 0 } }, { id: 'obey+', en: '60% keep the middle clear today', cfg: { obey: .6 } },
    { id: 'walk-', en: '300 people an hour on each crossing', cfg: { walkers: 300 } }, { id: 'walk+', en: '1,200 people an hour on each crossing', cfg: { walkers: 1200 } }, ...guess({ scale, buses })];
  return { FIXES, byId, CHEAP, combine, clash, movedCars, BAD, GUESS, SITE: { gate: shut.to, packs: [], crash3: ['clear'], compare: [], turn: [], ...site } };
}
