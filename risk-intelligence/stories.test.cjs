// THESIS, DEV and CALLS in every token of the map, RED FLAG when there is one (29/12/2026): what the robot read reaches the page clean, every code has its words, and what
// we wrote and what the robot found never say the same thing twice.
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path'), vm = require('vm');
const R = path.join(__dirname, '..'), S = f => fs.readFileSync(path.join(R, f), 'utf8');
const {clean, story} = require('../api/_stories.cjs');
const A = n => '0x' + n.toString(16).padStart(40, '0'), T = A(0xa1), src = S('scripts/token_story.js'), th = S('scripts/token_thesis.js'), py = S('scripts/radar/stories.py');

test('only well-formed fields of a story reach the page', () => {
  const f = [['AUDIT', 'It has not been audited yet.', 'https://docs.a.xyz/risk'], ['AUDIT', '<img src=x onerror=alert(1)> audited', 'https://a.xyz/'], ['AUDIT', 'See https://evil.xyz for it.', 'https://a.xyz/'], ['TAX', 'Each trade pays a tax.', 'https://evil.xyz/'], ['EVIL', 'Something else here.', 'https://a.xyz/']];
  const c = clean({site: {u: 'https://a.xyz/', at: 5, n: 2, k: 'evil', d: 'Send to 0x1234567 now', gh: 'https://evil.xyz/github.com/', docs: 'https://a.xyz/docs', f, away: {AUDIT: 2, TAX: 1, EVIL: 3}},
    lk: {at: 1, nm: 'MOSH <b>', x: 'a/b', w: 'javascript:1'}, dev: {a: T, now: '9', got: 2.5, sold: 0, evil: 1}, calls: {at: 9, l: [[T, 1, 2, 1, 's', 'words'], ['x', 1], [T, 'a'], [T, 3, null, 2, 'zz']]}, pay: {at: 3, o: [['A', 4], ['Z', 4], ['P', 'x']], b: 'x'}, note: 'x'});
  assert.deepEqual(c, {site: {u: 'https://a.xyz/', at: 5, n: 2, docs: 'https://a.xyz/docs', f: [f[0]], away: ['AUDIT']}, lk: {at: 1}, dev: {a: T, got: 2.5, sold: 0}, calls: {at: 9, l: [[T, 1, 2, 1, 's'], [T, 3, null, 2, 'u']]}, pay: {at: 3, o: [['A', 4]]}});
  assert.equal(clean(null), null); assert.equal(clean({dev: {a: 'x'}}), null); assert.equal(clean({site: {u: 'http://a.xyz', at: 1}}), null);
});

test('the newest reading of each part answers, and an unknown token has an empty story', () => {
  const seed = require('../api/_stories_seed.json'), [tok, s] = Object.entries(seed.tokens).find(([, x]) => x.site && x.pay);
  const o = story(tok, {at: 9e9, tokens: {[tok]: {pay: {at: 9e9, o: []}, site: {...s.site, at: 1}}}});
  assert.equal(o.pay.at, 9e9); assert.equal(o.site.at, s.site.at); assert.equal(o.token, tok);
  assert.deepEqual(Object.keys(story(A(1), null)).sort(), ['at', 'token']); assert.deepEqual(Object.keys(story('constructor', {tokens: {}})).sort(), ['at', 'token']);
  for (const [t, x] of Object.entries(seed.tokens)) assert.ok((x.c === 'solana' ? /^[1-9A-HJ-NP-Za-km-z]{32,44}$/ : /^0x[0-9a-f]{40}$/).test(t) && (!x.site || clean({site: x.site}).site.f.length === x.site.f.length), t + ': a sentence of the seed would not be shown');
});

const box = vm.createContext({Map, Math, Number, Date, encodeURIComponent});
vm.runInContext(src + ';this.K = NXTYK; this.F = NXTYF; this.flags = nxTyFlags; this.con = nxTyCon; this.who = nxTyWho; this.did = nxTyDid; this.by = NXTY.by;', Object.assign(box, {nxThKey: t => t.full, nxLow: a => (a || "").toLowerCase(), nxAddr: a => /^0x[0-9a-f]{40}$/.test(a || ""), nxV3T: a => a, nxThL: x => x[0], nxV3Num: (v, d) => String(+v.toFixed(d || 0)), nxThClean: t => !!t.ok, nxV3Rej: () => null}));

test('every kind and every admission the robot knows has its words, in both languages, and none promises or gives a verdict', () => {
  const kinds = [...py.slice(py.indexOf('KINDS = {'), py.indexOf('WEIGHT =')).matchAll(/^ {4}'(\w+)': r/gm)].map(m => m[1]), codes = [...py.slice(py.indexOf('FLAGS = {'), py.indexOf('MAINNET =')).matchAll(/^ {4}'([A-Z]+)': re/gm)].map(m => m[1]);
  assert.ok(kinds.length > 10 && codes.length > 5); assert.deepEqual(kinds.sort(), Object.keys(box.K).sort()); assert.deepEqual(codes.sort(), Object.keys(box.F).sort());
  const api = S('api/_stories.cjs'); for (const c of [...kinds, ...codes]) assert.ok(api.includes(`'${c}'`), c + ' is not let through by the API');
  const bad = /\b(buy now|moon|guarantee\w*|will go up|safe|scam|compre|garantid\w+|vai subir|seguro|golpista|score|nota)\b/i;
  for (const [k, w] of Object.entries(box.K)) { assert.equal(w.length, 4, k); assert.match(w[2][0], /\bif\b|\bdown when\b/i, k); assert.match(w[2][1], /\bse\b|\bcai quando\b/i, k); for (const x of w) { assert.equal(x.length, 2, k); for (const s of x) assert.ok(s.length > 3 && s.length < 200 && !bad.test(s), k + ': ' + s); } }
  for (const [c, w] of Object.entries(box.F)) for (const x of w.slice(0, 2)) for (const s of x) assert.ok(s.length > 3 && s.length < 160 && !bad.test(s), c + ': ' + s);
});

