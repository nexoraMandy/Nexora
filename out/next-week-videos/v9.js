// 9 · The inverted pyramid: why last week began at the dev, and why the next days go back to the smart wallets. A magazine being cut: paper, printed bubbles, real pages of the site, no Christmas.
// The facts of 20–36: $HRGL (0x4e25…f086) was #1 of the site's list on Dec 19, 2026 with 17 wallets of the map in it and its dev read as clean; its dev had sent ETH to 3 new wallets 76 min before the launch and one of them sold 19 min after it (data/nexora_dev_cases.json).
const END = 112, B8 = {f: 'B8'};
const full = (b0, b1, f) => scene(b0, b1, MG.desk, p => { const x = layer(p); return async b => { x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.wipe(); await f(x, b); printed(x, b); }; });
const cam = (x, b, a, z, s0, s1, X = 960, Y = 540) => { const s = mix(s0, s1, sg(b, a, z)); x.translate(X, Y); x.scale(s, s); x.translate(-X, -Y); };
const shake = (x, b, at, a = 14) => { const u = b - at; if (u < 0 || u > 1.2) return; const e = a * Math.exp(-u * 5); x.translate(Math.sin(u * 46) * e, Math.cos(u * 39) * e * .8); };

// ======== the cover, as a picture that can be cut
async function cover(x, b, o = {}) { page(x, MG.cob, {g: [1330, 420, 1200, '#5d7bff'], rays: [1330, 560, 'rgba(6,10,60,.16)'], h: [['#0a1450', 1200, 380, -160, 1150, .92, 17]]});
  const nx = [...'NEXORA'], zz = 430; cutWord(x, 'NEXORA', 960, 402, zz, MG.ice, i => 1, {f: 'B7', al: 'center', sp: .085, tilt: .012, seed: 12});
  await her(x, 'thinking', b, -20, 1400, 742, 1580, {r: .012, bd: 12});
  typed(x, 'THE WALLET ISSUE', 96, 500, 34, b, -9, {cps: 60, r: -.012}); typed(x, 'DEC 2026', 482, 505, 34, b, -9, {cps: 60, bg: MG.warm, ct: MG.ink, r: .015});
  block(x, 'WHY WE', 92, 655, 128, b, -9, {bg: MG.ice, r: -.022, seed: 3}); block(x, 'THE PYRAMID', 92, 965, 138, b, -9, {bg: MG.navy, c: MG.ice, r: -.010, seed: 5});
  const fw = inkW('FLIPPED', 158, B8) + 158 * .44, fk = Math.PI * (1 - Math.min(1.04, spr(b, 2, 1.3, .7))); x.save(); x.translate(92 + fw / 2, 806 - 79 + 16); x.rotate(b < 2 ? Math.PI : fk); x.translate(-92 - fw / 2, -806 + 79 - 16); block(x, 'FLIPPED', 92, 806, 158, b, -9, {bg: MG.warm, r: .014, seed: 8}); x.restore();
  // a small pyramid that will not stay up, and the price: the contract
  const t = b > 2 ? Math.PI * Math.min(1.05, spr(b, 2, 1.3, .7)) : 0; x.save(); x.translate(760, 730); x.rotate(t); piece(x, c => { c.moveTo(0, -70); c.lineTo(78, 62); c.lineTo(-78, 62); c.closePath(); }, MG.acid, {sh: 12, box: [-80, -72, 160, 136]}); x.restore();
  const k = land(b, 3.5); if (k > .01) { x.save(); x.translate(1712, 955 + 240 * (1 - k)); x.rotate(.03); piece(x, quad(-140, -80, 280, 158, 4, 3), '#fff', {sh: 14, box: [-140, -80, 280, 158]}); x.fillStyle = '#0a0d1c'; let X = -118; for (let i = 0; i < 44; i++) { const w = 1.6 + 5 * hash(i * 3.3) ** 2; if (i % 2 === 0) x.fillRect(X, -62, w, 92); X += w + 1.1; if (X > 116) break; } inkText(x, '$NEXORA 0xe3dc…7fd6', 0, 58, 19, {f: 'P4', al: 'center', c: '#0a0d1c', ls: 0}); x.restore(); } }
