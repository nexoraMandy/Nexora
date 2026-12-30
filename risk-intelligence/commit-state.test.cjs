// scripts/radar/commit_state.sh: a round is never thrown away because the other robots wrote many times in the meantime (28/12/2026: the wallets and
// the neurons stood still for 40 minutes; the fetch is shallow and a rebase found no common past).
const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), os = require('os'), path = require('path');
const {execFileSync} = require('child_process');
const SCRIPT = path.join(__dirname, '../scripts/radar/commit_state.sh');
const env = {...process.env, GIT_CONFIG_GLOBAL: '/dev/null', GIT_CONFIG_SYSTEM: '/dev/null', GIT_AUTHOR_NAME: 't', GIT_AUTHOR_EMAIL: 't@t', GIT_COMMITTER_NAME: 't', GIT_COMMITTER_EMAIL: 't@t'};
const git = (cwd, ...a) => execFileSync('git', a, {cwd, env, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe']}).trim();
test('eight writes of another robot during the round: the round enters at the first try and theirs stay', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'nx-state-'));
  try {
    const remote = path.join(dir, 'remote.git'), other = path.join(dir, 'other'), mine = path.join(dir, 'mine'), url = 'file://' + remote;
    git(dir, 'init', '-q', '--bare', '-b', 'state', remote);
    git(dir, 'clone', '-q', url, other);
    git(other, 'checkout', '-q', '-B', 'state');
    fs.mkdirSync(path.join(other, 'radar'));
    const write = (f, v) => { fs.writeFileSync(path.join(other, 'radar', f), v); git(other, 'add', '.'); git(other, 'commit', '-q', '-m', f + v); git(other, 'push', '-q', 'origin', 'state'); };
    write('life.json', 'life 0'); for (let i = 0; i < 7; i++) write('top10.json', 'before ' + i);
    git(dir, 'clone', '-q', '--depth', '1', '-b', 'state', url, mine);
    // the command of the round: counts how often it ran, writes its own file, and meanwhile the other robot pushes eight times
    const busy = path.join(dir, 'busy.sh'), runs = path.join(dir, 'runs');
    fs.writeFileSync(busy, `echo x >> ${runs}\necho "life 1" > "$STATE/radar/life.json"\n[ "$(wc -l < ${runs})" -gt 1 ] && exit 0\ncd ${other}; unset GIT_DIR\nfor i in 1 2 3 4 5 6 7 8; do echo "after $i" > radar/top10.json; git add .; git commit -q -m "top $i"; git push -q origin state; done\n`);
    execFileSync('bash', [SCRIPT, 'state', 'wallets', `bash ${busy}`], {cwd: mine, env, stdio: 'pipe'});
    assert.equal(fs.readFileSync(runs, 'utf8').trim().split('\n').length, 1);      // never read all over again
    git(other, 'pull', '-q', 'origin', 'state');
    assert.equal(fs.readFileSync(path.join(other, 'radar/life.json'), 'utf8').trim(), 'life 1');
    assert.equal(fs.readFileSync(path.join(other, 'radar/top10.json'), 'utf8').trim(), 'after 8');
  } finally { fs.rmSync(dir, {recursive: true, force: true}); }
});
// 30/12/2026: right after the list is recorded, a token that has just entered goes to the owner's Telegram (scripts/radar/notify.py), once, also when
// another robot wrote in the middle; and a Telegram that does not answer never spoils the round.
test('a token that enters is told once, after it is recorded; with Telegram out, the round is recorded all the same', async () => {
  const {spawn} = require('child_process'), http = require('http');
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'nx-tell-')), got = [];
  let up = true;
  const srv = http.createServer((q, r) => { let b = ''; q.on('data', d => b += d).on('end', () => { got.push(JSON.parse(b)); r.statusCode = up ? 200 : 403; r.end('{}'); }); });
  await new Promise(ok => srv.listen(0, '127.0.0.1', ok));
  const run = (cwd, cmd, more = {}) => new Promise((ok, no) => spawn('bash', [SCRIPT, 'state', 'ink', cmd], {cwd, env: {...env, TELEGRAM_API: `http://127.0.0.1:${srv.address().port}`, TELEGRAM_TOKEN: 't', TELEGRAM_CHAT: '1', ...more}, stdio: 'ignore'}).on('close', c => c ? no(Error('exit ' + c)) : ok()));
  try {
    const remote = path.join(dir, 'remote.git'), other = path.join(dir, 'other'), mine = path.join(dir, 'mine'), url = 'file://' + remote, now = 1798600000;
    const list = (at, ...found) => JSON.stringify({at, list: found.map((f, i) => ({token: '0x' + i, sym: '$T' + i, mk: 1, in: f})), rejected: []});
    git(dir, 'init', '-q', '--bare', '-b', 'state', remote);
    git(dir, 'clone', '-q', url, other); git(other, 'checkout', '-q', '-B', 'state');
    fs.mkdirSync(path.join(other, 'radar'));
    fs.writeFileSync(path.join(other, 'radar/ink.json'), list(now, now - 9e4)); git(other, 'add', '.'); git(other, 'commit', '-q', '-m', 'ink'); git(other, 'push', '-q', 'origin', 'state');
    git(dir, 'clone', '-q', '--depth', '1', '-b', 'state', url, mine);
    const step = path.join(dir, 'step.sh');
    fs.writeFileSync(step, `printf '%s' '${list(now + 300, now - 9e4, now + 290)}' > "$STATE/radar/ink.json"\ncd ${other}; unset GIT_DIR\necho x > radar/life.json; git add .; git commit -q -m life; git push -q origin state\n`);
    await run(mine, `bash ${step}`);
    assert.equal(got.length, 1);
    assert.match(got[0].text, /\$T1/);
    await run(mine, `printf '%s' '${list(now + 400, now - 9e4, now + 290)}' > "$STATE/radar/ink.json"`);
    await run(mine, `echo y > "$STATE/radar/life.json"`);
    assert.equal(got.length, 1);                              // the same list again, and a round of another robot: silence
    up = false;
    await run(mine, `printf '%s' '${list(now + 500, now - 9e4, now + 290, now + 490)}' > "$STATE/radar/ink.json"`);
    assert.equal(got.length, 2);
    await run(mine, `printf '%s' '${list(now + 600, now - 9e4, now + 290, now + 490, now + 590)}' > "$STATE/radar/ink.json"`, {TELEGRAM_TOKEN: ''});
    assert.equal(got.length, 2);                              // without the secret nothing is even tried
    git(other, 'pull', '-q', 'origin', 'state');
    assert.equal(JSON.parse(fs.readFileSync(path.join(other, 'radar/ink.json'))).at, now + 600);
  } finally { srv.close(); fs.rmSync(dir, {recursive: true, force: true}); }
});
