# 10b — Cadeia que propõe só flips válidos: resultado NEGATIVO

**Pergunta.** A cadeia de `cadeia_numba.py` sorteia um ciclo entre todos os
nC (668 no 6×6, 5468 no 10×10) e rejeita ~98 % das propostas. Uma cadeia que
mantém a lista A(T) dos flips válidos do tour atual e propõe só nela gasta
menos tempo por amostra independente?

**Resposta: não.** Ela é **3,3× mais lenta no 6×6, 9× no 8×8 e 11,6× no
10×10**, medida em segundos por amostra efetivamente independente, com
1 thread nas duas. A diferença cresce com n. O motivo é estrutural e está
explicado abaixo.

## Arquivos (novos; nada existente foi alterado)

| arquivo | o quê |
|---|---|
| `cadeia_validos.py` | a cadeia: `MotorValidos`, kernel `@njit` com cadeias em `prange`, mesmo RNG e mesmos ciclos de `cadeia_numba.py` (importa de lá, sem alterá-lo) |
| `valida_validos_6x6.py` | estado incremental × recálculo do zero; amostras × uniforme exata |
| `compara_validos.py` | comparação com a cadeia atual: tempo por proposta, aceitação, τ_int, segundos por amostra independente |
| `resultados/valida_validos_6x6_N*.json`, `resultados/compara_validos_{6,8,10}.json` | resultados |

## A cadeia

