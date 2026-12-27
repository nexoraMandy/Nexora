# MANDY 3D: a detetive do MANDY FILES, melhorada etapa por etapa

A partir de 27/12/2026 este é o modelo de referência da Mandy em 3D. Nada daqui está no site: a página MANDY FILES continua com os clipes de antes até o dono aprovar a troca.

## Decisões do dono (27/12/2026)
- "A Mandy 3d é só o do files, as outras são pré renderizadas."
- "A Mandy de terno é feia quero a do sobretudo."
- Pele só em claro e escuro: "combina com a fotografia e identidade, além de disfarçar imperfeições". Nada de cor na pele.
- "Quero manter o aspecto mais frio e ameaçador da Mandy files."
- "Não altere nada no site, vamos trabalhar aqui com calma e no longo prazo."
- "Importante que a boca fique sincronizada, lembrando que a cada animação gerada novas animações vão sendo adicionadas e geradas, auto aprimoramento."
- "Veja se as animações tem os mesmos trejeitos da Mandy antiga, como a piscada, que vinha junto de um leve sorriso de canto de boca e a leve abaixada de cabeça."

## Etapas
| Nº | O que é | Situação |
|---|---|---|
| 1 | Rosto fiel ao oficial, com a frieza na expressão | feita na bancada; depois de ver o rosto e as três animações, o dono respondeu "Continue para a etapa 2" |
| 2 | Luz vermelha com sombra (o risco no nariz) | feita na bancada, esperando o dono |
| 3 | Pele: relevo fino, poros, passagem da luz (sem cor) | esperando |
| 4 a 11 | Sobretudo legível, olhos, cabelo, luvas, reflexos, expressões, regravar os clipes, pôsteres | esperando |

## Etapa 1: o que mudou
| O quê | Antes | Agora | Arquivo |
|---|---|---|---|
| Foto de base | `b05`, a pose mais brava das 18 do terminal | `b16`, séria e reta, com os olhos no mesmo encaixe (chapéu, cabelo e casaco continuam servindo) | `base.py` → `marks.json` |
| Proporção em 3D | O relevo empurrava o rosto para a lente e deformava de perto | O ponto que o relevo traz para a frente é recolhido na mesma medida: de frente, valem as proporções da foto em qualquer distância | `lens()` no `mandy.js` |
| Sobrancelha | Dois blocos chapados, refeitos a cada quadro | Os pelos da foto, tirados uma vez só e levados pelos pontos do rosto; pontas que afinam | `hairs()` no `face.py`, `lashes` no `mandy.js` |
| Cílios | Compridos e iguais, de boneca | Mais curtos e desiguais | `mandy.js` |
| Boca | Batom além do canto, vinco escuro, boca aberta cinza por dentro | O vermelho acaba onde o lábio acaba, escuro atrás dos dentes | `tuck()`, `corner()`, `gloss()` no `face.py` |
| Fala | Metade das palavras saía de boca fechada | As letras mandam: a boca abre em cada vogal, fecha em M, B e P, encosta os dentes no S, fecha entre as frases e quando a fala acaba | `mouth()`, `spoken()`, `SHUT` no `perform.py` |
| Piscadela | — | No fim do teste, com a harpa dos filmes (gravação de verdade, domínio público) | `wink` em `SHOTS`, `wink.py` |
| Repouso | Neutro | **Frio**: sobrancelha baixa, pálpebra pesada, boca firme, queixo para baixo. Vale em toda tomada; `cold=0…1` em `SHOTS` diminui | `COLD` no `perform.py` |
| Roupa | O modelo nascia de trench, camisa e gravata | Nasce sem nada disso; `wear(M, 'overcoat')` | `mandy.js`, `wardrobe.js` |

**Distância até o rosto oficial** (`measure.py`, 203 pontos, rosto neutro, câmera de rosto):

| Medida | Antes | Agora |
|---|---|---|
| Nariz, comprimento | +13,9% | +2,3% |
| Nariz, largura | +0,1% | −2,0% |
| Boca, largura | −4,1% | −1,6% |
| Boca, altura no rosto | +9,1% | +2,3% |
| Lábios, espessura | −5,3% | −1,1% |
| Olhos, abertura | +7,8% | +0,6% |
| Sobrancelha até o olho | −15,3% | −3,2% |
| Queixo | +2,2% | +1,7% |

