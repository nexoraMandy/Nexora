/* O som nunca congela a página (28/12/2026; o dono, no iPhone, com a tela gravada: a página abre, ele rola, e daí em diante nada é desenhado nem responde ao toque).
   O defeito: quando o som parava, o aviso de "o som mudou" pedia para religar, e religar gera outro aviso. Num aparelho que não deixa o som ligar (uma chamada, uma conversa de voz,
   outro app com o som), isso não acabava nunca, e cada pedido ainda segura a página no iPhone.
   Aqui, num lugar só, para todos os pedidos do site: sem um toque da pessoa, cada tentativa espera mais que a anterior (0,5 s, 1, 2… até 60 s), e um pedido que segurou a página
   para as tentativas por conta própria. Um toque pode pedir de novo, no máximo 3 vezes por segundo. */
self.NXSG = (() => {
  const A = self.AudioContext || self.webkitAudioContext, P = A && A.prototype, r0 = P && P.resume, now = () => performance.now();
  const S = { n: 0, last: -1e9, rest: 0, hand: -1e9, up: 0, asked: 0, held: 0, slow: 0 };
  if (!r0) return S;
  for (const k of ["touchend", "click", "keydown"]) addEventListener(k, () => { S.hand = now(); }, { capture: true, passive: true });
  P.resume = function () {
    const c = this, t = now(), hand = t - S.hand < 700;
    if (c.state === "running") { S.up || (S.up = t); return r0.call(c); }
    if (S.up && t - S.up > 5e3) { S.n = 0; S.rest = 0; }                    // it played for a while: this is a new stop
    S.up = 0;
    if (t - S.last < 330 || (!hand && t < S.rest)) { S.held++; return Promise.resolve(); }
    S.last = t; S.asked++;
    let p;
    try { p = r0.call(c); } finally {
      const d = now() - t;
      if (d > S.slow) S.slow = Math.round(d);
      S.rest = now() + (d > 120 ? 6e4 : Math.min(6e4, 500 * 2 ** S.n));
      S.n < 8 && S.n++;
      if (d > 120) S.last = now() + 1500;                                    // even a touch waits a little after one that held the page
    }
    return p;
  };
  return S;
})();
