// Traffic engine with solid vehicles, for the Central Post Office junction (J13).
// Every vehicle has its true size and mass. Tyres have a grip limit, bodies cannot pass through each other,
// and drivers react to whatever solid thing is in their way. The same file runs in the 3D page and in node.
import * as J13 from './map.js';

let M = J13; // the junction that is simulated: its map, its rules (bus lanes, stops) and its traffic of today
export const useSite = s => { M = s; Object.assign(TODAY, s.TODAY); };

export const G = 9.81, DT = .05;
export const GRIP = { dry: .8, wet: .55, snow: .3, ice: .15 }; // tyre-road friction
const clamp = (x, a, b) => x < a ? a : x > b ? b : x, RANK = { S: 3, R: 2, L: 1 };

/* ---------- vehicles: true sizes (m, kg) ---------- */
// L length, W width, H height, m mass with people, wb wheelbase, fo front overhang, D turning circle kerb to kerb, a pull-away (m/s2)
export const TYPES = {
  prius: { L: 4.46, W: 1.745, H: 1.49, m: 1520, wb: 2.7, fo: .925, D: 10.4, a: 2, front: .6, h: .55, drive: 'F', share: .42 },
  aqua: { L: 3.995, W: 1.695, H: 1.445, m: 1210, wb: 2.55, fo: .8, D: 9.6, a: 2, front: .61, h: .54, drive: 'F', share: .13 },
  cross: { L: 4.72, W: 1.835, H: 1.69, m: 1790, wb: 2.66, fo: .95, D: 11.4, a: 2, front: .58, h: .62, drive: '4', share: .2 },
  cruiser: { L: 4.95, W: 1.98, H: 1.88, m: 2740, wb: 2.85, fo: .9, D: 11.8, a: 1.9, front: .52, h: .75, drive: '4', share: .13 },
  van: { L: 4.87, W: 1.83, H: 1.89, m: 2050, wb: 2.95, fo: .95, D: 11.4, a: 1.8, front: .57, h: .7, drive: 'F', share: .12 },
  bus: { L: 12, W: 2.55, H: 3.2, m: 14000, wb: 5.9, fo: 2.7, D: 21.5, a: 1.1, front: .38, h: 1.15, drive: 'R', share: 0 },
};
for (const k in TYPES) { const t = TYPES[k]; t.key = k; t.ro = t.L - t.wb - t.fo; t.tw = t.W - .22; t.mid = (t.wb + t.fo - t.ro) / 2; t.b = t.front * t.wb; t.af = t.wb - t.b; t.I = t.m * (t.L ** 2 + t.W ** 2) / 12;
  t.dmax = Math.atan(t.wb / (Math.sqrt((t.D / 2) ** 2 - t.wb ** 2) - t.tw / 2)); t.R = Math.hypot(t.L, t.W) / 2;
  const n = t.L > 8 ? 5 : 3, r = t.W / 2; t.disc = Array.from({ length: n }, (_, i) => t.mid + (t.L / 2 - r) * (1 - 2 * i / (n - 1))); t.r = r; } // discs along the body: how other drivers see it

/* ---------- today's settings ---------- */
export const TODAY = {
  mu: GRIP.dry, demand: 1, cars: 1,
  flows: { WE: 1450, WS: 170, ES: 900, EW: 700, EN: 110, SW: 360, SN: 640, SE: 100, NE: 220, NS: 780, NW: 120 }, // PCU per hour (car 1, bus 2)
  bus: { WE: 100, EW: 100, NS: 25, SN: 25 }, // buses per hour, inside the flows above
  perCar: 1.83, perBus: 39.46, walkers: 600, // people per vehicle (JICA 2013); walkers per hour on each crossing
  yellow: 3, allRed: 2,
  plan: [
    { g: 45, mv: ['WE', 'WS', 'EW', 'EN'], walk: ['N', 'S'], wg: 40 }, { g: 45, mv: ['EW', 'EN', 'ES'] },
    { g: 35, mv: ['SN', 'SW', 'SE'], walk: ['E'], wg: 32 }, { g: 35, mv: ['NS', 'NE', 'NW'], walk: ['W'], wg: 34 }],
  obey: .3, yieldWalk: .7, cheats: .15, // share of drivers who keep the box clear, let walkers go first, drive in the bus lane
  busLaneFull: false, busFirst: 0, dwell: [30, 8], stopWB: [90, 49], stopEB: [57, 98], // stop zones: [back, front] distance from the stop line (WB) or from the exit (EB)
  gate: { E: { C: 180, g: 75, o: 90 } }, // next signal downstream (J16) for the east exit: cycle, green, and how far it is out of step
  police: 40, // seconds a knot in the middle lasts before the officer (or the drivers together) starts to sort it out; 0 = never
  smart: false, southExit3: false, under: false, freeRight: false, noTurn: [], events: [],
};


export function rng(a) { a |= 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const gauss = r => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(6.283185 * r());

const apart = (dx, dy, c, s, a, b, C, S, A, B) => { // free space between two boxes (separating axes): a, b half sizes of the first, A, B of the second
  const k = Math.abs(c * C + s * S), l = Math.abs(c * S - s * C); return Math.max(Math.abs(dx * c + dy * s) - a - A * k - B * l, Math.abs(dy * c - dx * s) - b - A * l - B * k, Math.abs(dx * C + dy * S) - A - a * k - b * l, Math.abs(dy * C - dx * S) - B - a * l - b * k); };
const HC = 20, HX = 280, HY = 220, HW = 28, HH = 24; // neighbour grid
const FAR = TYPES.bus.R + 1.2; // nobody's body reaches further from its centre (and moves less than 1.2 m in a step)
const within = (x, y, P) => { let r = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > y) !== (P[j][1] > y) && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) r = !r; return r; };
export const solids = (walls, posts, people = []) => ({ posts, people, walls: walls.map(p => ({ p, x0: Math.min(...p.map(q => q[0])), x1: Math.max(...p.map(q => q[0])), y0: Math.min(...p.map(q => q[1])), y1: Math.max(...p.map(q => q[1])) })) }); // outlines of buildings; posts and trees [x, y, radius]; people standing beside the road
export class Sim {
  constructor(cfg = {}, seed = 1) {
    this.cfg = { ...TODAY, ...cfg }; const c = this.cfg; this.seed = seed; this.t = 0; this.n = 0; this.V = []; this.nextId = 1; this.walkers = []; this.contacts = []; this.log = [];
    this.tracks = M.buildTracks(c); this.cross = M.crossings(c.southExit3); this.byMove = {}; for (const id in this.tracks) { const t = this.tracks[id]; (this.byMove[t.mv] ||= []).push(t); this.speedMap(t); }
    this.head = new Int32Array(HW * HH); this.next = []; this.wait = {}; this.nIn = {}; for (const id in this.tracks) { const t = this.tracks[id]; t.entry = t.from + ':' + Math.round(t.path.x[0]) + ',' + Math.round(t.path.y[0]); this.wait[t.entry] ||= []; this.nIn[t.a] = 0; }
    this.signal = { i: 0, tp: 0, end: c.plan[0].g }; this.arrivals = []; let q = 0;
    for (const mv in c.flows) { const b = c.bus[mv] || 0, pcu = c.flows[mv] * c.demand; for (const [kind, rate] of [['car', Math.max(0, pcu - 2 * b)], ['bus', b]]) { q++; if (rate > 0 && !c.noTurn.includes(mv)) { const r = rng(seed * 7919 + q * 104729), a = { mv, kind, rate, r, t: 0 }; a.t = this.gap(a) * r(); this.arrivals.push(a); } } }
    this.pedR = rng(seed * 31 + 5); this.R = rng(seed * 101 + 17); this.pedT = {}; for (const k in M.RULES.walk) this.pedT[k] = -Math.log(1 - this.pedR()) * 3600 / Math.max(1e-6, c.walkers);
    this.S = null; this.resetStats(); this.o = { s: 0, d: 0, c: 0, sn: 0 }; this.q = {}; this.obst = []; this.arc = {}; this.box = []; this.events = c.events.map(e => ({ ...e })); this.exit = {}; this.solid = null; this.pol = { on: false, n: 0, win: null, tw: 0, back: 0, goal: 0, s0: 0, busy: 0, side: 0 };
  }
  gap(a) { return a.kind === 'bus' ? (-Math.log(1 - a.r()) - Math.log(1 - a.r())) / 2 * 3600 / a.rate : -Math.log(1 - a.r()) * 3600 / a.rate; }
  resetStats() { this.S = { t0: this.t, pcu: 0, cars: 0, buses: 0, people: 0, byMove: {}, lostCar: 0, lostBus: 0, lostWalk: 0, carPeople: 0, busPeople: 0, walkers: 0, blocked: 0, boxStop: 0, exitFull: 0, hard: 0, contacts: 0, hurt: 0, knots: 0, knotTime: 0, still: 0, pushed: 0, turned: 0, queue: { W: 0, E: 0, N: 0, S: 0 }, samples: 0, stopWait: 0, busTrip: [], carTrip: [] }; }

  set(x) { // change settings while the traffic runs
    const c = this.cfg, mu = c.mu, n = c.plan.length; Object.assign(c, x); if (c.mu !== mu) for (const id in this.tracks) this.speedMap(this.tracks[id]); if (c.plan.length !== n || x.plan) { const g = this.signal; g.i %= c.plan.length; g.end = Math.max(g.tp, Math.min(g.end, c.plan[g.i].g)); }
    for (const v of this.V) this.tune(v); for (const k in this.wait) for (const d of this.wait[k]) this.tune(d);
  }
  save() { // the traffic of this moment as plain numbers
    const r = (x, n = 1000) => Math.round(x * n) / n, t = this.t, who = d => [d.mv, d.bus ? 1 : 0, d.T.id, d.u.slice(1, 8).map((x, i) => i === 1 ? Math.floor(x * 1e9) : r(x)), r(d.arr - t, 10), d.merge || 0];
    return { t, signal: { ...this.signal }, V: this.V.map(v => [...who(v), r(v.x), r(v.y), r(v.c, 1e5), r(v.sn, 1e5), r(v.mode ? 0 : Math.max(0, v.v)), r(v.d, 1e4), r(v.off), r(v.want), r(v.plan), v.passed ? 1 : 0, v.out ? 1 : 0, v.served ? 1 : 0, r(v.inT - t, 10), r(v.moved - t, 10), v.dwellT > 0 ? r(v.dwellT - t, 10) : -1]),
      wait: Object.values(this.wait).flat().sort((a, b) => a.arr - b.arr).map(who), walkers: this.walkers.map(p => { const o = {}; for (const k in p) o[k] = typeof p[k] === 'number' ? r(p[k], 100) : p[k]; o.t0 = r(p.t0 - t, 10); return o; }) };
  }
  start(z) { // begin with saved traffic; vehicles that this fix sends elsewhere are left out
    const c = this.cfg, F = TODAY.flows, keep = (mv, bus, u) => !c.noTurn.includes(mv) && (bus || (!(c.under && (mv === 'WE' || mv === 'EW')) && u[2] * 7919 % 1 < c.cars * Math.min(1, c.flows[mv] / F[mv]))), un = q => [0, q[0], (q[1] + .5) / 1e9, ...q.slice(2)];
    const track = (id, mv) => this.tracks[id] || this.byMove[mv].find(T => T.a === id.split('>')[0]) || this.byMove[mv][0]; this.t = z.t; this.n = Math.round(z.t / DT); this.signal = { i: 0, tp: 0, end: c.plan[0].g }; for (const a of this.arrivals) a.t += z.t; for (const k in this.pedT) this.pedT[k] += z.t; this.resetStats();
    for (const q of z.V) { const [mv, bus, id, w, arr, merge, x, y, cc, sn, v, d, off, want, plan, passed, out, served, inT, moved, dwellT] = q, u = un(w); if (!keep(mv, bus, u)) continue; const o = this.someone(mv, bus ? 'bus' : 'car', u); o.T = track(id, mv); o.arr = z.t + arr; o.merge = merge; const j = this.make(o, 0); Object.assign(j, { x, y, c: cc, sn, v, d, off, want, plan, passed: !!passed, out: !!out, served: !!served, inT: z.t + inT, moved: z.t + moved, dwellT: dwellT > 0 ? z.t + dwellT : -1, id: this.nextId++ }); o.T.locate(x, y, this.o); j.s = this.o.s; j.off = this.o.d; if (this.tracks[id] === undefined) j.want = j.plan = 0; this.place(j); this.V.push(j); if (!j.passed) this.nIn[o.T.a]++; }
    for (const q of z.wait) { const u = un(q[3]); if (!keep(q[0], q[1], u)) continue; const o = this.someone(q[0], q[1] ? 'bus' : 'car', u); this.spawn(o); o.arr = z.t + q[4]; } if (!c.bridge) this.walkers = z.walkers.map(p => ({ ...p, t0: z.t + p.t0, id: this.nextId++ })); return this;
  }

