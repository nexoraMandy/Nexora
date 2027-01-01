'use strict';
// Tokens made by a factory that keeps the contract, and the launches of Bankr (30/12/2026, owner: "deve ter um toque a mais de pesquisa… quem controla e o Deployer").
// Two things made good tokens be refused:
//  1. THE CONTRACT. The factory of Doppler (the "Airlock"; Bankr used it until its own launcher, and Long still does) stays written as the owner of every token it makes, and the
//     code has a mint and a lock. GoPlus sees "an owner that can mint and pause" and says so. The factory has no way to use either after the launch, and that is not
//     believed here, it is tried: the mint is asked in the name of the owner, the step that would open it is asked too, and both have to refuse (sealed()).
//  2. WHO LAUNCHED IT. Bankr signs the launch of everybody with its own wallets, so "the dev" was a robot with hundreds of thousands of launches. Who asked for the launch and who receives
//     the fees are written in the launch transaction. Bankr's public list says which address is which, and an address only counts when it is written there (record()).
// Nothing here approves a token: it takes two false alarms away and gives the rest of the analysis the right wallets to look at.
const L = require('./_scan_lib.cjs');
const POOL = require('./_scan_pool.cjs');
const DATA = require('./_scan_data.json');

const lc = a => String(a || '').toLowerCase();
const sel = s => '0x' + POOL.keccak(Buffer.from(s)).slice(0, 8);
const S = { owner: sel('owner()'), asset: sel('getAssetData(address)'), mint: sel('mintInflation()'), migrate: sel('migrate(address)'), started: sel('currentYearStart()') };
// MintingNotStartedYet(): the yearly mint only begins when the pool moves on. WrongPoolStatus(expected, found): the pool never does, its liquidity is locked for good.
const NOT_STARTED = sel('MintingNotStartedYet()'), WRONG_STATUS = sel('WrongPoolStatus(uint8,uint8)'), LOCKED = 2;
// NewOwnerIsZeroAddress(): moving the pool on would hand the token to nobody, and the contract refuses that: it stays where it is for good too.
const NO_HEIR = sel('NewOwnerIsZeroAddress()');
const AIRLOCK = { base: '0x660eaaedebc968f8f3694354fa8ec0b4c5ba8d12', robinhood: '0xeb7c034704ef8dcd2d32324c1545f62fb4ad0862' };
const FALSE_ALARMS = new Set(['MINTABLE_BY_OWNER', 'TRANSFER_PAUSABLE']);
const BANKR = 'https://api.bankr.bot/token-launches/', TYPES = new Set(['doppler', 'bankr_v4']);

// What a call answers, with the data of a refusal: {ok: hex} or {no: hex}. Null = it was not read.
async function ask(to, data, from) {
  for (let i = 0; i < 4; i++) {
    const url = L.NET.main[i % L.NET.main.length];
    const r = await fetch(url, { method: 'POST', headers: { 'content-type': 'application/json', 'user-agent': L.UA }, signal: AbortSignal.timeout(10000), cache: 'no-store',
      body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'eth_call', params: [{ to, data, ...(from ? { from } : {}) }, 'latest'] }) }).then(x => x.json()).catch(() => null);
    if (r && typeof r.result === 'string') return { ok: r.result };
    const why = r && r.error && r.error.data;
    const hex = typeof why === 'string' ? why : why && typeof why.data === 'string' ? why.data : null;
    if (hex && /^0x([0-9a-f]{8}|$)/i.test(hex)) return { no: hex.toLowerCase() };
    await L.sleep(400 + 600 * i);
  }
  return null;
}

