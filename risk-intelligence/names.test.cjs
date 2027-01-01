'use strict';
// Is a token the original, and why it fell (api/_scan_name.cjs, _scan_fell.cjs; owner, 31/12/2026, after the film of $OOZE). The numbers are the real ones of that token.
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const N = require('../api/_scan_name.cjs'), F = require('../api/_scan_fell.cjs'), T = require('../api/_scan_token.cjs'), { cleanTop } = require('../api/activity.js');
const read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8'), A = '0x' + 'a'.repeat(40), B = '0x' + 'b'.repeat(40), C = '0x' + 'c'.repeat(40);
const V = (swarm, proof, market = [], chain = 'ink') => N.verdict({ token: A, chain, swarm, proof, market });

test('the verdict: the project decides, never who came first nor how many there are', () => {
  const swarm = { n: 44, b: 34, m: 281 };                   // $OOZE: 34 tokens with its name were opened before it, the first one 4 h 41 earlier
  assert.deepEqual(V(swarm, { own: 'launcher' }), { v: 'own', how: 'launcher', n: 44, b: 34, m: 281 });
  assert.equal(V(swarm, { no: 'silent' }).v, 'open');       // the same crowd, and a site that says nothing
  assert.equal(V(swarm, { no: 'unread' }).v, 'open');
  assert.deepEqual(V(swarm, { other: [B] }), { v: 'copy', of: B, n: 44, b: 34, m: 281 });
  assert.equal(V({ n: 1, b: 0, m: 0 }, { other: [B] }).v, 'copy');      // alone that day, and the project shows another contract
  assert.equal(V({ n: 9, b: 0, m: 0 }, { no: 'site' }).v, 'first');     // the copies came after it
  assert.equal(V({ n: 2, b: 1, m: 30 }, { no: 'site' }).v, 'name');     // one other of the same name is not a crowd
  assert.equal(V({ n: 1, b: 0, m: 0 }, { no: 'site' }).v, 'only');
  assert.equal(V(null, { no: 'site' }, null), null);                    // nothing was read: nothing is said
});

test('an older and much larger token of the same name on the same chain', () => {
  const me = { c: 'ink', t: A, at: 2000, mc: 30000, liq: 9000, v: 5 }, big = { c: 'ink', t: B, at: 1000, mc: 400000, liq: 60000, v: 5 };
  const s = { n: 1, b: 0, m: 0 }, no = { no: 'silent' };
  assert.deepEqual(V(s, no, [me, big]), { v: 'open', of: B, n: 1, b: 0 });
  assert.equal(V(s, { own: 'site' }, [me, big]).v, 'own');              // a project may have the name of an older one
  assert.equal(V(s, no, [me, { ...big, at: 3000 }]).v, 'only');         // newer: the copy is the other one
  assert.notEqual(V(s, no, [me, { ...big, c: 'solana' }]).v, 'open');   // another chain: the same project may be on both
  assert.notEqual(V(s, no, [me, { ...big, liq: 900 }]).v, 'open');      // no money in it
  assert.notEqual(V(s, no, [me, { ...big, mc: 60000 }]).v, 'open');
});

test('names written with look-alike letters are the same name', () => {
  assert.equal(N.norm('$ooze'), 'OOZE'); assert.equal(N.norm('ОOZЕ'), 'OOZE'); assert.equal(N.norm(' O.O Z-E '), 'OOZE');
  assert.notEqual(N.norm('OOZES'), N.norm('OOZE')); assert.equal(N.norm('🌀'), '');
});

