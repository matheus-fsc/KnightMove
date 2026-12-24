# 17 — As três camadas da obstrução aos flips (linear / grau / conexidade)

**Pergunta.** Um flip troca, num 2-fator F ou num tour T, as arestas de um
ciclo alternante C: F' = F ⊕ C. No 6×6, só com losangos (4-ciclos do grafo do
cavalo), a obstrução aparecia em 3 camadas: **linear** (o span dos losangos tem
codimensão 2, logo há 4 classes), **de grau** (4 classes → 25 componentes nos
2-fatores) e **de conexidade** (25 → 1107 componentes nos tours). Com
losangos e hexágonos, tudo fica conexo. Aqui:

1. qual é o invariante de 2 bits, e se é o (H+, V+) da cadeia de flips;
2. as mesmas camadas em outros tabuleiros, com enumeração completa;
3. se losangos + hexágonos bastam sempre, ou se o conjunto de movimentos cresce;
4. como cada camada cresce.

Prior art (ver `docs/prior-art.md`): flips de faces sobre tours são a
*Z-transformation* de Sheffield (2000), e o espaço de ciclos sobre F₂ e sua
codimensão são o enquadramento *Hamilton space*. Nada aqui é reivindicado como
novo. O que há são medições exatas num grafo específico.

## Arquivos

| arquivo | o que faz |
|---|---|
| `camadas.c` | enumera **todos** os 2-fatores (backtracking por colunas) e marca os tours. Gera os ciclos de 4, 6, 8, … arestas. Calcula o span sobre F₂, as classes (cosets) e as paridades #H+ e #V+. Faz union-find com losangos, depois com losangos+hexágonos, depois soma ciclos de 8, 10, 12 até conectar. Tem modos para dividir a enumeração em partes e gravar/carregar os tours em binário |
| `camada_linear.py` | só a camada linear (sem enumerar estados), de 3×4 até 20×20 → `camada_linear.json` |
| `invariantes_faixas.py` | tenta escrever os invariantes lineares como somas de "faixas" (arestas de um tipo numa linha ou coluna) → `invariantes_faixas.json` |
| `pares_5x6.py` | por que os 8 tours do 5×6 não se conectam: decompõe T ⊕ T' para todo par de componentes diferentes |
| `fat2_original_6x6.py` | cópia do script original do 6×6 (referência; `camadas.c` reproduz todos os seus números) |
| `compacta.py`, `tabela.py`, `tabela.md` | resumem `resultados/` (uma linha JSON por medida, e o `.err` com os tempos) |

Compilação: `gcc -O2 -march=native -o camadas camadas.c` (o binário fica fora da
pasta). Uso: `camadas R C Lmax [modo]`, com R ≤ C.

**Validação.** Os números de tours batem com os valores publicados: 6×6 9862;
5×6 8; 5×8 44.202; 6×7 1.067.638; 5×10 13.311.268; 3×10…3×22 16, 176, 1536,
15.424, 147.728, 1.448.416, 14.060.048. No 6×6, `camadas.c` reproduz o
`fat2.py` original: 36.236 2-fatores; 25 componentes por losangos (4/6/6/9 por
classe); 1107 componentes nos tours, 646 deles isolados; 27,94 e 13,75 trocas
válidas por estado. Ele também reproduz o grau médio 13,75 de
`experiments/14_geometria_flips`.

## 1. O invariante de 2 bits é (#H+ mod 2, #V+ mod 2)

Tipos de aresta, na convenção de `KnightMove-cadeia/.../cadeia_numba.py`
(`Grafo.modo`): **H** anda 1 linha e 2 colunas, **V** anda 2 linhas e 1 coluna.
O sinal é + quando dlin·dcol > 0, ou seja, inclinação positiva.

**Por que os losangos anulam esses funcionais.** Todo 4-ciclo do grafo do
cavalo é um paralelogramo a, b, −a, −b. Isso foi conferido por força bruta: os
48 4-ciclos orientados possíveis são todos dessa forma. Como a e −a têm o mesmo
tipo, cada tipo aparece um número **par** de vezes em todo losango. Logo os
quatro funcionais #H+, #H−, #V+, #V− (mod 2) anulam todos os losangos.

