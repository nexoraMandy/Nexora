// What the server refuses is asked for again (30/12/2026, the owner: "quando eu vou abrir a main de files, não aparece animação").
// Measured on the site that day: Vercel's guard against robots answered about 1 in 7 requests of a normal visit with its own page (403, x-vercel-mitigated: challenge), any file, by chance;
// the same file came the next time it was asked for. One of them was enough to lose an animation: the letters of the title → no quick opening; the film → no film; the first clip of Mandy → she
// stood still for the whole visit; the words of the cases → no office.
// Here, in the <head>, before everything: files of the site (/assets/) that are refused, or lost on the way, are asked for again, up to four times (.25, .7, 1.6 and 3.2 s later), whoever asked for them:
//   fetch (clips, sounds, voices, words), <img> and new Image(), <video> and <audio> on the page, and the letters (@font-face, which no browser ever asks for twice).
// The code of the page only hears of a failure when all of them failed. The live numbers (/api/, read only) get one more try. Tests: NXAG.dbg().
self.NXAG = (() => {
  const WAIT = [250, 700, 1600, 3200], S = { again: 0, saved: 0, lost: 0, last: "" }, seen = new WeakMap(), fixed = new Map(), bytes = new Map();
  const path = u => { try { const x = new URL(u, location.href); return x.origin === location.origin ? x.pathname : ""; } catch (e) { return ""; } };
  const file = u => path(u).startsWith("/assets/"), sleep = ms => new Promise(ok => setTimeout(ok, ms)), bad = s => s === 403 || s === 429 || s >= 500;
  const note = u => { S.again++; S.last = path(u).split("/").pop(); };

  // ---- fetch
  const f0 = self.fetch;
  if (f0) self.fetch = function (a, b) {
    const get = typeof a === "string" && (!b || !b.method || b.method === "GET"), max = !get ? 0 : file(a) ? WAIT.length : path(a).startsWith("/api/") ? 1 : 0, off = () => b && b.signal && b.signal.aborted;
    if (!max) return f0.apply(self, arguments);
    const api = max === 1, go = i => f0.call(self, a, b).then(r => {
      // (the numbers: only when it was the guard that refused; what the page does with an error of theirs stays as it was)
      if (r.ok || i >= max || off() || (api ? !(r.status === 403 && r.headers && r.headers.get("x-vercel-mitigated")) : !bad(r.status))) { if (i) r.ok ? S.saved++ : S.lost++; return r; }
      note(a);
      return sleep(api ? 1200 : WAIT[i]).then(() => go(i + 1));
    }, e => {
      if (api || i >= max || off() || (e && e.name === "AbortError")) { i && S.lost++; throw e; }
      note(a);
      return sleep(WAIT[i]).then(() => go(i + 1));
    });
    return go(0);
  };

  // ---- pictures, videos and sounds that are pieces of the page. (data-nxown: the code that made it takes care of it)
  // A picture is fetched and handed over whole: Safari does not ask again for an address that has just failed. A film can be very long: its address is given again, a little different.
  const src = t => t.currentSrc || t.src || "", whole = new Map();
  const blob = u => { if (!whole.has(u)) whole.set(u, self.fetch(u).then(r => { if (!r.ok) throw 0; return r.blob(); }).then(b => URL.createObjectURL(b)).catch(e => { whole.delete(u); throw e; })); return whole.get(u); };
  function hurt(e) {
    const t = e.target, img = t instanceof HTMLImageElement;
    if (!img && !(t instanceof HTMLMediaElement) || t.hasAttribute("data-nxown") || !file(src(t))) return;
    let q = seen.get(t);
    if (!q || q.p !== path(src(t))) seen.set(t, q = { p: path(src(t)), n: 0, w: 0 });
    if (q.w) return void e.stopImmediatePropagation();                    // (heard twice: by the picture and by the page)
    if (q.n >= (img ? 1 : WAIT.length)) { S.lost++; return; }
    e.stopImmediatePropagation();
    q.w = 1; note(q.p);
    const mine = () => { q.w = 0; q.n++; return path(src(t)) === q.p; };      // false: it shows something else by now
    if (img) return void sleep(80).then(() => blob(q.p)).then(b => { if (mine()) { t.removeAttribute("srcset"); t.src = b; } }, () => { if (mine()) t.dispatchEvent(new Event("error")); });
    const play = !t.paused;
    setTimeout(() => { if (mine()) { t.src = q.p + "?again=" + q.n; t.load(); play && t.play().catch(() => {}); } }, WAIT[q.n]);
  }
  const came = e => { const q = seen.get(e.target); if (q && q.n && !q.k) { q.k = 1; S.saved++; } };
  addEventListener("error", hurt, true);
  addEventListener("load", came, true); addEventListener("loadeddata", came, true);
  // a picture made by the code and not on the page yet: the page does not hear of it
  const I0 = self.Image;
  if (I0) { const I = self.Image = function (w, h) { const i = arguments.length ? new I0(w, h) : new I0(); i.addEventListener("error", hurt); i.addEventListener("load", came); return i; }; I.prototype = I0.prototype; }
  // the picture is there → true; it is not, after ms (what is being asked for again is waited for) → false
  const pic = (i, ms = 2500) => new Promise(ok => {
    const t0 = performance.now(), w = () => {
      if (i.complete && i.naturalWidth) return void (i.decode ? i.decode().then(() => ok(true), () => ok(!!i.naturalWidth)) : ok(true));
      performance.now() - t0 > ms ? ok(false) : setTimeout(w, 30);
    };
    w();
  });

  // ---- letters: the file named by the @font-face that failed, put in its place by hand
  const same = (a, b) => a.replace(/["'\s]/g, "").toLowerCase() === b.replace(/["'\s]/g, "").toLowerCase();
  function rule(f) {
    for (const s of document.styleSheets) {
      let L = []; try { L = s.cssRules; } catch (e) {}
      for (const r of L) {
        if (r.type !== 5) continue;
        const g = k => r.style.getPropertyValue(k), m = /url\(["']?([^"')]+)/.exec(g("src"));
        if (m && same(g("font-family"), f.family) && same(g("font-weight") || "normal", f.weight || "normal") && same(g("font-style") || "normal", f.style || "normal") && same(g("unicode-range") || "U+0-10FFFF", f.unicodeRange || "U+0-10FFFF")) return m[1];
      }
    }
    return "";
  }
  function letters(f) {
    const u = rule(f), k = [u, f.family, f.weight, f.style].join("|");      // one file can serve two weights: each of them failed, each of them comes back
    if (!u || !file(u) || fixed.has(k)) return;
    note(u);
    if (!bytes.has(u)) bytes.set(u, sleep(120).then(() => self.fetch(u)).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }));
    fixed.set(k, bytes.get(u).then(b => new FontFace(f.family, b, { weight: f.weight, style: f.style, unicodeRange: f.unicodeRange, display: "swap" }).load())
      .then(n => { document.fonts.add(n); S.saved++; }).catch(() => { S.lost++; fixed.delete(k); bytes.delete(u); }));
  }
  const fonts = document.fonts;
  fonts && fonts.addEventListener && fonts.addEventListener("loadingerror", e => (e.fontfaces || []).forEach(letters));
  // the letters of a family are there, or were asked for again and came, or ms went by. Never an error: words in other letters are better than no words
  const font = (spec, text, ms = 1500) => !fonts || !fonts.load ? Promise.resolve() : Promise.race([sleep(ms), fonts.load(spec, text).catch(() => sleep(60).then(() => Promise.all(fixed.values())))]).catch(() => {});

  return { pic, font, dbg: () => ({ ...S, letters: fixed.size }) };
})();
