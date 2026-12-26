// North-west corner of Sukhbaatar Square (J18): Sukhbaatar Street and Sambuu Street.
// Origin = 47.922078 N, 106.915548 E. Traced from the satellite picture of 7 April 2026 (0.3 m per pixel),
// checked against 7 Oct 2025, 8 May 2025, 14 Oct 2023 and 22 June 2023. Lane use: OpenStreetMap.
// Every right turn has its own slip lane behind an island. There is no left turn from the north.
import { makeSite, rev, cut, side } from './kit.js';

/* ---------- measured lines: the centre line between the two directions, outward ---------- */
const WC = [[-20.3, 5.6], [-30, 7.3], [-40, 8.7], [-50, 9.5], [-65, 9.8], [-80, 9.4], [-100, 8.9], [-118, 8.6], [-150, 8], [-182, 7.5], [-232, 6.6]];
const EC = [[19.6, -5.6], [30, -5], [40, -3.8], [52, -1.9], [65, .6], [80, 3], [100.7, 4.9], [120.7, 7], [143.7, 9.7], [157.7, 11.7], [182.7, 15.3], [196, 17.1]];
const NC = [[-2.1, 19.5], [-2.9, 27], [-3.8, 36], [-5.4, 48], [-7, 58], [-8.8, 70], [-11.2, 84], [-14, 100], [-16.4, 115], [-18.8, 133], [-21, 150], [-23.3, 166], [-27, 190], [-31.5, 220]];
const SC = [[3, -22.3], [4.5, -35], [6.1, -48], [8.4, -64], [10.8, -77], [13.3, -90], [15.9, -105], [17.9, -120], [19.4, -135], [20.6, -150], [21.8, -165], [23.2, -180], [24.8, -195], [27.2, -215]];
// slip lanes, up to the place where they stop for people who cross
const wr = [...rev(side(cut(WC, p => p[0] < -68), 5)), [-54, 3.4], [-46, 1.5], [-40, .2], [-35, -1.8], [-29, -5.4], [-23.4, -10]], er = [...rev(side(cut(EC, p => p[0] > 72), 5)), [58, 5.9], [46, 5.4], [39, 5.8], [33, 7], [27.5, 9.4], [22.4, 12.9]];
const nr = [...rev(side(cut(NC, p => p[1] > 109), 5)), ...rev(side(cut(NC, p => p[1] > 47 && p[1] < 80), 7.9)), [-12.9, 41], [-13.2, 36], [-14.3, 31.4], [-16.6, 27.4]], sr = [...rev(side(cut(SC, p => p[1] < -92), 5)), [16.9, -76], [15.6, -62], [14.9, -54], [14.5, -46], [14.7, -40.5], [15.4, -36.2], [17, -32.4]];
export const REF = { WC, EC, NC, SC, wr, er, nr, sr };

/* ---------- kerbs, islands, crossings ---------- */
const KERB = {
  NW: [...rev(side(cut(WC, p => p[0] < -49), -7)), [-42, 16.5], [-36, 17.6], [-29.5, 20.3], [-23, 24.6], [-18.2, 30], [-15.8, 36], [-15.6, 43], ...side(cut(NC, p => p[1] > 47), 10)],
  NE: [...rev(side(cut(NC, p => p[1] > 57), -6.8)), [1.5, 48], [3, 40], [6.4, 33], [11.5, 26.5], [18, 19.8], [25, 13.2], [31, 9.9], [40, 8.6], [50, 8.2], ...side(cut(EC, p => p[0] > 60), 7.4)],
  SE: [...rev(side(cut(EC, p => p[0] > 50), -7)), [44, -10.6], [38, -12.4], [32.5, -16], [26.5, -22], [21.5, -28], [18, -34], [16.5, -42], [16.5, -52], [17.2, -62], [18.4, -75], ...side(cut(SC, p => p[1] < -88), 7.4)],
  SW: [...rev(side(cut(SC, p => p[1] < -62), -7.2)), [-1.3, -52], [-3.6, -45], [-7.6, -36], [-13.4, -27.5], [-20.5, -19], [-27, -11], [-33.5, -4.9], [-39.5, -1.8], [-45, -.4], [-51, 1.2], ...side(cut(WC, p => p[0] < -60), 7.2)],
};
const ISLANDS = [
  [[-12.8, 24.4], [-12.4, 18], [-14, 14.9], [-20, 13.9], [-27.5, 14.9], [-20.6, 19.4], [-15.8, 24.4]],
  [[5, 21], [4.7, 13], [7, 8.6], [14, 6.6], [24, 6], [17, 11.6], [10.5, 17.8]],
  [[12.4, -13.6], [16, -12.9], [27, -12.8], [20.6, -20], [14.6, -28], [12.6, -26.5]],
  [[-22.5, -6.3], [-14.8, -8], [-9.6, -11.2], [-8, -16], [-7.7, -21.5], [-14, -13.4]]];
