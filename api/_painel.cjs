// The robots' panel (/painel): reads the GitHub Actions of the project and, with the owner's password, starts, restarts, pauses and turns
// them on again. Only on the test site: on the official one api/radar.js never calls this file and wallet-rainbow/deploy.mjs never copies
// the page. The test site opens for anybody with its link, so nothing here changes a robot without the password.
//   PAINEL_GITHUB = a fine-grained GitHub key of this repository with Actions: Read and write, and nothing else
//   PAINEL_SENHA  = the password of the buttons (12 letters or more). Both live only in the settings of Vercel.
const {createHash, timingSafeEqual} = require('node:crypto');
const {createStateReader, REPO} = require('./_state.cjs');
const {ROBOS, enxuga, enxugaWf} = require('../painel/leitura.js');

const API = 'https://api.github.com/repos/' + REPO, SENHA_MIN = 12, FILES = ROBOS.filter(r => r.file).map(r => r.file);
const COUNT = {'top10.json': d => d.list?.length, 'base.json': d => d.list?.length, 'ink.json': d => d.list?.length, 'activity.json': d => d.watched,
  'stories.json': d => Object.keys(d.tokens || {}).length, 'quotes.json': d => Object.keys(d.latest || {}).length, 'state.json': d => Object.keys(d.tokens || {}).length};
const hash = s => createHash('sha256').update(String(s)).digest();
const stamp = d => typeof d.at === 'number' ? d.at * 1e3 : Date.parse(d.updatedAt || d.collectedAt || d.reviewedAt) || null;

