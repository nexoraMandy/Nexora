'use strict';
// The logs of a token older than what the public nodes of its chain keep (Base, ~28 days), 30/12/2026 ($FYP, a launch of Bankr from May). One public node still has them, 10 000 blocks
// per question, so seven months are ~3 000 questions. They are asked once, in pieces that are kept (ctx.store): a tick that ends in the middle goes on from there, and so
// does the next analysis of the same token. What is asked is wider than what one caller wants, so the next caller finds its answer already read:
//   the token itself : every transfer of it, whoever asks;
//   WETH, dollars, the coin of the pool : everything the wallets named sent, in all of them at once; and everything they received;
//   the pool positions made for them, apart from the money: they are rare, and a wallet that is paid every day would make every day be read.
// Used only inside L.past() (api/_scan_lib.cjs). A piece that does not come is never taken for empty: the reading stops there and goes on at the next tick.
const L = require('./_scan_lib.cjs');
const { createHash } = require('node:crypto');

const PER = 25, WORKERS = 2, KEEP_S = 8 * 86400;           // questions per request, requests at a time, how long a piece is kept
const PUBLIC_DAYS = 2;                                     // newer than this is asked of the usual nodes: the rest is cheaper here (25 windows in one question, and the quiet stretches skipped)
const lc = a => String(a || '').toLowerCase();
const step = () => PER * L.NET.old.span;

// The first block that is asked of the usual nodes: on the edge of a piece, so the pieces never change.
async function edge() {
  const o = L.NET.old;
  if (o.pub) return o.pub;
  const head = await L.head(), b = head - Math.round(PUBLIC_DAYS * 86400 / L.NETS[L.CHAIN].sec);
  return (o.pub = Math.max(0, b - (b % step())));
}

const slim = g => [L.int(g.blockNumber), L.int(g.logIndex), g.transactionHash, lc(g.address), g.topics, g.data];
const full = r => ({ blockNumber: L.hex(r[0]), logIndex: L.hex(r[1]), transactionHash: r[2], address: r[3], topics: r[4], data: r[5] });

// One piece: PER windows in one request. What the node refused is asked again alone.
async function piece(lo, hi, fam, deadline, half = {}) {
  const url = L.NET.old.logs, span = L.NET.old.span, wins = [], out = half.out || (half.out = []);
  for (let a = lo; a <= hi; a += span) wins.push([a, Math.min(hi, a + span - 1)]);
  let todo = half.todo || wins.map((_, i) => i);              // a piece cut by the end of the tick goes on from where it was
  for (let n = 0; todo.length; n++) {
    if (deadline && deadline.over(3500)) throw Object.assign(new L.Incomplete('old logs: out of time'), { soft: true });
    if (n > 60) throw new L.Incomplete('old logs: the node does not answer');
    const r = await fetch(url[n % url.length], { method: 'POST', headers: { 'content-type': 'application/json', 'user-agent': L.UA }, cache: 'no-store',
      signal: AbortSignal.timeout(Math.max(1500, Math.min(25000, deadline ? deadline.left() - 1000 : 25000))),
      body: JSON.stringify(todo.map(i => ({ jsonrpc: '2.0', id: i, method: 'eth_getLogs', params: [{ ...fam, fromBlock: L.hex(wins[i][0]), toBlock: L.hex(wins[i][1]) }] }))) }).then(x => (x.ok ? x.json() : null)).then(L.many).catch(() => null);
    if (Array.isArray(r)) for (const x of r) if (x && Array.isArray(x.result) && todo.includes(x.id)) { out.push(...x.result.map(slim)); todo = half.todo = todo.filter(i => i !== x.id); }
    if (todo.length) await L.sleep(900 + 900 * Math.random());      // it takes some 200 questions at once and then a dozen a second: waiting longer and longer only loses turns
  }
  return out;
}

