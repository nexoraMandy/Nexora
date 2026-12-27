// 1 · Mandy opens her hand (0–4)   2 · the climbs (4–17)
const READY = [], TOP = ['$PRISM', '$SORI', '$NTR', '$STAFFA', '$TGRD'], TC = {'$PRISM': [120, 150, 255], '$SORI': [255, 110, 150], '$NTR': [255, 140, 70], '$STAFFA': [70, 110, 255], '$TGRD': [255, 130, 50]};
const hud = (t, a = 1) => { txt('NEXORA', 72, 74, 30, {w: 300, ls: .42, a: a * .9}); label('LAST 24 HOURS · TO DEC 26, 9:36 PM ET', 1848, 72, {al: 'right', a: a * .85, z: 17}); };
scene(0, 4.02, t => {
  const on = t < .05 ? .85 : t < .10 ? .35 : t < .16 ? 1 : t < .2 ? .7 : 1, d = inn(t, 3.42, 4.0, 3);                      // the light comes on
  group(() => {
    sky(t, {x: 560, y: 470, k: .34, R: 980}); dust(t); cone(560, 0, 520, .8 * on, LB, 640); halo(560, 520, 760, BL, .55 * on);
    halo(1015, 380, 200 + 90 * hitk(t, .5, 2), LB, .45);
    mandy('present', t + .55, 600, 70 + (1 - out(t, 0, 1.2)) * 14, 1130, {a: 1});
    // five bubbles rise from her palm, one on every half beat, and take their place in the arc
    const PX = 1052, PY = 420; TOP.forEach((s, i) => { const at = 1.0 + i * .25, k = out(t, at, at + .95, 3), j = back(t, at, at + .5); if (t < at) return; const a = -2.62 + i * .56, tx = 1476 + Math.cos(a) * 372, ty = 552 + Math.sin(a) * 336, x = mix(mix(PX, PX + 60, k), tx, k * k * (3 - 2 * k)), y = mix(mix(PY, PY - 190, k), ty, k) + wob(t, i, 7) * k, big = i === 0 ? d : 0, r = mix(8, [70, 62, 56, 52, 50][i], j);
      X.save(); X.globalCompositeOperation = 'lighter'; for (let q = 1; q < 7; q++) { const kk = out(t - q * .02, at, at + .95, 3); if (kk < .97 && k < .999) { const qx = mix(mix(PX, PX + 60, kk), tx, kk * kk * (3 - 2 * kk)), qy = mix(mix(PY, PY - 190, kk), ty, kk); halo(qx, qy, r * 1.3, G, .10 * (1 - q / 7)); } } X.restore();
      if (!big) ball(s, x, y, r, {gl: .5 + hitk(t, at + .5, 4)}); boom(PX, PY, t, at, G, 130); });
  }, {x: 960, y: 540, px: 960, py: 540, s: 1 + d * .35, a: 1 - inn(t, 3.6, 4.0, 2)});
  rise('LAST 24 HOURS', 1440, 560, 40, t, .30, 3.45, {al: 'center', f: 'pm', w: 400, ls: .30, c: GD}); 
  rise('WHAT MANDY', 1440, 706, 142, t, .62, 3.42, {al: 'center', w: 800, ls: .01, st_: .026}); rise('FOUND', 1440, 846, 142, t, .92, 3.42, {al: 'center', w: 800, ls: .01, c: G, st_: .03});
  // the camera goes into the first one
  if (d > 0) { const a = -2.62, tx = 1476 + Math.cos(a) * 372, ty = 552 + Math.sin(a) * 336 + wob(t, 0, 7), e = inn(t, 3.42, 4.02, 4); ball('$PRISM', mix(tx, 960, sm(t, 3.42, 3.95)), mix(ty, 540, sm(t, 3.42, 3.95)), 70 + e * 1500, {gl: .5 * (1 - e)}); X.fillStyle = '#03050d'; alpha(inn(t, 3.8, 4.0, 2)); X.fillRect(0, 0, W, H); }
});
// ---- one climb: the real price, drawn by the token itself
const at_ = (s, u) => { let i = 0; while (i < s.length - 2 && s[i + 1][0] < u) i++; const [a, p] = s[i], [b, q] = s[i + 1]; return mix(p, q, cl((u - a) / (b - a || 1))); };
function climb(sym, t, a, pk, z, nx) {
  const K = tok(sym), s = K.s, im = s.reduce((m, x, i) => x[1] > s[m][1] ? i : m, 0), up = s[im][0], c = TC[sym], x0 = 300, x1 = 1640, lo = Math.log(Math.min(...s.map(x => x[1]))), hi = Math.log(s[im][1]), y0 = 800, y1 = 290, PX = u => mix(x0, x1, u), PY = v => mix(y0, y1, (Math.log(v) - lo) / (hi - lo));
  const u = t < pk ? up * (1 - Math.pow(1 - sg(t, a + .12, pk), 1.7)) : mix(up, 1, sm(t, pk + .22, z - (nx ? .55 : .5))), v = t >= pk && t < pk + .22 ? s[im][1] : at_(s, u), tx = PX(u), ty = PY(v), zoom = mix(1.75, 1, out(t, a, pk + .5, 2)), foc = 1 - sm(t, pk - .4, pk + .6), push = inn(t, z - .24, z, 2), come = out(t, a, a + .4, 3);
  sky(t, {x: 960, y: 420, k: .24, c: mc(BL, c, .45)}); dust(t, .8); 
  group(() => {
    group(() => {
      for (let i = 0; i < 6; i++) { const y = y0 + 40 - i * 110; line(x0 - 800, y, x1 + 800, y, LB, .07, 1); } for (let i = 0; i <= 8; i++) { const x = PX(i / 8); line(x, y1 - 400, x, y0 + 40, LB, .05, 1); }
      line(x0 - 800, PY(1), x1 + 900, PY(1), WH, .28, 1.5, [6, 10]);
      const P = s.filter(q => q[0] <= u); X.save(); X.beginPath(); X.moveTo(PX(s[0][0]), PY(s[0][1])); P.forEach(q => X.lineTo(PX(q[0]), PY(q[1]))); X.lineTo(tx, ty); const path = new Path2D(); path.moveTo(PX(s[0][0]), PY(s[0][1])); P.forEach(q => path.lineTo(PX(q[0]), PY(q[1]))); path.lineTo(tx, ty);
      const f = new Path2D(path); f.lineTo(tx, y0 + 46); f.lineTo(PX(s[0][0]), y0 + 46); f.closePath(); const g = X.createLinearGradient(0, y1, 0, y0 + 46); g.addColorStop(0, rgb(G, .36)); g.addColorStop(1, rgb(G, 0)); X.fillStyle = g; alpha(1); X.fill(f);
      X.lineJoin = 'round'; X.strokeStyle = rgb(G); X.globalCompositeOperation = 'lighter'; alpha(.18); X.lineWidth = 18; X.stroke(path); alpha(.35); X.lineWidth = 9; X.stroke(path); X.globalCompositeOperation = 'source-over'; alpha(1); X.strokeStyle = rgb(mc(G, WH, .35)); X.lineWidth = 4; X.stroke(path); X.restore();
      dot(PX(0), PY(1), 8, WH); txt(money(K.fdv[0]), PX(0) - 22, PY(1) + 9, 26, {f: 'pm', w: 400, c: LB, al: 'right'});
      if (t >= pk) { const px = PX(up), py = PY(s[im][1]), k = out(t, pk, pk + .3); line(px, py + 10, px, y0 + 40, GD, .5 * k, 2, [3, 8]); dot(px, py, 9, GD); txt(money(K.fdv[1]), px, y0 + 76, 26, {f: 'pm', w: 400, c: GD, al: 'center', a: k}); }
      const r = 58 * (1 + .22 * hitk(t, pk, 5)); ball(sym, tx, ty, r, {rot: Math.sin(t * 3) * .05, gl: .7 + hitk(t, pk, 3)}); boom(PX(up), PY(s[im][1]), t, pk, GD, 380); sparks(PX(up), PY(s[im][1]), t, pk, GD, 26, 300, 3);
    }, {x: mix(960, mix(960, 1000, foc), foc) , y: mix(540, 560, foc), s: zoom, px: mix(960, tx, foc), py: mix(540, ty, foc)});
    const V0 = 100 * (v - 1), done = t >= pk; group(() => { txt(sym, 118, 226, 92, {w: 700, c: WH}); }, {x: (1 - come) * -260, a: come});
    const kk = out(t, a + .05, a + .4), J = hitk(t, pk, 7); group(() => { txt(done ? '+' + Math.round(K.peak) + '%' : pct(V0), 0, 0, 230, {w: 800, ls: -.015, c: done ? GD : V0 < 0 ? GY : G, glow: 30 + 40 * J, gc: done ? GD : V0 < 0 ? GY : G}); }, {x: 108, y: 432, s: 1 + .10 * J, a: kk}); 
    done && label('AT ITS PEAK', 122, 486, {c: GD, z: 26, a: out(t, pk + .05, pk + .3)});
    const n = out(t, z - .95, z - .6); n > 0 && group(() => { box(0, -58, 236, 84, 14, {f: [6, 16, 24], fa: .88, s: G, sa_: .6}); txt('NOW', 20, 2, 30, {w: 600, c: WH, ls: .04}); txt('+' + Math.round(K.now) + '%', 218, 6, 56, {w: 800, c: G, al: 'right'}); }, {x: tx - 124, y: ty - 92 + (1 - n) * 20, a: n});
  }, {x: -push * (nx ? 700 : 0), a: 1 - push * .9});
  hud(t, come); }
