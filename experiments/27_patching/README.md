# 27. Patching: 2-fator aleatório + fusão por losangos e hexágonos

Data: 25/12/2026. Branch `experimento/dnc-blocos`. Máquina: i7-13620H, 16 GB, governor
`powersave`, gcc 16.2.1 com `-O2 -march=native` para todos os métodos em C, um núcleo
(`taskset -c 2`), uma rodada pesada por vez dentro de
`systemd-run --user --scope -p MemoryMax=6G`. Durante o benchmark havia um processo
Python alheio a esta etapa usando cerca de 1 núcleo, em outro núcleo.

## Prior art: isto não é um algoritmo novo

A ideia de achar uma cobertura por ciclos (aqui, um 2-fator) e depois emendar os
ciclos em um só é o **patching de Karp** (R. M. Karp, *A patching algorithm for the
nonsymmetric traveling-salesman problem*, SIAM J. Comput. 8, 1979), que é prior art em
espírito. O motor de busca usado como comparação é o multi-path method (Rubin 1974,
Kocay 1992, Chalaturnyk 2008; ver `docs/prior-art.md`, seção 1). A busca local por
trocas de 2 e 3 arestas também é antiga (2-opt e 3-opt do TSP, e os flips por face são
a *Z-transformation* de Sheffield 2000, que já está no `docs/prior-art.md`). Própria
daqui é só a **peça de fusão**: usar os losangos (4-ciclos do grafo do cavalo, todos
paralelogramos) e os hexágonos alternantes do grafo do cavalo como os movimentos de
emenda, com union-find sobre os rótulos de ciclo.

O contexto vem do exp. 08: a LUT de patch antiga (`investigate_patch.py`) atuava dentro
do backtracking e resgatou 0%, porque o union-find fechava os sub-ciclos antes. Aqui a
fusão atua depois, num 2-fator completo.

## Arquivos

| arquivo | o que faz |
|---|---|
| `fase1.c` | Fase 1: enumera os 2-fatores do 6x6 e reproduz a análise do `lut.py` (reescrita, ver abaixo). Também escreve a frequência exata de cada aresta nos 9.862 passeios |
| `patching.c` | Fase 2: o algoritmo (P1 emparelhamentos, P2 fusão, P3 checador), variantes `reinicio`, `neutro` e `cadeia` |
| `warnsdorff27.c` | Warnsdorff com recuo, porte do `24_janela_ergodicidade/warnsdorff.c` sem o limite de 1024 casas |
| `bt_despejo.c` | o modo `bt` do gerador do exp. 08 (mesmo `motor.h`), escrevendo os passeios, só para medir diversidade |
| `checador.py` | checador externo, sem nada do repositório: permutação, saltos de cavalo, repetidos |
| `bench_python.py` | roda o solver Python de `solvers/incremental_subtour/` numa janela de tempo |
| `bench.py`, `resumir.py` | Fase 3: benchmark e tabela |
| `diversidade.py` | distância (arestas diferentes / V) entre passeios consecutivos e aleatórios |
| `fase4.py` | Fase 4: TV contra a distribuição exata do 6x6 |
| `compilar.sh` | compila tudo; o gerador do exp. 08 sai da versão versionada no commit `07774cd` |
| `data/` | `fase1.txt`, `freq_exata_6x6.txt`, `bench.jsonl` (553 execuções), `resumo.md`, `bench_resumo.json`, `diversidade.txt`, `fase4.json`, `fase4_execucoes.txt`, `checador_externo.txt` |

Reproduzir: `./compilar.sh DIR`, `DIR/fase1 1 data/freq_exata_6x6.txt`,
`python bench.py DIR data/bench.jsonl 2`, `python resumir.py data/bench.jsonl`.

## Fase 1: reprodução no 6x6 (medido)

O `lut.py` recebido faz `exec` de um `f.py` que não veio no pacote, então **não foi
executado**. A enumeração dos 2-fatores e a análise foram reescritas em C (`fase1.c`)
com as mesmas definições do `lut.py`:

- losango: duas arestas do 2-fator `(a,b)` e `(c,d)` em ciclos diferentes, com `a-x` e
  `b-y` arestas do grafo fora do 2-fator (`{x,y} = {c,d}`). É um 4-ciclo alternante. No
  grafo do cavalo todo 4-ciclo é um paralelogramo (a soma de dois saltos determina o par
  de saltos), e a troca sempre funde os dois ciclos;
- hexágono: 6-ciclo do grafo com 3 arestas dentro do 2-fator, alternando, cuja troca
  diminui o número de ciclos.

Conferências: 80 arestas, **36.236 2-fatores, 9.862 passeios, 26.374 com mais de um
ciclo** (bate com `dp2f.cpp` do branch `auditoria/correcoes` e com o 9862 canônico),
52 losangos possíveis e 616 hexágonos.

