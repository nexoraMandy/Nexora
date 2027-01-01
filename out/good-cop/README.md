# GOOD COP, BAD COP: as duas Mandys no mesmo interrogatório (01/01/2027)

O dono: "Faz um vídeo engraçado usando bumper mostrando a Mandy e a detetive Mandy usando as 2 estéticas". **Fora do site.** Em inglês, em pé (1008×1792, 30 quadros por segundo, o que o X aceita), 35,5 s. `NEXORA-Good-Cop-Bad-Cop.mp4` é a cópia leve; a inteira foi mandada no chat e se refaz como está embaixo.

**A ideia:** o policial bom e o policial mau são a mesma pessoa. A Mandy de moletom azul e a detetive do MANDY FILES interrogam uma baleia ("whale" = quem tem muito dinheiro em cripto), que é uma boia de piscina: ela só sabe sorrir e guinchar. A mesa, a baleia e o enquadramento são os mesmos nas duas salas; só o mundo muda, num corte seco. E quem estoura a baleia é a boazinha.

O *bumper* é o daqueles cartões de madrugada da TV: preto, letra pequena, um segundo de jazz, corte morto (`out/mandy-bumper`, no branch da série, foi o primeiro).

| Segundo | Quem | O que acontece |
|---|---|---|
| 0–2 | boa | "Hi, I'm Mandy." A etiqueta de festa diz *HELLO, I AM THE good cop*. A baleia guincha |
| 2–3,5 | má | O abajur acende. "Talk." Na tela: *bad cop.* |
| 3,5–5 | boa | "Juice?" A caixinha diz *for whales* |
| 5–7,5 | má | "Where were you during the dump?" O jazz para; a baleia guincha; ela fecha os olhos |
| 7,5–9 | cartão | *he says he was swimming.* |
| 9–11 | má | "Doesn't add up. Try again." A baleia sua |
| 11–13,5 | boa | "Breathe with me." Ele respira mais do que ela e incha |
| 13,5–15,5 | cartão | *hour three.* / *he wants his lawyer.* |
| 15,5–18 | má | O advogado é a mesma baleia, pequena, de gravata e maleta. "A copy." |
| 18–20,5 | boa | "Let me show you." Ela abre a tampa |
| 20,5–24,5 | os dois mundos | A baleia voa pelas duas salas e pelo cartão *please stand by.*, e leva as letras junto |
| 24,5–26,5 | má | Cai no chapéu da detetive, ainda sorrindo. "Back already?" |
| 26,5–31,5 | as duas, tela dividida | Chove moeda do lado da boa: "Here's what I found." A má: "You're getting the hang of this. Should I be worried?" |
| 31,5–34 | boa | "Hi, I'm Mandy.", agora para o advogado |
| 34–35,5 | cartão | *she's the good one.* |

Nenhum token é citado, nada promete alta, e a baleia não é ninguém. Bordões: "Here's what I found." e "Back already?".

## A voz
Quatro falas novas, só em inglês, com o resto do crédito do mês (`say.py`, guardadas em `vo/`): "Talk.", "Where were you during the dump?", "Oops!" e "Juice?". As outras são gravações do site, com corte. A detetive soa 6% mais grave e dentro de uma sala (`mix.py`), menos no bordão, que nunca muda.

## O que é novo aqui (serve para outro filme)
- **A baleia** (`whale.py`): uma boia de piscina feita por conta: cinco quantidades de ar, solda, dobras, válvula com tampa e o rosto impresso no plástico. Os mesmos pontos servem para o Blender (sala clara) e para o three.js (escritório).
- **A baleia murcha no chapéu** (`drape.py`): a pele é aberta como um molde, com o rosto no meio e no tamanho certo, e vestida na copa do chapéu de verdade. A primeira tentativa foi um tecido simulado que caía: amassava o rosto, e o rosto é a piada.
- **A mesa clara** (`table.py`, Blender): cada estado diferente é desenhado uma vez só (`states.py` tira os repetidos da lista de `plan.py`).
- **Os sons da borracha** (`rubber.py`): guincho, sopro, tampa, ar saindo e a queda, tudo feito aqui, sem gravação.
- **Jazz em pedaços de um segundo** (`jazz.py`), cortado exatamente onde a imagem corta; a música da sala clara é a AKU AKU BEAT do site e volta no mesmo compasso.

## Refazer
Precisa do motor da série (branch `claude/brave-wozniak-lb3za0`: `mandy-series`, `mandy-presents`, `mandy-room`, `mandy-set`, com o `film.patch` de `../coffee-first`), de `out/mandy-3d` e de `out/mandy-kit/setup.sh`. Variáveis: `NXV_WORK` (pasta de trabalho), `NXV_VO` (gravações), `KIT3`, `SERIES`, `ACT` (esta pasta).
1. **A baleia:** `whale.py paint AZUL.png`, `whale.py paint whale-noir.png noir`, `whale.py points whale`; o chapéu sai de `rec.js eval` e vai para `drape.py HAT.json whale-noir.png limp`.
2. **A má:** `acting.py takes`, `gen x i 3`, `tex x i 3`, `poses`, `sync` (~530 rostos, 35 min), `lines.py`; depois `OVER=<poses> Q=nm=5 node rec.js part i 3`. Para ver um instante: `rec.js preview 2.6167`. **Peça sempre o meio de um quadro** (n/30 + 1/60): a textura do rosto só existe ali.
3. **A mesa:** `states.py states.json`, `SCALE=.7 SPP=14 table.py PASTA states.json i 4` (229 desenhos, ~20 s cada).
4. **A boa:** `phones.py learn cmudict.dict hi juice oops …`, `words.py`, `keys.py 3`, `faces.py gen i 3` (379 rostos), `mend.py base | part | judge`, `film.py one 1` e depois `track | part`; `common.py` esta pasta `WORK part i 4`.
5. **O som:** `BPM=120 node ../base-video/render_station.js "AKU AKU BEAT" 40 aku.f32 37`, `jazz.py PASTA`, `mix.py WORK PASTA`.
6. **Juntar:** `join.py WORK NXV_WORK NOME.mp4`; `python3 scripts/pack_video.py out/good-cop/NOME.mp4`.

## Legenda para postar
```
We found a whale.

Two cops walked in. One of them brought juice.

Guess which one he should have been afraid of.

$NEXORA
0xe3dc40f3951b4a4079ec689e6e59e57be2707fd6
```