Antes e depois: `ref/etapa-1.jpg`. Em movimento: `ref/etapa-1-movimento.mp4` (16,8 s: `x1` com uma fala que já existia e a piscada com harpa, `scan` e `brow`).

**Correção da auditoria:** ela dizia que o nariz 3D era uns 15% mais largo. Medido direito, a largura já estava certa; o errado era o comprimento (14%), herdado da foto `b05`.

**O que ainda se vê, e é de outra etapa:** o risco vermelho no nariz (2), o corte reto do cabelo junto ao rosto e a franja sem as frestas da foto oficial (6), a gola e o pescoço (4).

O pelo da sobrancelha não treme: diferença entre quadros seguidos, já sem o movimento, em níveis de 255 (refeita a cada quadro: 3,3; presa ao rosto: 1,9; a pele parada dá 1,0).

## Etapa 2: a luz vermelha
**A causa:** só o abajur tinha sombra. As duas luzes laterais (a vermelha e a dourada) atravessavam a cabeça, o cabelo e o chapéu: pintavam o lado do nariz, o pescoço e a parte de dentro da gola do lado errado.

| O quê | Agora | Arquivo |
|---|---|---|
| Sombra | Cada luz lateral tem o seu mapa de sombra. Quem a para é só a Mandy (`BODY`): rosto, cabelo onde ele está pendurado naquele quadro, chapéu, pescoço, gola, braços. Parede de cenário não conta, senão ela ficaria no escuro | `sides()`, `stopR`, `stopS` no `gfx.js`; `fall` no `mandy.js` |
| Lugar da luz | Atrás do ombro, não mais ao lado: desenha o contorno (cabelo, ponta da aba, ombro) e não toca no rosto. É o `red()` do `gfx.js`, **o padrão para todo filme novo**. Mais perto do lado do que −0,5 em z ela volta a pegar no nariz, com sombra e tudo | `red()` no `gfx.js` |
| Força | 2,5 vezes a de antes, porque agora só cai na borda | `red()` |
| Fios do cabelo | A luz forte mostrou uma trama pontilhada na borda: fios mais finos que um pixel, metade claros e metade escuros. Agora, quanto mais fino que o pixel, mais igual aos vizinhos ele fica | `vf` no `mandy.js` |
| Serrilhado, na imagem toda | A suavização das bordas usava o pixel da imagem final e não o que é desenhado: com `SC=.5` perdia metade do efeito | `jx`, `jy` no `gfx.js` |

**Medido** (`red.py`, nove poses; pele com vermelho em cima): antes, de 29,6% a 33,0%; agora, 0,0% em todas, com o contorno no lugar. O teste reprova acima de 1% e também se o contorno sumir (os dois testados). As medidas do rosto da etapa 1 continuam as mesmas (a maior distância é 2,9%).

No filme (504 quadros) também não aparece vermelho no rosto, e a cintilação da borda vermelha do cabelo caiu de 0,093 para 0,054 do brilho dela.

Antes e depois: `ref/etapa-2.jpg`. Em movimento: `ref/etapa-2-movimento.mp4` (as três animações da etapa 1; a luz de antes aparece no primeiro segundo e meio).

**Visto do ponto da luz** (`eye` na bancada: o que se vê dali é o que ela acende), apareceram dois defeitos das costas, que nenhuma câmera de frente mostra: uma fresta vertical no cabelo de trás (etapa 6) e um buraco de borda serrilhada entre a gola e as costas do casaco (etapa 4). Corrigir antes de qualquer cena por trás dela.

## Biblioteca de animações (cresce a cada uma)
Regra do dono: cada animação feita entra aqui e ajuda a próxima. Nova animação = uma entrada em `SHOTS` (`acting.py`) + uma linha nesta tabela, com o que ela ensinou; o que melhorou nela é aplicado também nas anteriores.

