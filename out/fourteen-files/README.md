# FOURTEEN FILES: como refazer

O filme de Ano-Novo do MANDY FILES (89,6 s, 1920×1080, 30 quadros por segundo, inglês). O roteiro cena por cena: `ROTEIRO.md`. `NEXORA-Fourteen-Files-en.mp4` é a versão compactada; a inteira vai para o dono e não entra no repositório.

- **`desk.js`** são as peças novas: o computadorzinho de válvula (`computer`: o desenho de cada caso do site aparece no vidro como fósforo âmbar), o teclado com a tecla vermelha NEXT, o calendário que solta a folha, as 25 pedras de dominó (`tiles`), a ordem que assina sozinha (`order`), o pão fatiado (`bread`), os pratinhos (`dish`), as mãos (`hands`: de luva, ou no fim de um braço telescópico de latão), a janela da noite, o papel picado e a placa em que a Mandy aparece atrás da mesa (`plateOf`).
- **`film.js`** é o filme. `wide` é a câmera de todo caso: perto do vidro enquanto se lê o nome, e para trás com o que saiu dele. `fly` tira uma coisa do vidro e põe na mesa. `all` põe os catorze casos juntos (quietos, esperando a meia-noite, ou dançando). As peças dos casos vêm dos filmes deles (`../the-boss`, `../last-show`, `../strings-attached`, `../the-suitcase`, `../the-double`).
- **`watch.js`** desenha a Mandy que olha de trás da mesa, antes do filme: 144 quadros, ida e volta, guardados como luz.
- **`music.py`** é a música nova, AULD LANG SWING, com os instrumentos de `../last-show/band.py`: a melodia de *Auld Lang Syne* (domínio público) escondida num swing em ré menor até a meia-noite. **`tinvoice.py`** são os robôs que contam (sem custo); **`mix.py`**, os ruídos e a mixagem.
- **`acting.py`** é a atuação (`g1` a `g6`). Nenhuma fala nova: todas já estavam gravadas, e o filme não gastou crédito.
- **`patch.sh`** refaz só os primeiros quadros de alguns pedaços e põe no lugar.
- **Regra do começo de cada caso:** primeiro o nome inteiro no vidro, sozinho; só quando o vidro ondula (0,23 s depois) a peça sai dele. Conferir o primeiro quadro dos catorze: no 004 as mãos nasciam já na frente do nome.
- `rec.js` serve cada arquivo daqui e, o que não houver, de `../the-double` e das outras pastas.

```
. env.sh                                   # como em ../mandy-3d/README.md: NXV_OV, NXV_MODELS, NODE_PATH
NXV_WORK=<rostos> BENCH=<poses> ./faces.sh          # ~35 min, três processos de 3 GB. Nunca junto com o render
NXV_WORK=<rostos> BENCH=<poses> python3 acting.py sync      # a boca contra cada letra; `mouth` mede abertura, dentes e brilho
NXV_WORK=<filme> OVER=<poses> PAGE=watch.html Q=nm=4 SC=.5 node rec.js clip g6 0/1       # ela atrás da mesa; 0/2 e 1/2 em duas janelas
NXV_WORK=<filme> python3 tinvoice.py && python3 lines.py && NXV_BAND=<band> python3 music.py && python3 mix.py
NXV_WORK=<filme> OVER=<poses> ./sheet.sh folha.jpg 11.4,24.05,74.65        # quadros soltos; cena com ela: segundos (n + .5) / 30
NXV_WORK=<filme> OVER=<poses> PAGE=lab.html Q=what=pc node rec.js preview 0   # uma peça sozinha: pc, glass, tiles, order, bread
NXV_WORK=<filme> OVER=<poses> ./render.sh 4                                # quatro núcleos, sem placa de vídeo
NXV_WORK=<filme> node rec.js join && python3 ../../scripts/pack_video.py NEXORA-Fourteen-Files-en.mp4
```

`<filme>/pic/001.jpg` a `014.jpg` são os desenhos dos casos no site (`assets/mfc/`; o 008, a capa do filme dele). `<filme>/dbl/d5` é a sósia de `../the-double`. `<filme>/tex`, `skin.png` e `node_modules` são links, como lá.
