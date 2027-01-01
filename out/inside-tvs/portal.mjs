// The way into a TV: the same camera for the page (site.js takes its pictures with it) and for the world behind the glass (engine.js).
// The page is a wall; the camera flies straight at it, and the TV is a window in the wall. d = how far from the wall, in pixels of the page.
export const PW = 1440, PH = 810, TAN = Math.tan(25 * Math.PI / 180), FOV = 2 * Math.atan(TAN * 9 / 16) * 180 / Math.PI;      // 50 degrees wide
const D0 = PW / 2 / TAN, soft = (x, b) => b * Math.log(1 + Math.exp(x / b));
// u = seconds left before the glass (positive: still outside); K: how the last part runs; far = seconds of the flight
export function dist(u, K = .95, far = 3.1) { const A = D0 / (Math.exp(K * far) - 1); const y = far - soft(far - u, .16) + .16 * Math.log(1 + Math.exp(-4)); return A * (Math.exp(K * Math.min(y, far)) - 1); }
export const speed = (K = .95, far = 3.1) => D0 / (Math.exp(K * far) - 1) * K;                 // pixels of the page a second, at the glass
export function clip(u, tv, o = {}) {                                                           // tv = [x, y, w, h]; → [x, y, w] of the page, and the distance
  const d = Math.max(0, dist(u, o.K, o.far)), w = 2 * d * TAN, h = w * 9 / 16, q = Math.pow(d / D0, 1.55), tx = tv[0] + tv[2] / 2, ty = tv[1] + tv[3] / 2;
  let cx = tx + (PW / 2 - tx) * q, cy = ty + (PH / 2 - ty) * q; const lim = (c, half, M) => { const hi = M - half, lo = half, b = 5; if (hi <= lo) return M / 2; c = hi - soft(hi - c, b); return lo + soft(c - lo, b); };
  cx = lim(cx, w / 2, PW); cy = lim(cy, h / 2, PH); return [cx - w / 2, cy - h / 2, w, d];
}