  /* ---------- how fast each track can be driven ---------- */
  speedMap(t) { // speed limit from bends: sideways push stays comfortable, less on ice; braking for a bend is planned gentler than drivers brake (.42 of the grip, in tune), or they would arrive too fast
    const p = t.path, mu = this.cfg.mu, lat = Math.min(2.2, .5 * mu * G), b = Math.min(1.7, .36 * mu * G), f = t.vmax = new Float32Array(p.n); for (let i = 0; i < p.n; i++) f[i] = Math.min(t.slow && i * p.h > t.slow[0] && i * p.h < t.slow[1] ? t.slow[2] : 16.7, Math.sqrt(lat / Math.max(1e-4, Math.abs(p.k[i]))));
    for (let i = p.n - 2; i >= 0; i--) f[i] = Math.min(f[i], Math.sqrt(f[i + 1] ** 2 + 2 * b * p.h));
  }

  /* ---------- signals ---------- */
  light(mv, bus = false, real = false) { // 2 green, 1 yellow, 0 red (real: without the right turn on red)
    const c = this.cfg, s = this.signal, P = c.plan, p = P[s.i], nx = P[(s.i + 1) % P.length]; if (M.FREE && M.FREE[mv]) { const k = M.FREE[mv], w = this.walkLeft(k); return w > -c.yellow - 1 && p.walk && p.walk.includes(k) ? 0 : s.tp >= s.end && nx.walk && nx.walk.includes(k) ? (s.tp < s.end + c.yellow ? 1 : 0) : 2; } // a slip lane stops only for the people who walk over it
    if (!real && c.freeRight && M.MOVES[mv].turn === 'R') return 2;
    if (p.mv.includes(mv)) { if (s.tp < s.end) return c.busFirst && !bus && s.i === 0 && s.tp < c.busFirst && 'WEEW'.includes(mv) ? 0 : 2; return nx.mv.includes(mv) ? 2 : s.tp < s.end + c.yellow ? 1 : 0; } return 0;
  }
  walkLeft(k) { const s = this.signal, p = this.cfg.plan[s.i]; return p.walk && p.walk.includes(k) ? Math.min(p.wg ?? p.g, s.end) - s.tp : -1; } // seconds of walking green left
  tickSignal() {
    const c = this.cfg, s = this.signal, p = c.plan[s.i]; s.tp += DT;
    if (c.smart && s.tp < s.end) { // smart signal: stop the green when nobody uses it or the way out is full
      const min = Math.max(p.min ?? 12, p.wg ? Math.min(p.wg, c.smart.walk ?? 24) : 0), max = c.smart.keep ? p.g + (s.carry || 0) : p.max ?? p.g * 1.25; if (s.tp < min) s.end = max; else if (this.n % 10 === 0 && !this.useful(p)) s.end = s.tp;
    }
    if (s.tp >= s.end + c.yellow + c.allRed - DT / 2) { if (c.smart && c.smart.keep) s.carry = p.g + (s.carry || 0) - s.end; s.i = (s.i + 1) % c.plan.length; s.tp = 0; s.end = c.plan[s.i].g + (s.carry || 0); // keep: green that was not needed goes to the next direction, so the whole cycle keeps its length
      if (this.onPhase) this.onPhase(s.i); }
  }
  useful(p) { // is anyone still getting through on this green?
    const nx = this.cfg.plan[(this.signal.i + 1) % this.cfg.plan.length]; for (const v of this.V) if (p.mv.includes(v.T.mv) && !nx.mv.includes(v.T.mv) && v.T.turn !== 'R') { const e = this.exit[v.T.out]; if (e && e.room < 12 + e.box) continue; const d = v.T.sStop - v.s - v.ty.wb - v.ty.fo; if (d > -1 && d < 8 + 3 * v.v + (v.bus ? 25 : 0) && (v.v > 1 || this.t - v.moved < 4)) return true; } return false;
  }

  /* ---------- arrivals ---------- */
  arrive() {
    const c = this.cfg; for (const a of this.arrivals) while (a.t <= this.t) { const u = Array.from({ length: 9 }, a.r); a.t += this.gap(a); if (a.kind === 'car' && u[0] >= c.cars) continue; if (a.kind === 'car' && c.under && (a.mv === 'WE' || a.mv === 'EW')) { this.S.under = (this.S.under || 0) + 1; this.S.carPeople += c.perCar; this.S.people += c.perCar; this.S.cars++; this.S.pcu++; continue; }
      this.spawn(this.someone(a.mv, a.kind, u));
    }
  }
  someone(mv, kind, u) { // vehicle type and driver from the random numbers u
    const c = this.cfg; let ty = TYPES.bus; if (kind === 'car') { let x = u[1]; for (const k in TYPES) if ((x -= TYPES[k].share) < 0) { ty = TYPES[k]; break; } if (ty === TYPES.bus) ty = TYPES.prius; }
    const r = rng(Math.floor(u[2] * 1e9)), g = () => clamp(gauss(r), -2, 2), bus = ty === TYPES.bus;
    const d = { ty, mv, bus, u, people: bus ? c.perBus : c.perCar, raw: [bus ? 11.5 : 13.2 + 1.3 * g(), bus ? 1.3 : 1.05 + .15 * g(), 0, 0], s0: (bus ? 2 : 1.7) + .35 * g() }; d.raw[2] = ty.a * (1 + .12 * g()); d.react = .55 + .4 * r(); d.rush = u[6]; d.hue = u[7]; d.raw[3] = g(); return this.tune(d);
  }
  tune(d) { // what the driver does under the rules and on the road of this moment
    const c = this.cfg, ty = d.ty, ice = c.mu < .5 ? 1 - .35 * (.5 - c.mu) / .35 : 1; d.v0 = d.raw[0] * ice; d.tau = d.raw[1] * (2 - ice); d.a0 = Math.min(d.raw[2], .55 * c.mu * G * (ty.drive === '4' ? 1 : ty.drive === 'F' ? ty.front : 1 - ty.front) + .1); d.bc = Math.min(d.bus ? 1.5 : 2, .42 * c.mu * G); d.dwell = Math.max(8, c.dwell[0] + c.dwell[1] * d.raw[3]); d.obey = d.u[3] < c.obey; d.kind = d.u[4] < c.yieldWalk; d.cheat = d.u[5] < c.cheats; return d;
  }
  allowed(v, T, s) { return v.bus || v.cheat || M.RULES.allowed(v, T, s, this.cfg); } // may this driver use this lane here? (bus lanes)
  spawn(d) { // pick the emptiest suitable lane, then wait at the edge of the model until there is room
    let best = null, bc = 1e9; const order = this.byMove[d.mv]; for (const T of order) { if (d.bus && M.RULES.noBus(T)) continue; if (!this.allowed(d, T, 0)) continue; const q = this.wait[T.entry].length * 1.2 + this.nIn[T.a] + M.RULES.less(T) + this.R() * .5; if (q < bc) { bc = q; best = T; } }
    d.T = best; d.arr = this.t; let e = best.entry; const z = d.cheat ? null : M.RULES.merge(d); if (z) { d.merge = 3.2; e = this.tracks[z].entry; } this.wait[e].push(d);
  }
  enter() {
    for (const k in this.wait) { const Q = this.wait[k]; if (!Q.length) continue; const d = Q[0], v = this.make(d, -d.ty.wb - d.ty.fo); this.scan(v, v.T, v.want, 40, v.want); const need = Math.max(3, v.s0 + .9 * v.tau * v.vl); if (v.gap < need) continue;
      v.v = Math.min(d.v0, v.T.vmax[5], v.gap > 1e8 ? 99 : v.vl + Math.sqrt(2 * (v.gap - need))); v.id = this.nextId++; Q.shift(); this.V.push(v); this.nIn[v.T.a]++; this.place(v); }
  }
  make(d, s) { // all fields are listed here so that every vehicle has the same shape (fast)
    const p = d.T.path.at(s, {}), m = d.merge || 0, v = { id: 0, ty: d.ty, T: d.T, mv: d.mv, bus: d.bus, people: d.people, v0: d.v0, tau: d.tau, s0: d.s0, a0: d.a0, bc: d.bc, raw: d.raw, u: d.u, react: d.react, obey: d.obey, kind: d.kind, cheat: d.cheat, rush: d.rush, hue: d.hue, dwell: d.dwell, arr: d.arr, merge: m,
      s, x: p.x - p.s * m, y: p.y + p.c * m, c: p.c, sn: p.s, v: 0, a: 0, cmd: 0, d: 0, w: 0, off: m, plan: m, want: m, pin: false, mode: 0, vx: 0, vy: 0, calm: 0, skid: false, awake: true, cx: 0, cy: 0, px: new Float64Array(5), py: new Float64Array(5),
      gap: 1e9, vl: 0, by: null, look: 0, why: '', root: '', inT: 0, askT: -9, give: null, giveT: -99, tried: -99, ok: false, stop0: -9, go: 0, moved: this.t, stuck: 0, served: false, dwellT: -1, passed: false, out: false, hold: 0, blind: 0, hitT: -99, crash: false, dead: false, hard: 0, laneT: this.t + 2 * this.R(), blink: '', blinkT: 0, man: null, manual: false, gone: false, pedal: 0, wheel: 0, gear: 1, tow: 0 }; this.place(v); return v;
  }
  place(v) { const t = v.ty; v.cx = v.x + v.c * t.mid; v.cy = v.y + v.sn * t.mid; for (let i = 0; i < t.disc.length; i++) { v.px[i] = v.x + v.c * t.disc[i]; v.py[i] = v.y + v.sn * t.disc[i]; } }

  /* ---------- eyes: what is in the way? ---------- */
  hash() { this.head.fill(-1); const V = this.V; for (let i = 0; i < V.length; i++) { const v = V[i], k = clamp((v.cx + HX) / HC | 0, 0, HW - 1) + HW * clamp((v.cy + HY) / HC | 0, 0, HH - 1); this.next[i] = this.head[k]; this.head[k] = i; } }
  // nearest solid thing inside the strip the vehicle will sweep; sets v.gap, v.vl (its speed along the strip), v.by, and returns the wanted acceleration
  scan(v, T, want, look, from = v.off) {
    const ty = v.ty, sf = v.s + ty.wb + ty.fo, hw = ty.W / 2, o = this.o, path = T.path, q = this.q; path.at(Math.min(T.len, sf + look), q); const f = ty.wb + ty.fo, fx = v.x + v.c * f, fy = v.y + v.sn * f, M = 9;
    const x0 = clamp((Math.min(fx, q.x) - M + HX) / HC | 0, 0, HW - 1), x1 = clamp((Math.max(fx, q.x) + M + HX) / HC | 0, 0, HW - 1), y0 = clamp((Math.min(fy, q.y) - M + HY) / HC | 0, 0, HH - 1), y1 = clamp((Math.max(fy, q.y) + M + HY) / HC | 0, 0, HH - 1);
    const kap = v.d / ty.wb, swing = Math.min(.5, .5 * f * f * Math.abs(kap)), gone = Math.abs(want - from), Ls = Math.max(4, gone * Math.max(3.4, v.v / 1.2) + 1.5); let acc = 99; v.gap = 1e9; v.vl = 0; v.by = null;
    for (let Y = y0; Y <= y1; Y++) for (let X = x0; X <= x1; X++) for (let i = this.head[X + HW * Y]; i >= 0; i = this.next[i]) {
      const j = this.V[i]; if (j === v) continue; const n = j.ty.disc.length, r = j.ty.r; const go = j.want - j.plan, sh = Math.abs(go) > .3 && !j.pin ? go : 0; let g = 1e9, front = -1e9, along = 0;
      for (let k = 0; k < n; k++) { if (!T.locate(j.px[k], j.py[k], o)) continue; if (o.s + r > front) front = o.s + r; const D = o.s - sf; if (D + r < 0 || D > look) continue; const mid = want + (from - want) * Math.max(0, 1 - Math.max(0, D) / Ls); const e = o.d - mid, cs = Math.abs(j.c * o.c + j.sn * o.sn), slant = r * (cs + Math.sqrt(Math.max(0, 1 - cs * cs)) - 1); if (Math.abs(e) < hw + r + slant + (j.bus ? .34 : .22) + (e * kap < 0 ? swing : 0) || (sh && Math.abs(o.d + sh - mid) < hw + r + .1 && j.c * o.c + j.sn * o.sn > .9)) { const b = D - r; if (b < g) { g = b; along = (j.mode ? j.vx * o.c + j.vy * o.sn : j.v * (j.c * o.c + j.sn * o.sn)); } } }
      if (g > 1e8 || (g < 0 && front < sf)) continue; const vl = Math.max(0, along), ac = this.idm(v, Math.max(.05, g), vl); if (ac < acc) acc = ac; if (g < v.gap) { v.gap = Math.max(0, g); v.vl = vl; v.by = j; }
    }
    return acc;
  }
  idm(v, gap, vl, s0 = v.s0) { const s = s0 + Math.max(0, v.v * v.tau + v.v * (v.v - vl) / (2 * Math.sqrt(v.a0 * v.bc))); return v.a0 * (1 - (s / gap) ** 2); }
  reach(v, d) { if (d <= 0) return 0; const a = 1.4, vm = Math.max(3, v.v), t = (-v.v + Math.sqrt(v.v * v.v + 2 * a * d)) / a; return Math.max(t, d / Math.max(vm, 9)); } // seconds until the front gets there

