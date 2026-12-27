# A foto do link do site (27/12/2026)

Pedido do dono: "O site da Nexora tá sem foto, me dê fotos legais para usar, algo que represente bem o app".

| Foto | Cena no `scene.html` | O que mostra |
|---|---|---|
| `NEXORA-Link-1-Cover.jpg` | A | o nome bem grande e a Mandy na frente, como capa de revista |
| `NEXORA-Link-2-In-Her-Hand.jpg` | B | o mapa de carteiras na palma da mão dela |
| `NEXORA-Link-3-Neuron.jpg` | C | a tela dos neurônios de perto |
| `NEXORA-Link-4-The-App.jpg` | D | o app no celular (telas de verdade, de 27/12) |

- **Regras do desenho:** nada escrito nos 18% de baixo à esquerda (o X põe o título da página ali), letras que dá para ler num cartão de celular, nenhum número que envelhece em destaque.
- **Refazer:** `python3 ball.py && python3 mandy.py && NODE_PATH=$(npm root -g) node render.js A B C D && python3 post.py A B C D` (~40 s). Sai `big_X.jpg` (2400×1260), `og_X.jpg` (1200×630) e `cards.jpg` (como fica no X).
- **Trocar a foto do site:** copiar o `og_X.jpg` escolhido para `og.jpg` na raiz e rodar o build (`scripts/link_photo.py` dá a ela um endereço novo).

## A foto do link do MANDY FILES (`mandy-files/`, 27/12/2026)

Pedido do dono: "Agora vamos montar um do Mandy files".

| Foto | Cena | O que mostra |
|---|---|---|
| `MANDY-FILES-Link-1-The-Board.jpg` | E | irmã da capa: ela no meio do quadro de detetive, o fio vermelho ligando as fotos dos casos |
| `MANDY-FILES-Link-2-The-Match.jpg` | F | o rosto dela na luz do fósforo |
| `MANDY-FILES-Link-3-Neon.jpg` | G | o letreiro do fim dos filmes e ela na luz dele |
| `MANDY-FILES-Link-4-Cut-Paper.jpg` | H | papel recortado, como na abertura |

Refazer, dentro da pasta: `python3 prep.py && NODE_PATH=$(npm root -g) node render.js E F G H && python3 post.py E F G H`. A escolhida (`og_X.jpg`) vira `og-mandyfiles.jpg` na raiz; o endereço novo sai sozinho do `wallet-rainbow/deploy.mjs`.
