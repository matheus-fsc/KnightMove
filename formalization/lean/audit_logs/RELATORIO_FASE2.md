# Fase 2: correções dos sorry e formalização do lema de colagem (18/12/2026)

## A. Correções dos sorry (projeto KnightMove, branch experimento/dnc-blocos, sem commit)

Resultado: **0 `sorry`, 0 axiomas próprios** na biblioteca inteira.

| antes | o que virou | arquivo | axiomas |
|---|---|---|---|
| `corner_degree_eq_two_general` (sorry) | **provado** com `simp` (1 < n, 2 < n) | Lemma1.lean | padrão |
| `Q_eq_three_general` (sorry, sombra de `computeQ`) | removido; a matemática é `Q_abstract_eq_three` | TheoremQ3.lean | — |
| `Q_rect_eq_three` (sorry, sombra) | removido; a matemática é `Q_rect_eq_three_proved` (n, m ≥ 6) | RectangularQ3.lean | — |
| `theorem_U_general` (sorry, **falso**) | `theorem_U_general_false` (contraexemplo) + `theorem_U_n6/n7/n8` (forma corrigida, 16 subconjuntos de cantos) | TheoremU.lean | ofReduceBool |
| `strong_xor_conjecture` (sorry, **falso**) | `xor_counterexample`, `strong_xor_conjecture_false` | ConjectureXOR.lean | padrão |
| `face_xor_valid_iff_overlap_pos` (sorry, **falso**) | removido; refutado pelo mesmo `xor_counterexample` | ConjectureXOR.lean | — |
| `axiom face_contiguous_crossing` | removido (vazio como escrito, falso como pretendido) | FaceCycles.lean | — |

`Sorries.lean`, `GF2Path.lean` e os cabeçalhos foram atualizados com o histórico.

### Respostas ao revisor

**1. Cópia da `cota_exata`.** Copiada para `~/Dev/KnightMove/experiments/11_cota_colagem/`, com
conferência por SHA-256 dos `D6x*_exato.json` e do log. Na hora da cópia havia L = 10, 14, 20, 30, 40,
60 e 80. Um vigia em background repete a cópia quando o L = 100 terminar.

**2. Grafo geral ou grafo do cavalo?**

| enunciado | domínio | contraexemplo | fechado como |
|---|---|---|---|
| `theorem_U_general` | **grafo do cavalo** (híbrido toro/plano, `computeQHybrid`) | no próprio cavalo 6×6: H = [c00, c00] dá Q = 0, mas o RHS é 1 | `native_decide`. `decide` trava (o `Id.run` de `gf2Rank` não reduz no elaborador), e `decide +kernel` passou de 3 GB e foi morto (exit 143). Não há como fechar com kernel puro sem reescrever `gf2Rank` |
| `strong_xor_conjecture` | **grafo geral** (`variable {V : Type*}`, `Finset (Sym2 V)`); não menciona o cavalo | `Fin 4`: P = 0–1–2, C = 0–1–3–2–0 | `decide` para todos os fatos finitos (graus, sobreposição, alternância, grau 3 no XOR). Duas partes não são decidíveis em v4.16 e saem por prova direta: a aciclicidade de P (lema `isAcyclic_of_card_le_two`: um ciclo tem ≥ 3 arestas distintas) e o passeio fechado de C (`Walk.cons_isCycle_iff` + `simp`). Só axiomas padrão |
| `face_xor_valid_iff_overlap_pos` | **grafo geral** (`PlaneGraph V` abstrato) | o mesmo; C é a face externa do grafo plano P ∪ C | idem. A estrutura `PlaneGraph` não foi instanciada: `face_generating` quantifica sobre todo `Finset (Sym2 V)`, inclusive laços e arestas fora de `graph`, o que torna instâncias quase impossíveis (é um defeito da definição, registrado em FaceCycles.lean) |

Ordem dos passos: os contraexemplos da XOR foram fechados num arquivo separado antes de substituir os
teoremas. O do Teorema U foi acrescentado logo depois da correção, com `native_decide`.

**Onde o paper `knight_tour_tightness_v6.tex` cita cada um:**

