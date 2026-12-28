// the ink of ../ink-video/film.js: a glossy liquid, lit
export const FX = `precision highp float; varying vec2 v; uniform float t, hit, wp, wz, dim; uniform sampler2D w;
float h1(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * f * (f * (f * 6. - 15.) + 10.); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + 1.), f.x), f.y); }
float fb(vec2 p){ float a = .5, s = 0.; for(int i = 0; i < 3; i++){ s += a * n(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p; a *= .44; } return s * 1.06; }
float drop(vec2 p){ float y = mix(.86, 0., pow(clamp(hit, 0., 1.), 2.)), s = .085; vec2 q = p - vec2(0., y); q.y *= q.y > 0. ? mix(.42, .9, step(1., hit)) : 1.; return s - length(q); }
float hgt(vec2 p, float r){ float k = max(hit - 1., 0.); vec2 q = p * 1.5; q += .55 * vec2(fb(q + vec2(0., t * .22)), fb(q + vec2(5.2, 1.3 - t * .18))); float f = fb(q * 1.25 + vec2(t * .12, -t * .1)); float wv = sin(r * 30. - k * 15.) * exp(-r * 1.7) * exp(-k * 1.25) * step(r, k * 4. + .02); return f + .11 * wv; }
void main(){
  vec2 p = (v - .5) * vec2(16. / 9., 1.) * 2.; float r = length(p), k = max(hit - 1., 0.), e = .012;
  float ed = fb(p * 2.6 + 3.) * .55 + fb(p * 7.) * .16, flood = smoothstep(-.015, .03, k * 4.6 - r - ed * smoothstep(0., .25, k) + .1 * step(.0001, k));
  float d = drop(p), body = max(flood, smoothstep(-.004, .004, d) * step(k, 0.));
  float a = hgt(p, r), bx = hgt(p + vec2(e, 0.), r), by = hgt(p + vec2(0., e), r); vec3 N = normalize(vec3((a - bx) * 8., (a - by) * 8., 1. * .42));
  if(k <= 0.){ vec2 c = p - vec2(0., mix(.86, 0., pow(clamp(hit, 0., 1.), 2.))); c /= .085; N = normalize(vec3(c.x, c.y * (c.y > 0. ? .42 : 1.), sqrt(max(0., 1. - dot(c, c) * .8)) + .1)); a = .55; }
  vec3 L1 = normalize(vec3(-.5, .75, .6)), L2 = normalize(vec3(.8, -.2, .5)), V = vec3(0., 0., 1.);
  float df = max(0., dot(N, L1)), s1 = pow(max(0., dot(reflect(-L1, N), V)), 34.), s2 = pow(max(0., dot(reflect(-L2, N), V)), 14.), fr = pow(1. - max(0., N.z), 2.2);
  vec3 c = mix(vec3(.075, .016, .25), vec3(.37, .14, 1.02), smoothstep(.20, .66, a)); c = mix(c, vec3(.49, .25, 1.), df * .42); c += vec3(.62, .45, 1.) * s2 * .30 + vec3(1., .95, 1.) * s1 * .62 + vec3(.55, .3, 1.) * fr * .35;
  vec3 bk = vec3(.02, .004, .06) + vec3(.16, .05, .42) * exp(-r * 1.6) * (.25 + .5 * smoothstep(.2, 1., hit)) * (1. - smoothstep(0., .3, k)); vec3 col = mix(bk, c, body);
  // the word: paper that the ink closes around, its edge bleeding until it settles
  vec2 u = (v - .5) / wz + .5; float b = 1. - clamp(wp, 0., 1.); u += (vec2(fb(p * 5. + 9.), fb(p * 5. + 17.)) - .45) * (.09 * b * b + .0035) + N.xy * .0022; float m = texture2D(w, u).r + (fb(p * 9. + 2.) - .5) * 1.5 * b;
  float wd = smoothstep(.46, .54, m) * step(.0001, wp) * smoothstep(0., .06, k), rim = smoothstep(.16, .5, m) * (1. - wd) * step(.0001, wp);
  col = mix(col, col * .34, rim * .75); col = mix(col, vec3(.985, .965, 1.) - .10 * (1. - df), wd * flood);
  float vg = smoothstep(1.95, .5, r); col *= mix(.42, 1., vg); col = mix(col, col * vec3(.40, .36, .52), dim * smoothstep(.1, 1.3, r + .35)); col += (h1(v * 911. + fract(t)) - .5) / 170.;
  gl_FragColor = vec4(pow(max(col, 0.), vec3(.88)), 1.);
}`;
