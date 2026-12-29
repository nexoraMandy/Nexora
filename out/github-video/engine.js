// Motor da aula: tudo e funcao do tempo (__frame(t)), entao os pedacos podem ser gravados em paralelo e o quadro que nao mudou e reaproveitado.
const W = 1920, H = 1080, SH = 960;                                    // palco de 960 + faixa da legenda
const C = {ink: '#1d2433', soft: '#5d6679', paper: '#fbf8f1', blue: '#2563eb', green: '#17915a', red: '#d63a2b', gold: '#dd9a13', violet: '#7a4fd0', sky: '#cfe0ff', mint: '#cdeedd', rose: '#ffd9d3', sun: '#ffe9b5', lilac: '#e4d9fb', gray: '#e6e8ee'};
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, lerp = (a, b, k) => a + (b - a) * k;
const io = k => k < .5 ? 4 * k * k * k : 1 - (-2 * k + 2) ** 3 / 2, out3 = k => 1 - (1 - k) ** 3, back = k => { const c = 1.6; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2; };
const pr = (t, a, d) => clamp((t - a) / d);
let CH = 0; const VAL = new WeakMap();
function put(el, k, v) { let m = VAL.get(el); if (!m) VAL.set(el, m = {}); if (m[k] === v) return; m[k] = v; CH++; if (k === 'text') el.textContent = v; else if (k[0] === '@') el.setAttribute(k.slice(1), v); else el.style[k] = v; }
const el = (tag, css, par, html) => { const e = document.createElement(tag); if (css) e.style.cssText = css; if (html != null) e.innerHTML = html; if (par) par.appendChild(e); return e; };
const NS = 'http://www.w3.org/2000/svg', svg = (tag, at, par) => { const e = document.createElementNS(NS, tag); for (const k in at || {}) e.setAttribute(k, at[k]); if (par) par.appendChild(e); return e; };
const GEN = rough.generator(); let SEED = 3;
const SC = [];