// WHERE A WALLET DID NOTHING there is nothing to ask. At the two ends of a piece: its nonce, what it holds of every coin asked and its turn at the ERC-4337 entry points. If not
// one of them moved, for any of the wallets, the piece is empty: four questions in place of twenty-five slow ones. ($FYP: 162 pieces, a handful with something inside.)
// What this cannot see: a transfer signed for somebody else to send, with the same amount back inside the same piece.
const CALLS = '0xca11bde05977b3631167028862be2a173976ca11';
const ENTRY = ['0x5ff137d4b0fdcd49dca30c7cf57e578a026d2789', '0x0000000071727de22e5e9d8baf0edac6f37da032', '0x4337084d9e255ff0702461cf8895ce9e3b5ff108'];
const word = n => BigInt(n).toString(16).padStart(64, '0');
function look(who, coins) {                                // tryAggregate(false, …): the answer is only compared, never opened
  const q = who.flatMap(a => { const w = L.pad(a).slice(2); return [...coins.map(c => [c, '70a08231' + w]), ...ENTRY.map(e => [e, '35567e1a' + w + word(0)])]; });
  const parts = q.map(([to, data]) => word(to) + word(64) + word(data.length / 2) + data.padEnd(Math.ceil(data.length / 64) * 64, '0'));
  let at = q.length * 32;
  const heads = parts.map(x => { const h = word(at); at += x.length / 2; return h; });
  return '0xbce38bd7' + word(0) + word(64) + word(q.length) + heads.join('') + parts.join('');
}
async function still(who, coins, starts, size, deadline) {
  const url = L.NET.old.state || L.NET.old.logs, ends = [...new Set(starts.flatMap(a => [a - 1, a + size - 1]))].filter(b => b > 0), data = look(who, coins), seen = new Map(), PACK = Math.max(1, Math.floor(60 / (who.length + 1)));
  const packs = [];
  for (let i = 0; i < ends.length; i += PACK) packs.push(ends.slice(i, i + PACK));
  let next = 0;
  await Promise.all(Array.from({ length: Math.min(WORKERS, packs.length) }, async () => {
    while (next < packs.length) {
      const part = packs[next++], q = part.flatMap(b => [['eth_call', [{ to: CALLS, data }, L.hex(b)]], ...who.map(a => ['eth_getTransactionCount', [a, L.hex(b)]])]), got = {};
      for (let n = 0; n < 6 && Object.keys(got).length < q.length && !(deadline && deadline.over(6000)); n++) {
        if (n) await L.sleep(500 * n);
        const r = await fetch(url[n % url.length], { method: 'POST', headers: { 'content-type': 'application/json', 'user-agent': L.UA }, cache: 'no-store', signal: AbortSignal.timeout(12000),
          body: JSON.stringify(q.map((x, i) => ({ jsonrpc: '2.0', id: i, method: x[0], params: x[1] })).filter(x => !(x.id in got))) }).then(x => (x.ok ? x.json() : null)).then(L.many).catch(() => null);
        if (Array.isArray(r)) for (const x of r) if (x && typeof x.result === 'string' && x.result.length > 2) got[x.id] = x.result;
      }
      part.forEach((b, i) => { const at = i * (who.length + 1), all = Array.from({ length: who.length + 1 }, (_, j) => got[at + j]); if (all.every(Boolean)) seen.set(b, all.join()); });
    }
  }));
  return starts.filter(a => seen.has(a - 1) && seen.get(a - 1) === seen.get(a + size - 1));        // an end that was not read proves nothing: the piece is asked as before
}