full(0, 10, async (x, b) => { const cut = b >= 7.9; if (!cut) { x.save(); cam(x, b, 0, 8, 1.0, 1.035, 1100, 500); shake(x, b, 2.45, 12); await cover(x, b); x.restore(); }
  const e = sg(b, 6.1, 7.9), X = mix(-260, 2130, e), Y = 560 + Math.sin(e * 5) * 6;
  if (!cut && e > 0) { x.save(); x.strokeStyle = 'rgba(4,7,26,.85)'; x.lineWidth = 4; x.beginPath(); x.moveTo(-10, 560); x.lineTo(X, 560); x.stroke(); x.restore(); }
  if (cut) { const u = inn(b, 7.9, 9.9, 2), d = u * 1500; await start(x, b); for (const s of [-1, 1]) { x.save(); x.translate(0, s * d * .55 + s * 6); x.translate(960, 560); x.rotate(s * -.16 * u); x.translate(-960, -560); x.save(); x.shadowColor = 'rgba(0,0,20,.6)'; x.shadowBlur = 40; x.beginPath(); if (s < 0) { x.moveTo(-60, -60); x.lineTo(1980, -60); x.lineTo(1980, 560); x.lineTo(-60, 560); } else { x.moveTo(-60, 560); x.lineTo(1980, 560); x.lineTo(1980, 1140); x.lineTo(-60, 1140); } x.closePath(); x.fillStyle = '#f4f6fd'; x.fill(); x.shadowColor = 'transparent'; x.clip(); cam(x, 8, 0, 8, 1, 1.035, 1100, 500); await cover(x, 7.9); x.restore(); x.restore(); } }
  if (e > 0 && e < 1) scissors(x, X, Y, 1.45, .5 + .5 * Math.sin(b * TAU * 2), 0); });

// ======== 8 · how everybody does it: from the wallets up
const K3 = (b, t) => t.map((a, i) => b < a ? 0 : pop(b, a, .8, .7));
async function start(x, b) { page(x, MG.ice, {h: [['#c3cdf0', 700, 300, 2050, 1180, .8, 16]], fold: 900}); folio(x, 'HOW IT BEGAN', 'P. 08'); x.save(); cam(x, b, 8, 20, 1, 1.03, 1330, 620); shake(x, b, 10, 8); shake(x, b, 12.5, 7); shake(x, b, 15, 6);
  pyramid(x, 1330, 640, 800, {k: K3(b, [10, 12.5, 15]), from: [[0, 700], [900, -40], [0, -800]], bk: (i, q) => pop(b, [10.5, 13, 15.4][i] + q * .11, .7, .8)});
  head(x, 'FIRST,', 84, 262, 168, MG.ink, b, 10); block(x, 'THE WALLETS.', 84, 420, 150, b, 10.6, {bg: MG.cob, c: '#fff', r: -.015}); typed(x, 'Who is buying?', 90, 500, 36, b, 11.2, {cps: 30, bg: MG.ink});
  head(x, 'THEN,', 84, 652, 110, MG.ink, b, 12.5); block(x, 'THE TOKENS.', 338, 655, 100, b, 12.9, {bg: MG.navy, c: '#fff', r: .012}); typed(x, 'What do they buy?', 90, 728, 36, b, 13.4, {cps: 30});
  head(x, 'THE DEV?', 84, 880, 110, MG.ink, b, 15); block(x, 'LAST.', 492, 883, 100, b, 16, {bg: MG.gold, c: MG.ink, r: -.03}); typed(x, 'Sometimes never.', 90, 956, 36, b, 16.6, {cps: 30}); x.restore(); }