**Por que só 2 são independentes.** Num ciclo, Σ dlin = 0, e dlin é ímpar
exatamente nas arestas H. Então #H ≡ 0, ou seja, #H+ ≡ #H−. Do mesmo modo, com
Σ dcol, sai #V+ ≡ #V−. Restam #H+ e #V+. `camada_linear.py` confirma que eles
são independentes no espaço de ciclos (nenhuma combinação deles é um corte) e
que a codimensão do span dos losangos é exatamente 2. Logo **(#H+ mod 2, #V+
mod 2) é o invariante linear completo**.

No tabuleiro: é a paridade do número de arestas do passeio com inclinação +1/2,
e a paridade das arestas com inclinação +2. As de inclinação −1/2 e −2 têm a
mesma paridade que essas. `invariantes_faixas.py` mostra que nenhuma faixa
isolada (um tipo numa linha ou numa coluna) é invariante. Só a soma sobre todas
as faixas é.

**É o (H+, V+) da cadeia de flips?** Sim, é o mesmo. No 6×6, as 4 classes
lineares dos tours têm 3910 / 2336 / 2336 / 1280 tours, isto é, **0,3965 /
0,2369 / 0,2369 / 0,1298**, as proporções exatas do README da cadeia. (H+, V+)
é constante dentro de cada classe, e classes diferentes têm (H+, V+)
diferentes, em todos os tabuleiros enumerados. Ressalva: na cadeia (losangos +
hexágonos), (H+, V+) **não** é invariante. Dos 616 hexágonos do 6×6, 176 trocam
H+ e 176 trocam V+. Lá ele é um observável de mistura, e não uma obstrução.

## 2. Camadas por tabuleiro (enumeração completa)

"Classes" são as classes lineares ocupadas pelos estados, de 2^codim
possíveis. "Comp. los." é o número de componentes só com losangos, com os
isolados entre parênteses. Trocas são as trocas válidas por estado, em média. A
tabela completa, com histogramas, está em `tabela.md`.

| tab. | conjunto | estados | codim span(los.) | classes ocupadas | comp. los. (isol.) | comp. los. por classe | trocas los. | comp. los.+hex. | trocas los.+hex. | conecta com |
|---|---|---|---|---|---|---|---|---|---|---|
| 5×6 | 2-fatores | 325 | 2 | 4/4 | 10 (2) | 2,2,2,4 | 4,04 | 1 | 16,31 | 4+6 |
| 5×6 | tours | 8 | 2 | **1**/4 | 2 (0) | 2 | 2,00 | **2** | 2,00 | **nenhum ciclo simples** (§3) |
| 5×8 | 2-fatores | 107.188 | 2 | 4/4 | 39 (2) | 8,10,10,11 | 7,61 | 1 | 33,57 | 4+6 |
| 5×8 | tours | 44.202 | 2 | 4/4 | 2183 (1888) | 99,162,934,988 | 3,58 | 1 | 18,22 | 4+6 |
| 5×10 | 2-fatores | 41.471.560 | 2 | 4/4 | 79 (4) | — | 11,41 | não medido | — | — |
| 5×10 | tours | 13.311.268 | 2 | 4/4 | 43.050 (31.372) | 7023,8394,12077,15556 | 5,91 | 1 | 26,98 | 4+6 |
| 6×6 | 2-fatores | 36.236 | 2 | 4/4 | 25 (0) | 4,6,6,9 | 6,21 | 1 | 27,94 | 4+6 |
| 6×6 | tours | 9862 | 2 | 4/4 | 1107 (646) | 228,228,288,363 | 3,13 | 1 | 13,75 | 4+6 |
| 6×7 | 2-fatores | 3.021.208 | 2 | 4/4 | 83 (2) | 12,20,20,31 | 8,97 | 1 | 41,08 | 4+6 |
| 6×7 | tours | 1.067.638 | 2 | 4/4 | 24.451 (18.548) | 4972,6165,6286,7028 | 4,55 | 1 | 21,80 | 4+6 |
| 4×7…4×10 | 2-fatores | 121…22.801 | 5 | **4**/32 | 9 | 1,2,2,4 | 4,4…9,3 | 1 | 10,9…23,6 | 4+6 |
| 4×11, 4×12 | 2-fatores | 142.129; 863.041 | 5 | **4**/32 | 25 | 4,6,6,9 | 10,9; 12,6 | 1 | 28,8; 33,3 | 4+6 |
| 3×12 | 2-fatores / tours | 754 / 176 | 19 | 490 / 96 | 490 / 128 | 1 por classe / ≤ 2 | 0,82 / 0,55 | 1 / 1 | 10,6 / 5,3 | 4+6 |
| 3×14 | 2-fatores / tours | 7361 / 1536 | 23 | 3465 / 864 | 3465 / 960 | 1 por classe / ≤ 3 | 1,39 / 0,79 | 1 / 1 | 14,4 / 7,3 | 4+6 |
| 3×16 | 2-fatores / tours | 94.165 / 15.424 | 27 | 30.061 / 5864 | 30.061 / 7904 | 1 por classe / ≤ 16 | 2,19 / 1,09 | 1 / **9** | 18,2 / 9,0 | 4+6 / **4+6+8** |
| 3×18 | 2-fatores / tours | 1.104.389 / 147.728 | 31 | 245.281 / 45.504 | 245.281 / 60.432 | 1 por classe / ≤ 16 | 2,88 / 1,38 | 1 / 1 | 22,2 / 11,0 | 4+6 |
| 3×20 | 2-fatores / tours | 13.319.603 / 1.448.416 | 35 | 2.022.071 / 332.512 | 2.022.071 / 481.664 | 1 por classe / ≤ 96 | 3,65 / 1,69 | 1 / **11** | 26,2 / 12,9 | 4+6 / **4+6+8** |
| 3×22 | tours | 14.060.048 | 39 | 2.491.584 | 3.757.952 (1.775.680) | ≤ 96 | 1,99 | 1 | 14,79 | 4+6 |

