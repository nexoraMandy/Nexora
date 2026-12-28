# NEXORA, Today's best signals + The Top Tokens (27/12/2026)

Pedido do dono: "Quero um vídeo naquele estilo Apple aonde mostra o top tokens. Aonde o vídeo começa mostrando os sinais mais fodas do dia".
`NEXORA-Best-Signals-Top-Tokens-en.mp4`: 45,5 s, 1920×1080, 60 qps, em inglês, sem voz, música original (120 BPM, ré maior). Horas de Nova York (ET).

| Batidas (½ s) | O que aparece |
|---|---|
| 0–10 | **$STAFFA 3.2× in two days**, já no 1º quadro; depois a linha do preço desde que ele entrou na lista ($21,3 mil → $66,8 mil, máximo $82,6 mil) |
| 10–18 | **$PRISM 2.7× in three days** ($24,2 mil → $64,4 mil, máximo $84,4 mil) |
| 18–26 | **$DARWIN 2.1× in four days** ($177 mil → $366 mil, máximo $543 mil) |
| 26–41 | *Three signals. One list.*: os três voam para o lugar deles no mapa, os outros 41 aparecem e o mapa vira o site de verdade. *The Top Tokens.* |
| 41–59 | *The top ten*: dez cartões, do 10º ao 1º, com valor e variação de 24 h |
| 59–68 | *Ten devs. Not one sold.* |
| 68–79 | O site no celular, rolando a lista. *Always live.* |
| 79–91 | Mandy, NEXORA, nexorapons.app, @nexora_Pons |

- **Como os três foram escolhidos (sem opinião):** o preço de agora de cada um dos 44 tokens da lista dividido pelo preço de quando ele entrou nela; os três maiores. A hora e o preço da entrada são os que os robôs gravaram
  (`entries.py` lê o histórico do branch `nexora-radar-state`), nunca estimados.
- **O que a tela diz junto:** são os melhores 3 de 44, e 29 dos 44 valem menos do que quando entraram. O máximo nunca aparece sem o valor de agora. "Not a recommendation."
- **"Ten devs. Not one sold."** = a leitura dos robôs naquela hora (`dev: CLEAN` nos dez).
- Retrato único dos dados: 27/12/2026, 7:19 PM ET. As telas do site usam exatamente essas respostas, com o relógio da página nessa hora.
- $OCTIO e $DAVE não têm tese escrita; o tipo deles está no `art.py` (do site do projeto e do nome do token).

## Refazer com os sinais de outro dia
```
export NXV_WORK=/tmp/work
git clone --filter=blob:none --no-checkout --single-branch -b nexora-radar-state URL /tmp/state
python3 entries.py /tmp/state radar/top10.json & python3 entries.py /tmp/state radar/base.json & wait      # ~2 min
python3 data.py                    # os números; mostra a lista inteira na ordem (--keep = o mesmo retrato de novo)
node shots.js map & for k in 0 1 2; do node shots.js phone $k/3 & done; wait
python3 art.py; python3 score.py   # fotos dos tokens e cartões; música
python3 ../scan-day-video/mandy.py scan wave 4.6@0.7 $NXV_WORK
node rec.js preview 0,9,16,33,57,65          # quadros por batida → prev/
JOBS=4 node rec.js all NEXORA-Best-Signals-Top-Tokens-en.mp4      # ~2 min
```
Ao mudar os tokens, conferir no `film.js`: `LOOK` (as cores dos três) e `TINT` (as cores dos cartões). Precisa de `fluidsynth`, `musescore-general-soundfont-small`, `scipy`, `soundfile`, `opencv-python-headless` e `pillow`.
As fotos (`img/`) e o som (`audio/`) não vão para o repositório. O kit do desenho é o `core.js` do `../top10-video`; o da música, o `score.py` do `../scan-day-video`.