full(10, 20, start);

// ======== 20 · the token that changed the plan
const WX = [...Array(17)].map((_, i) => { const a = -Math.PI / 2 + i / 17 * TAU + .1, r = i % 2 ? 372 : 268; return [Math.cos(a) * r * 1.08, Math.sin(a) * r * .94, i % 3 ? 44 : 50]; });
full(20, 36, async (x, b) => { const up = 780 * sm(b, 28, 29.1), t = b >= 28;
  if (t) { // what was under it
    page(x, MG.navy, {g: [1310, 620, 1000, '#2340d8'], h: [['#050a28', 1310, 300, 100, 1300, .9, 17]]}); x.save(); cam(x, b, 28, 36, 1, 1.03, 1310, 640); shake(x, b, 33, 16);
    const D = [1310, 905], Q = [[960, 560], [1310, 520], [1660, 560]], TK = [1310, 215]; Q.forEach((q, i) => { thread(x, [D[0], D[1] - 60], [q[0], q[1] + 50], sm(b, 30 + i * .5, 30.6 + i * .5), 6, MG.gold); });
    Q.forEach((q, i) => { const sold = i === 0 && b >= 33; b > 31.4 && thread(x, [q[0], q[1] - 55], [TK[0] + (i - 1) * 74, TK[1] + 84], sm(b, 31.4 + i * .15, 32 + i * .15), 4, sold ? MG.red : MG.cob3); });
    bub(x, TK[0], TK[1], 104, 'tok', {s: pop(b, 28.5), t: '$HRGL', tz: .40}); bub(x, ...D, 84, 'dev', {s: pop(b, 29.4), t: 'DEV', tz: .52, tc: '#fff'});
    Q.forEach((q, i) => bub(x, ...q, 62, i === 0 && b >= 33 ? 'red' : 'side', {s: pop(b, 30.5 + i * .5) * (i === 0 && b >= 33 ? 1 + .25 * Math.exp(-(b - 33) * 3) : 1)}));
    b < 33 && Q.forEach((q, i) => typed(x, ['NEW WALLET', 'NEW WALLET', 'NEW WALLET'][i], q[0], q[1] + 116, 24, b, 30.8 + i * .5, {al: 'center', cps: 40, r: jag(i, 2) * .02}));
    rubber(x, 'SOLD', Q[0][0] - 8, Q[0][1] + 6, 118, '#ff4a5e', b, 33, -.16);
    typed(x, '$HRGL · ROBINHOOD CHAIN · DEC 18', 90, 150, 28, b, 28.8, {cps: 60}); head(x, 'LOOK', 84, 320, 190, MG.ice, b, 28.8); head(x, 'UNDER IT.', 84, 478, 170, MG.warm, b, 29.3);
    block(x, '76 MIN BEFORE LAUNCH', 88, 610, 62, b, 30.4, {bg: MG.ice, r: -.012}); typed(x, 'The dev funds 3 new wallets.', 90, 684, 33, b, 30.9, {cps: 40}); block(x, '19 MIN AFTER LAUNCH', 88, 806, 62, b, 33, {bg: MG.red, c: '#fff', r: .012}); typed(x, 'One of them has already sold.', 90, 880, 33, b, 33.3, {cps: 48}); typed(x, 'The wallets alone did not show it.', 90, 976, 36, b, 34.2, {cps: 48, bg: MG.warm, ct: MG.ink, r: -.008}); x.restore(); }
  if (up < 1500) { x.save(); if (t) { const Y = 1080 - up * 1.5; x.beginPath(); x.moveTo(-40, -40); x.lineTo(1960, -40); tearLine(x, 1960, Y - 40, -40, Y + 40, 3.3, 24); x.closePath(); x.save(); x.shadowColor = 'rgba(0,0,20,.7)'; x.shadowBlur = 50; x.shadowOffsetY = 18; x.fillStyle = '#fbfcff'; x.fill(); x.restore(); x.beginPath(); x.moveTo(-40, -40); x.lineTo(1960, -40); tearLine(x, 1960, Y - 58, -40, Y + 22, 3.9, 24); x.closePath(); x.clip(); x.translate(0, -up * .5); }
    if (1080 - up * 1.5 > -80) { page(x, MG.ice, {h: [['#bcc8f0', 1000, 420, 1960, 1250, .8, 16]], fold: 860}); folio(x, 'THE TOKEN THAT CHANGED THE PLAN', 'P. 19'); x.save(); cam(x, b, 20, 28, 1, 1.03, 1330, 580); shake(x, b, 26, 12);
      const T = [1340, 590]; WX.forEach(([dx, dy], i) => { const a = 21.6 + i * .2; b > a && thread(x, [T[0] + dx * .92, T[1] + dy * .92], [T[0] + dx * .36, T[1] + dy * .36], land(b, a), 2, 'rgba(36,69,255,.75)'); }); WX.forEach(([dx, dy, r], i) => bub(x, T[0] + dx, T[1] + dy, r, 'rob', {s: pop(b, 21.6 + i * .2, .7, .8)}));
      bub(x, ...T, 132, 'tok', {s: pop(b, 20.4), t: '$HRGL', tz: .40});
      typed(x, 'DECEMBER 19, 2026', 90, 182, 30, b, 20.2, {cps: 50}); head(x, 'OUR #1', 84, 368, 214, MG.ink, b, 20.5); head(x, 'TOKEN.', 84, 550, 190, MG.cob, b, 21);
      const n = Math.max(0, Math.min(17, Math.floor((b - 21.6) / .2 + 1e-6) + 1)); if (b > 21.6) { const w = block(x, String(n), 88, 744, 170, b, 21.6, {bg: MG.grn, c: MG.ink, r: -.03, px: .4}); inkText(x, 'OF OUR SMART WALLETS', 330, 668, 62, {f: 'B7', c: MG.ink, a: land(b, 21.9)}); inkText(x, 'HAD BOUGHT IT.', 330, 738, 62, {f: 'B7', c: MG.ink, a: land(b, 22.3)}); }
      b > 25.6 && typed(x, 'And the dev?', 90, 850, 36, b, 25.2, {cps: 40}); rubber(x, 'CLEAN', 590, 868, 116, '#0f9a5a', b, 26, -.07); x.restore(); } x.restore(); } });

