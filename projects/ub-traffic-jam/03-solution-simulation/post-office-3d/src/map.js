// True-scale map of the Central Post Office junction (J13), Ulaanbaatar.
// Units: metres. x = east, y = north. Origin = 47.916767 N, 106.916251 E.
// Traced from the satellite picture of 7 April 2026 (0.3 m per pixel) and checked
// against five other dates. Lane use and turn rules: OpenStreetMap + city news.

export const ORIGIN = { lat: 47.916767, lon: 106.916251 };
export const STEP = 1; // path sample spacing, m

/* ---------- paths ---------- */
export class Path {
  constructor(pts, smooth = true) {
    const p = smooth ? catmull(pts) : pts, cum = [0];
    for (let i = 1; i < p.length; i++) cum.push(cum[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
    const len = cum[cum.length - 1], n = Math.max(2, Math.round(len / STEP) + 1), h = len / (n - 1);
    this.len = len; this.n = n; this.h = h;
    this.x = new Float64Array(n); this.y = new Float64Array(n); this.c = new Float64Array(n); this.s = new Float64Array(n); this.k = new Float64Array(n);
    for (let i = 0, j = 0; i < n; i++) {
      const d = Math.min(len, i * h); while (j < cum.length - 2 && cum[j + 1] < d) j++;
      const t = (d - cum[j]) / Math.max(1e-9, cum[j + 1] - cum[j]);
      this.x[i] = p[j][0] + (p[j + 1][0] - p[j][0]) * t; this.y[i] = p[j][1] + (p[j + 1][1] - p[j][1]) * t;
    }
    for (let i = 0; i < n; i++) {
      const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), dx = this.x[b] - this.x[a], dy = this.y[b] - this.y[a], q = Math.hypot(dx, dy) || 1;
      this.c[i] = dx / q; this.s[i] = dy / q;
    }
    const raw = new Float64Array(n);
    for (let i = 0; i < n; i++) { const a = Math.max(0, i - 2), b = Math.min(n - 1, i + 2); raw[i] = Math.atan2(this.c[a] * this.s[b] - this.s[a] * this.c[b], this.c[a] * this.c[b] + this.s[a] * this.s[b]) / ((b - a) * h); }
    for (let i = 0; i < n; i++) { let t = 0, m = 0; for (let j = Math.max(0, i - 2); j <= Math.min(n - 1, i + 2); j++) { t += raw[j]; m++; } this.k[i] = t / m; }
  }
  at(s, o) {
    let f = s / this.h, i = f | 0; if (s < 0) { i = 0; } if (i > this.n - 2) i = this.n - 2; const t = f - i;
    o.x = this.x[i] + (this.x[i + 1] - this.x[i]) * t; o.y = this.y[i] + (this.y[i + 1] - this.y[i]) * t;
    const u = t < 0 ? 0 : t > 1 ? 1 : t; o.c = this.c[i] + (this.c[i + 1] - this.c[i]) * u; o.s = this.s[i] + (this.s[i + 1] - this.s[i]) * u;
    const q = 1 / Math.hypot(o.c, o.s); o.c *= q; o.s *= q; o.k = this.k[i]; return o;
  }
  project(x, y, guess) { // nearest arc length to a point, searched outward from a guess
    let i = guess === undefined ? -1 : Math.round(guess / this.h);
    if (i < 0) { let b = 1e18; for (let j = 0; j < this.n; j += 4) { const d = (this.x[j] - x) ** 2 + (this.y[j] - y) ** 2; if (d < b) { b = d; i = j; } } }
    i = Math.max(0, Math.min(this.n - 1, i)); const D = j => (this.x[j] - x) ** 2 + (this.y[j] - y) ** 2; let d = D(i);
    for (;;) { if (i + 1 < this.n && D(i + 1) < d) d = D(++i); else if (i > 0 && D(i - 1) < d) d = D(--i); else break; }
    return i * this.h + (x - this.x[i]) * this.c[i] + (y - this.y[i]) * this.s[i];
  }
  points(a = 0, b = this.len, every = 2) { b = Math.min(b, this.len); const o = {}, r = []; for (let s = a; s < b - every * .4; s += every) { this.at(s, o); r.push([o.x, o.y]); } this.at(b, o); r.push([o.x, o.y]); return r; }
}
function catmull(P) {
  if (P.length < 3) return P;
  const r = []; for (let i = 0; i < P.length - 1; i++) {
    const a = P[i - 1] || [2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1]], b = P[i], c = P[i + 1], d = P[i + 2] || [2 * c[0] - b[0], 2 * c[1] - b[1]];
    const L = Math.hypot(c[0] - b[0], c[1] - b[1]), n = Math.max(2, Math.ceil(L / 1.5));
    const la = Math.hypot(b[0] - a[0], b[1] - a[1]) || L, ld = Math.hypot(d[0] - c[0], d[1] - c[1]) || L;
    const m1 = [0, 1].map(q => L * ((b[q] - a[q]) / la * L + (c[q] - b[q]) / L * la) / (la + L)), m2 = [0, 1].map(q => L * ((c[q] - b[q]) / L * ld + (d[q] - c[q]) / ld * L) / (ld + L));
    for (let j = 0; j < n; j++) { const t = j / n, t2 = t * t, t3 = t2 * t; r.push([0, 1].map(q => (2 * t3 - 3 * t2 + 1) * b[q] + (t3 - 2 * t2 + t) * m1[q] + (-2 * t3 + 3 * t2) * c[q] + (t3 - t2) * m2[q])); }
  } r.push(P[P.length - 1]); return r;
}
export function hermite(p0, h0, p1, h1, k0 = 1, k1 = 1) {
  const L = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]), r = [], n = Math.ceil(L / 1.2);
  for (let j = 0; j <= n; j++) { const t = j / n, t2 = t * t, t3 = t2 * t; r.push([0, 1].map(q => (2 * t3 - 3 * t2 + 1) * p0[q] + (t3 - 2 * t2 + t) * L * k0 * h0[q] + (-2 * t3 + 3 * t2) * p1[q] + (t3 - t2) * L * k1 * h1[q])); }
  return r;
}
export function offset(pts, d) { // shift a polyline to its left by d metres
  const p = new Path(pts), r = [], put = i => r.push([p.x[i] - p.s[i] * d, p.y[i] + p.c[i] * d]);
  for (let i = 0; i < p.n - 2; i += 3) put(i); put(p.n - 1); return r;
}
const cut = (pts, f) => pts.filter(f), rev = p => [...p].reverse();