test('addresses are read whole, and the answers of many contracts one by one', () => {
  assert.deepEqual([...N.found(`ca:${A.toUpperCase().replace('0X', '0x')} tx 0x${'1'.repeat(64)} ${B}, ${B}`)], [A, B]);
  const w = n => BigInt(n).toString(16).padStart(64, '0'), str = s => { const h = Buffer.from(s).toString('hex'); return w(32) + w(s.length) + h.padEnd(64, '0'); };
  const one = (ok, d) => w(ok) + w(64) + w(d.length / 2) + d.padEnd(Math.ceil(d.length / 64) * 64, '0'), parts = [one(1, str('OOZE')), one(0, ''), one(1, str('Bloop'))];
  let off = 96, heads = ''; for (const p of parts) { heads += w(off); off += p.length / 2; }
  const out = N.unpack('0x' + w(32) + w(3) + heads + parts.join(''), 3), L = require('../api/_scan_lib.cjs');
  assert.deepEqual(out.map(x => x && L.decodeString(x)), ['OOZE', null, 'Bloop']);
  assert.match(N.pack([A, B], '0x95d89b41'), /^0xbce38bd7/);
});

test('why it fell: the worst two hours, without the first half hour and without one odd swap', () => {
  const S = [];
  for (let m = 0; m < 1440; m++) S.push([m * 60, m < 600 ? 10 : m < 720 ? 10 - 6 * (m - 600) / 120 : 4]);      // flat, 60% down in two hours, flat
  const w = F.worst(S, 0);
  assert.ok(Math.abs(w.d - 60) < 6 && w.a >= 34000 && w.z <= 44000, JSON.stringify(w));
  const spike = S.map(([t, p], i) => [t, i === 200 ? .5 : p]);
  assert.ok(Math.abs(F.worst(spike, 0).d - 60) < 6);
  const start = S.map(([t, p]) => [t, t < 600 ? 90 : p]);     // the robots of the first minutes
  assert.ok(Math.abs(F.worst(start, F.SKIP_S).d - 60) < 6);
  assert.equal(F.worst([[1, 5]], 0), null);
});

test('why it fell: who traded in it, and the dev is only named when the group was read', () => {
  const T = [{ w: A, sold: 700, bought: 0 }, { w: A, sold: 100, bought: 0 }, { w: B, sold: 150, bought: 20 }, { w: C, sold: 0, bought: 300 }, { w: '0x1', sold: 50, bought: 0 }];
  assert.deepEqual(F.tell(T, new Set([C]), new Set([B])), { s: 3, b: 2, us: 1000, ub: 320, top: 100, dev: 0, my: 1 });
  assert.equal(F.tell(T, new Set([A])).dev, 1);
  assert.equal('dev' in F.tell(T), false);
});

test('the lists carry it field by field', () => {
  const x = { token: A, sym: '$OOZE', nm: { v: 'own', how: 'launcher', n: 44, b: 34, m: 281, of: '<b>', at: 5, nx: 9, c: 1 }, fw: { at: 5, to: 6, d: 61, s: 46, b: 32, us: 6600, ub: 2200, top: 30, dev: 0, my: 0, nx: 3, x: '<i>' } };
  const o = cleanTop({ version: 1, at: 5, list: [x], rejected: [{ ...x, token: B, rj: 5, rk: 'perm', why: ['IMITATION'], nm: { v: 'copy', of: C, n: 3 }, fw: { slow: 1, d: 9, at: 5 } }] });
  assert.deepEqual(o.list[0].nm, { v: 'own', n: 44, b: 34, m: 281, how: 'launcher' });
  assert.deepEqual(o.list[0].fw, { at: 5, d: 61, to: 6, s: 46, b: 32, us: 6600, ub: 2200, top: 30, my: 0, dev: 0 });
  assert.deepEqual([o.rejected[0].why, o.rejected[0].nm, o.rejected[0].fw], [['IMITATION'], { v: 'copy', n: 3, b: 0, of: C }, { at: 5, d: 9, slow: 1 }]);
  assert.equal('nm' in cleanTop({ version: 1, at: 5, list: [{ token: A, sym: 'A', nm: { v: 'x', n: 1 }, fw: { d: 'a' } }] }).list[0], false);
});