  /* ---------- driver ---------- */
  drive(v) {
    const T = v.T, ty = v.ty, c = this.cfg, lf = ty.wb + ty.fo, sf = v.s + lf, look = clamp(v.v * v.v / (2 * v.bc) + v.v * v.tau + 9, 10, 75); v.look = look; let why = '';
    if (v.dead || this.t < v.hold) { v.cmd = -6; v.why = 'hold'; v.man = null; v.gear = 1; return; }
    if (this.t < v.blind) { v.cmd = v.v < v.v0 ? 1.5 : 0; return; }
    if (v.man) { const m = v.man, left = m.len - m.done, e = this.tryArc(v, m.done < m.l1 ? m.k1 : m.k2, m.k2, Math.max(0, m.l1 - m.done), Math.min(left, 5), m.gear, this.near(v, 14, 2.4)); if (left < .3 || e.d < .4 || this.t - m.t > 14) { v.man = null; if (v.give) v.giveT = this.t; v.gear = 1; if (v.v < 0) v.v = 0; v.want = v.plan = v.off; v.laneT = this.t + 1.5; v.stuck = 1; v.cmd = -2; return; } const vm = Math.min(2.2, Math.sqrt(2 * .9 * Math.max(0, e.d - .25))); v.gear = m.gear; v.why = 'squeeze'; v.cmd = clamp((m.gear * vm - v.v) * 1.6, -2, 1.4); return; }
    if (this.pol.on && v.passed && !v.out && (v !== this.pol.win || this.pol.back > .4) && !v.ok) { v.cmd = -3; v.why = v.root = 'give'; v.by = null; return; } if (v.give && !this.pol.on) { const w = v.give, d = Math.hypot(w.cx - v.cx, w.cy - v.cy), u = this.t - v.giveT; if (u < 3.5 || (u < 25 && d < 16 && w.by !== v && !w.out && (w.v > .15 || this.t - w.moved < 3 || w.root === 'walk') && (w.cx - v.cx) * w.c + (w.cy - v.cy) * w.sn < 6)) { v.cmd = -3; v.why = v.root = 'give'; v.by = null; return; } v.give = null; v.stuck = 0; } // I reversed to let someone through: wait until they are past
    let vd = Math.min(v.v0, T.vmax[clamp(sf / T.path.h | 0, 0, T.path.n - 1)] * (v.bus ? .85 : 1)); if (Math.abs(v.want - v.off) > .5) vd = Math.min(vd, 9);
    let a = v.v <= vd ? v.a0 * (1 - (v.v / Math.max(.1, vd)) ** 4) : -Math.min(v.bc, 1.2 * (v.v - vd)); const cap = (x, w) => { if (x < a) { a = x; why = w; } };
 const dStop = T.sStop - sf, inBox = dStop < -.8 && v.s - ty.ro < T.sOut; let ac = this.scan(v, T, v.want, look);
    if (inBox && v.v < 3.5 && v.gap < 9) { const e = this.sweep(v, 9); if (e > v.gap + .4) { cap((1.4 - v.v) * 1.5, 'car'); v.gap = e; ac = e >= 9 ? 99 : this.idm(v, Math.max(.05, e), v.vl, .5); if (e >= 9) v.by = null; } }
    cap(ac, 'car'); if (v.bus && T.slow && inBox) { const e = this.sweep(v, 6); if (e < 6) cap(this.idm(v, Math.max(.05, e), 0, .5), 'car'); } // a long bus needs the whole slip lane when it turns
    if (!v.passed && dStop > -.8) { // signal at the stop line
      const L = this.pol.on ? 0 : this.light(T.mv, v.bus); let halt = L === 0 || (L === 1 && dStop > v.v * v.v / (2 * Math.min(3, .6 * c.mu * G)) - .5 && v.v < 99); if (dStop < -.3 && L === 0) halt = dStop > -.8;
      if (!halt && v.obey && dStop < 12 + v.v * 2 && dStop > v.v * v.v / 5 - .3 && !this.room(v)) { halt = true; why = 'clear'; }
      if (halt && dStop < look) cap(this.idm(v, Math.max(.05, dStop + .4), 0, .6), why === 'clear' ? 'clear' : 'red'); if (!halt && v.v < .1 && dStop < 4 && v.why === 'red') { if (!v.go) v.go = this.t + v.react + .5; if (this.t < v.go) cap(-1, 'red'); } else v.go = 0;
    }
    if (dStop < 14 && v.s < T.sOut + 6) { this.crossing(v, sf, cap); }
    for (const k of T.cross) if (k.s1 > sf - .3 && k.s0 < sf + look) { const g = k.s0 - .7 - sf; if (g > -.4 && this.walkersIn(v, k, g)) cap(this.idm(v, Math.max(.05, g), 0, .4), 'walk'); }
    if (v.bus && !v.served) this.busStop(v, sf, cap);
    if (M.RULES.zip && dStop < 0 && M.RULES.zip.with[T.b]) this.zip(v, sf, cap);
    if (v.merge) { const Z = M.RULES.mergeAt; if (dStop < Z[0] && this.clear(v, T, 0)) { v.want = 0; v.merge = 0; v.laneT = this.t + 4; } else if (dStop < Z[1]) { cap(this.idm(v, Math.max(.05, dStop - Z[2]), 0, .5), 'merge'); if (dStop < Z[2] + 4 && v.v < .3 && v.stuck > 10) { const U = this.tracks[M.RULES.merge(v)]; U.locate(v.x, v.y, this.o); this.nIn[T.a]--; this.nIn[U.a]++; v.T = U; v.mv = U.mv; v.s = this.o.s; v.off = v.plan = this.o.d; v.want = 0; v.merge = 0; return; } } }
    const G2 = c.gate[T.to]; if (G2 && T.len - sf < look && T.len - sf > -1) { const u = (this.t + G2.o) % G2.C, red = u >= G2.g; if (red && T.len - sf > v.v * v.v / 6) cap(this.idm(v, Math.max(.05, T.len - sf), 0, .5), 'gate'); }
    if (v.v < .15 && a > 0 && this.t - v.moved > .5) { if (!v.stop0 || v.stop0 < 0) v.stop0 = this.t; if (this.t - v.stop0 < v.react) a = Math.min(a, 0); } else v.stop0 = -9; // reaction time before pulling away
    v.why = why; v.root = why === 'car' && v.by ? v.by.root : why; v.cause = v.root || (v.v < 1 ? v.cause : ''); v.cmd = clamp(a, -8, v.a0); this.sideways(v, sf, dStop, inBox); if (M.RULES.zip && M.RULES.zip.with[T.b] && dStop < (this.cfg.events.length ? -22 : -6) && v.s < T.sGeo + 34 && !v.man) v.want = 0; // no overtaking where two lanes become one
  }
  room(v) { // is there space for me on the far side, and is my way through free of standing vehicles?
    const g0 = v.gap, l0 = v.vl, b0 = v.by; this.scan(v, v.T, 0, v.T.sOut - v.T.sStop + 6); const wall = v.by && v.by.v < .5 && v.by.passed && v.gap < v.T.sOut - v.T.sStop + 4; v.gap = g0; v.vl = l0; v.by = b0; if (wall) return false; const e = this.exit[v.T.out]; return !e || e.room >= v.ty.L + 1.5 + (e.box || 0); }
  exits() { // free space at the start of every exit lane: up to the first standing vehicle (or the place where a bus will stop), minus everybody already on the way there
    const E = this.exit, c = this.cfg; for (const k in E) { E[k].box = 0; E[k].q.length = 0; } for (const v of this.V) { const T = v.T, e = E[T.out] ||= { room: 1e9, box: 0, q: [] }; if (v.s - v.ty.ro - T.sOut > -2) e.q.push(v); else if (v.passed && !T.lead) e.box += v.ty.L + 2; }
    for (const k in E) { const e = E[k], q = e.q; e.room = 1e9; if (!q.length) continue; q.sort((a, b) => b.s - b.T.base - a.s + a.T.base); let stop = M.RULES.exitStop(k, c), tail = 1e9; for (const v of q) { const back = v.s - v.ty.ro - v.T.sOut + v.T.lead; if (v.v < 1.5) tail = back; else if (v.bus && !v.served && stop) { tail = Math.max(back, Math.min(stop, tail - 13.5)); } else if (tail < 1e8) tail -= v.ty.L + 2; } e.room = Math.max(0, tail); }
    M.RULES.share(E);
  }
  crossing(v, sf, cap) { // someone is about to cross my way: who goes first?
    const T = v.T, o = this.o, q = this.q, hw = v.ty.W / 2, O = this.pol; if (O.on && O.win && O.path) { if (O.win === v) return; const P = O.path, r = O.win.ty.W / 2; for (let i = 0; i < P.length; i += 4) if (T.locate(P[i], P[i + 1], o)) { const D = o.s - r - sf; if (D > -.5 && D < 25 && Math.abs(o.d - v.want) < hw + r + .2) { cap(this.idm(v, Math.max(.05, D - .6), 0, .4), 'give'); break; } } } for (const j of this.box) { if (j === v || j.v < .6 || j.T === T || j.dead) continue; if (j.T.from === T.from) continue; if ((j.cx - v.cx) ** 2 + (j.cy - v.cy) ** 2 > 2500 || !(v.v < 1 && j.v > 3 && !(this.light(T.mv, v.bus) === 2 && this.light(j.T.mv, j.bus) !== 2) || this.yields(v, j))) continue;
      const jf = j.s + j.ty.mid, n = j.bus ? 2 : 1; let found = 0; for (let t = .4; t <= 3.7 && !found; t += .55) for (let k = -n; k <= n; k++) { j.T.path.at(Math.min(j.T.len, jf + j.v * t + k * (j.ty.L / 2 - j.ty.r) / n), q); if (!T.locate(q.x, q.y, o)) continue; const D = o.s - j.ty.r - sf; if (D < -1 || D > 40 || Math.abs(o.d - v.want) > hw + j.ty.r + .35) continue; const me = this.reach(v, D); if (D < .3 ? t < 2 : me < t + 1.3 && me > t - 1.6 - v.ty.L / 9) { found = 1; cap(this.idm(v, Math.max(.05, D - .8), 0, .5), 'cross'); break; } } }
  }
  yields(v, j) { // cars still leaving from the last green go first; then straight before right before left; then whoever is further
    const a = this.light(v.T.mv, v.bus, true) === 2, b = this.light(j.T.mv, j.bus, true) === 2; if ((this.cfg.freeRight || M.FREE) && a !== b && (a ? j : v).T.turn === 'R') return b; if (a !== b) { if (a && j.passed) return true; if (b && v.passed) return false; } if (!a && !b && v.passed && j.passed && Math.abs(v.inT - j.inT) > 3) return v.inT > j.inT;
    const p = RANK[v.T.turn], q = RANK[j.T.turn]; if (p !== q) return p < q; if (v.passed !== j.passed) return j.passed; const f = v.s - v.T.sStop, g = j.s - j.T.sStop; return Math.abs(f - g) > 2 ? f < g : v.id > j.id;
  }
  zip(v, sf, cap) { // two lanes become one after the junction: whoever is further ahead goes first, the other one lets a gap grow
    const Z = M.RULES.zip, T = v.T, end = T.sGeo + Z.at, r = end - v.s; if (r < 0) return; let g = 1e9, f = null; for (const j of this.V) { if (j.T.b !== Z.with[T.b] || !j.passed || j.T.to !== T.to) continue; const q = j.T.sGeo + Z.at - j.s; if (q > r || (q === r && j.id > v.id)) continue; const d = end - sf - (q + j.ty.ro); if (d < g) { g = d; f = j; } }
    if (f && g < 12 + v.v) cap(Math.max(this.idm(v, Math.max(.05, g), f.v, 1), -.7 - 6 * clamp(1 - r / (end - T.sStop), 0, 1)), 'car');
  }
  walkersIn(v, k, g) { // walkers on, or about to step on, my part of the crossing
    const t = this.reach(v, Math.max(0, g)); for (const p of this.walkers) if (p.on === k.id) { const a = k.u0 - v.ty.W / 2 - .7, b = k.u1 + v.ty.W / 2 + .7, u1 = p.u + p.dir * p.v * Math.min(t + 1.2, 3.5); if (p.u > a && p.u < b) return true; if ((p.u - a) * (u1 - a) < 0 || (p.u - b) * (u1 - b) < 0) { if (v.kind || v.v < 2.5 || Math.abs(p.u - clamp(p.u, a, b)) < 1) return true; } } return false;
  }
  busStop(v, sf, cap) {
    const T = v.T, c = this.cfg, Z = M.RULES.stop(T, c); if (!Z) { v.served = true; return; }
    if (v.dwellT >= 0) { cap(-3, 'stop'); if (this.t > v.dwellT) { v.served = true; v.dwellT = -1; } return; } const g = Z[1] - sf; if (g < -1.5) { v.served = true; return; }
    if (g < v.look) cap(this.idm(v, Math.max(.05, g + .5), 0, .5), 'stop'); if (v.v < .25 && sf > Z[0] + 8 && (g < 1.8 || v.gap < 3.5)) v.dwellT = this.t + v.dwell;
  }
  sideways(v, sf, dStop, inBox) { // lane changes, and steering round something that does not move
    const f = v.by, q = this.t - v.moved; if (f && f.by === v && v.gap < 2.5 && q > 20 && f.v < .1 && !f.dead && this.t > f.hold && !v.man && !f.man) { // nose to nose for 20 seconds: the one beside its lane goes back first, otherwise the one that came last; after 45 seconds either
      const a = Math.abs(v.off) > 1.5, b = Math.abs(f.off) > 1.5, late = v.passed ? f.passed && (v.inT > f.inT || (v.inT === f.inT && v.id > f.id)) : f.passed || v.id > f.id; if (a !== b ? a : late || q > 45) { const m = a && !v.bus && this.squeeze(v); if (m) v.man = m; if (m || this.backUp(v)) { if (!a) { v.give = f; v.giveT = this.t; } v.stuck = 12.2; return; } } }
    if (this.pol.on && (v.v < .3 || this.pol.win === v)) { v.pin = false; v.stuck += .2; return; }
    if (v.v < .1 && this.t - v.askT < 1.5 && !v.man) { this.backUp(v); if (v.man) { v.askT = -9; return; } }
    const T = v.T, t = this.t, near = clamp(v.s / T.path.h | 0, 0, T.path.n - 1); if (v.v < .3) v.stuck += .2; else if (v.v > 1) v.stuck = 0;
    if (v.want && !v.merge) { const e = clamp((v.s + 9) / T.path.h | 0, 0, T.path.n - 1); v.want = clamp(v.want, T.limR[e] - .2 - T.open[e], T.limL[e] + .2 + T.open[e]); }
    v.pin = Math.abs(v.want - v.plan) > .12 && this.beside(v); if (v.pin) v.plan = v.off; if (v.pin && v.pin !== true && v.v > .5) v.cmd = Math.min(v.cmd, -.6);
    const b = v.by, still = b && (b.dead || t < b.hold || b.dwellT > 0 || (inBox && b.v < .3 && b.why !== 'red')); // blocked by something that will not go soon
    if (v.merge) return; if (v.want && (!b || v.gap > 14) && this.clear(v, T, 0) && t > v.laneT) { v.want = 0; v.laneT = t + 2; }
    if (still && v.gap < 9 && v.stuck > (inBox ? 2.5 + 3 * v.rush : 3) && t > v.laneT && !v.bus) { v.laneT = t + 1.2; const g0 = v.gap; let best = null, bg = g0 + 4; for (const w of [-.8, .8, -1.6, 1.6, -2.4, 2.4, -3.3, 3.3]) { const y = v.off + w; if (y > T.limL[near] + .3 || y < T.limR[near] - .3) continue; const by = v.by; this.scan(v, T, y, 26); const g = Math.min(v.gap, 26) - Math.abs(w) * .8; v.by = by; if (g > bg && this.clear(v, T, y)) { bg = g; best = y; } } v.gap = g0; if (best !== null) { v.want = best; v.stuck = 0; } return; }
    if (inBox && !v.bus && b && v.gap < 6 && v.stuck > 5 + 4 * v.rush && t > v.laneT && b.root !== 'walk' && (b.T.b !== T.b || b.hold > t || b.by === v)) { v.laneT = t + 1.5; const m = this.squeeze(v); if (m) { v.man = m; v.stuck = 0; return; } }
    if (inBox && v.stuck > 7 && b && this.circle(v) === 2) { if (this.backUp(v)) { v.give = this.before; v.giveT = t; } return; }
    if (t < v.laneT || (inBox && (T.turn !== 'S' || v.v < 1)) || (dStop > 0 && dStop < 18 && v.v > 3)) return; v.laneT = t + 1.6 + v.rush; const must = !this.allowed(v, T, sf + 12); if (!must && (v.gap > 22 + v.v || dStop > 0 && dStop < 10)) return;
    const list = this.byMove[T.mv], score = (g, vl) => Math.min(g, 45) + 3 * vl; let best = null, bs = must ? -5 : score(v.gap, v.vl) + 9; const g0 = v.gap, l0 = v.vl, b0 = v.by;
    for (const U of list) { if (U === T || (dStop > 0 ? U.a === T.a : U.b === T.b || (inBox && U.a === T.a)) || !this.allowed(v, U, sf + 8) || !U.locate(v.x, v.y, this.o)) continue; const s = this.o.s, d = this.o.d; if (dStop < 0 && M.RULES.zip && M.RULES.zip.with[U.b] && s < U.sGeo + 34) continue; if (Math.abs(d) > 4.6 || (Math.abs(d) < .6 && !must)) continue; if (v.bus && Math.abs(d) > .6) continue; const keep = v.s; v.s = s; const ac = this.scan(v, U, 0, 45, d), sc = score(v.gap, v.vl) + (dStop > 0 && v.gap > 1e8 ? 5 : 0), ok = sc > bs && ac > -2 && this.clear(v, U, 0); v.s = keep; if (ok) { bs = sc; best = [U, s, d]; } }
    v.gap = g0; v.vl = l0; v.by = b0; if (best) { if (dStop > 0) { this.nIn[T.a]--; this.nIn[best[0].a]++; } v.T = best[0]; v.s = best[1]; v.off = v.plan = best[2]; v.want = 0; v.laneT = t + 5; v.blink = best[2] > 0 ? 'R' : 'L'; v.blinkT = t + 3; }
  }
  beside(v) { // someone right next to me on the side I want to move to? then keep my line; the one behind lets the other in
    const o = this.o, T = v.T, g = Math.sign(v.want - v.plan), sf = v.s + v.ty.wb + v.ty.fo, sb = v.s - v.ty.ro, X = clamp((v.cx + HX) / HC | 0, 0, HW - 1), Y = clamp((v.cy + HY) / HC | 0, 0, HH - 1); let r = false;
    for (let b = Math.max(0, Y - 1); b <= Math.min(HH - 1, Y + 1); b++) for (let a = Math.max(0, X - 1); a <= Math.min(HW - 1, X + 1); a++) for (let i = this.head[a + HW * b]; i >= 0; i = this.next[i]) { const j = this.V[i]; if (j === v) continue; let hit = false, front = -1e9; for (let k = 0; k < j.ty.disc.length; k++) { if (!T.locate(j.px[k], j.py[k], o)) continue; front = Math.max(front, o.s + j.ty.r); const e = Math.min((o.d - v.off) * g, (o.d - v.plan) * g); if (o.s + j.ty.r > sb - .4 && o.s - j.ty.r < sf + .5 && (o.d - v.off) * g > 0 && e < v.ty.W / 2 + j.ty.r + .4) hit = true; } if (hit) { r = r || true; if (front > sf + .2 || (Math.abs(front - sf) <= .2 && j.id < v.id)) r = 2; } } return r;
  }
  // Boxed in: try simple two-bend moves (forward, or back a little) with the true steering lock and look which one gets furthest without touching anything.
  near(v, R, sec = 1.2) { // solid things around me as boxes (x, y, cos, sin, half length, half width); moving ones also where they will be in the next seconds
    const L = this.obst, q = this.q; L.length = 0; const X0 = clamp((v.cx - R - 6 + HX) / HC | 0, 0, HW - 1), X1 = clamp((v.cx + R + 6 + HX) / HC | 0, 0, HW - 1), Y0 = clamp((v.cy - R - 6 + HY) / HC | 0, 0, HH - 1), Y1 = clamp((v.cy + R + 6 + HY) / HC | 0, 0, HH - 1);
    for (let y = Y0; y <= Y1; y++) for (let x = X0; x <= X1; x++) for (let i = this.head[x + HW * y]; i >= 0; i = this.next[i]) { const j = this.V[i]; if (j === v) continue; const hl = j.ty.L / 2, hw = j.ty.W / 2, d = (j.cx - v.cx) ** 2 + (j.cy - v.cy) ** 2; if (d < (R + hl) ** 2) L.push(j.cx, j.cy, j.c, j.sn, hl, hw);
      if (j.v > .5 && !j.mode && !j.man && d < 1600) for (let t = .6; t <= sec + .01; t += .6) { j.T.path.at(Math.min(j.T.len, j.s + j.ty.mid + j.v * t), q); const X = q.x - q.s * j.off, Y = q.y + q.c * j.off; if ((X - v.cx) ** 2 + (Y - v.cy) ** 2 < (R + hl) ** 2) L.push(X, Y, q.c, q.s, hl, hw); } }
    if ((M.POLICE.x - v.cx) ** 2 + (M.POLICE.y - v.cy) ** 2 < (R + 1) ** 2) L.push(M.POLICE.x, M.POLICE.y, 1, 0, .4, .4); for (const p of this.walkers) if (p.on && (p.x - v.cx) ** 2 + (p.y - v.cy) ** 2 < R * R) { const x = p.x - v.cx, y = p.y - v.cy; if (Math.abs(x * v.c + y * v.sn) > v.ty.L / 2 || Math.abs(y * v.c - x * v.sn) > v.ty.W / 2 + .9) L.push(p.x, p.y, 1, 0, .55, .55); } return L; // people right beside my doors step back when I roll
  }
  free(v, x, y, c, s, nx, ny, C, S, L) { // does the body move from pose (x,y) to (nx,ny) without getting into anything? exact box against box
    const t = v.ty, a = t.L / 2, b = t.W / 2, X = nx + C * t.mid, Y = ny + S * t.mid, R = t.R + .15; for (let m = 0; m < L.length; m += 6) { const dx = L[m] - X, dy = L[m + 1] - Y, r = R + L[m + 4] + L[m + 5]; if (dx * dx + dy * dy > r * r) continue; const g = apart(dx, dy, C, S, a, b, L[m + 2], L[m + 3], L[m + 4], L[m + 5]); if (g < .12 && g <= apart(L[m] - x - c * t.mid, L[m + 1] - y - s * t.mid, c, s, a, b, L[m + 2], L[m + 3], L[m + 4], L[m + 5]) + 1e-6) return false; } return true;
  }
  sweep(v, len) { // how far can I really go along my way before some part of my body would touch something?
    const T = v.T, L = this.near(v, len + v.ty.L * .75), q = this.q, h = .5, wb = v.ty.wb, km = Math.tan(v.ty.dmax) / wb, turn = .6 * h / wb, Ld = v.bus ? 6.2 : 3.4; let x = v.x, y = v.y, c = v.c, s = v.sn, k = Math.tan(v.d) / wb, d = 0, o = v.plan; const wo = this.pol.win === v ? .21 : .16; while (d < len) { o += clamp(v.want - o, -wo, wo); T.path.at(v.s + d + Ld, q); const dx = q.x - q.s * o - x, dy = q.y + q.c * o - y, lx = dx * c + dy * s, ly = dy * c - dx * s; k += clamp(clamp(2 * ly / (lx * lx + ly * ly), -km, km) - k, -turn, turn); const w = k * h, nc = c - s * w - c * w * w / 2, ns = s + c * w - s * w * w / 2, z = 1 / Math.hypot(nc, ns), nx = x + h * c, ny = y + h * s; if (!this.free(v, x, y, c, s, nx, ny, nc * z, ns * z, L)) break; x = nx; y = ny; c = nc * z; s = ns * z; d += h; } return d;
  }
  tryArc(v, k1, k2, l1, len, gear, L) { // free distance along the two bends, and where they end
    let x = v.x, y = v.y, c = v.c, s = v.sn, d = 0, k = Math.tan(v.d) / v.ty.wb; const h = .5, turn = .7 * h / v.ty.wb; while (d < len) { k += clamp((d < l1 ? k1 : k2) - k, -turn, turn); const w = k * h * gear, nc = c - s * w - c * w * w / 2, ns = s + c * w - s * w * w / 2, q = 1 / Math.hypot(nc, ns), nx = x + gear * h * c, ny = y + gear * h * s, C = nc * q, S = ns * q; if (!this.free(v, x, y, c, s, nx, ny, C, S, L)) break; x = nx; y = ny; c = C; s = S; d += h; }
    const o = this.arc; o.d = d; o.x = x; o.y = y; o.c = c; o.s = s; return o;
  }
  circle(v) { // do we block each other in a circle? 0 no, 1 yes, 2 yes and I came last, so I should back up
    let w = v.by, last = v.inT; for (let i = 0; i < 9 && w; i++) { if (w.by === v) this.before = w; if (w === v) return v.inT >= last ? 2 : 1; if (w.v > .3 || w.root === 'walk') return 0; if (w.passed) last = Math.max(last, w.inT); w = w.by; } return 0;
  }
  ring() { // last resort: cars that have blocked each other in a ring for 3 minutes (after a skid on ice). People push the one that stands most crooked to the side of the road
    for (const v of this.V) { if (this.t - v.moved < 180 || v.hold > this.t || v.dead) continue; const L = [v]; let w = v.by; while (w && w !== v && L.length < 12 && !w.dead && w.hold < this.t && !L.includes(w)) { L.push(w); w = w.by; } if (w !== v || L.length < 2) continue;
      let best = null, bs = -1; for (const j of L) if (!j.bus && !j.manual && j.T.locate(j.x, j.y, this.o)) { const k = Math.abs(this.o.d) / 3 + 1 - j.c * this.o.c - j.sn * this.o.sn; if (k > bs) { bs = k; best = j; } } if (best) { best.gone = true; if (!best.passed) this.nIn[best.T.a]--; this.S.pushed++; return; } }
  }
  behind(v) { let best = null, bd = 3.4; const bx = v.x - v.c * (v.ty.ro + .5), by = v.y - v.sn * (v.ty.ro + .5); for (const j of this.V) { if (j === v || j.v > .3) continue; const f = j.ty.wb + j.ty.fo, d = Math.hypot(j.x + j.c * f - bx, j.y + j.sn * f - by); if (d < bd && j.c * v.c + j.sn * v.sn > .4) { bd = d; best = j; } } return best; }
  // A knot in the middle that does not open by itself: the officer stops everybody, lets those go whose way is free,
  // and for the rest points at the one vehicle that can leave with the least trouble; the others make room for it.
  officer() {
    const c = this.cfg, t = this.t, O = this.pol, S = this.S; if (!c.police) return; const B = this.V.filter(v => v.passed && !v.out);
    if (!O.on) { let k = 0; for (const v of B) if (t - v.inT > 45 && this.knotted(v)) k++; O.n = k > 1 ? O.n + 1 : Math.max(0, O.n - 1); if (O.n < c.police) return; O.on = true; O.t0 = t; O.win = null; S.knots++; for (const v of B) { v.give = null; v.man = null; v.gear = 1; if (v.v < 0) v.v = 0; } }
    S.knotTime++; if (!B.some(v => t - v.moved > 4)) { O.on = false; O.n = 0; O.win = null; O.back = 0; for (const v of this.V) { v.ok = false; v.tries = 0; } return; }
    if (t - O.t0 > 300) { let b = null, m = 60; for (const v of B) if (!v.bus && !v.manual && !v.dead && v.hold < t && v.tries > 1 && t - v.moved > m) { m = t - v.moved; b = v; } if (b) { b.gone = true; S.pushed++; O.t0 = t - 180; if (O.win === b) O.win = null; O.back = 0; return; } } // five minutes without success: people push the car that tried longest to the side
    const N = this.V.filter(v => Math.abs(v.cx) < 75 && Math.abs(v.cy) < 75), full = v => { const e = this.exit[v.T.out]; if (e) for (const j of e.q) if (j !== v && j.v < 1.5 && j.s - j.T.sOut > v.s - v.T.sOut && j.s - j.ty.ro - j.T.sOut < v.ty.L + 1) return true; return false; }; // no room behind the vehicles that stand ahead of me in my exit
    let w = O.win; const slack = new Map(), room = j => { if (!slack.has(j)) slack.set(j, this.slack(j)); return slack.get(j); }; if (w && O.back) { O.back = Math.max(0, O.goal - (O.s0 - w.s)); if (O.back <= .4 || (!w.man && t - Math.max(O.tw, O.busy) > 6 && O.s0 - w.s > .8)) O.back = 0; } if (w && N.some(j => j.man && t - j.moved < 1)) O.busy = t;
    let P = w && this.way(w, O.side, O.back); if (w && (w.out || w.dead || w.hold > t || t - Math.max(O.tw, w.moved, O.busy) > 8 || t - Math.max(O.tw, w.moved) > 30 || (w.v > 2 && t - O.tw > 3 && !w.man && !N.some(j => j !== w && j.v < 1 && this.need(j, P, w))))) { w.tried = t; w.tries = w.v > 1 || w.out ? 0 : (w.tries || 0) + 1; w.ok = !w.out && w.v > 1; w = O.win = null; O.back = 0; }
    if (!w) { let bc = 1e9, lane = null; for (const v of B) { if (v.hold > t || v.dead || t - v.tried < 20 * Math.min(4, v.tries || 1) || v.v > 1) continue; const free = v.bus ? 0 : room(v), own = [v.T, v.s, v.off];
        for (const L of this.lanesOut(v)) { [v.T, v.s, v.off] = L; if (full(v)) continue;
          for (const back of free >= 3 ? [0, 3] : [0]) for (const side of v.bus ? [0] : [0, -2, 2, -3.6, 3.6]) { let k = (v.T.sOut - v.s) * .05 + Math.abs(side) * .4 + back * 1.3 + (v.tries > 1 && !back ? 6 : 0) - (O.last === v.T ? 2 : 0) + (v.T === own[0] ? 0 : .3); if (k > bc) continue; const Q = this.way(v, side, back); for (const j of N) { if (j === v) continue; const d = this.need(j, Q, v); if (d) k += d + 1 + (j.hold > t || j.dead || j.v > 1 || (k + d < bc && room(j) < d) ? 30 : 0); if (k > bc) break; } if (k < bc) { bc = k; w = v; O.side = side; O.back = back; lane = L; } } }
        [v.T, v.s, v.off] = own; }
      if (w) { this.take(w, lane); O.win = w; O.last = w.T; O.tw = t; w.give = null; w.gear = 1; if (w.v < 0) w.v = 0; w.man = null; O.goal = O.back; O.s0 = w.s; O.busy = t; P = this.way(w, O.side, O.back); } }
    if (w) { if (O.back > .4) this.ask(w, O.back, w, 0, true); w.want = w.s + w.ty.wb < w.T.sOut - 13 ? O.side : 0; O.path = P; for (const j of N) if (j !== w && !j.out && !(j.ok && t - j.moved < 2)) { const d = this.need(j, P, w); if (d) this.ask(j, Math.min(d, 9) + .4, w); } if (w.by && !w.by.out && w.why === 'car' && w.v < .1 && O.back <= .4 && t - O.tw > 3) this.ask(w.by, 2.5, w, 0, true); }
    // everybody else whose way is free may go too; want = 0, so that they drive the way that was checked
    const go = w ? [[P, w.ty.W, w.T]] : []; for (const v of B) { v.ok = false; if (v === w || v.man || v.hold > t) continue; const own = [v.T, v.s, v.off]; let lane = null, Q = null;
      for (const L of this.lanesOut(v)) { [v.T, v.s, v.off] = L; if (full(v)) continue; Q = this.way(v, 0, 0); if (go.some(g => g[2] !== v.T && this.meet(Q, g[0], (v.ty.W + g[1]) / 2 + .4)) || N.some(j => j !== v && j.v < 2 && this.need(j, Q, v))) continue; lane = L; break; }
      [v.T, v.s, v.off] = own; if (lane) { this.take(v, lane); v.ok = true; v.want = 0; go.push([Q, v.ty.W, v.T]); } }
  }
  lanesOut(v) { // lanes of my exit road that I can still take from where I stand, my own first: [track, distance along it, sideways]
    const R = [[v.T, v.s, v.off]], o = this.o; if (!v.bus && v.v < 1) for (const U of this.byMove[v.mv]) if (U.b !== v.T.b && this.allowed(v, U, U.sOut + 5) && U.locate(v.x, v.y, o) && Math.abs(o.d) < 5) R.push([U, o.s, o.d]); return R;
  }
  take(v, L) { if (L[0] === v.T) return; v.T = L[0]; v.s = L[1]; v.off = v.plan = L[2]; v.want = 0; v.laneT = this.t + 5; }
  meet(P, Q, R) { for (let i = 0; i < P.length; i += 4) for (let j = 0; j < Q.length; j += 4) if ((P[i] - Q[j]) ** 2 + (P[i + 1] - Q[j + 1]) ** 2 < R * R) return true; return false; }
  knotted(v) { // am I waiting for someone in the middle who waits too (and not for a full exit, a crash or people walking)?
    let w = v; for (let i = 0; i < 25; i++) { if (w.out || w.v > 1.5 || w.hold > this.t || w.why === 'walk' || w.why === 'gate' || w.why === 'stop') return false; if (!w.by) return w.v < .3; w = w.by; if (w === v) return true; } return true;
  }
  way(v, side = 0, back = 0) { // my way out as body positions (centre x, y, cos, sin), one per metre: true steering, passing on one side in the open middle, back in the lane before the exit
    const T = v.T, t = v.ty, wb = t.wb, q = this.q, P = [], h = .5, km = Math.tan(t.dmax) / wb, turn = .6 * h / wb, Ld = v.bus ? 6.2 : 3.4; let x = v.x, y = v.y, c = v.c, s = v.sn, S0 = v.s, k = Math.tan(v.d) / wb, o = v.off; if (back) { const z = this.arcBack(v, back); x = z.x; y = z.y; c = z.c; s = z.s; S0 -= back; k = 0; }
    const e = Math.min(T.len, T.sOut + t.L + 1) - S0; for (let d = 0, n = 0; d < e; d += h, n++) { if (n % 2 === 0) P.push(x + c * t.mid, y + s * t.mid, c, s); const i = clamp((S0 + d + Ld) / T.path.h | 0, 0, T.path.n - 1), want = S0 + d + wb < T.sOut - 13 ? clamp(side, T.limR[i] - .2 - T.open[i], T.limL[i] + .2 + T.open[i]) : 0; o += clamp(want - o, -.21, .21); T.path.at(S0 + d + Ld, q); const dx = q.x - q.s * o - x, dy = q.y + q.c * o - y, lx = dx * c + dy * s, ly = dy * c - dx * s; k += clamp(clamp(2 * ly / (lx * lx + ly * ly), -km, km) - k, -turn, turn); const w = k * h; x += h * c; y += h * s; const nc = c - s * w - c * w * w / 2, ns = s + c * w - s * w * w / 2, z = 1 / Math.hypot(nc, ns); c = nc * z; s = ns * z; } return P;
  }
  arcBack(j, d) { // where am I after reversing d metres along my lane's bend?
    const p = j.T.path, k = p.k[clamp((j.s - d / 2) / p.h | 0, 0, p.n - 1)], w = -k * d, C = Math.cos(w), S = Math.sin(w), z = { c: j.c * C - j.sn * S, s: j.sn * C + j.c * S, x: 0, y: 0 }; if (Math.abs(k) < 1e-4) { z.x = j.x - j.c * d; z.y = j.y - j.sn * d; } else { z.x = j.x + (z.s - j.sn) / k; z.y = j.y - (z.c - j.c) / k; } return z;
  }
  need(j, P, w) { // how far must j reverse to be out of that way? 0 = it is not in the way
    const a = j.ty.L / 2, b = j.ty.W / 2, A = w.ty.L / 2, B = w.ty.W / 2, R = (j.ty.R + w.ty.R + .3) ** 2; if (j.T.b === w.T.b && j.s > j.T.sOut - 4 && j.s > w.s) return 0; let x = P[0] - j.cx, y = P[1] - j.cy; if (x * x + y * y > 6400) return 0;
    for (let d = 0; d <= 9; d += .5) { let cx = j.cx, cy = j.cy, c = j.c, s = j.sn, hit = false; if (d) { const z = this.arcBack(j, d); c = z.c; s = z.s; cx = z.x + c * j.ty.mid; cy = z.y + s * j.ty.mid; } for (let i = 0; i < P.length; i += 4) { x = P[i] - cx; y = P[i + 1] - cy; if (x * x + y * y < R && apart(x, y, c, s, a, b, P[i + 2], P[i + 3], A, B) < (i ? .22 : .05)) { hit = true; break; } } if (!hit) return d; } return 12;
  }
  slack(j) { // how far could j reverse if everybody behind makes room too?
    let d = 0, v = j; for (let n = 0; n < 9 && v; n++) { const p = v.T.path, k = p.k[clamp((v.s - 1) / p.h | 0, 0, p.n - 1)], e = this.tryArc(v, k, k, 99, 9, -1, this.near(v, 9 + v.ty.L)); d += Math.max(0, e.d - .3); if (e.d > 8.5) break; v = this.behind(v); if (v && (v.hold > this.t || v.dead)) break; } return d;
  }
  ask(j, d, w, n = 0, nose = false) { // please reverse d metres and wait; whoever stands behind makes room first
    if (j.hold > this.t || j.dead || j.v > .5 || (!nose && j.T.sStop - j.s + d > (M.RULES.backMax || 1e9))) return; if (j.man && j.man.gear < 0) return; const p = j.T.path, k = p.k[clamp((j.s - d / 2) / p.h | 0, 0, p.n - 1)], e = this.tryArc(j, k, k, 99, d, -1, this.near(j, d + j.ty.L)); if (e.d >= .8 || e.d >= d - .3) j.man = { k1: k, k2: k, l1: 99, len: e.d, done: 0, gear: -1, t: this.t }; if (e.d < d - .5 && n < 8) { const b = this.behind(j); if (b && b !== w) this.ask(b, d - e.d + .3, w, n + 1, nose); }
  }
  backUp(v) { // reverse a little; if somebody stands close behind, ask that driver to reverse first
    const e = this.tryArc(v, 0, 0, 3, 3, -1, this.near(v, 11, 2.4)); if (e.d >= 1) { v.man = { k1: 0, k2: 0, l1: 3, len: e.d, done: 0, gear: -1, t: this.t }; return true; }
    let best = null, bd = 9; const bx = v.x - v.c * (v.ty.ro + .5), by = v.y - v.sn * (v.ty.ro + .5); for (const j of this.V) { if (j === v || j.v > .3) continue; const f = j.ty.wb + j.ty.fo, d = Math.hypot(j.x + j.c * f - bx, j.y + j.sn * f - by); if (d < bd && d < 3.2 && j.c * v.c + j.sn * v.sn > .5) { bd = d; best = j; } } if (best) best.askT = this.t; return false;
  }
  squeeze(v) {
    const T = v.T, L = this.near(v, 17, 2.4), km = Math.tan(v.ty.dmax) / v.ty.wb * .97, o = this.o; let best = null, bs = 1.4; for (const gear of [1, -1]) { if (gear < 0 && (best || v.stuck < 12)) break; for (const a of [0, -1, 1, -.5, .5]) for (const b of [0, -1, 1, -.5, .5]) for (const l1 of gear > 0 ? [2, 4] : [1.5]) { const len = gear > 0 ? 8 : 2.5, e = this.tryArc(v, a * km, b * km, l1, len, gear, L); if (e.d < 1.5 || !T.locate(e.x, e.y, o)) continue; const i = clamp(o.s / T.path.h | 0, 0, T.path.n - 1); if (o.d > T.limL[i] + .2 + T.open[i] || o.d < T.limR[i] - .2 - (T.turn === 'R' ? 0 : T.open[i])) continue; const turn = Math.abs(e.c * o.sn - e.s * o.c), sc = gear > 0 ? o.s - v.s - .35 * Math.abs(o.d) - 1.5 * turn : 1.6 + e.d * .3 - .2 * Math.abs(o.d); if (sc > bs) { bs = sc; best = { k1: a * km, k2: b * km, l1, len: e.d, done: 0, gear, t: this.t }; } } } return best;
  }
  clear(v, T, y) { // is the strip beside me empty, and is nobody coming fast from behind?
    const o = this.o; if (!T.locate(v.x, v.y, o)) return false; const s = o.s, sb = s - v.ty.ro, sf = s + v.ty.wb + v.ty.fo, X = clamp((v.cx + HX) / HC | 0, 0, HW - 1), Y = clamp((v.cy + HY) / HC | 0, 0, HH - 1);
    for (let b = Math.max(0, Y - 1); b <= Math.min(HH - 1, Y + 1); b++) for (let a = Math.max(0, X - 1); a <= Math.min(HW - 1, X + 1); a++) for (let i = this.head[a + HW * b]; i >= 0; i = this.next[i]) { const j = this.V[i]; if (j === v) continue; const back = sb - .9 - .45 * j.v - Math.max(0, j.v - v.v) * (.5 + j.v / 4) - (j.bus ? .6 : 0), fwd = sf + .7 + .35 * v.v + Math.max(0, v.v - j.v) * (.5 + v.v / 5); const go = j.want - j.plan; for (let k = 0; k < j.ty.disc.length; k++) if (T.locate(j.px[k], j.py[k], o) && (Math.abs(o.d - y) < v.ty.W / 2 + j.ty.r + .25 || (Math.abs(go) > .3 && Math.abs(o.d + go - y) < v.ty.W / 2 + j.ty.r + .1)) && o.s + j.ty.r > back && o.s - j.ty.r < fwd) return false; } return true;
  }

