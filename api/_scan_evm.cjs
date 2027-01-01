'use strict';
// The contract of a token on a chain GoPlus does not read (Ink, 28/12/2026). Two things are looked at, both on chain:
//  1. the code: which functions it has, who can call them (owner, roles), whether it can be replaced or destroyed. A power that hurts a
//     holder (pause, block a wallet, change the tax, make more tokens, touch balances) counts unless the owner was burned and no role is left;
//  2. the sale: a small contract (scripts/radar/probe/Probe.sol, never deployed: its code is lent to an address inside one eth_call) buys
//     the token in its own pool, moves it and sells it; then the same sale is tried from the address of real buyers, with what they hold,
//     which shows a list that blocks wallets. This is the on-chain sale simulation the other two chains still do not have.
// What could not be read never passes: CONTRACT_UNREAD (the code) and SELL_TEST_UNREAD (the sale).
// $PRIM and $GPU were refused by mistake (corrected 1/1/2027): freezing the art of a token is not blocking a wallet (ART), a "mint..." that only answers
// makes no tokens (onlyReads), a number compared in a sum is not a function (scanCode), and a holder whose tokens are locked, but who can unlock them alone and sell, is not blocked (canFree).
const L = require('./_scan_lib.cjs');
const POOL = require('./_scan_pool.cjs');
const B20 = require('./_scan_b20.cjs');
const PROBE = require('./_probe.json');

const lc = a => String(a || '').toLowerCase();
const HOST = '0x00000000000000000000000000000000c0ffee01';     // where the probe stands when it is not a real holder
const TEST_USD = 5, HOLDERS = 6, LOOK = 45000;                 // size of the test, real buyers tried, blocks where they are looked for
const MAX_COST = 0.1;                                          // the same limit as the tax of GoPlus (token_gate.MAX_TAX)
const word = v => BigInt.asUintN(256, BigInt(v)).toString(16).padStart(64, '0');
const at = (h, i) => h.slice(2 + 64 * i, 66 + 64 * i);
const num = (h, i) => BigInt('0x' + (at(h, i) || '0'));

// ---------------------------------------------------------------- 1. the code
const sel = s => '0x' + POOL.keccak(Buffer.from(s)).slice(0, 8);
// Functions with no danger, so their names do not have to be asked.
const PLAIN = ['name()', 'symbol()', 'decimals()', 'totalSupply()', 'balanceOf(address)', 'transfer(address,uint256)', 'allowance(address,address)', 'approve(address,uint256)',
  'transferFrom(address,address,uint256)', 'increaseAllowance(address,uint256)', 'decreaseAllowance(address,uint256)', 'permit(address,address,uint256,uint256,uint8,bytes32,bytes32)',
  'permit(address,address,uint256,uint256,bytes)', 'nonces(address)', 'DOMAIN_SEPARATOR()', 'PERMIT_TYPEHASH()', 'eip712Domain()', 'burn(uint256)', 'burnFrom(address,uint256)', 'owner()', 'getOwner()',
  'renounceOwnership()', 'transferOwnership(address)', 'acceptOwnership()', 'pendingOwner()', 'supportsInterface(bytes4)', 'tokenURI()', 'contractURI()', 'imageURI()', 'creator()', 'factory()', 'pool()',
  'setPool(address)', 'delegate(address)', 'delegates(address)', 'getVotes(address)', 'getPastVotes(address,uint256)', 'getPastTotalSupply(uint256)', 'numCheckpoints(address)', 'checkpoints(address,uint32)',
  'delegateBySig(address,uint256,uint256,uint8,bytes32,bytes32)', 'clock()', 'CLOCK_MODE()', 'hasRole(bytes32,address)', 'getRoleAdmin(bytes32)', 'grantRole(bytes32,address)', 'revokeRole(bytes32,address)',
  'renounceRole(bytes32,address)', 'DEFAULT_ADMIN_ROLE()', 'MINTER_ROLE()', 'PAUSER_ROLE()', 'paused()', 'transferAndCall(address,uint256)', 'transferAndCall(address,uint256,bytes)', 'approveAndCall(address,uint256)', 'version()'];
