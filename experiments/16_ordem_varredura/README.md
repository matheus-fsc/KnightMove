# 16 — Ordem de varredura do contador de fronteira

Pergunta: o contador exato por matriz de transferência (`tmE.c`, experimento 11) varre coluna a coluna e,
dentro da coluna, aresta a aresta. O número de estados de fronteira depende da ordem em que as arestas são
decididas. Há uma ordem com **bem** menos estados, que faça faixas 8×L caberem na memória?

Resposta curta: há ordens melhores, mas o ganho é um fator constante pequeno (≈1,3× em memória e ≈1,5× em
tempo no regime estacionário de h = 6; de 0,45× a 0,75× nos proxies de h = 7 e h = 8). Não muda a ordem de
grandeza: 8×L continua fora de 8 GB, e só caberia em 31 GB com outra estrutura de dados.

## Código

| arquivo | o que faz |
|---|---|
| `fronteira.c` | contador de ciclos hamiltonianos por busca de fronteira (estilo SIMPATH/Graphillion) em **ordem de arestas arbitrária**, lida da entrada. Estado: rótulo (0 = grau 0, 1 = grau 2, 2+k = ponta do caminho k, renumerado canonicamente) de cada vértice da fronteira; contagem mod 2⁶⁴. Fechar um ciclo só é aceito se cobre tudo, e aí o peso vai direto para o total (por isso não há bit de "ciclo fechado"). Imprime o número de estados após cada aresta. `STOP=t` para depois de t passos; `MAXST` aborta acima de tantos estados. |
| `ordens.py` | grafo do cavalo h×L e as ordens: a do `tmE.c` reproduzida aresta a aresta, coluna por vértice ("para trás"), coluna "para a frente", meio→fora, pares/ímpares, serpentina, linha ao longo do lado longo, antidiagonal r+c, "de cavalo" 2c+r, c+2r, 3c+r, sifting (Rudell) e recozimento simulado sobre ordens de vértices, e as ordens periódicas achadas (`MELHOR`). Largura de fronteira de vértices (`perfil`). |
| `compara.py` | contagem completa em todas as ordens (6×6, 6×7) → `resultados.json` |
| `valida.py` | validação: todas as ordens viáveis em 5×6, 6×6, 6×7, 6×8 → `validacao.json` |
| `faixa.py` | regime estacionário de faixas longas: estados numa janela de passos no meio da faixa → `faixas.json` |
| `periodica.py` | busca exaustiva na família periódica pela largura de fronteira (barata) → `periodica_h{5,6}.json` |
| `verifica.py` | confirma pela contagem real os melhores da busca barata (h = 5) → `verifica_h5.json` |
| `busca_real.py` | subida de encosta na família periódica usando a **contagem real** como custo → `busca_real_h{6,7,8}.json` |
| `por_coluna.py` | estados máximos por coluna, `tmE` × melhor periódica → `por_coluna.json` |
| `analise.py` | correlação largura × estados nas ~500 ordens contadas → `analise.json` |
| `resumo.py` | imprime as tabelas abaixo |

Compilar e rodar (binário fora da pasta):
```
gcc -O3 -march=native -o $BIN fronteira.c
FRONTEIRA_BIN=$BIN OMP_NUM_THREADS=1 ../../venv/bin/python valida.py 6 6 6 7 6 8
```
Cada execução usou um núcleo e ≤ ~1 min (timeouts de 40–80 s embutidos).

**Família periódica.** O vértice (r, c) recebe a chave (c + s[r], p[r]): s[r] ∈ {0, 1, 2} é um degrau na
frente de varredura e p é uma permutação das linhas (posto dentro da coluna). Regra "para trás": cada vértice
novo decide suas arestas para vértices anteriores. Regra "para a frente": cada vértice decide de uma vez
todas as arestas para vértices posteriores e sai da fronteira (é o que o `tmE` faz em essência: ele decide
as arestas pela casa antiga).

## (1) Validação

A contagem não depende da ordem em nenhum caso que terminou:

| tabuleiro | esperado | ordens que terminaram | contagem |
|---|---|---|---|
| 5×6 | (consistência) | 13 de 13 | 8 em todas |
| 6×6 | 9862 | 13 de 13 | 9862 em todas |
| 6×7 | 1.067.638 (A175881) | 11 de 13 (2 timeouts) | 1.067.638 em todas |
| 6×8 | 55.488.142 (A175881) | 8 de 13 (5 passaram de 20 M estados) | 55.488.142 em todas |
| 5×7 / 7×5 | (consistência) | `tmE` / periódica h = 7 | 0 / 0 |
| 5×8 / 8×5 | (consistência) | `tmE` / periódica h = 8 | 44.202 / 44.202 |

