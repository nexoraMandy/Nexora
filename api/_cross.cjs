// The web between the refused tokens (28/12/2026, the owner: "a carteira fraudulenta do token A também está no token B e faz aquele cruzamento legal"): the wallets that bought two or
// more of them in their first minute, from the books of the three robots (scripts/radar/cross.py). What a robot has not read yet comes from the build (_cross_seed.json). Only for tokens that
// are refused on the page now: a wallet of one of them inside a token that is still good stays in the owner's private memory (his rule of 28/12/2026).
const SEED = require('./_cross_seed.json');
const ADDR = /^0x[0-9a-f]{40}$/, EACH = 12, ALL = 110;
const shown = x => x && ADDR.test(x.token) && x.rk !== 'obs' && Array.isArray(x.why) && x.why.some(c => c !== 'VALUATION_ABOVE_MAX');   // one that only grew too big is no example of a bad one

// lists = the three clean lists of the page; books = the three books. {w: [address], t: {token: [[index of the wallet, seconds after the launch]]}}
function web(lists, books, seed = SEED) {
  const on = new Set(lists.flatMap(l => (l && Array.isArray(l.rejected) ? l.rejected : []).filter(shown).map(x => x.token))), by = new Map();
  for (const t of on) {
    const b = books.map(b => b && b.tokens && b.tokens[t]).find(b => b && Array.isArray(b.w)) || (seed.tokens || {})[t];
    for (const r of (b && Array.isArray(b.w) ? b.w : []).slice(0, 80)) {
      if (!Array.isArray(r) || !ADDR.test(r[0]) || !(r[1] >= 0 && r[1] <= 60)) continue;
      by.has(r[0]) || by.set(r[0], new Map()); by.get(r[0]).set(t, Math.round(r[1] * 10) / 10);
    }
  }
  // the ones in most tokens first, then the fastest; none is left with only one token
  const L = [...by].filter(([, m]) => m.size > 1).map(([a, m]) => [a, m, [...m.values()].reduce((x, y) => x + y, 0) / m.size]).sort((x, y) => y[1].size - x[1].size || x[2] - y[2] || (x[0] < y[0] ? -1 : 1)), w = [], t = {};
  for (const [a, m] of L) {
    const T = [...m].filter(([k]) => (t[k] || []).length < EACH); if (T.length < 2 || w.length >= ALL) continue;
    for (const [k, s] of T) (t[k] ||= []).push([w.length, s]);
    w.push(a);
  }
  return {version: 1, w, t};
}
module.exports = {web, shown};