const NAMES = new Map(PLAIN.map(s => [sel(s), s]));
// name of the function -> what it lets somebody do. The same powers the gate refuses when GoPlus reports them (_scan_token.cjs).
const HARMLESS = /(exempt|exclude|receiver|recipient|wallet|collector|address|router|pair|swap|uri|metadata)/i;
// What is frozen is the art or the text of the token, not somebody's balance: freezeRenderer(), metadataFrozen(). With an address in it, it can be a wallet.
const ART = /^(the)?(renderer|metadata|(base|token|contract)?uri|art(work)?|images?|svg|traits?)$/i;
const freezesArt = name => /freeze|frozen/i.test(name) && !/address/.test(name.slice(name.indexOf('('))) && ART.test(name.split('(')[0].replace(/^(is|are)(?=[A-Z_])/, '').replace(/(un)?(freeze|frozen)/i, '').replace(/_/g, ''));
function powerOf(name) {
  const f = name.split('(')[0];
  if (freezesArt(name)) return null;
  if (/^(un)?pause(d?)$|^(set|toggle)_?(paused?|trading(enabled|open|status|active)?|transfers?(enabled|allowed)?)$|^(disable|stop|close|halt)_?(trading|transfers?)$|^pause(transfers?|trading)/i.test(f) && !/^paused$/i.test(f)) return 'TRANSFER_PAUSABLE';
  if (/black_?list|deny_?list|block_?list|sniper|banned/i.test(f) || /(^|_)bots?($|[A-Z_])|[a-z]Bots?($|[A-Z_])|^(un)?ban($|[A-Z_])|^(un)?freeze|[a-z_](Un)?[Ff]reeze|^(is_?)?frozen|[a-z]Frozen/.test(f) || /^(un)?block(ed)?(account|address|wallet|user)s?$/i.test(f)) return 'BLACKLIST';
  if (/white_?list/i.test(f)) return 'WHITELIST';
  if (/cooldown/i.test(f)) return 'TRADING_COOLDOWN';
  if (/^(set|update|change|adjust|raise|modify|reduce|lower)/i.test(f) && /(tax|fees?)($|[A-Z_]|percent|rate|bps)/i.test(f) && !HARMLESS.test(f)) return 'TAX_MODIFIABLE';
  if (/^(mint|issue)([A-Z_]|$)/.test(f) && !/^mint(ed|ing|er|able)/i.test(f)) return 'MINTABLE_BY_OWNER';
  if (/^(set_?balance|force_?transfer|seize|claw_?back|confiscate|wipe|destroy_?black|admin_?transfer|burn_?(from_?)?(account|user|holder))/i.test(f) || name === 'burn(address,uint256)') return 'OWNER_CAN_CHANGE_BALANCE';
  if (/^(upgradeTo|setImplementation)/i.test(f)) return 'UPGRADEABLE_PROXY';
  return null;
}