/* ---------- measured reference lines ---------- */
// Peace Avenue west: centre of the first eastbound lane (next to the centre line)
const W1 = [[-262, -11.6], [-250, -10], [-236, -8], [-220, -5.9], [-211, -4.8], [-198, -3.1], [-180, -1.6], [-165, -.9], [-150, -.3], [-135, .3], [-120, .9], [-105, 1.6], [-90, 2.3], [-75, 2.9], [-60, 3.3], [-48.8, 3.4]];
// Peace Avenue east: kerb lane westbound (bus lane), from the next junction (J16) to the stop line
const E5 = [[236, 44.6], [225, 42.5], [215, 40.9], [203, 39.1], [190, 38], [175, 37], [163, 36], [153, 34.9], [129, 32], [112, 29.9], [103, 28.8], [91, 27.3], [77.5, 25.6], [64, 23.8], [51, 22.1], [37, 20.2], [31.4, 19.4]];
// Peace Avenue east: kerb lane eastbound (bus lane), leaving the junction
const EK = [[37.2, -17.2], [41, -16.3], [60, -11.7], [71, -8.9], [92, -3.9], [106, -.6], [124, 3.7], [139, 7.6], [152, 10.9], [165, 13.6], [178, 15.9], [190, 18], [205, 20.7], [225, 24.4], [245, 28.2]];
// centre lines (between the two directions) of the north and south roads, outward
const NC = [[5.95, 28.6], [6.9, 37], [9, 50], [10.7, 60], [11.8, 71], [12.9, 85], [12.3, 100], [10.3, 119], [7.3, 140], [3.2, 168], [-1.5, 200], [-5.5, 230]];
const SC = [[-12.35, -44.8], [-14.7, -60], [-16.7, -70], [-18.5, -80], [-20.8, -90], [-23.2, -100], [-25.6, -110], [-28, -120], [-30, -132], [-32.2, -145], [-34.8, -158], [-38.3, -176], [-41, -190], [-43.5, -203]];
export const REF = { W1, E5, EK, NC, SC };

