// South-east corner of Sukhbaatar Square (J16): Peace Avenue, University Street, Olympic Street.
// Origin = 47.917160 N, 106.919805 E. Traced from the satellite picture of 7 April 2026 (0.3 m per pixel),
// checked against 7 Oct 2025, 8 May 2025, 14 Oct 2023 and 22 June 2023. Lane use: OpenStreetMap.
import { makeSite, rev, cut, side } from './kit.js';

/* ---------- measured lines ---------- */
// Peace Avenue, west: centre of the first eastbound lane, from the Post Office junction to the stop line
const WI = [[-234, -51.2], [-210, -46.8], [-190, -43], [-170, -39.2], [-150, -35.3], [-135, -32.5], [-120, -29.3], [-100, -24], [-85, -20.2], [-70, -16.6], [-55, -13.2], [-43, -10.6], [-35, -8.9], [-26.8, -7.3]];
// Peace Avenue, west: kerb lane westbound (bus lane), leaving the junction
const WO = [[-27, 2.9], [-38, 1.5], [-50, -.2], [-62, -2], [-70, -3.2], [-80, -4.5], [-90, -5.8], [-100, -6.9], [-112, -8.5], [-128, -10.6], [-140, -12.1], [-160, -14.4], [-174, -16.1], [-187, -17.9], [-201, -19.9], [-214, -21.5], [-234, -24.2]];
// centre lines between the two directions, outward: Peace Avenue east, University Street, Olympic Street
const EC = [[20.5, 4.5], [25, 5.5], [50, 10.8], [75, 15.9], [100, 21], [120, 25.4], [142, 30.9], [170, 36.9], [200, 43.8], [213, 46.9], [240, 52.7]];
const NC = [[-14.3, 24.2], [-19, 31], [-24, 38.5], [-30, 47.3], [-34, 53.9], [-37.5, 61.5], [-40, 70], [-41.9, 80], [-43.2, 90], [-44.5, 100], [-46.3, 110], [-48.2, 120], [-50.9, 140], [-53, 160], [-55, 180], [-57, 200], [-60, 228]];
const SC = [[12.3, -20.3], [15, -30], [17.5, -40], [20, -50], [22.7, -60], [25.6, -72], [28.3, -82], [32, -92], [36, -102], [39.5, -110], [44, -120], [48.3, -130], [56.5, -150], [64.5, -168], [70, -180], [79, -200], [86, -215]];
// lanes that leave the main road before the signal: two from University Street to the west (NP, and NQ at the kerb), one from Olympic Street to the east
const NK = rev(cut(side(NC, 7.8), p => p[1] > 88)); // the kerb lane that they share before
const NP = [...NK, [-49.2, 81], [-47, 71], [-44.6, 61], [-42.6, 52], [-41.4, 44], [-40.9, 36], [-40.7, 28], [-40.7, 21], [-40.9, 15.4]];
const NQ = [...NK, [-49.6, 81], [-47.6, 71], [-46, 62], [-45.1, 52], [-44.8, 42], [-44.8, 32], [-44.9, 22], [-45.2, 15.4]];
const SQ = [...rev(cut(side(SC, 8), p => p[1] < -118)), [51, -115], [47, -106.8], [43.5, -98], [40.6, -89], [37.8, -78], [35.4, -67], [33, -55.5], [31, -45], [29.3, -35.5], [27.9, -26], [27.5, -18.5]];
export const REF = { WI, WO, EC, NC, SC, NP, NQ, SQ };

