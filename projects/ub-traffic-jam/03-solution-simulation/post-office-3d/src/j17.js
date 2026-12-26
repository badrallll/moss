// North-east corner of Sukhbaatar Square (J17): Sambuu Street and University Street, behind the Government Palace.
// Origin = 47.922225 N, 106.918440 E. Traced from the satellite picture of 7 April 2026 (0.3 m per pixel),
// checked against 7 Oct 2025, 8 May 2025, 14 Oct 2023, 22 June 2023 and 15 May 2022. Lane use: OpenStreetMap.
// The crossing is staggered: the east road lies further north than the west road, the north road further west than the south road.
import { makeSite, rev, cut, side } from './kit.js';

/* ---------- measured lines: the centre line between the two directions, outward ---------- */
const WC = [[-22.6, .3], [-33, -1], [-46, -2.8], [-58, -4.6], [-72, -6.6], [-95, -9.3], [-115, -11.4], [-140, -13.6], [-165, -15.4], [-188, -16.6]];
const EC = [[19, 3.9], [30, 5.3], [52, 8.2], [70, 10.2], [85, 11.7], [100, 13.1], [115, 14.7], [142, 17.6], [165, 20.3], [200, 24.4], [232, 28]];
const NC = [[-1.3, 26], [-1.9, 30], [-3.2, 38.5], [-4.8, 50], [-6.2, 60], [-7.5, 70], [-9, 82], [-10.2, 92], [-11.7, 105], [-13.3, 117], [-15.6, 134], [-17.4, 148], [-19.2, 160], [-21.6, 178], [-24.3, 199], [-28.8, 230]];
const SC = [[.4, -18.6], [1.3, -27], [2.6, -37], [4, -47], [5.7, -58], [8, -70], [10.6, -86], [13.2, -102], [15.8, -119], [18.6, -140], [21.6, -164], [24.5, -187], [27.6, -211], [29.8, -230]];
export const REF = { WC, EC, NC, SC };

/* ---------- kerbs and crossings ---------- */
const KERB = {
  NW: [...rev(side(cut(WC, p => p[0] < -36), -6.6)), [-31, 6.1], [-26, 7.8], [-21.6, 11], [-18.4, 15.6], [-16.4, 21], [-15, 27], [-15.4, 34], ...side(cut(NC, p => p[1] > 38 && p[1] < 75), 12.4), ...side(cut(NC, p => p[1] > 90), 9.2)],
  NE: [...rev(side(cut(NC, p => p[1] > 80), -7.2)), ...rev(side(cut(NC, p => p[1] > 40 && p[1] < 72), -8)), [5.4, 33], [6, 26], [7.6, 20.5], [11, 16.4], [16, 14.4], [22, 14.2], ...side(cut(EC, p => p[0] > 26), 9.8)],
  SE: [...rev(side(cut(EC, p => p[0] > 28), -7.4)), [24, -3.1], [19, -4.4], [14.8, -7], [12, -11], [10.8, -16], [10.9, -22], ...side(cut(SC, p => p[1] < -24), 9.8)],
  SW: [...rev(side(cut(SC, p => p[1] < -30), -7.4)), [-4.8, -25], [-5.6, -19.6], [-8.4, -15.2], [-13, -12.8], [-19, -12.4], [-26, -12.9], ...side(cut(WC, p => p[0] > -73 && p[0] < -32), 12.8), ...side(cut(WC, p => p[0] < -94), 8.4)],
};
const CROSS = { // from side a to side b, and width
  N: { a: [-15.9, 22.2], b: [6.9, 22.8], w: 4.6 }, S: { a: [-7.4, -14.6], b: [11, -14.8], w: 4.8 }, W: { a: [-17.7, -12.6], b: [-19.2, 9.2], w: 4.6 }, E: { a: [14.9, -6.9], b: [13.7, 15.3], w: 4.4 },
};

