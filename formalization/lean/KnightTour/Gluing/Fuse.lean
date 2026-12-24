/-
  Gluing/Fuse.lean — Lemma 1 in cycle form, and local injectivity (Lemma 3 core).

  `IsHamOn G S F`: `F` is a Hamiltonian cycle of `G` on the vertex set `S`,
  as an edge set: edges of `G`, all inside `S`, degree 2 at every vertex of
  `S`, and `S` connected in `fromEdgeSet F`.
-/
import KnightTour.Gluing.Switch

set_option linter.unusedSectionVars false

namespace KnightTour.Gluing

open SimpleGraph Finset

variable {V : Type*} [DecidableEq V]

/-- `F` is a Hamiltonian cycle of `G` on `S` (edge-set form). -/
def IsHamOn (G : SimpleGraph V) (S : Set V) (F : Finset (Sym2 V)) : Prop :=
  (∀ e ∈ F, e ∈ G.edgeSet) ∧ (∀ e ∈ F, ∀ x ∈ e, x ∈ S) ∧
  (∀ x ∈ S, deg F x = 2) ∧ (∀ x ∈ S, ∀ y ∈ S, Rch F x y)

/-- All endpoints of `e` lie in `S`. -/
def Inside (S : Set V) (e : Sym2 V) : Prop := ∀ x ∈ e, x ∈ S

theorem deg_eq_zero_of_not_mem {F : Finset (Sym2 V)} {S : Set V}
    (hin : ∀ e ∈ F, ∀ x ∈ e, x ∈ S) {x : V} (hx : x ∉ S) : deg F x = 0 := by
  unfold deg
  rw [Finset.card_eq_zero, Finset.filter_eq_empty_iff]
  exact fun e he hxe => hx (hin e he x hxe)

theorem deg_union {A B : Finset (Sym2 V)} (hAB : Disjoint A B) (x : V) :
    deg (A ∪ B) x = deg A x + deg B x := by
  unfold deg
  rw [Finset.filter_union, Finset.card_union_of_disjoint
    (Finset.disjoint_filter_filter hAB)]

section Fuse

variable [Fintype V] {G : SimpleGraph V} {S T : Set V} {C₁ C₂ : Finset (Sym2 V)}
  {a₁ a₂ b₁ b₂ : V}

private theorem disjoint_of_inside (hST : Disjoint S T)
    (h1 : ∀ e ∈ C₁, ∀ x ∈ e, x ∈ S) (h2 : ∀ e ∈ C₂, ∀ x ∈ e, x ∈ T) : Disjoint C₁ C₂ := by
  rw [Finset.disjoint_left]
  intro e he1 he2
  induction e using Sym2.ind with
  | h u w =>
    exact Set.disjoint_left.mp hST (h1 _ he1 u (Sym2.mem_mk_left u w))
      (h2 _ he2 u (Sym2.mem_mk_left u w))

/-- **Lemma 1 (fusion).** Let `C₁` be a cycle on `S` and `C₂` a cycle on `T`,
    `S ∩ T = ∅`, `a₁a₂ ∈ C₁`, `b₁b₂ ∈ C₂`, and `a₁b₁`, `a₂b₂` edges of `G`.
    Then `(C₁ ∪ C₂) − {a₁a₂, b₁b₂} + {a₁b₁, a₂b₂}` is a single cycle on `S ∪ T`. -/
