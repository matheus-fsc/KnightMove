# Relatório: Teorema B formalizado (opção A, moldura do texto)

28/12/2026, branch `lean/teoremaB`. Lean/Mathlib v4.16.0 (a6276f4).

## Resultado

`KnightTour.TeoremaB.teoremaB` compila sem hipóteses. Axiomas: `propext`, `Classical.choice`, `Quot.sound`
(`teoremaB_axiomas.txt`). Em `KnightTour/TeoremaB/` não há `sorry`, `admit`, `axiom` nem `native_decide`.
**Lemas `*_native`: nenhum.** As 18 testemunhas são checadas com `decide +kernel`.

Build completo do projeto, do zero (Mathlib já compilado): 337 s, saída 0 (`teoremaB_build.log`). `Gluing/*` não foi alterado.
Outras partes do projeto (Q = 3) usam `native_decide`; o Teorema B não depende delas.

## Correspondência com a nota v2

| Nota | Lean |
|---|---|
| Corner edges; cut rule; uniqueness; gluing a partition | `corner_mem`; `exists_quad`; `quad_unique`; `tiling_bound` (Colagem) |
| Forma produto do teorema abstrato | `GluingData.card_ham_ge_prod` (Produto); `card_ham_ge_of_prod` recupera a forma antiga |
| Construção | `Frame`, `Frame.IsPiece` (Defs); existência em `exists_frame` (Parametros) |
| As peças particionam o tabuleiro | `Frame.isTiling` (Particao) |
| Lema 6 (moldura) | `Frame.connected` (Conexidade) |
| Schwenk, só para lados ≥ 6 e largura par | `filler_exists` (Enchimento) |
| Frame bound | `frame_bound` (Teorema) |
| Teorema B | `teoremaB` (Teorema), com a análise em `limit_of_bounds` (Limite) |

## Lacunas da prova original e como foram fechadas

1. **Limite errado no item 1 do Lema 6 (nota v2).** No subcaso jL ≡ 4 (mod 6), a peça de T₂ começa no corte, e "at most W−6"
   não exclui a última peça. O certo é ≤ W−12, que vale porque x_{j+1} ≤ x_J ≤ W−10. A conclusão da nota é verdadeira.
   **É a única frase da prova que precisa de correção.**
2. **Schwenk** era citado. Provado o necessário (a ≥ 6, b ≥ 6 par) por indução com 18 testemunhas.
3. **Partição** era afirmada e checada por programa. Provada.
4. **Cortes de F₂ para h ímpar** eram dados como "intermediate points with gaps 6 or 8". Há agora uma fórmula explícita (`Per`).
5. **n₀(h, L)** não tinha valor. Basta n ≥ 46 + 2h + 2L, com as mesmas cotas KJ·hL ≥ (n−28−2h)(n−46−2L).
6. **N = 0 para h e L ímpares**, **numeração da árvore** e **cota superior de N**: provadas (`nham_odd`, `exists_tree_enum`, `nham_le`).

## Diferenças de rota

- A cota de `nham_le` é 2^{25hL}, mais folgada que 28^{hL}. Só serve para o supremo ser finito.
- A unicidade das portas usa uma casa-testemunha em vez da simetria entre oito tipos.
- A ligação do item 6 é provada para todas as faixas, um pouco mais que o necessário.

## O que isto não cobre

- O enunciado e as definições precisam de leitura humana: `ENUNCIADO_TEOREMA_B.md`.
- Os Teoremas A e C e os valores numéricos das cotas de c não estão neste teorema.
- O texto da nota não foi alterado.
