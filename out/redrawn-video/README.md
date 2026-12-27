# NEXORA, REDRAWN (27/12/2026)

Pedido do dono: "O design do site mudou muito, faça um vídeo mostrando essas mudanças, comece com uma música e Motion no estilo Apple, depois faça linhas sincronizadas com a música que passa pela tela e mostra as novidades do site. Variando entre Motion e site real, com tudo sincronizado e mostrando as melhores funções". Depois: "tire o radio do video".

`NEXORA-Redrawn-en.mp4`: 84 s, 1920×1080, 60 qps, inglês, sem voz, 120 BPM (uma batida = meio segundo).

**A ideia:** cinco linhas de luz são as cinco cordas da música. Cada nota da partitura faz a linha dela tremer, com a força da nota (`data/notes.json` sai do `music.py` e o filme só lê). São as linhas que desenham as cenas: atravessam a página antiga e deixam a nova, levam os tokens, viram o gráfico, os cinco painéis e o contorno do fim.

| Batidas | O que aparece |
|---|---|
| 0–16 | uma linha, depois cinco: *You know NEXORA. Look again. We redrew it, line by line.* |
| 16–32 | **antes e agora:** a linha cruza a página de 26/12 e ela vira a de hoje, com os mesmos dados (carteiras e tokens) |
| 32–48 | *Every token has a face*: as esferas vazias ganham a foto; a lista de verdade rola na batida |
| 48–64 | *One wallet. Everything it touched*: o mapa de uma carteira com as ligações das ligações, o caixa e o lucro |
| 64–80 | *The whole life of a price*: a linha desenha o gráfico e vira a do site; 1 dia, 1 semana, 1 mês, tudo, um clique por nota |
| 80–88 | a tese ($PRISM) e a red flag ($OVRD: o X e o site do projeto sumiram) |
| 88–104 | *And it's alive*: os neurônios, de perto até a tela inteira; cada pulso sai numa nota |
| 104–120 | os cinco painéis ao vivo, e um scan por dentro |
| 120–132 | o celular, antes e agora |
| 132–140 | as fileiras com tudo o que é novo, uma palavra acesa a cada meia batida |
| 140–156 | *And next*: as três carteiras se encontram, a sinapse acende em dourado e o aviso chega no Telegram (o que vem por aí, dito na tela) |
| 156–168 | NEXORA. Redrawn. |

**Verdadeiro:** as telas são do site, com as respostas da produção guardadas em 27/12 às 06:10 UTC (`capture.js`). Nada é desenhado por cima, só o ponteiro. A página antiga é a do commit `1243f075`, com as mesmas respostas. Nos neurônios, as operações e a ordem são as reais; as pausas entre elas são as da música (está escrito na tela). O scan é um de verdade, acelerado (a página anda 2× e as respostas 9×). Os vermelhos da cena 48 são os tokens dessa carteira que estão fora do filtro.
**A red flag (27/12, o dono: "tire o prisma e coloque algo com uma red flag mais preocupante"):** $OVRD (`flag` no `clips.js`), que esteve na lista e saiu de vez em 24/12. Conferido de novo em 27/12: o X responde que a conta não existe e o site dá 404. O dev não vendeu, e o filme não diz que vendeu. A linha coral é do filme; o que ela contorna é a página de verdade. Ficou fora o $BENI: o próprio dev vendeu tudo, mas a página diz "carteira lateral".
**A cena do Telegram (27/12, o dono: "mostre que futuramente o neurônio funcionará ao vivo e enviará sinais para o Telegram"):** o aviso ainda não existe, e a tela diz isso (*Coming next. Not live yet.*, etiqueta EXAMPLE). Os neurônios são a página de verdade com o relógio de volta a 26/12, 20:40 UTC (`meet` no `clips.js`): as carteiras #13, #9 e #19 compraram o mesmo token em 12 segundos, e é a própria página que acende a sinapse. Só o instante do dourado espera o último pulso chegar. O token não passou por análise, então o nome dele não aparece.
**Escrito na tela:** lugar na lista não é sinal de compra; o $PRISM é exemplo e aparece com o valor de agora ao lado do máximo; a carteira está em observação.

## Refazer
```
export NXV_WORK=/tmp/work NODE_USE_ENV_PROXY=1; mkdir -p $NXV_WORK/old
git archive 1243f075 index.html assets api og.jpg | tar -x -C $NXV_WORK/old      # a página antiga
node capture.js 9 & sleep 60; node capture_tokens.js; wait                        # as respostas do site: listas, TVs por 9 min, fotos e preços
node render_sfx.js tick; python3 music.py; python3 data.py                        # música, notas e números das cenas
bash rec_site.sh                                                                  # as telas, ~20 min sem placa de vídeo (FROM=0 TO=144 node site.js rec NOME divide uma tela entre processos)
(cd ../next-week-videos && HAT=0 python3 mandy.py present $NXV_WORK/clips)        # a Mandy do fim
node rec.js preview 19,44,97 && python3 sheet.py 19,44,97                         # quadros por batida → $NXV_WORK/prev
JOBS=4 node rec.js all NEXORA-Redrawn-en.mp4                                      # ONLY=3,4 refaz só esses pedaços
```
Outra língua = os textos do `film.js` e `nx_lang` no `site.js`. Precisa de `fluidsynth`, `musescore-general-soundfont-small`, `scipy`, `soundfile`, `opencv-python-headless`. Os quadros e o som não vão para o repositório. O fundo escuro leva `gradfun` e um grão bem fino no `rec.js`: sem isso aparecem anéis no degradê. Fonte: Inter (OFL).
