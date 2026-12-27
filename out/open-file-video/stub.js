// Recording only: the page is answered with REAL answers of nexorapons.app, kept a few minutes before (NXV_WORK/api). Times are moved to the clock of the recorder. __ST.hold = the balance an example address shows
(() => {
  const S = window.__ST = {hold: 0}, of = window.fetch.bind(window), J = (o, s = 200) => Promise.resolve(new Response(JSON.stringify(o), {status: s, headers: {'content-type': 'application/json'}}));
  const sh = (o, d) => { if (Array.isArray(o)) o.forEach((x, i) => typeof x === 'number' && x > 1.7e9 && x < 1.9e9 ? o[i] = x + d : sh(x, d)); else if (o && typeof o === 'object') for (const k of Object.keys(o)) { const v = o[k]; if (typeof v === 'number' && v > 1.7e9 && v < 1.9e9) o[k] = v + d; else if (typeof v === 'number' && v > 1.7e12 && v < 1.9e12) o[k] = v + d * 1000; else sh(v, d); } return o; };
  const now = o => sh(JSON.parse(JSON.stringify(o)), Math.round(Date.now() / 1000 - S.at));
  window.fetch = (u, opt = {}) => { const s = String(u && u.url || u), body = String(opt.body || '');
    if (/0x70a08231/.test(body)) return J({jsonrpc: '2.0', id: 1, result: '0x' + (BigInt(S.hold || 0) * 10n ** 18n).toString(16).padStart(64, '0')});
    if (/\/api\//.test(s)) { if (/dv=|chart|logo|moves/.test(s)) return J({}, 404); const k = s.includes('/api/activity') ? 'activity' : s.includes('/api/market') ? 'market' : /passed=1/.test(s) ? 'passed' : /wallets=1/.test(s) ? 'wallets' : /tv=1/.test(s) ? 'tv' : s.includes('/api/scan') ? 'scan' : null; return k && S[k] ? J(now(S[k])) : J({}, 503); }
    return /robinhood\.com|publicnode|nodeflare|pocket/.test(s) ? J({}, 503) : of(u, opt); };
})();
