# O anúncio no Paparazzi (01/01/2027)

Pedido do dono: tudo o que o formulário do paparazzi.fun pede, em inglês, num arquivo só e com variações. Da primeira frase (DID THE DEV SELL?): "Troque… por algo que remeta a caçador de alfa baseado em smart wallets".

| Opção | Frase da imagem | Headline do formulário |
|---|---|---|
| A | ALPHA HUNTER, a Mandy original no claro | Hunt alpha with smart wallets. |
| B | SMART WALLETS LEAVE TRACKS., no azul do site | See where smart wallets go. |
| C | HUNT THE ALPHA., a detetive do pôster | Your smart wallet detective. |

- **Como o site mostra (lido em 01/01/2027):** no computador, o banner 14:1 no topo e a quadrada na lateral. **No celular o banner não aparece:** vai a quadrada em 56 px, o nome e só os primeiros ~30 caracteres da headline. Por isso o rosto é grande e as headlines cabem ali (o `finish.py` confere).
- O selo SPONSORED cobre o canto de cima à direita. O site tem tema claro e escuro, e segue o aparelho.
- Até 1 MB por imagem. Nenhuma frase promete ganho: seguir as carteiras perdeu dinheiro na nossa medição.
- **Refazer:** `python3 prep.py && NODE_PATH=$(npm root -g) node render.js && python3 finish.py` (~10 s). Sai também o `.zip`, que não entra no git.