  /* ---------- motion: tyres and grip ---------- */
  roll(v) { // wheels rolling, no skid: heading follows the steering wheel, forces stay inside the grip limit
    const t = v.ty, mu = this.cfg.mu, T = v.T, q = this.q, V = v.v; const stop = V < 0 && (v.dead || this.t < v.hold); let ax = stop ? 6 : v.a + (v.cmd - v.a) * Math.min(1, DT / (v.cmd < v.a ? .12 : .3)); // stop: rolling backwards after a touch, so braking means pushing forwards
    this.steer(v, V);
    const kap = Math.tan(v.d) / t.wb, ay = V * V * kap, zf = (G * t.b - ax * t.h) / t.wb, zr = G - zf, yf = Math.abs(ay) * t.b / t.wb, yr = Math.abs(ay) * t.af / t.wb, cf = mu * zf, cr = mu * zr;
    if (yf > cf || yr > cr) { this.loose(v); return this.slide(v); } // more sideways push than the tyres can hold: skid
    const xf = Math.sqrt(cf * cf - yf * yf), xr = Math.sqrt(cr * cr - yr * yr); if (ax < 0) ax = Math.max(ax, -.96 * (xf + xr)); else if (stop) ax = Math.min(ax, .96 * (xf + xr)); else ax = Math.min(ax, t.drive === 'F' ? xf : t.drive === 'R' ? xr : xf + xr);
    v.a = ax; let nv = V + ax * DT; if ((v.gear === 1 && nv < 0 && !stop) || (stop && nv > 0)) { nv = 0; v.a = 0; } const ds = (V + nv) / 2 * DT, w = ds * kap; v.v = nv; const h = w / 2, mc = v.c - v.sn * h, ms = v.sn + v.c * h, mq = 1 / Math.hypot(mc, ms); v.x += ds * mc * mq; v.y += ds * ms * mq; const nc = v.c - v.sn * w - v.c * w * w / 2, ns = v.sn + v.c * w - v.sn * w * w / 2, nq = 1 / Math.hypot(nc, ns); v.c = nc * nq; v.sn = ns * nq; v.w = w / DT;
    if (T.locate(v.x, v.y, this.o)) { v.s = this.o.s; v.off = this.o.d; } else v.s += ds; this.place(v); if (nv > .15) v.moved = this.t; v.tow = ds; if (v.man) v.man.done += Math.abs(ds);
  }
  steer(v, V) { // aim at a point ahead on the lane; never turn the wheel harder than the grip comfortably allows
    const t = v.ty, T = v.T, q = this.q; if (v.manual) { v.d += clamp(v.wheel * t.dmax - v.d, -.9 * DT, .9 * DT); return; } let dT;
    if (v.man) dT = Math.atan(t.wb * (v.man.done < v.man.l1 ? v.man.k1 : v.man.k2)); else {
      const Ld = v.bus ? clamp(5 + .6 * V, 6.2, 14) : clamp(2 + .6 * V, 3.3, 11), vl = Math.min(1.3, (this.pol.win === v ? .42 : .32) * V); if (!v.pin) v.plan += clamp(v.want - v.plan, -vl * DT, vl * DT); const lead = v.pin ? 0 : clamp(v.want - v.plan, -.16 * Ld, .16 * Ld) * .6;
      T.path.at(v.s + Ld, q); const o = v.plan + lead, dx = q.x - q.s * o - v.x, dy = q.y + q.c * o - v.y, lx = dx * v.c + dy * v.sn, ly = dy * v.c - dx * v.sn; dT = Math.atan(2 * t.wb * ly / (lx * lx + ly * ly)); }
    const top = Math.min(t.dmax, Math.atan(t.wb * Math.min(v.bus ? 2 : 3.2, .55 * this.cfg.mu * G) / Math.max(1, V * V))), rate = (v.bus ? .45 : v.man ? 1 : .7) * DT; v.d += clamp(clamp(dT, -top, top) - v.d, -rate, rate);
  }
  loose(v) { if (v.mode) return; const t = v.ty; v.mode = 1; v.vx = v.v * v.c - v.w * t.b * v.sn; v.vy = v.v * v.sn + v.w * t.b * v.c; v.calm = 0; } // from rolling to free sliding body
  slide(v) { // free body on four tyre patches, each limited by friction x load
    const t = v.ty, mu = this.cfg.mu, m = t.m, n = 6, dt = DT / n; if (!v.dead && this.t >= v.hold && v.v > .5) this.steer(v, Math.hypot(v.vx, v.vy)); const locked = v.dead || v.cmd < -5 || this.t < v.hold, V0 = v.vx * v.c + v.vy * v.sn, X0 = v.x + v.c * t.b, Y0 = v.y + v.sn * t.b; let gx = X0, gy = Y0, slip = 0; const cd = Math.cos(v.d), sd = Math.sin(v.d), ax = clamp(v.cmd, -8, t.a), long = ax * m * dt;
    for (let k = 0; k < n; k++) {
      for (let it = 0; it < 2; it++) for (let i = 0; i < 4; i++) { const f = i < 2, lx = f ? t.af : -t.b, ly = (i & 1 ? 1 : -1) * t.tw / 2, rx = lx * v.c - ly * v.sn, ry = lx * v.sn + ly * v.c, ux = v.vx - v.w * ry, uy = v.vy + v.w * rx, hx = f ? v.c * cd - v.sn * sd : v.c, hy = f ? v.sn * cd + v.c * sd : v.sn;
        const load = m * G * (f ? t.b : t.af) / t.wb / 2, max = mu * load * dt / 2, uf = ux * hx + uy * hy, ul = uy * hx - ux * hy, rn = rx * hx + ry * hy, rl = rx * hy - ry * hx, Ml = 1 / (1 / m + rn * rn / t.I), Mf = 1 / (1 / m + rl * rl / t.I);
        let jl = -ul * Ml, jf = locked ? -uf * Mf : ax < 0 ? -Math.sign(uf) * Math.min(Math.abs(uf) * Mf, -long * load / (m * G) / 2) : (t.drive === '4' || (t.drive === 'F') === f) ? long / 4 : 0; const J = Math.hypot(jl, jf); if (J > max) { const z = max / J; jl *= z; jf *= z; slip++; } const ix = jf * hx - jl * hy, iy = jf * hy + jl * hx; v.vx += ix / m; v.vy += iy / m; v.w += (rx * iy - ry * ix) / t.I; }
      gx += v.vx * dt; gy += v.vy * dt; const w = v.w * dt, c = v.c - v.sn * w, s = v.sn + v.c * w, q = 1 / Math.hypot(c, s); v.c = c * q; v.sn = s * q;
    }
    v.x = gx - v.c * t.b; v.y = gy - v.sn * t.b; v.v = v.vx * v.c + v.vy * v.sn; v.a = (v.v - V0) / DT; const lat = v.vy * v.c - v.vx * v.sn - v.w * t.b, back = Math.abs(lat); v.skid = slip > n * 2; if (v.T.locate(v.x, v.y, this.o)) { v.s = this.o.s; v.off = this.o.d; v.plan = this.o.d; } this.place(v); if (Math.hypot(v.vx, v.vy) > .15) v.moved = this.t;
    const kap = Math.tan(v.d) / t.wb; if (back < .08 && Math.abs(v.w - v.v * kap) < .06 && this.t - v.hitT > .4) { if (++v.calm > 3) { v.mode = 0; v.skid = false; if (v.v < 0 && v.gear !== -1) v.v = 0; } } else v.calm = 0;
  }

