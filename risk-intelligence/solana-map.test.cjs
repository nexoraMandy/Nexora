// SOLANA ON THE SAME MAP (02/01/2027; the owner: "Coloque a Solana no mapa de bolhas e integre o robô da Solana ao site, não precisa deixar Solana separado já que tem filtros").
// One list of wallets and one of tokens for every network: no tabs, no second set of data. And an address of Solana keeps its capital and small letters everywhere.
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const read = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
const fn = (src, name) => { const m = src.match(new RegExp('^function ' + name + '\\([\\s\\S]*?^}', 'm')); assert.ok(m, name + ' not found'); return m[0]; };
const page = read('index.html'), sol = read('scripts/solana.js'), ui = read('scripts/redesign.js');
const S = '7yV9JzdVQoE5NA6A9fpU82kHoZhYJ5YV7ejuND6Kpump', E = '0x' + 'ab'.repeat(20);

test('the page has one map: the wallets and the tokens of Solana are in the lists everybody reads', () => {
  const m = page.match(/const ee=(\[\{.*?\}\]),te=(\[\{.*?\}\]),ne=/s);
  assert.ok(m, 'the lists of the page');
  const radar = JSON.parse(read('data/nexora_token_radar_sol.json')), passed = (radar.tokens || []).filter(t => t.gate && Array.isArray(t.gateReasons) && !t.gateReasons.length).length;
  if (passed) assert.ok(/chain:"solana"/.test(m[2]) && /chain:"robinhood"/.test(m[2]), 'tokens of Solana and of the other networks in the same list');
  if (/net:"solana"/.test(m[1])) assert.ok(/net:"robinhood"/.test(m[1]), 'wallets of Solana and of the other networks in the same list');
  for (const old of ['id="nxso"', 'NXSOD', 'nxSoTabs', 'nxSoIs(', 'nxSoGo(', 'data-nxso-tab']) assert.ok(!page.includes(old), old + ' is of the two tabs of before');
  for (const f of ['scripts/solana.js', 'scripts/solana.py', 'scripts/share_link.js', 'scripts/wallets_v3.js']) assert.ok(!/nxSoIs\(|nxSoGo\(|NXSOD/.test(read(f)), f);
});

test('the wallets under observation have no place on the map of everybody: only with the filter on Solana', () => {
  assert.match(page, /if \(w\.off\) return nxSoFewOn\(w\) \? _e\[w\.id\] : null;/);
  const few = new Function('NXUI', fn(sol, 'nxSoFew') + '; return nxSoFew();');
  assert.strictEqual(few({on: 1, f: {net: 'solana'}}), true);
  assert.strictEqual(few({on: 1, f: {net: ''}}), false);
  assert.strictEqual(few({on: 1, f: {net: 'base'}}), false);
  assert.strictEqual(few({on: 0, f: {net: 'solana'}}), false);      // the design of before (?ui=old) has no filter of networks
  // and the other filters that are on count for them too: how long a wallet stays, and the short records
  const on = (NXUI, NXWI) => new Function('NXUI', 'NXWI', 'nxWiStyle', 'nxUiShort', fn(sol, 'nxSoFew') + fn(sol, 'nxSoFewOn') + '; return nxSoFewOn;')(NXUI, NXWI, w => w.st, w => w.closed < 20);
  const w = {off: 'few', st: 'q', closed: 8}, sol1 = {on: 1, f: {net: 'solana', e20: 0}};
  assert.strictEqual(on(sol1, {f: null})(w), true);
  assert.strictEqual(on(sol1, {f: 'q'})(w), true);
  assert.strictEqual(on(sol1, {f: 'p'})(w), false);
  assert.strictEqual(on({on: 1, f: {net: 'solana', e20: 1}}, {f: null})(w), false);
  assert.strictEqual(on(sol1, {f: null})({off: 'zero', st: 'q', closed: 30}), false);      // another kind of observation never has a place
  assert.strictEqual(on({on: 1, f: {net: '', e20: 0}}, {f: null})(w), false);
});

test('an address of Solana is found in a text with its own letters, and an EVM one is never taken for it', () => {
  const addr = new Function(fn(sol, 'nxSoAddr') + '; return nxSoAddr;')();
  assert.strictEqual(addr('olha esse ' + S + ' por favor'), S);
  assert.strictEqual(addr(S), S);
  assert.strictEqual(addr(E), '');
  assert.strictEqual(addr('0x' + 'ab'.repeat(32)), '');                        // the id of a V4 pool
  assert.strictEqual(addr('qual a melhor carteira do mapa de bolhas da nexora?'), '');
  assert.strictEqual(addr('https://dexscreener.com/solana/' + S), S);
});

test('the search: an address of Solana matches only with its own capital and small letters; the EVM ones as before', () => {
  const te = [{id: 't1', sym: '$PIXEL', chain: 'solana', full: S}, {id: 't2', sym: '$ABC', chain: 'base', full: E}], ee = [{id: 'w1', a: '9duE...52CJ', net: 'solana', full: '9duE21Pvu1j2fbnHB378encL9NtkaStkedLMGJiR52CJ', rank: 2}];
  const match = new Function('te', 'ee', 'nxV3In', 'nxV3Rank', fn(ui, 'nxUiMatch') + '; return nxUiMatch;')(te, ee, () => ee, () => 1);
  const ids = q => match(q).map(x => x[1].id);
  assert.deepStrictEqual(ids(S.slice(0, 7)), ['t1']);
  assert.deepStrictEqual(ids(S.slice(0, 7).toLowerCase()), []);
  assert.deepStrictEqual(ids(S), ['t1']);
  assert.deepStrictEqual(ids('9duE21P'), ['w1']);
  assert.deepStrictEqual(ids(E.slice(0, 8).toUpperCase().replace('0X', '0x')), ['t2']);      // EVM: any case
  assert.deepStrictEqual(ids('$pixel'), ['t1']);
  const full = new Function('nxAddr', fn(ui, 'nxUiFull') + '; return nxUiFull;')(a => /^(?:0x[0-9a-f]{40}|[1-9A-HJ-NP-Za-km-z]{32,44})$/.test(a || ''));
  assert.ok(full(S) && full(E) && full(E.toUpperCase().replace('0X', '0x')) && !full(S.slice(0, 20)) && !full('0x' + 'zz'.repeat(20)));
});

test('the networks the site names in a sentence come from its own list, Solana last', () => {
  const say = nets => new Function('NXNETS', fn(ui, 'nxUiNetsSay') + '; return nxUiNetsSay;')(nets);
  const all = {robinhood: {n: 'Robinhood Chain'}, base: {n: 'Base'}, solana: {n: 'Solana', w: 'sol'}, ink: {n: 'Ink'}};
  assert.strictEqual(say(all)(''), 'Robinhood Chain, Base, Ink and Solana');
  assert.strictEqual(say(all)('na '), 'na Robinhood Chain, na Base, na Ink e na Solana');
  assert.strictEqual(say({robinhood: {n: 'Robinhood Chain'}, base: {n: 'Base'}})('a '), 'a Robinhood Chain e a Base');
});

test('the robot of Solana puts its tokens on the order all the lists share, and keeps the record of the signals', () => {
  const robot = read('scripts/radar/sol_live.py'), flow = read('.github/workflows/radar-solana.yml');
  assert.match(robot, /V\.base_places\(radar, /);
  assert.match(robot, /record\.keep\(out, 'sol', T\.CHAIN, page, now/);
  assert.match(flow, /record_sol\.json/);
  assert.match(read('api/activity.js'), /\['top10', 'base', 'ink', 'sol'\]\.map\(f => readState\('record_'/);
});

test('the reasons only Solana has are said on the map of the rejected too, with its two or three words', () => {
  const vm = require('node:vm'), box = vm.createContext({});
  const cut = (src, a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); assert.ok(i >= 0 && j > i, a); return src.slice(i, j); };
  vm.runInContext(cut(sol, 'const NXSOW = {', '\n};') + '\n};\n' + cut(sol, 'const NXSOR = {', '\n};') + '\n};this.W = NXSOW; this.R = NXSOR;', box);
  // every finding of the contract that only Solana has (a reading that did not come is not a reason to be there)
  const contract = Object.keys(box.W).filter(c => !/UNREAD|ERROR|UNKNOWN/.test(c) && c !== 'TRANSFER_PAUSABLE');
  assert.ok(contract.length >= 6);
  for (const c of contract) {
    const r = box.R[c];
    assert.ok(Array.isArray(r) && r.length === 5 && r[0] > 0 && r[0] < 9, c + ' has no words for the map of the rejected');
    for (const x of r.slice(1)) assert.ok(typeof x === 'string' && x.length > 3, c);
    assert.ok(r[1].length <= 24 && r[2].length <= 24, c + ': two or three words under a bubble');
    assert.strictEqual(r[1], r[1].toUpperCase()); assert.strictEqual(r[2], r[2].toUpperCase());
  }
  assert.ok(read('scripts/rejected_map.js').includes('TRANSFER_PAUSABLE:'), 'the one both worlds have is in the table of the map itself');
  // the page joins them to the table of the map by itself: never over a word the map already has, and a table that is not ready does not break it
  assert.ok(!page.includes('Object.assign(NXRJW, NXSOR)'), 'written next to the table, the join ran before NXSOR existed and stopped the whole page');
  assert.match(page, /\nnxSoRj\(\);\n/); assert.match(fn(sol, 'nxSoSections'), /nxSoRj\(\);/);
  const join = (W, R) => { new Function('NXRJW', 'NXSOR', fn(sol, 'nxSoRj') + '; nxSoRj(); nxSoRj();')(W, R); return W; };
  const W = join({TRANSFER_PAUSABLE: [3, 'CAN BE PAUSED'], WHITELIST: ['mine']}, box.R);
  assert.deepStrictEqual(W.FREEZE_AUTHORITY, box.R.FREEZE_AUTHORITY); assert.deepStrictEqual(W.WHITELIST, ['mine']); assert.strictEqual(W.TRANSFER_PAUSABLE[1], 'CAN BE PAUSED');
  assert.doesNotThrow(() => new Function('NXSOR', fn(sol, 'nxSoRj') + '; nxSoRj();')(box.R), 'no map of the rejected on the page');
  assert.doesNotThrow(() => new Function('NXSOR', fn(sol, 'nxSoRj') + '; nxSoRj(); const NXRJW = {};')(box.R), 'the table comes later in the block');
});

test('the robot that reads the state of the wallets never takes a wallet of Solana: one in its questions stopped the reading of all', () => {
  const life = read('scripts/radar/wallet_life.py'), exp = read('scripts/radar/export_watchlist.py');
  assert.match(life, /get\('list', \[\]\) if EVM\.fullmatch\(str\(w\[0\]\)\)\}/, 'the list of the robot');
  assert.match(life, /addresses = \[a for a in addresses if EVM\.fullmatch\(str\(a\)\)\]/, 'and the questions about the money');
  assert.match(exp, /for x in before\['list'\] if x\[2\] in \{c for c, _ in read\}/, 'a renewal of the map does not say that the wallet of Solana left');
  // the page gives that robot the wallets of every network in one list
  const list = JSON.parse(read('api/_share_wallets.json')).list, evm = /^0x[0-9a-f]{40}$/;
  if (list.some(w => w[2] === 'solana')) assert.ok(list.filter(w => w[2] === 'solana').every(w => !evm.test(w[0])) && list.some(w => evm.test(w[0])));
});

test('a wallet under observation that traded a token is never called a wallet of the map', () => {
  const game = read('scripts/redesign_game.js'), pages = read('scripts/redesign_pages.js');
  const mk = lang => new Function('ae', 'nxUiT', 'nxUiPkSats', fn(ui, 'nxUiFew') + ';' + fn(game, 'nxUiPkSay') + '; return {W: nxUiTokW, say: nxUiPkSay};')(
    {a: {}, b: {off: 'few'}, c: {off: 'few'}, d: {off: 'zero'}}, (en, pt) => lang === 'pt' ? pt : en, n => ({n: n.d.e.length, held: 0}));
  const en = mk('en'), pt = mk('pt'), tok = (...ws) => ({k: 't', d: {e: ws.map(w => ({w}))}});
  assert.deepStrictEqual(en.W(tok('a', 'b', 'c').d), {m: 1, o: 2});
  assert.deepStrictEqual(en.W(tok('a', 'd').d), {m: 2, o: 0});      // emptied, idle...: a wallet of the map that is out for now, not one that never reached it
  assert.strictEqual(en.say(tok('b')), 'On the map: 1 wallet under observation traded it.');
  assert.strictEqual(pt.say(tok('b', 'c')), 'No mapa: 2 carteiras em observação negociaram ele.');
  assert.strictEqual(pt.say(tok('a', 'b')), 'No mapa: 1 carteira do mapa e 1 em observação negociaram ele.');
  assert.strictEqual(pt.say(tok('a')), 'No mapa: 1 carteira do mapa negociou ele.');
  // the answer on top of the token page, the row of the card at the side, and the filter "held by top wallets"
  assert.match(pages, /UNDER OBSERVATION TRADED IT\]\{ OBS\}/);
  assert.match(game, /W\.o && !W\.m \? st\(T\("UNDER OBSERVATION IN IT", "EM OBSERVAÇÃO NELE"\), W\.o\)/);
  assert.match(ui, /t\.e\.some\(e => e\.rc > \.5 && !nxUiFew\(ae\[e\.w\]\)\)/);
});
