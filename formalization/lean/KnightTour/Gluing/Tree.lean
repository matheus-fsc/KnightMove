/-
  Gluing/Tree.lean — Lemma 2 (fusions along a spanning tree give one cycle),
  Lemma 3 (the gluing map is injective) and the abstract counting theorem.

  Encoding of the spanning tree. Blocks are `Fin (m+1)`; fusion `t : Fin m`
  attaches block `t+1` to a parent block `par t` with `par t ≤ t` (any tree
  numbered in BFS/DFS order has this form). Fusion `t` removes the door
  `up t = a₁a₂` (in the parent) and `down t = b₁b₂` (in block `t+1`) and adds
  `a₁b₁`, `a₂b₂`. Doors must be pairwise distinct edges; vertex-disjointness
  of the quadruples is NOT needed.
-/
import KnightTour.Gluing.Fuse
import Mathlib.SetTheory.Cardinal.Finite

set_option linter.unusedSectionVars false

namespace KnightTour.Gluing

open SimpleGraph Finset

variable {V : Type*} [DecidableEq V]

/-- Data of a gluing of `m+1` blocks along a spanning tree. -/
structure GluingData (G : SimpleGraph V) (m : ℕ) where
  blk : V → Fin (m + 1)
  par : Fin m → Fin (m + 1)
  par_le : ∀ t, (par t).val ≤ t.val
  a₁ : Fin m → V
  a₂ : Fin m → V
  b₁ : Fin m → V
  b₂ : Fin m → V
  blk_a₁ : ∀ t, blk (a₁ t) = par t
  blk_a₂ : ∀ t, blk (a₂ t) = par t
  blk_b₁ : ∀ t, blk (b₁ t) = t.succ
  blk_b₂ : ∀ t, blk (b₂ t) = t.succ
  adj₁ : ∀ t, G.Adj (a₁ t) (b₁ t)
  adj₂ : ∀ t, G.Adj (a₂ t) (b₂ t)
  up_inj : ∀ s t, s(a₁ s, a₂ s) = s(a₁ t, a₂ t) → s = t
  up_ne_down : ∀ s t, s(a₁ s, a₂ s) ≠ s(b₁ t, b₂ t)

namespace GluingData

variable {G : SimpleGraph V} {m : ℕ} (gd : GluingData G m)

def up (t : Fin m) : Sym2 V := s(gd.a₁ t, gd.a₂ t)
def down (t : Fin m) : Sym2 V := s(gd.b₁ t, gd.b₂ t)

/-- Vertex set of block `i`. -/
def Blk (i : Fin (m + 1)) : Set V := {x | gd.blk x = i}

/-- Vertices of blocks `0, …, t`. -/
def Pre (t : ℕ) : Set V := {x | (gd.blk x).val ≤ t}

/-- Doors of block `i` used by the gluing. -/
def doors (i : Fin (m + 1)) : Set (Sym2 V) :=
  {e | (∃ t, gd.par t = i ∧ e = gd.up t) ∨ (∃ t, t.succ = i ∧ e = gd.down t)}

