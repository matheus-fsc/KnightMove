# Fase 1: auditoria das provas em Lean (18/12/2026)

## 1. Projetos encontrados

| projeto (`~/Dev/…/formalization/lean`) | branch | Lean | Mathlib |
|---|---|---|---|
| knight_tour (legado) | lean-bulk-connectivity | v4.16.0 | v4.16.0 = a6276f4c6097675b1cf5ebd49b1146b735f38c02 |
| KnightMove | experimento/dnc-blocos | v4.16.0 | idem |
| KnightMove-auditoria | auditoria/desempenho | v4.16.0 | idem |
| KnightMove-loop | loop/otimizacao | v4.16.0 | idem |
| KnightMove-cadeia | experimento/cadeia-flips-numba | v4.16.0 | idem |

Os cinco têm **fontes idênticas**: 26 arquivos `.lean`, 4051 linhas, o mesmo hash SHA-256 do conjunto.
A auditoria foi feita uma vez só, no `KnightMove`. Nenhum dos cinco tinha `.lake`: um programa de
limpeza apagou o cache de compilação.

Versões (`versions.txt`): Lake 5.0.0-128a1e6, Lean 4.16.0 (commit 128a1e6b0a82).

## 2. Build do zero

- `lake exe cache get`: oleans do Mathlib baixados com sucesso, 1 min 33 s (`cache_get.log`).
- `lake build -v`: **2630/2630, exit 0, 0 erros**, 7 min 42 s (`lake_build.log`).
  Avisos `declaration uses 'sorry'`: exatamente 6 (lista na seção 4).

## 3. Axiomas

`AuditAxioms.lean` roda `collectAxioms`, a mesma rotina de `#print axioms`, em **todos os 164
teoremas** dos módulos `KnightTour.*`. A saída completa está em `axioms.tsv`.

| conjunto de axiomas | nº de teoremas |
|---|---|
| nenhum | 2 |
| `propext, Quot.sound` | 25 |
| `propext, Quot.sound, Classical.choice` (padrão) | 84 |
| padrão + `Lean.ofReduceBool` (**native_decide**) | 45 + 2 |
| padrão + `sorryAx` | 5 |
| padrão + `sorryAx` + `KnightTour.face_contiguous_crossing` | 1 |

O único axioma declarado pelo usuário é `face_contiguous_crossing` (FaceCycles.lean:61), usado por um
só teorema. Não há `admit`, `unsafe`, `implemented_by` nem `opaque` (o grep só acha essas palavras em
comentários; ver `grep_suspeitos.txt`).

**native_decide.** Os resultados principais (`Q_abstract_eq_three`, `Q_abstract_rect_eq_three`,
`bulk_connected_general`, `bulkR_connected`, `card_connectedComponent_punc` e `reduction`) dependem de
`Lean.ofReduceBool`. A dependência vem dos casos base `(Bulk 6).Connected` e `(Bulk 7).Connected`
(e dos análogos retangulares) e de `punc_reachable_of_noncorner`. Testei `decide +kernel` em
`(Bulk 6).Connected`: o processo foi morto pelo OOM killer depois de cerca de 3 min (exit 137). Trocar
por kernel exige uma prova explícita de conectividade, por exemplo com caminhos testemunhas.

## 4. Tabela dos teoremas principais

| arquivo | teorema | enunciado | status | axiomas além do padrão |
|---|---|---|---|---|
| QAbstract | `Q_abstract_eq_three` | ∀ n ≥ 6, Q(n) = 3 (dimensão no quociente F₂^E/row ∂₁) | fechado | ofReduceBool |
| RectQAbstract | `Q_abstract_rect_eq_three` | ∀ n, m ≥ 6, Q(n,m) = 3 | fechado | ofReduceBool |
| BulkConnectivity | `bulk_connected_general` | grafo do cavalo sem os 4 cantos é conexo, n ≥ 6 | fechado | ofReduceBool |
| RectBulkConnectivity | `bulkR_connected` | idem, n×m, n, m ≥ 6 | fechado | ofReduceBool |
| CycleSpaceDim | `finrank_cycleSpace_general` | dim Z₁ = \|E\| − \|V\| + c (qualquer grafo finito) | fechado | — |
| PuncGraph | `card_connectedComponent_punc` | o grafo perfurado tem 5 componentes, n ≥ 6 | fechado | ofReduceBool |
| Reduction | `reduction` | Z_bulk ⊆ H, H contém τ que atinge Mand e dim H ≤ β₁−3 ⇒ dim H = β₁−3 | fechado | ofReduceBool |
| CornerFiber | `finrank_le_of_fiberOne` | cota de dimensão pela fibra dos cantos | fechado | — |
| EdgewiseConst | `edgewise_const_of_connected` | f constante nas arestas de um grafo conexo ⇒ f constante | fechado | nenhum |
| ConjectureXOR | `overlap_zero_implies_invalid` | ciclo disjunto do caminho ⇒ XOR não é caminho | fechado | — |
| GF2Path | `xor_path_cycle_degrees` | alternância ⇒ grau 2 nos vértices de sobreposição | fechado | — |
| Lemma1 / Connectivity / TheoremQ3 | `corner_*_degree_n*`, `Q_eq_three_n{4..10}`, `bulk_conn_*` | casos concretos | fechado | ofReduceBool |
| Lemma1:62 | `corner_degree_eq_two_general` | canto (0,0) tem grau 2, n ≥ 4 | **sorry** | sorryAx |
| TheoremQ3:86 | `Q_eq_three_general` | `computeQ n = 3`, n ≥ 4 | **sorry** | sorryAx |
| RectangularQ3:104 | `Q_rect_eq_three` | `computeQRect n m = 3`, n, m ≥ 4 | **sorry** | sorryAx |
| TheoremU:116 | `theorem_U_general` | `computeQHybrid n H = \|H\| − 1` | **sorry** | sorryAx |
| ConjectureXOR:84 | `strong_xor_conjecture` | sobreposição ≥ 1 ⇒ (XOR válido ⇔ contiguidade) | **sorry** | sorryAx |
| ConjectureXOR:119 | `face_xor_valid_iff_overlap_pos` | face alternante com sobreposição ≥ 1 ⇒ XOR válido | **sorry** | sorryAx + axioma |