const CROSS = { // from side a to side b, and width
  N: { a: [-12.3, 16.2], b: [4.8, 16.4], w: 4.4 }, S: { a: [-7.7, -17.6], b: [12.4, -17.8], w: 4.8 }, W: { a: [-14.8, -7.6], b: [-15.3, 14.4], w: 4.6 }, E: { a: [15.2, -12.8], b: [14.6, 6.6], w: 4.6 },
  P: { a: [-23.2, 24.6], b: [-19, 18.4], w: 3.6 }, Q: { a: [-20.6, -18.2], b: [-14.6, -12.9], w: 4 }, R: { a: [18.4, -22.8], b: [23.6, -25.7], w: 3.6 }, T: { a: [14, 14.4], b: [18.4, 19.6], w: 3.6 },
};

/* ---------- traffic of today (estimates: nobody has published counts for this junction) ---------- */
const TODAY = {
  flows: { WE: 640, WN: 130, WS: 260, EW: 430, ES: 130, EN: 190, NS: 800, NW: 170, SN: 380, SW: 110, SE: 290 }, bus: { WE: 15, EW: 15, NS: 10, SN: 10 },
  plan: [{ g: 46, mv: ['WE', 'EW'], walk: ['N', 'S', 'P', 'R'], wg: 28 }, { g: 19, mv: ['WN', 'ES'] }, { g: 42, mv: ['NS', 'SN'], walk: ['E', 'W', 'Q', 'T'], wg: 28 }, { g: 18, mv: ['SN', 'SW'] }],
  gate: { E: { C: 145, g: 36, o: 70 } }, // the signal of the north-east corner (its green for traffic from here)
};
const RULES = { watch: 'N', zip: { at: 10, with: { So2: 'So3', So3: 'So2' } } }; // three lanes from the north become two: drivers go one by one

export const J18 = makeSite({
  id: 'j18', ORIGIN: { lat: 47.922078, lon: 106.915548 }, refIn: { W: rev(WC), E: rev(EC), N: rev(NC), S: rev(SC), w: wr, e: er, n: nr, s: sr },
  refOut: { W: WC, E: EC, N: NC, S: SC, W2: cut(WC, p => p[0] < -45), E2: [[43, -3.3], ...cut(EC, p => p[0] > 48)], N2: cut(NC, p => p[1] > 47), S2: [[7, -54], ...cut(SC, p => p[1] < -60)] },
  lanesIn: {
    Wi1: ['W', -1.7], Wi2: ['W', [[46, -1.8], [20, -4.8]]], Wi3: ['W', [[46, -5], [20, -7.9]]], Wr: ['w', 0],
    Ei1: ['E', -1.7], Ei2: ['E', [[50, -1.7], [26, -4.9]]], Ei3: ['E', [[50, -5], [26, -8.1]]], Er: ['e', 0],
    Ni1: ['N', -1.7], Ni2: ['N', [[88, -1.8], [62, -4.7]]], Ni3: ['N', [[88, -5], [62, -7.9]]], Nr: ['n', 0],
    Si1: ['S', -1.6], Si2: ['S', [[66, -1.7], [38, -4.6]]], Si3: ['S', [[66, -5], [38, -7.6]]], Sr: ['s', 0],
  },
  lanesOut: { Wo1: ['W', -1.7], Wo2: ['W', -5], Eo1: ['E', -1.8], Eo2: ['E', -5], No1: ['N', -1.6], No2: ['N', -4.8], So1: ['S', -1.7], So2: ['S', -4.9], So3: ['S', [[0, -8.1], [8, -8.1], [30, -4.9]]], Wx: ['W2', -5], Ex: ['E2', -5], Nx: ['N2', -4.8], Sx: ['S2', -4.9] },
  joins: { Wx: 'Wo2', Ex: 'Eo2', Nx: 'No2', Sx: 'So2', So3: 'So2' }, outAfter: { Wo1: 30, Wo2: 30, Eo1: 23.5, Eo2: 23.5, No1: 28.8, No2: 28.8, So1: 32, So2: 32, So3: 32 }, free: { NW: 'P', WS: 'Q', SE: 'R', EN: 'T' }, // slip lanes: green all the time, except when people walk over them
  rules: RULES,
  moves: {
    WE: { turn: 'S', legs: 'WE', pairs: [['Wi2', 'Eo1'], ['Wi3', 'Eo2']] }, WN: { turn: 'L', legs: 'WN', pairs: [['Wi1', 'No1']] }, WS: { turn: 'R', legs: 'WS', pairs: [['Wr', 'Sx']] },
    EW: { turn: 'S', legs: 'EW', pairs: [['Ei2', 'Wo1'], ['Ei3', 'Wo2']] }, ES: { turn: 'L', legs: 'ES', pairs: [['Ei1', 'So1']] }, EN: { turn: 'R', legs: 'EN', pairs: [['Er', 'Nx']] },
    NS: { turn: 'S', legs: 'NS', pairs: [['Ni1', 'So1'], ['Ni2', 'So2'], ['Ni3', 'So3']] }, NW: { turn: 'R', legs: 'NW', pairs: [['Nr', 'Wx']] },
    SN: { turn: 'S', legs: 'SN', pairs: [['Si2', 'No1'], ['Si3', 'No2']] }, SW: { turn: 'L', legs: 'SW', pairs: [['Si1', 'Wo1']] }, SE: { turn: 'R', legs: 'SE', pairs: [['Sr', 'Ex']] },
  }, kerb: KERB, islands: ISLANDS, cross: CROSS, REF, TODAY,
});
