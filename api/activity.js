// Live feed of the watched Robinhood wallets (written every minute by .github/workflows/radar-wallets.yml
// on the state branch). Observation only: events are swaps the wallets signed, never approvals or signals.
// Also the live top 10 of the radar (scripts/radar/top10.py, .github/workflows/radar-top10.yml): `top` in the same
// answer, the live Base list (scripts/radar/base_live.py, .github/workflows/radar-base.yml): `base`, and ?dv=0x… gives the dev wallet map of a token of that list (radar/dv/<token>.json, radar/dvb/ for Base, radar/dvi/ for Ink); `ink` = the live list of Ink (ink_live.py, radar-ink.yml). ?st=0x… gives the story of a token (stories.py, radar-stories.yml).
const {createStateReader, BASE} = require('./_state.cjs');
const URL = BASE + 'activity.json';
const {ADDR, TX, POOL, canon, isSol} = require('./_addr.cjs');
let cached = null, expires = 0, pending = null;
const num = v => typeof v === 'number' && Number.isFinite(v) ? v : null;
const readState = createStateReader(30000);
// when the site found a token and its price then, for the ones shown before the robot kept it: {token: [at, price, highest since, when]}
const FOUND = require('./_found.json');
const CODE = /^[A-Z0-9_]{2,40}$/, CATS = new Set(['NEW', 'CURVE', 'GRADUATED', 'VOLUME', 'SUPPORT']);
const LP = /^[a-z0-9_-]{2,20}$/;