/* ---------- lanes ---------- */
// Every lane is a reference line plus a sideways shift (left = +). Shifts may change along the lane:
// [distance from the stop line (in) or from the exit (out), shift] pairs, joined smoothly.
const IN = { W: W1, E: E5, N: rev(NC), S: rev(SC) }, OUT = { W: rev(W1), E: EK, N: NC, S: SC };
const LANES_IN = {
  Wi1: ['W', 0], Wi2: ['W', -3.15], Wi3: ['W', -6.3], Wi4: ['W', [[46, -6.3], [24, -9.45]]],
  Ei5: ['E', 0], Ei4: ['E', [[170, 3.4], [203, 3.15]]], Ei3: ['E', [[170, 6.75], [203, 6]]], Ei2: ['E', [[203, 6], [170, 6.75], [147, 6.75], [122, 10.2]]], Ei1: ['E', [[203, 6], [170, 6.75], [147, 6.75], [124, 10.2], [118, 10.2], [95, 13.65]]],
  Ni1: ['N', -1.5], Ni2: ['N', -4.5], Ni3: ['N', -7.5], Ni4: ['N', -10.5],
  Si1: ['S', -1.55], Si2: ['S', -4.6], Si3: ['S', -7.7], Si4: ['S', [[66, -7.7], [44, -10.75]]],
};
const LANES_OUT = {
  Wo1: ['W', -3.4], Wo2: ['W', -6.55], Wo3: ['W', -9.75], Eo0: ['E', [[128, 6.2], [152, 9.1], [175, 8.7]]], Eo1: ['E', [[128, 6.2], [175, 5.8]]], Eo2: ['E', [[128, 3.1], [175, 2.95]]], Eo3: ['E', 0],
  No1: ['N', -1.6], No2: ['N', -4.8], So1: ['S', -2], So2: ['S', -5.9], So3: ['S', -9.1],
};
const clamp01 = t => Math.max(0, Math.min(1, t)), smooth = t => (t = Math.max(0, Math.min(1, t)), t * t * (3 - 2 * t));
export function shiftAt(o, d) { // o: number or [[distance, shift], ...]
  if (typeof o === 'number') return o; const q = [...o].sort((a, b) => a[0] - b[0]); if (d <= q[0][0]) return q[0][1];
  for (let i = 1; i < q.length; i++) if (d <= q[i][0]) return q[i - 1][1] + (q[i][1] - q[i - 1][1]) * smooth((d - q[i - 1][0]) / (q[i][0] - q[i - 1][0]));
  return q[q.length - 1][1];
}
const refs = {}; const refPath = (k, pts) => refs[k] || (refs[k] = new Path(pts));
export function lanePoints(id) { // points of a lane in the driving direction
  const inn = id in LANES_IN, [leg, o] = (inn ? LANES_IN : LANES_OUT)[id], p = refPath(leg + (inn ? 'i' : 'o'), (inn ? IN : OUT)[leg]), r = [], q = {};
  for (let i = 0; i <= Math.round(p.len / 3); i++) { const s = p.len * i / Math.round(p.len / 3); p.at(s, q); const d = shiftAt(o, inn ? p.len - s : s); r.push([q.x - q.s * d, q.y + q.c * d]); }
  return r;
}
export const laneIds = { in: Object.keys(LANES_IN), out: Object.keys(LANES_OUT) };