// ======== 36 · the wrong end
full(36, 40, async (x, b) => { x.save(); cam(x, b, 36, 40, 1.0, 1.05); page(x, MG.warm, {rays: [960, 540, 'rgba(242,170,90,.42)'], h: [['#e79a4a', 960, 500, -100, 1250, .55, 16]]}); shake(x, b, 36, 9); shake(x, b, 38, 14);
  head(x, 'WE WERE READING', 960, 330, 190, MG.ink, b, 36, {al: 'center', st: .02}); head(x, 'THE PYRAMID', 960, 520, 190, MG.ink, b, 36.9, {al: 'center', st: .02});
  // the last words, as they would be cut by somebody in a hurry
  const s = 'FROM THE WRONG END', z = 150, bg = [MG.cob, MG.ice, MG.navy, MG.red, '#fff', MG.grn], fg = ['#fff', MG.ink, MG.warm, '#fff', MG.cob, MG.ink]; let W = 0; const cw = [...s].map(c => { const w = c === ' ' ? 34 : inkW(c, z, B8) + 26; W += w + 5; return w; }); let X = 960 - W / 2; [...s].forEach((c, i) => { if (c !== ' ') { const at = 38 + i * .045, k = pop(b, at, .6, .8); if (b > at) { const j = (i * 5 + 2) % 6, zz = z * (1 + jag(5, i) * .10); x.save(); x.translate(X + cw[i] / 2, 740 + jag(8, i) * 14); x.rotate(jag(3, i) * .09 + (1 - k) * .6); x.scale(k, k); piece(x, quad(-cw[i] / 2, -84, cw[i], 160, i + 2, 5), bg[j], {sh: 11, box: [-cw[i] / 2, -84, cw[i], 160]}); inkText(x, c, 0, zz * .33, zz, {f: 'B8', al: 'center', c: fg[j]}); x.restore(); } } X += cw[i] + 5; }); x.restore(); });