// The opcodes, without the data they push: selectors compared by the dispatcher, and delegatecall. (Selfdestruct is not looked for: since
// the Cancun upgrade it no longer removes a contract that already exists.)
function scanCode(code) {
  const b = Buffer.from(code.slice(2), 'hex'), ops = [], out = { sels: new Set(), sums: new Set(), delegate: false }, goes = new Set();
  // the metadata the compiler leaves at the end is data, not code
  const tail = b.length > 2 ? b.readUInt16BE(b.length - 2) : 0, end = tail > 20 && tail < 120 && tail + 2 < b.length && (b[b.length - 2 - tail] & 0xf0) === 0xa0 ? b.length - 2 - tail : b.length;
  for (let i = 0; i < end;) { const o = b[i], n = o >= 0x60 && o <= 0x7f ? o - 0x5f : 0; ops.push([o, n && (n <= 4 || n === 20) ? b.subarray(i + 1, i + 1 + n).toString('hex') : null]); i += n + 1; }
  const cmp = o => o === 0x14 || o === 0x03 || o === 0x18;            // EQ, SUB, XOR
  ops.forEach(([o, d], i) => {
    // code of another contract: fine when its address is written in this one (a library), not when it comes from somewhere else
    if (o === 0xf4 && !ops.slice(Math.max(0, i - 80), i).some(([p, a]) => p === 0x73 && a && !/^f{40}$/.test(a))) out.delegate = true;
    if (o < 0x60 || o > 0x63 || !d) return;
    const a = (ops[i + 1] || [])[0], c = (ops[i + 2] || [])[0];
    if (!((o === 0x63 || d.length >= 4) && (cmp(a) || (a >= 0x80 && a <= 0x8f && cmp(c))))) return;
    const s = '0x' + d.padStart(8, '0'), n = i + (cmp(a) ? 2 : 3), m = n + ((ops[n] || [])[0] === 0x15 ? 1 : 0), to = (ops[m] || [])[0];
    out.sels.add(s);
    if (to >= 0x60 && to <= 0x62 && (ops[m + 1] || [])[0] === 0x57) goes.add(s);      // the comparison decides where to go: a function
  });
  // A round number compared inside a sum (x * 1e9 / x == 1e9) and never to decide where to go: not a function.
  for (const s of out.sels) if (!goes.has(s) && Number(s) % 1e6 === 0) out.sums.add(s);
  for (const s of out.sums) out.sels.delete(s);
  return out;
}
// A clone that always runs the same other contract (EIP-1167 and its many forms): short, one fixed address inside, and no way to read
// another one (no storage, no call to ask for it). Nobody can change what it runs. Null = not that.
function cloneOf(code) {
  const b = Buffer.from(code.slice(2), 'hex');
  if (b.length > 1200) return null;
  let to = null, runs = false;
  for (let i = 0; i < b.length;) {
    const o = b[i], n = o >= 0x60 && o <= 0x7f ? o - 0x5f : 0;
    if (o === 0x54 || o === 0xfa || o === 0xf1 || o === 0xf2) return null;
    if (o === 0x73 && !runs) { const a = '0x' + b.subarray(i + 1, i + 21).toString('hex'); if (to && to !== a) return null; to = a; }
    if (o === 0xf4) { runs = true; if (b.length < 100) break; }
    if (runs && (o === 0xfd || o === 0xf3)) break;                    // what comes after it is data (the arguments of the clone)
    i += n + 1;
  }
  return runs && to ? to : null;
}
const SLOTS = ['0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc', '0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50',
  '0x7050c9e0f4ca769c69bd3a8ef740bc37934f8e2c036e5a723fd8ee048ed3f8c3'];      // implementation, beacon (EIP-1967), and the older one of OpenZeppelin

async function askNames(sels) {
  const unknown = sels.filter(s => !NAMES.has(s));
  for (let i = 0; i < unknown.length; i += 40) {
    const d = await L.fetchJson('https://api.openchain.xyz/signature-database/v1/lookup?filter=true&function=' + unknown.slice(i, i + 40).join(','), { timeout: 8000, tries: 2 }).catch(() => null);
    for (const [s, list] of Object.entries(((d || {}).result || {}).function || {})) {
      const names = (list || []).map(x => x && x.name).filter(n => typeof n === 'string' && sel(n) === s);
      // two functions can share the four bytes: the one that would hurt is the one that counts
      if (names.length) NAMES.set(s, names.find(powerOf) || names[0]);
    }
  }
  return sels.map(s => NAMES.get(s) || null);
}

// A "mint..." that only answers (mintTimeOf, mintPrice) makes no tokens: asked from the address of the owner and not allowed to write, it still gives a number.
// Whoever makes tokens has to write. null = the node did not say.
async function onlyReads(token, who, name) {
  const args = name.slice(name.indexOf('(') + 1, -1).split(',').filter(Boolean);
  if (args.some(a => a !== 'address' && !/^uint\d*$/.test(a))) return false;
  const data = sel(name) + args.map(a => (a === 'address' ? word(who) : word(1))).join(''), n = (data.length - 2) / 2;
  const r = await L.call('eth_call', [{ from: who, to: who, data: PROBE.reads + word(token) + word(64) + word(n) + data.slice(2).padEnd(Math.ceil(n / 32) * 64, '0'), gas: '0x1312d00' }, 'latest', { [who]: { code: PROBE.code } }], { tries: 3 }).catch(e => { if (e.soft) throw e; return null; });
  return r && r.length >= 66 ? num(r, 0) >= 32n : null;
}

