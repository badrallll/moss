// Builds the map of a junction from measured lines: lanes, turns, islands, crossings and rules.
// Units: metres. x = east, y = north, origin = the middle of the junction. Lanes keep right.
import { Path, hermite, offset, shiftAt } from './map.js';

const GX = 285, GY = 245, GW = 570, GH = 490; // 1 m lookup grid round each path
const c01 = t => Math.max(0, Math.min(1, t));
export const rev = p => [...p].reverse(), cut = (p, f) => p.filter(f), side = offset;

export function makeSite(D) {
  const refs = {}, ref = (k, pts) => refs[k] || (refs[k] = new Path(pts));
  function lanePoints(id) { // points of a lane in the driving direction: a reference line, shifted sideways (left = +)
    const inn = id in D.lanesIn, [leg, o] = (inn ? D.lanesIn : D.lanesOut)[id], p = ref(leg + (inn ? 'i' : 'o'), (inn ? D.refIn : D.refOut)[leg]), r = [], q = {}, n = Math.round(p.len / 3);
    for (let i = 0; i <= n; i++) { const s = p.len * i / n; p.at(s, q); const d = shiftAt(o, inn ? p.len - s : s); r.push([q.x - q.s * d, q.y + q.c * d]); } return r;
  }
  function connector(a, b, A, B) {
    const v = (D.via || {})[a + '>' + b], n = A.length - 1, dir = (p, q) => { const x = q[0] - p[0], y = q[1] - p[1], l = Math.hypot(x, y); return [x / l, y / l]; };
    const p0 = A[n], h0 = dir(A[n - 1], A[n]), p1 = B[0], h1 = dir(B[0], B[1]); if (!v) return hermite(p0, h0, p1, h1); if (typeof v[0] === 'number') return hermite(p0, h0, p1, h1, ...v);
    const e = 2.5; return new Path([p0, [p0[0] + h0[0] * e, p0[1] + h0[1] * e], ...v, [p1[0] - h1[0] * e, p1[1] - h1[1] * e], p1]).points(0, Infinity, 1);
  }
  const span = (lanes, leg, d) => { let hi = -1e9, lo = 1e9; for (const k in lanes) if (lanes[k][0] === leg) { const x = shiftAt(lanes[k][1], d); hi = Math.max(hi, x); lo = Math.min(lo, x); } return [hi, lo]; }; // outer lanes of a road: how far a driver may move sideways
  class Track { // one full way through the model: approach + turn + exit
    constructor(mv, a, b, i, cross) {
      const m = D.moves[mv], A = lanePoints(a), B = lanePoints(b), C = connector(a, b, A, B); this.id = a + '>' + b; this.mv = mv; this.a = a; this.b = b; this.order = i; this.turn = m.turn; this.from = m.legs[0]; this.to = m.legs[1];
      const pts = [...new Path(A).points(0, Infinity, 1), ...C.slice(1), ...new Path(B).points(0, Infinity, 1).slice(1)], p = this.path = new Path(pts, false); this.len = p.len; this.sStop = p.project(...A[A.length - 1]); this.sGeo = p.project(...B[0]); this.sOut = this.sGeo + ((D.outAfter || {})[b] || 0); // the junction ends where the last side lane has joined
      this.out = (D.joins || {})[b] || b; this.lead = this.zone = 0; this.base = this.sOut; if (D.free && D.free[mv]) this.slow = [this.sStop + 6, this.sOut, 4.8]; // drivers slow down in a slip lane and look
      const g = this.near = new Int16Array(GW * GH).fill(-1), best = new Float32Array(GW * GH).fill(49);
      for (let k = 0; k < p.n; k++) { const cx = Math.floor(p.x[k] + GX), cy = Math.floor(p.y[k] + GY); for (let u = Math.max(0, cx - 7); u <= Math.min(GW - 1, cx + 7); u++) for (let w = Math.max(0, cy - 7); w <= Math.min(GH - 1, cy + 7); w++) { const d = (u + .5 - GX - p.x[k]) ** 2 + (w + .5 - GY - p.y[k]) ** 2, q = w * GW + u; if (d < best[q]) { best[q] = d; g[q] = k; } } }
      this.limits(a, b); this.cross = [];
      for (const id in cross) { const z = cross[id], dx = z.b[0] - z.a[0], dy = z.b[1] - z.a[1], L = Math.hypot(dx, dy); let s0 = -1, s1 = -1, u0 = 1e9, u1 = -1e9; for (let k = 0; k < p.n; k++) { const x = p.x[k] - z.a[0], y = p.y[k] - z.a[1], u = (x * dx + y * dy) / L, w = Math.abs(x * dy - y * dx) / L; if (u > -1 && u < L + 1 && w <= z.w / 2) { if (s0 < 0) s0 = k * p.h; s1 = k * p.h; u0 = Math.min(u0, u); u1 = Math.max(u1, u); } } if (s0 >= 0) this.cross.push({ id, s0, s1, u0, u1 }); }
    }
    limits(a, b) {
      const p = this.path, n = p.n, L = this.limL = new Float32Array(n), R = this.limR = new Float32Array(n), X = this.open = new Float32Array(n), [leg, o] = D.lanesIn[a], [out, q] = D.lanesOut[b], slip = !!(D.free && D.free[this.mv]);
      for (let i = 0; i < n; i++) { const s = i * p.h, w = Math.min(c01((s - this.sStop - 3) / 10), c01((this.sGeo - 3 - s) / 14)); X[i] = (slip ? .5 : 3.5) * w;
        if (w < .5) { const inn = s < (this.sStop + this.sGeo) / 2, d = Math.max(0, inn ? this.sStop - s : s - this.sGeo), r = inn ? span(D.lanesIn, leg, d) : span(D.lanesOut, out, d), c = shiftAt(inn ? o : q, d); L[i] = Math.max(0, r[0] - c); R[i] = Math.min(0, r[1] - c); }
        else { L[i] = slip ? .5 : this.turn === 'L' ? 1.5 : 3; R[i] = slip ? -.5 : this.turn === 'R' ? 0 : -3; } }
    }
    locate(x, y, o) {
      const u = (x + GX) | 0, w = (y + GY) | 0; if (u < 0 || w < 0 || u >= GW || w >= GH) return false; const k = this.near[w * GW + u]; if (k < 0) return false;
      const p = this.path, dx = x - p.x[k], dy = y - p.y[k], c = p.c[k], s = p.s[k]; o.s = k * p.h + dx * c + dy * s; o.d = dy * c - dx * s; o.c = c; o.sn = s; return true;
    }
  }
  const crossings = () => D.cross;
  const buildTracks = (c = {}) => { const T = {}; for (const mv in D.moves) (D.variant ? D.variant(mv, D.moves[mv].pairs, c) : D.moves[mv].pairs).forEach(([a, b], i) => { const t = new Track(mv, a, b, i, D.cross); T[t.id] = t; }); return T; };
  const none = () => 0, R = D.rules || {};
  const RULES = { backMax: 16, /* nobody is sent back further than this behind the stop line */ watch: 'E', mergeAt: [66, 30, 9], walk: Object.fromEntries(Object.keys(D.cross).map(k => [k, [k]])), need: {}, allowed: () => true, noBus: () => false, less: none, merge: () => null, exitStop: none, share: () => {}, stop: () => null, ...R };
  return { ...D, MOVES: D.moves, FREE: D.free, CROSS: D.cross, POLICE: { x: 1e5, y: 1e5, r: 0 }, RULES, lanePoints, connector, crossings, buildTracks, laneIds: { in: Object.keys(D.lanesIn), out: Object.keys(D.lanesOut) } };
}