| ciclos | 2-fatores | só losangos, alguma sequência | losangos, guloso aleatório | losangos + hexágonos (só descendo) |
|---|---|---|---|---|
| 2 | 15.968 | 65,4% | 65,4% | 90,0% |
| 3 | 8.460 | 51,2% | 39,7% | 100% |
| 4 | 1.754 | 45,0% | 31,5% | 100% |
| 5 | 180 | 43,3% | 21,1% | 100% |
| 6 | 12 | 33,3% | 16,7% | 100% |
| **total** | **26.374** | **59,3%** | **54,6%** | **93,9%** |

**Reproduz** os 59% / 54% / 94% (2 ciclos 90%, 3 ou mais 100%) do PROMPT. O guloso
varia na casa decimal com a semente (54,5% a 54,6% em 5 sementes); os outros dois são
exatos. Não houve diferença de definição a investigar.

## Fase 2: o algoritmo (medido)

- **P1.** Hopcroft-Karp com ordem de vizinhos e de casas embaralhada (mais um guloso
  aleatório inicial), depois um segundo emparelhamento perfeito no grafo sem as arestas
  do primeiro; a união é o 2-fator. Tentativas por 2-fator: 1,14 no 6x6 (o segundo
  emparelhamento às vezes não existe) e **exatamente 1 de 8x8 em diante** em todas as
  execuções.
- **P2.** Rótulo de ciclo por casa e union-find sobre os rótulos. Pilha de losangos
  (inicial: todos, em ordem aleatória); cada losango aplicado devolve à pilha os
  losangos que tocam suas 4 arestas. Como rótulos só se fundem, um losango inválido só
  volta a ser válido se uma de suas arestas mudar, então pilha vazia prova que não há
  losango. Depois, varredura dos hexágonos: 3 ciclos distintos fundem sempre (troca de
  3 arestas em 3 ciclos dá um ciclo só); 2 distintos são testados andando no ciclo, em
  passo sincronizado a partir das 3 arestas novas. Variantes ao travar: `reinicio`
  (outro 2-fator) e `neutro` (flip de losango dentro de um ciclo, perto de um ciclo
  pequeno, que não muda os ciclos; até 1000 por 2-fator). A terceira variante,
  `cadeia`, é a opção P1(b) do PROMPT: depois do primeiro, cada 2-fator sai do anterior
  por V propostas de flip de 4 ou 6 ciclos alternantes (sem exigir ciclo único).
- **P3.** Todo passeio passa por um checador que só usa coordenadas. **Falhas: 0** em
  52,9 milhões de passeios no benchmark (patching e Warnsdorff) e 19,4 milhões na
  Fase 4. O checador externo (`checador.py`) conferiu os despejos de 6x6 a 100x100 nas
  três variantes: 0 falhas e 0 repetidos (`data/checador_externo.txt`).

Taxa de sucesso por 2-fator: 6x6 92,0% (`reinicio`), 97,2% (`neutro`), 96,8% (`cadeia`);
**100,0% (arredondado) de 8x8 a 100x100**, nas três variantes. Travamentos de fato: no
8x8, 4 em 2,74 milhões de 2-fatores (`reinicio`) e 4 em 8,34 milhões (`cadeia`); no
10x10, 1 em 1,81 milhão (`reinicio`); nenhum de 12x12 a 100x100; a variante `neutro`
não travou nenhuma vez de 8x8 em diante (o flip neutro resolveu os casos raros). Fusões por
passeio acompanham o número de ciclos do 2-fator inicial menos 1 (ciclos iniciais em
média: 3,3 no 8x8, 9,9 no 20x20, 43,7 no 50x50, 155 no 100x100): 2,3 fusões no 8x8,
8,9 no 20x20, 42,8 no 50x50, 154 no 100x100; hexágonos
são raros (0,01 a 0,03 por passeio). Como de 8x8 em diante quase nunca trava, as
variantes `reinicio` e `neutro` dão a mesma taxa; a diferença só aparece no 6x6.

## Fase 3: benchmark (medido)

Métrica: passeios **distintos** por segundo. Cada método em C roda 10 vezes por 3 s
(sementes 1 a 10, 30 s por método e tabuleiro), e a tabela dá mediana e percentis 10 e
90 das 10 taxas. O solver Python é determinístico e roda 1 vez por 30 s. A montagem das
tabelas do patching (losangos e hexágonos) fica fora da janela: 0,04 s no 30x30, 0,13 s
no 50x50, 0,67 s no 100x100 (contada, a taxa do 100x100 cai cerca de 18%). No 6x6 o
patching acha os 9.862 passeios em menos de 3 s, então a taxa ali satura em 3.287/s.