const SEEN = new WeakMap(), HALF = new WeakMap();
const MEM = new Map();                                     // of this process, one token at a time: { token, fams: Map(key -> Map(start -> rows)) }
async function family(fam, from, to, deadline, note, who) {
  const o = L.NET.old, id = createHash('sha1').update(JSON.stringify([L.CHAIN, fam])).digest('hex').slice(0, 24), size = step();
  if (!MEM.has(o.token)) { MEM.clear(); MEM.set(o.token, new Map()); }
  const mine = MEM.get(o.token), got = mine.get(id) || (mine.set(id, new Map()), mine.get(id));
  const starts = [];
  for (let a = from - (from % size); a <= to; a += size) starts.push(a);
  const key = a => o.k('old:' + id + ':' + a, true);
  const miss = starts.filter(a => !got.has(a));
  if (miss.length && o.store) for (let i = 0; i < miss.length; i += 100) {
    const part = miss.slice(i, i + 100), kept = await o.store.cmd('MGET', ...part.map(key)).catch(() => null);
    if (Array.isArray(kept)) kept.forEach((v, j) => { if (v) got.set(part[j], L.unpack(v)); });
  }
  const old = starts.filter(a => !got.has(a));
  if (who && who.length <= 20 && old.length > 1) {
    // looked at once: a piece where somebody moved is not looked at again at every tick
    const seen = SEEN.get(got) || (SEEN.set(got, new Set()), SEEN.get(got)), note1 = v => { v[0].forEach(a => got.has(a) || got.set(a, [])); v[1].forEach(a => seen.add(a)); };
    if (!seen.size && o.store) { const v = await o.store.cmd('GET', key('q')).catch(() => null); if (v) note1(L.unpack(v)); }      // another server looked
    const fresh = old.filter(a => !seen.has(a) && !got.has(a));
    if (fresh.length) {
      note1([await still(who, fam.address, fresh, size, deadline), deadline && deadline.over(6000) ? [] : fresh]);
      if (o.store && seen.size) await o.store.cmd('SET', key('q'), L.pack([[...got.keys()].filter(a => !got.get(a).length), [...seen]]), 'EX', KEEP_S).catch(() => null);
    }
  }
  const todo = starts.filter(a => !got.has(a));
  let next = 0, failure = null;
  if (note) note(starts.length - todo.length, starts.length);
  await Promise.all(Array.from({ length: Math.min(WORKERS, todo.length) }, async () => {
    while (next < todo.length && !failure) {
      const a = todo[next++];
      try {
        const half = HALF.get(got) || (HALF.set(got, {}), HALF.get(got));
        const rows = await piece(a, a + size - 1, fam, deadline, half[a] || (half[a] = {}));
        delete half[a];
        got.set(a, rows);
        if (o.store) await o.store.cmd('SET', key(a), L.pack(rows), 'EX', KEEP_S).catch(() => null);
        if (note) note(starts.filter(x => got.has(x)).length, starts.length);
      } catch (e) { failure = e; }
    }
  }));
  if (failure) throw failure;
  return starts.flatMap(a => got.get(a));
}

const one = t => (Array.isArray(t) ? t.map(lc) : t == null ? null : [lc(t)]);
const fits = (topics, want) => want.every((w, i) => !w || (topics[i] && w.includes(lc(topics[i]))));

async function logs(from, to, topics, { address, deadline, slim: cut, most } = {}) {
  const o = L.NET.old, at = [].concat(address || []).map(lc), want = topics.map(one);
  if (!at.length) throw new L.Incomplete('old logs: every contract at once is not kept anywhere');
  const money = [...L.money(), ...(o.coin ? [o.coin] : [])], deeds = L.vaults().map(v => v[1]);
  const transfer = want[0] && want[0].length === 1 && want[0][0] === L.T.TRANSFER, fromNobody = want[1] && want[1].length === 1 && want[1][0] === L.pad(L.A.NATIVE);
  const out1 = want[1] && !want[2] && at.every(a => money.includes(a)), coins = at.every(a => money.includes(a)) ? money : at.every(a => deeds.includes(a)) ? deeds : null, in2 = want[2] && (!want[1] || fromNobody) && coins;
  let rows;
  if (transfer && at.length === 1 && at[0] === o.token) rows = await family({ address: o.token, topics: [L.T.TRANSFER] }, from, to, deadline, o.note);
  else if (transfer && (out1 || in2)) {
    // who was already asked in this direction is not asked again: only the wallets that are new go in a question of their own
    const side = out1 ? 1 : coins === money ? 2 : 3, w = side === 1 ? 1 : 2, asked = (o.asked || (o.asked = {})), done = asked[side] || (asked[side] = []);
    const fresh = [...new Set(want[w])].filter(x => !done.some(g => g.includes(x))).sort();
    if (fresh.length) done.push(fresh);
    rows = [];
    for (const g of done.filter(g => g.some(x => want[w].includes(x)))) {
      rows.push(...await family(side === 1 ? { address: money, topics: [L.T.TRANSFER, g] } : { address: coins, topics: [L.T.TRANSFER, null, g] }, from, to, deadline, o.note, g.map(L.unpad)));
    }
  } else rows = await family({ address: at.length > 1 ? at : at[0], topics }, from, to, deadline, o.note);
  if (most && rows.length > most * 1.5) throw Object.assign(new L.Incomplete('logs: more than ' + most), { many: true });
  const out = [];
  for (const r of rows) {
    if (r[0] < from || r[0] > to || !at.includes(r[3]) || !fits(r[4], want)) continue;
    const g = full(r);
    if (L.empty(g)) continue;
    const y = cut ? cut(g) : g;
    if (y) out.push(y);
  }
  return out;
}

module.exports = { logs, edge, family, still, look, MEM, PER };
