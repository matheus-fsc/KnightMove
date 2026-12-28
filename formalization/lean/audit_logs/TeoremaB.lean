/- Auditoria do Teorema B: enunciado por extenso e axiomas. -/
import KnightTour.TeoremaB.Teorema
open KnightTour.Gluing KnightTour.TeoremaB Filter Topology

-- o enunciado, sem abreviações
example :
    BddAbove (Set.range fun p : {p : ℕ × ℕ // 6 ≤ p.1 ∧ 6 ≤ p.2} =>
      (Nham p.1.1 p.1.2 : ℝ) ^ (1 / ((p.1.1 : ℝ) * (p.1.2 : ℝ)))) ∧
    Tendsto (fun k : ℕ => (Nham (2 * k) (2 * k) : ℝ) ^ (1 / (((2 * k : ℕ) : ℝ) * ((2 * k : ℕ) : ℝ))))
      atTop (𝓝 (⨆ p : {p : ℕ × ℕ // 6 ≤ p.1 ∧ 6 ≤ p.2},
        (Nham p.1.1 p.1.2 : ℝ) ^ (1 / ((p.1.1 : ℝ) * (p.1.2 : ℝ))))) ∧
    (⨆ p : {p : ℕ × ℕ // 6 ≤ p.1 ∧ 6 ≤ p.2},
        (Nham p.1.1 p.1.2 : ℝ) ^ (1 / ((p.1.1 : ℝ) * (p.1.2 : ℝ)))) =
      ⨆ m : {m : ℕ // 6 ≤ m ∧ Even m}, (Nham m.1 m.1 : ℝ) ^ (1 / ((m.1 : ℝ) * (m.1 : ℝ))) :=
  teoremaB

#check @teoremaB
#print axioms teoremaB
#print axioms frame_bound
#print axioms Frame.connected
#print axioms Frame.isTiling
#print axioms tiling_bound
#print axioms exists_frame
#print axioms filler_exists
#print axioms nham_odd
#print axioms nham_le
#print axioms limit_of_bounds
