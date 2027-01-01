// The film: what happens and when, in seconds. One beat = 0.5 s (120 a minute), and everything big falls on a beat.
// SEND: the moment of the film in which the address is sent = the real moment when it was sent (1 January 2027, 03:57:33 UTC). From there the clock of the page is the real one, except where the film says SPED UP.
// The analysis of $RUBBO really began 31.6 s after it was sent and ended 138 s after: with these two stretches it lands at 31 and at 50.
const SEND = 11, CA = '0x17b829f13303186c5974c70e0718fe170e099d46', HOLDER = '0xc7cc7abbc68fd39b1a467de661f748b8279e20c5';
const base = run => run.post.find(p => p[2] === CA)[0] - Math.round(SEND * 1000);
const WARP = [[29, 31, 7], [43, 50, 14]], OUT = 61.5, END = 65;                     // from, to, times
const near = n => ({s: `#crt .tv:nth-of-type(${n})`, p: 46, ax: .74}), ALL = [0, 0, 1440];
const click = t => ({t, click: 1}), steps = [
  click(1.5), click(5), click(8), {t: 9.5, js: ca => { const i = document.querySelector('#mtin'); i.focus(); i.value = ca; i.dispatchEvent(new Event('input', {bubbles: true})); }, a: CA}, click(SEND),
  ...WARP.flatMap(([a, z, x]) => [{t: a, js: w => { __vc.warp = w; }, a: x}, {t: z, js: () => { __vc.warp = 1; }}]),
  click(16), click(34), click(57.5)];
// q: the page is not told about this move (no cards open on the way)
const moves = [{t: .1, d: 1, from: [1020, 690], to: {s: '#cti', dx: 62}}, {t: 3.7, d: 1.2, q: 1, to: {s: '#mtopen'}}, {t: 6.8, d: 1, to: {s: '#mtin', x: .3}}, {t: 9.8, d: 1.1, to: {s: '#mtf button[type=submit]'}}, {t: 11.6, d: 1.2, to: [1000, 690]}, {t: 14.8, d: 1.1, to: {s: '#mtx'}},
  {t: 32.8, d: 1.1, to: {s: '#crt .tv:nth-of-type(2)', y: .6}}, {t: 56.2, d: 1.2, to: {s: '#nxsc .nxsc-x'}}];
const cams = [{t: 0, to: ALL}, {t: 8, d: 1.2, to: [0, 230, 1030]}, {t: 11.1, d: 1.3, to: [0, 120, 1120]}, {t: 14.7, d: 1, to: ALL}, {t: 17, d: 1.4, to: near(1)}, {t: 20, d: .8, to: near(2)}, {t: 22, d: .8, to: near(3)}, {t: 24, d: .8, to: near(4)}, {t: 26, d: .8, to: near(5)}, {t: 29, d: 1.5, to: near(2)},
  {t: 34.1, d: 1.1, to: ALL}, {t: 37.5, d: 1.2, to: {s: '#nxsc .nxsc-stage', p: 14}}, {t: 49.5, d: 1, to: [346, 118, 748]}, {t: 56, d: 1.2, to: ALL}];
const L = 'left:62px;top:270px', words = [
  {a: 3.5, z: 4.95, t: 'Found a token?', size: 76, css: 'left:430px;bottom:46px'},
  {a: 7.5, z: 10.8, t: 'Paste the CA.', size: 76, css: 'left:62px;top:96px', sh: 0},
  {a: 17.5, z: 19.9, t: 'Five little TVs.', sub: 'The site, at work. Live.', size: 82, css: L, sh: 'l'},
  {a: 20.4, z: 21.95, t: 'A wallet.', sub: 'Every sale it made', size: 82, css: L, sh: 'l'},
  {a: 22.4, z: 23.95, t: 'A token.', sub: 'Market. Contract. Dev.', size: 82, css: L, sh: 'l'},
  {a: 24.4, z: 25.95, t: '30 days.', sub: 'Another wallet, block by block', size: 82, css: L, sh: 'l'},
  {a: 26.4, z: 28.9, t: 'One more token.', sub: 'Every dot is a real transfer', size: 82, css: L, sh: 'l'},
  {a: 29.3, z: 30.85, t: 'And ours?', size: 82, css: L, sh: 'l'}, {a: 31, z: 33.8, t: 'On TV 2.', sub: 'It just started', size: 82, css: L, sh: 'l'},
  {a: 34.7, z: 37.4, t: 'Open it.', size: 60, css: 'left:44px;top:330px', sub: 'Watch it<br>being read', sh: 0},
  {a: 52.5, z: 55.9, t: '24 of the last 24 traders', size: 66, css: 'left:0;right:0;text-align:center;bottom:52px', sub: 'got their first money from the same wallet'},
  {a: 58.5, z: 61.3, t: 'Up to five at a time.', sub: 'Tokens and wallets, live', size: 76, css: 'left:400px;bottom:30px'}];
module.exports = {END, base, HOLDER, steps, // pieces that take the same time: each one first goes through what comes before it without taking pictures
  cuts: (K, N) => { let lo = 0, hi = N, C; for (let n = 0; n < 40; n++) { const T = (lo + hi) / 2; C = [0]; for (let i = 0; i < K; i++) C.push(C[i] + Math.max(1, T - .12 * C[i])); C[K] < N ? lo = T : hi = T; } return C.map((x, i) => i === K ? N : Math.round(x)); },
  layer: {cams, moves, words, shade: [[17.3, 34.1]], cursor: [[0, 16.8], [32.6, 36.5], [55.8, 59]], clicks: steps.filter(s => s.click).map(s => s.t), fast: WARP.map(([a, z, x]) => ({a, z, x})),
    end: {t: OUT, out: END - .5, sub: 'Paste a CA. Watch it live.', note: 'REAL SCANS OF JANUARY 1, 2027 · NOT A BUY SIGNAL · SENDING A TOKEN TAKES 250,000 $NEXORA'}}};