test('what we wrote and what the robot found never say the same thing twice', () => {
  const D = JSON.parse(S('data/nexora_theses.json')).tokens, seed = require('../api/_stories_seed.json').tokens; let both = 0;
  for (const [a, k] of Object.entries(D)) {
    if (!seed[a]) continue;
    box.by.set(a, {d: clean(seed[a])});
    const t = {full: a, web: k.site}, bot = box.flags(t, k).filter(x => x.bot).map(x => x.t[0]);
    if (bot.length && k.con) both++;
    const said = (k.con || []).map(c => c.t[0] + ' ' + c.d[0]).join(' ');
    if (/audit/i.test(said)) assert.ok(!bot.some(x => /audit/i.test(x)), k.sym + ' says twice that there is no audit');
    if (/test network/i.test(said)) assert.ok(!bot.some(x => /test network/i.test(x)), k.sym);
  }
  const t = {full: T, web: 'https://a.xyz/'}, con = [{src: 'site', t: ['It has not been audited.', 'x'], d: ['The site says so.', 'x']}, {src: 'dev', t: ['The audit is late.', 'x'], d: ['x', 'x']}];
  box.by.set(T, {d: {site: {f: [['AUDIT', 'q', 'u'], ['TAX', 'q', 'u']], away: []}}});
  assert.deepEqual(Array.from(box.flags(t, {con}), x => x.t[0]), ['Each trade pays a tax.']); assert.equal(box.con(t, {con}).length, 2);
  box.by.set(T, {d: {site: {f: [], away: ['AUDIT']}}});      // the audit came: the written flag leaves by itself, what the dev said stays
  assert.deepEqual(Array.from(box.con(t, {con}), x => x.src), ['dev']);
});

test('no website and no X is a red flag only when DEX Screener was read', () => {
  box.by.set(T, {d: {lk: {at: 1, nm: 'X'}}}); assert.equal(box.flags({full: T}, null).length, 1);
  assert.equal(box.flags({full: T, xu: 'https://x.com/a'}, null).length, 0); assert.equal(box.flags({full: T, kr: {web: 'https://a.xyz'}}, null).length, 0);
  box.by.set(T, {d: {}}); assert.equal(box.flags({full: T}, null).length, 0);
});

test('what a wallet did after it recommended is what the chain says now, not what we wrote that day', () => {
  const w = A(7), v = A(8), k = {calls: [{w, on: '2026-12-28', say: ['a', 'b']}, {w: v, on: '2026-12-28'}, {h: 'x'}]};
  box.by.set(T, {d: {dev: {a: A(9)}, calls: {at: 1798500000, l: [[w, 1, 1, 1, 's'], [v, 1, 1, 1, 'u'], [A(3), 5, 1, 1, 'h'], [A(9), 2, 1, 1, 'h']]}}});
  const r = box.who({full: T}, k);
  assert.equal(r.W[0].sold, 1); assert.equal(r.W[0].rd, 1798500000); assert.equal(r.W[1].sold, undefined); assert.equal(r.W[1].on, '2026-12-28');
  assert.deepEqual(Array.from(r.N, x => x[0]), [A(9), A(3)]);      // the wallet that launched it comes first
});

test('"never sold" is only said when the last reading says so', () => {
  const say = (d, ok) => { box.by.set(T, {d: {dev: d}}); return Array.from(box.did({full: T, ok, gate: {}}), x => x[0]).join('|'); };
  assert.match(say({a: T, sold: 0, now: 1}, true), /Never sold/); assert.doesNotMatch(say({a: T, sold: 0, now: 1}, false), /Never sold/);
  assert.match(say({a: T, sold: 2, now: 0}, true), /Sold 2 times/); assert.doesNotMatch(say({a: T, sold: 2}, true), /Never sold/); assert.doesNotMatch(say({a: T, sold: 0, side: 1}, true), /Never sold/);
});

test('every token has THESIS, DEV and CALLS; the robots have their own workflow and look after each other', () => {
  assert.match(th, /return !t \? "" : "tdc" \+/); assert.match(S('index.html'), /nx-ty/);
  assert.match(S('scripts/radar/keepers.sh'), /radar-stories/); const y = S('.github/workflows/radar-stories.yml');
  assert.match(y, /keeper-off/); assert.match(y, /cp \.st-out\/stories\.json \.st-out\/stories_work\.json/);
  assert.match(S('api/activity.js'), /k !== 'st'/);
});