| Nome | O que ela faz | Som | Boca | O que ensinou |
|---|---|---|---|---|
| `x1` (7 s) | Ergue a aba, encara, diz "Names can be faked. Addresses can't.", olha de lado, volta e pisca um olho, como no `wink` do site: a cabeça sobe um nada, abaixa de leve, e o olho fecha na volta, com o canto da boca já erguido | Voz + harpa (`wink.py`) | OK | A boca tem de seguir as letras da gravação, não só o volume da voz: o volume deixava metade das palavras de boca fechada. Na piscada a cabeça abaixa, mas o olho só fecha quando ela já está voltando, senão a aba esconde o gesto. Os cílios são refeitos junto com as poses (`acting.py poses` já faz, e `test-rec.js` não filma com cílios velhos): uma vez ficaram soltos do olho |
| `scan` (5,4 s) | Semicerra os olhos e observa ao redor: um lado, o outro, e volta para você (de `look_l`, `look_r` e `idle2` do site) | — | Sem fala | Os olhos vão antes e a cabeça chega ~0,5 s depois; juntos, pareceria um boneco virando |
| `brow` (4,4 s) | Uma sobrancelha sobe, o queixo recua, os olhos passam por você e voltam: ela está pesando o que ouviu | — | Sem fala | O modelo só erguia as duas sobrancelhas, e as duas sumiam atrás da franja: `arch()` no `face.py` ergue só a do lado da luz, e os pelos vão junto |

**Trejeitos da Mandy antiga:** o roteiro dos 37 clipes do site (cabeça, olhos, rosto, cada um com a sua hora) está no `acting.py` de `out/mandy-site/` (branch `claude/stoic-ramanujan-l9nbma`). Animação refeita aqui parte de lá, descontando a frieza que o rosto novo já tem no repouso (`COLD`: a cabeça já está 2,5° mais baixa).

**Toda fala passa pelo `python3 sync.py` antes de seguir.** Ele lê os rostos já desenhados e confere, letra por letra: aberta em cada vogal, fechada em M, B e P, parada antes e depois da fala, e **fechada sempre que ela não diz nada**, também nas animações sem fala. Reprova quando a voz sai 0,15 s do lugar (testado para os dois lados) quando a boca não abre e quando os lábios se separam sem fala (foi assim que pegou a boca entreaberta depois da piscada). Serve para qualquer fala nova em inglês. **Em português ainda falta ligar:** o reconhecimento das letras (`align.py`) é do inglês; o site já tem as duas línguas pelo `out/mandy-site/lips.py` (branch `claude/stoic-ramanujan-l9nbma`).

## Refazer (tudo sem placa de vídeo)
1. `PART=face bash setup.sh PASTA; PART=js bash setup.sh PASTA; source PASTA/env.sh` (~3 GB).
2. Sobretudo: `uv venv -p 3.13 v; uv pip install -p v bpy numpy scipy scikit-image; for p in overcoat overcoat_front roll pack; do v/bin/python wardrobe.py $p; done` (~1 min 30).
3. `python3 base.py` (a foto ampliada, o relevo, `marks.json`).
4. **Bancada, imagem parada:** `python3 bench.py rest cold` e `node shots.js SAIDA '{"k":"cold","v":"face"}'`. `k` = expressão (`KEYS` no `bench.py`), `v` = câmera e `l` = luz (`bench.js`; `red` e `side` acendem uma luz só; `eye` olha do ponto da luz). ~10 s por imagem.
5. **Medir:** `node shots.js SAIDA '{"k":"rest","v":"face","l":"flat","sp":0,"n":"flat"}'` e `python3 measure.py SAIDA/flat.jpg`.
   **Medir o vermelho na pele:** as fotos `POSE_flat` e `POSE_red` de cada pose (o comando está no `red.py`; ~35 s para nove poses, com `SC=.4 N=3`) e `python3 red.py SAIDA cold k_left …`.
6. **Bancada, movimento:** `STEP=2 bash faces.sh` (a tomada `x1` do `acting.py`, ~5 min; não rodar outra coisa de rosto junto, a memória não dá), `python3 sync.py` e `FULL=1 FPS=30 SC=.5 node test-rec.js ord=x1 0 7 teste.mp4 6` (6 amostras: com 3 o cabelo cintila; em pedaços de ~40 quadros, 4 por vez, ~16 min para os 16,8 s) (ou `ord=scan`, `ord=brow`). O som da piscadela: `python3 wink.py "PASTA/band/sgossner/vcsl/Chordophones/Composite Chordophones/Concert Harp" piscadela.wav`.

Regra de trabalho: uma mudança por vez, sempre com a mesma câmera, pose e luz, e o antes e o depois lado a lado. Cenários, robôs e música dos filmes continuam em `../strings-attached/`; para um filme novo, juntar as cenas de lá com esta Mandy.
