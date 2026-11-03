# MRV (fail-first) na pressão de vértice

Validação local de um teste feito numa sessão em nuvem (commit `563a368`,
Python 3.13 puro, Xeon 2,8 GHz, 2 núcleos): trocar o sinal da folga no
desempate da escolha de vértice.

```python
# atual: grau alto, depois MAIOR folga
score = grau * 100 + (total_inc - n_inactive - 2)
# MRV:   grau alto, depois MENOR folga
score = grau * 100 - (total_inc - n_inactive - 2)
```

**Não é ideia nova.** É a heurística *minimum remaining values* / *fail-first*
de CSP (Haralick & Elliott, 1980), e no passeio do cavalo é parente direta da
regra de Warnsdorff (1823): ir para onde há menos saídas. O que este
experimento mede é só se ela vale **neste** motor (R2 + union-find + f∞).

## Maquinário

- O código local é **idêntico** ao da nuvem: `HEAD = 563a368`, árvore limpa.
  A heurística local é a descrita: `+folga` com `best_score = -1` em
  `core/knight_tours.py` e `core/knight_tours_hybrid.py`, e `+folga` com
  `best_score = -10**9` em `solvers/knight_tours_optimized/core.py`.
- `core_numba.py` **não** tem heurística própria: importa `choose_next_edge` de
  `core.py`. O JIT cobre só `process_queue`.
- A híbrida conta `nodes_explored` por chamada de `_backtrack`, não por
  `fix_and_propagate`. Aqui todos os motores são contados da mesma forma,
  pelas chamadas de `fix_and_propagate` (wrapper em `variantes.py`).
- A Tabela 9 do paper **não usa `core/`**. Ela usa `TheoryHeuristicV2`
  (`local_phase_heuristic/theory_heuristic.py`): mesma fórmula de pressão,
  mas com `argmax` determinístico. `benchmarks/benchmark_tabela9_completo.py`
  está quebrado desde a reorganização (aponta para
  `benchmarks/incremental_subtour`, que não existe).

## Ambiente

| | aqui | Tabela 9 do paper |
|---|---|---|
| CPU | i7-13620H (6P + 4E, 16 threads), execuções presas a núcleos P | não informado |
| Python | 3.14.8 | 3.14 |
| numpy / numba | 2.4.6 / 0.67.0 | — |
| Z3 | 5.1.0 | 4.16.0 |
| SO | Linux 7.3.0 CachyOS | Linux 7.0.9 CachyOS |

Provavelmente é a mesma máquina, com o software atualizado, mas o paper não
registra a CPU, então não dá para afirmar. Os tours/s absolutos daqui **não
são comparáveis** com os publicados. Só as razões atual/MRV medidas no mesmo
par são.

## Implementação

`variantes.py` gera uma cópia fiel de `_choose_next_edge` com dois
parâmetros, `sinal` e `piso`, e troca o nome global no módulo do motor
dentro de um *context manager*. `core/` e `solvers/` não foram alterados. Com
`sinal = +1` a cópia reproduz o original tour a tour (mesmos 9862 tours, na
mesma ordem, com as mesmas fixações).

| script | item |
|---|---|
| `e1_exaustivo_6x6.py` | 1, 2, 3: exaustivo 6×6 em 4 motores × 4 sementes, mecanismo, armadilha |
| `e1b_tempo_intercalado.py` | 1 (tempo): 12 pares atual/MRV alternados no mesmo núcleo |
| `e2_fragilidade.py` | 4, 5: 18×18 e 24×24, K = 20, 60 s, sementes 0..49 |
| `e3_vies_rank_8x8.py` | 6: rank GF(2) dos primeiros 20 000 tours no 8×8 |
| `e4_tabela9.py` | Tabela 9: 10×10, 300 s por método, atual e MRV em núcleos pareados |
| `e5_lut_vs_finf.py` | 7: ordem das prioridades da LUT vs. tabela f∞ |

Dados em `data/*.json`, saídas de terminal em `data/logs/`.

## Nuvem vs. local