class Scene {
  constructor(a, b, o = {}) { this.a = a; this.b = b; this.an = []; this.el = el('div', `position:absolute;inset:0;width:${W}px;height:${SH}px;overflow:hidden;background:${o.bg || C.paper};display:none`, STAGE); if (!o.bg) this.el.classList.add('dots');
    this.cam = el('div', 'position:absolute;inset:0;transform-origin:0 0', this.el); this.svg = svg('svg', {width: W, height: SH, viewBox: `0 0 ${W} ${SH}`, style: 'position:absolute;inset:0;overflow:visible'}, this.cam); this.top = el('div', 'position:absolute;inset:0', this.el); SC.push(this); }
  at(f) { this.an.push(f); return this; }
  // desenho a mao que se desenha sozinho
  draw(shape, args, o = {}, t0 = this.a, d = .6, par = this.svg) {
    const g = svg('g', {}, par), dr = GEN[shape](...args, {seed: o.seed || (SEED += 7), roughness: o.r ?? 1.5, bowing: 1.2, stroke: o.c || C.ink, strokeWidth: o.w || 4, fill: o.f, fillStyle: o.fs || 'solid', hachureGap: o.gap || 11, fillWeight: o.fw || 3, hachureAngle: o.ang ?? -41, disableMultiStroke: !!o.one, preserveVertices: true});
    const fills = [], lines = []; let len = 0;                          // cada risco e um caminho so dele, um depois do outro, como a mao faz
    for (const p of GEN.toPaths(dr)) { if (p.fill && p.fill !== 'none') { fills.push(svg('path', {d: p.d, fill: p.fill, stroke: 'none'}, g)); continue; } if (p.stroke === 'none') continue;
      for (const q of p.d.split(/(?=M)/)) { if (!q.trim()) continue; const x = svg('path', {d: q, fill: 'none', stroke: p.stroke, 'stroke-width': p.strokeWidth, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', pathLength: 1}, g); x.style.strokeDasharray = '1.02'; const l = x.getTotalLength() + 6; lines.push([x, len, l]); len += l; } }
    this.an.push(t => { const k = pr(t, t0, d); put(g, 'visibility', k > 0 ? 'visible' : 'hidden'); if (k <= 0) return; const at = k * len; for (const x of fills) put(x, 'opacity', String(+(clamp((lines.length ? k * 1.8 - .8 : k)) * (o.fo ?? 1)).toFixed(3)));
      for (const [x, a, l] of lines) { const q = clamp((at - a) / l); put(x, 'strokeDashoffset', String(+(1.02 * (1 - q)).toFixed(3))); put(x, 'visibility', q > 0 ? 'inherit' : 'hidden'); } });
    return g; }
  path(d, o, t0, dur, par) { return this.draw('path', [d], o, t0, dur, par); }
  arrow(x1, y1, x2, y2, o = {}, t0, d = .5, par) { const b = o.bend || 0, mx = (x1 + x2) / 2 - (y2 - y1) * b, my = (y1 + y2) / 2 + (x2 - x1) * b, an = Math.atan2(y2 - my, x2 - mx), s = o.head || 24;
    this.path(`M${x1} ${y1} Q${mx} ${my} ${x2} ${y2}`, {...o, r: .9}, t0, d, par);
    this.path(`M${x2 - s * Math.cos(an - .5)} ${y2 - s * Math.sin(an - .5)} L${x2} ${y2} L${x2 - s * Math.cos(an + .5)} ${y2 - s * Math.sin(an + .5)}`, {...o, r: .8}, t0 + d * .85, .18, par); }
  // letra de mao, escrita da esquerda para a direita
  text(x, y, s, o = {}, t0 = this.a, d) { const n = s.replace(/<[^>]+>/g, '').length; d = d ?? Math.min(1.2, .12 + n * .022);
    const e = el('div', `position:absolute;left:${x}px;top:${y}px;font:${o.wt || 400} ${o.z || 44}px/${o.lh || 1.12} ${o.ff || 'Hand'};color:${o.c || C.ink};white-space:${o.w ? 'normal' : 'nowrap'};${o.w ? `width:${o.w}px;` : ''}text-align:${o.al || 'left'};${o.mid ? 'transform:translateX(-50%);' : ''}${o.css || ''}`, o.par || this.cam, s);
    this.an.push(t => { const k = pr(t, t0, d); put(e, 'visibility', k > 0 ? 'visible' : 'hidden'); if (o.fade) put(e, 'opacity', String(+k.toFixed(3))); else put(e, 'clipPath', k >= 1 ? 'none' : `inset(-20% ${(100 - 100 * k).toFixed(1)}% -20% -5%)`); }); return e; }
  pop(e, t0, d = .38, base = '') { e.style.transformOrigin = e.style.transformOrigin || '50% 50%'; this.an.push(t => { const k = pr(t, t0, d); put(e, 'visibility', k > 0 ? 'visible' : 'hidden'); put(e, 'transform', `${base} scale(${k >= 1 ? 1 : +(.6 + .4 * back(k)).toFixed(4)})`); put(e, 'opacity', String(+clamp(k * 2.4).toFixed(3))); }); return e; }
  hide(e, t1, d = .25) { const f = e.style; this.an.push(t => { if (t > t1) { const k = pr(t, t1, d); put(e, 'opacity', String(+(1 - k).toFixed(3))); if (k >= 1) put(e, 'visibility', 'hidden'); } }); return e; }
  group(x, y, s = 1, par = this.svg) { return svg('g', {transform: `translate(${x} ${y}) scale(${s})`}, par); }
  icon(name, x, y, s, t0, d = .9, par) { const g = this.group(x, y, s, par), P = ICON[name], n = P.length; P.forEach(([k, a, o], i) => this.draw(k, a, {w: 3.4 / Math.sqrt(s), r: 1, ...o}, t0 + d * i / (n + 1), d * 2 / (n + 1), g)); return g; }
  // camera do desenho: [t0, dur, cx, cy, zoom]
  camera(keys) { this.an.push(t => { let v = keys[0].slice(2); for (let i = 1; i < keys.length; i++) { const k = io(pr(t, keys[i][0], keys[i][1])); v = v.map((x, j) => lerp(x, keys[i][2 + j], k)); } const [cx, cy, z] = v; put(this.cam, 'transform', `translate(${(W / 2 - cx * z).toFixed(1)}px,${(SH / 2 - cy * z).toFixed(1)}px) scale(${z.toFixed(4)})`); }); }
}

// A tela de verdade: fotos das paginas do GitHub, com camera, marcador e o mouse. pg = {nome: {w,h,T,r}} (rects.json)
class Screen {
  constructor(s, x, y, w, h, o = {}) { Object.assign(this, {s, x, y, w, h, pages: {}, cur: null, sw: [], mv: [], ck: []}); const B = 50;
    this.box = el('div', `position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:16px;background:#fff;box-shadow:0 0 0 3px ${C.ink},0 18px 40px rgba(29,36,51,.20);overflow:hidden`, s.cam);
    const bar = el('div', `position:absolute;left:0;top:0;right:0;height:${B}px;background:#e9ebf0;border-bottom:3px solid ${C.ink};box-sizing:border-box`, this.box);
    ['#ff6159', '#ffbd2e', '#28c941'].forEach((c, i) => el('i', `position:absolute;left:${20 + i * 26}px;top:15px;width:16px;height:16px;border-radius:50%;background:${c}`, bar));
    this.url = el('div', `position:absolute;left:112px;top:8px;right:24px;height:30px;border-radius:9px;background:#fff;font:500 19px/30px Inter;color:${C.soft};padding:0 14px;white-space:nowrap;overflow:hidden`, bar);
    this.vp = el('div', `position:absolute;left:0;top:${B}px;width:${w}px;height:${h - B}px;overflow:hidden`, this.box); this.vh = h - B;
    this.ptr = el('div', 'position:absolute;left:0;top:0;width:46px;height:46px;z-index:9;visibility:hidden', this.vp, '<svg width="46" height="46" viewBox="0 0 24 24"><path d="M4 2l15 11.5-6.7.9 4 7.4-3 1.5-3.9-7.5L4 20.5z" fill="#111827" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg>');
    this.rip = el('div', `position:absolute;left:0;top:0;width:90px;height:90px;margin:-45px;border-radius:50%;border:6px solid ${C.blue};box-sizing:border-box;visibility:hidden;z-index:8`, this.vp);
    s.at(t => this.frame(t)); }
  page(name, t0, url) { const P = PG[name]; if (!this.pages[name]) { const e = el('div', `position:absolute;left:0;top:0;width:${P.w}px;height:${P.h}px;transform-origin:0 0;display:none;background:#fff`, null); this.vp.insertBefore(e, this.ptr);
      for (const [y, h, f] of [[0, P.h, name], ...P.T.map(([y, h], i) => [y, h, name + '_' + (i + 1)])]) { const m = el('img', `position:absolute;left:0;top:${y}px;width:${P.w}px;height:${h}px;display:block`, e); m.decoding = 'sync'; m.src = `shots/${f}.png`; }
      const sv = svg('svg', {width: P.w, height: P.h, style: 'position:absolute;left:0;top:0;overflow:visible;mix-blend-mode:multiply'}, e), F = this.w / P.w; this.pages[name] = {e, sv, P, F, cam: [[-1, .01, P.w / 2, 0, 1]]}; }
    this.sw.push([t0, name, url]); this.now = name; return this; }
  R(n) { return Array.isArray(n) ? n : PG[this.now].r[n]; }
  look(t0, n, z = 1, d = .9, dx = 0, dy = 0) { const p = this.pages[this.now], r = this.R(n); p.cam.push([t0, d, r[0] + r[2] / 2 + dx, r[1] + r[3] / 2 + dy, z]); return this; }
  view(p, t) { let v = p.cam[0].slice(2); for (let i = 1; i < p.cam.length; i++) { const k = io(pr(t, p.cam[i][0], p.cam[i][1])); if (k > 0) v = v.map((x, j) => lerp(x, p.cam[i][2 + j], k)); }
    const z = v[2] * p.F, hw = this.w / 2 / z, hh = this.vh / 2 / z; const full = p.P.T.length ? p.P.T.at(-1)[0] + p.P.T.at(-1)[1] : p.P.h; const cx = clamp(v[0], hw, Math.max(hw, p.P.w - hw)), cy = clamp(v[1], hh, Math.max(hh, full - hh)); return [z, this.w / 2 - cx * z, this.vh / 2 - cy * z]; }
  mark(n, t0, t1, o = {}) { const p = this.pages[this.now], [x, y, w, h] = this.R(n), m = o.m ?? 7; const a = {c: o.c || C.red, w: o.w || 3.4, r: 1.1, f: o.f, fo: o.fo ?? .22};
    const g = o.k === 'o' ? this.s.draw('ellipse', [x + w / 2, y + h / 2, w + 34, h + 26], a, t0, .45, p.sv) : o.k === 'u' ? this.s.path(`M${x - 3} ${y + h + 5} q${w / 2} 7 ${w + 6} 0`, a, t0, .35, p.sv) : this.s.draw('rectangle', [x - m, y - m, w + 2 * m, h + 2 * m], a, t0, .45, p.sv);
    if (t1) this.s.hide(g, t1); return this; }
  move(t0, n, d = .8, fx = .5, fy = .6) { const r = this.R(n); this.mv.push([t0, d, this.now, r[0] + r[2] * fx, r[1] + r[3] * fy]); return this; }
  click(t) { this.ck.push(t); CLICKS.push(t); return this; }
  off(t) { this.offT = t; return this; }
  frame(t) { let c = null; for (const s of this.sw) if (t >= s[0]) c = s; const V = {};
    for (const n in this.pages) { const p = this.pages[n], on = c && c[1] === n; put(p.e, 'display', on ? 'block' : 'none'); V[n] = null; if (on) { const v = V[n] = this.view(p, t); put(p.e, 'transform', `translate(${v[1].toFixed(1)}px,${v[2].toFixed(1)}px) scale(${v[0].toFixed(4)})`); put(p.e, 'opacity', String(+pr(t, c[0], .16).toFixed(2))); } }
    if (c) put(this.url, 'text', 'github.com/nexoraMandy/Nexora' + (c[2] || ''));
    const pos = m => { const v = V[m[2]] || this.view(this.pages[m[2]], t); return [m[3] * v[0] + v[1], m[4] * v[0] + v[2]]; }; let q = null, last = null;
    for (const m of this.mv) { if (t < m[0]) break; const to = pos(m), k = io(pr(t, m[0], m[1])), fr = last ? (c && last[2] !== c[1] && m[2] === c[1] ? q : pos(last)) : [this.w * .75, this.vh + 40]; q = k >= 1 ? to : [lerp(fr[0], to[0], k), lerp(fr[1], to[1], k)]; last = m; }
    const on = q && !(this.offT && t > this.offT); put(this.ptr, 'visibility', on ? 'visible' : 'hidden'); if (on) { let s = 1; for (const x of this.ck) if (t > x - .09 && t < x + .13) s = .84; put(this.ptr, 'transform', `translate(${(q[0] - 7).toFixed(1)}px,${(q[1] - 4).toFixed(1)}px) scale(${s})`); }
    let r = null; for (const x of this.ck) if (t >= x && t < x + .4) r = (t - x) / .4; put(this.rip, 'visibility', r != null && q ? 'visible' : 'hidden'); if (r != null && q) { put(this.rip, 'transform', `translate(${q[0].toFixed(1)}px,${q[1].toFixed(1)}px) scale(${(.3 + .9 * r).toFixed(3)})`); put(this.rip, 'opacity', (1 - r).toFixed(3)); } }
}
const CLICKS = [];
