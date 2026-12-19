/-
  Gluing/Map.lean — transporting Hamiltonian cycles along graph embeddings.

  Used twice in the knight instance: (1) a 6×L block sits inside the big board
  by translation; (2) the "block layout" vertex type is identified with the
  board `Fin (6q) × Fin (pL)`.
-/
import KnightTour.Gluing.Fuse
import Mathlib.SetTheory.Cardinal.Finite

set_option linter.unusedSectionVars false

namespace KnightTour.Gluing

open SimpleGraph Finset

variable {W V : Type*} [DecidableEq W] [DecidableEq V]

/-- `Sym2.map` of an embedding, as an embedding. -/
def sym2Emb (φ : W ↪ V) : Sym2 W ↪ Sym2 V :=
  ⟨Sym2.map φ, Sym2.map.injective φ.injective⟩

theorem mem_sym2Emb_iff (φ : W ↪ V) (e : Sym2 W) (x : W) :
    φ x ∈ sym2Emb φ e ↔ x ∈ e := by
  simp only [sym2Emb, Function.Embedding.coeFn_mk, Sym2.mem_map]
  constructor
  · rintro ⟨y, hy, hxy⟩; rwa [φ.injective hxy] at hy
  · intro h; exact ⟨x, h, rfl⟩

theorem deg_map (φ : W ↪ V) (F : Finset (Sym2 W)) (x : W) :
    deg (F.map (sym2Emb φ)) (φ x) = deg F x := by
  unfold deg
  rw [Finset.filter_map, Finset.card_map]
  congr 1
  apply Finset.filter_congr
  intro e _
  exact mem_sym2Emb_iff φ e x

theorem Rch.map (φ : W ↪ V) {F : Finset (Sym2 W)} {x y : W} (h : Rch F x y) :
    Rch (F.map (sym2Emb φ)) (φ x) (φ y) := by
  obtain ⟨p⟩ := h
  induction p with
  | nil => exact Rch.refl _ _
  | cons hadj _ ih =>
      rw [fromEdgeSet_adj] at hadj
      have hm : s(φ _, φ _) ∈ F.map (sym2Emb φ) :=
        Finset.mem_map.mpr ⟨_, by simpa using hadj.1, rfl⟩
      exact (Rch.of_mem hm).trans ih

/-- A Hamiltonian cycle on `S` is carried to one on `φ '' S`. -/
theorem IsHamOn.map {G' : SimpleGraph W} {G : SimpleGraph V} (φ : W ↪ V)
    (hadj : ∀ u v, G'.Adj u v → G.Adj (φ u) (φ v)) {S : Set W} {F : Finset (Sym2 W)}
    (h : IsHamOn G' S F) : IsHamOn G (φ '' S) (F.map (sym2Emb φ)) := by
  obtain ⟨hg, hin, hd, hr⟩ := h
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro e he
    obtain ⟨e₀, he₀, rfl⟩ := Finset.mem_map.mp he
    induction e₀ using Sym2.ind with
    | h u w => exact hadj u w (hg _ he₀)
  · intro e he x hx
    obtain ⟨e₀, he₀, rfl⟩ := Finset.mem_map.mp he
    obtain ⟨y, hy, rfl⟩ := Sym2.mem_map.mp hx
    exact ⟨y, hin _ he₀ y hy, rfl⟩
  · rintro _ ⟨x, hx, rfl⟩
    rw [deg_map]; exact hd x hx
  · rintro _ ⟨x, hx, rfl⟩ _ ⟨y, hy, rfl⟩
    exact Rch.map φ (hr x hx y hy)

/-- Counting consequence: an embedding gives an injection between sets of
    Hamiltonian cycles (with side conditions `P ↦ Q`). -/
theorem card_le_of_embedding [Fintype V] {G' : SimpleGraph W} {G : SimpleGraph V}
    (φ : W ↪ V) (hadj : ∀ u v, G'.Adj u v → G.Adj (φ u) (φ v))
    (S : Set W) (T : Set V) (hST : φ '' S = T)
    (P : Finset (Sym2 W) → Prop) (Q : Finset (Sym2 V) → Prop)
    (hPQ : ∀ F, P F → Q (F.map (sym2Emb φ))) :
    Nat.card {F : Finset (Sym2 W) // IsHamOn G' S F ∧ P F} ≤
      Nat.card {F : Finset (Sym2 V) // IsHamOn G T F ∧ Q F} := by
  refine Nat.card_le_card_of_injective
    (fun F => ⟨F.1.map (sym2Emb φ), hST ▸ F.2.1.map φ hadj, hPQ _ F.2.2⟩) ?_
  intro F F' h
  exact Subtype.ext (Finset.map_injective _ (congrArg Subtype.val h))

end KnightTour.Gluing
