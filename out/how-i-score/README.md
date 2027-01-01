# HOW I SCORE A WALLET: o vídeo que explica a nota das carteiras (proposta, 01/01/2027)

O dono: "estão me pedindo aqui um vídeo para esclarecer como que funciona a pontuação das wallets. Não precisa ser 100% técnico, nem expor algo que seja para roubar minha fórmula… formato 3D, mostrando as carteiras sendo analisadas… um pouco do site, elas entrando, saindo, mostrando o grupo de wallet sendo formado… Fala para mim como você vai fazer esse vídeo".

**Só o storyboard está feito.** O filme espera o OK dele. Em pé, inglês, ~70 s, com a Mandy original em close (a da série) e a voz dela.

| Segundo | Cena |
|---|---|
| 0 | Dez carteiras que ganharam US$ 951 mil em 30 dias; nenhuma está no mapa |
| 6 | A Mandy na frente das 6.996 carteiras lidas |
| 13 | Uma carteira aberta: cada bolinha é uma compra que ela já vendeu (27 ganhou, 17 perdeu) |
| 21 | As cinco perguntas, em palavras |
| 33 | A caixa fechada: entram as respostas, sai a nota |
| 39 | A resposta do gancho: as dez compram o mesmo token no mesmo segundo |
| 49 | O grupo se forma e vira o mapa do site (6.996 › 135 › 69) |
| 58 | Uma sai, outra entra. "A score is a record. Not a promise." |

## O que o vídeo não diz
- Nenhum peso, corte, mínimo ou conta; nem quantas compras juntas fazem um grupo.
- De quem são as dez carteiras: endereço não é pessoa. Só que elas se movem juntas (em três tokens, as dez compraram no mesmo segundo).
- Nada que convide a copiar uma carteira: seguir as compras delas deu prejuízo na nossa medição.

## Refazer
`python3 data.py` (números; **rodar de novo no dia de gravar**, a lista muda) → `node rec.js board PASTA 1 2 3 4 5 6 7 8` → `node sheet.js PASTA FOLHA.jpg`. `her.webp` é um quadro da Mandy da série, só para o storyboard; `site.webp`, a página do site num iPhone.