/-- Admissible cycles of block `i`: Hamiltonian on the block, containing its doors. -/
def Cyc (i : Fin (m + 1)) : Type _ :=
  {F : Finset (Sym2 V) // IsHamOn G (gd.Blk i) F ∧ ∀ e ∈ gd.doors i, e ∈ F}

/-- The glued edge set after the first `t` fusions. -/
def glue (C : Fin (m + 1) → Finset (Sym2 V)) : ℕ → Finset (Sym2 V)
  | 0 => C 0
  | t + 1 =>
    if h : t < m then
      switch (glue C t ∪ C (Fin.succ ⟨t, h⟩))
        (gd.a₁ ⟨t, h⟩) (gd.a₂ ⟨t, h⟩) (gd.b₁ ⟨t, h⟩) (gd.b₂ ⟨t, h⟩)
    else glue C t

theorem glue_succ (C : Fin (m + 1) → Finset (Sym2 V)) (t : Fin m) :
    gd.glue C (t.val + 1) =
      switch (gd.glue C t.val ∪ C t.succ) (gd.a₁ t) (gd.a₂ t) (gd.b₁ t) (gd.b₂ t) := by
  simp [glue, t.isLt]

theorem pre_zero : gd.Pre 0 = gd.Blk 0 := by
  ext x; simp [Pre, Blk, Fin.ext_iff]

theorem pre_succ (t : Fin m) : gd.Pre (t.val + 1) = gd.Pre t.val ∪ gd.Blk t.succ := by
  ext x; simp only [Pre, Blk, Set.mem_union, Set.mem_setOf_eq, Fin.ext_iff, Fin.val_succ]
  omega

theorem pre_disjoint (t : Fin m) : Disjoint (gd.Pre t.val) (gd.Blk t.succ) := by
  rw [Set.disjoint_left]; intro x hx hx'
  simp only [Pre, Blk, Set.mem_setOf_eq] at hx hx'
  rw [hx', Fin.val_succ] at hx; omega

theorem pre_all : gd.Pre m = Set.univ := by
  ext x; simp [Pre, Nat.lt_succ_iff.mp (gd.blk x).isLt]

variable [Fintype V]

/-- Hypothesis on the block cycles. -/
def Admissible (C : Fin (m + 1) → Finset (Sym2 V)) : Prop :=
  ∀ i, IsHamOn G (gd.Blk i) (C i) ∧ ∀ e ∈ gd.doors i, e ∈ C i

/-- **Lemma 2 (invariant).** After `t` fusions the glued set is a Hamiltonian
    cycle on blocks `0..t`, and every door still needed later is present. -/
theorem glue_inv {C : Fin (m + 1) → Finset (Sym2 V)} (hC : gd.Admissible C) :
    ∀ t, t ≤ m → IsHamOn G (gd.Pre t) (gd.glue C t) ∧
      ∀ s : Fin m, t ≤ s.val → (gd.par s).val ≤ t → gd.up s ∈ gd.glue C t := by
  intro t
  induction t with
  | zero =>
    intro _
    refine ⟨by rw [pre_zero]; exact (hC 0).1, ?_⟩
    intro s _ hs
    have : gd.par s = 0 := Fin.ext (by simp only [Fin.val_zero]; omega)
    exact (hC 0).2 _ (Or.inl ⟨s, this, rfl⟩)
  | succ t ih =>
    intro ht
    have htm : t < m := by omega
    set τ : Fin m := ⟨t, htm⟩
    obtain ⟨hham, hdoor⟩ := ih (by omega)
    have he1 : gd.up τ ∈ gd.glue C t := hdoor τ le_rfl (gd.par_le τ)
    have he2 : gd.down τ ∈ C τ.succ := (hC τ.succ).2 _ (Or.inr ⟨τ, rfl, rfl⟩)
    have hg : gd.glue C (t + 1) = switch (gd.glue C t ∪ C τ.succ)
        (gd.a₁ τ) (gd.a₂ τ) (gd.b₁ τ) (gd.b₂ τ) := gd.glue_succ C τ
    refine ⟨?_, ?_⟩
    · rw [hg, show t + 1 = τ.val + 1 from rfl, pre_succ]
      exact fuse_isHamOn hham (hC τ.succ).1 (gd.pre_disjoint τ) he1 he2
        (gd.adj₁ τ) (gd.adj₂ τ)
    · intro s hs hps
      rw [hg, mem_switch]
      right; right
      refine ⟨gd.up_ne_down s τ, ?_, ?_⟩
      · intro h
        have := gd.up_inj s τ h
        rw [this] at hs; simp [τ] at hs
      · by_cases hp : (gd.par s).val ≤ t
        · exact Finset.mem_union_left _ (hdoor s (by omega) hp)
        · have : gd.par s = τ.succ := Fin.ext (by simp [τ]; omega)
          exact Finset.mem_union_right _ ((hC τ.succ).2 _ (Or.inl ⟨s, this, rfl⟩))

/-- **Lemma 2.** Fusing along the tree yields a single Hamiltonian cycle of `G`. -/
theorem glue_isHamOn {C : Fin (m + 1) → Finset (Sym2 V)} (hC : gd.Admissible C) :
    IsHamOn G Set.univ (gd.glue C m) := by
  rw [← gd.pre_all]; exact (gd.glue_inv hC m le_rfl).1

private theorem glue_inside {C : Fin (m + 1) → Finset (Sym2 V)} (hC : gd.Admissible C)
    (t : Fin m) :
    gd.glue C (t.val + 1) = switch (gd.glue C t.val ∪ C t.succ)
        (gd.a₁ t) (gd.a₂ t) (gd.b₁ t) (gd.b₂ t) ∧
      Disjoint (gd.Pre t.val) (gd.Blk t.succ) ∧
      (∀ e ∈ gd.glue C t.val, Inside (gd.Pre t.val) e) ∧
      (∀ e ∈ C t.succ, Inside (gd.Blk t.succ) e) ∧
      gd.up t ∈ gd.glue C t.val ∧ gd.down t ∈ C t.succ :=
  ⟨gd.glue_succ C t, gd.pre_disjoint t,
    (gd.glue_inv hC t.val (by omega)).1.2.1, (hC t.succ).1.2.1,
    (gd.glue_inv hC t.val (by omega)).2 t le_rfl (gd.par_le t),
    (hC t.succ).2 _ (Or.inr ⟨t, rfl, rfl⟩)⟩

/-- **Lemma 3.** The gluing map is injective on admissible families: undoing the
    fusions (in reverse order) recovers every block cycle. -/
theorem glue_injective {C C' : Fin (m + 1) → Finset (Sym2 V)}
    (hC : gd.Admissible C) (hC' : gd.Admissible C')
    (h : gd.glue C m = gd.glue C' m) : C = C' := by
  -- downward induction: all intermediate glued sets agree
  have hall : ∀ j, j ≤ m → gd.glue C (m - j) = gd.glue C' (m - j) := by
    intro j
    induction j with
    | zero => intro _; simpa using h
    | succ j ih =>
      intro hj
      set τ : Fin m := ⟨m - (j + 1), by omega⟩
      have hτ : τ.val + 1 = m - j := by simp [τ]; omega
      obtain ⟨g1, d1, i1, -, u1, w1⟩ := glue_inside gd hC τ
      obtain ⟨g2, -, i2, -, u2, w2⟩ := glue_inside gd hC' τ
      have := ih (by omega)
      rw [← hτ, g1, g2] at this
      have r := congrArg (fun F => recoverLeft (gd.Pre τ.val) F (gd.a₁ τ) (gd.a₂ τ)) this
      simp only at r
      rw [recoverLeft_switch d1 i1 (glue_inside gd hC τ).2.2.2.1 u1 w1,
        recoverLeft_switch d1 i2 (glue_inside gd hC' τ).2.2.2.1 u2 w2] at r
      exact r
  funext i
  by_cases hi : i = 0
  · subst hi
    have := hall m le_rfl
    simpa [glue] using this
  · obtain ⟨τ, rfl⟩ := Fin.exists_succ_eq.mpr hi
    obtain ⟨g1, d1, i1, j1, u1, w1⟩ := glue_inside gd hC τ
    obtain ⟨g2, -, i2, j2, u2, w2⟩ := glue_inside gd hC' τ
    have := hall (m - (τ.val + 1)) (by omega)
    rw [show m - (m - (τ.val + 1)) = τ.val + 1 by omega, g1, g2] at this
    have r := congrArg (fun F => recoverRight (gd.Blk τ.succ) F (gd.b₁ τ) (gd.b₂ τ)) this
    simp only at r
    rwa [recoverRight_switch d1 i1 j1 u1 w1, recoverRight_switch d1 i2 j2 u2 w2] at r

/-- The gluing as a map from families of admissible block cycles to
    Hamiltonian cycles of `G`. -/
def glueMap (C : ∀ i, gd.Cyc i) : {F : Finset (Sym2 V) // IsHamOn G Set.univ F} :=
  ⟨gd.glue (fun i => (C i).1) m, gd.glue_isHamOn (fun i => (C i).2)⟩

theorem glueMap_injective : Function.Injective gd.glueMap := by
  intro C C' h
  have := gd.glue_injective (fun i => (C i).2) (fun i => (C' i).2)
    (congrArg Subtype.val h)
  funext i
  exact Subtype.ext (congrFun this i)

/-- **Theorem (abstract form).** If every block admits at least `D` admissible
    cycles, then `G` has at least `D^(m+1)` Hamiltonian cycles. -/
theorem card_ham_ge (D : ℕ) (hD : ∀ i, D ≤ Nat.card (gd.Cyc i)) :
    D ^ (m + 1) ≤ Nat.card {F : Finset (Sym2 V) // IsHamOn G Set.univ F} := by
  calc D ^ (m + 1) = ∏ _i : Fin (m + 1), D := by simp
    _ ≤ ∏ i : Fin (m + 1), Nat.card (gd.Cyc i) :=
        Finset.prod_le_prod' (fun i _ => hD i)
    _ = Nat.card (∀ i, gd.Cyc i) := Nat.card_pi.symm
    _ ≤ _ := Nat.card_le_card_of_injective _ gd.glueMap_injective

end GluingData

end KnightTour.Gluing
