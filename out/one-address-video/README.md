# ONE ADDRESS: como ler qualquer token na NEXORA (28/12/2026)

Pedido do dono: "um vídeo no estilo Apple junto com a identidade do site… ensinar a pessoa a pegar o CA do token, colar no terminal, ver o token ser pesquisado", depois mapa, preço, onde foi achado, tese, quem chamou no X, dev, DEX Screener,
Altcoinist, FOMO e DeBank; o mapa do dev; um **outro** token com red flag de verdade, lido e reprovado; e o sistema que trabalha sozinho (5 telas, fila de tokens e carteiras, listas 24/7).

`NEXORA-One-Address-en.mp4`: 1920×1080, 60 qps, 110 s, em inglês. Uma ideia segura o filme: **o endereço entra numa bolha de vidro e sai dela tudo o que dá para saber**.

| Tempo | O que mostra |
|---|---|
| 0:00 | A Mandy segura a bolha; o endereço cai nela letra por letra e saem sete fios: MAP, PRICE, THESIS, CALLS, DEV, BUY, DEBANK |
| 0:05 | Passo 1, copiar o CA (DEX Screener, X ou Telegram) |
| 0:11 | Passo 2, o botão TALK abre o terminal |
| 0:17 | Passo 3, colar e apertar Enter; o aviso dos 250 mil $NEXORA (sem pagamento, sem assinatura) |
| 0:23 | O scan do $PRISM: mercado, contrato, compradores e vendedores, dev, carteiras do dev; passou no filtro |
| 0:33 | "Here's what I found." e os sete fios de novo, com a logo do token dentro da bolha |
| 0:37 | A visita pela página: mapa de bolhas, onde foi achado (entrou com US$ 23,6 mil, máximo +258%, agora +200%), a tese, quem chamou no X, quem é o dev, as portas (DEX Screener, site, X, FOMO, Altcoinist, BasedBot) e o DeBank |
| 1:05 | O mapa da carteira do dev: nunca vendeu |
| 1:11 | Um token ruim: a bolha fica vermelha, a aba RED FLAG, a venda no mapa do dev e o carimbo REJECTED |
| 1:25 | "And when nobody is pasting?" As cinco telas, a fila com tokens e carteiras, as listas de tokens e de carteiras, 24/7 |
| 1:43 | O fim |

**Tudo na tela é o site de verdade,** com as respostas que o nexorapons.app deu em 28/12/2026, ~03:01 UTC (`stub.js`). O scan e a fila são rodadas de verdade do código do site (o $PRISM levou 2 min 7 s; no filme está acelerado, e a tela diz isso).
- **Por que o $PRISM:** está na lista agora, o dev nunca vendeu e queimou o que tinha. É um exemplo; a tela avisa que outros tokens da lista caíram e que não é sinal de compra.
- **CALLS é a página do $MESH e DEV é a do $KOMP** (escrito embaixo da janela): nenhum token de hoje tem todas as abas, porque a aba só existe quando há o que mostrar.
- **O reprovado é o $SIGHT:** o dev ficou com 1% no lançamento (22/12) e vendeu tudo. Conferido no mapa dele; outros tokens com o mesmo motivo escrito eram venda de carteira lateral.
- A carteira conectada nas gravações é um endereço de exemplo com saldo simulado, só para o terminal aceitar digitar; nenhuma carteira de verdade foi conectada.
- $SONY e $DJT não aparecem (o nome parece o de uma empresa). Nada fala de como a nota é feita (Fase V).

**Bordões** (três, gravações que já existiam): "Here's what I found.", "The dev never sold. Not one cent." e "Red flag: the dev sold.". As outras falas também são do site. **Nenhum crédito da ElevenLabs foi gasto.**
**Música:** original, 120 BPM, feita em `music.py` (síntese + piano, cordas e pizzicato). Ela para quando entra o token ruim. Os ruídos são só os do site, no volume deles.

## Refazer
```
export NXV_WORK=PASTA                                    # as telas gravadas e os pedaços ficam aqui (~2 GB)
python3 mandy.py                                         # a Mandy (clipes do site) → clips/n-present, n-wave
SC=2 node site.js rec page                               # uma tela do site, quadro a quadro (nomes em site_clips.js; a tvs grava em 3×)
node render_sfx.js tick swoosh swell chime rise pulse token wallet rev blip; python3 music.py    # ~45 s
NEAR=1 node rec.js preview film 24,48,162                # quadros soltos (batidas da música) → $NXV_WORK/prev
JOBS=4 node rec.js all film $NXV_WORK/inteiro.mp4          # os 12 pedaços (~3 min cada, 4 ao mesmo tempo); ONLY=3,4 refaz só esses
ffmpeg -f concat -safe 0 -i $NXV_WORK/film/film.txt -i audio/film.wav -af volume=-0.7dB -c:v libx264 -preset slow -crf 19.5 -maxrate 9M -bufsize 18M -g 120 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart NEXORA-One-Address-en.mp4
```
- `film.js` é escrito em batidas próprias; `BARS` encaixa cada cena no compasso da música, e o `music.py` lê a mesma tabela (`at()`): mudou o tempo de uma cena, a música e os ruídos vão junto.
- `data/cur.json` = o caminho da seta em cada tela (sai do `cur` de `site_clips.js`); `data/palm.json` = onde está a palma da mão da Mandy em cada quadro.
- As respostas guardadas do site e as duas rodadas do scan não estão no repositório (só valem para este dia). Para outro token: guardar de novo as respostas da API e trocar `PRISM`, `SIGHT` e os números de `nums` em `film.js`.
