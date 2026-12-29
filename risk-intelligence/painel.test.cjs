// The robots' panel of the test site (/painel): what it says about each robot, and that nobody moves one without the password.
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path');
const L = require('../painel/leitura.js'), {createPainel} = require('../api/_painel.cjs');
const NOW = Date.parse('2026-12-29T12:00:00Z'), iso = min => new Date(NOW - min * 60e3).toISOString(), SENHA = 'uma-senha-bem-longa';
let id = 1000;
const run = (w, from, to, more = {}) => ({id: ++id, path: '.github/workflows/' + w, head_branch: 'main', event: 'workflow_dispatch', status: to === null ? 'in_progress' : 'completed', conclusion: to === null ? null : 'success',
  created_at: iso(from), run_started_at: iso(from), updated_at: iso(to || 0), run_attempt: 1, head_commit: {message: 'private text'}, ...more});
const flows = (off = []) => ({workflows: L.ROBOS.map(r => ({path: '.github/workflows/' + r.w, state: off.includes(r.w) ? 'disabled_manually' : 'active'}))});
const see = (runs, off, dados = {}) => L.montar({runs: L.enxuga({workflow_runs: runs}), wf: L.enxugaWf(flows(off)), dados}, NOW);
const one = (v, w = 'radar-top10.yml') => v.robos.find(r => r.w === w);

test('every robot of the panel has its workflow, and every workflow is in the panel', () => {
  const files = fs.readdirSync(path.join(__dirname, '../.github/workflows')).filter(f => f.endsWith('.yml')).sort();
  assert.deepEqual(L.ROBOS.map(r => r.w).sort(), files);
  for (const r of L.ROBOS) {      // the ones that start their own next run are the ones the panel calls always on
    const y = fs.readFileSync(path.join(__dirname, '../.github/workflows', r.w), 'utf8');
    assert.equal(y.includes('gh workflow run ' + r.w), r.kind === 'continuo', r.w);
    assert.equal(/^ {2}schedule:/m.test(y), r.kind !== 'mao', r.w);
  }
});
test('running, starting again, stopped, paused', () => {
  assert.equal(one(see([run('radar-top10.yml', 60, 20), run('radar-top10.yml', 20, null)])).estado, 'rodando');
  assert.equal(one(see([run('radar-top10.yml', 60, 5)])).estado, 'recomecando');
  const v = see([run('radar-top10.yml', 90, 40)]);
  assert.equal(one(v).estado, 'parado');
  assert.ok(v.alertas.some(a => a.nivel === 'grave' && a.texto === 'O robô Top 10 parou há 40 min'));
  const p = see([run('radar-top10.yml', 90, 40)], ['radar-top10.yml']);
  assert.equal(one(p).estado, 'pausado');
  assert.deepEqual(p.alertas.filter(a => a.w === 'radar-top10.yml').map(a => a.nivel), ['aviso']);
  assert.equal(one(v, 'radar-quotes.yml').estado, 'horario');
  assert.ok(!v.alertas.some(a => a.w === 'radar-quotes.yml'), 'GitHub skips its schedules: silence there is no alarm');
});
test('a run replaced in the line never began: it is no failure and has no bar; one cancelled while working has', () => {
  const working = run('radar-top10.yml', 60, null), waited = run('radar-top10.yml', 50, 30, {conclusion: 'cancelled'});
  let r = one(see([working, waited]));
  assert.deepEqual([r.trocadas, r.corridas.length], [1, 1]);
  r = one(see([run('radar-top10.yml', 100, 60), run('radar-top10.yml', 60, 30, {conclusion: 'cancelled'})]));
  assert.deepEqual([r.trocadas, r.corridas.map(c => c.s)], [0, ['ok', 'cancelada']]);
});
test('a run that waited begins when the one before it ended', () => {
  const r = one(see([run('radar-top10.yml', 100, 50), run('radar-top10.yml', 90, 10)]));
  assert.equal(r.corridas[1].de, NOW - 50 * 60e3);
});
test('a failure and data that stopped are said, also with the robot running', () => {
  const v = see([run('radar-ink.yml', 60, 20, {conclusion: 'failure'}), run('radar-ink.yml', 20, null)], [], {'ink.json': {at: NOW - 100 * 60e3, n: 20}});
  const said = v.alertas.filter(a => a.w === 'radar-ink.yml').map(a => a.texto);
  assert.deepEqual(said, ['A última execução do robô Ink falhou', 'Os dados do robô Ink estão parados há 1 h 40 min']);
});
test('another branch is a test: apart, never the state of the robot', () => {
  const v = see([run('radar-top10.yml', 5, null, {head_branch: 'claude/x'}), run('radar-top10.yml', 90, 40)]);
  assert.equal(one(v).estado, 'parado');
  assert.equal(v.testes.length, 1);
});

