# Top gainers (28/12/2026)
47 s, 1920×1080, 60 quadros por segundo, inglês, sem voz, 128 BPM. Pedido do dono: os tokens que mais subiram nas 24 horas desde que a NEXORA achou eles, destaque para o que mais subiu da NEXORA inteira, os outros em cartas com o PNL e o valor de agora, "estética do site, no estilo Apple", começo frenético e música sincronizada.

| Batida (0,469 s) | O que acontece |
|---|---|
| 0 a 4 | dez cortes, um por token: a moeda e quanto subiu |
| 4 a 8 | One day. / Ten tokens. / All found by NEXORA |
| 8 a 16 | o site de verdade: mapa, tese, valor, preço, red flags, carteiras, a carta, Shared. |
| 16 a 20 | Today's top three. |
| 20 a 44 | $QYRON (3º), $STAX (2º) e $ARC (1º): quanto subiu, achado → agora, a carta vira e mostra a tese |
| 44 a 64 | One token beat them all. · o preço da $STAFFA hora a hora · +391% com a Mandy · achado, topo e agora |
| 64 a 80 | os outros sete, uma carta por batida, e depois os dez juntos |
| 80 a 88 | no celular: Open it. Read it. Share it. |
| 88 a 100 | What will it find tomorrow? · NEXORA |

- **Os números são de 28/12, entre 22:44 e 22:47 UTC** (`data/film.json`, DEX Screener; a data está na tela).
- **Quem entra:** subiu nas últimas 24 h (ou desde que foi achado, se faz menos de 24 h), vale mais do que quando a NEXORA achou e não tem alerta aberto no site. Por isso $SARD (+52%) e $MOTH (+30%) ficaram fora: os dois têm alerta de grupo de carteiras.
- **"The NEXORA token that went up the most"** ($STAFFA) é o maior topo desde que foi achado, entre 126 tokens comparados (os da lista, os rejeitados e o `api/_found.json`): +391%, contra +282% do segundo ($QYRON). O valor de agora aparece junto, sempre.
- **$ARC:** as velas da GeckoTerminal pararam às 16:00 UTC; as horas que faltavam foram lidas nas trocas do pool, na blockchain.
- **Devs, só o que o site do próprio projeto mostra:** $STAX → GitHub `ryuvex`; $STAFFA → GitHub `souvlaki0000`. $ARC e $QYRON não têm dev público.
- `film.js`: tudo calculado a partir do tempo (`__frame(t)`); cada quadro é a média de até cinco instantes (`shutter.py`). As telas do site são o site gravado quadro a quadro (`site.js`, `clips.js`); as cartas são as da `/api/card` (`cards.py`).
- `score.py`: a música, feita no computador para este vídeo. Na subida da $STAFFA cada nota é o preço daquela hora. Os efeitos do site entram no volume deles (`render_sfx.js`).
- Refazer com os números de outro dia: `python3 data.py`, `cards.py`, `charts.py`; `NXV_WORK=PASTA node site.js rec CLIPE` para cada clipe do `clips.js` (vão para `$NXV_WORK/site`); `node render_sfx.js swoosh tick blip token wallet chime`; `python3 score.py`; `node rec.js preview 4,20.5,57` para olhar; `node rec.js video 0 201` … em pedaços, quatro ao mesmo tempo; `node rec.js join SAIDA.mp4`. Os textos de cada token, os devs e a hora da tela estão escritos no `film.js`.
