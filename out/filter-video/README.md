# NEXORA, "Stopped at the Door" (27/12/2026)

`NEXORA-Stopped-At-The-Door-en.mp4`: 71 s, 1920×1080, 60 qps, em inglês, com a voz da Mandy, 120 BPM. Pedido do dono: as maiores altas das últimas 24 h, quantos tokens ficaram de fora antes e depois de
entrar no site, quantos deram lucro e o filtro aprimorado (rug rápido sai na hora, red flag, a carteira perde ponto, o dev fica no arquivo), "no estilo do site, mas sem mostrar o site".

| Segundos | O que aparece |
|---|---|
| 0–4 | a Mandy abre a mão: cinco bolhas, cinco notas (A D E F A) |
| 4–13 | $PRISM +110%, $SORI +104%, $NTR +81%: o preço de verdade, no auge e agora |
| 13–17,6 | as cinco maiores altas, lado a lado, descendo do auge até agora |
| 17,6–30 | o filtro: 576 pontos, quatro portões (mercado, pool, contrato, dev), 515 caem, 61 passam pela porta |
| 30–45 | o mapa: o radar lê os 61 de novo e de novo; $JELLY (uma carteira ligada ao dev vendeu); 19 caem, 42 ficam, 17 acendem em verde |
| 45–47,6 | a peneira ganha malhas mais finas |
| 47,6–53,2 | o tapete é puxado, o alçapão abre, RED FLAG; quanto tempo três de verdade duraram no site: 16, 26 e 36 minutos |
| 53,2–57,2 | as carteiras que compraram perdem pontos; a ficha do dev ($BENI) é datilografada e carimbada |
| 57,2–65,2 | o escritório da Mandy detetive, **só aqui**: os papéis vão para a gaveta DEVS ON FILE; um token novo chega e a digital é a mesma |
| 65,2–71 | NEXORA, LIVE ON PONS, nexorapons.app |

## Os números (corte: 26/12/2026, 9:36 PM ET)
- **576 = 515 + 61.** 345 da Robinhood (a lista do radar com as regras do robô, naquela hora) e 170 da Base (a última busca do `base_live.py`) nunca entraram; 61 estiveram na lista do site nas 24 h.
- **61 = 42 + 19.** 19 saíram depois de entrar; 42 continuam. Dos 42, **17 estão acima e 25 abaixo** do preço de 24 h antes (ou de quando entraram). O vídeo mostra os 25.
- **As altas** são do preço de 24 h antes (ou da entrada) até o ponto mais alto, sempre com o NOW ao lado. Cada auge aparece em várias leituras seguidas do robô (não é um pico solto).
- **$JELLY:** `0xdc04…d5af`, que recebeu tokens do dev `0x25e3…7d3d`, vendeu 1,25% às 4:50 PM ET; o robô tirou o token às 4:57 PM. **$BENI:** o dev `0xf99f…9cf9` vendeu 3,71% às 2:57 PM ET; ficha aberta às 3:02 PM.
- **$BQC 16 min** (o dinheiro do pool acabou), **$NEWEDEN 26 min** e **$AGTC 36 min** (o preço despencou).
- A divisão dos 515 entre os quatro portões é ilustração (um token quase sempre falha em mais de um): o vídeo não diz quantos caíram em cada um. Nada de pesos nem cortes (Fase V).
- **"Rugs fast → red flag":** hoje, venda do dev, liquidez retirada ou problema no contrato tiram o token de vez; queda forte do preço tira na hora, mas como "mercado fraco", e ele pode voltar.
- **O arquivo do dev:** a ligação com outro token aparece no arquivo de caso (`case_files` no `top10.py`). Hoje ela informa; só reprova sozinha quando a carteira já esvaziou outro pool (`LINKED_TO_RUG`) ou lançou
  tokens demais (`DEV_SHARED_DEPLOYER`).
- **"The wallets caught in it lose points":** hoje só acontece se a carteira perdeu dinheiro no token, na próxima leitura dela; não há desconto próprio por ter entrado num rug.
- Os três pontos acima viraram objetivo do dono em 27/12/2026 (seção OBJETIVO no `CLAUDE.md`).
- Carteiras aparecem só pelo endereço curto. $YB aparece com letras (a foto dele é de uma pessoa).

## Voz e som
- 16 falas gravadas na ElevenLabs (716 caracteres; `voice.py`, em `audio/vo/`) e 2 bordões das gravações do site: "Here's what I found." e "The dev sold through a side wallet. Out.". **Não gravar de novo.**
- `score.py`: música própria. As notas das altas são o preço de cada token; cada ponto do filtro tem o seu toque no instante em que cai (`hits.js` pergunta ao próprio filme); a música é puxada junto com o tapete.
  No escritório toca a banda do MANDY FILES (`assets/band/`) e os ruídos são os daquela página (`foley.js`).

## Fazer de novo
```
export NXV_WORK=/tmp/work; mkdir -p $NXV_WORK
for p in present wave finger_up thinking; do python3 ../scan-day-video/mandy.py scan $p 5 $NXV_WORK; done; python3 noir.py $NXV_WORK look_l snap wink   # a Mandy sem fundo e a detetive
python3 hist.py; python3 funnel.py; python3 data.py $NXV_WORK/hist.pkl $NXV_WORK/funnel.json $NXV_WORK/logos                    # os números (de outro dia: conferir as frases)
python3 cues.py; node render_sfx.js rise pulse hum tick metal wallet token swoosh rev err blip swell chime; node foley.js; node hits.js; python3 score.py
node rec.js preview 1.6,27.6,63.2; python3 sheet.py folha.jpg 1.6,27.6,63.2 3                                                  # quadros soltos, em segundos
JOBS=4 node rec.js all NEXORA-Stopped-At-The-Door-en.mp4                                                                       # ~7 min; o arquivo publicado foi comprimido de novo (libx264 -crf 18.5): 102 → ~50 MB
```
Precisa de `fluidsynth`, `musescore-general-soundfont-small`, `scipy`, `soundfile`, `opencv-python-headless` e `pillow`. Desenho: `kit.js` (ferramentas), `film1.js` a `film3.js` (cenas), `run.js` (legenda e carga).