Comparados:
1. `bt_c`: o melhor solver do repositório, backtracking + propagação R2 + union-find
   (o algoritmo de `solvers/incremental_subtour/`), na versão em C do exp. 08
   (`gerador n K semente prazo bt`), mesma compilação;
2. a reconstrução do Chalaturnyk (2008): **não existe no repositório**. O `motor.h` do
   exp. 08 é o nosso multi-path, que o próprio README do exp. 08 mede como 6 a 9 vezes
   mais lento que a tese. Não há comparação com Chalaturnyk aqui;
3. `warnsdorff`: Warnsdorff com recuo (orçamento de 200.000 nós por tentativa);
4. `dnc_c`: o DnC por blocos do exp. 08, só como referência;
5. `python_incremental_subtour`: o solver Python de `solvers/incremental_subtour/`
   (versão `scaling_minimal_v2`, que roda em qualquer n), fora da mesma compilação.

Distintos/s, mediana [p10, p90] (tabela completa com fases e sucesso em `data/resumo.md`):

| n | patching reinício | patching cadeia | bt_c | dnc_c | Warnsdorff | Python |
|---|---|---|---|---|---|---|
| 6 | 3.280 (satura) | 3.287 (satura) | 287.108 [216.759, 309.367] | 2.572 | 199 | 554 |
| 8 | 92.816 [82.436, 97.784] | 261.190 [222.388, 281.907] | 705.562 [565.492, 781.264] | 143.231 | 11.952 | 417 |
| 10 | 60.693 [58.828, 60.808] | 187.141 [183.950, 187.459] | 696.828 [680.119, 727.427] | 94.895 | 2.630 | 291 |
| 12 | 39.229 [38.659, 39.734] | 125.513 [120.442, 128.422] | 552.699 [510.405, 563.649] | 55.336 | 530 | 167 |
| 16 | 20.421 [19.993, 20.586] | 66.901 [63.865, 68.262] | 399.951 [376.581, 417.469] | 15.453 | 111 | 116 |
| 20 | 11.520 [11.384, 12.187] | 39.494 [38.868, 41.747] | 298.765 [287.502, 305.485] | 6.735 | 42,8 | 71,2 |
| 30 | 4.333 [4.313, 4.421] | 15.800 [15.715, 15.921] | 153.782 [149.728, 160.370] | 8.713 | 5,7 | 22,7 |
| 50 | 1.319 [1.272, 1.363] | 4.970 [4.857, 5.277] | 52.904 [44.529, 56.133], 9/10 | 343 | 0,50, 7/10 | não terminou em 30 s |
| 100 | 203 [195, 226] | 800 [742, 849] | **0** [0, 10.836], 4/10 | 12,2 [8,9, 14,0] | não terminou (0/10) | não terminou em 30 s |

"k/10" = sementes que acharam algum passeio em 3 s (quando menos de 10). Extras de 30 s
numa execução: `bt_c` 48.710/s no 50x50 e 12.334/s no 100x100; `dnc_c` 338/s e 14,5/s.
O `bt_c` no 100x100 ou acha o primeiro passeio em cerca de 0,2 s ou não acha em 3 s
(6 de 10 sementes); o patching acha o primeiro em 5 a 6 ms (mais a montagem) em 10 de
10. Falhas do checador: 0 em todas as linhas.

**Onde o tempo do patching vai** (soma nas sementes, `reinicio`): P1 (dois
emparelhamentos) **75 a 77%** de 8x8 a 100x100; P2 (fusão) 13 a 18%, quase tudo
losangos (a varredura de hexágonos é menos de 1% do tempo de 8x8 para cima); P3
(montar a sequência, checar, hash) 5 a 12%. Na `cadeia`, P1 cai para 32 a 39% (flips em
vez de emparelhamento), P2 sobe para 24 a 46% (a pilha inicial com todos os losangos
embaralhados é O(V) por 2-fator mesmo quando há só 1 a 3 fusões a fazer) e P3 fica em
20 a 37%.

### O que "distintos" esconde: diversidade (medido)

O `bt_c` produz passeios vizinhos na árvore de busca. `diversidade.py` sobre os 1000
primeiros passeios de cada método (arestas de um que não estão no outro, dividido por V):

| n | método | consecutivos (mediana) | pares aleatórios entre os 1000 (mediana) |
|---|---|---|---|
| 20 | bt (motor do exp. 08) | 0,0075 (3 de 400 arestas) | 0,0225 |
| 20 | patching reinício | 0,64 | 0,65 |
| 20 | patching cadeia | 0,105 | 0,64 |
| 50 | bt | 0,0012 (3 de 2500) | 0,0036 |
| 50 | patching reinício | 0,71 | 0,71 |
| 50 | patching cadeia | 0,099 | 0,71 |