- **Teorema U**, linhas 871–948 (§ "Família híbrida e Teorema U", `\begin{theorem}[Teorema U]\proved\;\verified`, l. 893–900). O enunciado do paper está **correto** (H ⊆ Corners); só o Lean estava errado. Mas a etiqueta `\proved` vale para a prova em papel, não para o Lean: a versão geral não está formalizada, só n ∈ {6, 7, 8}, com `native_decide`. Na l. 35 há um comentário de changelog: "Teorema U generalizado n=6 -> n>=6".
- **ConjectureXOR ×2 e o axioma**: o paper não os enuncia como teoremas. Aparecem em dois lugares:
  - l. 474–476 (trabalhos relacionados): "A condição de planaridade de Mac Lane justifica por que ciclos-face cruzam caminhos de forma contígua". **Isso é exatamente o axioma falso** e precisa ser corrigido ou retirado.
  - l. 1618–1625 (§ Formalização em Lean): "seis sorry (Lemma1, ConjectureXOR×2, TheoremU, TheoremQ3, RectangularQ3). Todos são a forma computacional de teoremas cuja forma abstrata está provada". **Falso para ConjectureXOR×2** (enunciados falsos, sem versão abstrata) **e para TheoremU** (sem versão abstrata formalizada). Agora o parágrafo deve dizer: zero sorry, zero axiomas próprios, mais o que foi refutado.
- Não editei o paper: está fora do escopo e o pedido era só listar.

**3. Teoremas que dependem de `Lean.ofReduceBool`.** Lista completa na seção C, gerada da auditoria
final.

## B. Formalização do lema de colagem: `KnightTour/Gluing/`

Arquivos: `Switch.lean`, `Fuse.lean`, `Tree.lean`, `Map.lean`, `Knight.lean` (agregados em
`KnightTour/Gluing.lean` e importados pela raiz). **Nenhum sorry, nenhum native_decide;** todos os
teoremas usam só `propext`, `Classical.choice` e `Quot.sound` (`axioms_fase2.txt`).

### Escolha da representação

Um ciclo hamiltoniano é um **conjunto de arestas** F (`IsHamOn G S F`): as arestas são de G e ficam
dentro de S, todo vértice de S tem grau 2 em F, e S é conexo em `fromEdgeSet F`. Para |S| ≥ 3 isso é
um único ciclo que passa por todo S, e é exatamente o que a matriz de transferência conta (ciclos não
direcionados como conjuntos de arestas). A alternativa com `Equiv.Perm` (sucessor) foi descartada:
a fusão exige orientações compatíveis nos dois blocos (no sentido errado, as arestas que cruzam viram
o par que não é movimento de cavalo), o que obriga a reverter componentes e a dividir a contagem por
2. Com conjuntos de arestas, a junção dos ciclos sai de um argumento de paridade (aperto de mãos numa
componente) e não precisa de teoria de ciclos de permutação.

Ponto em aberto declarado: a equivalência "conexo e 2-regular ⇔ `Walk.IsHamiltonianCycle` do Mathlib"
não foi formalizada. Ela não é necessária para o resultado, porque D e N estão definidos na mesma
forma, mas a nota diz isso explicitamente.

### Teoremas

| lema | nome Lean | enunciado |
|---|---|---|
| sem pontes | `reach_erase_of_even` | grafo com todos os graus pares ⇒ nenhuma aresta é ponte |
| Lema 1 (núcleo) | `switch_spec` | se a₁a₂ e b₁b₂ estão em componentes diferentes, a troca preserva graus e alcançabilidade e liga a₁ a b₁ |
| **Lema 1** | `fuse_isHamOn` | C₁ ciclo em S, C₂ ciclo em T, S ∩ T = ∅, a₁b₁ e a₂b₂ ∈ G ⇒ a troca é um ciclo em S ∪ T |
| Lema 3 (núcleo) | `recoverLeft_switch`, `recoverRight_switch` | dá para recuperar C₁ e C₂ do resultado da fusão |
| **Lema 2** | `GluingData.glue_isHamOn` (invariante `glue_inv`) | fusões ao longo da árvore dão um ciclo hamiltoniano de G |
| **Lema 3** | `GluingData.glue_injective` | o mapa (ciclos dos blocos) → tour é injetivo |
| **Teorema abstrato** | `GluingData.card_ham_ge` | ∀ i, D ≤ #Cyc(i) ⇒ D^(m+1) ≤ #Ham(G) |
| transporte | `IsHamOn.map`, `card_le_of_embedding` | ciclos passam por mergulhos de grafos |
| cavalo | `kmove_iff_natAbs` | a adjacência usada é a mesma do projeto (\|Δi\|·\|Δj\| = 2) |
| portas | `fourDoors_edges` | as 4 portas são arestas do cavalo, ∀ l ≥ 3 |
| losangos | `KParams.adj` | as arestas que cruzam são do cavalo (horizontal e vertical, L genérico) |
| distinção | `KParams.up_inj`, `KParams.up_ne_down` | as portas usadas são arestas distintas duas a duas |
| **Teorema (cavalo)** | `knight_gluing_bound` | q, p ≥ 1, L = 2l, l ≥ 3: D(6×L)^(q·p) ≤ N((6q)×(pL)) |
| **Corolário** | `knight_gluing_bound_square` | 6 \| n, L \| n ⇒ D(6×L)^(n²/(6L)) ≤ N(n×n) |

