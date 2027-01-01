# O anúncio no Paparazzi (01/01/2027)

Pedido do dono: tudo o que o formulário do paparazzi.fun pede, em inglês, num arquivo só e com variações. Da primeira frase (DID THE DEV SELL?): "Troque… por algo que remeta a caçador de alfa baseado em smart wallets".

**Headline** (o dono pediu "uma headline mais completa"): "Hunt alpha with smart wallets. Check the dev before you buy." (60 de 60; no celular aparece a primeira frase inteira).

| Opção | Frase da imagem |
|---|---|
| A | ALPHA HUNTER, a Mandy original no claro |
| B | SMART WALLETS LEAVE TRACKS., no azul do site |
| C | HUNT THE ALPHA., a detetive do pôster |

- **Como o site mostra (lido em 01/01/2027):** no computador, o banner 14:1 no topo e a quadrada na lateral. **No celular o banner não aparece:** vai a quadrada em 56 px, o nome e só os primeiros ~30 caracteres da headline. Por isso o rosto é grande e as headlines cabem ali (o `finish.py` confere).
- O selo SPONSORED cobre o canto de cima à direita. O site tem tema claro e escuro, e segue o aparelho.
- Até 1 MB por imagem. Nenhuma frase promete ganho: seguir as carteiras perdeu dinheiro na nossa medição.
- **Refazer:** `python3 prep.py && NODE_PATH=$(npm root -g) node render.js && python3 finish.py && python3 png.py` (~10 s). Saem também os `.zip`, que não entram no git.
- **PNG** (`PNG/`, `png.py`): todas abaixo de 1 MB; a quadrada da C vai a 1000×1000 por causa do grão. `page/index.html` é a página com um botão que salva as 6 de uma vez, sem zip (o dono: "Não me manda em zip quero baixar tudo com 1 clique"): `/ad` no site de testes deste ramo. O `wallet-rainbow/deploy.mjs` só a põe na prévia da Vercel, nunca no site oficial. Uma página do Claude (artifact) salva um arquivo por toque, por isso não serve para isso.