/* ---------- kerbs, islands, crossings ---------- */
const KERB = {
  NW: [...rev(side(cut(WO, p => p[0] < -68), -1.9)), [-62, 1.2], [-57, 3], [-52.5, 6], [-49.3, 10.5], [-47.6, 16], [-46.4, 24], [-46.3, 36], [-47, 50], [-48.3, 60], [-49.8, 70], ...side(cut(NC, p => p[1] > 78), 9.8)],
  NE: [...rev(side(cut(NC, p => p[1] > 62), -6.3)), [-29.6, 57.5], [-24.8, 50], [-15.3, 39], [-7, 29.6], [-2.6, 24.6], [2.2, 20.6], [8, 17.6], [15, 16.1], [21, 15.8], ...side(cut(EC, p => p[0] > 24), 9.7)],
  SE: [...rev(side(cut(EC, p => p[0] > 52), -9.9)), [45, -.7], [39, -3.1], [34.6, -6.6], [31.3, -11.5], [29.9, -17], [30.1, -24], [31.6, -31], [33.8, -40], [36.2, -50], [38.7, -60], [41.3, -70], [44.5, -82], [48.3, -95], [50.5, -102], [53.5, -112], [57, -122], ...side(cut(SC, p => p[1] < -132), 9.9)],
  SW: [...rev(side(cut(SC, p => p[1] < -46), -6.9)), [10.4, -40], [9, -34], [7.2, -28], [4.3, -22.6], [.5, -18.2], [-4.5, -15.7], [-10, -15.1], [-16, -15.4], [-22, -17.2], [-30, -19], ...rev(side(cut(WI, p => p[0] > -78 && p[0] < -33), -11.2)), ...rev(side(cut(WI, p => p[0] < -96), -8.1))],
};
const ISLANDS = [
  [[-36.3, 32.6], [-33.6, 29.6], [-28.9, 23], [-25.4, 17.6], [-23.3, 13.4], [-22.8, 9], [-29, 7.2], [-37.6, 5.8], [-38.4, 12], [-38.3, 24]],
  [[21.4, -4.6], [31.2, -2.1], [28.2, -6.6], [25.7, -11.5], [25, -15], [23.1, -10]],
  [[-229, -35], [-206, -33], [-190, -30.6], [-174, -28.8], [-166, -29.6], [-174, -36], [-190, -39.8], [-212, -44], [-230, -47.6]]];
const CROSS = { // from side a to side b, and width
  N: { a: [-24.8, 11.6], b: [-5.8, 23.2], w: 4.4 }, S: { a: [3.6, -21], b: [22, -9.7], w: 4.8 }, W: { a: [-20.6, -16.9], b: [-24.2, 7.8], w: 4.2 }, E: { a: [17.4, -4.6], b: [16.2, 15.9], w: 4.2 },
  P: { a: [-49, 10.4], b: [-38.2, 11], w: 4.4 }, Q: { a: [25.6, -11.2], b: [31.6, -11], w: 3.4 },
};

/* ---------- traffic of today ---------- */
const TODAY = {
  flows: { WE: 1300, WS: 470, EW: 1300, EN: 250, NS: 430, NE: 380, NW: 400, SN: 350, SW: 180, SE: 200 }, bus: { WE: 100, EW: 100, NS: 15, SN: 15, NW: 10 },
  plan: [{ g: 75, mv: ['WE', 'WS', 'EW', 'EN'], walk: ['N', 'S'], wg: 40 }, { g: 50, mv: ['NS', 'NE'], walk: ['W', 'Q'], wg: 36 }, { g: 40, mv: ['SN', 'SW'], walk: ['E', 'P'], wg: 34 }],
  gate: { W: { C: 180, g: 95, o: 90 } }, // the signal of the Post Office junction (its green for traffic from here), in step with the J13 model
  stopWB: [60, 115], stopEB: [162, 121], // stop zones on Peace Avenue: [back, front] distance after the junction (westbound), before the stop line (eastbound)
};
const RULES = {
  watch: 'W',
  allowed(v, T, s, c) { const d = T.sStop - s, e = s - T.sOut, far = T.len - s; if (d > 0) { if (T.a === 'Wi3') return !c.busLaneFull && d < 66; if (T.a === 'Ei3') return T.mv === 'EN' ? true : !c.busLaneFull && d < 100; return true; } return T.out !== 'Wo3' || e < 40 || far < 66; }, // bus lanes at the kerb
  noBus: T => T.a === 'Wi1' || T.a === 'Wi2' || T.a === 'Ei1' || T.a === 'Ei2' || T.a === 'Nr1',
  merge: d => d.mv === 'WS' ? 'Wi2>Eo2' : null, // right turners come from the car lane and cross the bus lane
  mergeAt: [112, 92, 66],
  exitStop: (k, c) => k === 'Wo3' ? c.stopWB[1] - 12 : 0,
  stop: (T, c) => T.from === 'W' ? [T.sStop - c.stopEB[0], T.sStop - c.stopEB[1]] : T.to === 'W' ? [T.sOut + c.stopWB[0], T.sOut + c.stopWB[1]] : null,
};

