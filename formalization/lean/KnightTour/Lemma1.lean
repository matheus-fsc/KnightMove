/-
  Lemma 2.6: Corner degree = 2 for n ≥ 4
  Each corner of the n×n board has exactly 2 knight neighbors.
-/
import KnightTour.Basic

namespace KnightTour

-- For specific board sizes, corner degree = 2 is closed by native_decide.

-- n = 4
theorem corner_degree_eq_two_n4 :
    knightDegree 4 (⟨0, by omega⟩, ⟨0, by omega⟩) = 2 := by native_decide

-- n = 5
theorem corner_degree_eq_two_n5 :
    knightDegree 5 (⟨0, by omega⟩, ⟨0, by omega⟩) = 2 := by native_decide

-- n = 6: all 4 corners
theorem corner_00_degree_n6 :
    knightDegree 6 (⟨0, by omega⟩, ⟨0, by omega⟩) = 2 := by native_decide

theorem corner_0n_degree_n6 :
    knightDegree 6 (⟨0, by omega⟩, ⟨5, by omega⟩) = 2 := by native_decide

theorem corner_n0_degree_n6 :
    knightDegree 6 (⟨5, by omega⟩, ⟨0, by omega⟩) = 2 := by native_decide

theorem corner_nn_degree_n6 :
    knightDegree 6 (⟨5, by omega⟩, ⟨5, by omega⟩) = 2 := by native_decide

-- n = 8: all 4 corners
theorem corner_00_degree_n8 :
    knightDegree 8 (⟨0, by omega⟩, ⟨0, by omega⟩) = 2 := by native_decide

theorem corner_0n_degree_n8 :
    knightDegree 8 (⟨0, by omega⟩, ⟨7, by omega⟩) = 2 := by native_decide

theorem corner_n0_degree_n8 :
    knightDegree 8 (⟨7, by omega⟩, ⟨0, by omega⟩) = 2 := by native_decide

theorem corner_nn_degree_n8 :
    knightDegree 8 (⟨7, by omega⟩, ⟨7, by omega⟩) = 2 := by native_decide

-- n = 10
theorem corner_00_degree_n10 :
    knightDegree 10 (⟨0, by omega⟩, ⟨0, by omega⟩) = 2 := by native_decide

-- General statement: for arbitrary n ≥ 4, corner (0,0) has degree 2.
-- Of the 8 offsets from (0,0) only (1,2) and (2,1) stay on the board; `simp`
-- discharges the other 6 dite branches once it knows 1 < n and 2 < n.
-- (Closed 2026-12-18; previously a `sorry`.)
theorem corner_degree_eq_two_general (n : ℕ) (hn : 4 ≤ n) :
    knightDegree n (⟨0, by omega⟩, ⟨0, by omega⟩) = 2 := by
  have h1 : (1 : ℤ) < n := by omega
  have h2 : (2 : ℤ) < n := by omega
  simp [knightDegree, knightNeighbors, knightNeighborsList, knightOffsets, h1, h2,
    List.filterMap]

-- |Mand| = 4 corners × 2 edges = 8 mandatory edges
def numMandatoryEdges (n : Nat) (hn : 4 ≤ n) : Nat :=
  let corners := cornersList n hn
  (corners.map fun c => knightDegree n c).foldl (· + ·) 0

#eval numMandatoryEdges 6 (by omega)   -- expect 8
#eval numMandatoryEdges 8 (by omega)   -- expect 8
#eval numMandatoryEdges 10 (by omega)  -- expect 8

end KnightTour
