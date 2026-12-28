/-
  TeoremaB/Produto.lean — colagem heterogênea: forma produto do teorema abstrato.
-/
import KnightTour.Gluing

namespace KnightTour.Gluing.GluingData

variable {V : Type*} [DecidableEq V] [Fintype V] {G : SimpleGraph V} {m : ℕ}

/-- Blocos com contagens diferentes: `∏ᵢ #(ciclos admissíveis do bloco i) ≤ #(ciclos de G)`. -/
theorem card_ham_ge_prod (gd : GluingData G m) :
    ∏ i, Nat.card (gd.Cyc i) ≤ Nat.card {F : Finset (Sym2 V) // IsHamOn G Set.univ F} := by
  rw [← Nat.card_pi]; exact Nat.card_le_card_of_injective _ gd.glueMap_injective

/-- `card_ham_ge` (citado na nota) é o caso particular de contagem constante. -/
theorem card_ham_ge_of_prod (gd : GluingData G m) (D : ℕ) (hD : ∀ i, D ≤ Nat.card (gd.Cyc i)) :
    D ^ (m + 1) ≤ Nat.card {F : Finset (Sym2 V) // IsHamOn G Set.univ F} :=
  le_trans (by simpa using Finset.prod_le_prod' (fun i (_ : i ∈ Finset.univ) => hD i))
    gd.card_ham_ge_prod

end KnightTour.Gluing.GluingData