/* ---------- turns through the box ---------- */
const V = { // via points that keep turning paths off kerbs, the median nose and the police spot in the middle
  'Wi4>So2': [[-37.5, -6.6], [-29, -8.7], [-22.8, -13.2], [-18.9, -19.4], [-17.1, -27], [-17.1, -36]],
  'Si4>Eo2': [[-.6, -39], [2.2, -33.2], [6.8, -28.5], [13.6, -24.3], [21.6, -20.2], [29.6, -16.5]],
  'Ei5>No2': [[25.6, 18.5], [21, 18.1], [17.1, 18.8], [13.8, 20.9], [11.8, 24.2]],
  'Ni4>Wo2': [[-5.6, 25.2], [-7.2, 21.9], [-10.7, 18.5], [-16.8, 15.4], [-24, 13.2], [-34, 11.3]],
  'Ni1>Eo2': [[4.3, 16], [5.7, 4], [10.4, -5.6], [19, -11.6], [28, -14]], 'Ni1>Eo1': [[4.6, 16], [6.6, 5], [11.8, -3.6], [20, -8.9], [28.6, -11]],
  'Si1>Wo1': [[-8.3, -30], [-9.6, -15], [-15.4, -3.4], [-25.6, 3.6], [-36, 6.4]], 'Si1>Wo2': [[-8, -30], [-8.6, -14.4], [-13.6, -1.4], [-24, 6.4], [-35, 9.4]],
  'Ni2>So1': [[-1.6, 16], [-6.2, 2], [-10.2, -15], [-13, -31]], 'Ni3>So2': [[-4.7, 16], [-9.6, 2], [-13.9, -15], [-17, -31]],
  'Si2>No1': [[-3.4, -26], [1, -10], [3.4, 3], [5.6, 16]], 'Si3>No2': [[-.3, -26], [4.1, -10], [6.6, 3], [8.8, 16]],
};
export function connectorPoints(a, b, A, B) {
  const v = V[a + '>' + b], n = A.length - 1, dir = (p, q) => { const x = q[0] - p[0], y = q[1] - p[1], l = Math.hypot(x, y); return [x / l, y / l]; };
  const p0 = A[n], h0 = dir(A[n - 1], A[n]), p1 = B[0], h1 = dir(B[0], B[1]); if (!v) return hermite(p0, h0, p1, h1);
  const e = 2.5; return new Path([p0, [p0[0] + h0[0] * e, p0[1] + h0[1] * e], ...v, [p1[0] - h1[0] * e, p1[1] - h1[1] * e], p1]).points(0, Infinity, 1);
}