## 5. Análise dos 6 sorry e do axioma

| # | sorry | veredito | o que falta |
|---|---|---|---|
| 1 | `corner_degree_eq_two_general` | **verdadeiro, já fechado** na sonda (`SorryProbe.lean`), com `simp [knightDegree, …, h1, h2]`; axiomas: só os padrão | trocar a prova (2 linhas) |
| 2 | `Q_eq_three_general` (`computeQ`) | verdadeiro, mas é a "sombra" computacional; a matemática já está provada como `Q_abstract_eq_three` (n ≥ 6) | provar que `gf2Rank` (eliminação gaussiana em listas) calcula o posto e que `computeQ = Q_abstract`, e tratar n = 4 e 5 à parte. Custo alto, valor baixo. Recomendo apagar ou restringir a alias |
| 3 | `Q_rect_eq_three` (`computeQRect`) | idem; com n ou m ∈ {4, 5} não há prova geral nem verificação exaustiva | mesma ponte. Recomendo apagar |
| 4 | `theorem_U_general` | **FALSO como está escrito**: H é uma lista qualquer. `#eval`: H = [c00, c00] dá 0, mas o RHS é 1; H = [casa interior ×3] dá 0, mas o RHS é 2 | acrescentar `H.Nodup` e `∀ c ∈ H, isCorner n c`. A versão corrigida é plausível e tem uma rota abstrata análoga a `QAbstract`, com k cantos no lugar de 4: a conectividade do perfurado sai de `bulk_connected_general`, porque G(H) contém o bulk. Esforço médio |
| 5 | `strong_xor_conjecture` | **FALSO como está escrito**: `contiguousOverlap` é placeholder (≡ True), então o enunciado diz "sobreposição ≥ 1 ⇒ XOR válido". Contraexemplo: P = s–a–b–x–c–d–t, C = a–b–c–d; o XOR dá s–a–d–t mais o triângulo b–x–c. Mesmo com a contiguidade definida de verdade, os dados do projeto (P(válido\|contíguo) = 81,8%) já refutam o "⇔" | substituir pelo contraexemplo formalizado e apagar |
| 6 | `face_xor_valid_iff_overlap_pos` | **FALSO**: o mesmo contraexemplo é planar, C = abcd é face e a sobreposição é alternante | idem |
| ax | `face_contiguous_crossing` | como escrito, é **vazio** (prova-se com `trivial`, porque a contiguidade ≡ True). Como pretendido ("uma face corta um caminho num único segmento contíguo"), é **falso**: no exemplo acima a face abcd corta o caminho em ab e em cd | apagar o axioma. Hoje não contamina nenhum resultado principal |

**Resumo.** Nenhum resultado principal (Q = 3, conectividade, dimensão, redução) depende de sorry ou
de axioma próprio. O único ponto a declarar é o `native_decide` (`Lean.ofReduceBool`) nos casos base.
Dos 6 sorry, 1 fecha já, 2 são sombras dispensáveis e 3 são enunciados falsos que devem virar
contraexemplos ou ser corrigidos.

## 6. Reaproveitamento para o resultado novo (cota por colagem)

- **Teoremas que servem:** nenhum. Tratam de Q(n), de espaço de ciclos e de conectividade do bulk;
  não existe ciclo hamiltoniano no projeto.
- **Definições reaproveitáveis:** `KAdjR n m` (adjacência do cavalo em `Fin n × Fin m` via
  |Δi|·|Δj| = 2; serve tanto para o bloco 6×L quanto para o n×n, com `decide` em coordenadas) e o
  padrão `SimpleGraph` com instâncias decidíveis (`BulkR`). `edgewise_const_of_connected` é genérico.
- **Recomendação para a Fase 2:** módulo novo e independente: grafo abstrato, cobertura por ciclos
  como `Equiv.Perm V`, e `Walk.IsHamiltonianCycle` do Mathlib só na ponte final. A instância do cavalo
  usaria uma adjacência no estilo de `KAdjR`.