As ordens que não terminaram (linha, diagonais, c+2r em 6×8) falharam por tamanho, não por contagem errada.

## (2) Estados por ordem

**Tabuleiros completos** (máximo de estados ao longo de toda a varredura; razão contra a ordem do `tmE`):

| ordem | 6×6 máx | 6×7 máx | 6×8 máx |
|---|---|---|---|
| tmE (coluna, por casa antiga) | 815.262 (1,00) | 1.497.614 (1,00) | 1.572.564 (1,00) |
| coluna, para a frente | 729.931 (0,90) | 1.467.496 (0,98) | 1.568.973 (1,00) |
| coluna, por vértice (para trás) | 666.410 (0,82) | 2.638.859 (1,76) | 3.109.784 (1,98) |
| coluna, pares/ímpares | 666.410 (0,82) | 1.826.467 (1,22) | 2.925.202 (1,86) |
| serpentina | 666.410 (0,82) | 2.638.859 (1,76) | 3.109.784 (1,98) |
| coluna, meio→fora | 930.872 (1,14) | 6.764.048 (4,52) | 11.648.250 (7,4) |
| linha, lado longo | 666.410 (0,82)¹ | 16.063.114 (10,7) | > 20 M |
| antidiagonal r+c | 598.320 (0,73) | 6.561.877 (4,38) | > 20 M |
| cavalo 2c+r | 535.511 (0,66) | 5.784.975 (3,86) | > 20 M |
| cavalo c+2r | 467.025 (0,57) | 14.475.358 (9,7) | > 20 M |
| cavalo 3c+r | 459.398 (0,56) | 3.722.657 (2,49) | 7.910.391 (5,0) |
| **periódica ótima h = 6** | 546.932 (0,67) | 1.100.666 (0,73) | **1.189.891 (0,76)** |

¹ no 6×6 "linha" é a coluna transposta. O 6×6 é quadrado e engana: as diagonais ganham ali e perdem feio
assim que o tabuleiro fica mais comprido que alto.

**Regime estacionário de faixas** (janela de passos no meio da faixa, onde o número de estados já saturou;
"soma" = soma dos estados nos passos da janela, proxy do tempo):

| faixa (janela) | ordem | largura | estados máx | máx/tmE | soma/tmE |
|---|---|---|---|---|---|
| 5×14 [0,6;0,75] | tmE | 11 | 69.332 | 1,00 | 1,00 |
| | sifting (de coluna) | 10 | 40.629 | 0,59 | 0,69 |
| | **periódica h = 5** | 11 | **27.684** | **0,40** | **0,46** |
| 6×10 [0,5;0,7] | tmE | 13 | 1.572.564 | 1,00 | 1,00 |
| | **periódica h = 6** | 13 | 1.189.891 | 0,76 | 0,63 |
| 6×12 [0,55;0,75] | tmE | 13 | 1.583.882 | 1,00 | 1,00 |
| | coluna, para a frente | 13 | 1.584.770 | 1,00 | 1,03 |
| | sifting / sifting + SA | 13 | 1.505.461 | 0,95 | 0,99 |
| | coluna por vértice / serpentina | 13 | 3.171.117 | 2,00 | 2,18 |
| | pares/ímpares | 13 | 3.079.269 | 1,94 | 1,55 |
| | meio→fora, 3c+r, 2c+r, antidiagonal, c+2r, linha | 14–25 | > 20 M ou timeout | — | — |
| | **periódica h = 6** | 13 | **1.203.366** | **0,76** | **0,65** |
| 6×16 [0,6;0,8] | tmE | 13 | 1.584.979 | 1,00 | 1,00 |
| | **periódica h = 6** | 13 | 1.203.409 | 0,76 | 0,65 |

Tabela completa (4×14, 5×14, 6×10, 6×12, 6×16): `python resumo.py`.

h = 7 e h = 8 não cabem no regime estacionário em 1 minuto (o `tmE` precisa de 39 M estados em h = 7). Aí
comparo por coluna nas primeiras colunas (`por_coluna.json`, máximo de estados na coluna i):

| h | coluna 1 | 2 | 3 | 4 | … estacionário |
|---|---|---|---|---|---|
| 5 | 0,41 | 0,48 | 0,40 | 0,67 | ≈ 0,40 |
| 6 | 0,55 | 0,71 | 0,56 | 0,67 | 0,76 (col. ≥ 7) |
| 7 | 0,27 | 0,52 | 0,49 | — | ? |
| 8 | 0,44 | ≤ 0,76² | — | — | ? |

² o `tmE` parou por `MAXST` dentro da coluna 2 de h = 8; 0,76 é cota superior da razão.

## (3) A melhor ordem e o ganho

As melhores ordens achadas são periódicas, com a regra **"para a frente"** e uma ordem de linhas que começa
pelas bordas (p é o posto de cada linha; entre parênteses, a sequência de linhas visitada em cada coluna):