// ======== 40 · so it is turned upside down
full(40, 52, async (x, b) => { const f = 44, R = u => u < f ? -.05 * sm(u, 43, 44) * 1 : Math.PI * (u >= f + 1.6 ? 1 : spr(u, f, 1.5, .62)) - .05 * (1 - sg(u, f, f + .3)), q = b >= f, n = b > f - .05 && b < f + .75 ? 7 : 1; x.save(); cam(x, b, 40, 52, 1, 1.03, 1400, 600); shake(x, b, 44.55, 20); shake(x, b, 49, 12);
  page(x, MG.cob, {g: [1330, 560, 1100, '#6a86ff'], rays: [1410, 590, 'rgba(6,10,60,.15)'], h: [['#0a1450', 1410, 400, -100, 1150, .85, 17]]}); folio(x, 'SO WE TURNED IT', 'P. 20', MG.ice, .8);
  // the ground it stands on
  if (q) { x.save(); x.globalAlpha = sm(b, 44.8, 45.6); const g = x.createRadialGradient(1410, 1036, 0, 1410, 1036, 260); g.addColorStop(0, 'rgba(4,7,40,.62)'); g.addColorStop(1, 'rgba(4,7,40,0)'); x.fillStyle = g; x.save(); x.translate(1410, 1036); x.scale(1, .11); x.translate(-1410, -1036); x.fillRect(1080, 700, 660, 660); x.restore(); x.restore(); }
  await smear(x, n, async (c, s) => { const u = b + s * (1 / 30) * 1.4, r = R(u), lab = [0, 1, 2].map(i => b > 46.4 + i * .4 ? -Math.PI * Math.min(1.06, pop(b, 46.4 + i * .4, .7, .7)) : 0), sway = b > 46 ? .012 * Math.sin((b - 46) * 1.1) * sm(b, 46, 47) : 0; if (n > 1) { c.save(); cam(c, b, 40, 52, 1, 1.03, 1400, 600); } pyramid(c, 1410, mix(650, 585, sm(b, 44, 45.4)), 740, {k: K3(b, [40, 40.12, 40.24]), from: [[0, 500], [700, 0], [0, -500]], rot: r + sway, lab, lit: [1, 1, 1]}); if (n > 1) c.restore(); });
  const a = 1 - sg(b, 47.6, 47.9); if (a > 0) { x.save(); x.globalAlpha = a; head(x, 'SO WE', 84, 330, 200, MG.ice, b, 40.4); head(x, 'TURNED IT', 84, 520, 200, MG.ice, b, 41); const k = Math.PI * (b >= 44 ? Math.min(1.05, spr(b, 44, 1.2, .7)) : 0); x.save(); const w = inkW('UPSIDE DOWN.', 158, B8) + 62; x.translate(84 + w / 2, 668); x.rotate(Math.PI + k); if (b > 42) { const e = pop(b, 42, .7, .7); x.scale(e, e); piece(x, quad(-w / 2, -84, w, 168, 6, 5), MG.warm, {sh: 14, box: [-w / 2, -84, w, 168], g: .34}); inkText(x, 'UPSIDE DOWN.', 0, 56, 158, {f: 'B8', al: 'center', c: MG.ink}); } x.restore(); x.restore(); }
  if (b > 47.8) { head(x, 'NOW IT ALL', 84, 330, 180, MG.ice, b, 48); head(x, 'STANDS ON', 84, 505, 180, MG.ice, b, 48.4); block(x, 'ONE WALLET.', 84, 690, 170, b, 49, {bg: MG.warm, r: -.016}); typed(x, 'If the dev moves, everything moves.', 90, 800, 37, b, 49.9, {cps: 34}); pen(x, ring(1410, 938, 128, 116, 2), sm(b, 49.4, 50.6), 14); } x.restore(); });

