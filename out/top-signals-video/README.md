# NEXORA, Today's best signals + The Top Tokens (27/12/2026, 3ª versão)

Pedidos do dono: "Quero um vídeo naquele estilo Apple aonde mostra o top tokens. Aonde o vídeo começa mostrando os sinais mais fodas do dia" e, depois de ver a 1ª versão: "refaz o vídeo quero os melhores sinais nas 24 horas.
Na parte que aparece a lista dos tokens mostre o pnl deles. E na parte que fala das atualizações mostre a aba de tese e as wallets conectadas. E no encerramento monte uma tela de neurônios". Depois: "Coloque um destaque para o $Prism com o seu pnl máximo".
`NEXORA-Best-Signals-24h-en.mp4`: 64,5 s, 1920×1080, 60 qps, em inglês, sem voz, música original (120 BPM, ré maior). Horas de Nova York (ET). As versões anteriores estão no histórico do git.

| Batidas (½ s) | O que aparece |
|---|---|
| 0–26 | Os três sinais, já no 1º quadro: **$STAFFA +112%** ($27,3 mil → $57,9 mil), **$QYRON +66%** ($5.829 → $9.672) e **$DARWIN +59%** ($231 mil → $366 mil), cada um com a linha das 24 horas, o máximo e o agora |
| 26–41 | *Three signals. One list.*: os três voam para o lugar deles no mapa e o mapa vira o site de verdade. *The Top Tokens.* |
| 41–59 | *The top ten*: dez cartões, do 10º ao 1º, com a linha desde que cada um entrou na lista, **MAX PNL** e **NOW** |
| 59–66 | *Their PnL on our list.*, os dez juntos |
| 66 (+14) | **$PRISM, max PnL +244%, now +173%**: o cartão sai da grade, a luz atravessa o prisma do logo e vira o número; depois a linha desde a entrada (24/12, $23,6 mil → máximo $81,2 mil → $64,4 mil) |
| 66–72 | *Ten devs. Not one sold.* |
| 72–79 | O site no celular. *Always live.* Um toque em $SORI |
| 79–87 | *Read the thesis.*: as três cartas da aba THESIS passando |
| 87–97 | Um toque em MAP e o mapa sai do celular: *See the wallets connected to it. Six wallets bought. One is still in.* A câmera entra nessa carteira |
| 97–115 | A mesma bola vira um **neurônio**, a câmera recua e aparece a rede inteira. *Every pulse is a real trade.* NEXORA, nexorapons.app, @nexora_Pons |

- **Sinal do dia, sem opinião (`data.py`):** quanto cada um dos 44 tokens da lista subiu em 24 horas, contando só enquanto ele estava nela: do preço de 24 horas atrás ou, se entrou depois, do preço da entrada. Por isso $DAVE (+91% em 24 h) ficou
  fora: ele só entrou na manhã daquele dia e subiu 11% desde então. A tela diz junto que 26 dos 44 caíram.
- **PnL dos cartões = o que o site mostra na aba PRICE** (`shots.js pnl` abre cada token e lê ENTERED AT, MAX PNL e NOW). O máximo nunca aparece sem o agora. Três dos dez estão acima da entrada e sete abaixo.
- **O destaque do $PRISM (`prism.js`)** tem 14 batidas próprias: na batida 66 o filme espera (`INS`, `DUR` no `film.js`; `GAP` no `arrange.py`) e as batidas do resto continuam as da tabela. É o maior PnL dos dez, no máximo e agora; o máximo nunca aparece
  sem o agora ao lado. O feixe de luz segue as linhas do próprio logo.
- **$SORI** foi escolhido para a tese e o mapa porque tem tese, é o que mais carteiras do mapa compraram entre os dez e uma delas ainda está dentro. Essa carteira (`0xd497…`) é também a que mais operou nos neurônios: é ela que liga as duas cenas.
- **Neurônios (`nerve.js`):** os dados do próprio site (`shots.js neu` → `data/neurons.json`): 14 carteiras ativas, 100 operações em 30 horas, cada uma no lugar em que o site a desenha. As operações tocam na ordem real (a fita dá a volta, como no site),
  verde = compra, coral = venda, linha dourada = ainda segura o token.
- Retrato único dos dados: 27/12/2026, 7:38 PM ET. As telas do site usam exatamente essas respostas, com o relógio da página nessa hora. "Ten devs. Not one sold." = a leitura dos robôs naquela hora (`dev: CLEAN` nos dez).

## Refazer com os sinais de outro dia
```
export NXV_WORK=/tmp/work
git clone --filter=blob:none --no-checkout --single-branch -b nexora-radar-state URL /tmp/state
python3 entries.py /tmp/state radar/top10.json & python3 entries.py /tmp/state radar/base.json & wait      # ~2 min
python3 data.py                    # os números; mostra a lista inteira na ordem (--keep = o mesmo retrato de novo)
node shots.js map                  # os dez primeiros saem daqui
# para cada um dos dez: curl -o $NXV_WORK/api/chart-ENDEREÇO-a.json "https://nexorapons.app/api/chart?t=ENDEREÇO&r=a"
node shots.js pnl desk 0 5 & node shots.js pnl desk 5 10 & node shots.js neu & wait
node shots.js gal desk tk04ca86f2 & node shots.js gal phone tk04ca86f2 & wait       # o token da tese e do mapa (id em data/site.json)
for k in 0 1 2; do node shots.js phone $k/3 & done; wait
python3 art.py; python3 score.py   # fotos dos tokens e cartões; música
node rec.js preview 2.6,9,57.6,63.5,81.4,93,98.4,104.8      # quadros por batida → prev/
JOBS=4 node rec.js all NEXORA-Best-Signals-24h-en.mp4        # ~4 min
```
Ao mudar os tokens, conferir no `film.js`: `LOOK` (as cores dos três), `TINT` (as cores dos cartões), o lugar do toque em $SORI (`press`, em pontos da página) e o nome dele nas notas de rodapé; no `nerve.js`, `CALM` (os sem volume, em vermelho suave).
Precisa de `fluidsynth`, `musescore-general-soundfont-small`, `scipy`, `soundfile` e `pillow`. As fotos (`img/`) e o som (`audio/`) não vão para o repositório. O kit do desenho é o `core.js` do `../top10-video`; o da música, o `score.py` do `../scan-day-video`.