- **Proposta**: h uniforme em A(T). Aceita com probabilidade
  min(1, |A(T)|/|A(T')|). Como h é válido em T ⟺ h é válido em T ⊕ h (o mesmo
  ciclo desfaz o flip), a cadeia é reversível e a estacionária é a uniforme
  sobre os tours.
- **Alternância (local)**: o contador cnt1[k]/cnt2[k] guarda quantas arestas
  de cada emparelhamento do ciclo k estão em T. Ele é atualizado pela lista
  de incidência aresta → ciclos, só nas 2m ≤ 6 arestas trocadas (cerca de
  112 incidências por aresta no 10×10). A lista de alternantes é mantida com
  inserção e remoção O(1).
- **Validade (NÃO local), o ponto delicado**: a validade de um ciclo
  alternante depende da ordem cíclica e da orientação, no tour, das suas
  arestas removidas. Ver `KnightMove/experiments/14_geometria_flips/COMUTACAO.md`:
  um flip inverte ou desloca arcos inteiros e muda a validade de flips que o
  **cruzam na ordem do tour**, por mais longe que estejam no tabuleiro (no
  6×6, 17 % dos pares com vértices disjuntos). Não existe atualização "só na
  vizinhança". O tratamento exato adotado é este: a cada proposta, **todos**
  os alternantes de T' são reavaliados. T' não é reconstruído para isso. A
  posição nova de cada vértice é uma função afim por partes da antiga (≤ 3
  arcos, cada um deslocado e talvez invertido), e a validade de cada ciclo sai
  de uma consulta a uma tabela de 16 bits por (ciclo, lado), indexada pela
  orientação das arestas removidas e pela ordem cíclica dos cortes. Essa tabela
  é a estrutura de "bola de raio 1" de COMUTACAO.md. Só a proposta aceita
  reescreve ordem/pos, em O(V).
- **Conferência**: o estado incremental (contadores, alternantes, lista de
  válidos, ordem/pos) foi comparado com o recálculo do zero, que usa a
  checagem independente `_um_ciclo_apos_flip` de `cadeia_numba.py`, em
  **4800 estados: 0 discrepâncias**. O mesmo valeu em 8×8 e 10×10
  (80 estados cada, teste de bancada).

## Validação no 6×6 (contra a uniforme exata sobre os 9862 tours)

`valida_validos_6x6.py --N 1000000 --a-cada 200` (16 cadeias, amostra a cada
200 propostas ≈ 9 τ_int):

| | cadeia de válidos | i.i.d. ideal / exato |
|---|---|---|
| TV com N = 10⁶ | **0,0401** | 0,0395 |
| tours distintos visitados | 9862 | 9862 |
| classes (H+,V+) | 0,3956 / 0,2375 / 0,2369 / 0,1300 | 0,3965 / 0,2369 / 0,2369 / 0,1298 |
| χ² das classes (3 gl) | 3,92 (p ≈ 0,27) | |
| erro máximo de marginal por aresta | 0,0018 | ≈ 0,0015 esperado (3σ de 80 arestas) |
| **⟨\|A(T)\|⟩ amostrado** | **13,7465** | exato 13,7465 |

O último teste é o mais sensível à correção de MH. Sem ela, a cadeia amostraria
∝ |A(T)|, e a média seria ⟨d²⟩/⟨d⟩ ≈ 14,6. Com N = 10⁵ (espaçamento 100), o
χ² deu 7,79 (p ≈ 0,05) e ⟨|A|⟩ = 13,725 (−1,8σ). Com 10⁶ amostras e o
espaçamento dobrado, os dois desvios somem. Leio isso como flutuação com
amostras correlacionadas, mas fica registrado. A execução de 10⁶ levou 150 s,
acima da meta de ~1 min.

## Comparação (mesma máquina, 1 thread, 4 cadeias em série, observáveis de `mistura.py`)

| n | cadeia | µs/proposta | aceitação | pior τ_int (propostas) | **µs por amostra independente** | τ em flips aceitos |
|---|---|---|---|---|---|---|
| 6 | atual | 0,023 | 2,06 % | 1106 | **25,6** | 22,8 |
| 6 | válidos | 3,74 | 90,95 % | 22,6 | **84,6** (3,3× pior) | 20,6 |
| 8 | atual | 0,027 | 2,07 % | 1869 | **51,0** | 38,7 |
| 8 | válidos | 10,85 | 95,48 % | 42,6 | **462** (9,1× pior) | 40,7 |
| 10 | atual | 0,033 | 2,04 % | 3636 | **121** | 74,2 |
| 10 | válidos | 18,43 | 97,33 % | 76,3 | **1405** (11,6× pior) | 74,3 |

τ_int pela janela de Sokal, na segunda metade de cada cadeia, com 2600 a
44.000 τ por cadeia. O τ da cadeia atual no 6×6 (1106) bate com o valor exato
da medição 3 da pasta 14 (τ_int das indicadoras de aresta ≤ 1055; t_rel = 1121).
O do 10×10 (3636) bate com o de `mistura.py` (3,7×10³).

**Vários threads (16).** A escala é parecida nas duas: 5,6–8,0× na atual e
5,8–6,7× na de válidos. Em vazão absoluta, a atual faz 2,0–3,5×10⁸ propostas/s
e a de válidos faz 0,36–1,7×10⁶. O paralelismo não muda o veredito.

## Por que perde (e por que não dá para consertar com micro-otimização)

1. **Em flips aceitos, as duas cadeias são a mesma.** Na cadeia atual, a
   sequência de flips aceitos é exatamente "escolha um flip válido uniforme",
   porque a proposta uniforme entre todos os ciclos, condicionada a ser válida,
   é uniforme em A(T). O tempo de espera geométrico corrige o peso |A(T)|. A
   cadeia de válidos troca esse tempo de espera por uma rejeição de MH de
   3–9 %. A medida confirma isso: τ em flips aceitos dá razão
   válidos/atual de **0,90 / 1,05 / 1,00**. Propor só válidos **não mistura
   mais rápido**. Só pode ganhar se cada flip sair mais barato.
2. **Na cadeia atual, cada flip custa pouco.** São ~50 propostas rejeitadas
   em O(1), a 23–33 ns cada, o que dá ≈ 1,1–1,6 µs por flip aceito. Esse valor
   é **constante em n**, porque nC/|A(T)| ≈ 50 em todos os tamanhos.
3. **Na cadeia de válidos, o custo é Θ(#alternantes) por flip.** Como a
   validade não é local (COMUTACAO.md), cada passo precisa reavaliar todos os
   alternantes: ~34 no 6×6, ~115 no 8×8 e ~217 no 10×10, um número que cresce
   como n². Some-se a manutenção da alternância (~6 × 112 incidências no
   10×10). Mesmo um ideal de ~7 ns por reavaliação, que é o melhor medido em
   bancada isolada, daria ≥ 1,5 µs no 10×10. Isso **empata** com a cadeia atual
   e perde para n maior. O kernel real gasta 3,7–18 µs.

Alternativa considerada e não implementada: a cadeia "sem rejeição" de
Bortz–Kalos–Lebowitz (n-fold way), que simula a cadeia atual pulando direto
para o próximo flip aceito, com tempo de espera sorteado. Ela precisa de
|A(T)| exato após cada flip, ou seja, do mesmo recálculo Θ(#alternantes), e
herda o mesmo custo. Pelo argumento do item 3, não deve ganhar.

## Veredito

**Negativo.** Propor só flips válidos, com correção de Metropolis–Hastings,
está correto: TV = i.i.d., ⟨|A|⟩ exato e 0 discrepâncias no estado
incremental. Mas a cadeia é **3,3× (6×6), 9× (8×8) e 11,6× (10×10) mais
lenta** por amostra independente. A rejeição da cadeia atual já é quase de
graça (≈ 30 ns), e em flips aceitos as duas cadeias misturam igual. A
validade de um flip depende da ordem cíclica do tour inteiro, então manter a
lista custa Θ(n²) por passo, contra Θ(1) amortizado na cadeia atual. Se o
gargalo for o tempo por amostra independente, o ganho terá de vir de
**movimentos maiores** (mais mudança por flip aceito) ou de reduzir τ em
flips aceitos. A taxa de aceitação não é o problema.