// ======== 52 · last week, first half: the dev · 64 · second half: the tokens
full(52, 64, async (x, b) => { page(x, MG.ice, {h: [['#c3cdf0', 500, 900, 2100, -100, .8, 16]], fold: 700}); folio(x, 'LAST WEEK · STEP ONE', 'P. 21'); x.save(); cam(x, b, 52, 64, 1, 1.035, 1200, 560); shake(x, b, 52, 8);
  const i = Math.max(0, Math.min(191, Math.round(30 + (b - 52) * 13.4))); await clipping(x, 'dev', i, [92, 27, 890, 845], 800, 118, 900, 854, b, 52.2, {r: .018, seed: 5, dx: 500, dy: 60, tapes: [[70, -6, 190, -.10], [820, 0, 180, .08, 'rgba(79,109,255,.55)']]});
  head(x, 'FIRST,', 84, 268, 190, MG.ink, b, 52); block(x, 'THE DEV.', 84, 462, 200, b, 52.6, {bg: MG.gold, r: -.018});
  [['WHO PAID FOR THE LAUNCH', 55], ['WHERE THE TOKENS WENT', 57], ['EVERY WALLET IT FUNDED', 59]].forEach(([s, a], j) => { block(x, s, 88, 610 + j * 104, 62, b, a, {bg: j === 2 ? MG.cob : MG.ink, c: '#fff', f: 'B7', r: [.008, -.010, .006][j], seed: j + 4}); });
  typed(x, 'Sold even once? Out for good.', 90, 920, 35, b, 60.6, {cps: 36, bg: MG.red, ct: '#fff'}); sticker(x, 1738, 900, 142, [0, 0, 1], pop(b, 53.4)); pen(x, ring(1252, 636, 100, 96, 1), sm(b, 58.8, 59.8), 12); x.restore(); });
full(64, 76, async (x, b) => { page(x, MG.navy, {g: [1250, 480, 1100, '#2a49ea'], h: [['#050a28', 1200, 200, 0, 1250, .9, 17]]}); folio(x, 'LAST WEEK · STEP TWO', 'P. 23', MG.ice, .75); x.save(); cam(x, b, 64, 76, 1, 1.035, 1200, 560); shake(x, b, 64, 8);
  await clipping(x, 'top', Math.max(0, Math.min(89, Math.round((b - 64) * 8))), [362, 70, 548, 610], 900, 118, 750, 835, b, 64.2, {r: -.016, seed: 8, dx: 500, dy: 60, tapes: [[90, -4, 190, .08, 'rgba(79,109,255,.6)'], [760, 4, 180, -.09]]});
  head(x, 'THEN,', 84, 268, 190, MG.ice, b, 64); block(x, 'THE TOKENS.', 84, 462, 178, b, 64.6, {bg: MG.cob2, c: '#fff', r: .014});
  [['EMPTY POOL', 67], ['PROJECT VANISHED', 68.5], ['A DAY WITHOUT A BUY', 70]].forEach(([s, a], j) => { const w = block(x, s, 88, 610 + j * 104, 62, b, a - .5, {bg: MG.ice, f: 'B7', r: [-.010, .008, -.006][j], seed: j + 11}); b > a - .6 && rubber(x, j === 2 ? 'ON WATCH' : 'OUT', 88 + w + (j === 2 ? 134 : 78), 592 + j * 104, 58, j === 2 ? '#ffb43b' : '#ff4a5e', b, a + .2, [-.10, .07, -.05][j]); });
  typed(x, 'The list is read again all day.', 90, 920, 35, b, 72, {cps: 36, bg: MG.warm, ct: MG.ink}); sticker(x, 1738, 900, 142, [0, 1, 1], pop(b, 65.4)); x.restore(); });

