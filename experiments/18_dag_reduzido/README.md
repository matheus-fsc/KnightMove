# 18 — Tamanho intrínseco do DAG de fronteira dos tours (DAG reduzido)

Pergunta: o conjunto dos tours fechados do cavalo num tabuleiro h×L é representado exatamente por
um DAG em camadas de estados de fronteira (o método de fronteira do `tmE.c`). Qual é o tamanho do
**menor** DAG em camadas que representa esse conjunto, e como ele cresce com L e com h? No 6×6 só
cerca de 0,6 % dos estados alcançáveis sobrevivem à poda (exp. 15). Isso indica que o objeto
intrínseco é muito menor que a fronteira bruta?

**Resposta curta: não, longe das bordas.** Em regime, o DAG reduzido tem largura constante por
coluna, mas é só cerca de 1,7 vez menor que a fronteira bruta e cerca de 1,15 vez menor que a
fronteira podada. Os 0,6 % do 6×6 são efeito de tabuleiro curto: toda camada fica a no máximo
3 colunas de uma das bordas.

## Definições (o que exatamente foi medido)

- **Variáveis e ordem.** Cada aresta de cavalo é uma variável 0/1, na ordem do `tmE.c`: coluna a
  coluna e, dentro da coluna c, as arestas que terminam em c. Primeiro vêm as de (c−2, linha ±1),
  depois as de (c−1, linha ±2). Por coluna são `ne` = 6, 14 e 18 posições para h = 3, 5 e 6. Nas
  colunas 0 e 1 há posições de arestas que não existem; elas são forçadas a 0.
- **Camada (j, t)** = os estados antes da decisão da aresta t da coluna j. A camada (j, 0) é a
  fronteira B_j, depois do deslocamento da coluna j−2. O estado é o do `tmE`/`amostrador.c`
  (graus e pareamento das pontas, 4 bits por casa, mais o bit "ciclo fechado").
- **alc**: estados alcançáveis a partir do estado inicial, sem poda.
- **poda**: alcançáveis **e** co-alcançáveis, isto é, de onde existe ao menos um completamento até
  o estado final.
- **red** (QOBDD, DAG quase-reduzido): de baixo para cima, dois nós da mesma camada são fundidos
  se têm o mesmo par (classe do filho-0, classe do filho-1). Os nós mortos formam a classe 0. Por
  indução, isso funde exatamente os estados com o mesmo conjunto de completamentos (a mesma
  "função resto"). Pelo teorema de Myhill–Nerode, red(i) é o número de quocientes à esquerda não
  vazios da linguagem dos tours por prefixos de comprimento i. Logo é a largura da camada i do
  **menor DAG em camadas determinístico** para esta ordem de variáveis, e não depende da
  codificação dos estados.
- **zdd**: nós do QOBDD cujo filho-1 não é o terminal 0. A regra de supressão de zeros apaga os
  nós com filho-1 = ⊥. Uma família com filho-1 ≠ ⊥ na camada i tem um conjunto que contém a
  variável i, então não aparece em outra camada. Por isso, a soma de zdd sobre as camadas é o
  número de nós não terminais do ZDD reduzido de Minato. Não aplicamos a regra de BDD (apagar nó
  com filho-0 = filho-1): aqui ela nunca se aplica, porque todo tour tem exatamente h·L arestas.
  Logo o ROBDD tem o mesmo tamanho do QOBDD, a menos das posições forçadas.
- **total**: soma de cada medida sobre as camadas de arestas reais. Isso é o número de nós do DAG.

## Validação

- **Contagem.** O número de caminhos aceitos no DAG reduzido, calculado em u128 exato sobre as
  classes, bate com:
  - os valores conhecidos de 6×6 (9862), 6×7 (1 067 638), 6×8 (55 488 142), 6×10, 6×12 e 6×16
    (OEIS A175881, já conferidos em `confere_A175881.log`);
  - 3×10 = 16 e 3×12 = 176 (A070030);
  - 5×6 = 8, 5×8 = 44 202 e 5×10 = 13 311 268 (A175855; valores de memória, coerentes com o
    contador).

  6×20 = 276 453 522 147 273 309 254 029 785 276, com log10 = 29,44162, igual ao do exp. 15 (e
  N(6×20)/N(6×19) ≈ 64,08). Os 5×L com L ≥ 12 não foram conferidos contra fonte externa. O 5×40
  (≈ 3,12·10^38) está perto do limite de u128 (3,4·10^38): a extrapolação a partir do 5×30 indica
  que não houve estouro, mas não está provado.
- **Redução.** `valida_reducao_6x6.py` enumera os 9862 tours com `core/knight_tours.py`, que é
  independente do método de fronteira. Ele conta em Python, pela definição, os conjuntos-resto
  distintos em cada uma das 108 camadas. **red e zdd batem em todas as camadas**
  (`validacao_reducao_6x6.json`).