Sem enumerar estados, só a camada linear (`camada_linear.json`): a codimensão do
span dos losangos é **2 em todo tabuleiro com lado menor ≥ 5** testado (5×5,
5×6, …, 6×30, 7×7, 8×8, 10×10, 12×12, 16×16, 20×20). É **5 em 4×n** e **2n − 5
em 3×n**. O span de losangos + hexágonos é o espaço de ciclos inteiro (codim 0)
em **todos** os tabuleiros testados, inclusive 3×4 e 3×n.

Observações:

- **4×n.** A codimensão é 5, mas os 2-fatores ocupam só 4 das 32 classes. Os
  3 funcionais a mais são constantes em todo 2-fator, e na prática o
  invariante ainda tem 2 bits. Parte desses funcionais se escreve como
  paridades de arestas V+ em colunas pares e em colunas ímpares
  (`invariantes_faixas.json`); não foi achada uma descrição completa por faixas.
- **3×n.** Os losangos são poucos e linearmente independentes, e quase tudo é
  linear. Nos 2-fatores, **toda classe ocupada é exatamente uma componente de
  losangos**: a camada de grau é trivial. O número de classes ocupadas cresce
  como o próprio número de 2-fatores (~×8 a cada 2 colunas).
- **Estrutura de produto (só uma observação).** Os números de componentes por
  classe nos 2-fatores, 1,2,2,4 / 4,6,6,9 / 2,2,2,4, têm a forma {a·a, a·b, a·b,
  b·b}. Isso sugere duas contribuições independentes, talvez uma de cada ponta
  do tabuleiro. Essa hipótese não foi testada. Os de 5×8 e 6×7 (8,10,10,11;
  12,20,20,31) não têm essa forma.

## 3. Losangos + hexágonos bastam? Quase sempre, mas não em todo tabuleiro

- **Com lado menor ≥ 5, só o 5×6 falha.** 5×8, 5×10, 6×6 e 6×7 ficam conexos
  com 4+6, tanto nos 2-fatores quanto nos tours. Os 2-fatores do 5×10 não foram
  medidos com 4+6.
- **5×6.** Os 8 tours formam 2 componentes de 4. Acrescentar ciclos de 8, 10 e
  12 não muda nada. `pares_5x6.py` mostra o porquê: nos 16 pares entre
  componentes diferentes, T ⊕ T' tem 20 arestas, é conexo e tem vértices de
  grau 4. Ou seja, **não é um ciclo simples**. Então **nenhum conjunto de flips
  de um ciclo alternante simples, de qualquer comprimento, conecta os tours do
  5×6**. Isso não se resolve acrescentando um tamanho de movimento. Só flips
  compostos, ou passeios por 2-fatores desconexos, conectariam. Os 325
  2-fatores do 5×6 ficam conexos com 4+6.
- **3×n.** 3×10, 12, 14, 18 e 22 conectam com 4+6. **3×16 e 3×20 precisam de
  ciclos de 8**: com 4+6 sobram 48 e 56 tours, em componentes de 4 e 8 tours,
  e com 4+6+8 tudo conecta. O menor tamanho que precisa entrar é 8, e nenhum
  tabuleiro medido precisou de 10.
