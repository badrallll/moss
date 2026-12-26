// What belongs only to the Central Post Office junction (J13) in the 3D picture: signals, stops, signs, cameras, names.
import { POLICE, Path, lanePoints } from './map.js';

const PEDS = [['N', -7.6, 26.2, 0], ['N', 15.8, 26.6, Math.PI], ['S', -20.8, -41.4, 0], ['S', 2.8, -40.2, Math.PI], ['W', -43.6, -9.2, Math.PI / 2], ['W', -43.8, 16.4, -Math.PI / 2], ['E', 29.4, 22.6, -Math.PI / 2], ['E', 34.6, -20.8, Math.PI / 2]];
export const SCENE = {
  key: 'j13', officer: { x: POLICE.x + .75, y: POLICE.y - .5 }, post: POLICE,
  heads: [ // pole x, y; arm end x, y; facing (direction of the traffic it is for); [movement, along the arm 0..1]
  { p: [-47.2, -9.4], a: [-47.2, .6], f: 0, h: [['WE', .95], ['WE', .55], ['WS', .1]] }, { p: [33.2, 23], a: [32.2, 12.5], f: Math.PI + .13, h: [['EW', .95], ['EW', .5], ['EN', .08]] }, { p: [31.2, 1.6], a: [31.4, 7.6], f: Math.PI + .13, h: [['ES', .9], ['ES', .1]] },
  { p: [-8.1, 30.4], a: [2.2, 30.2], f: -Math.PI / 2 - .15, h: [['NE', .98], ['NS', .62], ['NW', .08]] }, { p: [1.5, -46.6], a: [-9.4, -46.8], f: Math.PI / 2 + .2, h: [['SW', .98], ['SN', .6], ['SE', .08]] }],
  peds: cfg => PEDS.map(([k, x, y, f]) => [k, cfg.southExit3 && k === 'S' && x < -15 ? -25.6 : x, y, f]),
  gates: [{ gate: 'E', p: [234.5, 21.5], a: [234.5, 30.5], f: 0, h: [[null, 3 / 9], [null, 7.6 / 9]] }], // next signal to the east (J16)
  stops: cfg => [['Eo3', Math.min(new Path(lanePoints('Eo3')).len - 8, cfg.stopEB[1] - 10), true], cfg.farWB ? ['Wo3', cfg.farWB[1] - 10, true] : ['Ei5', new Path(lanePoints('Ei5')).len - cfg.stopWB[1] - 23, false]], // lane, place along it, shelter
  bridge: { ring: [[-9, 32], [18, 32], [38, 26], [38, -23], [4, -48], [-23, -49], [-51, -13], [-51, 18.5]], stairs: [[-9, 32, 1.7], [18, 32, 1.4], [38, 26, .15], [38, -23, .2], [4, -48, -1.75], [-23, -49, -1.75], [-51, -13, Math.PI], [-51, 18.5, Math.PI]] },
  tunnels: [['Wi1', 'Eo1'], ['Ei3', 'Wo1']], loops: ['Wi1', 'Wi2', 'Wi3', 'Ei1', 'Ei2', 'Ei3', 'Ei4', 'Ni1', 'Ni2', 'Ni3', 'Si1', 'Si2', 'Si3'],
  signs: [['ES', 30.4, 1, Math.PI + .13], ['ES', 56, 7.2, Math.PI + .13], ['NE', 6.2, 31, -Math.PI / 2 - .15], ['SW', -12.6, -47, Math.PI / 2 + .2]],
  cams: { all: [[170, 206, 146], [10, -4, 0]], top: [[0, -3, 330], [0, 0, 0]], mid: [[-37, -52, 27], [1, 1, 0]], stop: [[170, 24, 24], [74, 1, 0]], clock: [[-3.2, 82, 30], [6, 0, 0]] },
  places: { post: [-58, 40, 30], busE: [101, -9, 9], peaceW: [-176, 8, 9], south: [-33, -160, 9], north: [2, 176, 9], square: [112, 190, 12], busW: [96, 33, 9], seoul: [-190, -141, 9], sky: [212, -52, 116] },
  badRows: ['today', 'clear', 'cheap', 'cheapbus', 'noturn', 'all'],
};
