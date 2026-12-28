// GET /api/moves?a=0x…&k=token|wallet[&b=<block>][&c=base|ink]: the last movements of an address, for the live screen of the scan (api/_moves.cjs).
const {moves} = require('./_moves.cjs');
const L = require('./_scan_lib.cjs');
const BUSY = new Map(), WAIT = [];
let on = 0;
// two at a time: the node counts what each machine asks. The others wait their turn, for up to 7 seconds
async function turn(fn) {
  if (on >= 2) await new Promise((ok, no) => { const o = {ok}; o.t = setTimeout(() => { WAIT.splice(WAIT.indexOf(o), 1); no(Error('busy')); }, 7000); WAIT.push(o); });
  else on++;
  try { return await fn(); } finally { const o = WAIT.shift(); if (o) { clearTimeout(o.t); o.ok(); } else on--; }
}
module.exports = async (req, res) => {
  const q = req.query || {}, a = String(q.a || '').toLowerCase(), k = q.k === 'token' ? 'token' : 'wallet', b = /^\d{1,12}$/.test(q.b || '') ? Number(q.b) : 0, c = q.c === 'base' || q.c === 'ink' ? q.c : 'robinhood';
  const send = (code, body, cache) => { res.setHeader('Cache-Control', cache); return res.status(code).json(body); };
  if (req.method !== 'GET' || !/^0x[0-9a-f]{40}$/.test(a) || (c === 'base' && k === 'wallet')) return send(400, {error: 'bad_request'}, 'public, s-maxage=300');
  const id = c + a + k + b;
  if (!BUSY.has(id) && BUSY.size >= 14) return send(503, {error: 'busy'}, 'no-store');
  if (!BUSY.has(id)) BUSY.set(id, turn(() => L.on(c, () => moves(a, k, b))).finally(() => BUSY.delete(id)));
  try { return send(200, await BUSY.get(id), b ? 'public, s-maxage=900, stale-while-revalidate=3600' : 'public, s-maxage=20, stale-while-revalidate=40'); }
  catch (e) { return send(503, {error: 'unread'}, 'no-store'); }
};
