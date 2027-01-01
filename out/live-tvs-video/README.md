# "Live TVs": as TVs do site lendo tokens, filmadas no site de verdade (1/1/2027)

Pedido do dono: "Faz pra mim um vídeo mostrando essa televisãozinha, só usando o site, abrindo o site, escaneando um token… Mostra que o site mostra as pesquisas ao vivo, abre alguma televisão e mostra o token sendo escaneado. Enquanto o vídeo vai sendo feito, joga um 5CA aleatório aí."

`NEXORA-Live-TVs.mp4`: 65 s, 1920×1080, 60 quadros por segundo, em inglês.

| Segundos | O que aparece |
|---|---|
| 0–5 | START, a página abre, as TVs já trabalhando |
| 5–16 | O terminal da Mandy: o CA colado, a resposta dela, o cartão NA FILA |
| 16–29 | De perto, uma TV por vez: neurônios, uma carteira, $CSM, outra carteira, $NEWEDEN |
| 29–34 | A vez do nosso: $RUBBO aparece na TV 2 no segundo zero |
| 34–50 | Um toque na TV abre a investigação ao vivo, fase por fase |
| 50–57 | REJECTED e o porquê; 24 das últimas 24 carteiras que negociaram ele receberam o primeiro dinheiro da mesma carteira |
| 57–65 | De volta à página, e o nome |

- **Tudo é o site:** a página do repositório, sem nada redesenhado. Nossos são só o cursor, a câmera e as frases.
- **As leituras são de verdade:** seis CAs foram mandados para a fila de nexorapons.app em 1/1/2027, 03:57 UTC, e `capture.py` guardou o que o servidor respondeu (`data/run.json.gz`). O relógio da página é o real; onde ele corre mais, a tela diz SPED UP.
- **Fora do vídeo: $PRIM.** Foi um dos seis, e o nosso filtro recusou por engano (`mintTimeOf` lido como criar tokens, `freezeRenderer` como lista negra, e donos que trancam os próprios tokens lidos como quem não consegue vender). Erro nosso não vira red flag dele; `data.py` tira.
- **$RUBBO, conferido à parte:** `oneHand` do `api/_scan_trades.cjs` às 04:03 UTC: 24 de 24, pagas por `0xb056a54a7cb7aa0ff2b79f163ac676cadd9f6a50`. Endereço não é pessoa.
- **Som, todo do site:** a estação DEEP HOUSE do rádio a 120 por minuto, os efeitos dele no volume real e duas falas da Mandy, quando a página as pede.

## Refazer
```
export NXV_WORK=PASTA                                   # fora do repositório
python3 data.py CAPTURA/run.json ESTATICOS             # só para uma captura nova (capture.py SAIDA lista.json CARTEIRA)
node rec.js look 4,20,40                                # quadros soltos → $NXV_WORK/look
node rec.js dbg 64.9 1                                  # a lista dos sons que a página tocou → sounds.json
BPM=120 node ../scan-video/render_station.js "DEEP HOUSE" 70 $NXV_WORK/audio/deep.f32 64
python3 mix.py                                          # efeitos: render_sfx.js do scan-video em $NXV_WORK/sfxr
JOBS=4 node rec.js all                                  # ~5 min → $NXV_WORK/film/video.mp4
ffmpeg -i $NXV_WORK/film/video.mp4 -i $NXV_WORK/audio/mix.wav -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart NEXORA-Live-TVs.mp4
```
Serve para outro token: nova captura, `CA` e os tempos no `film.js`. `clock.js` tem dois relógios: o do filme (animações) e o da página (datas e perguntas ao servidor), que pode correr mais depressa.
