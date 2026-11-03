# DnC por blocos: contagem, gerador e motor em C

Branch `experimento/dnc-blocos` (inclui `mrv-padrao`). Máquina: i7-13620H, núcleos
P (CPUs 0, 2, 4, 6, 8, 10) com `taskset`, governor `powersave`. Para tempos curtos,
usamos o mínimo de várias execuções.

Pedido: "verificar todas as opções de tabuleiros menores que, combinados, geram o
tour completo de um maior". Depois veio a combinação DnC + D4 + union-find + motor
GF(2) + MRV para **gerar tours grandes**, a comparação com Chalaturnyk (2008) e a
poda por vértice de corte.

## Arquivos

| arquivo | o que faz |
|---|---|
| `blocos.py` | contador exato por blocos. A fase 1 é um catálogo de cada bloco (frontier DP, assinatura = demanda externa + pareamento das pontas). A fase 2 junta os catálogos pelo modelo de *slots* |
| `validar.py` | confere `blocos.py` contra um DFS independente e contra as partições do 6×6 → `data/validacao.json` |
| `escala.py` | mede até onde o contador escala (8 GB / 1800 s por bloco) → `data/escala.json` |
| `gerador.py` | gerador DnC em Python sobre o motor do `core` (MRV, f∞, union-find), com D4 opcional |
| `c2008/motor.h` | motor multi-path em C: trilha de desfazer, propagação R2, union-find e poda de Tarjan opcional |
| `c2008/multipath.c` | contador em C, para comparar com Chalaturnyk (2008) |
| `c2008/gerador.c` | gerador em C: `bt` (backtracking direto, baseline) ou `dnc` |
| `fragilidade_c.py` | protocolo da Tabela 12 nos binários C → `data/fragilidade_c.json` |

## 1. Contador por blocos: correto, mas não escala

Todas as partições do 6×6 dão **9862**: inteiro, faixas 3×6 e 6×3, 2×6, quatro
3×3, misto 4/2 (nas duas ordens) e nove 2×2. Também confere com o DFS em 3×10,
5×6, 4×7 e com o bloco único em 3×12 e 5×8 (44202). Ver `data/validacao.log`.

Isso responde ao pedido original: o algoritmo de fato percorre todas as formas
de combinar blocos menores, inclusive os não-hamiltonianos (um 2×2 sozinho não
tem tour nenhum). Ele conta o tour completo do tabuleiro maior.

**Resultado negativo: não escala.** O 8×8 estoura 8 GB na fase 2. No 10×10 o
bloco 6×6 já morre na fase 1 por memória (`data/escala.log`). O número de
assinaturas de fronteira cresce como no método de fronteira. Isso não é
novidade: é o mesmo limite do frontier method / ZDD (Löbbing & Wegener 1996,
Knuth SIMPATH). Logo, "provar que o 6×6 pertence a um 10×10" enumerando
combinações **não** é viável por este caminho. Para contagem grande, a
literatura usa a matriz de transferência sobre o tabuleiro inteiro, não blocos.

## 2. Motor em C vs. Chalaturnyk 2008

Contagem completa, `multipath n m mrv`, mínimo de execuções repetidas:

| tabuleiro | ciclos | este C (i7-13620H, 2023) | Chalaturnyk 2008 (G5 2,5 GHz) | Kocay 1992 (na tese) |
|---|---|---|---|---|
| 6×6 | 9862 | 43,5 ms | 5,9–7,7 ms | 22 ms |
| 5×8 | 44202 | 153 ms | 26 ms | — |
| 6×7 | — | 3,44 s | 0,74 s | — |

Mesmo numa CPU 15 anos mais nova, o motor ainda é **6–9× mais lento** que o de
2008. Esse motor é o mesmo algoritmo do `core/knight_tours.py` (fixa aresta por
aresta, escolhe pela pressão de vértice). Chalaturnyk tem uma representação mais
enxuta e regras de propagação mais fortes. A diferença está no custo por nó e no
número de nós, não na linguagem. **O multi-path do core não é estado da arte
para contagem**, e o paper não deve sugerir isso.

## 3. Poda por vértice de corte (a): negativo

O grafo H das arestas não descartadas precisa ser 2-conexo. Um Tarjan iterativo,
O(V+E), roda a cada passo. Esse é o caso |K| = 1 do teste de conjunto separador
de Chalaturnyk (2008, cap. 9), portanto prior art.

| tabuleiro | chamadas | podas | efeito no tempo |
|---|---|---|---|
| 6×6 | 19 514 | 1 | ~3× mais lento |
| 6×7 | 1,85 M | 203 | ~3× mais lento |

Quase nunca acontece de H ter vértice de corte sem que R2 e o union-find já
tenham matado o ramo. Na geração (seção 5), a poda não tira nenhum timeout do
`bt` e é a única coisa que causa timeouts no `dnc`.

## 4. Gerador DnC (b)

O n×n é partido em blocos de lados 6 e 4, resolvidos um por vez em ordem
serpentina sobre o **mesmo estado global**. O union-find e a propagação enxergam
o tabuleiro todo, e as arestas que cruzam a fronteira são decididas junto com o
bloco. Cada bloco concluído vira checkpoint (posição na trilha de desfazer).