const PILE = [[11, 0], [10, 1], [7, 2]].flatMap(([n, row]) => [...Array(n)].map((_, i) => [i - (n - 1) / 2, row, hash(i * 5.3 + row)]).sort((a, z) => a[2] - z[2]));
// ======== 76 · the ground holds: back to the smart wallets
full(76, 84, async (x, b) => { const g = b >= 78 ? 1 : 0; x.save(); cam(x, b, 76, 84, 1, 1.03, 1390, 480); shake(x, b, 78, 18); page(x, MG.cob, {g: [1330, 420, 1200, '#6a86ff'], rays: [1390, 600, 'rgba(6,10,60,.15)'], h: [['#0a1450', 1390, 300, -100, 1150, .85, 17]]}); folio(x, 'NEXT', 'P. 24', MG.ice, .8);
  pyramid(x, 1390, 640, 672, {rot: Math.PI, lab: [Math.PI, Math.PI, Math.PI], lit: [g, 1, 1], bk: (i, q) => i ? 1 : g ? pop(b, 78 + q * .1, .7, .8) : .001});
  const top = 640 - 672 * .4 - 4, r0 = 36; PILE.forEach(([X, row], i) => { const a = 78.6 + i * .105, u = (b - a) / 1.1; if (u <= 0) return; const y1 = top - r0 - row * r0 * 1.76, h = Math.min(1, u / .62), Y = u < .62 ? mix(-90, y1, h * h) : y1 - 46 * Math.max(0, Math.sin((u - .62) / .38 * Math.PI)) * (u < 1 ? 1 : 0); bub(x, 1390 + X * r0 * 2.06, Y, r0, i % 7 === 3 ? 'base' : 'rob', {r: jag(5, i) * .3 * (1 - Math.min(1, u))}); });
  const a = 1 - sg(b, 77.7, 77.95); if (a > 0) { x.save(); x.globalAlpha = a; head(x, 'NOW', 84, 380, 220, MG.ice, b, 76); head(x, 'THE GROUND', 84, 575, 172, MG.ice, b, 76.4); head(x, 'HOLDS.', 84, 775, 220, MG.warm, b, 76.9); x.restore(); }
  if (b > 77.95) { head(x, 'BACK TO', 84, 330, 210, MG.ice, b, 78); head(x, 'THE', 84, 510, 190, MG.ice, b, 78.5); block(x, 'SMART', 84, 712, 200, b, 79, {bg: MG.grn, r: -.018}); block(x, 'WALLETS.', 84, 920, 200, b, 79.6, {bg: MG.warm, r: .012}); } x.restore(); });

