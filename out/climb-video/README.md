# Today's Climbers (30/12/2026)
42 s, 1920×1080, 60 quadros por segundo, inglês, 128 BPM. Pedido do dono: os tokens que mais subiram em 24 horas, já no primeiro quadro; o top 3 subindo; cartões passando com o PnL; quantos foram analisados e quantos caíram; tudo na batida.

| Compassos | O que acontece |
|---|---|
| 0 | os três de cara, um por batida, e IN 24 HOURS |
| 1 | TODAY'S BIGGEST CLIMBERS, ON THE NEXORA LIST |
| 2 a 7 | 3º, 2º e 1º: a moeda pula de um preço ao outro e **cada pouso é uma nota, mais aguda quanto maior o preço**; no fim, o PnL desde que a NEXORA achou (o topo e o agora, sempre juntos) |
| 8 a 11 | os cartões: um por batida, depois dois por batida, depois a parede com os 22 que estavam subindo |
| 12 a 15 | cada token vira um ponto entre os 742 checados; 681 caem; os 61 que ficam viram um gráfico: 22 subindo, 39 caindo |
| 16 a 19 | BUT GOING UP IS NOT ENOUGH: $BEAM (+1.038%, mais que os três), $GOONS, $JELLY e $ROOMS, reprovados, com o motivo |
| 20 e 21 | CHECK BEFORE YOU CHASE. · NEXORA |

- **Os números** são de uma leitura só, 30/12 às 00:17 UTC (`data.json`; a hora fica na tela). O mercado anda: em 20 minutos o 3º lugar mudou de dono e o $BEAM foi de +750% a +1.038%. **Antes de postar outro dia, refazer.**
- **Checados** = tokens diferentes que passaram pelo filtro em 24 h: 409 na Robinhood, 231 na Base (a maior busca do dia e a lista; as buscas somadas dariam mais) e 102 na Ink. **Caíram** = os que não estão na lista. A conta está no alto do `data.py`.
- **As três subidas** usam velas de 1 minuto (`fine.py`; o $VELLUM, que só tem par com $HKT, é lido na blockchain pelo `fine.cjs`): o lançamento, sete altas no caminho até o topo, um momento da descida e agora. O tempo de cada uma está escrito embaixo. Subida em 24 h de token mais novo que um dia é desde o lançamento.
- **A música** (`music.py`) foi feita para este vídeo, toda por síntese. `score.py` escreve o relógio (`score.json`) que a imagem e o som leem: medido, cada pouso cai a até 3 ms da nota.
- **A voz** é a da Mandy em inglês: quatro falas novas (`say.py`) e o bordão "Red flag: the dev sold.", com a gravação de sempre.

## Refazer
```
git clone --bare --single-branch --branch nexora-radar-state --shallow-since="25 hours ago" <repositório> HIST
python3 data.py HIST; python3 fine.py; node fine.cjs; python3 score.py       # se o total ou a lista mudarem: as falas do say.py também (apagar vo/checked, fell, left)
python3 music.py                                                             # audio/mix.wav
node rec.js preview b0,b27.05,b56.7 DIR; python3 sheet.py DIR folha.jpg      # quadros, por batida
seq 0 180 2340 | xargs -P 4 -I{} sh -c 'node rec.js video {} $(( {} + 180 ))'; node rec.js join
```
Conferir na mão os quatro reprovados de `score.py` (`rej`) e o motivo de cada um.
