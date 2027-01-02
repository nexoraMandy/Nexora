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
