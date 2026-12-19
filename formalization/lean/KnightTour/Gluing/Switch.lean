/-
  Gluing/Switch.lean — Lemma 1 (fusion of two cycles by a 2-switch).

  Representation. A cycle is an EDGE SET `F : Finset (Sym2 V)`: every vertex of
  its vertex set has degree 2 in `F`, all edges lie inside the vertex set, and
  the vertex set is connected in the spanning graph `fromEdgeSet F`
  (`IsHamOn G S F`). For a vertex set of size ≥ 3 this is the usual notion of
  a (Hamiltonian) cycle on `S`, and it is exactly the object counted by the
  transfer-matrix program (undirected cycles as edge sets), so no orientation
  bookkeeping and no factor 2 appears.

  Key fact used: in an edge set where every vertex has even degree, no edge is
  a bridge (`reach_erase_of_even`), proved by a handshake parity count on the
  component of one endpoint.
-/
import Mathlib.Combinatorics.SimpleGraph.Path
import Mathlib.Algebra.BigOperators.Ring.Nat
import Mathlib.Algebra.Group.Nat.Even
import Mathlib.Tactic

set_option linter.unusedSectionVars false

namespace KnightTour.Gluing

open SimpleGraph Finset

variable {V : Type*} [DecidableEq V]

/-- Degree of `x` in the edge set `E`. -/
def deg (E : Finset (Sym2 V)) (x : V) : ℕ := (E.filter (x ∈ ·)).card

/-- Reachability in the spanning graph whose edge set is `E`. -/
def Rch (E : Finset (Sym2 V)) (x y : V) : Prop :=
  (fromEdgeSet (E : Set (Sym2 V))).Reachable x y

/-! ### Reachability toolkit -/

theorem Rch.refl (E : Finset (Sym2 V)) (x : V) : Rch E x x := Reachable.refl x

theorem Rch.symm {E : Finset (Sym2 V)} {x y : V} (h : Rch E x y) : Rch E y x :=
  Reachable.symm h