/* ---------- movements and tracks ---------- */
// movement: which way, and the [approach lane, exit lane] pairs that serve it, listed from left to right
export const MOVES = {
  WE: { turn: 'S', legs: 'WE', pairs: [['Wi1', 'Eo0'], ['Wi1', 'Eo1'], ['Wi2', 'Eo2'], ['Wi3', 'Eo3']] }, WS: { turn: 'R', legs: 'WS', pairs: [['Wi4', 'So2']] },
  EW: { turn: 'S', legs: 'EW', pairs: [['Ei3', 'Wo1'], ['Ei4', 'Wo2'], ['Ei5', 'Wo3']] }, ES: { turn: 'L', legs: 'ES', pairs: [['Ei1', 'So1'], ['Ei2', 'So2']] }, EN: { turn: 'R', legs: 'EN', pairs: [['Ei5', 'No2']] },
  NS: { turn: 'S', legs: 'NS', pairs: [['Ni2', 'So1'], ['Ni3', 'So2']] }, NE: { turn: 'L', legs: 'NE', pairs: [['Ni1', 'Eo1'], ['Ni1', 'Eo2']] }, NW: { turn: 'R', legs: 'NW', pairs: [['Ni4', 'Wo2']] },
  SN: { turn: 'S', legs: 'SN', pairs: [['Si2', 'No1'], ['Si3', 'No2']] }, SW: { turn: 'L', legs: 'SW', pairs: [['Si1', 'Wo1'], ['Si1', 'Wo2']] }, SE: { turn: 'R', legs: 'SE', pairs: [['Si4', 'Eo2']] },
};
const GX = 275, GY = 215, GW = 540, GH = 460; // 1 m lookup grid: x from -275, y from -215
export class Track { // one full way through the model: approach + turn + exit
  constructor(mv, a, b, i, cross = CROSS) {
    const A = lanePoints(a), B = lanePoints(b), C = connectorPoints(a, b, A, B); this.id = a + '>' + b; this.mv = mv; this.a = a; this.b = b; this.order = i; this.turn = MOVES[mv].turn; this.from = MOVES[mv].legs[0]; this.to = MOVES[mv].legs[1];
    const pts = [...new Path(A).points(0, Infinity, 1), ...C.slice(1), ...new Path(B).points(0, Infinity, 1).slice(1)], p = this.path = new Path(pts, false); this.len = p.len;
    this.sStop = p.project(...A[A.length - 1]); this.sOut = p.project(...B[0]); this.out = b; this.lead = this.zone = 0; this.base = 0; // out, lead: which queue an exit lane belongs to; zone: how far after the junction side roads still join
    const g = this.near = new Int16Array(GW * GH).fill(-1), best = new Float32Array(GW * GH).fill(49); // nearest path sample within 7 m
    for (let k = 0; k < p.n; k++) { const cx = Math.floor(p.x[k] + GX), cy = Math.floor(p.y[k] + GY); for (let u = Math.max(0, cx - 7); u <= Math.min(GW - 1, cx + 7); u++) for (let w = Math.max(0, cy - 7); w <= Math.min(GH - 1, cy + 7); w++) { const d = (u + .5 - GX - p.x[k]) ** 2 + (w + .5 - GY - p.y[k]) ** 2, q = w * GW + u; if (d < best[q]) { best[q] = d; g[q] = k; } } }
    this.limits(a, b); this.cross = [];
    for (const id in cross) { const z = cross[id], dx = z.b[0] - z.a[0], dy = z.b[1] - z.a[1], L = Math.hypot(dx, dy); let s0 = -1, s1 = -1, u0 = 1e9, u1 = -1e9; for (let k = 0; k < p.n; k++) { const x = p.x[k] - z.a[0], y = p.y[k] - z.a[1], u = (x * dx + y * dy) / L, w = Math.abs(x * dy - y * dx) / L; if (u > -1 && u < L + 1 && w <= z.w / 2) { if (s0 < 0) s0 = k * p.h; s1 = k * p.h; u0 = Math.min(u0, u); u1 = Math.max(u1, u); } } if (s0 >= 0) this.cross.push({ id, s0, s1, u0, u1 }); }
  }
  limits(a, b) { // how far a driver may move sideways from the lane centre and still be on this side of the road
    const p = this.path, n = p.n, L = this.limL = new Float32Array(n), R = this.limR = new Float32Array(n), X = this.open = new Float32Array(n), [leg, o] = LANES_IN[a], [out, q] = LANES_OUT[b];
    const inR = { W: d => d < 40 ? [0, -9.45] : [0, -6.3], E: d => [d < 95 ? 13.65 : d < 122 ? 10.2 : 6.75, 0], N: () => [-1.5, -10.5], S: d => [-1.55, d < 60 ? -10.75 : -7.7] }[leg];
    const outR = { W: () => [-3.4, -9.75], E: d => [d > 150 ? 8.7 : 6.2, 0], N: () => [-1.6, -4.8], S: () => [-2, -5.9] }[out];
    for (let i = 0; i < n; i++) { const s = i * p.h;
      const a0 = clamp01((s - this.sStop - 3) / 10), a1 = clamp01((this.sOut - 3 - s) / 14), w = Math.min(a0, a1); X[i] = 3.5 * w; // 'open': extra room in the middle of the junction
      if (w < .5 && s < (this.sStop + this.sOut) / 2) { const d = Math.max(0, this.sStop - s), r = inR(d), c = shiftAt(o, d); L[i] = Math.max(0, r[0] - c); R[i] = Math.min(0, r[1] - c); }
      else if (w < .5) { const d = Math.max(0, s - this.sOut), r = outR(d), c = shiftAt(q, d); L[i] = Math.max(0, r[0] - c); R[i] = Math.min(0, r[1] - c); }
      else { L[i] = this.turn === 'L' ? 1.5 : 3; R[i] = this.turn === 'R' ? 0 : -3; } }
  }
  locate(x, y, o) { // world point -> distance along the track (o.s) and sideways distance (o.d, left +). false when more than ~7 m away
    const u = (x + GX) | 0, w = (y + GY) | 0; if (u < 0 || w < 0 || u >= GW || w >= GH) return false; const k = this.near[w * GW + u]; if (k < 0) return false;
    const p = this.path, dx = x - p.x[k], dy = y - p.y[k], c = p.c[k], s = p.s[k]; o.s = k * p.h + dx * c + dy * s; o.d = dy * c - dx * s; o.c = c; o.sn = s; return true;
  }
}
export function buildTracks(opt = {}) {
  const T = {}, cross = crossings(opt.southExit3); for (const mv in MOVES) { let P = MOVES[mv].pairs; if (opt.southExit3) P = P.map(([a, b]) => a === 'Wi4' ? [a, 'So3'] : [a, b]).concat(mv === 'ES' ? [['Ei3', 'So3']] : []); P.forEach(([a, b], i) => { const t = new Track(mv, a, b, i, cross); T[t.id] = t; }); }
  return T;
}

