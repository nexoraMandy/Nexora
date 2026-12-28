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
