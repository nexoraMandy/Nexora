# THE SUITCASE — o caso 009, fechado (29/12/2026)

Pedido do dono: "Não precisa [refazer o THE FASTEST HAND], apenas feche mais um caso".

`NEXORA-The-Suitcase-en.mp4`: 62 s, inglês, 1920×1080, 30 quadros por segundo. É o primeiro filme com a boca consertada (a do THE FASTEST HAND, sem os defeitos). O roteiro, cena a cena, está no `ROTEIRO.md`.

- **Todo número** sai de `data/research/suitcase-close-2026-12-29.json` (`scripts/radar/case_suitcase.py`, 29/12/2026, 06:50 UTC). "104 sentaram, 97 saíram com menos" vale para os 1.248 tokens lidos troca por troca, e a tela diz isso.
- **Um contrato, não uma mala só:** o dinheiro de três quantias (3,513421, 3,211342 e 7,513421 ETH) é o mesmo; o da de 3,248413 (6.084 tokens) nunca encostou nas outras. O que vale para os 16.216 é o contrato, e é isso que a tela diz.
- **O que o filme não diz:** quem carrega a mala. Por isso ela anda na mão de uma luva com a manga que some no escuro. Nada liga esta mala aos robôs do caso 013: não usar os bonecos de lata aqui.
- **"The dev never sold" é verdade:** ele nunca vende o token; ele tira a liquidez. O bordão existe para inocentar, e aqui a frase seguinte vira ele do avesso.
- **O nome copiado (HELP) é de outra pessoa,** que não tem culpa: o letreiro da esquerda diz THE ORIGINAL e a hora em que ele abriu antes.
- **Bordões:** "Follow the money.", "Names can be faked. Addresses can't." e "The dev never sold.".

| Arquivo | O que é |
|---|---|
| `theatre.js` | o teatro: a mala (tampa, fechos, forro, moedas de ether), a cortina, as luzes da ribalta, o letreiro, o estrado, as luvas brancas, as cadeiras, o corredor de portas |
| `film.js`, `film.html` | as cenas (as letras, a pasta e o carimbo vêm de `../fastest-hand`; a plateia de máscaras, de `../mandy-3d/props.js`) |
| `acting.py`, `faces.sh`, `lines.py` | a atuação da Mandy, os rostos, o segundo de cada palavra |
| `say.py`, `vo/` | as três falas novas dela (ElevenLabs, só em inglês), duas tomadas de cada; as outras já estavam gravadas no site |
| `mix.py` | a banda do site, as vozes, a harpa da piscada e os ruídos feitos aqui (a palma da plateia é junta demais, de propósito) |
| `lab.js`, `look.sh`, `sheet.sh` | a bancada do teatro e as folhas de prova |
| `rec.js`, `cut.json`, `render.sh` | a gravação em pedaços |
| `patch.py` | limpa, num pedaço já gravado, uma lâmpada do fundo que aparece por uma fresta do cabelo (`c6`: `patch.py …/20.mp4 17 33 1112 640 54 50`; `c5`: `…/18.mp4 0 18 622 765 72 75`; `c3`: `…/14.mp4 40 70 710 803 38 84`) |

Gravação: quatro navegadores ao mesmo tempo, ~2 h (as cenas com a Mandy levam ~30 s por quadro; as do teatro, 1 a 9).

## Refazer
O ambiente é o de `../mandy-3d` (o `README.md` de lá). `python3 acting.py takes`, `./faces.sh` (~45 min), `python3 acting.py sync`, `python3 lines.py`; depois `./look.sh SAÍDA 640 3 4 1.2 5.6 …` (provas), `./render.sh 4`, `python3 mix.py`, `node rec.js join`.
- O `sync` acusa o `c6`: a primeira metade daquela fala é dita com ela fora de cena.
- **O que ensinou:** olhar que atravessa a tela faz ela piscar sozinha; numa cena curta, `stare=True`. Close com a cabeça baixa: a câmera desce junto, senão a aba tapa os olhos. Rosto virado num close: uma mecha da nuca pode pegar a luz vermelha e aparecer como um risco atrás do queixo; no `c2` ele sumiu com a câmera mais à esquerda.
