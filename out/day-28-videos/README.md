# Os três vídeos do dia 28/12/2026
1920×1080, 60 quadros por segundo, 120 BPM, em inglês. Pedido do dono: "Faz um vídeo sobre passando por cada filtro e mostrando o que foi corrigido… Faça também um vídeo mostrando as atualizações no dia, dizendo que a memória foi aprimorada para lembrar das wallets ruins (wallets boas ele já lembrava)… Mostra erros corrigidos e tokens que entraram e saíram e pq saíram mesmo após o filtro aprovar eles… Tudo com a identidade do site e Motion design".

## 1. `NEXORA-Nine-Filters.mp4` (72 s)
Um token novo atravessa os nove filtros. Em cada um: a pergunta, um caso de verdade e a faixa FIXED (o que era, o que é agora).

| Tempo | Filtro | Caso | Corrigido |
|---|---|---|---|
| 4 | THE MARKET | $VERIQ: saiu com 46 compras no dia | 24/12: só sai com um dia inteiro sem compra (era uma hora) |
| 10 | THE PRICE | $RATTLE: 94% abaixo do topo com o gráfico bonito | 27/12: o gráfico é conferido com a blockchain |
| 16 | THE CONTRACT | a venda é testada antes | 28/12: o código e a venda lidos por nós na Ink |
| 22 | THE TRADERS | muitas carteiras, uma mão só ($MIM); $SUMI acusado por engano | 28/12: conta quem pediu a compra, não quem entregou |
| 29 | THE DEV | $IOI: vendeu 46 min depois de lançar | 28/12: grupo contado errado (1.620 → 5 carteiras), $KELD de volta |
| 36 | SIDE WALLETS | $ROOMS: uma carteira ligada ao dev vendeu; e uma transação só que pagou sete carteiras novas, uma delas a que criou o token | 27/12: segue o dinheiro que passa por dentro de um contrato |
| 43 | THE POOL | $ONLYFOMO: pool esvaziado 17 min depois | 22/12: conta o dinheiro de verdade que está no pool |
| 49 | WHO HOLDS IT (novo) | $HOP: uma carteira com 70,1% | 28/12: prêmio pago a todos os donos não é compra em grupo |
| 56 | THE PROJECT | $OVRD: o X e o site sumiram; o dev nunca tinha vendido | 24/12: X e site conferidos todo dia |
| 62 | PASSED | os 71 tokens que estavam na lista à meia-noite (UTC) | THE FILTER NEVER STOPS. |

## 2. `NEXORA-December-28.mp4` (75 s)
| Tempo | O que acontece |
|---|---|
| 0 | o dia num relógio de 24 h: 49 tokens entraram, 21 terminaram fora |
| 4 | a memória: as 94 carteiras boas que ela já lembrava · 8 as ruins: 111, por trás de 26 tokens rejeitados |
| 12 | $ROOMS sai, as carteiras dele ficam · 16 "Back already?": uma carteira no primeiro minuto de 10 rejeitados |
| 22 | nove tokens tinham saído por engano e voltaram: três contas erradas, três correções |
| 32 | três defeitos: o site que congelava no iPhone, os robôs que paravam, a venda do dev com o motivo errado |
| 38 | THEY PASSED. THEN THEY LEFT. · 40 $ONLYFOMO · 46 $LOOP · 50 $ORIME · 54 $SIPHON · 58 $HOP (fora 7 h 19 min antes da primeira venda) |
| 65 | A PASS IS NOT A PROMISE: os 21 pelo motivo · 69 o que mais entrou no dia · 72 NEXORA |