- **Poda.** A soma das fronteiras podadas no 6×6 dá 6713, igual ao `amostrador.c`.

## Resultados

Dados completos (por camada) em `saidas/saida_RxL.txt` (linhas
`CAM R L j t real alc poda red zdd`) e o resumo em `resultados.json`.

### Fronteira B_j no regime (meio da faixa) e máximo sobre todas as camadas de aresta

| h | medida | fronteira em regime | máx. por camada | nós por coluna em regime (Δtotal/ΔL) |
|---|---|---|---|---|
| 3 | alc | 163 / 104 (período 2) | 217 | 818,5 |
| 3 | poda | 83 / 74 | 129 | 550 |
| 3 | red | 69 / 69 | 105 | 497,5 |
| 3 | zdd | 39 / 30 | 60 | 287,8 |
| 5 | alc | 38 820 / 28 128 (período 2) | 74 906 | 569 048 |
| 5 | poda | 22 137 / 19 707 | 40 293 | 358 676 |
| 5 | red | 21 023 / 19 394 | 32 591 | 312 711 |
| 5 | zdd | 15 272 / 11 979 | 22 456 | 187 713 |
| 6 | alc | 788 220 | 1 718 077 | 18 381 029 |
| 6 | poda | 503 936 | 960 816 | 12 087 080 |
| 6 | red | 497 579 | 751 976 | 10 711 575 |
| 6 | zdd | 365 478 | 541 801 | 6 872 199 |

Os valores de regime saem de 3×40, 5×40 e 6×20. Δtotal/ΔL foi calculado entre 3×30 e 3×40, entre
5×30 e 5×40 e entre 6×16 e 6×20. No 6×20 as fronteiras 10 a 14 são idênticas nas quatro medidas,
e no 5×40 as fronteiras 8 a 34 repetem com período 2.

### Por tabuleiro (máximo por camada, todas as camadas; total de nós em camadas reais)

| tabuleiro | máx alc | máx poda | máx red | máx zdd | total alc | total poda | total red | total zdd |
|---|---|---|---|---|---|---|---|---|
| 5×6 | 32 026 | 8 | 6 | 3 | 342 294 | 315 | 208 | 92 |
| 5×8 | 64 414 | 3 442 | 2 326 | 1 317 | 1 385 026 | 93 890 | 45 630 | 20 435 |
| 5×10 | 74 906 | 24 725 | 18 199 | 10 763 | 2 523 122 | 559 828 | 407 217 | 223 439 |
| 5×12 | 74 906 | 32 614 | 27 572 | 16 136 | 3 661 218 | 1 258 867 | 1 018 411 | 588 634 |
| 5×16 | 74 906 | 40 293 | 32 591 | 22 456 | 5 937 410 | 2 693 569 | 2 269 253 | 1 339 483 |
| 5×20 | 74 906 | 40 293 | 32 591 | 22 456 | 8 213 602 | 4 128 271 | 3 520 095 | 2 090 335 |
| 6×6 | 882 120 | 3 607 | 1 939 | 1 237 | 13 200 106 | 119 239 | 56 003 | 20 940 |
| 6×7 | 1 620 580 | 50 655 | 23 741 | 13 029 | 30 647 792 | 1 287 872 | 590 054 | 252 528 |
| 6×8 | 1 704 309 | 175 142 | 138 324 | 88 627 | 48 907 845 | 4 954 258 | 2 720 331 | 1 369 769 |
| 6×10 | 1 718 042 | 862 138 | 660 142 | 457 662 | 85 657 222 | 24 741 916 | 19 026 375 | 11 384 141 |
| 6×12 | 1 718 077 | 950 583 | 744 701 | 534 709 | 122 419 280 | 48 849 060 | 40 349 279 | 25 046 339 |
| 6×16 | 1 718 077 | 960 816 | 751 976 | 541 801 | 195 943 396 | 97 197 292 | 83 195 355 | 52 534 985 |
| 6×20 | 1 718 077 | 960 816 | 751 976 | 541 801 | 269 467 512 | 145 545 612 | 126 041 655 | 80 023 781 |

(3×L: ver `resultados.json`.)

### Leituras

1. **Largura constante em regime, nas três medidas.** A taxa de crescimento da largura por
   coluna é exatamente 1: período 1 para h = 6 e período 2 para h = 3 e 5. O tamanho total cresce
   linearmente em L, com o incremento por coluna da tabela. Não há surpresa nisso: com h fixo, o
   espaço de estados é finito, e a poda e a redução só podem diminuir a largura. A informação nova
   são as constantes.