- h = 5: s = 0, p = (0,3,2,4,1) → linhas 0,4,2,1,3
- h = 6: s = 0, p = (0,5,4,2,3,1) → linhas 0,5,3,4,2,1 (a mesma ótima local a partir de três inícios)
- h = 7: s = 0, p = (2,6,3,4,0,5,1) → linhas 4,6,0,2,3,5,1 (a mesma a partir de dois inícios)
- h = 8: s = (0,1,0,0,0,0,0,0), p = (2,3,4,7,6,5,1,0) (a linha 1 fica uma coluna atrás)

Ganho sobre a coluna a coluna (`tmE`), no regime estacionário: **0,40× em h = 5, 0,76× em h = 6** nos estados
máximos (memória), 0,46× e 0,65× na soma (tempo). Nas primeiras colunas de h = 7 e h = 8 a razão fica entre
0,44 e 0,76. Para h = 6 a razão nas colunas 3–4 (0,56–0,67) foi otimista em relação ao estacionário (0,76);
espero o mesmo viés em h = 7 e 8, ou seja, de 0,5× a 0,8×.

Nenhuma ordem testada reduziu a **largura** máxima abaixo de 2h + 1 para h ≥ 6 (13 em h = 6, 15 em h = 7,
17 em h = 8); só em h = 5 o sifting achou 10 = 2h. As ordens "geométricas" (diagonais, de cavalo, linha
no lado longo, meio→fora) são todas piores que a coluna em faixas, porque alargam a fronteira. A
serpentina é idêntica à coluna (o grafo do cavalo é simétrico por reflexão das linhas).

Os ganhos são reais mas pequenos e não crescem com h; ganho de ordem de grandeza não apareceu.

## (4) A largura de fronteira de vértices prevê o custo?

Só grosseiramente. Entre classes de ordens bem diferentes, sim: em 4×14 e 5×14 o Spearman entre a soma de
3^largura e os estados máximos é 0,80 e 0,90, e toda ordem com largura > 2h + 1 perdeu. Mas entre ordens de
largura mínima ela não decide nada:

- na busca exaustiva periódica de h = 6, os 250 melhores pela largura **empatam** no custo barato
  (Σ3^w = 3,51·10⁷);
- nas ~500 ordens periódicas contadas de verdade (`analise.json`), Spearman(largura máx, estados máx) =
  0,48 (h = 6), 0,53 (h = 7), 0,14 (h = 8); com a mesma largura 13, h = 6 vai de 547 mil a 2,6 milhões de
  estados (4,8×);
- a melhor ordem de h = 5 tem largura 11, não a mínima 10.

O que a largura não vê é o rótulo: a regra "para a frente" deixa na fronteira vértices ainda não processados
(quase todos com grau 0 ou 1), enquanto a regra "para trás" deixa vértices de grau 2 e pontas de caminho
misturados. A largura serve para descartar ordens ruins; a escolha final precisa da contagem real.

## (5) Viabilidade de 8×L

Estados máximos no regime estacionário (ordem do `tmE`): h = 5: 69 mil; h = 6: 1,58 M; h = 7: 39,2 M (medido
pelo próprio `tmE.c`, `faixas_R7/g7.err`). Fator ≈ 23–25 por linha. Então:

| | h = 8, ordem `tmE` | h = 8, melhor periódica |
|---|---|---|
| estados máximos (estimado) | 0,9–1,0·10⁹ | 0,45–0,8·10⁹ |
| memória com a estrutura do `tmE.c` (~108 B/estado: 32 B por entrada, tabela de hash com carga ≤ 0,7 e dois mapas vivos; 39 M estados ≈ 4,2 GB medidos) | ~100 GB | ~50–85 GB |
| memória com estrutura compacta (chave de 9 B + peso de 8 B em vetor ordenado, dois buffers, ~35 B/estado) | ~32–35 GB | ~16–28 GB |

O número de estados **não cresce com L**: satura depois de ~2h colunas (h = 6 na coluna 9; h = 7 na ~8). L
só multiplica o tempo. Logo 8×20 e 8×60 precisam da mesma memória.

- **8 GB local: não cabe** com nenhuma ordem testada.
- **31 GB (Kaggle): não cabe com o `tmE.c` atual nem com a melhor ordem**. Caberia só reescrevendo a
  estrutura de dados (vetor ordenado compacto em vez da tabela de hash de 32 B) **e** usando a ordem
  periódica; na ponta otimista da faixa. Com a ordem do `tmE` e estrutura compacta fica no limite.