- **2-fatores:** 4+6 conecta todos em todos os tabuleiros medidos.

O conjunto necessário não cresceu de forma monótona nos dados. Ficou em {4,6},
com exceções isoladas: 8 em 3×16 e 3×20, e "nenhum ciclo simples" no 5×6. Isso
é medição em tabuleiros pequenos, não prova. Não há como dizer, a partir disto,
se aparece um tabuleiro maior que exija 10.

## 4. Como crescem as camadas

| tab. (lado ≥ 5) | tours | camada linear (classes) | camada de grau (comp. 2-fatores por losangos) | camada de conexidade (comp. tours por losangos) | % de tours isolados por losangos | trocas/tour (4+6) |
|---|---|---|---|---|---|---|
| 6×6 | 9862 | 4 | 25 | 1107 | 6,6% | 13,7 |
| 5×8 | 44.202 | 4 | 39 | 2183 | 4,3% | 18,2 |
| 6×7 | 1.067.638 | 4 | 83 | 24.451 | 1,7% | 21,8 |
| 5×10 | 13.311.268 | 4 | 79 | 43.050 | 0,24% | 27,0 |

- **Camada linear.** Tem tamanho fixo de 2 bits, (#H+, #V+) mod 2, em todo
  tabuleiro com lado menor ≥ 5 testado (até 20×20, só pela álgebra linear). Em
  4×n, na prática, também tem 2 bits. Em 3×n não é fixa.
- **Camada de grau.** Cresce devagar: 25 → 39 → 83 → 79 componentes, contra
  estados que crescem 10³×. Em 4×n ela sobe aos degraus (9 → 25).
- **Camada de conexidade.** Em número absoluto, cresce mais ou menos com o
  número de tours. Em proporção, cai: tours por componente passam de 8,9 para
  309, e a fração de isolados de 6,6% para 0,24%.
- **Losangos + hexágonos.** Apagam as três camadas em todos os tabuleiros com
  lado ≥ 5, menos o 5×6. As trocas válidas por tour crescem com o tabuleiro,
  de 13,7 a 27,0.

## Limitações

- 2-fatores do 5×10 com 4+6: não medidos. A execução completa (41,5 M de
  2-fatores, 351 s só de enumeração) foi cortada pelo timeout, depois da
  medida só com losangos. Os tours do 5×10 e do 3×22 foram enumerados em 8
  partes de ~45 s cada.
- 6×8 (55 M de tours, centenas de milhões de 2-fatores) e tabuleiros maiores
  ficaram de fora por memória e tempo. A camada linear deles foi calculada, a
  de conexidade não.
- Os 3 invariantes extras de 4×n não foram identificados por completo.
- A afirmação "(H+, V+) é o invariante completo" está provada para os
  funcionais (losangos são paralelogramos; #H e #V são pares em ciclos). Que a
  codimensão seja 2 para todo lado ≥ 5 foi medida até 20×20 e depois **provada**
  (indução por Mayer–Vietoris, base 5×5, 5×6, 6×6): ver `prova_codim2/`.
  A prova ainda não tem revisão externa nem Lean.

## Veredito

**Positivo para a camada linear.** O invariante de 2 bits é exatamente
(#H+ mod 2, #V+ mod 2), as paridades das arestas de inclinação +1/2 e +2, que
são o mesmo (H+, V+) da cadeia de flips. Ele tem 2 bits em todo tabuleiro com
lado ≥ 5 testado. Em 4×n, a codimensão é 5, mas na prática ainda são 2 bits. A
explicação é elementar: todo losango é um paralelogramo.

**Misto para "um conjunto fixo basta".** Losangos + hexágonos conectam todos os
2-fatores medidos e os tours de 5×8, 5×10, 6×6, 6×7 e 3×n (n = 10, 12, 14, 18,
22). Mas **não** conectam os tours do 5×6, e ali nenhum ciclo simples de
qualquer tamanho conecta. Também não conectam os de 3×16 e 3×20, que precisam
de ciclos de 8. Nos dados, o conjunto necessário não cresceu de forma
sistemática, mas os tabuleiros são pequenos demais para afirmar que fica fixo.

**Escala.** A camada de grau cresce devagar. A de conexidade cresce em número
absoluto, mas encolhe em proporção.