export const J16 = makeSite({
  id: 'j16', ORIGIN: { lat: 47.917160, lon: 106.919805 }, refIn: { W: WI, E: rev(EC), N: rev(NC), S: rev(SC), m: NP, n: NQ, s: SQ }, refOut: { W: WO, W2: cut(WO, p => p[0] <= -62), E: EC, E2: [[46, 9.95], ...cut(EC, p => p[0] > 48)], N: NC, S: SC },
  lanesIn: {
    Wi1: ['W', 0], Wi2: ['W', -3.1], Wi3: ['W', -6.3], Wi4: ['W', [[62, -6.3], [36, -9.4]]], Ei1: ['E', -1.6], Ei2: ['E', -4.75], Ei3: ['E', -7.95],
    Ni1: ['N', -1.6], Ni2: ['N', -4.7], Ni3: ['N', -7.8], Ni4: ['N', [[46, -7.8], [24, -10.9]]], Nr1: ['m', 0], Nr2: ['n', 0],
    Si1: ['S', -1.6], Si2: ['S', [[95, -1.6], [62, -4.7]]], Si3: ['S', [[95, -4.8], [62, -7.8]]], Si4: ['S', [[95, -8], [62, -10.9]]], Sr: ['s', 0],
  },
  lanesOut: { Wo1: ['W', 6.4], Wo2: ['W', 3.2], Wo3: ['W', 0], Wr2: ['W2', 3.2], Wr3: ['W2', 0], Wo4: ['W2', -3.2], Eo1: ['E', -1.65], Eo2: ['E', [[0, -4.3], [22, -4.9]]], Eo3: ['E', [[0, -6.9], [26, -8.1]]], Er: ['E2', -8.1], No1: ['N', -1.55], No2: ['N', [[20, -4.9], [45, -4.5]]], So1: ['S', -1.8], So2: ['S', -5.1] },
  joins: { Wr2: 'Wo2', Wr3: 'Wo3', Er: 'Eo3' }, outAfter: { Wo1: 35.4, Wo2: 35.4, Wo3: 35.4, Eo1: 26, Eo2: 26, Eo3: 26 }, free: { NW: 'P', SE: 'Q' }, // slip lanes: green all the time, except when people walk over them
  rules: RULES,
  moves: {
    WE: { turn: 'S', legs: 'WE', pairs: [['Wi1', 'Eo1'], ['Wi2', 'Eo2'], ['Wi3', 'Eo3']] }, WS: { turn: 'R', legs: 'WS', pairs: [['Wi4', 'So2']] },
    EW: { turn: 'S', legs: 'EW', pairs: [['Ei1', 'Wo1'], ['Ei2', 'Wo2'], ['Ei3', 'Wo3']] }, EN: { turn: 'R', legs: 'EN', pairs: [['Ei3', 'No2']] },
    NS: { turn: 'S', legs: 'NS', pairs: [['Ni3', 'So1'], ['Ni4', 'So2']] }, NE: { turn: 'L', legs: 'NE', pairs: [['Ni1', 'Eo1'], ['Ni2', 'Eo2']] }, NW: { turn: 'R', legs: 'NW', pairs: [['Nr1', 'Wr2'], ['Nr2', 'Wr3']] },
    // with slipLane: the slip lane from the north gets its own lane as far as the Post Office
    SN: { turn: 'S', legs: 'SN', pairs: [['Si3', 'No1'], ['Si4', 'No2']] }, SW: { turn: 'L', legs: 'SW', pairs: [['Si1', 'Wo1'], ['Si2', 'Wo2']] }, SE: { turn: 'R', legs: 'SE', pairs: [['Sr', 'Er']] },
  }, variant: (mv, pairs, c) => c.slipLane && mv === 'NW' ? [['Nr1', 'Wr3'], ['Nr2', 'Wo4']] : pairs, kerb: KERB, islands: ISLANDS, cross: CROSS, REF, TODAY,
});
