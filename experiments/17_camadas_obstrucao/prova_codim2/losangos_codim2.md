# Losangos geram codimensão exatamente 2 (todo tabuleiro a×b, a,b ≥ 5)

Notação: Z(a,b) = espaço de ciclos sobre F₂ do grafo do cavalo a×b. S(a,b) = span dos 4-ciclos.
S'(a,b) = span dos 4-ciclos e 6-ciclos. φ = (#H⁺, #V⁺) mod 2, com H = (±1,±2) e V = (±2,±1) em
(linha, coluna), e + quando os dois sinais são iguais.

**Teorema.** Para a,b ≥ 5: (i) S(a,b) = ker φ, e φ é sobrejetor em F₂², logo codim S = 2.
(ii) S'(a,b) = Z(a,b).

**φ anula S.** Todo 4-ciclo do grafo do cavalo é um paralelogramo (a,b,−a,−b); cada tipo aparece
um número par de vezes.

**φ é sobrejetor já no 5×5.** O hexágono (0,1),(2,2),(1,4),(0,2),(2,1),(1,3) tem #H⁺ = 2 e #V⁺ = 1,
logo φ = (0,1). A transposição troca H⁺ e V⁺ e dá (1,0). Os dois cabem em qualquer 5×5.

**Base (verificação finita).** codim S = 2 e codim S' = 0 em 5×5, 5×6 e 6×6 (e 6×5, por transposição).

**Passo b−1 ⇒ b, com a ≥ 5 e b ≥ 7.** Sejam R₁ = colunas [0,b−1) e R₂ = colunas [1,b).
- Uma aresta ocupa no máximo 3 colunas consecutivas; não toca as colunas 0 e b−1 ao mesmo tempo. Logo R₁ ∪ R₂
  contém todas as arestas.
- R₁ ∩ R₂ é o tabuleiro a×(b−2), com os dois lados ≥ 5: é conexo e contém um 5×5.
- Mayer–Vietoris (interseção conexa): Z(a,b) = Z(R₁) + Z(R₂).

(ii) é imediato: S' ⊇ S'(R₁) + S'(R₂) = Z(R₁) + Z(R₂) = Z(a,b).

(i) Seja z ∈ Z(a,b) com φ(z) = 0, e z = z₁ + z₂ com zᵢ ∈ Z(Rᵢ). Então φ(z₁) = φ(z₂). Escolha um ciclo c
de um 5×5 dentro de R₁ ∩ R₂ com φ(c) = φ(z₁). Temos z = (z₁+c) + (z₂+c), com zᵢ+c ∈ Z(Rᵢ) e
φ(zᵢ+c) = 0. Por hipótese zᵢ+c ∈ S(Rᵢ) ⊆ S(a,b). Logo z ∈ S(a,b). ∎

**Ordem da indução.** Para a ∈ {5,6}, indução em b a partir de b ∈ {5,6}: vale para todo b ≥ 5. Depois,
para cada b ≥ 5 fixo, a mesma indução nas linhas a partir de a ∈ {5,6}. ∎

**Atenção ao alcance.** É um enunciado linear. (ii) diz que losangos e hexágonos *geram* os ciclos, não que
flips válidos *conectam* os passeios: no 5×6 vale (ii) e os 8 passeios formam 2 componentes.

Status: prova escrita, sem revisão independente nem Lean. Base recalculada com `conf.py`.