// {owner: null (the code has none) | 'burned' | address, roles: n, powers: {reason: [function]}, unknown: n, bad: [reason], undo: {what locks: what unlocks}}
async function readCode(token, born) {
  let code = await L.call('eth_getCode', [token, 'latest']);
  if (!code || code === '0x') return null;
  const clone = cloneOf(code), bad = [];
  if (clone) code = await L.call('eth_getCode', [clone, 'latest']);
  const c = scanCode(code), sels = [...c.sels];
  if (!c.sels.has('0xa9059cbb') || !c.sels.has('0x70a08231')) {       // not a code this reader understands (or a proxy with everything elsewhere)
    const slots = await L.batch(SLOTS.map(s => ['eth_getStorageAt', [token, s, 'latest']]), { workers: 1 });
    return slots.some(v => v && L.big(v) !== 0n) ? { clone, owner: null, roles: 0, powers: { UPGRADEABLE_PROXY: ['proxy'] }, unknown: 0, bad: ['UPGRADEABLE_PROXY'] } : null;
  }
  if (c.delegate) {
    const slots = await L.batch(SLOTS.map(s => ['eth_getStorageAt', [token, s, 'latest']]), { workers: 1 });
    if (slots.some(v => v == null)) return null;
    if (slots.some(v => L.big(v) !== 0n)) bad.push('UPGRADEABLE_PROXY'); else return null;      // runs code from an address we do not know
  }
  const names = await askNames(sels), powers = {};
  names.forEach(n => { const p = n && powerOf(n); if (p) (powers[p] || (powers[p] = [])).push(n); });
  const get = async s => { const r = await L.call('eth_call', [{ to: token, data: sel(s) }, 'latest'], { tries: 2 }).catch(e => { if (e.soft) throw e; return null; }); return r && r.length >= 66 ? L.unpad(r.slice(0, 66)) : null; };
  let owner = null;
  for (const f of ['owner()', 'getOwner()']) if (!owner && c.sels.has(sel(f))) owner = await get(f);
  const creator = c.sels.has(sel('creator()')) ? await get('creator()') : null;
  if (owner && L.BURN.has(owner)) owner = 'burned';
  let roles = 0;
  if (c.sels.has(sel('hasRole(bytes32,address)'))) {
    const rows = await L.logs(born || 0, await L.head(), [[B20.T_GRANTED, B20.T_REVOKED]], { address: token });
    roles = Object.values(B20.holders(rows)).reduce((n, set) => n + [...set].filter(a => !L.BURN.has(a)).length, 0);
  }
  // Nobody left to call them: the owner was burned and no role is held. With no owner() at all, who can call them is not known: they count.
  const dead = owner === 'burned' && !roles;
  let unknown = names.filter(n => !n).length;
  if (!dead && powers.MINTABLE_BY_OWNER) {
    const said = await Promise.all(powers.MINTABLE_BY_OWNER.map(n => onlyReads(token, owner || HOST, n)));
    unknown += said.filter(x => x === null).length;
    powers.MINTABLE_BY_OWNER = powers.MINTABLE_BY_OWNER.filter((n, i) => said[i] === false);
    if (!powers.MINTABLE_BY_OWNER.length) delete powers.MINTABLE_BY_OWNER;
    if (said.includes(null)) bad.push('CONTRACT_UNREAD');
  }
  if (!dead) bad.push(...Object.keys(powers));
  if (!dead && (owner || roles) && unknown) bad.push('CONTRACT_UNREAD');
  const undo = {};
  for (const n of names) if (n && names.includes('un' + n)) undo[sel(n)] = [sel('un' + n), n.slice(n.indexOf('(') + 1, -1)];      // lock(uint256[]) -> unlock(uint256[])
  return { clone, owner, creator: creator && L.ADDRESS.test(creator) && !L.BURN.has(creator) ? creator : null, roles, powers, unknown, bad: [...new Set(bad)], undo };
}

// ---------------------------------------------------------------- 2. the sale
const KEYS = ['want', 'got', 'sent', 'moved', 'sold', 'paid', 'back', 'step'];
function answer(h) {
  if (!h || h.length < 2 + 64 * 10) return null;
  const o = Number(num(h, 0)) / 32, r = {};
  KEYS.forEach((k, i) => { r[k] = num(h, o + i); });
  r.step = Number(r.step);
  const q = o + Number(num(h, o + 8)) / 32, n = Number(num(h, q));
  r.why = '0x' + h.slice(2 + 64 * (q + 1), 2 + 64 * (q + 1) + 2 * Math.min(n, 68));
  return r;
}
const read = async (to, data) => { const r = await L.call('eth_call', [{ to, data }, 'latest'], { tries: 3 }).catch(e => { if (e.soft) throw e; return null; }); return r && r !== '0x' ? r : null; };

