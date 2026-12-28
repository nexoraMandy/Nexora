'use strict';
// THE TOKENS SENT TO THE SCAN AND REFUSED (28/12/2026, the owner: "Aparecesse, porque eu queria que as pessoas soubessem porque foi rejeitado"): they go to the map of the
// rejected ones, with the reason and the wallets that were read, although they were never on the list. Only the ones that a person sent (the server's own rounds do not
// count) and only for something that was read: a source that did not answer is no reason, and neither is a token that is just too large for this list.
// One hash in Redis (`ref`), written when the analysis ends; it goes out with GET /api/scan?passed=1. An address is not a person: only what each wallet did is kept.
const TOKEN = require('./_scan_token.cjs');
const KEEP_S = 30 * 3600, KEEP_N = 12, WALLETS = 24, ADDRESS = /^0x[0-9a-f]{40}$/, BIG = 'VALUATION_ABOVE_MAX';
const RANK = { p: 0, d: 1, g: 3, s: 4, f: 5 }, lc = a => String(a || '').toLowerCase();

// [address, role, % of the supply, sold], the same as scripts/radar/behind.py: p = gave the others their first money, d = launched it, g = of the group that holds it,
// s = fed by the dev, f = paid the dev
function wallets(s) {
  const d = s.dev || {}, dp = s.deep || {}, M = new Map(), rank = x => (x[3] ? Math.min(2, RANK[x[1]]) : RANK[x[1]]);
  const put = (a0, role, pct, sold) => {
    const a = lc(a0); if (!ADDRESS.test(a) || BigInt(a) < 0x10000n) return;
    const x = M.get(a) || [a, role, null, 0]; M.set(a, x);
    if (RANK[role] < RANK[x[1]]) x[1] = role;
    if (Number.isFinite(pct)) x[2] = Math.round(pct * 100) / 100;
    if (sold) x[3] = 1;
  };
  const dev = lc(d.dev || (d.mint || {}).signer);
  put(dev, 'd');
  for (const [a, m] of Object.entries(dp.members || {})) if (lc(a) !== dev) put(a, (m || {}).via === 'funder' ? 'f' : 's');
  for (const x of [...(d.sold || []), ...(dp.sold || []).filter(x => x.via !== 'lp' && x.via !== 'rug')]) if (x && x.wallet) put(x.wallet, M.has(lc(x.wallet)) ? M.get(lc(x.wallet))[1] : 's', null, 1);
  // sold, but by whom was not kept (a sale the radar read before): it was the dev's
  if ((d.sold || []).some(x => x && !x.wallet) && M.has(dev)) M.get(dev)[3] = 1;
  if (s.hands && s.hands.lv === 'refuse') for (const [a, role, pct] of s.hands.wl || []) put(a, role === 'd' ? (lc(a) === dev ? 'd' : 's') : role, pct);
  return [...M.values()].sort((x, y) => rank(x) - rank(y) || (y[2] || 0) - (x[2] || 0) || (x[0] < y[0] ? -1 : 1));
}

// the line of one token, or null: it passed, it could not be read, or nothing is against it
function row(job, s0) {
  const s = s0 || {};
  const r = job.result || {};
  if (job.kind !== 'token' || !ADDRESS.test(job.address || '') || r.passed || r.unchecked) return null;
  const why = (r.reasons || []).filter(c => !TOKEN.UNREAD.has(c));
  if (!why.some(c => c !== BIG)) return null;
  const m = r.market || {}, W = wallets(s), hands = s.hands && s.hands.lv === 'refuse' ? s.hands.it.map(({ k, n, now, peak, of, how, dev }) => ({ k, n, now, peak, of, how, dev })) : null;
  why.sort((a, b) => TOKEN.VETO.has(b) - TOKEN.VETO.has(a));
  return { sym: r.symbol || null, ch: job.chain || 'robinhood', at: Math.floor((job.doneAt || Date.now()) / 1000), id: job.id, why: why.slice(0, 8), rj: r.verdict === 'REJECTED' ? 1 : 0,
    fdv: m.fdv ?? null, liq: m.liquidity ?? null, born: m.createdAt ?? null, vl: m.volumeLevel ?? null, url: m.url || null, ...(hands ? { hd: { lv: 'refuse', it: hands } } : {}), wl: W.slice(0, WALLETS), wn: W.length };
}
// what the end of an analysis writes (one command), or nothing
function put(job, s, key, auto) {
  if (job.kind !== 'token' || auto) return [];
  let x = null; try { x = row(job, s); } catch (e) { console.error('refused', job.address, String(e.message).slice(0, 100)); return []; }
  return [x ? ['HSET', key, job.address, JSON.stringify(x)] : ['HDEL', key, job.address]];
}
// the ones of the last hours, newest first, and the ones to forget
async function list(store, key, now = Date.now() / 1000) {
  const flat = (await store.cmd('HGETALL', key)) || [], out = [];
  for (let i = 0; i + 1 < flat.length; i += 2) { let v; try { v = JSON.parse(flat[i + 1]); } catch { v = null; } out.push({ token: flat[i], ...(v || { at: 0 }) }); }
  out.sort((a, b) => b.at - a.at);
  const keep = out.filter((x, i) => i < KEEP_N && ADDRESS.test(x.token) && now - x.at < KEEP_S);
  return { keep, old: out.filter(x => !keep.includes(x)).map(x => x.token) };
}
module.exports = { row, put, list, wallets, KEEP_N, KEEP_S };