/* ---------- traffic of today (estimates: nobody has published counts for this junction) ---------- */
const TODAY = {
  flows: { WE: 500, WN: 190, WS: 240, EW: 470, EN: 145, ES: 145, NS: 740, NE: 145, NW: 180, SN: 430, SW: 100, SE: 90 }, bus: { WE: 15, EW: 15, NS: 6, SN: 6 },
  plan: [{ g: 39, mv: ['WE', 'WS', 'EW', 'EN'], walk: ['N', 'S'], wg: 28 }, { g: 18, mv: ['WN', 'ES'] }, { g: 40, mv: ['NS', 'NE', 'NW'], walk: ['W'], wg: 28 }, { g: 28, mv: ['SN', 'SW', 'SE'], walk: ['E'], wg: 24 }],
  gate: { W: { C: 145, g: 62, o: 70 } }, // the signal of the north-west corner (its green for traffic from here)
  stopWB: [134, 104], // stop zone on Sambuu Street, westbound: [back, front] distance before the stop line
};
const RULES = {
  watch: 'N', noBus: () => false,
  stop: (T, c) => T.from === 'E' ? [T.sStop - c.stopWB[0], T.sStop - c.stopWB[1]] : null,
};

export const J17 = makeSite({
  id: 'j17', ORIGIN: { lat: 47.922225, lon: 106.918440 }, refIn: { W: rev(WC), E: rev(EC), N: rev(NC), S: rev(SC), e: rev(EC), n: rev(NC) }, refOut: { W: WC, E: EC, N: NC, S: SC },
  lanesIn: {
    Wi1: ['W', -1.7], Wi2: ['W', [[86, -1.7], [58, -4.8]]], Wi3: ['W', [[86, -5], [58, -7.9]]], Wi4: ['W', [[86, -5], [58, -7.9], [36, -11]]],
    Ei1: ['E', -1.7], Ei2: ['E', [[70, -1.8], [44, -4.8]]], Ei3: ['E', [[70, -5.2], [44, -8]]],
    Eq2: ['e', [[128, -1.8], [104, -4.8]]], Eq3: ['e', [[128, -5.2], [104, -8]]], Nq3: ['n', [[150, -5.3], [126, -8.8]]], // the same lanes without parked cars: they start much earlier
    Ni1: ['N', -1.9], Ni2: ['N', -5.3], Ni3: ['N', [[62, -5.3], [38, -8.8]]],
    Si1: ['S', -1.6], Si2: ['S', [[72, -1.7], [46, -4.8]]], Si3: ['S', [[72, -5], [46, -7.9]]],
  },
  lanesOut: { Wo1: ['W', -1.7], Wo2: ['W', -4.9], Eo1: ['E', -1.7], Eo2: ['E', -5], No1: ['N', -1.8], No2: ['N', [[0, -5.4], [30, -5]]], So1: ['S', -1.8], So2: ['S', -5.2] },
  rules: RULES,
  moves: {
    WE: { turn: 'S', legs: 'WE', pairs: [['Wi2', 'Eo1'], ['Wi3', 'Eo2']] }, WN: { turn: 'L', legs: 'WN', pairs: [['Wi1', 'No1']] }, WS: { turn: 'R', legs: 'WS', pairs: [['Wi4', 'So2']] },
    EW: { turn: 'S', legs: 'EW', pairs: [['Ei2', 'Wo1'], ['Ei3', 'Wo2']] }, ES: { turn: 'L', legs: 'ES', pairs: [['Ei1', 'So1']] }, EN: { turn: 'R', legs: 'EN', pairs: [['Ei3', 'No2']] },
    NS: { turn: 'S', legs: 'NS', pairs: [['Ni1', 'So1'], ['Ni2', 'So2']] }, NE: { turn: 'L', legs: 'NE', pairs: [['Ni1', 'Eo1']] }, NW: { turn: 'R', legs: 'NW', pairs: [['Ni3', 'Wo2']] },
    SN: { turn: 'S', legs: 'SN', pairs: [['Si2', 'No1'], ['Si3', 'No2']] }, SW: { turn: 'L', legs: 'SW', pairs: [['Si1', 'Wo1']] }, SE: { turn: 'R', legs: 'SE', pairs: [['Si3', 'Eo2']] },
  }, variant: (mv, pairs, c) => c.noPark ? pairs.map(([a, b]) => [{ Ei2: 'Eq2', Ei3: 'Eq3', Ni3: 'Nq3' }[a] || a, b]) : pairs, kerb: KERB, islands: [], cross: CROSS, REF, TODAY,
});
