# THE DOUBLE: como refazer

Filme de abertura do caso 014 (102,4 s, 1920×1080, 30 quadros por segundo, inglês). O roteiro cena por cena: `ROTEIRO.md`. `NEXORA-The-Double-en.mp4` é a versão compactada; a inteira vai para o dono e não entra no repositório.

- **`ball.js`** são as peças novas: o relógio que anda (`clock`), o espelho que mostra outra pessoa (`mirror`, `shatter`: cada caco leva o seu pedaço da imagem), a dança em pares na batida (`dance`), os cartões que desdobram (`card`), a esteira e os carimbos (`belt`, `stamper`), a parede de caixas de correio (`boxes`), a bolsa (`purse`) e os fogos (`fireworks`). O salão, os mascarados e os lustres são os de `../strings-attached/props.js`.
- **`doubles.js`** desenha a sósia, antes do filme: a mesma Mandy, virada, guardada como luz (não como imagem pronta) para acender de verdade dentro do espelho. **`her.js`** é a Mandy e a luz dela, para os dois.
- **`film.js`** é o filme. Ele mede quanto cada coisa anda na tela (`often`) e desenha de 6 a 22 vezes cada quadro, para o borrão nunca virar uma fila de cópias. Atrás dela o baile é pintado de novo a cada quadro, por isso os lustres e os pares se mexem fora de foco.
- **`music.py`** é a música nova, TWO OF HER, com os instrumentos de `../last-show/band.py`; **`tinvoice.py`**, o salão que conta (sem custo); **`mix.py`**, os ruídos e a mixagem.
- **`acting.py`** é a atuação (`f…` = Mandy, `d…` = a sósia); **`say.py`** e `vo/`, as cinco falas novas (44 créditos).

```
. env.sh                                   # como em ../mandy-3d/README.md: NXV_OV, NXV_MODELS, NODE_PATH
NXV_WORK=<rostos> BENCH=<poses> ./faces.sh          # ~35 min, três processos de 3 GB. Nunca junto com o render
NXV_WORK=<rostos> BENCH=<poses> NXV_VO=vo python3 acting.py sync      # a boca contra cada letra; `mouth` mede abertura, dentes e brilho
NXV_WORK=<filme> OVER=<poses> PAGE=doubles.html node rec.js clip d3,d4,d5 0/1       # a sósia; 0/4 … 3/4 em quatro janelas
NXV_WORK=<filme> python3 tinvoice.py && python3 lines.py && NXV_BAND=<band> python3 music.py && python3 mix.py
NXV_WORK=<filme> OVER=<poses> ./sheet.sh folha.jpg 3.5,16.05,71.2        # quadros soltos; cena com ela: segundos (n + .5) / 30
NXV_WORK=<filme> OVER=<poses> PAGE=lab.html Q=what=works node rec.js preview 0   # uma peça sozinha: hall, clock, card, works, boxes, purse, arch, fire
NXV_WORK=<filme> OVER=<poses> ./render.sh 4                                # ~4 h em quatro núcleos, sem placa de vídeo: 31 a 40 s por quadro com ela, 4 a 14 s sem
NXV_WORK=<filme> node rec.js join && python3 ../../scripts/pack_video.py NEXORA-The-Double-en.mp4
```

`<filme>/tex` é um link para `<rostos>/tex`, `<filme>/skin.png` para o de lá e `<filme>/node_modules` para o que tem o three.