// How the pool of the token works: {type, call(quoteIn, most) -> data, spot: quote units per token unit, quote}
async function venue(token, pool, createdAt) {
  if (pool.length === 66) {
    const v = await POOL.vaultOf(pool);
    if (!v) return null;
    let k = null;
    const p = await read(v.posm, '0x86b6be7d' + pool.slice(2, 52).padEnd(64, '0'));                     // poolKeys(bytes25)
    if (p && p.length >= 2 + 64 * 5 && num(p, 1) !== 0n) k = [0, 1, 2, 3, 4].map(i => at(p, i));
    if (!k) {
      const head = await L.head(), b = createdAt && L.NET.steady ? Math.round(head - (Date.now() / 1000 - createdAt) / L.NET.sec) : null;
      const near = b ? await L.logs(Math.max(0, b - 1200), Math.min(head, b + 1200), [L.T.INIT_V4, pool], { address: v.pm }) : [];
      const init = near[0] || (await L.logs(0, head, [L.T.INIT_V4, pool], { address: v.pm }))[0];
      if (!init) return null;
      k = [init.topics[2].slice(2), init.topics[3].slice(2), at(init.data, 0), at(init.data, 1), at(init.data, 2)];
    }
    const c = [0, 1].map(i => '0x' + k[i].slice(24)), s = Number(v.sqrt) / 2 ** 96;
    if (!c.includes(token)) return null;
    return { type: 'v4', quote: c[0] === token ? c[1] : c[0], spot: c[0] === token ? s * s : 1 / (s * s), hooks: '0x' + k[4].slice(24), free: true,
      call: (q, most) => PROBE.v4 + word(v.pm) + k.join('') + word(token) + word(q) + word(most) };
  }
  const [a, b, s0, res] = await Promise.all(['0x0dfe1681', '0xd21220a7', '0x3850c7bd', '0x0902f1ac'].map(d => read(pool, d)));
  if (!a || !b) return null;
  const t0 = L.unpad(a.slice(0, 66)) === token, quote = L.unpad((t0 ? b : a).slice(0, 66));
  if (s0 && s0.length > 66 && num(s0, 0) > 0n) {
    const s = Number(num(s0, 0)) / 2 ** 96, p = s * s;
    return { type: 'v3', quote, spot: t0 ? p : 1 / p, call: (q, most) => PROBE.v3 + word(pool) + word(token) + word(quote) + word(t0 ? 1 : 0) + word(q) + word(most) };
  }
  if (res && res.length >= 2 + 64 * 2) {
    const r0 = Number(num(res, 0)), r1 = Number(num(res, 1));
    if (!r0 || !r1) return null;
    return { type: 'v2', quote, spot: t0 ? r1 / r0 : r0 / r1, call: (q, most) => PROBE.v2 + word(pool) + word(token) + word(quote) + word(t0 ? 1 : 0) + word(q) + word(most) + word(30) };
  }
  return null;
}

async function run(host, data, own) {
  const over = { [host]: { code: PROBE.code, ...(own ? {} : { balance: '0x3635c9adc5dea00000' }) } };
  // the node may answer with an error of its own: that is not an answer of the token
  const r = await L.call('eth_call', [{ from: host, to: host, data, gas: '0x1312d00' }, 'latest', over], { tries: 3 }).catch(e => { if (e.soft) throw e; return null; });
  return answer(r);
}

// Wallets that got the token lately and still hold it (people, not contracts).
async function buyers(token, skip) {
  const head = await L.head(), rows = await L.logs(head - LOOK, head, [L.T.TRANSFER], { address: token });
  const seen = [];
  for (const lg of rows.sort((a, b) => L.int(b.blockNumber) - L.int(a.blockNumber))) {
    if (lg.topics.length !== 3) continue;
    const a = L.unpad(lg.topics[2]);
    if (!skip.has(a) && !L.BURN.has(a) && !seen.includes(a)) seen.push(a);
    if (seen.length >= 60) break;
  }
  const k = await L.codeKinds(seen), who = seen.filter(a => k[a] === 'eoa').slice(0, 30);
  const bal = await L.batch(who.map(a => ['eth_call', [{ to: token, data: '0x70a08231' + word(a) }, 'latest']]), { workers: 1 });
  return who.map((a, i) => [a, L.big(bal[i])]).filter(x => x[1] > 0n);
}

