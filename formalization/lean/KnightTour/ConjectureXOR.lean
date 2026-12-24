/-
  ConjectureXOR.lean — the XOR path-validity conjecture.

  Status:
    • LEMMA 3 (overlap_zero_implies_invalid) — PROVED (no sorry).
    • weak_xor_monotone — REFUTED computationally; stated as the corrected
      threshold fact (overlap = 0 ⇒ never valid), not as monotonicity.
    • strong_xor_conjecture and face_xor_valid_iff_overlap_pos — REFUTED
      (2026-12-18). Both were stated with `sorry`; as written they were false.
      `contiguousOverlap` is a placeholder that is always `True`, so they
      claimed "overlap ≥ 1 ⇒ P XOR C is a valid path". They are replaced by
      the formal counterexample `xor_counterexample` (on `Fin 4`, standard
      axioms only) and `strong_xor_conjecture_false`. Even with a real
      contiguity predicate, the "↔" is contradicted by the data below
      (P(valid | contiguous) = 81.8% < 100%).

  Experimental support (pathfinding_xor_experiment/results/):
    - P(valid | C∩P contiguous)      = 81.8%
    - P(valid | C∩P not contiguous)  =  2.6%   (ratio ≈ 32×)
    - overlap = 0  ⇒  0.0% valid     (n = 14325 candidates) ← LEMMA 3
    - AUC(overlap+contiguous) = 0.969 vs AUC(overlap+length) = 0.862
    - 'monotone increasing in overlap' is FALSE: 0%→80%→72%→62%→27%.
-/
import KnightTour.GF2Path
import KnightTour.FaceCycles

namespace KnightTour

open SimpleGraph Finset

variable {V : Type*} [DecidableEq V]

/-! ### LEMMA 3 — disjoint overlap ⇒ invalid (the deterministic lower bound) -/

/-- If the cycle `C` is edge-disjoint from the path `P` (`overlap = 0`), then
    `C ⊆ edgeXor P C`. -/
theorem subset_edgeXor_of_disjoint
    {P C : Finset (Sym2 V)} (hdis : C ∩ P = ∅) :
    C ⊆ edgeXor P C := by
  intro e he
  have heP : e ∉ P := by
    intro hp
    have : e ∈ C ∩ P := Finset.mem_inter.mpr ⟨he, hp⟩
    rw [hdis] at this
    exact absurd this (Finset.not_mem_empty e)
  simp only [edgeXor, Finset.mem_union, Finset.mem_sdiff]
  exact Or.inr ⟨he, heP⟩

/-- **Lemma 3.**  If `P` is a valid path and `C` is a cycle edge-disjoint from
    `P` (overlap = 0), then `edgeXor P C` is NOT a valid path.

    Proof: `C ⊆ edgeXor P C`, so the graph cycle carried by `C` transfers
    (via `IsCycle.mapLe` along `fromEdgeSet_mono`) to a cycle in
    `fromEdgeSet (edgeXor P C)`, contradicting its acyclicity.  This is the
    deterministic core matching the experimental `overlap = 0 ⇒ 0% valid`. -/
theorem overlap_zero_implies_invalid
    {P C : Finset (Sym2 V)} {s t : V}
    (_hP : isValidPath P s t)
    (hC : isCycle C)
    (hdis : C ∩ P = ∅) :
    ¬ isValidPath (edgeXor P C) s t := by
  intro hV
  obtain ⟨_, u, w, hw⟩ := hC
  have hsub : C ⊆ edgeXor P C := subset_edgeXor_of_disjoint hdis
  have hcoe : (C : Set (Sym2 V)) ⊆ (edgeXor P C : Set (Sym2 V)) :=
    Finset.coe_subset.mpr hsub
  have hle : fromEdgeSet (C : Set (Sym2 V))
      ≤ fromEdgeSet (edgeXor P C : Set (Sym2 V)) := fromEdgeSet_mono hcoe
  have hcyc : (w.mapLe hle).IsCycle := hw.mapLe hle
  exact hV.2.2.2 (w.mapLe hle) hcyc

/-! ### Conjecture statements (open; documented with experimental evidence) -/

/-- WEAK form — **corrected**.  The literal "P(valid) monotone increasing in
    overlap" is REFUTED (0%→80%→72%→62%→27%).  What is actually true and
    deterministic is the overlap-0 lower bound, which is exactly `LEMMA 3`
    above.  We therefore record the corrected weak fact as a theorem rather
    than a conjecture: overlap = 0 forbids validity. -/
theorem weak_xor_threshold
    {P C : Finset (Sym2 V)} {s t : V}
    (hP : isValidPath P s t) (hC : isCycle C)
    (hdis : C ∩ P = ∅) :
    ¬ isValidPath (edgeXor P C) s t :=
  overlap_zero_implies_invalid hP hC hdis

/-! ### Counterexample to the former strong conjecture (2026-12-18)

  P = 0–1–2 (path from 0 to 2), C = 0–1–3–2–0 (4-cycle).
  C ∩ P = {01}: overlap 1, alternating. P XOR C = {12, 13, 32, 20}: vertex 2
  gets degree 3, so the XOR is not a path. In the plane graph P ∪ C
  (a 4-cycle with chord 12), C is the outer face, so the same example also
  refutes the face version `face_xor_valid_iff_overlap_pos` that used to be
  here. -/

