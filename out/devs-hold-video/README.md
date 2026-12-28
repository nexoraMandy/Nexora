# Who holds it? (28/12/2026)
29 s, 1920×1080, 60 quadros por segundo, inglês. Pedido do dono: um vídeo dos dois tokens em que quem lançou está segurando, "bonitinho", com a identidade do site, música, um pouco da Mandy e tudo na batida.

| Tempo | O que acontece |
|---|---|
| 0 | TWO TOKENS · 1,0 TWO DEVS · 1,5 ZERO SALES |
| 2 | LOOKS SAFE? · Mandy: "Let me check this dev's wallet." |
| 4 | $HOP: valor e donos · 5,0 Mandy: "The dev never sold." |
| 6 | o mapa: uma carteira com 70,1% |
| 8 | NOT A POOL · NOT BURNED · NOT LOCKED · 9,5 A PLAIN WALLET |
| 10 | a mesma transação que criou o token: pagou 3,96 ETH, ficou com 70,1% |
| 12 | US$ 57 mil no papel, US$ 12 mil no pool · THE POOL CAN'T PAY THAT. |
| 14 | $FCC REWARD · 15 31,4% no lançamento · 17 onze horas depois · 18 quase metade vai para uma segunda carteira · 20 juntas, 31,2% |
| 22 | NEVER SOLD IS NOT NEVER WILL. · 24 ASK WHO HOLDS IT. |
| 26 | NEXORA |

- **Tudo foi lido na blockchain** em 28/12, às 10:14 UTC (`data.json`; a hora aparece na tela). Porcentagens do supply total. Cada bolha é um dono de verdade, com a área igual ao que ele segura, na mesma escala nos dois tokens; o pool é o círculo tracejado. Preços da DEX Screener.
- **$HOP, conferido a pedido do dono** ("não é nenhuma pool, não é nenhum endereço de queima, confere isso aí direito"): carteira comum, com 3 transações na vida; mandar tudo, simulado, passa.
- **O que o vídeo não diz:** que é golpe, de quem são as carteiras, nem que a segunda carteira do $FCC REWARD era nova (ela já tinha uma transação). Quem lançou esse token mandou pedaços pequenos (0,17%, 0,17% e 0,09%) para outras três carteiras em 28/12; nenhuma vendeu até a leitura. O $QYRON ficou de fora: ali quem lançou segura 0,22%.
- **Os dois ainda apareciam como aprovados no site** no dia da gravação: postar depois que a regra nova estiver no ar.
- Bordões: "Let me check this dev's wallet." e "The dev never sold.", com as gravações de sempre (falta pôr o filme em `scripts/mandy_bordoes.py`). Ela só fala no retrato redondo, como no mapa do dev.
- `film.js`: tudo calculado a partir do tempo (`__frame(t)`, 120 BPM). Som: SYNTHWAVE do rádio do site, com o filtro de agudos aberto nas quedas, e os efeitos do site (`mix.py`).
- Refazer: as imagens da Mandy saem de `assets/mandy/` (thinking-bust, finger_up-bust e finger_up-full, `img/`); `node rec.js preview 6.3,19`; seis pedaços ao mesmo tempo (`node rec.js video 0 290` … `1450 1740`); os comandos do alto do `mix.py`; `node rec.js join`. `sheet.py` junta os quadros numa folha.