function createPainel({fetcher = (...a) => fetch(...a), env = process.env, now = Date.now, read = createStateReader(45e3), wait = t => new Promise(r => setTimeout(r, t))} = {}) {
  const key = () => String(env.PAINEL_GITHUB || '').trim(), senha = () => String(env.PAINEL_SENHA || '');
  const kept = {};                       // what GitHub said last: {value, until}
  let github = {ok: null, expira: null}, busy = null;
  const tries = new Map();                // wrong passwords by address: nobody can lock the owner out

  async function gh(method, path, body) {
    const r = await fetcher(API + path, {method, cache: 'no-store', redirect: 'error', signal: AbortSignal.timeout(9000), ...(body ? {body: JSON.stringify(body)} : {}),
      headers: {Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'robots-panel', ...(body ? {'Content-Type': 'application/json'} : {}), ...(key() ? {Authorization: 'Bearer ' + key()} : {})}});
    if (key()) github = {ok: r.status !== 401, expira: Date.parse(String(r.headers?.get?.('github-authentication-token-expiration') || '').replace(' UTC', 'Z').replace(' ', 'T')) || github.expira};
    if (!r.ok) throw Object.assign(Error('GitHub ' + r.status), {status: r.status});
    return r.status === 204 || method !== 'GET' ? null : r.json();
  }
  // without the key GitHub gives 60 readings an hour to an address that many sites share: ask rarely, and let the page read by itself if refused
  async function keep(name, ttl, get) {
    const k = kept[name];
    if (k && now() < k.until) return k.value;
    try { const value = await get(); kept[name] = {value, at: now(), until: now() + ttl}; return value; }
    catch (e) { if (k && now() - k.until < 10 * 60e3) return k.value; throw e; }
  }
  async function look(fresh) {
    if (fresh) for (const n of ['p1', 'wf']) delete kept[n];
    const fast = !!key() && github.ok !== false, limited = e => { console.warn('[painel] github', e.message); return null; };
    const [p1, p2, wf, ...dados] = await Promise.all([
      keep('p1', fast ? 10e3 : 120e3, async () => enxuga(await gh('GET', '/actions/runs?per_page=100&page=1'))).catch(limited),
      keep('p2', fast ? 5 * 60e3 : 30 * 60e3, async () => enxuga(await gh('GET', '/actions/runs?per_page=100&page=2'))).catch(() => []),
      keep('wf', fast ? 10e3 : 10 * 60e3, async () => enxugaWf(await gh('GET', '/actions/workflows?per_page=100'))).catch(limited),
      ...FILES.map(f => read(f).then(d => d && [f, {at: stamp(d), n: Number(COUNT[f](d)) || 0}], () => null))]);
    const seen = new Set(), runs = p1 && [...p1, ...p2].filter(r => !seen.has(r.id) && seen.add(r.id));
    const s = senha();
    return {v: 1, agora: now(), lido: runs ? kept.p1.at : null, repo: REPO, branch: env.VERCEL_GIT_COMMIT_REF || null, runs, wf, dados: Object.fromEntries(dados.filter(Boolean)), rapido: fast,
      chave: !key() ? 'falta' : github.ok === false ? 'recusada' : 'ok', expira: key() ? github.expira : null, senha: !s ? 'falta' : s.length < SENHA_MIN ? 'curta' : 'ok'};
  }

  const live = async w => ((await gh('GET', `/actions/workflows/${w}/runs?branch=main&per_page=20`)).workflow_runs || []).filter(r => r.status !== 'completed' && r.head_branch === 'main');
  const cancel = id => gh('POST', `/actions/runs/${id}/cancel`).catch(e => { if (e.status !== 409) throw e; });       // 409 = it had just ended
  async function start(w) {
    for (let i = 0; ; i++) {
      try { return await gh('POST', `/actions/workflows/${w}/dispatches`, {ref: 'main'}); }
      catch (e) { if (e.status !== 422 || i === 2) throw e; await wait(1500); }                                       // just turned on: GitHub takes a moment
    }
  }
  const DO = {
    iniciar: async r => { if ((await live(r.w)).some(x => x.status === 'in_progress')) throw Object.assign(Error('running'), {code: 'ja_rodando'}); await start(r.w); },
    // the new one is asked first and waits in line: if GitHub refuses it, the old one keeps working
    reiniciar: async r => { const old = await live(r.w); await start(r.w); for (const x of old) if (x.status === 'in_progress') await cancel(x.id); },
    // turned off first, so the run that ends cannot start the next one. Runs of other branches are somebody's test: never touched
    pausar: async r => { await gh('PUT', `/actions/workflows/${r.w}/disable`); for (const x of await live(r.w)) await cancel(x.id); },
    ligar: async r => { await gh('PUT', `/actions/workflows/${r.w}/enable`); if (r.kind === 'continuo') await start(r.w); }
  };
  const why = e => e.code || (e.status === 401 ? 'chave_recusada' : e.status === 403 || e.status === 404 ? 'chave_sem_permissao' : e.status === 422 ? 'pausado' : 'github');
  async function act(todo, robots) {
    const list = robots.slice(), out = [];
    await Promise.all([0, 1, 2].map(async () => { for (let r; (r = list.shift());) try { await DO[todo](r); out.push({w: r.w, ok: true}); } catch (e) { console.warn('[painel]', todo, r.w, e.message); out.push({w: r.w, ok: false, erro: why(e)}); } }));
    for (const n of ['p1', 'wf']) delete kept[n];
    return out.sort((a, b) => ROBOS.findIndex(r => r.w === a.w) - ROBOS.findIndex(r => r.w === b.w));
  }

  return async function painel(req, res) {
    const say = (code, body) => { res.setHeader('Cache-Control', 'no-store'); res.setHeader('X-Robots-Tag', 'noindex, nofollow'); return res.status(code).json(body); };
    if (env.VERCEL_ENV === 'production') return say(404, {erro: 'nao_existe'});
    const right = () => senha().length >= SENHA_MIN && timingSafeEqual(hash(req.headers?.['x-painel-senha'] || ''), hash(senha()));
    if (req.method === 'GET') {
      if (busy && !req.query?.fresco) return say(200, await busy);
      const one = busy = look(!!req.query?.fresco && right()).finally(() => { if (busy === one) busy = null; });
      return say(200, await one);
    }
    if (req.method !== 'POST') { res.setHeader('Allow', 'GET, POST'); return say(405, {erro: 'metodo'}); }
    if (senha().length < SENHA_MIN) return say(503, {erro: senha() ? 'senha_curta' : 'sem_senha'});
    const from = String(req.headers?.['x-real-ip'] || ''), wrong = (tries.get(from) || []).filter(t => now() - t < 10 * 60e3);
    if (wrong.length >= 10) return say(429, {erro: 'muitas_tentativas'});
    if (!right()) { if (tries.size > 500) tries.clear(); tries.set(from, [...wrong, now()]); await wait(700); return say(401, {erro: 'senha'}); }
    const body = req.body && typeof req.body === 'object' ? req.body : {}, todo = String(body.fazer || '');
    if (todo === 'entrar') return say(200, {ok: true});
    if (!key()) return say(503, {erro: 'sem_chave'});
    const all = todo === 'pausar_todos' ? 'pausar' : todo === 'ligar_todos' ? 'ligar' : null;
    const robots = all ? ROBOS : ROBOS.filter(r => r.w === body.w);
    if (!all && !Object.hasOwn(DO, todo) || !robots.length) return say(400, {erro: 'pedido'});
    const feito = await act(all || todo, robots);
    return say(feito.every(x => x.ok) ? 200 : 502, {ok: feito.every(x => x.ok), feito});
  };
}
module.exports = {createPainel, painel: (req, res) => (module.exports.one ||= createPainel())(req, res), SENHA_MIN};