| # | nuvem | local | |
|---|---|---|---|
| 1 | 6×6: ≈52 000 → ≈38 900 fixações (−25%) | 51 998 → 38 947 (−25,1%), média de 4 sementes, idêntica nos 4 motores | ✅ |
| 1 | sempre 9862 | 9862 distintos e válidos em todas as 32 execuções | ✅ |
| 1 | tempo ≈ −20% | intercalado: MRV/atual = **0,744** no core (0,738–0,748) e **0,780** no numba | ✅ (um pouco melhor) |
| 2 | híbrida = original no 6×6 | mesma sequência de tours e mesmas fixações, nas duas variantes e nas 4 sementes | ✅ |
| 3 | grau 1 e folga 1 em 93% vs. 53% das decisões | 93,4% vs. 52,8% | ✅ |
| 3 | decisões até o tour: 26,2 → 23,1 | 26,2 → 23,1 (semente 0); 26,3 → 23,5 (média) | ✅ |
| 3 | arestas forçadas por fixação: 4,6 vs. 4,4 | 5,4 vs. 5,2 (inclui a aresta decidida, só status OK) | ≈ a definição muda o valor; a conclusão (≈ igual) se mantém |
| 4 | 18×18: 2/15 vs. 0/15 | sementes 0–14: **2/15 vs. 0/15** | ✅ exato |
| 4 | 24×24: 1/15 vs. 0/15 | sementes 0–14: **1/15 vs. 0/15** | ✅ exato |
| 4 | pior caso do MRV: 0,3 s (18) e 0,7 s (24) | 0,21 s (18) e **8,2 s** (24, 50 sementes) | ❌ a cauda existe; 15 sementes não a viram |
| 5 | — | ver tabela de fragilidade | MRV **reduz**, não elimina |
| 6 | rank 34–37 (atual) e 39–48 (MRV), esperado 102 | 34–37 e 39–48 | ✅ idêntico |
| 7 | (hipótese) a LUT ordena como f∞ | igual no 6×6 e no 8×8; **diverge a partir do 10×10** (L3 vs. L4) | ✅ explica o item 2, mas só até o 8×8 |

### Armadilha do `best_score = -1`: não dispara em tours fechados

Com o MRV, um vértice de grau 0 e folga 6 tem score −6, e com `piso = -1` ele
nunca seria escolhido. O teste mostra que isso **não perde tours**: com
`piso = -1`, o MRV dá os mesmos 9862 tours e as mesmas fixações (core e
híbrida, 4 sementes). O motivo: depois da propagação dos cantos sempre há
arestas ativas, e toda componente aberta tem uma ponta de grau 1 com aresta
livre (senão R2 já teria dado contradição), com score ≥ 94. Um vértice de
grau 0 só seria o melhor sem nenhuma aresta ativa. O patch usa `-10**9`
mesmo assim, porque motores sem cantos forçados (caminhos, patch, toro)
não têm essa garantia.

### Fragilidade (itens 4 e 5): 50 sementes, K = 20, timeout de 60 s

IC de 95% de Wilson para a taxa de timeout. Mediana e pior caso só entre as
execuções que terminaram.

| n | motor | variante | timeouts | IC 95% | mediana | pior |
|---|---|---|---|---|---|---|
| 18 | core | atual | 5/50 | 4–21% | 0,23 s | 0,28 s |
| 18 | core | **MRV** | **1/50** (semente 41) | 0,4–10% | 0,19 s | 0,21 s |
| 24 | core | atual | 3/50 | 2–16% | 0,71 s | 35,5 s |
| 24 | core | **MRV** | **0/50** | 0–7% | 0,59 s | 8,2 s |
| 18 | numba | atual / MRV | 5/50 / 1/50 | mesmas sementes do core | | |
| 24 | numba | atual / MRV | 3/50 / 0/50 | mesmas sementes do core | | |
| 18 | híbrida | atual | 9/50 | 10–31% | 0,23 s | 6,5 s |
| 18 | híbrida | MRV | 1/50 | 0,4–10% | 0,19 s | 1,2 s |
| 24 | híbrida | atual | **16/50** | 21–46% | 0,72 s | 5,7 s |
| 24 | híbrida | MRV | **7/50** | 7–26% | 0,62 s | 0,66 s |

O numba tem exatamente as mesmas sementes problemáticas do core, o que é
esperado: a busca é a mesma e só a propagação é compilada. O remark do paper
("~40% dos seeds causam timeout no 18²") não se reproduz no core: são 10%
(IC 4–21%).

### Tabela 9: 10×10, 300 s

Cada par atual/MRV rodou simultaneamente em dois núcleos P. Entre pares
diferentes a carga da máquina variou (o par da híbrida rodou com outros 4
núcleos ocupados), então compare tours/s **dentro** de cada linha. Os nós por
tour não dependem da carga.

