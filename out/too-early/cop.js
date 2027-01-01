// The bad cop in TOO EARLY (../good-cop/eps/night.js has her office): a black toaster that answers before she has asked
import {things, stand, lamp_, see, face_, show, say, badcop, smoke, run, mix, sm, sg, col, hash, ov, W, H, M, L} from '/night.js';
await things({chrome: {c: col(.95, .88, .74), me: .92, ro: .17, sp: 2.6}, enamel: {c: col(.012, .010, .009), ro: .15, sp: 1.2}, dark: {c: col(.010, .008, .007), ro: .4, sp: .4}, hole: {c: col(.002, .002, .002), ro: 1, sp: 0}, hot: {c: col(.3, .03, .01), em: col(.9, .12, .02), ro: 1, sp: 0}, crust: {c: col(.13, .070, .034), ro: .8, sp: .12, wr: .2}, crumb: {c: col(.40, .31, .19), ro: .9, sp: .08, wr: .3}, butter: {c: col(.70, .54, .24), ro: .35, sp: .5, wr: .4}},
  {'face-': {ro: .15, sp: 1.2, wr: .2}, 'toast-': {c: col(.50, .47, .42), ro: .8, sp: .10, wr: .25}});
const K = (t, a, b, o) => { const z = sm(t, a, b); return see(mix(o.h[0], o.h[1], z), mix(o.x[0], o.x[1], z), mix(o.y[0], o.y[1], z), o.dx || 0, o.dy ?? -.02, o.o || {}); };
run([
  {a: 4.5, b: 8, face: 'tn1', m(t) { show(); stand(t); face_(t, 'tn1'); const on = t < 4.60 ? .30 : t < 4.67 ? .05 : 1; lamp_(on, {r: .5 + .5 * on}); return K(t, 4, 8.4, {h: [15, 14.4], x: [.1, .15], y: [-3.5, -3.42]}); }, x(t) { badcop(t, 4.66, 6.0); say('where', 0, 2, t, 5.98); say('done', 0, 3, t, 7.9); }},
  {a: 10, b: 15, face: 'tn2', m(t) { show(); stand(t); face_(t, 'tn2'); lamp_(1); return K(t, 9.4, 15.4, {h: [14.6, 13.6], x: [.15, .25], y: [-3.5, -3.52], dx: .02, dy: -.03}); }, x(t) { say('flag', 0, 5, t, 12.1); say('earlier', 0, 5, t, 14.9); }},
  // nobody says anything
  {a: 19.5, b: 21.5, face: 'tn3', m(t) { show(); stand(t); face_(t, 'tn3'); lamp_(1); return K(t, 19, 21.9, {h: [15, 12.8], x: [.1, .2], y: [-3.5, -3.1], dy: -.02}); }, x(t) { smoke(t, 690, 1210, sg(t, 20.5, 21.5) * .7, 3); }},
  {a: 21.5, b: 22.5, m(t) { show(0); stand(t); lamp_(1, {r: 1.15}); return K(t, 21.3, 22.7, {h: [8.9, 8.5], x: [.84, .84], y: [-6.35, -6.38], dx: -.02, dy: .015, o: {fz: 7.9, ap: .03}}); }, x(t) { smoke(t, 400, 470, .9, 5, 560); smoke(t + 3, 640, 460, .8, 8, 560); }},
  {a: 22.5, b: 25.5, face: 'tn4', m(t) { show(); stand(t); face_(t, 'tn4'); lamp_(1); return K(t, 22, 25.9, {h: [14.6, 13.9], x: [.15, .2], y: [-3.5, -3.45], dy: -.02}); }, x(t) { smoke(t, 690, 1190, 1 - sg(t, 23.9, 25.2), 3); say('ask', 0, 4, t, 25.46); }},
  {a: 27.5, b: 29.5, face: 'tn5', m(t) { show(); stand(t); face_(t, 'tn5'); lamp_(1); return K(t, 27, 29.9, {h: [14.6, 14.1], x: [.15, .15], y: [-3.5, -3.45], dy: -.02}); }, x(t) { say('confess', 0, 4, t, 29.46); }},
]);
