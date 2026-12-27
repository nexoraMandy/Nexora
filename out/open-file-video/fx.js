// The noises of OPEN THE FILE: the generators are those of ../strings-attached/fx.js (the real ones of the page and the ones of the films); only what happens, and when, is written here.
//   NXV_WORK=… node fx.js → $NXV_WORK/fx.f32 (stereo, 48 kHz)
const fs = require('fs'), path = require('path'), K = path.resolve(__dirname, '../strings-attached'); let s = fs.readFileSync(K + '/fx.js', 'utf8'); const a = s.indexOf('// her, and one string'), b = s.indexOf('(async () => {');
const events = `
add(.02, 'silk', .30, .4); add(1.80, 'swish', .55, .24);
// the bar of the browser: a key for every two letters, Enter; the lamp of the door; the click
for (let i = 0; i < 25; i++) add(2.25 + i * .05, 'key', i % 2 ? .26 : .40); add(3.6, 'key', 1.0); add(3.62, 'lock', .5, 1); add(3.62, 'swish', .6, .5); add(4.5, 'key', .8); add(4.5, 'switch', .9); add(4.55, 'plug', .35);
// the film of the page; its letters fly to their places
add(5.0, 'wind', .6, 2.6); add(4.95, 'switch', .8); add(5.0, 'lamp', 1.1); [5.19, 5.37, 5.55, 5.64, 5.81, 5.99, 6.16, 6.28, 6.42, 7.0].forEach((t, i) => { add(t, 'stamp', .34); add(t, 'key', .8); }); add(6.98, 'switch', .9); add(7.0, 'lamp', 1.0); add(7.60, 'swish', .8, .36); add(8.0, 'thud', .8); add(8.02, 'settle', .5, .6);
// open it
add(9.86, 'swish', .5, .16); add(10.0, 'thud', .8); add(11.0, 'key', .9); add(11.02, 'paper', 1.0); add(11.10, 'swish', .4, .3); for (let i = 0; i < 3; i++) add(11.2 + i * .25, 'coin', .25); add(12.0, 'key', .9); add(12.05, 'lock', .9, 0); add(12.45, 'ding', .7); add(12.47, 'lock', .7, 1);
// play it: a string, another, and the one that has none; then all of them
add(12.86, 'swish', .5, .16); add(13.0, 'thud', .8); feet(13.5, 15, .55); [[14.0, 1], [14.5, 2]].forEach(([t, k]) => { add(t, 'key', .6); add(t + .02, 'twang', .95, k); add(t + .06, 'tin', .6, k); }); add(15.0, 'key', .7); add(15.02, 'found', 1.6); add(15.9, 'creak', .6, .14); add(16.0, 'twang', 1.2, 0); add(16.02, 'twang', .9, 3); add(16.0, 'thud', .9); feet(16, 18, .9); for (let i = 0; i < 26; i++) add(16.35 + i * .045, 'gear', .30, i % 5);
// follow it
add(17.86, 'swish', .5, .16); add(18.0, 'thud', .8); for (let i = 0; i < 9; i++) add(18.45 + i * .14, 'coin', .26); add(20.0, 'key', .9); add(20.03, 'card', 1.0); add(20.4, 'paper', .7);
// read it: paper, a red pencil
add(21.86, 'swish', .5, .16); add(22.0, 'thud', .8); add(22.75, 'pencil', .9, .2); add(23.1, 'paper', 1.0); add(24.3, 'paper', 1.0); add(24.95, 'pencil', .8, .2); add(25.55, 'paper', 1.0); add(26.1, 'pencil', 1.0, .3); add(26.6, 'pencil', 1.0, .4); add(27.02, 'paper', 1.1); add(27.5, 'pencil', .8, .25);
// check it
add(27.86, 'swish', .5, .16); add(28.0, 'thud', .8); add(28.2, 'paper', .8); add(29.5, 'key', 1.0); add(29.52, 'swish', .6, .22); add(29.62, 'ding', .55); add(30.12, 'pencil', .8, .25);
// in the pocket; goodbye
add(30.86, 'swish', .5, .16); add(31.0, 'thud', .6); add(31.9, 'silk', .35, .5); add(32.5, 'silk', .35, .5); add(32.84, 'swish', .5, .18); keys(33.1, 28, 40, .20); keys(34.5, 29, 34, .30); add(35.62, 'glove', .5, .3); keys(35.5, 60, 70, .10); add(36.25, 'silk', .5, .25);
`;
s = s.slice(0, a) + events + s.slice(b); s = s.replaceAll('__dirname', JSON.stringify(K)).replace('77 * 96000', '40 * 96000').replace('s0 < 77', 's0 < 40').replace("[['fx', out], ['air', await get([], 1)]]", "[['fx', out]]").replace('s < 76', 's < 39');
const f = process.env.NXV_WORK + '/fx_run.js'; fs.writeFileSync(f, s); require(f);
