/* Signal-free junction (right turns + median U-turn loops): small microscopic traffic model.
   Right-hand traffic. Car following: IDM. Lane changes: gap acceptance.
   Each direction d (+1 east, -1 west) uses its own frame: u = distance along travel,
   w = distance to the right of the centre line. world = d * (u, -w).
   Classic script, so index.html also opens straight from disk; Node can load it too. */
(function (root) {
  const G = {
    X: 490,                       // half length of the main road
    V: 300,                       // half length of the side road
    L: 240,                       // centre of the U-turn loops
    LANE: 3.6,
    W: [11, 15.2, 18.8, 22.4],    // lane centres: 0 = loop lane, 1-2 = through, 3 = right turn / entry
    A: [9.4, 5.8],                // side road lane centres: 0 = outer, 1 = inner
    R: 14,                        // right-turn radius
    VWEAVE: 11.2,                 // 40 km/h limit between the loops, where cars change lanes
    EXIT_FROM: -190, ENTRY_TO: 160,
  };
  G.UR = G.A[0] + G.R;            // u where right-turn curves meet the main road
  G.VT = G.W[3] + G.R;            // w where they meet the side road
  const Q = Math.PI / 2;

  const LINKS = {};
  for (const d of [1, -1]) {
    LINKS['M' + d] = { d, len: 2 * G.X, kind: 'M' };
    LINKS['I' + d] = { d, len: G.V - G.VT, kind: 'I' };
    LINKS['O' + d] = { d, len: G.V - G.VT, kind: 'O' };
    LINKS['RI' + d] = { d, len: Q * G.R, kind: 'RI' };
    LINKS['RO' + d] = { d, len: Q * G.R, kind: 'RO' };
    LINKS['U' + d] = { d, len: Math.PI * G.W[0], kind: 'U' };
  }
  const lerpLane = (arr, x) => {
    const i = Math.max(0, Math.min(arr.length - 2, Math.floor(x)));
    return arr[i] + (arr[i + 1] - arr[i]) * (x - i);
  };
  // position and heading on a link; lat = (fractional) lane number
  function pose(link, s, lat, off = 0) {
    const { d, kind } = LINKS[link];
    let u, w, h;                  // h = angle from +u towards +w
    if (kind === 'M') { u = s - G.X; w = lerpLane(G.W, lat); h = 0; }
    else if (kind === 'I') { u = lerpLane(G.A, lat); w = G.V - s; h = -Q; }
    else if (kind === 'O') { u = -lerpLane(G.A, lat); w = G.VT + s; h = Q; }
    else if (kind === 'RI') { const a = s / G.R; u = G.UR - G.R * Math.cos(a); w = G.VT - G.R * Math.sin(a); h = -Q + a; }
    else if (kind === 'RO') { const a = s / G.R; u = -G.UR + G.R * Math.sin(a); w = G.VT - G.R * Math.cos(a); h = a; }
    else { const a = s / G.W[0]; u = G.L + G.W[0] * Math.sin(a); w = G.W[0] * Math.cos(a); h = -a; }
    u -= off * Math.sin(h); w += off * Math.cos(h);   // off = metres to the right of the path
    return { x: d * u, y: -d * w, h: -h + (d < 0 ? Math.PI : 0) };
  }
  function laneRange(link, lane) {
    const k = LINKS[link];
    if (k.kind === 'M') {
      if (lane === 0) return [[G.X - G.L, G.X + G.L]];
      if (lane === 3) return [[G.X + G.EXIT_FROM, G.X - G.UR], [G.X + G.UR, G.X + G.ENTRY_TO]];
      return [[0, k.len]];
    }
    if (k.kind === 'I' && lane === 1) return [[0, k.len - 70]];
    if (k.kind === 'O' && lane === 1) return [[25, k.len]];
    return [[0, k.len]];
  }
  const laneEnd = (link, lane, s) => {
    for (const [a, b] of laneRange(link, lane)) if (s >= a - .01 && s <= b + .01) return b;
    return null;
  };

  const TYPES = {
    car:   { len: 4.5, wid: 1.85, v: 14.2, a: 1.9 },
    van:   { len: 5.6, wid: 2.0,  v: 13.4, a: 1.6 },
    bus:   { len: 11.5, wid: 2.5, v: 12.2, a: 1.1 },
    truck: { len: 8.0, wid: 2.4,  v: 12.5, a: 1.2 },
  };
  const VCURVE = { RI: 6.8, RO: 6.8, U: 6.0 };
  const T = 1.05, S0 = 2.0, B = 2.2;

  function idm(v, v0, a, gap, dv) {
    const free = 1 - Math.pow(v / v0, 4);
    if (gap === Infinity) return a * free;
    const ss = S0 + Math.max(0, v * T + v * dv / (2 * Math.sqrt(a * B)));
    return a * (free - Math.pow(ss / Math.max(gap, .1), 2));
  }

  // vehicles per hour
  const DEMAND = {
    main: { T: 900, R: 140, L: 170, U: 30 },   // each direction
    side: { T: 190, L: 110, R: 140 },          // each leg
  };

  class Sim {
    constructor({ seed = 7, demand = DEMAND, scale = 1 } = {}) {
      this.t = 0; this.cars = []; this.id = 0; this.seed = seed;
      this.stats = { spawned: 0, done: 0, missed: 0, missR: 0, missU: 0, delay: 0, stops: 0 };
      this.src = [];
      for (const d of [1, -1]) {
        for (const k in demand.main) this.src.push({ link: 'M' + d, k, q: demand.main[k] * scale / 3600 });
        for (const k in demand.side) this.src.push({ link: 'I' + d, k, q: demand.side[k] * scale / 3600 });
      }
      this.queue = { 'M1': [], 'M-1': [], 'I1': [], 'I-1': [] };
    }
    rnd() { // mulberry32
      let t = this.seed += 0x6D2B79F5;
      t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61);
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    }
    static goals(link, k) {       // what to do on each main-road pass
      if (link[0] === 'M') return { T: ['T'], R: ['R'], L: ['U', 'R'], U: ['U', 'T'] }[k];
      return { T: ['U', 'R'], L: ['U', 'T'], R: ['T'] }[k];
    }
    request(link, k, extra = {}) {
      const r = this.rnd();
      const type = extra.type || (r < .84 ? 'car' : r < .92 ? 'van' : r < .97 ? 'bus' : 'truck');
      this.queue[link].push({ link, k, type, color: this.rnd(), ...extra });
    }
    place(q) {
      const main = q.link[0] === 'M', first = Sim.goals(q.link, q.k)[0];
      const lanes = main ? (first === 'U' ? [1] : first === 'R' ? [2] : this.rnd() < .5 ? [1, 2] : [2, 1])
        : (this.rnd() < .5 ? [0, 1] : [1, 0]);
      const p = TYPES[q.type];
      for (const lane of lanes) {
        const last = (this.lists.get(q.link + ':' + lane) || [])[0];
        const gap = last ? last.s - (last.len + p.len) / 2 : Infinity;
        const v = Math.min(p.v, last ? last.v + 1 : 99);
        if (gap < S0 + 1.2 * v) continue;
        const c = { id: ++this.id, type: q.type, len: p.len, wid: p.wid, a: p.a, color: q.color, hero: q.hero || null,
          v0: p.v * (q.hero ? 1 : .92 + .16 * this.rnd()), link: q.link, lane, s: 0, v, acc: 0,
          lat: lane, from: lane, lc: 1, cool: 0, goals: Sim.goals(q.link, q.k).slice(), t0: this.t, k: q.k, stopped: false };
        this.cars.push(c); this.stats.spawned++;
        return true;
      }
      return false;
    }
    index() {
      const m = this.lists = new Map();
      const add = (k, c) => { const l = m.get(k); l ? l.push(c) : m.set(k, [c]); };
      for (const c of this.cars) {
        add(c.link + ':' + c.lane, c);
        if (c.lc < .75 && c.from !== c.lane) add(c.link + ':' + c.from, c);
      }
      for (const l of m.values()) l.sort((p, q) => p.s - q.s);
    }
    next(c) {                     // link after this one, if the car is in the right lane for it
      const { kind, d } = LINKS[c.link];
      if (kind === 'M') {
        const g = c.goals[0];
        if (g === 'U' && c.lane === 0) return ['U' + d, 0, G.X + G.L];
        if (g === 'R' && c.lane === 3 && c.s < G.X) return ['RO' + d, 0, G.X - G.UR];
        return null;
      }
      if (kind === 'I') return c.lane === 0 ? ['RI' + d, 0, LINKS[c.link].len] : null;
      if (kind === 'RI') return ['M' + d, 3, LINKS[c.link].len];
      if (kind === 'RO') return ['O' + d, 0, LINKS[c.link].len];
      if (kind === 'U') return ['M' + -d, 0, LINKS[c.link].len];
      return null;
    }
    static start(link, lane) { return link[0] === 'M' ? (lane === 0 ? G.X - G.L : G.X + G.UR) : 0; }
    want(c) {                     // lane the car would like to be in now
      const { kind } = LINKS[c.link], u = c.s - G.X, g = c.goals[0];
      if (kind === 'I') return c.s > 60 ? 0 : c.lane;
      if (kind === 'O') return c.lane === 0 && c.s > 30 && c.id % 2 ? 1 : c.lane;
      if (kind !== 'M') return c.lane;
      if (g === 'U') return u > 15 ? 0 : Math.min(c.lane, 1) || 1;
      if (g === 'R') return u > G.EXIT_FROM + 5 ? 3 : 2;
      return c.lane === 0 ? 1 : c.lane === 3 ? 2 : c.lane;
    }
    neighbours(link, lane, s, self) {
      let lead = null, foll = null;
      for (const o of this.lists.get(link + ':' + lane) || []) {
        if (o === self) continue;
        if (o.s >= s) { lead = o; break; }
        foll = o;
      }
      return [lead, foll];
    }
    gapAhead(c, self = c) {
      const [l] = this.neighbours(c.link, c.lane, c.s, self);
      if (l) return [l.s - c.s - (l.len + c.len) / 2, l.v];
      let n = this.next(c), dist = 0, at = c.s;
      const probe = { ...c };
      for (let i = 0; i < 2 && n; i++) {
        dist += n[2] - at;
        const st = Sim.start(n[0], n[1]);
        const first = (this.lists.get(n[0] + ':' + n[1]) || []).find(o => o !== self && o.s >= st - 6);
        if (first) return [dist + first.s - st - (first.len + c.len) / 2, first.v];
        probe.link = n[0]; probe.lane = n[1]; probe.s = st; at = st;
        n = LINKS[n[0]].kind === 'M' ? null : this.next(probe);
      }
      return [Infinity, 0];
    }
    speedLimit(c) {               // brake in time for curves
      const k = LINKS[c.link].kind;
      let v = VCURVE[k] || c.v0;
      const slow = c.type === 'bus' || c.type === 'truck' ? .85 : 1;
      if (VCURVE[k]) v *= slow;
      const n = this.next(c);
      if (n && VCURVE[LINKS[n[0]].kind]) {
        const vc = VCURVE[LINKS[n[0]].kind] * slow;
        v = Math.min(v, Math.sqrt(vc * vc + 2 * 1.6 * Math.max(0, n[2] - c.s)));
      }
      if (LINKS[c.link].kind === 'M' && Math.abs(c.s - G.X) < G.L + 40) v = Math.min(v, G.VWEAVE * c.v0 / 14.2);
      return Math.max(1, Math.min(v, c.v0));
    }
    step(dt = .1) {
      this.t += dt;
      this.index();
      for (const s of this.src) if (this.rnd() < s.q * dt) this.request(s.link, s.k);
      for (const k in this.queue) {
        const q = this.queue[k];
        if (q.length && this.place(q[0])) { q.shift(); this.index(); }
      }
      const cap = new Map();      // courtesy braking for cars that need to merge
      for (const c of this.cars) {
        c.v0now = this.speedLimit(c);
        const [gap, lv] = this.gapAhead(c);
        c.acc = idm(c.v, c.v0now, c.a, gap, c.v - lv);
        if (c.v > c.v0now + .3) c.acc = Math.min(c.acc, -Math.min(3, (c.v - c.v0now) * 1.5));
        // lane that ends
        const end = laneEnd(c.link, c.lane, c.s), k = LINKS[c.link].kind;
        const lastLane = end !== null && end < LINKS[c.link].len - .01;
        if (lastLane && !this.next(c)) c.acc = Math.max(-5, Math.min(c.acc, idm(c.v, c.v0now, c.a, end - c.s - c.len / 2, c.v)));
        // lane change
        c.cool -= dt;
        const want = this.want(c);
        c.blink = Math.sign(want - c.lane) * (k === 'I' || k === 'O' ? -1 : 1);
        if (want !== c.lane && c.lc >= 1) {
          const nl = c.lane + Math.sign(want - c.lane), e2 = laneEnd(c.link, nl, c.s);
          const target = c.goals[0] === 'U' ? G.X + G.L : c.goals[0] === 'R' ? G.X - G.UR : (end ?? c.s + 200);
          const left = k === 'M' ? target - c.s : k === 'I' ? (end ?? 0) - c.s : 99;
          const urgent = Math.max(0, Math.min(1, 1 - left / 130));
          if (e2 !== null && e2 - c.s > 8) {
            const [l, f] = this.neighbours(c.link, nl, c.s, c);
            const [gl, vl] = this.gapAhead({ ...c, lane: nl }, c);   // also looks into the curve ahead
            const gf = f ? c.s - f.s - (f.len + c.len) / 2 : Infinity;
            const okL = gl > .8 + .28 * c.v && (gl === Infinity || c.v < 2 || idm(c.v, c.v0now, c.a, gl, c.v - vl) > -2.5 - 1.5 * urgent);
            const okF = gf > .8 + .28 * (f ? f.v : 0) && (!f || f.v < 2 || idm(f.v, f.v0now || f.v0, f.a, gf, f.v - c.v) > -2.2 - 1.6 * urgent);
            if (okL && okF && c.cool <= 0) {
              c.from = c.lane; c.lane = nl; c.lc = 0; c.cool = .6;
              const key = c.link + ':' + nl, list = this.lists.get(key) || [];
              list.push(c); list.sort((p, q) => p.s - q.s); this.lists.set(key, list);
            } else if (left < 190) {
              // side by side: whoever is behind eases off to open a gap
              if (l && gl <= 3 && c.v > 6) c.acc = Math.min(c.acc, -1.3);
              if (f && gf <= 3 && f.v > 6) cap.set(f, Math.min(cap.get(f) ?? 9, -1.3));
              if (gl > 3 && gl < 200 && c.v > 2.5) c.acc = Math.min(c.acc, Math.max(-1.6, idm(c.v, c.v0now, c.a, gl, c.v - vl)));
              if (f && gf > 3 && f.v > 2.5) cap.set(f, Math.min(cap.get(f) ?? 9, Math.max(-1.8, idm(f.v, f.v0, f.a, gf, f.v - c.v))));
            }
          }
          if (k === 'M' && c.goals[0] !== 'T' && left < 70) // slow down rather than miss the turn
            c.acc = Math.min(c.acc, Math.max(-2, (Math.max(4.5, Math.sqrt(16 + 2.4 * Math.max(0, left - 8))) - c.v)));
        }
      }
      for (const [c, a] of cap) c.acc = Math.min(c.acc, a);
      for (const c of this.cars) {
        c.acc = Math.max(-7, c.acc);
        const v = Math.max(0, c.v + c.acc * dt);
        c.s += (c.v + v) / 2 * dt; c.v = v;
        if (v < .5 && !c.stopped) { c.stopped = true; this.stats.stops++; }
        if (c.lc < 1) c.lc = Math.min(1, c.lc + dt / 2.3 * Math.min(1, v / 4 + .02));
        const e = c.lc * c.lc * (3 - 2 * c.lc);
        const lat = c.from + (c.lane - c.from) * e;
        c.yaw = Math.atan2((lat - c.lat) * G.LANE / dt, Math.max(v, 3)); c.lat = lat;
        c.off = (c.off || 0) * Math.exp(-dt * v / 7);
        this.advance(c);
      }
      const n = this.cars.length;
      this.cars = this.cars.filter(c => !c.gone);
      this.stats.done += n - this.cars.length;
    }
    advance(c) {
      const { kind, d } = LINKS[c.link], n = this.next(c);
      if (n && c.s >= n[2]) {
        const over = c.s - n[2];
        if (kind === 'M') c.off = (c.off || 0) + (c.lat - c.lane) * G.LANE;   // finish the lane change on the curve
        if (kind === 'M') c.goals.shift();
        c.link = n[0]; c.lane = c.from = c.lat = n[1]; c.lc = 1; c.yaw = 0;
        c.s = Sim.start(n[0], n[1]) + over;
        return;
      }
      if (kind === 'M') {         // missed the turn: go round again
        const u = c.s - G.X;
        if (c.goals[0] === 'R' && u > -G.UR && c.lane !== 3) { c.goals = ['U', 'U', 'R']; this.stats.missed++; this.stats.missR++; }
        if (c.goals[0] === 'U' && u > G.L && c.lane !== 0) { c.goals = ['T']; this.stats.missed++; this.stats.missU++; }
      }
      if ((kind === 'M' || kind === 'O') && c.s > LINKS[c.link].len) {
        c.gone = true; this.stats.delay += this.t - c.t0;
      }
    }
    snapshot() {
      return this.cars.map(c => {
        const p = pose(c.link, c.s, c.lat, c.off), side = LINKS[c.link].kind;
        const sgn = side === 'I' || side === 'O' ? 1 : -1;
        return { id: c.id, type: c.type, color: c.color, hero: c.hero, x: p.x, y: p.y, h: p.h + sgn * (c.yaw || 0),
          v: c.v, len: c.len, wid: c.wid, brake: c.acc < -.8, link: c.link, s: c.s };
      });
    }
  }
  root.Junction = { G, Sim, pose, TYPES, DEMAND };
})(globalThis);
