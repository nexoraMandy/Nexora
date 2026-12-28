// The rejected tokens on the map (28/12/2026): every reason has its words, the wallets reach the page clean, and no bubble covers another at any width.
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path'), vm = require('vm');
const S = f => fs.readFileSync(path.join(__dirname, '..', 'scripts', f), 'utf8'), src = S('rejected_map.js'), v3 = S('wallets_v3.js');
const cut = (s, a, b) => s.slice(s.indexOf(a), s.indexOf(b, s.indexOf(a)));
const fn = n => { const i = src.indexOf('function ' + n + '('); let d = 0; for (let k = src.indexOf('{', src.indexOf(')', i)); ; k++) { if (src[k] === '{') d++; if (src[k] === '}' && !--d) return src.slice(i, k + 1); } };
const box = vm.createContext({Map, Math, Object});
vm.runInContext(cut(v3, 'const nxV3Why = {', '\n};') + '\n};\n' + cut(src, 'const NXRJW = {', '\nconst NXRJ0') + ';this.why = nxV3Why; this.W = NXRJW;', box);

test('every reason the page knows has its words, in both languages, and they fit under a bubble', () => {
  const codes = Object.keys(box.why); assert.ok(codes.length > 25);
  const without = codes.filter(c => !box.W[c] && !/UNAVAILABLE|UNREAD|UNKNOWN|ERROR|FAILED|NO_QUOTE|NO_DATA|PENDING|OLD|BELOW_THE_TOP/.test(c));
  assert.deepEqual(without, []);
  for (const [c, w] of Object.entries(box.W)) {
    assert.equal(w.length, 5, c); assert.ok(w[1].length <= 18 && w[2].length <= 18, c + ' ' + w[1] + ' / ' + w[2]);
    for (const t of w.slice(1)) assert.ok(!/\d\s?%|US\$|\bscam\b|golpe/i.test(t), c + ': ' + t);      // never a limit of the filter, never a verdict about a person
  }
});

test('the wallets of a refused token reach the page clean', () => {
  const api = fs.readFileSync(path.join(__dirname, '..', 'api', 'activity.js'), 'utf8'), at = api.indexOf('const wl = '), code = api.slice(at, api.indexOf('\n', api.indexOf('if (wl.length)', at)));
  const run = x => { const out = {}; new Function('x', 'out', 'ADDR', 'num', 'sym', code)(x, out, /^0x[0-9a-f]{40}$/, v => typeof v === 'number' && Number.isFinite(v) ? v : null, s => String(s).replace(/[^\w .$#-]/g, '')); return out; };
  const a = '0x' + 'ab'.repeat(20);
  assert.deepEqual(run({wl: [[a, 'd', 4.2, 1, ['$ONE', '<b>x']], [a, 'x', 1, 0], ['<script>', 'g', 1, 0], [a, 'pd', 1, 0], [a, 'g', 'NaN', 'yes'], null], wn: 60}), {wl: [[a, 'd', 4.2, 1, ['$ONE', 'bx']], [a, 'g', null, 1]], wn: 60});
  assert.deepEqual(run({}), {}); assert.equal(run({wl: Array(90).fill([a, 'g', null, 0])}).wl.length, 24);
});

test('no bubble, wallet or name covers another, whatever the width and how many they are', () => {
  const W0 = {}, NXLK = {tl: null}, NXRJ = {}, NXRJR = {p: 1, d: 1, g: 1, s: 1, f: 1};
  const F = new Function('NXRJ', 'NXRJR', 'NXLK', 'W0', cut(src, 'const NXRJS = ', '\nconst nxRjCol') + '\nfunction nxRjWal(t) { return W0[t.id] || []; }' + ['nxRjSats', 'nxRjBox', 'nxRjLines', 'nxRjPut'].map(fn).join('\n') + '\nreturn {nxRjBox, nxRjLines, nxRjPut};')(NXRJ, NXRJR, NXLK, W0);
  for (const [W, H0] of [[291, 0], [361, 0], [545, 520], [631, 600], [900, 700]]) for (const n of [1, 3, 8, 16, 26]) {
    const slim = W < 520, f = slim ? 9.5 : 11.7, N = Array.from({length: n}, (_, i) => ({id: 't' + i, d: {id: 't' + i}}));
    N.forEach((e, i) => { W0[e.id] = Array.from({length: [1, 3, 0, 24, 2, 7][i % 6]}, (_, k) => ['0x' + (i * 977 + k * 131 + 4096).toString(16).padStart(40, 'c'), k === 0 && i % 4 === 3 ? 'p' : k === 1 ? 'd' : 'g', k % 5, k === 2 ? 1 : 0]); });
    NXLK.tl = slim ? [W, 54] : [290, 56];
    const A = N.map((_, i) => ({i, r: (n <= 9 ? 36 : n <= 16 ? 30 : 25) * (slim ? .74 : .95), lh: 2.3 * f + 3, lw: (11 + i % 8) * .78 * f * .62 + 8, x: 0, y: 0}));
    let H = H0; if (!H) { const B = A.map(a => ({...a, r: a.r * .973})); B.forEach((b, i) => F.nxRjBox(b, N[i].d)); H = Math.max(470, F.nxRjLines(B, W).h * 1.1 + 106); }
    F.nxRjPut(A, W, H, N);
    for (let i = 0; i < n; i++) {
      const a = A[i]; assert.ok(a.x - a.hw > -4 && a.x + a.hw < W + 4 && a.y - a.up > -4 && a.y + a.dn < H + 6, `${W}/${n}: out of the frame`);
      for (let j = i + 1; j < n; j++) { const b = A[j]; assert.ok(a.hw + b.hw - Math.abs(a.x - b.x) <= 1.5 || Math.min(a.y + a.dn, b.y + b.dn) - Math.max(a.y - a.up, b.y - b.up) <= 1.5, `${W}/${n}: ${i} and ${j} touch`); }
    }
  }
});

test('the switch, the reasons and the wallets are in the page, and the key takes all of it out', () => {
  const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
  for (const s of ['function nxRjDraw(', 'id="nxrj-css"', 'nxRjDraw(c, k, ox, oy, T, dimN);', 'if (nxRjOn()) return nxRjList();']) assert.equal(html.split(s).length, 2, s);
  assert.match(S('features.py'), /'rejeitados_mapa': \('tokens_rejeitados', 'mapa_canvas', 'logos_tokens'\)/);
});

test('a sale of the dev is never told as a side wallet of his', () => {
  const i = v3.indexOf('function nxV3VetoWhy('), code = v3.slice(i, v3.indexOf('\n}\n', i) + 3), dev = '0x' + 'a1'.repeat(20), side = '0x' + 'b2'.repeat(20);
  const why = (wallet, reason, dv = dev) => new Function('nxV3Act', code + 'return nxV3VetoWhy')({data: {veto: [{token: 't', wallet, reason}]}})({full: 't', dv});
  assert.deepEqual([why(dev), why(side), why(side, 'DEV_SOLD'), why(side, 'DEV_REMOVED_LIQUIDITY'), why(side, undefined, undefined)], ['DEV_SOLD', 'DEV_SIDE_WALLET_SOLD', 'DEV_SOLD', 'DEV_REMOVED_LIQUIDITY', 'DEV_SIDE_WALLET_SOLD']);
  const watch = fs.readFileSync(path.join(__dirname, '..', 'scripts/radar/watch.py'), 'utf8');
  assert.match(watch, /'DEV_SOLD' if w == t\.get\('dev'\) else 'DEV_SIDE_WALLET_SOLD'/);
});
