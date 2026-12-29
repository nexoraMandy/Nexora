// the bench of the room: PAGE=plate.html node rec.js preview 1.2,4.4 … the same room as in the film, sharp, without her
import {T, W, H, L, F, R, render, ov, scene} from '/gfx.js';
const f_ = (n, u) => new FontFace(n, `url(${u})`, {weight: n === 'Barlow' ? '800' : '400'}).load().then(x => document.fonts.add(x)); await Promise.all([f_('Lime', '/fonts/lime.woff2'), f_('Elite', '/fonts/elite.woff2'), f_('Barlow', '/fonts/barlow800.woff2')]);
const {Bd, Wa, put, light, VIEW} = await (await import('/roomset.js')).default();
window.__frame = async (t, n) => { ov.clearRect(0, 0, W, H); F.ex.value = 1.05; F.bl.value = .5; F.sp.value = .92; await render(t, () => { put(t, {flip: i => (t > 7.6 ? 1 : 0), all: t > 5}); light(1); return {...VIEW, foc: 62, ap: .05}; }, n || 4, .5); R.getContext().finish(); return 1; };
window.__ready = 1;