- **Tempo**: o 7×60 levou ~2 h por primo (33.605 s para 9 rodadas em 2 processos). h = 8 tem ~23× mais
  estados → ~45 h por primo para L = 60 (≈ 15 h para L = 20), ×0,65 com a melhor ordem; D(8×60) teria
  ~530 bits, ~9–10 primos → algumas centenas de horas-núcleo. Num notebook Kaggle (sessões de 12 h, 4 núcleos)
  isso exige paralelizar a etapa por aresta e salvar pontos de retomada.

Não rodei nada de h = 8 no regime estacionário: tudo acima é extrapolação pelo fator por linha e pelas razões
das primeiras colunas.

## (6) Prior art

- **Busca de fronteira / SIMPATH**: Knuth, TAOCP 4A §7.1.4 (2011), ZDD de caminhos e ciclos por fronteira;
  Iwashita, Nakazawa, Kawahara, Uno, Minato (2013, TCS-TR-A-13-64), contagem de caminhos em grades;
  Kawahara, Inoue, Iwashita, Minato, "Frontier-based search for enumerating all constrained subgraphs with
  compressed representation" (IEICE Trans. 2017; TdZdd/Graphillion). O `fronteira.c` é uma implementação
  direta dessa técnica, sem nada novo.
- **Ordem das arestas**: Inoue e Minato (TCS-TR-A-16-80, 2016) e Inoue, Suzuki, Ito, Minato (JSAI 2016)
  tratam exatamente a escolha da ordem das arestas para a busca de fronteira, com meta-heurística, e notam
  que o problema é parente do de largura de caminho (pathwidth) mínima. Ordem ótima de variáveis de BDD é
  NP-difícil (Bollig e Wegener 1996); sifting é Rudell (1993). Que a ordem importa e se relaciona com a
  largura é conhecido.
- **Cavalo com diagramas de decisão**: Löbbing e Wegener, "The number of knight's tours equals
  33,439,123,484,294 — counting with binary decision diagrams" (EJC 3, 1996) contaram o 6×6 (9862) com OBDD
  de 598.472 nós e ZBDD de 406.660 nós, e o 8×8 com OMDD + divisão em faixas de linhas (1–3, 4–5, 6–8). O
  valor deles para o 8×8 estava errado; McKay (1997) obteve 13.267.364.410.532.
- **Largura de caminho / de árvore do grafo do cavalo**: não achei valor publicado (só um exercício de curso
  pedindo tw ≤ 16 no 8×8). A observação empírica aqui (nenhuma ordem abaixo de 2h + 1 para h ≥ 6) não é
  prova de cota inferior.
- Não procurei especificamente ordens periódicas "bordas primeiro" para faixas do cavalo; não afirmo que
  sejam novas, são ajuste de heurística conhecida.

## (7) Limitações

- A família periódica (degrau s ∈ {0,1,2}, permutação das linhas, duas regras) é restrita; a busca real foi
  subida de encosta a partir de 2–3 inícios, com custo medido em faixas curtas (proxy). Ótimos melhores podem
  existir fora dela (ordens de arestas que não vêm de uma ordem de vértices, frentes com período de 2 colunas).
- Os proxies de h = 7 e h = 8 são das primeiras colunas; em h = 6 o proxy foi otimista (0,56–0,67 contra
  0,76 no estacionário).
- O contador mede estados com as mesmas podas do `tmE` (só restrições do lado já varrido); não testei
  redução por simetria (reflexão das linhas, ≤ 2×; as portas dos blocos de colagem a quebram) nem
  compressão de estados.
- `fronteira.c` conta mod 2⁶⁴ e não usa as arestas forçadas (portas) do `tmE`; isso muda pouco o número de
  estados, mas não foi medido.
- `busca_real_h8_janela_rasa.json` é uma primeira busca em h = 8 com janela rasa demais, mantida como
  registro; o resultado usado é o de `busca_real_h8.json`.

## Veredito

**Negativo para o objetivo prático, positivo modesto para a pergunta.** Existe ordem melhor que a coluna a
coluna do `tmE`: uma ordem periódica "para a frente" com as linhas de borda primeiro reduz os estados
máximos para 0,40× (h = 5) e 0,76× (h = 6) e o tempo para ~0,65× em h = 6, com contagem idêntica em todos
os tabuleiros validados (9862, 1.067.638, 55.488.142). Mas o ganho é um fator constante ≤ 2,5× que não
cresce com h, e a largura de fronteira fica em 2h + 1. As ordens geométricas (diagonais, "de cavalo",
linha no lado longo) são piores em faixas. A largura de fronteira de vértices só separa ordens ruins de
razoáveis e não escolhe a melhor. Para 8×L a estimativa é de 0,45–1,0·10⁹ estados: não cabe em 8 GB em
nenhuma ordem, e em 31 GB só com uma reescrita compacta do contador mais a ordem periódica, a centenas de
horas-núcleo para o D(8×60) exato.