Quando um bloco trava, o gerador:
1. refaz só esse bloco, com orçamento dobrado e ordem de valores aleatória;
2. depois de 4 falhas, recua.

Esses reinícios com orçamento crescente vêm de Gomes, Selman & Kautz (1998), prior
art. D4 só multiplica tours já achados: não é o mecanismo do DnC.

**Bug corrigido: livelock.** Com recuo fixo de 1 bloco, o bloco j esgota, o
j−1 refaz sem falhar e o j esgota de novo, para sempre. Isso fazia n = 32, 34,
38 e 40 darem timeout. Agora a distância do recuo dobra a cada recuo causado
pelo mesmo bloco (1, 2, 4, … blocos) e volta a 1 quando ele fecha. A correção
foi feita em C e em Python.

**Blocos pequenos não-hamiltonianos.** Antes da correção, os blocos 2×2, 3×3 e
4/2 pareciam inviáveis para gerar (timeouts de 60 s). Concluí "negativo" e
**estava errado**: o problema era o livelock. Depois da correção
(`data/fumaca_*.log`, Python, K = 20, semente 0) o resultado é este:

| lados | 12×12 | 18×18 | 24×24 |
|---|---|---|---|
| 2 | 0,12 s | 0,50 s | 0,95 s |
| 3 | 0,09 s | 0,23 s | 0,50 s |
| 4,2 | 0,18 s | 0,25 s | 2,61 s |
| 6,4 | 0,10 s | 0,25 s | 0,49 s |

Todos dão 20 tours válidos. Blocos menores funcionam, mas exigem mais recuos (2×2
no 24×24: 103). O 6/4 continua sendo o mais estável. No C a ordem é a mesma (24×24:
2 → 11 ms, 3 → 7 ms, 4,2 → 22 ms, 6,4 → 6 ms).

## 5. Fragilidade em C: bt vs. dnc (± poda)

K = 20 tours distintos, timeout de 60 s, sementes 0–49, um processo por núcleo P.
A coluna "timeouts" mostra a contagem com o IC de Wilson de 95% entre colchetes.
Mediana e pior caso só entre as execuções que terminaram.

| n | bt | bt+poda | dnc 6,4 | dnc 6,4+poda |
|---|---|---|---|---|
| 18 | 0/50 [0, 7,1%] · 0,8 ms | 0/50 · 13 ms | 0/50 · 2,9 ms | 0/50 · 71 ms |
| 24 | 1/50 [0,4, 10,5%] · 2,0 ms | 1/50 · 44 ms | 0/50 · 4,8 ms | 0/50 · 0,24 s |
| 30 | 2/50 [1,1, 13,5%] · 3,9 ms | 2/50 · 0,11 s | 0/50 · 7,1 ms | 0/50 · 0,61 s |
| 40 | 1/50 [0,4, 10,5%] · 11 ms | 1/50 · 0,41 s | 0/50 · 80 ms | 0/50 · 10,2 s |
| 50 | 6/50 [5,6, 23,8%] · 27 ms | 5/50 · 1,09 s | 0/50 · 0,14 s | 6/50 · 31,9 s |
| **total** | **10/250 [2,2, 7,2%]** | 9/250 [1,9, 6,7%] | **0/250 [0, 1,5%]** | 6/250 [1,1, 5,1%] |

Pior caso do `dnc` puro: 0,29 s (50×50). O `bt` puro é **mais rápido na mediana**
(2–5×), mas tem cauda pesada: quando trava, não sai em 60 s. O `dnc` troca um
pouco de mediana por **zero timeouts**, e a diferença é significativa (os ICs
totais não se sobrepõem). Os timeouts do `dnc+poda` vêm só da lentidão da poda
(medianas de 10–32 s contra o limite de 60 s), não de travamento.

## Veredito

- **Contagem por blocos: correta e inútil para escalar.** Ela reproduz 9862 em
  todas as partições do 6×6, mas a fase de junção explode já no 8×8. É o mesmo
  limite conhecido do frontier method, então não é contribuição nova.
- **Gerador DnC: confirmado como a solução para a fragilidade.** Em C, ele teve
  0/250 timeouts contra 10/250 do backtracking direto, de 18×18 a 50×50, com pior
  caso de 0,29 s. Peças:
  - **Prior art:** checkpoint por bloco, reinício com orçamento crescente e o
    motor multi-path.
  - **Possível contribuição de engenharia:** a combinação, e o recuo exponencial
    que evita o livelock. `docs/prior-art.md` ainda não cobre reinícios nem
    backjumping. Antes de afirmar novidade, é preciso adicionar Gomes et al.
    (1998), Gaschnig (1979) e Prosser (1993, conflict-directed backjumping).
    O recuo exponencial é parente próximo desses dois últimos.
- **Blocos não-hamiltonianos pequenos: funcionam.** Isso corrige a conclusão
  anterior, que tinha sido causada pelo livelock. Mas não são melhores que 6/4.
- **Poda por vértice de corte: negativo.** Ela quase nunca dispara e custa ~3×
  no contador e 10–200× no gerador. Não deve entrar no motor.
- **Motor em C vs. 2008: negativo honesto.** Ficamos 6–9× atrás de Chalaturnyk
  num hardware muito mais novo, e o paper não deve comparar velocidade de
  contagem com essa tese.