## 3. `NEXORA-Still-Watching.mp4` (44 s, 29/12)
Pedido do dono: "Faz um vídeo comparando Nexora com outros bot, outros bot dao o sinal mas não reprova depois, já Nexora fica de olho".
| Tempo | O que acontece |
|---|---|
| 0 | TWO BOTS. SAME TOKEN. SAME MINUTE. |
| 3 | a tela se divide: à esquerda, um bot de sinais manda a mensagem e acaba (DONE.); à direita, o $LOOP entra na lista da NEXORA (NOT DONE.) |
| 10 | o relógio de 24 h: as 38 leituras do $LOOP, uma por batida; 16:49 fora da lista (preço), 17:02 de volta |
| 19 | 19:10 o dev vende tudo o que tinha (3,17%) · 21 às 19:20 ele sai de vez |
| 23 | a mensagem do bot continua igual; o token no dia seguinte: US$ 5,8 mil (−42%) |
| 27 | o dia inteiro, uma linha por token: 92 mensagens, 5.589 leituras, 21 tirados da lista |
| 36 | A SIGNAL IS A MOMENT. WE KEEP WATCHING. · 40 NEXORA |

- **O bot da esquerda é um exemplo** (escrito na tela e no fim): nenhum bot de verdade foi conferido, nenhum nome aparece.
- As leituras saem do branch de estado (`watch_data.py ESTADO` → `data/watch.json`): cada hora diferente em que o robô terminou de ler um dos 92 tokens que passaram pela lista no dia (antes e depois de sair dela).
- O filme não diz que o preço caiu por causa da venda: mostra o valor na entrada e no dia seguinte.
- Bordões: "Let me check this dev's wallet." e "Red flag: the dev sold."; no fim, "I keep watching.", cortada de uma fala já gravada.

## Os três
- **Tudo foi lido:** o dia, gravação por gravação, no branch de estado (`hist.py`); vendas, pools e horas, na blockchain. Horários em UTC. `data/*.json` guarda o que aparece na tela.
- **O $HOP, conferido na transação** `0x053a…912a`: recusado às 10:50, primeira venda às 18:09:17 (1,1% do supply). O preço não caiu com ela, e o vídeo não diz que caiu.
- **Quatro devs ficaram fora da conta das 111** ($INKAT, $EQUI, $QWO e $BV): os tokens deles foram recusados por engano e voltaram, mas o livro do robô (`behind.py`) ainda guarda as carteiras.
- **O que os vídeos não dizem:** que a memória reprova um token sozinha (ela reconhece e mostra a carteira que volta; reprovar por isso ainda está nos objetivos do `CLAUDE.md`), de quem é uma carteira, onde ficam os cortes de quem segura o supply, nem que passar no filtro é recomendação.
- Bordões: "Red flag: the dev sold." e "The dev sold through a side wallet. Out." no primeiro; "Names can be faked. Addresses can't." e "Back already?" no segundo. Nenhuma fala nova foi gravada.

## Refazer
1. `python3 hist.py ESTADO`, `python3 data.py ESTADO`, `python3 day_data.py ESTADO`, `python3 veriq.py`, `python3 voice.py` (o dia já está em `data/`; só para outro dia).
2. As imagens da Mandy (`img/m/`, fora do git) saem dos clipes do site, `assets/mandy/{point,count,listening}-bust.*.avc.mp4` → `pb`, `cb`, `lb`: `ffmpeg -i CLIPE -filter_complex "[0]fps=30,split[a][b];[a]crop=iw:ih/2:0:0,format=rgba[c];[b]crop=iw:ih/2:0:ih/2,format=gray[m];[c][m]alphamerge,format=rgba,scale=800:-1" -frames:v 100 -c:v libwebp -pix_fmt yuva420p -quality 82 img/m/pb_%03d.webp`. As `th` e as fontes vêm de `../devs-hold-video/`.
3. Som: os comandos do alto do `mix.py`, depois `python3 mix.py filters`, `day` e `watch`.
4. `node rec.js FILME preview 4.8,33` e `python3 sheet.py FILME folha.jpg 3` para olhar; `node rec.js FILME video 0 1080` … em quatro pedaços ao mesmo tempo (~3 min por filme); `node rec.js FILME join SAIDA.mp4`; os arquivos guardados aqui passaram por mais um `libx264 -crf 20` (51 MB cada).

`kit.js` tem o palco, as letras, as bolhas e o rastro de movimento (média de até 6 quadros por quadro nas passagens); `filters.js` e `day.js` são os dois filmes, calculados a partir do tempo.