theorem Rch.trans {E : Finset (Sym2 V)} {x y z : V} (h : Rch E x y) (h' : Rch E y z) :
    Rch E x z := Reachable.trans h h'

theorem Rch.of_mem {E : Finset (Sym2 V)} {x y : V} (h : s(x, y) ∈ E) : Rch E x y := by
  by_cases hxy : x = y
  · subst hxy; exact Rch.refl E x
  · exact Adj.reachable (by simp [fromEdgeSet_adj, h, hxy])

/-- If every edge of `A` joins `B`-reachable vertices, `A`-reachability implies
    `B`-reachability. -/
theorem Rch.of_edges {A B : Finset (Sym2 V)}
    (hAB : ∀ x y, s(x, y) ∈ A → Rch B x y) {x y : V} (h : Rch A x y) : Rch B x y := by
  obtain ⟨p⟩ := h
  induction p with
  | nil => exact Rch.refl B _
  | cons hadj _ ih =>
      rw [fromEdgeSet_adj] at hadj
      exact (hAB _ _ (by simpa using hadj.1)).trans ih

theorem Rch.mono {A B : Finset (Sym2 V)} (hAB : A ⊆ B) {x y : V} (h : Rch A x y) :
    Rch B x y :=
  Rch.of_edges (fun _ _ he => Rch.of_mem (hAB he)) h

/-- A predicate closed under the edges of `A` is preserved by `A`-reachability. -/
theorem Rch.closed {A : Finset (Sym2 V)} (S : V → Prop)
    (hS : ∀ x y, s(x, y) ∈ A → S x → S y) {x y : V} (h : Rch A x y) (hx : S x) : S y := by
  obtain ⟨p⟩ := h
  induction p with
  | nil => exact hx
  | cons hadj _ ih =>
      rw [fromEdgeSet_adj] at hadj
      exact ih (hS _ _ (by simpa using hadj.1) hx)

/-! ### Degree bookkeeping -/

theorem deg_eq_sum (E : Finset (Sym2 V)) (x : V) :
    deg E x = ∑ e ∈ E, if x ∈ e then 1 else 0 := by
  unfold deg; rw [Finset.card_filter]

theorem deg_erase {E : Finset (Sym2 V)} {e : Sym2 V} (he : e ∈ E) (x : V) :
    deg E x = deg (E.erase e) x + if x ∈ e then 1 else 0 := by
  rw [deg_eq_sum, deg_eq_sum, ← Finset.sum_erase_add _ _ he]

theorem deg_insert {E : Finset (Sym2 V)} {e : Sym2 V} (he : e ∉ E) (x : V) :
    deg (insert e E) x = deg E x + if x ∈ e then 1 else 0 := by
  rw [deg_eq_sum, deg_eq_sum, Finset.sum_insert he, add_comm]

/-- Handshake parity on a closed vertex set: if no edge of `E` leaves `K`, the
    degree sum over `K` is even. -/
theorem even_sum_deg (E : Finset (Sym2 V)) (hE : ∀ e ∈ E, ¬ e.IsDiag) (K : Finset V)
    (hK : ∀ x y, s(x, y) ∈ E → x ∈ K → y ∈ K) : Even (∑ x ∈ K, deg E x) := by
  simp_rw [deg_eq_sum]
  rw [Finset.sum_comm]
  apply Finset.even_sum
  intro e he
  induction e using Sym2.ind with
  | h u w =>
    have huw : u ≠ w := by simpa using hE _ he
    have hw : w ∈ K ↔ u ∈ K :=
      ⟨hK w u (by rw [Sym2.eq_swap]; exact he), hK u w he⟩
    rw [← Finset.card_filter]
    by_cases hu : u ∈ K
    · have : K.filter (· ∈ s(u, w)) = {u, w} := by
        ext z; simp only [Finset.mem_filter, Sym2.mem_iff, Finset.mem_insert,
          Finset.mem_singleton]
        constructor
        · exact fun h => h.2
        · rintro (rfl | rfl)
          · exact ⟨hu, Or.inl rfl⟩
          · exact ⟨hw.mpr hu, Or.inr rfl⟩
      rw [this, Finset.card_pair huw]; exact even_two
    · have : K.filter (· ∈ s(u, w)) = ∅ := by
        ext z; simp only [Finset.mem_filter, Sym2.mem_iff, Finset.not_mem_empty,
          iff_false, not_and]
        rintro hz (rfl | rfl)
        · exact hu hz
        · exact hu (hw.mp hz)
      rw [this]; exact Even.zero

/-- **No bridges in an even graph.** If `uv ∈ E` and every vertex reachable from
    `u` in `E - uv` has even `E`-degree, then `u` still reaches `v` in `E - uv`. -/
theorem reach_erase_of_even [Fintype V] (E : Finset (Sym2 V)) (hE : ∀ e ∈ E, ¬ e.IsDiag)
    {u v : V} (he : s(u, v) ∈ E)
    (hev : ∀ x, Rch (E.erase s(u, v)) u x → Even (deg E x)) :
    Rch (E.erase s(u, v)) u v := by
  classical
  by_contra hn
  set E' := E.erase s(u, v)
  set K : Finset V := Finset.univ.filter (fun x => Rch E' u x)
  have huK : u ∈ K := by simp [K, Rch.refl]
  have hK : ∀ x y, s(x, y) ∈ E' → x ∈ K → y ∈ K := by
    intro x y hxy hx
    simp only [K, Finset.mem_filter, Finset.mem_univ, true_and] at hx ⊢
    exact hx.trans (Rch.of_mem hxy)
  have hE' : ∀ e ∈ E', ¬ e.IsDiag := fun e he' => hE e (Finset.mem_of_mem_erase he')
  have h1 := even_sum_deg E' hE' K hK
  have h2 : Even (∑ x ∈ K, deg E x) := by
    apply Finset.even_sum
    intro x hx
    exact hev x (by simpa [K] using hx)
  have hsplit : ∑ x ∈ K, deg E x = ∑ x ∈ K, deg E' x + 1 := by
    have : ∀ x ∈ K, deg E x = deg E' x + if x = u then 1 else 0 := by
      intro x hx
      rw [deg_erase he x]
      congr 1
      have hxv : x ≠ v := by
        rintro rfl; exact hn (by simpa [K] using hx)
      simp [Sym2.mem_iff, hxv]
    rw [Finset.sum_congr rfl this, Finset.sum_add_distrib, Finset.sum_ite_eq' K u,
      if_pos huK]
  rw [hsplit] at h2
  exact (Nat.not_even_iff_odd.mpr (Even.add_one h1)) h2

/-! ### The 2-switch -/

/-- Remove `a₁a₂` and `b₁b₂`, add `a₁b₁` and `a₂b₂`. -/
def switch (F : Finset (Sym2 V)) (a₁ a₂ b₁ b₂ : V) : Finset (Sym2 V) :=
  insert s(a₁, b₁) (insert s(a₂, b₂) ((F.erase s(a₁, a₂)).erase s(b₁, b₂)))

theorem mem_switch {F : Finset (Sym2 V)} {a₁ a₂ b₁ b₂ : V} {e : Sym2 V} :
    e ∈ switch F a₁ a₂ b₁ b₂ ↔
      e = s(a₁, b₁) ∨ e = s(a₂, b₂) ∨ (e ≠ s(b₁, b₂) ∧ e ≠ s(a₁, a₂) ∧ e ∈ F) := by
  simp [switch, Finset.mem_insert, Finset.mem_erase]

section SwitchSpec

variable [Fintype V] {F : Finset (Sym2 V)} {a₁ a₂ b₁ b₂ : V}

/-- The four vertices are distinct and the new edges are new, as soon as the two
    removed edges lie in different components. -/
private theorem switch_facts (h1 : s(a₁, a₂) ∈ F) (h2 : s(b₁, b₂) ∈ F)
    (hab : ¬ Rch F a₁ b₁) :
    a₁ ≠ b₁ ∧ a₁ ≠ b₂ ∧ a₂ ≠ b₁ ∧ a₂ ≠ b₂ ∧ s(a₁, a₂) ≠ s(b₁, b₂) ∧
      s(a₁, b₁) ∉ F ∧ s(a₂, b₂) ∉ F := by
  have ra : Rch F a₁ a₂ := Rch.of_mem h1
  have rb : Rch F b₁ b₂ := Rch.of_mem h2
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · rintro rfl; exact hab (Rch.refl _ _)
  · rintro rfl; exact hab rb.symm
  · rintro rfl; exact hab ra
  · rintro rfl; exact hab (ra.trans rb.symm)
  · intro h
    have : a₁ = b₁ ∨ a₁ = b₂ := by
      have := (Sym2.mem_iff (a := a₁)).mp (h ▸ Sym2.mem_mk_left a₁ a₂); exact this
    rcases this with rfl | rfl
    · exact hab (Rch.refl _ _)
    · exact hab rb.symm
  · intro h; exact hab (Rch.of_mem h)
  · intro h; exact hab (ra.trans ((Rch.of_mem h).trans rb.symm))

/-- **Lemma 1, core form.** Let every vertex have even degree in `F`, let
    `a₁a₂, b₁b₂ ∈ F` lie in different components. Then the switch
    (i) preserves every degree, (ii) preserves reachability, and (iii) joins the
    two components (`a₁` reaches `b₁`). -/
theorem switch_spec (hF : ∀ e ∈ F, ¬ e.IsDiag) (hdeg : ∀ x, Even (deg F x))
    (h1 : s(a₁, a₂) ∈ F) (h2 : s(b₁, b₂) ∈ F) (hab : ¬ Rch F a₁ b₁) :
    (∀ x, deg (switch F a₁ a₂ b₁ b₂) x = deg F x) ∧
    (∀ x y, Rch F x y → Rch (switch F a₁ a₂ b₁ b₂) x y) ∧
    Rch (switch F a₁ a₂ b₁ b₂) a₁ b₁ := by
  obtain ⟨n11, n12, n21, n22, ne12, nc1, nc2⟩ := switch_facts h1 h2 hab
  have na : a₁ ≠ a₂ := by simpa using hF _ h1
  have nb : b₁ ≠ b₂ := by simpa using hF _ h2
  set F1 := F.erase s(a₁, a₂)
  set F2 := F1.erase s(b₁, b₂)
  have h2' : s(b₁, b₂) ∈ F1 := Finset.mem_erase.mpr ⟨ne12.symm, h2⟩
  have nc2' : s(a₂, b₂) ∉ F2 := fun h => nc2 (Finset.mem_of_mem_erase
    (Finset.mem_of_mem_erase h))
  have nc1' : s(a₁, b₁) ∉ insert s(a₂, b₂) F2 := by
    rw [Finset.mem_insert]; rintro (h | h)
    · rcases Sym2.eq_iff.mp h with ⟨h', -⟩ | ⟨h', -⟩
      · exact na h'
      · exact n12 h'
    · exact nc1 (Finset.mem_of_mem_erase (Finset.mem_of_mem_erase h))
  have hsub : F2 ⊆ switch F a₁ a₂ b₁ b₂ := fun e he =>
    Finset.mem_insert_of_mem (Finset.mem_insert_of_mem he)
  refine ⟨?_, ?_, ?_⟩
  · -- (i) degrees
    intro x
    have e1 : deg F x = deg F1 x + (if x ∈ s(a₁, a₂) then 1 else 0) := deg_erase h1 x
    have e2 : deg F1 x = deg F2 x + (if x ∈ s(b₁, b₂) then 1 else 0) := deg_erase h2' x
    have e3 := deg_insert nc2' x
    have e4 := deg_insert nc1' x
    show deg (insert s(a₁, b₁) (insert s(a₂, b₂) F2)) x = deg F x
    rw [e4, e3, e1, e2]
    simp only [Sym2.mem_iff]
    by_cases x1 : x = a₁
    · subst x1; simp [n11, n12, na]
    by_cases x2 : x = a₂
    · subst x2; simp [n21, n22, na.symm]
    by_cases y1 : x = b₁
    · subst y1; simp [n11.symm, n21.symm, nb]
    by_cases y2 : x = b₂
    · subst y2; simp [n12.symm, n22.symm, nb.symm]
    simp [x1, x2, y1, y2]
  · -- (ii) reachability: the removed edges are not bridges
    have ra : Rch F2 a₁ a₂ := by
      have hm : s(a₁, a₂) ∈ F.erase s(b₁, b₂) := Finset.mem_erase.mpr ⟨ne12, h1⟩
      have := reach_erase_of_even (F.erase s(b₁, b₂))
        (fun e he => hF e (Finset.mem_of_mem_erase he)) hm ?_
      · rwa [Finset.erase_right_comm] at this
      intro x hx
      have hxF : Rch F a₁ x := Rch.mono (fun e he =>
        Finset.mem_of_mem_erase (Finset.mem_of_mem_erase he)) hx
      have hd := hdeg x
      rw [deg_erase h2 x] at hd
      have : x ∉ s(b₁, b₂) := by
        rw [Sym2.mem_iff]; rintro (rfl | rfl)
        · exact hab hxF
        · exact hab (hxF.trans (Rch.of_mem h2).symm)
      simpa [this] using hd
    have rb : Rch F2 b₁ b₂ := by
      have := reach_erase_of_even F1
        (fun e he => hF e (Finset.mem_of_mem_erase he)) h2' ?_
      · exact this
      intro x hx
      have hxF : Rch F b₁ x := Rch.mono (fun e he =>
        Finset.mem_of_mem_erase (Finset.mem_of_mem_erase he)) hx
      have hd := hdeg x
      rw [deg_erase h1 x] at hd
      have : x ∉ s(a₁, a₂) := by
        rw [Sym2.mem_iff]; rintro (rfl | rfl)
        · exact hab hxF.symm
        · exact hab ((Rch.of_mem h1).trans hxF.symm)
      simpa [this] using hd
    intro x y hxy
    refine Rch.of_edges (fun u w huw => ?_) hxy
    by_cases hu1 : s(u, w) = s(a₁, a₂)
    · rcases Sym2.eq_iff.mp hu1 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
      · exact Rch.mono hsub ra
      · exact Rch.mono hsub ra.symm
    by_cases hu2 : s(u, w) = s(b₁, b₂)
    · rcases Sym2.eq_iff.mp hu2 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
      · exact Rch.mono hsub rb
      · exact Rch.mono hsub rb.symm
    exact Rch.of_mem (hsub (Finset.mem_erase.mpr ⟨hu2, Finset.mem_erase.mpr ⟨hu1, huw⟩⟩))
  · -- (iii)
    exact Rch.of_mem (Finset.mem_insert_self _ _)

end SwitchSpec

end KnightTour.Gluing