/-- A graph with at most 2 edges is acyclic: a cycle has ≥ 3 distinct edges. -/
theorem isAcyclic_of_card_le_two {W : Type*} [DecidableEq W] (E : Finset (Sym2 W))
    (hE : E.card ≤ 2) : (fromEdgeSet (E : Set (Sym2 W))).IsAcyclic := by
  intro v c hc
  have h3 := hc.three_le_length
  have hnd : c.edges.Nodup := hc.edges_nodup
  have hsub : c.edges.toFinset ⊆ E := by
    intro e he
    have := c.edges_subset_edgeSet (List.mem_toFinset.mp he)
    rw [edgeSet_fromEdgeSet] at this
    exact this.1
  have := Finset.card_le_card hsub
  rw [List.toFinset_card_of_nodup hnd, Walk.length_edges] at this
  omega

/-- Counterexample path P = 0–1–2. -/
def cexP : Finset (Sym2 (Fin 4)) := {s(0,1), s(1,2)}
/-- Counterexample cycle C = 0–1–3–2–0. -/
def cexC : Finset (Sym2 (Fin 4)) := {s(0,1), s(1,3), s(3,2), s(2,0)}

theorem cexP_valid : isValidPath cexP 0 2 :=
  ⟨by decide, by decide, by decide, isAcyclic_of_card_le_two _ (by decide)⟩

theorem cexC_cycle : isCycle cexC := by
  refine ⟨by decide, 0, ?_⟩
  have a01 : (fromEdgeSet (cexC : Set (Sym2 (Fin 4)))).Adj 0 1 := by simp [cexC]
  have a13 : (fromEdgeSet (cexC : Set (Sym2 (Fin 4)))).Adj 1 3 := by simp [cexC]
  have a32 : (fromEdgeSet (cexC : Set (Sym2 (Fin 4)))).Adj 3 2 := by simp [cexC]
  have a20 : (fromEdgeSet (cexC : Set (Sym2 (Fin 4)))).Adj 2 0 := by simp [cexC]
  refine ⟨.cons a01 (.cons a13 (.cons a32 (.cons a20 .nil))), ?_⟩
  rw [Walk.cons_isCycle_iff]
  exact ⟨by simp [Walk.cons_isPath_iff], by simp⟩

/-- **Counterexample.** A valid path and a cycle with overlap 1, alternating,
    whose XOR is not a valid path. -/
theorem xor_counterexample :
    isValidPath cexP 0 2 ∧ isCycle cexC ∧ 1 ≤ overlap cexC cexP ∧
      alternating cexC cexP ∧ ¬ isValidPath (edgeXor cexP cexC) 0 2 := by
  refine ⟨cexP_valid, cexC_cycle, by decide, by unfold alternating; decide, ?_⟩
  intro h; have := h.2.1; revert this; decide

/-- The former `strong_xor_conjecture`, as it was stated, is false. -/
theorem strong_xor_conjecture_false :
    ¬ (∀ (P C : Finset (Sym2 (Fin 4))) (s t : Fin 4) (path_order : List (Fin 4)),
        isValidPath P s t → isCycle C → 1 ≤ overlap C P →
        (isValidPath (edgeXor P C) s t ↔ contiguousOverlap C P path_order)) := by
  intro h
  obtain ⟨hP, hC, hov, -, hbad⟩ := xor_counterexample
  exact hbad ((h cexP cexC 0 2 [] hP hC hov).mpr (fun _ _ _ _ _ _ _ _ _ => trivial))

/-! ### Face-cycle specialization (Mac Lane basis) — PART 2 & PART 3 -/

/-- **PART 3 (proved, no sorry).**  Mac Lane local-perturbation bound: every
    edge lies in ≤ 2 face boundaries, so a face flip touches a bounded
    neighborhood.  Immediate from the `PlaneGraph` sparse-basis axiom. -/
theorem face_cycle_local_perturbation
    {V : Type*} [DecidableEq V] [Fintype V]
    (pg : PlaneGraph V) (_C : Finset (Sym2 V))
    (_hC : isFaceCycle pg _C) (e : Sym2 V) :
    (pg.faces.filter (fun f => e ∈ f)).card ≤ 2 :=
  pg.sparse_basis e

/-- **PART 2 corollary (proved, no sorry).**  A face XOR with overlap 0 is
    never a valid path — direct from LEMMA 3. -/
theorem face_xor_invalid_iff_disjoint
    {V : Type*} [DecidableEq V] [Fintype V]
    (pg : PlaneGraph V) (P C : Finset (Sym2 V)) (s t : V)
    (hP : isValidPath P s t) (hC : isFaceCycle pg C)
    (h_disjoint : C ∩ P = ∅) :
    ¬ isValidPath (edgeXor P C) s t :=
  overlap_zero_implies_invalid hP (isFaceCycle_isCycle hC) h_disjoint

-- REMOVED 2026-12-18: `face_xor_valid_iff_overlap_pos` ("a face cycle,
-- alternating, with overlap ≥ 1 yields a valid path") was false; see
-- `xor_counterexample`, where C is the outer face of the plane graph P ∪ C.

end KnightTour