theorem fuse_isHamOn (h1 : IsHamOn G S C₁) (h2 : IsHamOn G T C₂) (hST : Disjoint S T)
    (he1 : s(a₁, a₂) ∈ C₁) (he2 : s(b₁, b₂) ∈ C₂)
    (hc1 : G.Adj a₁ b₁) (hc2 : G.Adj a₂ b₂) :
    IsHamOn G (S ∪ T) (switch (C₁ ∪ C₂) a₁ a₂ b₁ b₂) := by
  classical
  obtain ⟨g1, in1, d1, r1⟩ := h1
  obtain ⟨g2, in2, d2, r2⟩ := h2
  have hdisj := disjoint_of_inside hST in1 in2
  set F := C₁ ∪ C₂
  have hFdiag : ∀ e ∈ F, ¬ e.IsDiag := by
    intro e he
    rcases Finset.mem_union.mp he with h | h
    · exact G.not_isDiag_of_mem_edgeSet (g1 e h)
    · exact G.not_isDiag_of_mem_edgeSet (g2 e h)
  have hdegF : ∀ x, deg F x = (if x ∈ S then 2 else 0) + (if x ∈ T then 2 else 0) := by
    intro x
    rw [deg_union hdisj]
    congr 1
    · split_ifs with hx
      · exact d1 x hx
      · exact deg_eq_zero_of_not_mem in1 hx
    · split_ifs with hx
      · exact d2 x hx
      · exact deg_eq_zero_of_not_mem in2 hx
  have hevF : ∀ x, Even (deg F x) := by
    intro x; rw [hdegF]; split_ifs <;> decide
  have ha1S : a₁ ∈ S := in1 _ he1 a₁ (Sym2.mem_mk_left _ _)
  have ha2S : a₂ ∈ S := in1 _ he1 a₂ (Sym2.mem_mk_right _ _)
  have hb1T : b₁ ∈ T := in2 _ he2 b₁ (Sym2.mem_mk_left _ _)
  have hb2T : b₂ ∈ T := in2 _ he2 b₂ (Sym2.mem_mk_right _ _)
  have hclosed : ∀ x y, s(x, y) ∈ F → x ∈ S → y ∈ S := by
    intro x y hxy hx
    rcases Finset.mem_union.mp hxy with h | h
    · exact in1 _ h y (Sym2.mem_mk_right _ _)
    · exact absurd (in2 _ h x (Sym2.mem_mk_left _ _)) (Set.disjoint_left.mp hST hx)
  have hab : ¬ Rch F a₁ b₁ := fun h =>
    Set.disjoint_left.mp hST (Rch.closed (· ∈ S) hclosed h ha1S) hb1T
  obtain ⟨hdeg', hrch', hab'⟩ :=
    switch_spec hFdiag hevF (Finset.mem_union_left _ he1) (Finset.mem_union_right _ he2) hab
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro e he
    rcases mem_switch.mp he with rfl | rfl | ⟨-, -, h⟩
    · exact hc1
    · exact hc2
    · rcases Finset.mem_union.mp h with h | h
      · exact g1 e h
      · exact g2 e h
  · intro e he x hx
    rcases mem_switch.mp he with rfl | rfl | ⟨-, -, h⟩
    · rcases Sym2.mem_iff.mp hx with rfl | rfl
      · exact Or.inl ha1S
      · exact Or.inr hb1T
    · rcases Sym2.mem_iff.mp hx with rfl | rfl
      · exact Or.inl ha2S
      · exact Or.inr hb2T
    · rcases Finset.mem_union.mp h with h | h
      · exact Or.inl (in1 e h x hx)
      · exact Or.inr (in2 e h x hx)
  · intro x hx
    rw [hdeg', hdegF]
    rcases hx with hx | hx
    · have : x ∉ T := Set.disjoint_left.mp hST hx
      simp [hx, this]
    · have : x ∉ S := Set.disjoint_right.mp hST hx
      simp [hx, this]
  · have lift1 : ∀ x ∈ S, ∀ y ∈ S, Rch (switch F a₁ a₂ b₁ b₂) x y := fun x hx y hy =>
      hrch' x y (Rch.mono Finset.subset_union_left (r1 x hx y hy))
    have lift2 : ∀ x ∈ T, ∀ y ∈ T, Rch (switch F a₁ a₂ b₁ b₂) x y := fun x hx y hy =>
      hrch' x y (Rch.mono Finset.subset_union_right (r2 x hx y hy))
    intro x hx y hy
    rcases hx with hx | hx <;> rcases hy with hy | hy
    · exact lift1 x hx y hy
    · exact ((lift1 x hx a₁ ha1S).trans hab').trans (lift2 b₁ hb1T y hy)
    · exact ((lift2 x hx b₁ hb1T).trans hab'.symm).trans (lift1 a₁ ha1S y hy)
    · exact lift2 x hx y hy

end Fuse

/-! ### Recovering the two cycles (core of Lemma 3) -/

section Recover

open Classical

variable {S T : Set V} {C₁ C₂ : Finset (Sym2 V)} {a₁ a₂ b₁ b₂ : V}

/-- Undo the fusion on the `S` side: keep the edges inside `S`, put `a₁a₂` back. -/
noncomputable def recoverLeft (S : Set V) (F : Finset (Sym2 V)) (a₁ a₂ : V) :
    Finset (Sym2 V) :=
  insert s(a₁, a₂) (F.filter (Inside S))

/-- Undo the fusion on the `T` side. -/
noncomputable def recoverRight (T : Set V) (F : Finset (Sym2 V)) (b₁ b₂ : V) :
    Finset (Sym2 V) :=
  insert s(b₁, b₂) (F.filter (Inside T))

private theorem not_inside_of_mem {U W : Set V} (hUW : Disjoint U W) {e : Sym2 V}
    {x : V} (hx : x ∈ e) (hxW : x ∈ W) : ¬ Inside U e :=
  fun h => Set.disjoint_left.mp hUW (h x hx) hxW

theorem recoverLeft_switch (hST : Disjoint S T)
    (in1 : ∀ e ∈ C₁, Inside S e) (in2 : ∀ e ∈ C₂, Inside T e)
    (he1 : s(a₁, a₂) ∈ C₁) (he2 : s(b₁, b₂) ∈ C₂) :
    recoverLeft S (switch (C₁ ∪ C₂) a₁ a₂ b₁ b₂) a₁ a₂ = C₁ := by
  have hb1T : b₁ ∈ T := in2 _ he2 b₁ (Sym2.mem_mk_left _ _)
  have hb2T : b₂ ∈ T := in2 _ he2 b₂ (Sym2.mem_mk_right _ _)
  ext e
  simp only [recoverLeft, Finset.mem_insert, Finset.mem_filter, mem_switch,
    Finset.mem_union]
  constructor
  · rintro (rfl | ⟨h, hin⟩)
    · exact he1
    · rcases h with rfl | rfl | ⟨-, -, h | h⟩
      · exact absurd hin (not_inside_of_mem hST (Sym2.mem_mk_right _ _) hb1T)
      · exact absurd hin (not_inside_of_mem hST (Sym2.mem_mk_right _ _) hb2T)
      · exact h
      · induction e using Sym2.ind with
        | h u w =>
          exact absurd hin (not_inside_of_mem hST (Sym2.mem_mk_left u w)
            (in2 _ h u (Sym2.mem_mk_left u w)))
  · intro h
    by_cases h1 : e = s(a₁, a₂)
    · exact Or.inl h1
    · right
      refine ⟨Or.inr (Or.inr ⟨?_, h1, Or.inl h⟩), in1 e h⟩
      rintro rfl
      exact not_inside_of_mem hST (Sym2.mem_mk_left _ _) hb1T (in1 _ h)

theorem recoverRight_switch (hST : Disjoint S T)
    (in1 : ∀ e ∈ C₁, Inside S e) (in2 : ∀ e ∈ C₂, Inside T e)
    (he1 : s(a₁, a₂) ∈ C₁) (he2 : s(b₁, b₂) ∈ C₂) :
    recoverRight T (switch (C₁ ∪ C₂) a₁ a₂ b₁ b₂) b₁ b₂ = C₂ := by
  have ha1S : a₁ ∈ S := in1 _ he1 a₁ (Sym2.mem_mk_left _ _)
  have ha2S : a₂ ∈ S := in1 _ he1 a₂ (Sym2.mem_mk_right _ _)
  ext e
  simp only [recoverRight, Finset.mem_insert, Finset.mem_filter, mem_switch,
    Finset.mem_union]
  constructor
  · rintro (rfl | ⟨h, hin⟩)
    · exact he2
    · rcases h with rfl | rfl | ⟨-, -, h | h⟩
      · exact absurd hin (not_inside_of_mem hST.symm (Sym2.mem_mk_left _ _) ha1S)
      · exact absurd hin (not_inside_of_mem hST.symm (Sym2.mem_mk_left _ _) ha2S)
      · induction e using Sym2.ind with
        | h u w =>
          exact absurd hin (not_inside_of_mem hST.symm (Sym2.mem_mk_left u w)
            (in1 _ h u (Sym2.mem_mk_left u w)))
      · exact h
  · intro h
    by_cases h2 : e = s(b₁, b₂)
    · exact Or.inl h2
    · right
      refine ⟨Or.inr (Or.inr ⟨h2, ?_, Or.inr h⟩), in2 e h⟩
      rintro rfl
      exact not_inside_of_mem hST.symm (Sym2.mem_mk_left _ _) ha1S (in2 _ h)

end Recover

end KnightTour.Gluing