`Dblock l hl` (= D(6×L)) e `Nham h w` (= N) são **definidos** em Lean. O valor numérico de D vem do
programa em C e não entra em Lean, nem como hipótese, porque o teorema já é sobre o próprio D. As
portas no Lean são exatamente as passadas ao `tmE`: para L = 60, `1 0 3 1 | 2 58 4 59 | 0 29 1 31 |
4 30 5 32`.

Hipóteses mais fracas que as do enunciado: **não** é preciso que as quádruplas sejam disjuntas em
vértices, basta que as portas usadas sejam arestas distintas. Os blocos de borda usam menos portas,
e a condição "contém as 4 portas" é mais forte, então a contagem continua valendo.

Não feito (opcional, "não force"): verificar em Lean a contagem 1228 do 6×6 com as 4 portas. Até
`decide +kernel` de uma conectividade simples (bulk 6×6) estourou a memória, e contar ciclos
hamiltonianos de um grafo de 36 vértices por `decide` é inviável; com `native_decide` dependeria do
compilador, o que não acrescenta nada à dupla conferência em C.

## C. Lista de teoremas com `Lean.ofReduceBool`

(gerada de `axioms_final.tsv` depois do build limpo; ver abaixo)

Build limpo final: `lake_build_final_limpo.log` (2636/2636, 0 erros, 0 `sorry`, 5 min 48 s). Auditoria: `axioms_final.tsv`, com 246 teoremas: **0 `sorryAx`**, 0 axiomas próprios.

**51 teoremas dependem de `Lean.ofReduceBool`** (native_decide). Nenhum é do módulo `Gluing`:

- `BulkConnectivity`: `bulk_conn_10`, `bulk_conn_6`, `bulk_conn_7`, `bulk_conn_8`, `bulk_connected_general`
- `Connectivity`: `Q_eq_three_n10`, `Q_eq_three_n4`, `Q_eq_three_n5`, `Q_eq_three_n7`, `Q_eq_three_n8`, `Q_eq_three_n9`, `bulk_connected_6`, `bulk_connected_8`
- `CornerFiber`: `finrank_le_of_fiberOne`
- `Lemma1`: `corner_00_degree_n10`, `corner_00_degree_n6`, `corner_00_degree_n8`, `corner_0n_degree_n6`, `corner_0n_degree_n8`, `corner_degree_eq_two_n4`, `corner_degree_eq_two_n5`, `corner_n0_degree_n6`, `corner_n0_degree_n8`, `corner_nn_degree_n6`, `corner_nn_degree_n8`
- `PuncGraph`: `card_connectedComponent_punc`, `compIdxLift_injective`, `punc_reachable_of_noncorner`
- `QAbstract`: `Q_abstract_eq_three`, `corner_reps_linearIndependent`, `three_vecs_linearIndependent`
- `RectBulkConnectivity`: `bulkR_conn_66`, `bulkR_conn_67`, `bulkR_conn_76`, `bulkR_conn_77`, `bulkR_connected`, `bulkR_connected_general`
- `RectQAbstract`: `Q_abstract_rect_eq_three`, `corner_reps_linearIndependentR`, `three_vecs_linearIndependentR`
- `RectangularQ3`: `Q_rect_eq_three_proved`
- `Reduction`: `dim_ZBulk`, `reduction`
- `TheoremQ3`: `Q_eq_three_general_proved`, `Q_eq_three_n6`, `lemma_2_7_corner00_n6`, `num_xor_vectors_n6`
- `TheoremU`: `theorem_U_general_false`, `theorem_U_n6`, `theorem_U_n7`, `theorem_U_n8`

Em particular, os resultados principais de Q herdam a dependência dos casos base: `Q_abstract_eq_three`, `Q_abstract_rect_eq_three`, `bulk_connected_general`, `bulkR_connected(_general)`, `card_connectedComponent_punc`, `reduction`.
