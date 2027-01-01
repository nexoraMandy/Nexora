# "Inside the TVs": a câmera entra nas TVs do site, e lá dentro há um modelo 3D do sistema (1/1/2027)

Pedido do dono: "Faz 3 vídeos entrando nas tvs e em cada vídeo um modelo 3d mostrando sistema funcionando".

Três filmes, 1920×1080, 60 quadros por segundo, em inglês, sem voz. Os três começam na página do site, voam até uma TV, atravessam o vidro, e no fim a câmera recua e o modelo volta a ser a TV na parede.

| Filme | TV | O modelo | O que ele mostra |
|---|---|---|---|
| `NEXORA-Inside-TV-1-The-Brain.mp4` (26,5 s) | 1, os neurônios | Um cérebro | Cada célula é uma carteira; cada faísca, uma negociação. Duas ou mais no mesmo token: dourado. No fim, 8 dias inteiros (2.311 negociações de 89 carteiras) |
| `NEXORA-Inside-TV-2-The-Scanner.mp4` (27 s) | 2, um token sendo lido | Uma linha de cinco portões | O $RUBBO passa por mercado, venda, quem negocia, o dev e as carteiras dele, e cai no poço: REJECTED, 106 segundos |
| `NEXORA-Inside-TV-3-The-Watch.mp4` (27 s) | 4, o robô da lista da Base | Um relógio mecânico | Os 11 tokens da lista em volta do mostrador, lidos um a um. Às 11:56 algo se mexe no $QBOT; às 12:04 ele sai, e os outros sobem |

## O que é de verdade
- **A página** é o site, filmado quadro a quadro com as respostas que o servidor deu (`data/now.json.gz` e o `run.json.gz` do `out/live-tvs-video`).
- **Cérebro:** `data/brain.json`, as operações que o robô anotou de 24/12 16:47 a 1/1 13:18 UTC. O encontro dourado: 11 carteiras compraram o mesmo token em 45,6 minutos, em 25/12 às 13:22 UTC. O token não é citado. O lugar de cada célula no cérebro é nosso.
- **$RUBBO** (Ink, `0x17b829f13303186c5974c70e0718fe170e099d46`): a leitura da fila em 1/1/2027. Conferido à parte, no mesmo dia: 24 de 24 pagas pela mesma carteira; o teste de venda devolve 0,1% do dinheiro; a posição que tem quase toda a liquidez do pool é da
  carteira do dev (`node check/liquidity.cjs`). O site do projeto mostra este contrato: é o original.
- **$QBOT** (Base, `0xb200000000000000000000b7fff6908221a6111b`): em 30/12 era o nº 2. A carteira `0x1cb0…3690` tinha vendido em 29/12 (11:55 e 13:38 UTC); em 30/12, 11:56:22, recebeu tokens de uma carteira ligada a quem pagou o dev, e isso fez dela uma carteira do lado dele. O robô
  tirou o token às 12:04:26. **A carteira do dev não vendeu:** nunca escrever que vendeu. Dos 41 tokens com esse nome, este é o primeiro.
- **Duas moedas do relógio não têm nome** (`unproven` no `data/watch.json`): $FOLIUM e $C. Há muitos tokens com o mesmo nome e ninguém prova qual é o original.
- Estar na lista não é sinal de compra, e os três filmes dizem isso no fim.

## Como funciona
- `portal.mjs`: a passagem. A página é uma parede e a TV, uma janela nela; a mesma conta dá a câmera para a página e para o mundo de dentro.
- `films.js`, `site.js`: qual TV, e a gravação da página na ida e na volta (`$NXV_WORK/site`).
- `engine.js`: luz, metal, vidro, chão que reflete, câmera por pontos, foco, borrão de movimento e as frases. Tudo sai só do tempo, então os quadros podem ser feitos em qualquer ordem. `parts.js`: peças comuns (anéis, caixas, moedas gravadas).
- `brain.js`, `scanner.js`, `watch.js`: os três mundos. Serve para outro filme: um mundo novo = um arquivo desses, com `F.keys` (câmera), `F.world` (o que se mexe) e `F.words`.
- `brain.py` faz o modelo do cérebro do zero (`brain.bin`, inteiro no repositório); `brain_data.py` põe as operações nele.
- `mix.py`: o som, todo do site: as estações SYNTHWAVE, TECHNO e ORCHESTRAL do rádio a 120 por minuto e os efeitos dele. Do lado de fora do vidro a música fica abafada, e abre quando a câmera entra.

## Refazer
```
export NXV_WORK=PASTA                                      # fora do repositório
for n in 1 2 3; do node site.js rec $n in; node site.js rec $n out; done      # três por vez, não mais: cada um usa ~4 GB
for s in SYNTHWAVE:synth TECHNO:techno ORCHESTRAL:orch; do BPM=120 node ../scan-video/render_station.js ${s%%:*} 32 $NXV_WORK/audio/${s##*:}.f32 29; done
                                                           # efeitos: render_sfx.js do scan-video em $NXV_WORK/sfxr
python3 mix.py 1                                           # o som do filme 1
SUB=4 COLS=2 node rec.js still 1 quadros.jpg 6.2 13.5      # quadros soltos
./prev.sh 1 6                                              # o filme inteiro, rápido e grosseiro
SUB=6 ./render.sh 1 2 3                                    # todos os quadros (~30 a 45 min por filme em 4 núcleos); rodar de novo completa o que faltar
./join.sh 1 The-Brain                                      # junta imagem e som; depois, python3 scripts/pack_video.py
```

## O que ensinou
- Duas superfícies no mesmo lugar chiam, e só aparece de perto: conferir em tamanho real, não na folha de quadros pequenos.
- Cada palavra precisa de um escuro embaixo: num mundo que se mexe, o fundo bom de um quadro é o ruim do seguinte.
