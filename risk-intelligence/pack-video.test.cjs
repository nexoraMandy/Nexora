// The owner's rule for what enters the repository (29/12/2026): new videos compressed to the
// maximum, the 3D reference models in full quality. See scripts/pack_video.py.
const test = require('node:test');
const assert = require('node:assert');
const { spawnSync } = require('node:child_process');
const path = require('node:path');

const root = path.join(__dirname, '..');
const py = (args) => spawnSync('python3', args, { cwd: root, encoding: 'utf8' });

test('every new video of the repository is compressed', () => {
  const r = py(['scripts/pack_video.py', '--check']);
  assert.strictEqual(r.status, 0, `python3 scripts/pack_video.py FILE for each of these:\n${r.stdout}${r.stderr}`);
});

test('what is never compressed: reference models, videos of the site, videos from before the rule', () => {
  const r = py(['-c', `
import sys; sys.path.insert(0, 'scripts')
import json, pack_video as P
old = {'out/a/old.mp4': 10}
print(json.dumps([bool(P.why_not(n, s, old)) for n, s in [
  ('out/mandy-3d/ref/x.mp4', 9), ('out/mandy-kit/x.mov', 9), ('assets/noir/c-x.mp4', 9), ('out/a/old.mp4', 10),
  ('out/mandy-3d/skin.bin', 9), ('../x.mp4', 9),
  ('out/a/old.mp4', 11), ('out/a/new.mp4', 10), ('out/a/new.MOV', 10)]]))`]);
  assert.strictEqual(r.status, 0, r.stderr);
  assert.deepStrictEqual(JSON.parse(r.stdout), [true, true, true, true, true, true, false, false, false]);
});

test('the codec is read where the container names it, not anywhere in the picture', () => {
  const r = py(['-c', `
import sys, tempfile, os, json; sys.path.insert(0, 'scripts')
import pack_video as P
box = lambda c: b'\\0\\0\\0\\x99stsd' + b'\\0' * 7 + b'\\1' + b'\\0\\0\\0\\x80' + c
def says(data):
    f = tempfile.NamedTemporaryFile(delete=False); f.write(data); f.close()
    try: return P.packed(f.name)
    finally: os.unlink(f.name)
print(json.dumps([says(box(b'avc1') + box(b'mp4a') + b'..av01..'), says(box(b'Opus') + box(b'av01')), says(b'\\x1aE..V_AV1..')]))`]);
  assert.strictEqual(r.status, 0, r.stderr);
  assert.deepStrictEqual(JSON.parse(r.stdout), [false, true, true]);
});