  /* ---------- contact: solid bodies ---------- */
  touch() {
    const V = this.V; for (let i = 0; i < V.length; i++) { const a = V[i]; if (!a.awake) continue; const r = a.ty.R + FAR, x0 = clamp((a.cx - r + HX) / HC | 0, 0, HW - 1), x1 = clamp((a.cx + r + HX) / HC | 0, 0, HW - 1), y0 = clamp((a.cy - r + HY) / HC | 0, 0, HH - 1), y1 = clamp((a.cy + r + HY) / HC | 0, 0, HH - 1); for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) for (let j = this.head[x + HW * y]; j >= 0; j = this.next[j]) { const b = V[j]; if (b === a || (b.awake && j < i)) continue; const dx = b.cx - a.cx, dy = b.cy - a.cy, R = a.ty.R + b.ty.R; if (dx * dx + dy * dy < R * R) this.pair(a, b, dx, dy); } }
    for (const a of V) if (a.awake && Math.abs(a.cx - M.POLICE.x) < 9 && Math.abs(a.cy - M.POLICE.y) < 9) this.post(a);
    if (this.solid) for (const a of V) if (a.awake && (a.mode || a.manual || Math.abs(a.off) > 3.5)) for (let k = 0; k < 4 && this.still(a); k++); // again when pushing it out of one thing puts it into another
  }
  still(a) { // things that never move: walls, trees, posts; true when something was hit
    let hit = false; const Z = this.solid, hl = a.ty.L / 2, hw = a.ty.W / 2, R = a.ty.R; for (const [x, y, r] of Z.posts) { const X = x - a.cx, Y = y - a.cy; if (X * X + Y * Y > (R + r) ** 2) continue; const u = X * a.c + Y * a.sn, w = Y * a.c - X * a.sn, du = hl + r - Math.abs(u), dw = hw + r - Math.abs(w); if (du > 0 && dw > 0) { const f = du < dw, g = Math.sign(f ? u : w) || 1; this.push(a, f ? -a.c * g : a.sn * g, f ? -a.sn * g : -a.c * g, x, y, Math.min(du, dw)); hit = true; } }
    for (const { p, x0, x1, y0, y1 } of Z.walls) { if (a.cx + R < x0 || a.cx - R > x1 || a.cy + R < y0 || a.cy - R > y1) continue; let pen = 0, nx = 0, ny = 0, px = 0, py = 0;
      for (let k = 0; k < 9; k++) { if (k === 4) continue; const u = (k % 3 - 1) * hl, w = ((k / 3 | 0) - 1) * hw, X = a.cx + u * a.c - w * a.sn, Y = a.cy + u * a.sn + w * a.c; if (!within(X, Y, p)) continue; let d = 1e9, ex = 0, ey = 0; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const dx = p[i][0] - p[j][0], dy = p[i][1] - p[j][1], t = clamp(((X - p[j][0]) * dx + (Y - p[j][1]) * dy) / (dx * dx + dy * dy), 0, 1), qx = p[j][0] + dx * t - X, qy = p[j][1] + dy * t - Y, q = Math.hypot(qx, qy); if (q < d) { d = q; ex = qx; ey = qy; } } if (d > pen) { pen = d; nx = ex / d; ny = ey / d; px = X; py = Y; } } // a corner of the car inside the building
      for (const q of p) { const X = q[0] - a.cx, Y = q[1] - a.cy, u = X * a.c + Y * a.sn, w = Y * a.c - X * a.sn, du = hl - Math.abs(u), dw = hw - Math.abs(w), g = Math.min(du, dw); if (g > pen) { const f = du < dw, s = Math.sign(f ? u : w) || 1; pen = g; nx = f ? -a.c * s : a.sn * s; ny = f ? -a.sn * s : -a.c * s; px = q[0]; py = q[1]; } } // a corner of the building inside the car
      if (pen > 0) { this.push(a, nx, ny, px, py, pen); hit = true; } } return hit;
  }
  push(a, nx, ny, px, py, pen) { // hit something that cannot move: normal (nx, ny) points at the car
    this.loose(a); const t = a.ty, rx = px - a.x - a.c * t.b, ry = py - a.y - a.sn * t.b, ux = a.vx - a.w * ry, uy = a.vy + a.w * rx, vn = ux * nx + uy * ny; if (vn < 0) { const e = vn < -.5 ? .15 : 0, c = rx * ny - ry * nx, j = -(1 + e) * vn / (1 / t.m + c * c / t.I), tx = -ny, ty = nx, d = rx * ty - ry * tx, jt = clamp(-(ux * tx + uy * ty) / (1 / t.m + d * d / t.I), -.5 * j, .5 * j), ix = j * nx + jt * tx, iy = j * ny + jt * ty; a.vx += ix / t.m; a.vy += iy / t.m; a.w += (rx * iy - ry * ix) / t.I; if (vn < -.8 && this.t - a.hitT > .5 && this.onContact) this.onContact(a, null, px, py, -vn); a.hitT = this.t; if (vn < -1.4) a.hold = Math.max(a.hold, this.t + (this.cfg.crashHold ?? 40)); }
    a.x += nx * (pen + .004); a.y += ny * (pen + .004); this.place(a);
  }
  pair(a, b, dx, dy) { // separating-axis test for two boxes
    const al = a.ty.L / 2, aw = a.ty.W / 2, bl = b.ty.L / 2, bw = b.ty.W / 2, C = Math.abs(a.c * b.c + a.sn * b.sn), S = Math.abs(a.c * b.sn - a.sn * b.c); let best = -1e9, nx = 0, ny = 0;
    for (let k = 0; k < 4; k++) { const v = k < 2 ? a : b, x = k & 1 ? -v.sn : v.c, y = k & 1 ? v.c : v.sn, d = dx * x + dy * y, r = k === 0 ? al + bl * C + bw * S : k === 1 ? aw + bl * S + bw * C : k === 2 ? bl + al * C + aw * S : bw + al * S + aw * C, sep = Math.abs(d) - r; if (sep > 0) return; if (sep > best) { best = sep; const g = d < 0 ? -1 : 1; nx = x * g; ny = y * g; } }
    let px = 0, py = 0, n = 0; for (let k = 0; k < 8; k++) { const v = k < 4 ? a : b, o = k < 4 ? b : a, u = (k & 1 ? 1 : -1) * v.ty.L / 2, w = (k & 2 ? 1 : -1) * v.ty.W / 2, x = v.cx + u * v.c - w * v.sn, y = v.cy + u * v.sn + w * v.c, ex = x - o.cx, ey = y - o.cy; if (Math.abs(ex * o.c + ey * o.sn) <= o.ty.L / 2 + .01 && Math.abs(ey * o.c - ex * o.sn) <= o.ty.W / 2 + .01) { px += x; py += y; n++; } }
    if (n) { px /= n; py /= n; } else { px = a.cx + dx / 2; py = a.cy + dy / 2; } this.bump(a, b, nx, ny, px, py, -best);
  }
  bump(a, b, nx, ny, px, py, pen) { // push apart with real momentum: heavier bodies move less
    this.loose(a); this.loose(b); const A = a.ty, B = b.ty, ax = px - a.x - a.c * A.b, ay = py - a.y - a.sn * A.b, bx = px - b.x - b.c * B.b, by = py - b.y - b.sn * B.b, rx = b.vx - b.w * by - a.vx + a.w * ay, ry = b.vy + b.w * bx - a.vy - a.w * ax, vn = rx * nx + ry * ny, ma = 1 / A.m, mb = 1 / B.m;
    if (vn < 0) { const e = vn < -.5 ? .2 : 0, ca = ax * ny - ay * nx, cb = bx * ny - by * nx, j = -(1 + e) * vn / (ma + mb + ca * ca / A.I + cb * cb / B.I); let tx = -ny, ty = nx, vt = rx * tx + ry * ty; const da = ax * ty - ay * tx, db = bx * ty - by * tx, jt = clamp(-vt / (ma + mb + da * da / A.I + db * db / B.I), -.45 * j, .45 * j), ix = j * nx + jt * tx, iy = j * ny + jt * ty;
      a.vx -= ix * ma; a.vy -= iy * ma; a.w -= (ax * iy - ay * ix) / A.I; b.vx += ix * mb; b.vy += iy * mb; b.w += (bx * iy - by * ix) / B.I; const hard = -vn; if (this.onTouch) this.onTouch(a, b, px, py, hard); if (hard > .25 && (this.t - a.hitT > 3 || this.t - b.hitT > 3)) { this.S.contacts++; this.contacts.push({ t: this.t, a: a.id, b: b.id, x: px, y: py, v: hard, J: j }); if (this.onContact) this.onContact(a, b, px, py, hard); }
      a.hitT = b.hitT = this.t; const wait = hard > 1.4 ? this.cfg.crashHold ?? 40 : hard > .25 ? 3 : 0; if (wait) { a.hold = Math.max(a.hold, this.t + wait); b.hold = Math.max(b.hold, this.t + wait); a.crash = b.crash = hard > 1.4; } }
    const k = (pen + .004) / (ma + mb); a.x -= nx * k * ma; a.y -= ny * k * ma; b.x += nx * k * mb; b.y += ny * k * mb; this.place(a); this.place(b); a.awake = b.awake = true;
  }
  post(a) { const x = M.POLICE.x - a.cx, y = M.POLICE.y - a.cy, u = x * a.c + y * a.sn, w = y * a.c - x * a.sn, r = .35, du = a.ty.L / 2 + r - Math.abs(u), dw = a.ty.W / 2 + r - Math.abs(w); if (du <= 0 || dw <= 0) return; this.loose(a); const f = du < dw, g = Math.sign(f ? u : w), nx = f ? a.c * g : -a.sn * g, ny = f ? a.sn * g : a.c * g, vn = a.vx * nx + a.vy * ny; if (vn > 0) { a.vx -= 1.1 * vn * nx; a.vy -= 1.1 * vn * ny; } a.x -= nx * Math.min(du, dw); a.y -= ny * Math.min(du, dw); this.place(a); }

  /* ---------- walkers ---------- */
  walk() {
    const c = this.cfg, W = this.walkers, r = this.pedR; for (const k in this.pedT) while (c.walkers > 0 && this.pedT[k] <= this.t) { this.pedT[k] -= Math.log(1 - r()) * 3600 / c.walkers; const far = r() < .5, list = far ? [...M.RULES.walk[k]].reverse() : M.RULES.walk[k]; W.push({ id: this.nextId++, group: k, list, i: 0, far, on: null, u: 0, l: (r() - .5) * 3.4, v: 1.15 + .35 * r(), dir: 1, x: 0, y: 0, t0: this.t, hue: r(), wait: true, back: r() * 2.5, side: 0, go: 0 }); if (c.bridge) { W.pop(); this.S.walkers++; this.S.people++; this.S.lostWalk += c.bridge; } }
    for (let i = W.length - 1; i >= 0; i--) { const p = W[i], id = p.list[p.i], z = this.cross[id], L = z.len ||= Math.hypot(z.b[0] - z.a[0], z.b[1] - z.a[1]), ux = (z.b[0] - z.a[0]) / L, uy = (z.b[1] - z.a[1]) / L; p.dir = p.far !== !!p.home ? -1 : 1;
      if (p.wait) { const left = this.walkLeft(p.group), need = M.RULES.need[p.group] || L / p.v; p.u = p.far ? L + .5 + p.back : -.5 - p.back; if (left > need * .45 && left > 4 && (p.i || this.R() < .06)) { p.wait = false; p.on = id; } if (!p.link) { p.link = false; } } else if (p.link) { p.k += p.v * DT / p.kl; if (p.k >= 1) { p.link = null; p.i++; const n = this.cross[p.list[p.i]], nl = n.len ||= Math.hypot(n.b[0] - n.a[0], n.b[1] - n.a[1]); p.u = p.far ? nl : 0; p.on = p.list[p.i]; p.l *= .6; } else { p.x = p.link[0] + (p.link[2] - p.link[0]) * p.k; p.y = p.link[1] + (p.link[3] - p.link[1]) * p.k; continue; } } else {
        let sp = p.v * (this.walkLeft(p.group) < 0 ? 1.35 : 1); const nx = p.u + p.dir * sp * DT, X = z.a[0] + ux * (nx + p.dir * .3) - uy * p.l, Y = z.a[1] + uy * (nx + p.dir * .3) + ux * p.l; const h = this.feel(p, X, Y, ux * p.dir, uy * p.dir, sp); if (h === 1) sp = 0; else if (h === 3) sp = -.9; else if (h) { sp = 0; const l = p.l + h * .9 * DT; if (Math.abs(l) > 5 && Math.abs(l) > Math.abs(p.l)) p.side = -p.side; else p.l = l; } p.u += p.dir * sp * DT; p.sp = sp; if (h === 0) p.jam = Math.max(0, (p.jam || 0) - DT * 4); else if ((p.jam = (p.jam || 0) + DT) > 45) { p.jam = 0; p.home = !p.home; this.S.turned++; } if (p.home && (p.far ? p.u > L : p.u < 0)) { p.home = false; p.jam = 0; p.wait = true; p.on = null; p.back = .3; p.l = clamp(p.l, -1.7, 1.7); continue; }
        if (h === 0) p.l += clamp(clamp(p.l, -1.9, 1.9) - p.l, -.3 * DT, .3 * DT);
        if (p.far ? p.u < 0 : p.u > L) { if (p.i < p.list.length - 1) { const n = this.cross[p.list[p.i + 1]], e = p.far ? n.b : n.a, f = p.far ? z.a : z.b; p.link = [f[0], f[1], e[0], e[1]]; p.kl = Math.hypot(e[0] - f[0], e[1] - f[1]); p.k = 0; p.on = null; continue; } this.S.walkers++; this.S.people++; this.S.lostWalk += Math.max(0, this.t - p.t0 - (M.RULES.need[p.group] || L / p.v)); W.splice(i, 1); continue; } }
      p.x = z.a[0] + ux * p.u - uy * p.l; p.y = z.a[1] + uy * p.u + ux * p.l; }
  }
  feel(p, X, Y, dx, dy, sp) { // 0 free, 1 wait, 3 step back from a car that rolls, +-2 step sideways round a standing car
    const cx = clamp((X + HX) / HC | 0, 0, HW - 1), cy = clamp((Y + HY) / HC | 0, 0, HH - 1); for (let y = Math.max(0, cy - 1); y <= Math.min(HH - 1, cy + 1); y++) for (let x = Math.max(0, cx - 1); x <= Math.min(HW - 1, cx + 1); x++) for (let i = this.head[x + HW * y]; i >= 0; i = this.next[i]) { const v = this.V[i], ex = X - v.cx, ey = Y - v.cy, u = ex * v.c + ey * v.sn, w = ey * v.c - ex * v.sn, hl = v.ty.L / 2, hw = v.ty.W / 2;
      if (Math.abs(u) < hl + .35 && Math.abs(w) < hw + .3) { if (v.v > .4) { p.side = 0; return 3; } if (!p.side || p.sideOf !== v.id) { p.sideOf = v.id; const lat = -v.c * dy + v.sn * dx; p.side = (u > 0 ? 1 : -1) * (lat > 0 ? 1 : -1) || 1; } return p.side * 2; } if (v.v > 1.2) { const a = u - hl; if (a > 0 && a < v.v * 1.5 + .4 && Math.abs(w) < hw + .5) return 1; } } return 0;
  }

  /* ---------- one step of 0.05 s ---------- */
  step() {
    const V = this.V, k = this.n & 3; this.tickSignal(); if (k === 0) { this.arrive(); } this.hash(); if (k === 0) { this.box = V.filter(v => { const f = v.s + v.ty.wb + v.ty.fo - v.T.sStop; return f > -9 && v.s - v.ty.ro < v.T.sOut + 1 + v.T.zone; }); this.exits(); if (this.n % 20 === 0) this.officer(); if (this.n % 200 === 0) this.ring(); this.enter(); if (V.length !== this.next.length) this.hash(); this.happen(); }
    for (let i = 0; i < V.length; i++) { const v = V[i]; if ((v.id & 3) === k) { if (v.manual) this.hand(v); else this.drive(v); } }
    for (let i = 0; i < V.length; i++) { const v = V[i]; v.awake = v.mode === 1 || v.v !== 0 || v.cmd > 0 || v.gear < 0; if (!v.awake) continue; if (v.mode) this.slide(v); else this.roll(v); if (v.a < -4 && !v.hard) { v.hard = 1; this.S.hard++; if (this.onHard) this.onHard(v); } else if (v.a > -1) v.hard = 0; }
    this.touch(); this.walk();
    for (let i = V.length - 1; i >= 0; i--) { const v = V[i], T = v.T; if (!v.passed && v.s + v.ty.wb + v.ty.fo > T.sStop + 1) { v.passed = true; v.inT = this.t; this.nIn[T.a]--; } if (!v.out && v.s - v.ty.ro > T.sOut) { v.out = true; const S = this.S; S.pcu += v.bus ? 2 : 1; S[v.bus ? 'buses' : 'cars']++; S.people += v.people; S[v.bus ? 'busPeople' : 'carPeople'] += v.people; S.byMove[T.mv] = (S.byMove[T.mv] || 0) + (v.bus ? 2 : 1); } if (v.s - v.ty.ro > T.len + 1 || v.gone) { if (v.arr >= this.S.t0) this.S[v.bus ? 'busTrip' : 'carTrip'].push(this.t - v.arr); V.splice(i, 1); } }
    this.n++; this.t = this.n * DT; if (this.n % 20 === 0) this.measure();
  }
  run(sec) { const e = this.n + Math.round(sec / DT); while (this.n < e) this.step(); return this; }
  happen() { // planned events: a crash, or other settings
    for (const e of this.events) {
      if (!e.done && this.t >= e.t) { if (e.kind === 'set') { e.done = true; this.set(e.cfg); } else { const v = this.careless(); if (v) { v.blind = this.t + v.look + 1; e.v = v; e.done = true; } } }
      if (e.v && !e.hit && this.t - e.v.hitT < .3 && e.v.hold > this.t) { e.hit = true; e.at = this.t; for (const x of this.V) if (this.t - x.hitT < .3 && x.hold > this.t) { x.hold = this.t + e.len; x.crash = true; } }
      if (e.v && !e.hit && this.t > e.v.blind + .5) { e.done = false; e.v = null; }
    }
  }
  careless() { // whose driver would cause a crash in the middle by not looking for a few seconds (running a red light, or not seeing the car in front)?
    let best = null, bt = 5.5; const q = this.q; for (const v of this.V) { const d = v.T.sStop - v.s; if (v.bus || v.mode || v.manual || v.man || v.out || d > 75 || this.t < v.blind + 9 || (v.v < 3 && (v.why !== 'red' || v.gap < 9))) continue; const near = this.V.filter(j => j !== v && !j.mode && (j.cx - v.cx) ** 2 + (j.cy - v.cy) ** 2 < 4900), a = v.ty.L / 2, b = v.ty.W / 2;
      search: for (let t = .4; t < bt; t += .2) { v.T.path.at(Math.min(v.T.len, v.s + v.ty.mid + v.v * t + .7 * t * t), q); const x = q.x - q.s * v.off, y = q.y + q.c * v.off, c = q.c, s = q.s, w = v.v + 1.4 * t; for (const j of near) { const u = clamp(j.a, -2, 1.5), T = u < 0 ? Math.min(t, -j.v / u) : t; j.T.path.at(Math.min(j.T.len, j.s + j.ty.mid + j.v * T + u * T * T / 2), q); const X = q.x - q.s * j.off - x, Y = q.y + q.c * j.off - y; if (X * X + Y * Y > 90 || apart(X, Y, c, s, a, b, q.c, q.s, j.ty.L / 2, j.ty.W / 2) > -.3) continue; const z = j.v + u * T; if (x * x + y * y < 400 && Math.hypot(w * c - z * q.c, w * s - z * q.s) > 3) { bt = t; best = v; } break search; } } }
    if (best) best.look = bt; return best;
  }
  hand(v) { // you are driving: pedal 1 = go, -1 = brake, then reverse; wheel -1..1
    v.why = v.root = ''; v.by = null; v.gap = 1e9; if (v.dead) { v.cmd = -6; v.gear = 1; return; } const p = v.pedal; if (p > 0) { if (v.gear < 0) { v.cmd = 6; if (v.v > -.2) { v.gear = 1; } } else v.cmd = p * 2.8; } else if (p < 0) { if (v.gear > 0) { v.cmd = 7 * p; if (v.v < .2) v.gear = -1; } else v.cmd = v.v > -4 ? 1.6 * p : 0; } else v.cmd = Math.abs(v.v) < .1 ? 0 : -.5 * Math.sign(v.v);
    const g = v.gear, hl = v.ty.L / 2, hw = v.ty.W / 2, far = v.v * v.v / (1.1 * this.cfg.mu * G) + Math.abs(v.v) * .3 + .9, near = (x, y) => { const X = x - v.cx, Y = y - v.cy, u = (X * v.c + Y * v.sn) * g - hl, w = Math.abs(Y * v.c - X * v.sn); if (u > -.6 && u < 1 + .25 * Math.abs(v.v) && w < hw + .55) v.v = v.vx = v.vy = v.w = v.a = 0; return u > -.6 && u < far && w < hw + .55; }; // the car brakes by itself for people, and never runs into them
    if (this.walkers.some(p => near(p.x, p.y)) || (this.solid && this.solid.people.some(p => near(p[0], p[1])))) { v.cmd = Math.abs(v.v) > .3 ? -9 * Math.sign(v.v) : 0; if (Math.abs(v.v) <= .3 && !v.mode) v.v = 0; v.why = v.root = 'walk'; }
  }

  /* ---------- numbers, once a second ---------- */
  measure() {
    const S = this.S, c = this.cfg; S.samples++; let stuck = 0; const B = this.V.filter(v => v.passed && !v.out); if (B.some(v => v.dead || v.hold > this.t)) this.crashT = this.t; for (const v of B) S.still = Math.max(S.still, this.t - Math.max(v.moved, this.crashT || 0)); // longest standstill in the middle, not counting the time of a crash
    const far = { W: 0, E: 0, N: 0, S: 0 }; let full = 1e9;
    for (const v of this.V) { const T = v.T, f = Math.min(v.v0, T.vmax[clamp(v.s / T.path.h | 0, 0, T.path.n - 1)]), lost = clamp(1 - v.v / f, 0, 1); S[v.bus ? 'lostBus' : 'lostCar'] += lost * v.people; const sf = v.s + v.ty.wb + v.ty.fo; if (sf > T.sStop + 1.5 && v.s - v.ty.ro < T.sOut - 2 && v.v < .3 && v.stuck > 4 && this.light(T.mv, v.bus) === 0) stuck++; if (!v.passed && v.v < 2) far[T.from] = Math.max(far[T.from], T.sStop - v.s + v.ty.ro); if (T.to === M.RULES.watch && v.v < .5 && v.s > T.sOut) full = Math.min(full, v.s - v.ty.ro - T.sOut); }
    for (const k in this.wait) for (const d of this.wait[k]) { S[d.bus ? 'lostBus' : 'lostCar'] += d.people; } if (stuck) S.blocked++; S.boxStop += stuck; for (const k in far) S.queue[k] += far[k]; if (full < 35) S.exitFull++;
  }
  report() { // per hour
    const S = this.S, h = (this.t - S.t0) / 3600, q = {}; for (const k in S.queue) q[k] = S.queue[k] / Math.max(1, S.samples); let waiting = 0; for (const k in this.wait) waiting += this.wait[k].length;
    return { pcu: S.pcu / h, cars: S.cars / h, buses: S.buses / h, people: S.people / h, carPeople: S.carPeople / h, busPeople: S.busPeople / h, walkers: S.walkers / h, lostCar: S.lostCar / 60 / Math.max(1, S.carPeople), lostBus: S.lostBus / 60 / Math.max(1, S.busPeople), lostWalk: S.lostWalk / 60 / Math.max(1, S.walkers), lost: (S.lostCar + S.lostBus + S.lostWalk) / 60 / Math.max(1, S.people), blocked: S.blocked / Math.max(1, S.samples), exitFull: S.exitFull / Math.max(1, S.samples), queue: q, waiting, hard: S.hard / h, contacts: S.contacts / h, knots: S.knots / h, knotTime: S.knotTime / Math.max(1, S.samples), still: S.still, last: this.V.reduce((m, v) => v.passed && !v.out && !(v.hold > this.t) ? Math.max(m, this.t - Math.max(v.moved, this.crashT || 0)) : m, 0), pushed: S.pushed, turned: S.turned, byMove: Object.fromEntries(Object.entries(S.byMove).map(([k, v]) => [k, v / h])) };
  }
}
