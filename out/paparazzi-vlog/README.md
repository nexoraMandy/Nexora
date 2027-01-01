# MANDY'S VLOG: a Mandy foi pega pelo Paparazzi (01/01/2027)

O dono: "O site divulgou a gente, faça um vídeo da Mandy mostrando isso no formato de vlog e mostrando o site deles também"; "Faça algo com base no site deles, veja se não está confundindo"; "Continue fazendo o vídeo então".

`NEXORA-Mandys-Vlog.mp4`: 64 s, em pé (1008×1792, 30 quadros por segundo), inglês, com a voz dela e legendas. O arquivo daqui é a cópia leve; o inteiro foi mandado no chat. **Fora do site.** O texto de cada cena, o que é verdade na tela e a legenda do post: `ROTEIRO.md`.

- **A cara é a do site deles** (papel creme, tinta, vermelho, filetes duplos), e as páginas são capturas do site no ar naquele dia. O nome do jornal é MANDY'S VLOG: nunca imitar uma notícia deles.
- **A cidade é curta e sempre com o endereço escrito** ("A GAME INSIDE THEIR SITE"): sem isso ela confunde.
- **É anúncio pago, e o vídeo diz:** a palavra SPONSORED do post deles, o carimbo, e NOW ADVERTISING ON PAPARAZZI.FUN no fim.
- Bordões: "Let's find something interesting." e "Here's what I found.".

## Refazer
O rosto dela é o da série (`mandy-series`, no branch `claude/brave-wozniak-lb3za0`; o `README.md` de lá diz como montar o ambiente: `env.sh`, os modelos, a foto `b07`). `EVEN=1` em tudo.
1. `lines.py` (as 13 gravações já estão em `vo/`), `act.py` (o que ela diz e faz em cada tomada), `caps.py` (as legendas, palavra por palavra).
2. Os rostos: `move.py`, `keys.py`, `faces.py gen i 4`, `mend.py base` e `part`, `film.py part` e `track`. **Quatro processos de rostos enchem a memória de 16 GB: o passo seguinte só depois que eles acabam.**
3. `her.py WORK part i 4`: ela no quarto, com a luz e o filtro da série → `WORK/h/`.
4. `film/rec.js WORK part i 4`: as páginas do jornal com ela dentro → `WORK/v/`. Ao lado de `stage.js`, em `WORK`: as capturas (`rh-pc.png`, `rh-ph.png`, `adv-pc.png`, `adv-city.png`, `menu.png`, `strip.png`, `post.png`, `card.jpg`, `city.png`, `ours.png`) e as fontes (`node_modules/@fontsource`: playfair-display, libre-franklin, newsreader, caveat).
5. `mix.py PASTA` (música: CITY POP e, na cidade, SYNTHWAVE, do rádio do site, a 120) e `join30.sh` da série.

**Capturar o site deles:** bloquear `/impressions` e `/clicks` (gastam as visualizações pagas) e olhar o que mais aparece na tela: numa das telas da cidade há um telão com notícia de guerra, que ficou fora do quadro; e a etiqueta POLICE PATROL do jogo, cortada no zoom, virava ICE PATROL: foi tirada da imagem (`city.png`).

**A boca foi medida no filme pronto:** nos 50 M, B e P ela fecha no mesmo instante da voz (com 50 ms de atraso ou de adianto a medida já piora três vezes).