2. **A redução encolhe pouco em regime.** Por coluna em regime:

   | h | red/alc | red/poda | zdd/red |
   |---|---|---|---|
   | 3 | 0,61 | 0,90 | 0,58 |
   | 5 | 0,55 | 0,87 | 0,60 |
   | 6 | 0,58 | 0,89 | 0,64 |

   Quase todo o ganho vem da poda, isto é, de jogar fora estados sem completamento. A fusão por
   função resto acrescenta só 10–13 %. Estados de fronteira distintos e vivos quase sempre têm
   conjuntos de completamentos distintos. Com isso, a codificação do `tmE` já é praticamente
   mínima: cerca de 1,15 vez acima do mínimo de Myhill–Nerode.
3. **Os 0,6 % do 6×6 são efeito de borda.** No 6×6, o máximo por camada cai de 882 120
   (alc) para 3 607 (poda) e 1 939 (red), uma razão de cerca de 450. No 6×8 a razão alc/red já é
   12, e no 6×10 é 2,6. Nos tabuleiros curtos, a passada para frente gera os estados do regime sem
   saber que a faixa acaba 2–3 colunas depois, e quase nenhum deles fecha a tempo. O ganho aparece
   só nas camadas perto da borda direita.
4. **Descrição mínima do conjunto de tours de largura 6.** Como as camadas do meio se repetem, o
   conjunto {tours de 6×L : L ≥ 1} é aceito por um autômato determinístico em camadas cujo laço de
   regime tem cerca de 1,07·10^7 nós por coluna. Os nós se dividem por camada de aresta: máximo de
   7,5·10^5 e média de cerca de 5,95·10^5 por camada. A isso se somam transientes de borda. Na
   versão ZDD, o laço tem cerca de 6,9·10^6 nós por coluna. Só medimos que as contagens se
   repetem, não que as camadas sejam isomorfas como grafos.
   É o mínimo **para esta ordem de varredura**; outras ordens dão outros números (exp. 16).

### Crescimento com h e estimativa para h = 7 e 8

Razões entre alturas (red em regime):

| razão | fronteira | máx. por camada | nós por coluna |
|---|---|---|---|
| 3 → 5 (duas linhas) | ≈ 290 (≈ 17 por linha) | 310 (≈ 17,6 por linha) | 629 (≈ 25 por linha) |
| 5 → 6 | 23,7 – 25,7 | 23,1 | 34,3 |

O fator por linha **aumenta** com h, como na fronteira bruta: cerca de 20 vezes por linha para alc
(exp. 15). A razão red/alc do máximo por camada é 0,435 em h = 5 e 0,438 em h = 6, praticamente
constante. Estimativas, **não medidas**:

- **h = 7.** O alc do 7×L é conhecido: fronteira de 12,2 M / 16,1 M e máximo por camada de
  39,2 M, segundo `faixas_R7`. Com red/alc ≈ 0,44, o red fica em torno de 1,7·10^7 no máximo por
  camada e em torno de 6–9·10^6 na fronteira. Com o fator 5 → 6 de cerca de 25–30, o máximo seria
  1,9–2,3·10^7. Por coluna, seriam cerca de 4·10^8 nós (fator 35–40 sobre 1,07·10^7). Não rodamos:
  a expansão de uma coluna do 7×L passa de 3 GB e de 60 s só na passada para frente.
- **h = 8.** A fronteira bruta extrapolada no exp. 15 é de 3–4·10^8. Com red ≈ 0,44–0,6·alc, o
  red fica na ordem de 2·10^8 na fronteira, 4–7·10^8 no máximo por camada e cerca de 10^10 nós por
  coluna. A 8–16 bytes por nó, isso dá 10^2 GB por coluna.

**O 8×L em regime não fica viável usando o DAG reduzido.** A redução ganha um fator
constante de cerca de 1,7 sobre a fronteira bruta, contra os cerca de 20–30 por linha a mais. Além
disso, construir o DAG reduzido exige antes a expansão para frente da fronteira bruta.

**O 8×8 é outro caso.** Ali todas as camadas ficam a no máximo 4 colunas de uma borda, e o
fenômeno do item 3 deve ser forte. Por simetria, a largura podada na coluna 4 é limitada,
grosseiramente, pela fronteira para frente da coluna 4 (10,3 M, medida no exp. 15). A fronteira
para trás tem o mesmo tamanho a menos da codificação, e isso não foi verificado. Para aproveitar
isso é preciso uma construção que não gere as colunas 5–8 para frente sem poda, por exemplo
encontro no meio ou construção de cima para baixo com poda pelos dois lados. Não implementamos.

## Prior art

Nada aqui é novo como método:

- **BDD e ZDD.** Bryant (1986) introduziu os BDDs, e Minato (1993) a regra de supressão de zeros
  (ZDD).