// ======== 84 · the next days
full(84, 100, async (x, b) => { page(x, MG.ice, {h: [['#c3cdf0', 900, 200, 1900, 1250, .85, 16]], fold: 960}); folio(x, 'THE NEXT DAYS', 'P. 25'); x.save(); cam(x, b, 84, 100, 1, 1.04, 1150, 600); shake(x, b, 84, 8); shake(x, b, 88, 8); shake(x, b, 92, 8);
  await clipping(x, 'sty', Math.max(0, Math.min(56, Math.round((b - 84) * 12))), [370, 120, 620, 510], 850, 150, 620, 510, b, 84.6, {r: -.030, seed: 2, dx: -200, dy: 300, tapes: [[90, 0, 170, -.12]]});
  await clipping(x, 'sty', Math.max(62, Math.min(161, Math.round(62 + (b - 88) * 12))), [370, 120, 620, 510], 1236, 330, 600, 494, b, 88, {r: .034, seed: 9, dx: 500, dy: 80, tapes: [[560, 0, 170, .10, 'rgba(79,109,255,.55)']]});
  await clipping(x, 'tok8', 145, [462, 378, 416, 356], 850, 596, 478, 409, b, 92, {r: -.022, seed: 6, dx: -100, dy: 500}); await clipping(x, 'tok8', 145, [364, 197, 306, 46], 814, 548, 600, 90, b, 92.6, {r: .012, seed: 3, dx: 300, dy: 100, bd: 10, tapes: [[300, -4, 170, .03]]});
  head(x, 'ALL EYES', 84, 276, 190, MG.ink, b, 84); block(x, 'ON THEM.', 84, 458, 190, b, 84.6, {bg: MG.grn, r: -.016});
  block(x, '164', 88, 640, 128, b, 85.6, {bg: '#fff', r: -.02, seed: 4}); pen(x, stroke2(78, 612, 330, 588, 10), sm(b, 86.6, 87), 16, MG.red); block(x, '68', 366, 640, 128, b, 87, {bg: MG.grn, r: .03, seed: 6}); b > 87.2 && inkText(x, 'WALLETS', 566, 634, 68, {f: 'B7', c: MG.ink, a: land(b, 87.2)});
  [['Stronger records.', 87.6], ['How long they stay.', 89], ['Who is still in.', 93]].forEach(([s, a], j) => typed(x, s, 90, [724, 800, 876][j], 40, b, a, {cps: 34, bg: [MG.ink, MG.cob, MG.ink][j], ct: '#fff', r: [-.006, .006, -.004][j]}));
  b > 95.4 && block(x, 'STEP ONE IS ALREADY LIVE', 84, 982, 60, b, 95.6, {bg: MG.warm, f: 'B7', r: -.008}); x.restore(); });

// ======== 100 · the next cover
full(100, END, async (x, b) => { x.save(); cam(x, b, 100, END, 1, 1.03, 1100, 500); shake(x, b, 100, 9); page(x, MG.navy, {g: [1400, 460, 1200, '#2a49ea'], rays: [1400, 560, 'rgba(90,120,255,.10)'], h: [['#04081f', 1300, 300, -160, 1150, .95, 17]]});
  cutWord(x, 'NEXORA', 960, 402, 430, MG.ice, i => land(b, 100 + i * .05, .4), {f: 'B7', al: 'center', sp: .085, tilt: .012, seed: 12});
  const e = out(b, 100.5, 101.5, 4); for (const [X, Y, r, k, a] of [[1010, 560, 60, 'rob', 102], [1828, 500, 50, 'base', 102.3], [1840, 800, 74, 'rob', 102.6], [985, 800, 40, 'rob', 102.9], [1085, 930, 54, 'rob', 103.2]]) bub(x, X, Y + 6 * Math.sin(b * .9 + X), r, k, {s: pop(b, a)});
  await her(x, 'wave', b, 100, 1430, 660 + 700 * (1 - e), 1260, {r: .01, bd: 11});
  typed(x, 'NEXT ISSUE', 96, 500, 36, b, 101.6, {cps: 40, bg: MG.warm, ct: MG.ink, r: -.012}); block(x, 'SMART', 92, 672, 170, b, 102, {bg: MG.grn, r: -.018}); block(x, 'WALLETS', 92, 848, 170, b, 103, {bg: MG.ice, r: .012});
  typed(x, 'nexorapons.app', 96, 942, 36, b, 104.4, {cps: 30}); typed(x, '@nexora_Pons', 506, 942, 36, b, 105.2, {cps: 30, bg: MG.cob, ct: '#fff'}); inkText(x, 'Being on the map is not a signal to buy. Not financial advice.', 98, 1024, 22, {f: 'P4', c: MG.ice2, a: sm(b, 106, 107)}); x.restore(); x.save(); x.globalAlpha = sm(b, END - 1.7, END - .1); x.fillStyle = '#000'; x.fillRect(0, 0, 1920, 1080); x.restore(); });
magReady();