function world({env = {}, off = [], runs = [], refuse = {}} = {}) {
  const calls = [];
  const fetcher = async (url, o) => {
    const u = new URL(url), p = u.pathname.replace('/repos/nexoraMandy/Nexora', ''), key = o.method + ' ' + p;
    calls.push({key, auth: o.headers.Authorization || null, body: o.body ? JSON.parse(o.body) : null});
    const bad = Object.entries(refuse).find(([k]) => key.includes(k));
    if (bad) return {ok: false, status: bad[1], headers: new Headers(), json: async () => ({})};
    const w = /workflows\/([^/]+)\/runs/.exec(p), body = w ? {workflow_runs: runs.filter(r => r.path.endsWith(w[1]))} : p === '/actions/runs' ? {workflow_runs: u.searchParams.get('page') === '1' ? runs : []} : p === '/actions/workflows' ? flows(off) : {};
    return {ok: true, status: o.method === 'GET' ? 200 : 204, headers: new Headers({'github-authentication-token-expiration': '2027-03-29 12:00:00 UTC'}), json: async () => body};
  };
  const h = createPainel({fetcher, env: {VERCEL_ENV: 'preview', PAINEL_GITHUB: 'k', PAINEL_SENHA: SENHA, ...env}, now: () => NOW, wait: async () => {}, read: async f => ({at: NOW / 1e3 - 60, list: [1, 2], watched: 3})});
  const ask = async (method, body, senha, ip = '1.1.1.1') => {
    const res = {h: {}, setHeader(k, v) { this.h[k] = v; }, status(c) { this.code = c; return this; }, json(b) { this.body = b; return this; }};
    await h({method, query: {painel: '1'}, headers: {'x-real-ip': ip, ...(senha ? {'x-painel-senha': senha} : {})}, body}, res);
    return res;
  };
  return {calls, ask, writes: () => calls.filter(c => !c.key.startsWith('GET')).map(c => c.key)};
}
test('the official site has no panel', async () => {
  const w = world({env: {VERCEL_ENV: 'production'}});
  assert.equal((await w.ask('GET')).code, 404);
  assert.equal((await w.ask('POST', {fazer: 'pausar_todos'}, SENHA)).code, 404);
  assert.equal(w.calls.length, 0);
  const radar = fs.readFileSync(path.join(__dirname, '../api/radar.js'), 'utf8'), deploy = fs.readFileSync(path.join(__dirname, '../wallet-rainbow/deploy.mjs'), 'utf8');
  assert.match(radar, /painel!==undefined&&process\.env\.VERCEL_ENV==='preview'/);
  assert.match(deploy, /VERCEL_ENV==='preview'\)\{mkdirSync\(resolve\(dist,'painel'\)/);
});
test('the page goes out as one file, with its style and its code inside', async () => {
  const {painel} = await import('../wallet-rainbow/painel.mjs'), page = painel(path.join(__dirname, '..')), code = [...page.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  assert.equal(code.length, 2);
  for (const c of code) new (require('node:vm').Script)(c);
  assert.match(page, /<style>@font-face/);
  for (const f of page.match(/\/assets\/[\w.-]+/g)) assert.ok(fs.existsSync(path.join(__dirname, '..', f)), f);
});
test('reading is open, slim, and never carries the key, the password or the text of a commit', async () => {
  const w = world({runs: [run('radar-top10.yml', 20, null)]}), r = await w.ask('GET'), s = JSON.stringify(r.body);
  assert.equal(r.code, 200);
  assert.equal(r.h['Cache-Control'], 'no-store');
  assert.deepEqual([r.body.chave, r.body.senha, r.body.runs.length, r.body.dados['top10.json'].n], ['ok', 'ok', 1, 2]);
  assert.equal(new Date(r.body.expira).toISOString(), '2027-03-29T12:00:00.000Z');
  assert.ok(!s.includes(SENHA) && !s.includes('private text') && !s.includes('Bearer'));
  await w.ask('GET');
  assert.equal(w.calls.length, 3, 'a second look within seconds asks GitHub nothing');
});
test('no button without the right password', async () => {
  const w = world({runs: [run('radar-top10.yml', 20, null)]});
  for (const s of [null, 'errada', SENHA + ' ', SENHA.toUpperCase()]) assert.equal((await w.ask('POST', {fazer: 'pausar', w: 'radar-top10.yml'}, s)).code, 401);
  assert.equal(w.calls.length, 0);
  for (let i = 0; i < 6; i++) await w.ask('POST', {fazer: 'entrar'}, 'errada');
  assert.equal((await w.ask('POST', {fazer: 'entrar'}, SENHA)).code, 429);
  assert.equal((await w.ask('POST', {fazer: 'entrar'}, SENHA, '2.2.2.2')).code, 200, 'the owner, from another address, still enters');
});
test('without a password, with a short one or without the key, nothing moves', async () => {
  for (const [env, erro] of [[{PAINEL_SENHA: ''}, 'sem_senha'], [{PAINEL_SENHA: 'curta'}, 'senha_curta'], [{PAINEL_GITHUB: ''}, 'sem_chave']]) {
    const w = world({env}), r = await w.ask('POST', {fazer: 'pausar_todos'}, env.PAINEL_SENHA === undefined ? SENHA : env.PAINEL_SENHA);
    assert.deepEqual([r.code, r.body.erro, w.writes()], [503, erro, []]);
  }
});
test('only the robots of the list and the actions of the panel', async () => {
  const w = world();
  for (const b of [{fazer: 'pausar', w: '../../x'}, {fazer: 'pausar'}, {fazer: 'constructor', w: 'radar-top10.yml'}, {fazer: 'apagar', w: 'radar-top10.yml'}, {}, null]) assert.equal((await w.ask('POST', b, SENHA)).code, 400);
  assert.deepEqual(w.writes(), []);
});
test('pause turns it off before cancelling, and never touches the test of another branch', async () => {
  const mine = run('radar-top10.yml', 20, null), other = run('radar-top10.yml', 5, null, {head_branch: 'claude/x'}), w = world({runs: [mine, other]});
  assert.equal((await w.ask('POST', {fazer: 'pausar', w: 'radar-top10.yml'}, SENHA)).code, 200);
  assert.deepEqual(w.writes(), ['PUT /actions/workflows/radar-top10.yml/disable', `POST /actions/runs/${mine.id}/cancel`]);
  assert.ok(w.calls.every(c => c.auth === 'Bearer k'));
});
test('restart asks for the new one first; if GitHub refuses, the old one keeps working', async () => {
  const mine = run('radar-base.yml', 20, null);
  let w = world({runs: [mine]});
  await w.ask('POST', {fazer: 'reiniciar', w: 'radar-base.yml'}, SENHA);
  assert.deepEqual(w.writes(), ['POST /actions/workflows/radar-base.yml/dispatches', `POST /actions/runs/${mine.id}/cancel`]);
  assert.deepEqual(w.calls.find(c => c.body).body, {ref: 'main'});
  w = world({runs: [mine], refuse: {dispatches: 403}});
  const r = await w.ask('POST', {fazer: 'reiniciar', w: 'radar-base.yml'}, SENHA);
  assert.deepEqual([r.code, r.body.feito[0].erro], [502, 'chave_sem_permissao']);
  assert.ok(!w.writes().some(k => k.includes('cancel')));
});
test('start refuses a robot that is already running; turning on starts only the ones that never stop', async () => {
  let w = world({runs: [run('radar-ink.yml', 20, null)]});
  assert.equal((await w.ask('POST', {fazer: 'iniciar', w: 'radar-ink.yml'}, SENHA)).body.feito[0].erro, 'ja_rodando');
  assert.deepEqual(w.writes(), []);
  w = world();
  const r = await w.ask('POST', {fazer: 'ligar_todos'}, SENHA);
  assert.equal(r.body.feito.length, L.ROBOS.length);
  assert.equal(w.writes().filter(k => k.endsWith('/enable')).length, L.ROBOS.length);
  assert.deepEqual(w.writes().filter(k => k.endsWith('/dispatches')).length, 5);
});
test('a key GitHub refuses is said, and the page is told to read by itself', async () => {
  const r = await world({refuse: {'GET /actions': 401}}).ask('GET');
  assert.deepEqual([r.code, r.body.runs, r.body.chave], [200, null, 'recusada']);
});