test('every screen has a text for it, and the number that makes a crowd is not said', () => {
  assert.ok(T.VETO.has('IMITATION') && !T.VETO.has('NAME_UNPROVEN'));
  assert.deepEqual(N.CODES, { copy: 'IMITATION', open: 'NAME_UNPROVEN' });
  assert.match(read('scripts/radar/names.py'), /CODES = \{'copy': 'IMITATION', 'open': 'NAME_UNPROVEN'\}/);
  for (const [c, n] of [['IMITATION', 2], ['NAME_UNPROVEN', 1]]) for (const [f, k] of [['scripts/scan_queue.js', n], ['scripts/wallets_v3.js', 2], ['scripts/rejected_map.js', 1], ['api/_card.cjs', 1]]) assert.equal(read(f).split(c + ': [').length - 1, k, f + ' ' + c);
  const src = read('scripts/wallets_v3.js'), cut = src.slice(src.indexOf('function nxV3NameText'), src.indexOf('self.nxV3NameText'));
  const say = pt => { const box = { nxV3T: (e, p) => pt ? p : e, nxV3Up: s => s[0].toUpperCase() + s.slice(1), nxV3Zone: () => ['UTC', 'UTC', 0], nxV3When: () => 'Dec 22 · 15:23', nxV3Usd: v => 'US$ ' + v }; vm.createContext(box); vm.runInContext(cut + ';this.n = nxV3NameText; this.f = nxV3FellText;', box); return box; };
  const en = say(0), pt = say(1), own = { v: 'own', how: 'launcher', n: 44, b: 34 };
  assert.equal(en.n(own).t, "It is the original: it was launched by the contract of the project's own site. 43 other tokens with this name opened within a day of it, 34 of them before it");
  assert.equal(pt.n(own).t, 'É o original: ele foi lançado pelo contrato do próprio site do projeto. 43 outros tokens com esse nome abriram a menos de um dia dele, 34 antes dele');
  for (const v of ['own', 'copy', 'open', 'first', 'name', 'only']) for (const n of [1, 2, 44]) for (const b of [0, 1]) for (const s of [en, pt]) {
    const o = s.n({ v, n, b: n > 1 ? b : 0, of: B });
    if (o) { assert.equal(o.ok, v === 'copy' || v === 'open' ? 0 : 1); assert.doesNotMatch(o.t, /undefined|NaN|null/); }
  }
  assert.equal(en.n(null), null); assert.equal(en.f(null), ''); assert.equal(en.f({}), '');
  const w = { at: 1, d: 61, s: 46, b: 32, us: 6600, ub: 2200, top: 30, dev: 0 };
  assert.equal(pt.f(w), 'Por que caiu: em Dec 22 · 15:23 (UTC) ele perdeu 61% em até duas horas. 46 carteiras venderam cerca de US$ 6600 e 32 compraram US$ 2200; as três maiores fizeram 30% das vendas. Nenhuma das que venderam é do grupo do dev');
  assert.doesNotMatch(en.f({ ...w, us: 0, ub: 0, dev: undefined }), /US\$|dev/);      // a coin with no price, and a group that was not read
  assert.match(en.f({ slow: 1, d: 12 }), /slowly/);
});

test('the page with the name of the token is read, before the others ($KIT: /kit, 01/01/2027)', async t => {
  const real = globalThis.fetch, asked = [], pages = { '/': Array.from({ length: 9 }, (_, i) => `<a href="/docs/${i}">d</a>`).join('') + '<a href="/kit">$KIT</a><a href="/kitchen">no</a>', '/kit': `<p>${A}</p>` };
  t.after(() => { globalThis.fetch = real; });
  globalThis.fetch = async u => { const p = new URL(String(u)).pathname; asked.push(p); const b = p === '/robots.txt' ? '' : pages[p] || '<p>nothing</p>'; return new Response(b, { status: 200, headers: { 'content-type': 'text/html' } }); };
  const p = await N.project('https://example.com/', A, '$KIT');
  assert.ok(p.page.has(A)); assert.ok(asked.includes('/kit')); assert.ok(!asked.includes('/kitchen'));
  asked.length = 0; assert.ok(!(await N.project('https://example.com/', A)).page.has(A), 'without its name that page is not looked for'); assert.ok(!asked.includes('/kit'));
});
