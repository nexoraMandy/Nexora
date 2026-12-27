# OPEN THE FILE: a visita ao caso 013, no site de verdade (27/12/2026)

Pedido do dono: "monte outro video abrindo o site e mostrando o arquivo, incentivando as pessoas a entrarem no site e ver o arquivo, como é ler dentro do site e tudo mais… vídeo rápido com a experiência completa, com edição boa e intuitiva".
`Open-The-File-en.mp4`: 38,5 s, inglês, 1920×1080, 60 quadros por segundo, 120 BPM (todo corte cai numa batida).

## O roteiro
| Segundo | O que se vê |
|---|---|
| 0 | A Mandy em 3D, já falando com quem assiste: "Open one and follow the money." |
| 2 | O endereço sendo digitado, PRESS START, o filme de abertura da página (acelerado) e o escritório; ela diz "These are the case files." |
| 10 | **OPEN IT.** O caso na mesa, a prévia grátis, e o arquivo inteiro com 250.000 $NEXORA |
| 13 | **PLAY IT.** Dois bonecos com fio, o que não tem, e os 5.904 |
| 18 | **FOLLOW IT.** O quadro e o passo a passo de um token |
| 22 | **READ IT.** O dossiê: o texto, os quatro desenhos, os gráficos, "It fooled me too, and I learned" e o que ninguém sabe |
| 28 | **CHECK IT.** Um hash do arquivo, tocado, e a mesma transação no explorador público |
| 31 | O mesmo arquivo no telefone, com ela no canto |
| 33 | "Happy hunting, detective.", dois dedos no chapéu, e o endereço `nexorapons.app/mandyfiles/013` |

Embaixo, um fio vermelho com cinco pinos diz em que passo se está. Bordões: "Here's what I found." (prioridade 1), "Open one and follow the money." e "Happy hunting, detective.".

## O que é de verdade
- Tudo dentro da janela é a página do repositório rodando (`site.js`), com as respostas do `nexorapons.app` guardadas minutos antes. Os vídeos da página, a boca e a voz dela andam no mesmo relógio (`vclock.js`).
- A carteira com 250.000 $NEXORA é um endereço de exemplo (`0x1234…5678`): nenhuma carteira foi conectada.
- Uma única mudança na imagem: o PRESS START, discreto de propósito na página, aparece mais claro no vídeo para dar tempo de ler.
- `data/explorer.jpg` é a página do explorador da Robinhood Chain para a transação que o arquivo cita (18/12/2026, 19:15:09 UTC), fotografada em 27/12.
- Só gravações que já existiam: nada foi gasto na ElevenLabs.

## Refazer
1. `source ENV` do kit (`../strings-attached/setup.sh`), `export NXV_WORK=PASTA` e as respostas da API em `$NXV_WORK/api/` (`activity`, `market`, `scan`, `wallets`, `passed`, `tv`, `.json`).
2. Rosto dela: `bash her/faces.sh` (12 GB de memória, ~20 min; nada pesado ao mesmo tempo) e `node her/rec.js all 4`.
3. O site: `node site.js rec door`, `case`, `play`, `board`, `phone` e `strip` (as cenas estão em `clips.js`; `look CLIP 0,1.5` mostra só alguns instantes). Uma gravação que para no meio continua de onde estava.
4. Som: `python3 score.py`, `node fx.js`, `python3 mix.py`.
5. `node rec.js preview 4.4,16` para conferir; `JOBS=3 node rec.js all` e `node rec.js join Open-The-File-en.mp4`.

O filme inteiro é `film.js`: uma função do tempo. Textos e instantes: `STEP`, `SAYS` e `MARKS`; câmera: `cams`; velocidade de cada gravação: `doorT`, `caseT`, `playT`, `boardT`, `phoneT`.
