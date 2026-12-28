# Ink is now on NEXORA (28/12/2026)
10 s, 1920×1080, 60 quadros por segundo, inglês, sem voz. Pedido do dono: curto, bem roxo, com os tokens principais da rede.

| Tempo | O que acontece |
|---|---|
| 0,0 | uma gota de tinta cai |
| 1,0 | bate, a tinta inunda a tela e fecha em volta da palavra INK |
| 2,5 a 6,5 | oito moedas em 3D, uma por batida, com nome e valor |
| 6,5 | INK IS NOW ON NEXORA, com dezesseis moedas em volta |

- `film.js`: tudo é calculado a partir do tempo (`__frame(t)`). A tinta é um shader; as moedas, three.js com as fotos dos tokens (`img/`).
- `data.json`: valores da DEX Screener de 28/12, 03:43 UTC. Trocar os tokens = trocar esse arquivo e as fotos.
- Refazer: `node rec.js preview 1.9,5.2` (quadros soltos em `prev/`), depois quatro pedaços ao mesmo tempo (`node rec.js video 0 150`, `150 300`, `300 450`, `450 600`), o som (comandos no alto do `mix.py`) e `node rec.js join`.
