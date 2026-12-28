# Got a CA? (28/12/2026)
12,5 s, 1920×1080, 60 quadros por segundo, inglês, sem voz. Pedido do dono: um vídeo bem rápido, na mesma identidade do `../ink-video`, de um CA sendo colado e analisado, "tanto carteira quanto token".

| Tempo | O que acontece |
|---|---|
| 0,0 | a gota cai e a tinta fecha em volta de GOT A CA? |
| 1,5 | a barra abre; em 2,0 o CA do $MNTA é colado; em 2,5 ele entra e vira a moeda |
| 3,0 a 4,5 | seis checagens, uma a cada meia batida, e PASSED |
| 6,0 | a barra de novo; em 6,5 o endereço de uma carteira; em 7,0 ela vira uma gota viva com os tokens em volta |
| 7,5 a 8,5 | quatro números da carteira e a NEXORA SCORE |
| 10,0 | PASTE IT · TOKEN OR WALLET, ON · NEXORA |

- **Tudo é leitura de verdade** de 28/12 (`data.json`): $MNTA `0x5033…957d` (a análise levou 115 s, por isso "sped up") e a carteira `0xf7b8…483a`, que negociou o próprio $MNTA. As moedas do fim são tokens que passaram no filtro nesse dia. A tela diz que não é recomendação e que o scan abre com 250 mil $NEXORA.
- `film.js`: tudo calculado a partir do tempo (`__frame(t)`); a tinta e as moedas são as do `../ink-video`.
- Refazer: `node rec.js preview 1.9,5.2`; cinco pedaços ao mesmo tempo (`node rec.js video 0 150`, `150 300`, `300 450`, `450 600`, `600 750`); o som (comandos no alto do `mix.py`) e `node rec.js join`.