// Null = the owner is not the factory (nothing to say here); {no: why} = it is, but something could not be shown to be closed: the alarm stays; {ok: 1, factory}.
async function sealed(token) {
  const lock = AIRLOCK[L.CHAIN];
  if (!lock) return null;
  const own = await ask(token, S.owner);
  if (!own || !own.ok || own.ok.length < 66 || L.unpad(own.ok) !== lock) return null;
  const [asset, mint, move] = await Promise.all([ask(lock, S.asset + L.pad(token).slice(2)), ask(token, S.mint, lock), ask(lock, S.migrate + L.pad(token).slice(2))]);
  const no = judge(asset, mint, move);
  return no ? { no, factory: lock } : { ok: 1, factory: lock };
}
// What the answers prove (pure; the same in scripts/radar/factory.py). '' = closed for good; else what is still open.
function judge(asset, mint, move) {
  if (!asset || !asset.ok || !mint || !move) return 'unread';
  const w = i => L.unpad('0x' + asset.ok.slice(2 + 64 * i, 66 + 64 * i));
  if (asset.ok.length < 2 + 64 * 10 || w(4) === L.A.NATIVE) return 'not of the factory';      // it did not make this token
  if (!L.BURN.has(w(1)) || !L.BURN.has(w(2))) return 'governance';                          // the timelock and the governance: somebody could still be handed the token
  if (!mint.no || !(mint.no === '0x' || mint.no.startsWith(NOT_STARTED))) return 'mint';    // '0x' = no such function: a token that never had a mint
  const go = move.no || '';
  return go.startsWith(NO_HEIR) || (go.startsWith(WRONG_STATUS) && L.int('0x' + go.slice(10 + 64, 10 + 128)) === LOCKED) ? '' : 'pool';
}

// The launch as Bankr tells it, kept only where the launch transaction shows it. Null = Bankr does not know the token; {no: why} = it does, but it could not be checked.
const who = p => { const a = lc(p && (p.walletAddress || p.address)); return L.ADDRESS.test(a) ? a : null; };
const handle = p => { const x = p && p.xUsername; return typeof x === 'string' && /^\w{1,15}$/.test(x) ? x : null; };
async function record(token) {
  const d = await L.fetchJson(BANKR + token, { timeout: 8000, tries: 3 }).catch(() => undefined);
  if (d === undefined) return { no: 'unread' };
  const x = d && (d.launch || d);
  if (!x || lc(x.tokenAddress) !== token || x.chain !== L.CHAIN || !TYPES.has(x.launchType) || !/^0x[0-9a-f]{64}$/i.test(x.txHash || '')) return null;
  const hash = lc(x.txHash);
  const read = () => L.batch([['eth_getTransactionByHash', [hash]], ['eth_getTransactionReceipt', [hash]]], { workers: 1 });
  let [tx, rc] = await read().catch(() => []);
  if ((!tx || !rc) && L.ARCHIVE[L.CHAIN]) [tx, rc] = await L.past(L.CHAIN, { token }, read).catch(() => []);        // months ago: some of the usual nodes let it go
  if (!tx || !rc) return { no: 'unread' };
  const zero = L.pad(L.A.NATIVE);
  const first = (rc.logs || []).find(g => lc(g.address) === token && (g.topics || []).length === 3 && g.topics[0] === L.T.TRANSFER && g.topics[1] === zero);
  if (!first) return { no: 'mint' };                                                      // that transaction did not make this token
  const text = lc(tx.from) + lc(tx.input) + (rc.logs || []).map(g => (g.topics || []).join('') + g.data).join('').toLowerCase();
  const written = a => a && text.includes(a.slice(2));
  const asked = who(x.deployer), fees = [...new Set([who(x.feeRecipient), ...(Array.isArray(x.feeRecipients) ? x.feeRecipients.map(who) : [])])].filter(Boolean);
  const good = [asked, ...fees].filter(written);
  if (!good.length) return { no: 'wallets' };
  return { era: x.launchType === 'doppler' ? 'old' : 'new', by: written(asked) ? asked : null, fees: fees.filter(written), byX: written(asked) ? handle(x.deployer) : null,
    feesX: written(who(x.feeRecipient)) ? handle(x.feeRecipient) : null, unseen: [asked, ...fees].filter(a => a && !written(a)).length || undefined,
    mint: { block: L.int(rc.blockNumber), tx: hash, signer: lc(tx.from), to: L.unpad(first.topics[2]), factory: lc(tx.to) || null } };
}

