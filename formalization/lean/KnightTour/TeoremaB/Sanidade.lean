/-
  TeoremaB/Sanidade.lean — conferência das definições usadas no enunciado do Teorema B.

  1. `board_adj_iff`: a adjacência é exatamente {|Δlinha|, |Δcoluna|} = {1, 2}.
  2. `isHamOn_iff`: o que `Nham` conta são os conjuntos de arestas do tabuleiro, com grau 2
     em toda casa e grafo conexo (`SimpleGraph.Connected` do Mathlib).
  3. `nham_6_6_pos`: um passeio 6×6 explícito, checado por `decide` no kernel. Logo o
     Teorema B não é vazio: `0 < rate 6 6` e o limite é ≥ 1.
  Nada aqui é usado na prova de `teoremaB`.
-/
import KnightTour.TeoremaB.Teorema

namespace KnightTour.TeoremaB

open KnightTour.Gluing Filter Topology

/-- A adjacência do tabuleiro é o lance do cavalo, e só ele. -/
theorem board_adj_iff (h w : ℕ) (u v : Fin h × Fin w) :
    (board h w).Adj u v ↔
      ({((u.1 : ℤ) - (v.1 : ℤ)).natAbs, ((u.2 : ℤ) - (v.2 : ℤ)).natAbs} : Set ℕ) = {1, 2} := by
  have h1 : (board h w).Adj u v ↔ KMove u.1 u.2 v.1 v.2 := Iff.rfl
  rw [h1, Set.pair_eq_pair_iff]
  unfold KMove nd
  omega

/-- `IsHamOn` no tabuleiro inteiro: arestas do tabuleiro, grau 2 em toda casa, conexo. -/
theorem isHamOn_iff {h w : ℕ} (hh : 0 < h) (hw : 0 < w) (F : Finset (Sym2 (Fin h × Fin w))) :
    IsHamOn (board h w) Set.univ F ↔
      (∀ e ∈ F, e ∈ (board h w).edgeSet) ∧
      (∀ x, (F.filter (x ∈ ·)).card = 2) ∧
      (SimpleGraph.fromEdgeSet (F : Set (Sym2 (Fin h × Fin w)))).Connected := by
  constructor
  · rintro ⟨h1, -, h3, h4⟩
    haveI : Nonempty (Fin h × Fin w) := ⟨(⟨0, hh⟩, ⟨0, hw⟩)⟩
    exact ⟨h1, fun x => h3 x trivial, ⟨fun x y => h4 x trivial y trivial⟩⟩
  · rintro ⟨h1, h2, h3⟩
    exact ⟨h1, fun _ _ _ _ => trivial, fun x _ => h2 x, fun x _ y _ => h3.preconnected x y⟩

/-- Um passeio fechado 6×6, casa a casa, em (linha, coluna). -/
def passeio66 : List (Fin 6 × Fin 6) :=
  [(0,1), (2,0), (4,1), (5,3), (4,5), (2,4), (0,5), (1,3), (2,5), (0,4), (1,2), (0,0), (2,1),
   (4,0), (5,2), (3,3), (5,4), (3,5), (1,4), (0,2), (1,0), (3,1), (5,0), (4,2), (3,0), (5,1),
   (3,2), (4,4), (2,3), (1,1), (0,3), (1,5), (3,4), (5,5), (4,3), (2,2)]

/-- **O enunciado não é vazio**: existe passeio fechado 6×6. -/
theorem nham_6_6_pos : 1 ≤ Nham 6 6 := by
  have H := isHamOn_of_seq (G := board 6 6) (N := 36) (by norm_num)
    (fun i => passeio66.getD i (0, 0)) (by decide +kernel) (by decide +kernel)
    (by unfold board; decide +kernel)
  haveI : Nonempty {F : Finset (Sym2 (Fin 6 × Fin 6)) // IsHamOn (board 6 6) Set.univ F} :=
    ⟨⟨_, H⟩⟩
  exact Nat.card_pos

theorem one_le_rate_6_6 : 1 ≤ rate 6 6 :=
  Real.one_le_rpow (by exact_mod_cast nham_6_6_pos) (by positivity)

theorem rate_6_6_pos : 0 < rate 6 6 := lt_of_lt_of_le one_pos one_le_rate_6_6

/-- O limite do Teorema B é pelo menos 1 (em particular, não é 0). -/
theorem one_le_limite : 1 ≤ ⨆ p : Rect6, rate p.1.1 p.1.2 :=
  one_le_rate_6_6.trans (le_ciSup teoremaB.1 (⟨(6, 6), le_refl 6, le_refl 6⟩ : Rect6))

/-- `Nham` também não é sempre positivo: no 7×7 não há passeio fechado. -/
theorem nham_7_7 : Nham 7 7 = 0 := nham_odd 7 7 (by decide) (by decide)

end KnightTour.TeoremaB