| método | atual tours/s | MRV tours/s | razão | nós/tour atual → MRV |
|---|---|---|---|---|
| `TheoryHeuristicV2` f∞ ("BT theory") | 80,2 | 126,4 | **1,58** | 4,36 → 3,62 |
| `TheoryHeuristicV2` f = 0,25 ("BT uniforme") | 119,8 | 119,1 | **0,99** | 3,72 → 3,83 |
| core f∞ | 2072 | 2519 | **1,22** | 4,44 → 3,53 |
| core f = 0,25 | 1658 | 2343 | **1,41** | 5,58 → 3,68 |
| híbrida (LUT) | 1837 | 2249 | **1,22** | 4,43 → 3,52 |
| numba f∞ | 3033 | **3520** | **1,16** | 4,51 → 3,53 |

O `TheoryHeuristicV2` só confere o relógio a cada 65 536 nós, então suas
execuções duraram 374–441 s. Os tours/s já estão divididos pelo tempo real.

## Leituras

1. **O MRV funciona pelo mecanismo descrito.** Ele concentra as decisões em
   vértices com uma aresta ativa e só duas saídas (93% contra 53%), onde
   qualquer escolha é quase forçada. Assim a árvore fica mais rasa (−3
   decisões por tour) sem propagar mais por fixação.
2. **O ganho é robusto entre motores, mas não universal.** Nos motores de
   `core/` e `solvers/`, o MRV reduz 20–34% dos nós por tour e aumenta a vazão em 16–41%.
   No motor da Tabela 9 com f uniforme ele **não ajuda nada** (0,99×). Lá, o
   `argmax` determinístico e a ausência de desempate aleatório mudam o
   quadro, e o ganho de 1,58× com f∞ aparece só junto com a tabela.
3. **Inversão na Tabela 9.** O paper diz que f∞ é mais lenta que a uniforme
   (254 vs. 336 tours/s). Com o MRV no mesmo motor, f∞ passa a uniforme
   (126 vs. 119). No core, f∞ + MRV (2519) também supera uniforme + MRV
   (2343). A "f∞ marginal" do remark era, em parte, efeito da heurística de
   vértice.
4. **A LUT da híbrida é resultado negativo.** Ela empata com f∞ no 6×6 e no
   8×8 (mesma ordem de prioridades) e no 10×10 em nós por tour (3,52 vs.
   3,53), mas é **mais frágil** nos tabuleiros grandes: 16/50 timeouts no
   24×24 contra 3/50 da f∞, e com MRV 7/50 contra 0/50 (ICs disjuntos). O
   speedup de `benchmarks/benchmark_exhaustive_6x6.py` era ruído de tempo:
   as fixações são idênticas.
5. **O viés de amostragem continua.** Os primeiros 20 000 tours têm rank
   34–48, contra 102. O MRV aumenta um pouco a diversidade, mas nenhum dos
   dois serve para estimar rank sem *jitter*.

## Veredito

**Confirmado, com ressalvas.** Todos os números da nuvem se reproduzem na
máquina local, e o item 4 bate até nas sementes. O MRV reduz 25% das
fixações no 6×6 (−22 a −26% de tempo), aumenta a vazão no 10×10 em 16 a 41% e reduz a taxa de timeout no
18×18 e no 24×24 (de 10% para 2% e de 6% para 0%, em 50 sementes). Por isso
vira o novo padrão na branch `mrv-padrao`.

Ressalvas medidas, não opinião:

- **A fragilidade não some.** O MRV ainda dá timeout no 18×18 (semente 41) e
  tem cauda de 8 s no 24×24. As 15 sementes da nuvem eram poucas para ver
  isso. O DnC continua sendo a resposta para `n >= 18`.
- **O ganho depende do resto do motor.** No `TheoryHeuristicV2` com f
  uniforme ele é nulo.
- **A LUT da híbrida não deve virar padrão:** é mais frágil que a tabela f∞,
  com ou sem MRV.

**Nota para a Seção 4.1 do paper** (`knight_tour_complete_v3.tex`, linha
"Pressão de vértice"; essa linha do paper já está marcada como obsoleta em
`docs/paper-status.md`, mas o texto continua lá). O texto diz que a pressão
"prioriza vértices com mais restrições acumuladas". O código da versão
publicada faz isso só no primeiro critério (grau ativo). No desempate, ele
prefere o vértice com **mais** arestas disponíveis, ou seja, **menos**
restrito, o oposto do fail-first. Com o MRV o texto passa a descrever o
código. A Tabela 9 e o remark "f∞ marginal" foram medidos com a versão
antiga e precisam ser refeitos ou anotados.
