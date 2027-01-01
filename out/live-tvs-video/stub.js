// Recording only: the page asks the server, and gets what nexorapons.app really answered on 1 January 2027 while these analyses ran (data/run.json.gz, kept by capture.py), at the same moment of the real clock.
(() => {
  const D = window.__RUN, clone = o => JSON.parse(JSON.stringify(o)), of = window.fetch.bind(window);
  const J = (o, s = 200) => Promise.resolve(new Response(JSON.stringify(o), {status: s, headers: {'content-type': 'application/json'}}));
  const last = (L, now) => { let r = null; for (const x of L || []) { if (x[0] > now) break; r = x; } return r; };
  const eta = (j, at, now) => { if (j.etaSec != null) j.etaSec = Math.max(1, Math.round(j.etaSec - (now - at) / 1000)); return j; };
  const fresh = (r, now) => { const l = last(D.live[r.id], now); if (!l || l[1].status !== 'running') return r; const x = clone(l[1]); for (const k of ['symbol', 'stage', 'progress', 'detail', 'live', 'log', 'early']) if (x[k] != null) r[k] = x[k]; r.etaSec = x.etaSec; return eta(r, l[0], now); };
  // the copies of the queue are some seconds old: an analysis is on its screen from the moment it really began to the moment it really ended
  const run = (i, now) => { const L = D.live[i] || [], a = L.find(x => x[1].status === 'running'), l = last(L, now), j = clone((l && l[1].status === 'running' ? l : a || [0, null])[1]); return j && (j.startedAt = D.full[i].startedAt, j); };
  const queue = (L, now) => { const x = last(L, now) || L[0], d = clone(x[1]); if (d.runs) { const on = Object.keys(D.full).filter(i => D.full[i].startedAt <= now && now < D.full[i].doneAt && !d.runs.some(r => r.id === i)).map(i => run(i, now)).filter(Boolean); d.runs = d.runs.filter(r => !(D.full[r.id] && (now >= D.full[r.id].doneAt || now < D.full[r.id].startedAt)) && !on.some(o => o.slot === r.slot)).concat(on).sort((a, b) => a.slot - b.slot); if (Array.isArray(d.waiting)) d.waiting = d.waiting.filter(w => !on.some(o => o.id === w.id)); else if (d.next) { const n = d.next.length; d.next = d.next.filter(w => !on.some(o => o.id === w.id)); d.waiting = Math.max(0, d.waiting - (n - d.next.length)); } }
    if (d.runs) d.runs = d.runs.map(r => D.live[r.id] ? fresh(r, now) : eta(r, x[0], now)); if (d.running) d.running = (d.runs || []).find(r => r.id === d.running.id) || d.running; d.at = now; if (d.now) d.now = now; return d; };
  window.fetch = (u, opt = {}) => {
    const s = String(u && u.url || u), now = Date.now(), body = String(opt.body || '');
    if (/0x70a08231/.test(body)) return J({jsonrpc: '2.0', id: 1, result: '0x' + (BigInt(D.hold) * 10n ** 18n).toString(16).padStart(64, '0')});
    if (!/\/api\//.test(s)) return /^https?:/.test(s) && !s.startsWith(location.origin) ? J({}, 503) : of(u, opt);
    const q = new URL(s, location.href), g = k => q.searchParams.get(k);
    if (q.pathname === '/api/scan') {
      if (opt.method === 'POST') { const a = JSON.parse(body).address.toLowerCase(), p = D.post.find(x => x[2] === a); return p ? J(clone(p[3])) : J({error: 'unavailable'}, 503); }
      if (g('passed')) return J(clone(D.st.passed)); if (g('wallets')) return J(clone(D.st.wallets));
      if (g('tv')) return J(queue(D.tv, now));
      const id = g('live') || g('id'); if (id) { const f = D.full[id]; if (f && f.doneAt <= now) return J({ok: true, job: clone(f)}); let l = last(D.live[id], now) || (D.live[id] || [])[0]; if (l && l[1].status === 'queued' && f && f.startedAt <= now) l = [now, run(id, now)]; return l ? J({ok: true, job: eta(clone(l[1]), l[0], now)}) : J({}, 404); }
      return J(queue(D.scan, now));
    }
    if (q.pathname === '/api/moves') { const L = D.moves[g('a')]; const x = L && (last(L, now) || L[0]); return x ? J(clone(x[1])) : J({}, 503); }
    if (q.pathname === '/api/activity' && !q.search) return J(clone(D.st.activity));
    if (q.pathname === '/api/activity' && g('x')) return J(clone(D.st.activity_x));
    if (q.pathname === '/api/market') { const m = clone(D.st.market); m.queriedAt = now; for (const k in m.quotes) m.quotes[k].queriedAt = now; return J(m); }
    if (q.pathname === '/api/live') { const m = clone(D.st.live); m.at = now; return J(m); }
    return of(u, opt);                                                            // the photos and the rest: kept on disk by rec.js
  };
})();
