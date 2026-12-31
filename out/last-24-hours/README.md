# The last 24 hours (31/12/2026)
54,5 s, 1920×1080, 60 quadros por segundo, inglês, 120 BPM (uma batida = 0,5 s). Pedido do dono: os tokens que mais subiram nas últimas 24 horas desde que foram achados, destaque para mais um da lista, o do maior topo desde a descoberta, "identidade do site… motion com estilo Apple e mostrando o site", e no fim a Mandy com fogos de ano novo, "celebrando 2026".

| Batida | O que acontece |
|---|---|
| 0 a 20 | The last 24 hours of 2026. · o site de verdade: o mapa, os neurônios, a fila · os cinco acendem no mapa |
| 20 a 52 | um por um, do 5º ao 1º: o preço sobe como foguete e estoura em fogos no topo dele |
| 52 a 66 | One more thing. · a subida do $KIT, negociação por negociação, passando pelo topo de cada um dos outros |
| 66 a 82 | $KIT +1,390%: achado, topo e agora; no celular, a carta dele |
| 82 a 109 | a Mandy: 2026 escrito em fogos, o 6 vira 7, "Happy New Year! New calendar, same wallets." · NEXORA |

- **Os números são de 31/12, 18:42 UTC** (a data está na tela): `data/film.json`, da DEX Screener e das listas do site. As negociações de cada token (`line.cjs`) e a subida do $KIT (`climb.py`) foram lidas na blockchain.
- **Quem entra:** está na lista, subiu nas últimas 24 h (ou desde que foi achado, se faz menos de 24 h: o $PANGEA), vale mais do que quando foi achado e não tem alerta aberto. A red flag de cada um aparece embaixo do número. O $KIT não tem nenhuma lida pelo robô.
- **"789 tokens"** = os que os três robôs leram em 24 h (336 na Robinhood, 379 na Base, 74 na Ink), contados por baixo.
- **O topo do $KIT:** +1.390% é o do robô e da carta dele; a aba PREÇO do site diz +1.313%, porque conta o fechamento de cada hora. O filme mostra a carta.
- **O site do filme** é a página deste repositório gravada quadro a quadro, com as respostas do site no ar guardadas uma vez (`site.js`, `clips.js`). Uma linha dela é consertada na hora de servir: token mais novo que a página nascia como REJECTED até a lista seguinte ($BRAIN, limpo e na lista).
- **A Mandy** é a original (a foto que atua), sempre perto da câmera. A atuação está em `mandy/act.py`; o motor (rostos, boca, corte) está em `out/mandy-presents`, `out/mandy-series` e `out/mandy-set`, que ficam em outras branches. `sky.py` é uma lista só de fogos: a mesma desenha o céu (`fire.js`), ilumina ela de cada lado (`her.py`), brilha nos olhos (`eyes.py`) e estoura no som (`music.py`).
- **Voz:** "Happy New Year!" gravada para este filme (`say.py`, ~4 créditos); "New calendar, same wallets." cortada de uma fala do site. Música feita no computador.
- **Refazer com os números de outro dia:** `data.py`, `line.cjs`, `climb.py`; `NXV_WORK=PASTA node site.js rec CLIPE` (`map`, `neu`, `fila`, `brain`, `phone`), com `$NXV_WORK/site` do filme apontando para essa pasta; `sky.py`, `music.py`; `her.py part i 4`; `node rec.js preview b5,b23.5 PASTA` para olhar; `node rec.js video 0 4` … quatro ao mesmo tempo; `node rec.js join SAIDA.mp4`. O texto do post está em `LEGENDA.md`.