/* ---------- kerbs, islands, crossings (drawing and pedestrians) ---------- */
const nx = (p, d) => offset(p, d);
export const KERB = {
  NW: [...nx(cut(W1, p => p[0] < -52), 11.35), [-40, 15], [-30, 15.4], [-22.8, 16.2], [-17.8, 17.3], [-11.8, 19.9], [-7.9, 23.8], [-6.1, 28], ...nx(cut(NC, p => p[1] > 30), 12.1)],
  NE: [...rev(nx(cut(NC, p => p[1] > 34), -6.45)), [12.4, 32], [13.2, 28.6], [14.8, 25.4], [17.6, 22.9], [21, 21.5], [25.4, 21], [31.4, 21.5], ...rev(nx(cut(E5, p => p[0] >= 37), -2))],
  SE: [...rev(nx(EK, -1.8)), [32, -20.2], [25, -22.9], [18, -26.3], [11.5, -30.2], [6.4, -33.5], [3, -36.8], [1.1, -40.4], [-.2, -45], ...nx(cut(SC, p => p[1] < -48), 12.35)],
  SW: [...rev(nx(cut(SC, p => p[1] < -46), -7.95)), [-19, -39], [-18.4, -32], [-18.8, -26], [-20.6, -19.8], [-24.2, -14.4], [-29.2, -10.5], [-36, -8.4], [-44, -7.8], [-49, -7.7], ...rev(nx(cut(W1, p => p[0] < -52), -11.1))],
};
export const CROSS = { // pedestrian crossings: centre line from side a to side b, and width
  N: { a: [-6.4, 25.4], b: [14.6, 25.6], w: 4.3 }, S: { a: [-19.2, -41], b: [1.4, -40.6], w: 4.6 },
  W: { a: [-44.8, -7.8], b: [-44.8, 14.9], w: 5 }, E1: { a: [28, 21.3], b: [28, 4], w: 4.4 }, E2: { a: [33.3, -8.8], b: [33.3, -19.7], w: 5 },
};
export const crossings = south3 => south3 ? { ...CROSS, S: { ...CROSS.S, a: [-23.6, -41.1], len: 0 } } : CROSS; // the third lane to the south makes that crossing longer
export function kerbSW(south3) { // kerb of the south-west corner; with a third lane it follows the new outer lane
  if (!south3) return KERB.SW; const A = lanePoints('Wi4'), B = lanePoints('So3'), C = connectorPoints('Wi4', 'So3', A, B), r = offset([...C.slice(0, -1), ...B], -1.85); return [...rev(r), ...rev(nx(cut(W1, p => p[0] < -52), -11.1))];
}
export const STOPLINES = { W: -48.8, E: 31.4, N: 28.6, S: -44.8 };
export const POLICE = { x: -1.7, y: 2.3, r: 2.3 }; // round marking with a post, seen on every date
export const BUSSTOP = { // stop zones, metres measured along the lane
  WB: { lane: 'Ei5', x0: 121, x1: 80 }, EB: { lane: 'Eo3', x0: 94, x1: 135 },
  WBfar: { lane: 'Wo3', x0: -78, x1: -119 }, EBfar: { lane: 'Eo3', x0: 150, x1: 191 },
};
export const BOX = [[-41, 14], [-18, 15.5], [-5.6, 21.5], [12.6, 22], [25, 19], [25, 3], [27, -9], [30, -18.5], [17, -25.8], [2, -36.5], [-18, -36.5], [-20.6, -19.8], [-29.2, -9.6], [-41, -7]];