// A holder who could not sell: can he free himself, alone and now? Some tokens let people lock what they hold (for a reward), and a locked one may even be sold to
// somebody else ($PRIM, 1/1/2027). Each lock is undone from his own address with its pair (lock -> unlock) and the sale is tried again, in the same question.
// Only when that sale works was he not blocked by the contract; a lock he cannot undo stays what it is. What to undo is read from two places: the locks he signed
// himself to the token (the same arguments), and the numbers of the pieces he received with it (a token that is also an NFT). Null = he cannot.
const MAX_LOCKS = 40, T_APPROVAL = '0x8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925';
async function canFree(token, a, data, o) {
  const undo = (o || {}).undo || {}, pairs = Object.values(undo);
  if (!pairs.length || !(o.born > 0)) return null;
  const head = await L.head(), his = L.pad(a), by = (x, y) => L.int(x.blockNumber) - L.int(y.blockNumber);
  const [did, came] = await Promise.all([L.logs(o.born, head, [null, his], { address: token }), L.logs(o.born, head, [L.T.TRANSFER, null, his], { address: token })]);
  const last = (rows, n) => [...new Set(rows.sort(by).map(lg => lg.transactionHash))].slice(-n), txs = last(did.filter(lg => lg.topics[0] !== L.T.TRANSFER && lg.topics[0] !== T_APPROVAL), MAX_LOCKS);
  const got = txs.length ? await L.batch(txs.map(h => ['eth_getTransactionByHash', [h]]), { workers: 1 }) : [];
  const calls = got.filter(t => t && lc(t.from) === a && lc(t.to) === token && undo[t.input.slice(0, 10)]).map(t => undo[t.input.slice(0, 10)][0] + t.input.slice(10));
  // the contract of the pieces speaks in the same transaction that gave him the token
  const byPiece = pairs.filter(([, args]) => args === 'uint256[]' || args === 'uint256'), in3 = byPiece.length ? last(came, 3) : [];
  const rcs = in3.length ? await L.batch(in3.map(h => ['eth_getTransactionReceipt', [h]]), { workers: 1 }) : [];
  const piece = rcs.flatMap(r => (r && r.logs) || []).find(lg => lg.topics.length === 4 && lg.topics[0] === L.T.TRANSFER && lc(lg.topics[2]) === his);
  if (piece) for (const lg of (await L.logs(o.born, head, [L.T.TRANSFER, null, his], { address: lc(piece.address) })).sort(by).slice(-MAX_LOCKS)) for (const [s, args] of byPiece) calls.push(s + (args === 'uint256' ? '' : word(32) + word(1)) + lg.topics[3].slice(2));
  const list = [...new Set(calls)].slice(-MAX_LOCKS);
  if (!list.length) return null;
  const bytes = h => word((h.length - 2) / 2) + h.slice(2).padEnd(Math.ceil((h.length - 2) / 64) * 64, '0'), parts = list.map(bytes), at0 = [];
  parts.reduce((n, p) => { at0.push(word(n)); return n + p.length / 2; }, 32 * parts.length);
  const body = word(parts.length) + at0.join('') + parts.join('');
  const r = await run(a, PROBE.undo + word(token) + word(96) + word(96 + body.length / 2) + body + bytes(data), true);
  return r && r.step === 4 && r.back > 0n ? r : null;
}

const ratio = (a, b) => (b > 0n ? Number(a * 1000000n / b) / 1e6 : null);
const round = v => (v == null ? null : Math.max(0, Math.round(v * 1e4) / 1e4));

