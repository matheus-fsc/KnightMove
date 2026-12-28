# Teorema B: o enunciado em Lean, linha por linha

Para conferir se o que o Lean provou é o Teorema B da nota. O Lean garante a prova; **só o enunciado e as
definições abaixo dependem de leitura humana**. Tudo o que o enunciado usa está nesta página (o resto é Mathlib).

## O que a nota diz

> O limite c = lim_{n→∞, n par} N(n)^{1/n²} existe, e
> c = sup_{h,L≥6} N(h×L)^{1/(hL)} = sup_{m≥6 par} N(m)^{1/m²}.

N(h×L) é o número de passeios fechados do cavalo (ciclos hamiltonianos não orientados) no tabuleiro h×L, e N(n) = N(n×n).

## O teorema (`KnightTour/TeoremaB/Teorema.lean`)

| Lean | Português |
|---|---|
| `theorem teoremaB :` | Sem hipóteses: não há nada antes dos dois-pontos. |
| `BddAbove (Set.range fun p : Rect6 => rate p.1.1 p.1.2) ∧` | (1) O conjunto dos números N(h×L)^{1/(hL)}, com h, L ≥ 6, é limitado superiormente; **e** |
| `Tendsto (fun k : ℕ => rate (2 * k) (2 * k)) atTop (𝓝 (⨆ p : Rect6, rate p.1.1 p.1.2)) ∧` | (2) quando k → ∞, N(2k)^{1/(2k)²} converge para o supremo desses números; **e** |
| `(⨆ p : Rect6, rate p.1.1 p.1.2) = ⨆ m : Even6, rate m.1 m.1` | (3) esse supremo é igual ao supremo de N(m)^{1/m²} sobre m par, m ≥ 6. |

## As definições usadas

| Lean | Português |
|---|---|
| `Rect6 := {p : ℕ × ℕ // 6 ≤ p.1 ∧ 6 ≤ p.2}` | Pares (h, L) com h ≥ 6 e L ≥ 6. |
| `Even6 := {m : ℕ // 6 ≤ m ∧ Even m}` | Naturais m ≥ 6 pares. |
| `rate h w := (Nham h w : ℝ) ^ (1 / ((h : ℝ) * (w : ℝ)))` | N(h×w)^{1/(hw)}, potência de números reais. |
| `Nham h w := Nat.card {F : Finset (Sym2 (Fin h × Fin w)) // IsHamOn (board h w) Set.univ F}` | Quantos conjuntos F de arestas (pares **não ordenados** de casas) são ciclo hamiltoniano do tabuleiro h×w inteiro. |
| `board h w`: `Adj u v := KMove u.1 u.2 v.1 v.2` | Grafo cujas casas são (linha, coluna), linha < h, coluna < w, ligadas por movimento do cavalo. |
| `KMove r c r' c' := (nd r r' = 1 ∧ nd c c' = 2) ∨ (nd r r' = 2 ∧ nd c c' = 1)` | Diferença 1 em uma coordenada e 2 na outra. |
| `nd a b := (a - b) + (b - a)` | \|a − b\| (a subtração de naturais é truncada em 0, então só uma parcela conta). |

`IsHamOn G S F` (`KnightTour/Gluing/Fuse.lean`), com S = todas as casas, exige:

| Lean | Português |
|---|---|
| `∀ e ∈ F, e ∈ G.edgeSet` | toda aresta de F é movimento do cavalo; |
| `∀ e ∈ F, ∀ x ∈ e, x ∈ S` | as pontas estão em S (vazio de conteúdo aqui, S é tudo); |
| `∀ x ∈ S, deg F x = 2` | cada casa está em exatamente 2 arestas de F; |
| `∀ x ∈ S, ∀ y ∈ S, Rch F x y` | quaisquer duas casas estão ligadas por um caminho de arestas de F. |

Um grafo finito, conexo e com todos os graus 2 é um único ciclo. Portanto F é um passeio fechado, contado uma vez
(sem ponto inicial e sem sentido). É a mesma definição que a nota já usa nos teoremas de colagem.

## Diferenças em relação à nota

1. **A cláusula (1) é a mais.** Em Lean, o supremo de um conjunto ilimitado de reais vale 0 por convenção. A cláusula (1) garante
   que os supremos em (2) e (3) são os de verdade. O conjunto em (3) está contido no de (1), então também é limitado.
2. **n par** aparece como n = 2k. O termo k = 0 não influi no limite.
3. **Hipóteses a mais: nenhuma.** Os lados ≥ 6 estão também na nota.
4. h e L ímpares entram no supremo, como na nota; nesse caso N = 0 e o termo vale 0.
5. O teorema não dá valor numérico para c. As cotas 2,098698 e 3,133317 **não** estão neste teorema.

## Checklist

- [ ] `KMove` é o movimento do cavalo.
- [ ] `IsHamOn` com S = tudo é "passeio fechado", e `Nham` conta cada um uma vez.
- [ ] `rate` é N^{1/(hw)}.
- [ ] As cláusulas (2) e (3) dizem o mesmo que o Teorema B.
- [ ] `audit_logs/teoremaB_axiomas.txt` mostra só `propext`, `Classical.choice` e `Quot.sound`.