// Refused by scripts/radar/hands.py on 28/12/2026 (the owner: "agora reprova"): out of the list from the moment of the publication, until a robot has read whose hands that very token is in (`hr`): its first list comes out before the reading.
const HELD = require('./_held.json');
const HAND = new Set(['GROUP', 'DEV_GROUP', 'SNIPER', 'PAYER', 'RISE']), HOW = new Set(['token', 'payer', 'together']);
// The live top 10 (radar/top10.json): only well-formed fields go to the page.
function cleanTop(d) {
  if (!d || d.version !== 1 || !Array.isArray(d.list) || !num(d.at)) return null;
  const sym = s => typeof s === 'string' ? s.replace(/[^\w .$#-]/g, '').slice(0, 21) : '$TOKEN';
  const codes = a => (Array.isArray(a) ? a : []).filter(c => typeof c === 'string' && CODE.test(c)).slice(0, 4);
  const https = (u, host) => typeof u === 'string' && u.length <= 200 && u.startsWith('https://' + (host || '')) && !/["'<>\s]/.test(u) ? u : null;
  // The wallets of the site that traded a token the scan queue accepted (FASE 2): buys, sales and what each one holds
  const linksOf = a => (Array.isArray(a) ? a : []).filter(l => l && ADDR.test(l.a) && num(l.u) !== null && num(l.at)).slice(0, 12)
    .map(l => ({a: l.a, u: l.u, s: num(l.s) || 0, h: num(l.h) || 0, n: num(l.n) || 0, at: l.at, ...(typeof l.tx === 'string' && TX.test(l.tx) ? {tx: l.tx} : {})}));
  const one_ = x => {
    const g = x.g || {}, f = !x.ip && FOUND[x.token];
    if (f && (x.in == null || x.in === f[0])) x = {...x, in: f[0], ip: f[1], mp: f[2] || f[1], ma: f[3] || f[0]};
    const out = {token: x.token, sym: sym(x.sym), o: num(x.o), pool: typeof x.pool === 'string' && POOL.test(x.pool) ? x.pool : null,
      dexId: typeof x.dexId === 'string' ? x.dexId.replace(/[^\w.-]/g, '').slice(0, 30) : null, url: https(x.url, 'dexscreener.com/'),
      px: num(x.px), fdv: num(x.fdv), mcap: num(x.mcap), liq: num(x.liq), vol1: num(x.vol1), vol24: num(x.vol24), chg1: num(x.chg1),
      chg24: num(x.chg24), buys1: num(x.buys1), sells1: num(x.sells1), born: num(x.born),
      cats: (Array.isArray(x.cats) ? x.cats : []).filter(c => CATS.has(c)), band: typeof x.band === 'string' && CODE.test(x.band) ? x.band : null,
      mk: x.mk === 1 ? 1 : 0, vl: [0, 1, 2].includes(x.vl) ? x.vl : null, th: x.th === 1 ? 1 : 0, sc: num(x.sc), rf: num(x.rf), in: num(x.in), ...(num(x.mc) ? {mc: x.mc} : {}), ...(num(x.fp) && x.fp > 0 ? {fp: x.fp, dd: Array.isArray(x.dd) ? x.dd.slice(0, 2).map(num) : null} : {}), ...(x.ip > 0 && x.mp > 0 && num(x.ip) && num(x.mp) ? {ip: x.ip, mp: x.mp, ma: num(x.ma)} : {}),
      g: {dev: g.dev === 'CLEAN' ? 'CLEAN' : null, sl: num(g.sl), tr: num(g.tr), lt: num(g.lt), hc: num(g.hc), bn: num(g.bn), ck: num(g.ck), ...(Array.isArray(g.ts) && g.ts[1] > 0 ? {ts: [num(g.ts[0]), num(g.ts[1])]} : {}),
        dl: num(g.dl), dh: num(g.dh)}};
    if (typeof x.lp === 'string' && LP.test(x.lp)) out.lp = x.lp;
    const web = https(x.web);
    if (web && !/^https:\/\/([^/]*\.)?(x\.com|twitter\.com|t\.me|telegram\.me|dexscreener\.com)(\/|$)/i.test(web)) out.web = web;
    if (typeof x.xu === 'string' && /^https:\/\/x\.com\/[A-Za-z0-9_]{1,15}$/.test(x.xu)) out.xu = x.xu;
    if (typeof x.dv === 'string' && ADDR.test(x.dv)) { out.dv = x.dv; out.dvAt = num(x.dvAt); }
    if (x.pj && num(x.pj.at)) out.pj = {at: x.pj.at, x: x.pj.x === 1 ? 1 : 0, w: x.pj.w === 1 ? 1 : 0, ...(typeof x.pj.d === 'string' && x.pj.d.length <= 160 && !/[<>"]/.test(x.pj.d) ? {d: x.pj.d} : {})};      // the project's X and website, read once a day
    const lk = linksOf(x.lk);
    if (lk.length) out.lk = lk;
    // whose hands it is in (scripts/radar/hands.py): only the strong suspicions come this far
    // is it the original (scripts/radar/names.py), and why it fell
    const nm = x.nm || {}, fw = x.fw || {};
    if (['own', 'copy', 'open', 'first', 'name', 'only'].includes(nm.v) && num(nm.n)) out.nm = {v: nm.v, n: nm.n, b: num(nm.b) || 0, ...(num(nm.m) ? {m: nm.m} : {}), ...(['site', 'telegram', 'dev', 'launcher', 'gecko'].includes(nm.how) ? {how: nm.how} : {}), ...(typeof nm.of === 'string' && ADDR.test(nm.of) ? {of: nm.of} : {})};
    if (num(fw.d) && num(fw.at)) out.fw = {at: fw.at, d: fw.d, ...Object.fromEntries(['to', 's', 'b', 'us', 'ub', 'top', 'my'].filter(k => num(fw[k]) !== null).map(k => [k, fw[k]])), ...(fw.dev === 0 || fw.dev === 1 ? {dev: fw.dev} : {}), ...(fw.slow ? {slow: 1} : {})};
    const hd = x.hd || {}, it = (Array.isArray(hd.it) ? hd.it : []).filter(h => h && HAND.has(h.k) && num(h.n) && num(h.now) !== null && (h.k !== 'PAYER' || num(h.of)) && (h.k !== 'RISE' || num(h.rise) && num(h.up))).slice(0, 4)
      .map(h => ({k: h.k, n: h.n, now: h.now, ...(num(h.peak) ? {peak: h.peak} : {}), ...(num(h.was) > h.now ? {was: h.was} : {}), ...(h.k === 'PAYER' ? {of: h.of} : {}), ...(h.k === 'RISE' ? {rise: h.rise, up: h.up} : {}), ...(h.dev ? {dev: 1} : {}), ...(Array.isArray(h.how) ? {how: h.how.filter(w => HOW.has(w))} : {})}));
    if (it.length && (hd.lv === 'alert' || hd.lv === 'refuse')) out.hd = {lv: hd.lv, ck: num(hd.ck), it};
    // the wallets behind a refused token (scripts/radar/behind.py): [address, role, % it holds, sold, other refused tokens it is behind]
    const wl = (Array.isArray(x.wl) ? x.wl : []).filter(w => Array.isArray(w) && ADDR.test(w[0]) && 'pdgsf'.includes(w[1]) && w[1].length === 1).slice(0, 24)
      .map(w => [w[0], w[1], num(w[2]), w[3] ? 1 : 0, ...(Array.isArray(w[4]) && w[4].length ? [w[4].slice(0, 3).map(sym)] : [])]);
    if (wl.length) { out.wl = wl; if (num(x.wn) > wl.length) out.wn = x.wn; }
    return out;
  };
  const held = x => x && !x.hr && HELD[x.token];
  const list = d.list.filter(x => x && ADDR.test(x.token) && !held(x)).slice(0, 60).map(one_);
  // TOKENS REJEITADOS: tokens that were on the list and fail now (rk: perm = out for good, mkt = weak market, may return, obs = under
  // observation: a day without a buy since ob, fn checks done, next one at nx; or, with no `ob`, few people trading it or a lot of it in one hand)
  const rejected = [...d.list.filter(held).map(x => ({...x, rk: 'mkt', why: held(x).why, rj: held(x).at, hd: held(x).hd})), ...(Array.isArray(d.rejected) ? d.rejected : [])].filter(x => x && ADDR.test(x.token) && num(x.rj)).slice(0, 30)
    .map(x => Object.assign(one_(x), {rk: x.rk === 'perm' || x.rk === 'obs' ? x.rk : 'mkt', why: codes(x.why), rj: x.rj},
      x.rk === 'obs' ? {ob: num(x.ob), fn: num(x.fn), nx: num(x.nx)} : {}));
  const ev = (Array.isArray(d.events) ? d.events : []).filter(e => e && ADDR.test(e.token) && num(e.at) && ['in', 'out', 'rej', 'acc', 'below'].includes(e.k))
    .slice(0, 30).map(e => ({at: e.at, k: e.k, token: e.token, sym: sym(e.sym), why: codes(e.why), sc: num(e.sc), ...(num(e.p) ? {p: e.p} : {})}));
  // FASE 2: the tokens the scan queue accepted and where each one is in the server's own process
  const phase2 = (Array.isArray(d.phase2) ? d.phase2 : []).filter(x => x && ADDR.test(x.token) && num(x.at) && ['wait', 'scan', 'in', 'below', 'obs', 'weak', 'out'].includes(x.st))
    .slice(0, 30).map(x => ({token: x.token, sym: sym(x.sym), at: x.at, st: x.st, why: codes(x.why), sc: num(x.sc), fdv: num(x.fdv), liq: num(x.liq), lk: linksOf(x.lk),
      ...(typeof x.id === 'string' && /^[0-9a-z]{1,24}$/.test(x.id) ? {id: x.id} : {}), ...(num(x.p) ? {p: x.p, n: num(x.n)} : {}),
      ...(typeof x.dv === 'string' && ADDR.test(x.dv) ? {dv: x.dv} : {})}));
  // RED FLAG on a token that was never on the list (it shows in the galaxies of the wallets): its X or website is gone
  const gone = (Array.isArray(d.gone) ? d.gone : []).filter(x => x && ADDR.test(x.token) && num(x.at)).slice(0, 60).map(x => ({token: x.token, why: codes(x.why), at: x.at}));
  const one = s => s && ADDR.test(s.token) ? {token: s.token, sym: sym(s.sym), k: s.k === 'refresh' ? 'refresh' : 'scan', at: num(s.at)} : null;
  const queue = (Array.isArray(d.queue) ? d.queue : []).map(one).filter(Boolean).slice(0, 4);
  const st = d.stats || {};
  // Case files: tokens that were on the list and went out for good, with the wallets they share with other tokens
  const ROLE = new Set(['dev', 'side', 'funder']);
  const cases = (Array.isArray(d.cases) ? d.cases : []).filter(c => c && ADDR.test(c.token) && ADDR.test(c.dev) && num(c.at)).slice(0, 40).map(c => ({
    token: c.token, sym: sym(c.sym), dev: c.dev, k: ['sold', 'side', 'hand', 'contract', 'gone'].includes(c.k) ? c.k : 'contract', why: codes(c.why), at: c.at,
    fn: num(c.fn) || 0, mapAt: num(c.mapAt),
    links: (Array.isArray(c.links) ? c.links : []).filter(l => l && ADDR.test(l.a) && ROLE.has(l.r)).slice(0, 8).map(l => ({a: l.a, r: l.r,
      with: (Array.isArray(l.with) ? l.with : []).filter(o => o && ADDR.test(o.token) && ROLE.has(o.r)).slice(0, 6).map(o => ({token: o.token, sym: sym(o.sym), r: o.r}))})),
  }));
  return {version: 1, at: d.at, updatedAt: typeof d.updatedAt === 'string' ? d.updatedAt.slice(0, 30) : null, top: num(d.top) || 10,
    refreshS: num(d.refreshS), slow: d.slow === true, ...(Array.isArray(d.pin) ? {pin: d.pin.filter(a => ADDR.test(a)).slice(0, 5)} : {}), cases, list, rejected, gone, phase2, scanning: one(d.scanning), queue, events: ev,
    stats: {candidates: num(st.candidates), live: num(st.live), clean: num(st.clean), rejected: num(st.rejected)},
    stale: Date.now() - d.at * 1000 > 45 * 60e3};
}

// The rotation of the map's wallets (scripts/radar/wallet_rotation.py): the changes since the last build, who waits to enter and who
// is no longer interesting. Only well-formed fields go to the page.
function cleanWallets(d) {
  if (!d || d.version !== 1 || !num(d.at) || typeof d.scoresAt !== 'string') return null;
  const list = (a, n) => (Array.isArray(a) ? a : []).filter(x => x && ADDR.test(x.a)).slice(0, n);
  const code = c => typeof c === 'string' && CODE.test(c) ? c : null;
  const row = p => Array.isArray(p) && ADDR.test(p[0]) ? [p[0], typeof p[1] === 'string' ? p[1].replace(/[^\w .$#-]/g, '').slice(0, 21) : '?', ...[2, 3, 4, 5, 6, 7, 8, 9].map(i => num(p[i])), p[10] === 1 ? 1 : 0] : null;
  const swaps = (Array.isArray(d.swaps) ? d.swaps : []).filter(x => x && num(x.at) && x.in && x.out && ADDR.test(x.in.a) && ADDR.test(x.out.a) && num(x.in.s)).slice(-40).map(x => ({
    at: x.at, out: {a: x.out.a, s: num(x.out.s), why: code(x.out.why)},
    in: {a: x.in.a, ...Object.fromEntries(['s', 'n', 'w', 'x2', 'pnl', 'open', 'last', 't24', 't7', 'paid', 'np', 'delay', 'hd'].map(k => [k, num(x.in[k])])),
      ps: (Array.isArray(x.in.ps) ? x.in.ps : []).map(row).filter(Boolean).slice(0, 40)}}));
  return {version: 1, at: d.at, scoresAt: d.scoresAt.slice(0, 32), rule: num(d.rule) || 1, nextTurn: num(d.nextTurn), perDay: num(d.perDay), map: num(d.map), read: num(d.read), swaps,
    now: list(d.now, 200).filter(x => num(x.s) !== null && num(x.at)).map(x => ({a: x.a, ...Object.fromEntries(['s', 'n', 'w', 'x2', 'pnl', 'open', 'last', 't24', 't7', 'np', 'hd', 'at'].map(k => [k, num(x[k])]))})),
    line: list(d.line, 20).map(x => ({a: x.a, s: num(x.s), n: num(x.n), w: num(x.w), pnl: num(x.pnl), at: num(x.at), st: x.st === 'ready' ? 'ready' : 'checking', live: x.live === 1 ? 1 : 0})),
    refused: list(d.refused, 20).map(x => ({a: x.a, s: num(x.s), why: code(x.why)})), weak: list(d.weak, 30).map(x => ({a: x.a, s: num(x.s), why: code(x.why)}))};
}

// The life of the map's wallets (scripts/radar/wallet_life.py): cash, tokens, last signature, who is off the map and why, and where the
// money of the emptied ones went. Only well-formed fields go to the page.
const LIFE = new Set(['on', 'side', 'zero', 'idle', 'box', 'copy']), END = new Set(['wallet', 'bridge', 'contract', 'in']), WHAT = new Set(['wallet', 'contract', 'service']);
// what a wallet signed on each chain, and its cash there: {robinhood: [transactions, US$], base: …, ink: …}
function nets(x) {
  const out = {};
  for (const c of ['robinhood', 'base', 'ink']) if (x && Array.isArray(x[c]) && num(x[c][0]) !== null) out[c] = [x[c][0], num(x[c][1])];
  return Object.keys(out).length ? out : null;
}
function cleanLife(d) {
  if (!d || d.version !== 1 || !num(d.at) || !d.w || typeof d.w !== 'object') return null;
  const step = g => g && ADDR.test(g.a) && num(g.u) !== null && END.has(g.k) ? {a: g.a, u: g.u, k: g.k, at: num(g.at), ch: g.ch === 'base' || g.ch === 'ink' ? g.ch : 'robinhood',
    ...(typeof g.tx === 'string' && TX.test(g.tx) ? {tx: g.tx} : {}), ...(WHAT.has(g.x) ? {x: g.x} : {}), ...(num(g.n) !== null ? {n: g.n} : {}), ...(num(g.c) !== null ? {c: g.c} : {}), ...(g.new === 1 ? {new: 1} : {}), ...(num(g.m) > 1 ? {m: g.m} : {})} : null;
  const w = {}, count = {on: 0, side: 0, zero: 0, idle: 0, box: 0, copy: 0};
  for (const [a, r] of Object.entries(d.w).slice(0, 250)) {
    if (!ADDR.test(a) || !r || !LIFE.has(r.k)) continue;
    count[r.k]++;
    const go = (Array.isArray(r.go) ? r.go : []).map(step).filter(Boolean).slice(0, 6);
    const nt = nets(r.nt);
    w[a] = {k: r.k, c: num(r.c), h: num(r.h), ...(nt ? {nt} : {}), la: num(r.la), at: num(r.at), ...(r.lx === 1 ? {lx: 1} : {}), ...(ADDR.test(r.box) ? {box: r.box} : {}), ...(ADDR.test(r.cp) ? {cp: r.cp} : {}), ...(ADDR.test(r.side) ? {side: r.side} : {}), ...(go.length ? {go} : {})};
  }
  const moves = (Array.isArray(d.moves) ? d.moves : []).map(m => { const s = step(m); return s && s.at && ADDR.test(m.from) ? {...s, from: m.from} : null; }).filter(Boolean).slice(0, 30);
  // the ones kept in sight for good: shown only while they are off the map
  const eyes = {};
  for (const [a, e] of Object.entries(d.eyes || {}).slice(0, 20)) {
    if (!w[a] || w[a].k === 'on' || !e || !Array.isArray(e.w) || !Array.isArray(e.log)) continue;
    eyes[a] = {n: e.w.filter(x => x && ADDR.test(x.a)).length, c: e.w.reduce((s, x) => s + (num(x && x.c) || 0), 0),
      log: e.log.map(m => { const s = step(m); return s && s.at && ADDR.test(m.from) ? {...s, from: m.from} : null; }).filter(Boolean).slice(0, 12)};
  }
  return {version: 1, at: d.at, eth: num(d.eth), count, w, moves, eyes, stale: Date.now() - d.at * 1000 > 30 * 60e3};
}

// A dev map of the live list, as the page draws it (same file format as assets/dv-<hash>/<token>.json).
function cleanMap(m, token) {
  if (!m || m.token !== token || !ADDR.test(m.dev || '') || !Array.isArray(m.events) || !Array.isArray(m.side) || !m.nodes) return null;
  return m.rd ? m : honest(m);
}
// A map written before 29/12/2026 (no `rd`): without the moves of nothing and the wallets that were never the dev's (address poisoning, scripts/radar/proof.py). Those are the
// links that failed the proof that day; the robot writes the map again by itself, and then this is not used any more.
const FALSE_LINKS = new Set(require('./_false_links.json'));
function honest(m) {
  const nothing = e => { const l = [e.amt, e.pct, e.eth].filter(v => v !== null && v !== undefined); return e.k !== 'launch' && l.length > 0 && !l.some(Boolean); };
  const events = m.events.filter(e => !nothing(e)), side = m.side.filter(x => !FALSE_LINKS.has(m.token + ':' + x.a)), n = m.events.length - events.length + (m.crumbs || 0);
  return {...m, events, side, ...(n ? {crumbs: n} : {})};
}

// Who is still in (scripts/radar/watch.py): for each token of the site, the wallets that bought it and still hold (i, with US$) and the
// ones that left (o), by balance on the chain. The first 10 characters of the address are enough to tell the wallets of the map apart.
function cleanHolds(h) {
  if (!h || !num(h.at) || !h.t) return null;
  const t = {}, key = a => a.slice(0, 10);
  for (const [tok, x] of Object.entries(h.t).slice(0, 150)) {
    if (!ADDR.test(tok) || !x || !Array.isArray(x.i) || !Array.isArray(x.o)) continue;
    t[tok] = {i: x.i.filter(r => Array.isArray(r) && ADDR.test(r[0])).slice(0, 80).map(r => [key(r[0]), num(r[1])]), o: x.o.filter(a => ADDR.test(a)).slice(0, 80).map(key)};
  }
  return {at: h.at, t};
}

function clean(d) {
  if (!d || d.version !== 1 || !Array.isArray(d.events)) throw Error('invalid activity');
  const sym = s => typeof s === 'string' ? s.replace(/[^\w .$#-]/g, '').slice(0, 20) : '?';
  const events = d.events.filter(e => e && ADDR.test(e.wallet) && ADDR.test(e.token) && TX.test(e.tx) && num(e.at) &&
    (e.side === 'buy' || e.side === 'sell')).slice(0, 150).map(e => ({
    at: e.at, tx: e.tx, wallet: e.wallet, score: num(e.score), side: e.side, token: e.token, symbol: sym(e.symbol),
    usd: num(e.usd), firstBuy: e.firstBuy === true,
  }));
  const convergence = (Array.isArray(d.convergence) ? d.convergence : []).filter(c => c && ADDR.test(c.token)).slice(0, 20).map(c => ({
    token: c.token, symbol: sym(c.symbol), buyers: num(c.buyers), sellers: num(c.sellers), usd: num(c.usd), lastAt: num(c.lastAt),
    ...(num(c.still) !== null ? {still: c.still} : {}), status: 'QUARANTINE',
  }));
  const market = {};
  for (const [k, m] of Object.entries(d.market || {})) {
    if (!ADDR.test(k) || !m) continue;
    market[k] = {fdv: num(m.fdv), mcap: num(m.mcap), liq: num(m.liq), price: num(Number(m.price)),
      url: typeof m.url === 'string' && m.url.startsWith('https://dexscreener.com/') ? m.url : null, created: num(m.created)};
  }
  // Tokens whose dev side wallet sold (scripts/radar/watch.py, deep_dev.py): out of the radar for good.
  const veto = (Array.isArray(d.veto) ? d.veto : []).filter(v => v && ADDR.test(v.token) && ADDR.test(v.wallet) && TX.test(v.tx))
    .slice(0, 200).map(v => ({token: v.token, symbol: sym(v.symbol), wallet: v.wallet, tx: v.tx, at: num(v.at), ...(v.reason === 'DEV_SOLD' || v.reason === 'DEV_REMOVED_LIQUIDITY' ? {reason: v.reason} : {})}));
  const updated = Date.parse(d.updatedAt);
  return {version: 1, chain: 'robinhood', updatedAt: Number.isFinite(updated) ? d.updatedAt : null, lastBlock: num(d.lastBlock),
    watched: num(d.watched), stale: !Number.isFinite(updated) || Date.now() - updated > 20 * 60e3, events, convergence, market, veto, holds: cleanHolds(d.holds),
    note: 'Observation only. Not approved, not a buy signal.'};
}

async function read() {
  if (cached && Date.now() < expires) return cached;
  if (!pending) pending = (async () => {
    try {
      const r = await fetch(URL + '?minute=' + Math.floor(Date.now() / 30000), {headers: {Accept: 'application/json'}, cache: 'no-store',
        redirect: 'error', signal: AbortSignal.timeout(5000)});
      if (!r.ok) throw Error('HTTP ' + r.status);
      cached = clean(await r.json());
    } catch (e) {
      console.warn('[activity] unavailable', e.message);
      if (!cached) throw e;
      cached = {...cached, stale: true};
    }
    expires = Date.now() + 30000;
    return cached;
  })().finally(() => { pending = null; });
  return pending;
}

module.exports = async (req, res) => {
  if (req.method !== 'GET') { res.setHeader('Allow', 'GET'); return res.status(405).json({error: 'method_not_allowed'}); }
  const q = req.query || {};
  if (Object.keys(q).some(k => k !== '_vercel_share' && k !== 'dv' && k !== 'x' && k !== 'st' && k !== 'sg')) return res.status(400).json({error: 'unexpected_query'});
  if ('dv' in q) {
    const token = canon(q.dv || '');
    if (!ADDR.test(token)) return res.status(400).json({error: 'bad_token'});
    try {
      const map = isSol(token) ? cleanMap(await readState('dvs/' + token + '.json'), token) : cleanMap(await readState('dv/' + token + '.json'), token) || cleanMap(await readState('dvb/' + token + '.json'), token) || cleanMap(await readState('dvi/' + token + '.json'), token);
      if (!map) { res.setHeader('Cache-Control', 'no-store'); return res.status(404).json({error: 'no_map'}); }
      res.setHeader('Cache-Control', 'public, max-age=0, must-revalidate');
      res.setHeader('Vercel-CDN-Cache-Control', 'public, s-maxage=60, stale-while-revalidate=60');
      return res.status(200).json(map);
    } catch (e) {
      res.setHeader('Cache-Control', 'no-store');
      return res.status(503).json({error: 'map_unavailable'});
    }
  }
  // ?st=0x…: the story of one token (its site, its dev, who recommends it), asked for when somebody opens it
  if ('st' in q) {
    const token = canon(q.st || '');
    if (!ADDR.test(token)) return res.status(400).json({error: 'bad_token'});
    const live = await readState('stories.json').catch(() => null);
    res.setHeader('Cache-Control', 'public, max-age=0, must-revalidate');
    res.setHeader('Vercel-CDN-Cache-Control', live ? 'public, s-maxage=120, stale-while-revalidate=300' : 'public, s-maxage=20');
    return res.status(200).json(require('./_stories.cjs').story(token, live));
  }
  // ?sg=1: the record of every token that entered the list, with the price of now (the page SIGNALS: api/_record.cjs)
  if ('sg' in q) {
    try {
      const recs = await Promise.all(['top10', 'base', 'ink', 'sol'].map(f => readState('record_' + f + '.json').catch(() => null)));
      const out = await require('./_record.cjs').signals(require('./_record_seed.json'), recs);
      res.setHeader('Cache-Control', 'public, max-age=0, must-revalidate');
      res.setHeader('Vercel-CDN-Cache-Control', 'public, s-maxage=120, stale-while-revalidate=600');
      return res.status(200).json(out);
    } catch (e) {
      res.setHeader('Cache-Control', 'no-store');
      return res.status(503).json({error: 'record_unavailable'});
    }
  }
  // ?x=1: the wallets that two or more refused tokens have in common (asked for only when the refused ones are on the map)
  if ('x' in q) {
    const get = (f, g) => readState(f).then(g).catch(() => null), same = x => x;
    try {
      const L = await Promise.all(['top10', 'base', 'ink'].map(f => get(f + '.json', cleanTop))), B = await Promise.all(['top10', 'base', 'ink'].map(f => get('cross_' + f + '.json', same)));
      if (!L.some(Boolean)) throw Error('no lists');
      res.setHeader('Cache-Control', 'public, max-age=0, must-revalidate');
      res.setHeader('Vercel-CDN-Cache-Control', 'public, s-maxage=120, stale-while-revalidate=300');
      return res.status(200).json(require('./_cross.cjs').web(L, B));
    } catch (e) {
      res.setHeader('Cache-Control', 'no-store');
      return res.status(503).json({error: 'web_unavailable'});
    }
  }
  try {
    const [data, solana, top, base, ink, wallets, life] = await Promise.all([read(), readState('sol.json').then(cleanTop).catch(() => null), readState('top10.json').then(cleanTop).catch(() => null), readState('base.json').then(cleanTop).catch(() => null), readState('ink.json').then(cleanTop).catch(() => null),
      readState('wallets.json').then(cleanWallets).catch(() => null), readState('life.json').then(cleanLife).catch(() => null)]);
    if (top) data.top = top; else delete data.top;
    if (base) data.base = base; else delete data.base;
    if (ink) data.ink = ink; else delete data.ink;
    if (solana) data.solana = solana; else delete data.solana;
    if (wallets) data.wallets = wallets; else delete data.wallets;
    if (life) data.life = life; else delete data.life;
    res.setHeader('Cache-Control', 'public, max-age=0, must-revalidate');
    res.setHeader('Vercel-CDN-Cache-Control', Object.keys(q).length ? 'no-store' : 'public, s-maxage=20, stale-while-revalidate=20');
    return res.status(200).json(data);
  } catch (e) {
    res.setHeader('Cache-Control', 'no-store');
    return res.status(503).json({error: 'activity_unavailable'});
  }
};

module.exports.cleanMap = cleanMap;
module.exports.cleanTop = cleanTop;
module.exports.cleanWallets = cleanWallets;
module.exports.cleanLife = cleanLife;
module.exports.clean = clean;