// {st: 'ok' | 'no' | 'unread', tax: [buy, sell] of the token itself, cost: [buy, sell] with the pool's own fee, tried, sold, why}
// The price can move between two questions: a bad answer is asked once more before it counts.
async function sale(token, pool, priceUsd, createdAt, code) {
  const r = await saleOnce(token, pool, priceUsd, createdAt, code);
  if (r.st === 'ok' && !((r.cost || []).some(c => c >= MAX_COST))) return r;
  const again = await saleOnce(token, pool, priceUsd, createdAt, code), worst = x => Math.max(0, ...(x.cost || []).map(c => c || 0));
  return again.st === 'ok' && (r.st !== 'ok' || worst(again) < worst(r)) ? again : r;
}
async function saleOnce(token, pool, priceUsd, createdAt, code) {
  const v = await venue(token, pool, createdAt);
  if (!v || !(v.spot > 0) || !(priceUsd > 0)) return { st: 'unread', why: 'pool' };
  const dec = async a => (a === L.A.NATIVE ? 18 : Number(L.big(await read(a, '0x313ce567') || '0x12')));
  const [td, qd] = [await dec(token), await dec(v.quote)];
  const tokens = TEST_USD / priceUsd * 10 ** td, quoteIn = tokens * v.spot;                                // both worth the test size
  if (!Number.isFinite(tokens) || tokens < 1000 || quoteIn < 100) return { st: 'unread', why: 'size' };
  const T = BigInt(Math.floor(tokens)), Q = BigInt(Math.floor(quoteIn));
  // Dollars are not something the probe can make: it stands where a vault is, which holds some (that vault is not part of this pool).
  const host = v.free || v.quote === L.A.WETH ? HOST : L.A.POOL_MANAGER;
  const own = await run(host, v.call(Q, T * 2n), false), skip = new Set([pool, token, ...L.vaults().flat()]);
  const real = [];
  let locked = 0;
  for (const [a, b] of await buyers(token, skip)) {
    if (b * 5n < T) continue;                                                                              // under a dollar says little
    const data = v.call(0, b < T ? b : T), r = await run(a, data, true);
    if (r && r.step !== 4 && await canFree(token, a, data, code)) { if (++locked >= HOLDERS) break; continue; }      // a lock he undoes alone says nothing against the contract: the next one is asked
    if (r) real.push([a, r]);
    if (real.length >= HOLDERS) break;
  }
  const sold = real.filter(x => x[1].step === 4 && x[1].back > 0n), best = own && own.step === 4 ? own : sold.length ? sold[0][1] : null;
  const out = { venue: v.type, hooks: v.hooks && L.big(v.hooks) !== 0n ? 1 : 0, own: own ? own.step : null, tried: real.length, sold: sold.length, ...(locked ? { locked } : {}) };
  if (best) {
    const worth = Number(best.sold) * v.spot;
    out.tax = [own && own.step >= 1 ? round(1 - ratio(own.got, own.want)) : null, round(1 - ratio(best.paid, best.sold))];
    out.cost = [own && own.step >= 1 ? round(1 - Number(own.got) * v.spot / Number(Q)) : null, round(1 - Number(best.back) / worth)];
  }
  // Real buyers have the last word: some tokens refuse to be bought and sold in the same instant, which is all the probe can do.
  const blocked = real.length - sold.length, fine = own && own.step === 4 && own.back > 0n;
  if (blocked && sold.length + (fine ? 1 : 0)) out.st = 'some';
  else if (fine || sold.length >= 3) out.st = 'ok';
  else if (blocked >= 2 || (blocked && own && own.step >= 1)) out.st = 'no';
  else out.st = 'unread';
  const bad = real.find(x => x[1].step !== 4);
  if (out.st !== 'ok') out.why = (bad ? bad[1].why : own ? own.why : 'node').slice(0, 74);
  return out;
}

// What GoPlus would have said, in the shape of _scan_token.contract: {gp, reasons}, null = the code could not be read.
async function check(token, pool, priceUsd, createdAt, born) {
  const code = await readCode(token, born);
  const s = pool ? await sale(token, pool, priceUsd, createdAt, code && { undo: code.undo, born }) : { st: 'unread', why: 'no pool' };
  const reasons = code ? code.bad.slice() : ['CONTRACT_UNREAD'];
  if (s.st === 'no') reasons.push('HONEYPOT');
  else if (s.st === 'some') reasons.push('WALLETS_BLOCKED');
  else if (s.st === 'unread') reasons.push('SELL_TEST_UNREAD');
  const tax = s.tax || [], cost = s.cost || [];
  if (tax[0] >= MAX_COST) reasons.push('BUY_TAX_HIGH');
  if (tax[1] >= MAX_COST) reasons.push('SELL_TAX_HIGH');
  // The token takes nothing and still the sale of a few dollars gives much less than it is worth: the pool (or its hook) keeps it, or has no money.
  if (Math.max(cost[0] || 0, cost[1] || 0) >= MAX_COST && !(Math.max(tax[0] || 0, tax[1] || 0) >= MAX_COST)) reasons.push('SELL_GIVES_LITTLE');
  return { reasons: [...new Set(reasons)], gp: { holders: null, tax: s.tax || [null, null], creator: code && code.creator, owner: code && code.owner && code.owner !== 'burned' ? code.owner : null, lp: [],
    evm: { owner: code ? code.owner || 'none' : null, roles: code ? code.roles : null, powers: code ? Object.keys(code.powers) : [], unknown: code ? code.unknown : null, clone: code && code.clone ? 1 : 0, sale: s } } };
}

module.exports = { check, readCode, sale, scanCode, cloneOf, powerOf, onlyReads, canFree, answer, sel, venue };