Mil passeios do `bt` no 50x50 diferem entre si em menos de 0,4% das arestas; os do
patching com reinício são essencialmente independentes uns dos outros (cerca de 70% das
arestas trocadas, o mesmo valor entre consecutivos e aleatórios).

## Fase 4: viés no 6x6 (medido)

Frequência exata de cada aresta pela enumeração dos 9.862 passeios (`fase1.c`). Uma
execução de 30 s por variante (2,6 a 12,8 milhões de passeios, todos os 9.862 vistos).

| variante | N | TV marginais de aresta | maior desvio de aresta | TV passeios vs uniforme | ruído de um uniforme com o mesmo N | max/min frequência |
|---|---|---|---|---|---|---|
| reinício | 3.935.949 | 0,0138 | 0,041 | **0,298** | 0,020 | 130 |
| neutro | 2.648.082 | 0,0127 | 0,038 | **0,297** | 0,025 | 231 |
| cadeia | 12.791.091 | 0,0066 | 0,019 | **0,136** | 0,011 | 13,6 |

O patching não amostra uniforme: a TV contra a uniforme sobre os passeios é 0,30 (0,14
na cadeia), uma ordem de grandeza acima do ruído amostral, e há passeios 130 vezes mais
frequentes que outros. É uma ressalva sobre a distribuição, não um defeito do gerador.
Para amostra uniforme o repositório tem o exp. 15 (faixas).

## Medido, provado, conjectura

- **Medido:** tudo nas tabelas acima.
- **Provado (argumentos elementares, não formalizados):** (i) um losango com as duas
  arestas em ciclos distintos funde os dois ciclos; (ii) um hexágono alternante com as
  três arestas em três ciclos distintos funde os três; (iii) todo 4-ciclo do grafo do
  cavalo é um paralelogramo; (iv) pilha de losangos vazia implica que não há losango
  válido (validade só reaparece quando uma aresta do losango muda, e essas voltam à
  pilha).
- **Conjectura:** que a taxa de sucesso continue perto de 100% para n maior que 100
  (medido só até 100; o 6x6 e os raros casos do 8x8 e 10x10 mostram que pode travar). Não há prova de que um 2-fator
  de tabuleiro grande sempre se funde só com losangos e hexágonos.

## Veredito

- **Fase 1: reproduzida.** 59,3% / 54,6% / 93,9% no 6x6, com as mesmas definições, em
  C, sem rodar o `lut.py`.
- **Fase 2: funciona e é correto.** 0 falhas do checador em 72 milhões de passeios;
  100% de sucesso por 2-fator (arredondado) de 8x8 a 100x100; 5 a 6 ms para o primeiro passeio no
  100x100.
- **Fase 3, critério do PROMPT: não atingido. Negativo.** Em passeios distintos por
  segundo o patching **perde para o backtracking em C do próprio repositório (`bt_c`)
  em todo tabuleiro de 6x6 a 50x50**: de 8x8 a 50x50, por 2,7 a 11 vezes (cadeia) e
  7,6 a 40 vezes (reinício), e a razão cresce com n; no 6x6 a comparação é distorcida
  pela saturação. No 100x100 ele vence na mediana de execuções de 3 s (203 a 800/s contra
  0) só porque o `bt_c` trava em 6 de 10 sementes; numa execução de 30 s o `bt_c` faz
  12.334/s. O patching vence o DnC por blocos (de 16x16 em diante com reinício, de 8x8
  com cadeia), o Warnsdorff com recuo e o solver Python em todo n a partir de 8. Não
  há comparação com Chalaturnyk (2008): não existe reconstrução no repositório, e
  vencer o próprio solver não seria vencer a literatura de qualquer forma.
- **Por que perde:** o tempo do patching é 75 a 77% construir o 2-fator (dois
  Hopcroft-Karp por passeio); a fusão é barata. O `bt_c`, depois do primeiro passeio,
  produz o seguinte mudando 3 arestas perto da folha, a custo quase zero. A métrica
  "distintos por segundo" premia exatamente isso.
- **Onde o patching é melhor (medido, mas fora do critério):** confiabilidade em
  tabuleiro grande (10 de 10 sementes no 100x100 contra 4 de 10) e diversidade
  (passeios consecutivos diferem em 64 a 71% das arestas, contra menos de 1% no
  `bt_c`). Entre os métodos que recomeçam do zero a cada passeio (patching com
  reinício e Warnsdorff), o patching é o mais rápido em todo n a partir de 8. A
  diversidade do DnC não foi medida. Uma métrica de "passeios independentes por
  segundo" não foi a combinada e isto não deve ser apresentado como vitória sobre o
  critério original.
- **Viés:** não uniforme (TV 0,30 no 6x6). Ressalva, não defeito.
