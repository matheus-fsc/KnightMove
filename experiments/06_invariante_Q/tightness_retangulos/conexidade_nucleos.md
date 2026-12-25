# Conexidade dos núcleos por indução dupla (sem Lean)

Data: 25/12/2026. Substitui, no texto da prova dos retângulos, a frase "Indução
em k, com base finita" de `prova_retangulos_auditoria.md` (que continua
intacto) e a alternativa de citar `bulkR_connected` do Lean, apontadas como
lacuna de redação no §5 do `README.md`. Com este lema a prova dos retângulos
não depende do Lean em ponto nenhum.

## Enunciado

Para `a, k >= 6`, seja `N(a×k)` o grafo do cavalo induzido no retângulo de `a`
linhas e `k` colunas sem os 4 cantos `(0,0)`, `(a−1,0)`, `(0,k−1)`, `(a−1,k−1)`.

> **Lema (conexidade).** `N(a×k)` é conexo para todos `a, k >= 6`.

## Prova

Fato usado: se um grafo G tem dois subgrafos conexos G₁, G₂ com
`V(G₁) ∪ V(G₂) = V(G)` e `V(G₁) ∩ V(G₂) ≠ ∅`, então G é conexo (todo vértice
está em G₁ ou em G₂, e os dois se encontram num vértice comum).

Indução em `a + k`, sobre os pares com `a, k >= 6`.

**Base: `a, k ∈ {6, 7}`.** Os 4 grafos `N(6×6)`, `N(6×7)`, `N(7×6)`,
`N(7×7)` são conexos, conferido por busca em largura (ver "Verificação"
abaixo).

**Passo em k (`k >= 8`, `a >= 6` qualquer).** Sejam
`N₁` = núcleo do retângulo das colunas `[0, k−2)` e `N₂` = núcleo do
retângulo das colunas `[2, k)`, os dois de dimensões `a×(k−2)` com
`k − 2 >= 6`, logo conexos pela hipótese de indução (`a + k − 2 < a + k`).

1. *São subgrafos de `N(a×k)`.* Os vértices de `N₁` estão nas colunas
   `0..k−3` e não incluem `(0,0)`, `(a−1,0)` (são cantos de `N₁` também);
   os cantos `(0,k−1)`, `(a−1,k−1)` do tabuleiro grande estão fora das
   colunas de `N₁`. Simétrico para `N₂`. Como os três grafos são induzidos
   no grafo do cavalo, as arestas de `N₁` e `N₂` são arestas de `N(a×k)`.
2. *Cobrem os vértices.* Um vértice de `N(a×k)` nas colunas `0, 1` está em
   `N₁` (os únicos vértices retirados de `N₁` nessas colunas são `(0,0)` e
   `(a−1,0)`, que também saem de `N(a×k)`); nas colunas `k−2, k−1`, está em
   `N₂` pelo mesmo motivo. Nas colunas `2..k−3` está em `N₁` salvo se for
   canto de `N₁`, isto é, `(0,k−3)` ou `(a−1,k−3)`; esses dois estão em `N₂`
   porque a coluna `k−3` não é coluna de canto de `N₂` (os cantos de `N₂` estão
   nas colunas `2` e `k−1`, e `k − 3 ≠ 2` pois `k >= 8`).
3. *Interseção não vazia.* `(1, 3)` está em `N₁` (coluna `3 <= k−3`, linha 1
   não é linha de canto) e em `N₂` (coluna `3 ∈ [2, k)`, linha 1).

Pelo fato acima, `N(a×k)` é conexo.

**Passo em a (`a >= 8`, `k ∈ {6, 7}`).** O núcleo é invariante pela
transposição `(r, c) ↦ (c, r)`, que é automorfismo do grafo do cavalo e leva
os 4 cantos de `a×k` nos 4 cantos de `k×a`. Logo `N(a×k) ≅ N(k×a)`, e o
passo em k aplicado a `k×a` (agora com o segundo lado `a >= 8`) usa a
hipótese de indução em `k×(a−2)`, com soma menor. Dito sem transpor: divide-se
por linhas, em `[0, a−2)` e `[2, a)`.

**Cobertura dos casos.** Se `k >= 8`, passo em k. Se `k <= 7` e `a >= 8`,
passo em a. Sobra `a, k <= 7`, isto é, `a, k ∈ {6, 7}`: base. ∎

Observação. O passo em k vale para todo `a >= 6`, então a base de uma indução
só em k seria `a×6` e `a×7` para todo a, que é infinita; é essa a lacuna do
texto original. A indução dupla reduz a base aos 4 pares de `{6,7}²`.

Para `a = 5` (Teorema 2) o núcleo também retira `(2,1)` e `(2,k−2)`; a indução
só em k com base `5×6`, `5×7` fecha, como já diz o §5 do `README.md`, porque a
divisão por colunas só falha em `k = 7`, que é base. Isso não muda aqui.

## Verificação da base

Já coberta por `verifica_passo.py` (saída em `verifica_passo.txt`, linha
"núcleos conexos, bases {6,7}x{6,7}: True"; também a varredura `a, k <= 30`).
Conferida de novo em 25/12/2026 com uma busca em largura de 10 linhas, escrita
à parte: `N(6×6)`, `N(6×7)`, `N(7×6)`, `N(7×7)` conexos; e, como conferência
do passo, para `a = 6..19`, `k = 8..29`, `V(N₁) ∪ V(N₂) = V(N(a×k))`, os dois
contidos em `V(N(a×k))` e com interseção não vazia.

## Status

Prova escrita, curta, sem revisão externa e sem Lean. Não usa
`bulkR_connected`.
