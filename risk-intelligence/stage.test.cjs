// the stage in 3D (scripts/stage3d.py): she stands on the floor, and every pose has a shadow of its own
const test = require('node:test'), assert = require('node:assert'), fs = require('node:fs'), path = require('node:path');
const root = path.join(__dirname, '..'), read = f => fs.readFileSync(path.join(root, f), 'utf8');
const cfg = JSON.parse(read('data/stage3d.json')), js = read('scripts/stage3d.js'), css = read('scripts/stage3d.css'), html = read('index.html');
const poses = ['wave', 'present', 'count', 'point', 'arms_crossed', 'finger_up', 'invite', 'idle'];

test('every pose of hers has its own shadow, and the files are there', () => {
  assert.deepEqual(Object.keys(cfg.p).sort(), [...poses].sort());
  assert.equal(new Set(poses.map(p => cfg.p[p].av)).size, poses.length);
  let n = 0;
  for (const o of [cfg.w, cfg.d, ...Object.values(cfg.p)]) for (const f of [o.av, o.webp]) { assert.ok(fs.existsSync(root + f), f); if (f === o.av) n += fs.statSync(root + f).size; }
  assert.ok(n < 400e3, 'the stage weighs ' + n);
  // a video for a pose that has no shadow would stand on the shadow of another
  for (const p of Object.keys(JSON.parse(read('data/mandy_loops.json')).loops)) if (['thinking', 'listening'].indexOf(p) < 0) assert.ok(cfg.p[p], 'no shadow for the video ' + p);
});
test('nothing lifts her feet: she breathes from the floor up and a new pose does not hop', () => {
  const k = /@keyframes nxs3b \{([^}]*\}[^}]*)\}/.exec(css)[1];
  assert.match(k, /scaleY/); assert.doesNotMatch(k, /translate/);
  assert.match(css, /img\.hop \{ animation: none; \}/);
  assert.match(css, /transform-origin: 45% 98\.5%/);
});
test('the mouse moves her and the stage together', () => {
  if (!html.includes('/*nx-s3*/')) return;                                    // key off
  assert.match(html, /Et\.style\.transform=`translate3d\(\$\{\(10\*gt\)[^`]*`,self\.nxS3P&&nxS3P\(10\*gt,4\*wt\)/);
  assert.match(js, /x \* zz/);
});
test('the phone keeps the background of before: nothing of the stage is asked for there', () => {
  assert.match(js, /desk = !dead && innerWidth > 860/);
  assert.doesNotMatch(html.replace(/<script[\s\S]*?<\/script>/g, ''), /assets\/stage/);
});
test('without the picture, the drawn background of before comes back', () => {
  assert.match(js, /if \(!r\[1\]\) \{ dead = 1; dispatchEvent\(new Event\("resize"\)\); return; \}/);
  assert.match(read('scripts/bgstage.py') + html, /self\.nxS3&&nxS3\.fit\(\)/);
});
