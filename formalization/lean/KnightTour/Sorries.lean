/-
  Inventory of the (former) sorry's with justification. Since 2026-12-18: none.
  Documents what is proved, what is sketched, and what remains.
-/

namespace KnightTour

/-
═══════════════════════════════════════════════════════
STATUS OF THE LEAN 4 FORMALIZATION (with Mathlib v4.16.0)
═══════════════════════════════════════════════════════

PROVED (no sorry, verified by type-checker):
  ✓ Lemma 2.6: corner degree = 2 for n ∈ {4,5,6,8,10}
    (11 theorems via native_decide, all 4 corners for n=6,8)
  ✓ Q(n) = 3 for n ∈ {4,5,6,7,8,9,10}
    (7 theorems via native_decide on computeQ — full GF(2)
     Gaussian elimination checked by Lean's kernel)
  ✓ Lemma 2.7 for n=6: boundary of corner = XOR of mandatory edges
  ✓ |XOR vectors| = 28 for n=6
  ✓ rank(∂₁) = 35 for n=6
  ✓ Theorem U for n ∈ {6,7,8}: all 16 corner subsets H, Q(G(H)) = |H| − 1
    (theorem_U_n6/n7/n8, native_decide)
  ✓ Q(n,m) = 3 for (4,6), (4,8), (6,10) rectangles
  ✓ Torus degree = 8 for n ∈ {6,8,10}
  ✓ |Mand| = 8 for n ∈ {6,8,10}
  ✓ Bulk connectivity (G_n \ Mand) for n ∈ {6,8}:
    BFS reaches all 32/60 non-corner vertices respectively
  ✓ Graph parameters match paper: V, E, β₁ for n ∈ {6,8,10}
  ✓ Q(n) = 3 GENERAL: ∀ n ≥ 6, Q_abstract n = 3
    (QAbstract.lean: Q_abstract_eq_three — NO sorry; paper Thm 2.5 / Def 2.4).
    Abstract ROUTE 1: coboundary LinearMap + cycle-space quotient, corner
    representatives, independence of the 4 reps via edgewise_const_of_connected
    + bulk_connected_general, XOR image, σ-free 3-vector endgame.
    Axioms: propext, Classical.choice, Quot.sound, Lean.ofReduceBool.
    The ONE Mathlib-absent lemma proved: edgewise_const_of_connected
    (EdgewiseConst.lean — locally-constant on a connected graph ⇒ constant).
  ✓ Bulk connectivity GENERAL: ∀ n ≥ 6, (Bulk n).Connected
    (BulkConnectivity.lean: bulk_connected_general — NO sorry).
    SimpleGraph formulation; induction n→n+2, bases {6,7} (native_decide),
    step via translation-invariance hom (emb_adj, pure kernel) + explicit
    knight-move witnesses (mem_image_or_witness). Axioms: propext,
    Classical.choice, Quot.sound, Lean.ofReduceBool (last from native_decide
    base cases). This is the paper's open Lemma 2.10(a) ingredient, now closed.

SORRY AUDIT 2026-12-18 — the project now has ZERO `sorry` and ZERO own axioms.
  (Full audit: formalization/lean/audit_logs/RELATORIO_FASE1.md.)

  former SORRY 1: corner_degree_eq_two_general (Lemma1.lean) — CLOSED.
    `simp` with 1 < n, 2 < n kills the 6 off-board dite branches.
    Axioms: propext, Classical.choice, Quot.sound (no native_decide).

  former SORRY 2: Q_eq_three_general (computeQ n = 3, n ≥ 4) — REMOVED.
    Decidable shadow of Q_abstract_eq_three (∀ n ≥ 6, PROVED; re-exported as
    Q_eq_three_general_proved). Closing it needed a verified gf2Rank bridge
    plus n = 4, 5 by hand. Concrete cases n ∈ {4..10} stay (native_decide).

  former SORRY 3: theorem_U_general (TheoremU.lean) — STATEMENT WAS FALSE.
    It allowed any list H of squares: H = [c00, c00] gives Q = 0 ≠ 1.
    Corrected form (H a sublist of cornersList, i.e. distinct corners) PROVED
    for n ∈ {6,7,8}, all 16 subsets: theorem_U_n6/n7/n8 (native_decide).
    General n: OPEN (route described in TheoremU.lean).

  former SORRY 4: Q_rect_eq_three (computeQRect, n,m ≥ 4) — REMOVED.
    Shadow of Q_abstract_rect_eq_three (n,m ≥ 6, PROVED, re-exported as
    Q_rect_eq_three_proved); min(n,m) ∈ {4,5} has no general proof.

  former SORRY 5/6 + AXIOM: strong_xor_conjecture,
    face_xor_valid_iff_overlap_pos, axiom face_contiguous_crossing — FALSE.
    Replaced by xor_counterexample / strong_xor_conjecture_false
    (ConjectureXOR.lean, standard axioms only); axiom deleted (FaceCycles.lean).

GF2 PATH XOR THEORY (GF2Path.lean, ConjectureXOR.lean):
  ✓ LEMMA 1  vertexDegree_edgeXor_parity — deg(A⊕B) ≡ deg A + deg B (mod 2).
             Fully proved (|a∆b| ≡ |a|+|b| via card_sdiff_add_card_inter).
  ✓ LEMMA 2a xor_path_cycle_degree_parity — interior vertices of P⊕C have
             EVEN degree. Needs only Even-degree of C (NO `alternating`).
  ✓ LEMMA 2b xor_path_cycle_degrees — EXACT degree 2 at interior overlap
             vertices. Requires the `alternating C P` precondition (the
             user's correction: `isCycle` alone is insufficient). Proved.
  ✓ LEMMA 3  overlap_zero_implies_invalid — C ∩ P = ∅ ⇒ ¬ isValidPath(P⊕C).
             Proved via: C ⊆ P⊕C ⇒ the graph cycle of C transfers
             (IsCycle.mapLe ∘ fromEdgeSet_mono) into P⊕C, contradicting the
             acyclicity in isValidPath. Matches experiment: overlap=0 ⇒ 0%.
  (all four depend only on propext/Classical.choice/Quot.sound — no sorryAx)

  ✗ strong_xor_conjecture — REFUTED (see above). Experimental context:
    P(valid|contig)=81.8% vs 2.6%, AUC 0.969 — contiguity is a strong
    predictor but not an equivalence. The literal WEAK 'monotone increasing
    in overlap' is also REFUTED (0%→80%→72%→62%→27%); only the overlap=0
    lower bound (= Lemma 3) is a theorem.

OUTSIDE LEAN SCOPE:
  □ Tightness: rank(Ham(G(H))) = β₁ − Q(H)
  □ deficit_torus = 0
  □ N_DnC(12×12)
  □ Klein bottle tours
  □ Knuth estimator
-/

end KnightTour