- **Método de fronteira.** A construção de ZDDs de ciclos e caminhos pelo método de fronteira é o
  algoritmo SIMPATH de Knuth (TAOCP 4A, §7.1.4). A generalização "frontier-based search" é de
  Kawahara, Inoue, Iwashita e Minato (2017), com a biblioteca Graphillion de Inoue, Iwashita,
  Kawahara, Minato e outros. Iwashita et al. usaram o método para contar caminhos e ciclos em
  grades. Sekine, Imai e Tani (1995) já usavam essas ideias.
- **Tours do cavalo com OBDDs.** Löbbing e Wegener (1996) contaram os tours do 8×8 com OBDDs.
- **Redução e Myhill–Nerode.** Nesses sistemas, a redução de nós depois (ou durante) a busca por
  fronteira é padrão. O fato de o QOBDD ser o autômato mínimo em camadas, com largura igual ao
  índice de Myhill–Nerode por nível, é folclore de BDD. Ver a discussão de "quasi-reduced" e
  "profile" em Knuth, §7.1.4.

`docs/prior-art.md` não trata de BDD/ZDD. **Não reivindicamos novidade.** O que este
experimento acrescenta são as constantes medidas para o grafo do cavalo em faixas de altura 3, 5 e
6, e a constatação negativa de que a redução quase não encolhe o objeto em regime. Não procuramos
na literatura se perfis de QOBDD/ZDD para tours do cavalo já foram publicados.

## Arquivos

| arquivo | o que é |
|---|---|
| `dag.c` | alcançáveis, podados, QOBDD e ZDD por camada, em pedaços com pontos de verificação em disco |
| `roda.sh` | roda um tabuleiro em pedaços de P colunas (binário e pontos de verificação no scratchpad) |
| `resume.py` | agrega `saidas/*.txt` em `resultados.json` e confere N contra valores conhecidos |
| `valida_reducao_6x6.py`, `validacao_reducao_6x6.json` | conferência independente de red e zdd no 6×6, pela definição |
| `saidas/saida_RxL.txt` | dados brutos por camada (3×10–40, 5×6–40, 6×6/7/8/10/12/16/20) |
| `resultados.json` | resumo |

```sh
gcc -O3 -march=native -o $S/dag dag.c
S=$S sh roda.sh 6 20 7        # ~140 s no total, pedaços de ≤ 25 s, pico de 274 MB
python resume.py saidas/saida_*.txt > resultados.json
python valida_reducao_6x6.py saidas/saida_6x6.txt validacao_reducao_6x6.json
```

## Limitações

- **Uma única ordem de variáveis** (a do `tmE`). O QOBDD mínimo depende da ordem, e outra ordem
  pode ser bem melhor ou pior.
- **O mínimo medido é o determinístico em camadas** (QOBDD/ZDD). DAGs não determinísticos ou sem
  camadas podem ser menores, mas não medimos.
- **h = 7 e 8 são extrapolações de três pontos** (h = 3, 5 e 6; h = 4 não tem tours). O fator por
  linha cresce com h, então a extrapolação é incerta, provavelmente para baixo.
- **N sem conferência externa.** Os 5×L com L ≥ 12 só foram conferidos contra o próprio contador.
  O 5×40 está perto do limite de u128.
- **Regime por contagem.** "Regime" quer dizer contagens idênticas entre colunas. Não verificamos
  que as camadas sejam isomorfas.

## Veredito

**Negativo para a esperança de compressão, positivo como medição.**

- **Largura constante.** Em regime, o DAG reduzido tem largura constante por coluna (período 1 em
  h = 6, período 2 em h = 3 e 5). Para h = 6, ele tem cerca de 1,07·10^7 nós por coluna (QOBDD) ou
  6,9·10^6 (ZDD), com no máximo 7,5·10^5 nós por camada.
- **Pouco ganho.** Isso é só cerca de 1,7 vez menor que a fronteira bruta e cerca de 1,15 vez menor
  que a podada. A codificação de fronteira do `tmE` já fica perto do mínimo de Myhill–Nerode
  depois da poda.
- **Origem dos 0,6 %.** O 0,6 % do 6×6 é efeito de borda de tabuleiro curto, e não indica um
  objeto intrínseco pequeno.
- **Crescimento com h.** O tamanho mínimo cresce cerca de 17–25 vezes por linha de altura, e o
  fator aumenta com h.
- **Estimativas.** Para 7×L, cerca de 2·10^7 nós por camada. Para 8×L, cerca de 5·10^8 por camada
  e cerca de 10^10 por coluna. **O 8×L em regime não fica viável pelo DAG reduzido.** O 8×8
  quadrado pode ganhar muito com a poda pelos dois lados, mas isso exige outra construção, que não
  implementamos.
