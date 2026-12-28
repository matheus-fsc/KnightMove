import KnightTour.Gluing
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Topology.Order.Basic
open Filter Topology
namespace KnightTour.Gluing

noncomputable def rate (h w : ℕ) : ℝ := (Nham h w : ℝ) ^ (1 / ((h : ℝ) * (w : ℝ)))
abbrev Rect6 := {p : ℕ × ℕ // 6 ≤ p.1 ∧ 6 ≤ p.2}
abbrev Even6 := {m : ℕ // 6 ≤ m ∧ Even m}

def TeoremaB : Prop :=
  BddAbove (Set.range fun p : Rect6 => rate p.1.1 p.1.2) ∧
  Tendsto (fun k : ℕ => rate (2 * k) (2 * k)) atTop (𝓝 (⨆ p : Rect6, rate p.1.1 p.1.2)) ∧
  (⨆ p : Rect6, rate p.1.1 p.1.2) = ⨆ m : Even6, rate m.1 m.1

/- colagem heterogenea: deve ser imediata -/
theorem card_ham_ge_prod {V : Type*} [DecidableEq V] [Fintype V] {G : SimpleGraph V} {m : ℕ}
    (gd : GluingData G m) :
    ∏ i, Nat.card (gd.Cyc i) ≤ Nat.card {F : Finset (Sym2 V) // IsHamOn G Set.univ F} := by
  rw [← Nat.card_pi]; exact Nat.card_le_card_of_injective _ gd.glueMap_injective
example {V : Type*} [DecidableEq V] [Fintype V] {G : SimpleGraph V} {m : ℕ}
    (gd : GluingData G m) (D : ℕ) (hD : ∀ i, D ≤ Nat.card (gd.Cyc i)) :
    D ^ (m + 1) ≤ Nat.card {F : Finset (Sym2 V) // IsHamOn G Set.univ F} :=
  le_trans (by simpa using Finset.prod_le_prod' (fun i (_ : i ∈ Finset.univ) => hD i))
    (card_ham_ge_prod gd)
#print axioms card_ham_ge_prod