scene(4, 8, t => climb('$PRISM', t, 4, 5.5, 8, 1)); scene(8, 10.5, t => climb('$SORI', t, 8, 8.75, 10.5, 1)); scene(10.5, 13, t => climb('$NTR', t, 10.5, 11.3, 13, 1));
// ---- the five side by side: how high, and where they are now
scene(13, 17.6, t => { const z = inn(t, 16.95, 17.55, 3); sky(t, {x: 960, y: 620, k: .26}); dust(t); floor(t, 842, .7 * (1 - z));
  group(() => { rise('THE 5 BIGGEST CLIMBS', 960, 176, 96, t, 13.1, 16.85, {al: 'center', w: 800, st_: .014}); label('PRICE INSIDE THE LAST 24 HOURS', 960, 226, {al: 'center', a: out(t, 13.5, 13.8) * (1 - inn(t, 16.8, 17))});
    TOP.forEach((s, i) => { const K = tok(s), at = 13.15 + i * .125, x = 330 + i * 315, hp = 90 + 420 * K.peak / 110, hn = 90 + 420 * K.now / 110, u = back(t, at, at + .7, 1.2), dn = sm(t, 14.55 + i * .06, 15.35 + i * .06), h = mix(hp * u, hn, dn), y = 842 - h, c = TC[s], q = inn(t, 16.9 + i * .03, 17.4 + i * .03, 2);
      group(() => { const g = X.createLinearGradient(0, y, 0, 842); g.addColorStop(0, rgb(G, .75)); g.addColorStop(1, rgb(G, .06)); box(x - 46, y, 92, h, 10, {f: g}); box(x - 46, y, 8, h, 4, {f: [255, 255, 255], fa: .16}); halo(x, 842, 120, G, .3); }, {a: 1 - q});
      const pa = out(t, 14.5 + i * .06, 14.75 + i * .06) * (1 - q); if (pa > 0) { line(x - 74, 842 - hp, x + 74, 842 - hp, GD, pa, 4); txt('+' + Math.round(K.peak) + '%', x, Math.min(842 - hp - 22, y - 80), 62, {w: 800, c: GD, al: 'center', a: pa, glow: 16, gc: GD}); }
      if (pa < 1 && t > at + .3) txt('+' + Math.round(K.peak * cl(u)) + '%', x, y - 80, 62, {w: 800, c: G, al: 'center', a: t < 14.8 + i * .06 ? 1 - pa : 0});
      ball(s, mix(x, 330 + i * 8, z), mix(y, 380, z), mix(56, 7, z) * cl(u + .2), {rot: wob(t, i, .06), gl: .6 + hitk(t, at + .5, 4)}); boom(x, 842 - hp, t, at + .5, G, 150);
      txt(s, x, 902, 44, {w: 700, al: 'center', a: out(t, at, at + .3) * (1 - q)}); const n = out(t, 15.2 + i * .06, 15.5 + i * .06) * (1 - q); txt('NOW +' + Math.round(K.now) + '%', x, 946, 32, {w: 600, al: 'center', c: G, a: n}); });
  }); hud(t, 1 - z); });