// Who the dev is among the wallets of the launch. A wallet that asks for launch after launch (or signs like a service) says nothing about whose token it is: when somebody else receives the
// fees, that one is the dev; when nobody is left, the dev cannot be known ({robot: 1}), as before.
async function asked(a) {
  const d = await L.fetchJson(BANKR + 'search?q=' + a, { timeout: 8000, tries: 2 }).catch(() => null), g = d && d.groups && d.groups.byDeployer;
  return g && Array.isArray(g.results) ? { n: g.results.filter(x => who(x.deployer) === a).length, more: g.hasMore ? 1 : 0 } : null;
}
async function people(rec) {
  const all = [...new Set([rec.by, ...rec.fees].filter(Boolean))];
  const [much, nonce] = await Promise.all([Promise.all(all.map(asked)), L.batch(all.map(a => ['eth_getTransactionCount', [a, 'latest']]), { workers: 1 })]);
  if (nonce.some(x => x == null)) throw new L.Incomplete('nonce of who launched it');
  const own = all.filter((a, i) => L.int(nonce[i]) < DATA.deep.SERVICE_NONCE && !(much[i] && much[i].more)), i = all.indexOf(rec.by);
  return { dev: own.includes(rec.by) ? rec.by : own[0] || rec.by || all[0], all: own, ...(own.length ? {} : { robot: 1 }), ...(i >= 0 && much[i] ? much[i] : {}) };
}

// How many tokens the wallet that signed a launch asked the same factory for ($KIT, 01/01/2027: a person with 9,772 transactions and one single launch was taken for a launch robot). The
// launch transaction names who asked and the token in the same event; the other events of that kind that name the same wallet are its other launches. Null = no event names it: a robot that
// signs for somebody else is not named, and nothing is known.
async function launchesBy(mint, token, head, deadline) {
  const rc = await L.call('eth_getTransactionReceipt', [mint.tx]);
  if (!rc) throw new L.Incomplete('launch receipt missing');
  const me = L.pad(mint.signer), it = L.pad(lc(token)), own = (rc.logs || []).find(g => { const t = (g.topics || []).slice(1).map(lc); return lc(g.address) !== lc(token) && t.includes(me) && t.includes(it); });
  if (!own) return null;
  const at = own.topics.map(lc).indexOf(me, 1), all = await L.logs(L.NET.days ? 0 : Math.max(0, mint.block - 20000000), head, [lc(own.topics[0]), ...Array(at - 1).fill(null), me], { address: lc(own.address), deadline });
  return new Set([...all.map(g => g.transactionHash), mint.tx]).size;
}

// The reasons of GoPlus without the two false alarms, when they were shown to be false; what was taken away is kept in the proof.
const clear = (reasons, seal) => (seal && seal.ok ? reasons.filter(c => !FALSE_ALARMS.has(c) || !(seal.cleared || (seal.cleared = [])).push(c)) : reasons);

// What the page tells about it (scripts/networks.py, nxBankr), only what was read. Null = nothing to tell.
function info(s) {
  const f = s.fac || {}, r = f.rec && !f.rec.no ? f.rec : null, by = (s.dev || {}).by || {}, seal = f.seal && f.seal.ok ? 1 : 0;
  if (!r && !seal) return null;
  return { ...(seal ? { seal, keeper: f.seal.factory, ...(f.seal.cleared ? { cleared: f.seal.cleared } : {}) } : {}),
    ...(r ? { bankr: 1, era: r.era, by: r.by, byX: r.byX, fees: r.fees, feesX: r.feesX, ...(r.by && r.mint.signer !== r.by ? { relay: r.mint.signer } : {}), ...(by.n != null ? { n: by.n, more: by.more } : {}) } : {}) };
}

module.exports = { clear, info, people, launchesBy, asked, judge, sealed, record, ask, AIRLOCK, FALSE_ALARMS, S, NOT_STARTED, WRONG_STATUS };