/* ---------- rules of this junction: bus lanes, bus stops, crossings in two parts ---------- */
export const RULES = {
  watch: 'E', // the exit that fills up first
  walk: { N: ['N'], S: ['S'], W: ['W'], E: ['E1', 'E2'] }, need: { E: 26 }, // parts of each crossing; seconds for the one with an island
  allowed(v, T, s, c) { const d = T.sStop - s, e = s - T.sOut; if (d > 0) { if (T.a === 'Wi3') return !c.busLaneFull && d < 47; if (T.a === 'Ei5') return T.mv === 'EN' ? true : !c.busLaneFull && d < 66; return true; } if (T.b === 'Eo3' || T.b === 'Wo3') return e < 40; return true; },
  noBus: T => T.a === 'Wi1' || T.a === 'Wi2' || T.a === 'Ei3' || T.a === 'Ei4' || T.b === 'So3',
  less: T => T.b === 'Eo0' ? .4 : T.b === 'Eo1' && T.mv === 'NE' ? .3 : 0, // lanes that drivers like less
  merge: d => d.mv === 'EN' ? 'Ei4>Wo2' : null, // right turners come from the car lane and cross the bus lane
  mergeAt: [66, 30, 9], // metres before the stop line: from here they try, from here they slow down, here they wait
  exitStop: (k, c) => k === 'Eo3' ? c.stopEB[1] - 12 : k === 'Wo3' && c.farWB ? c.farWB[1] - 12 : 0,
  share(E) { if (E.Eo0 && E.Eo1) { E.Eo0.room = E.Eo1.room = Math.min(E.Eo0.room, E.Eo1.room); E.Eo0.box = E.Eo1.box = E.Eo0.box + E.Eo1.box; } }, // two turning paths into one lane
  stop: (T, c) => T.from === 'E' && T.to === 'W' ? (c.farWB ? [T.sOut + c.farWB[0], T.sOut + c.farWB[1]] : [T.sStop - c.stopWB[0], T.sStop - c.stopWB[1]]) : T.to === 'E' ? [T.sOut + c.stopEB[0], T.sOut + c.stopEB[1]] : null,
};
