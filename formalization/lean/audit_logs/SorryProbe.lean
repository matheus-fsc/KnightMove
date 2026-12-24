import KnightTour
/-! Sondas da auditoria de sorrys (não fazem parte da biblioteca). -/
open KnightTour

-- (1) theorem_U_general: o enunciado aceita H com repetições e casas que não são cantos.
--     RHS = H.length - 1.  Se LHS ≠ RHS, o enunciado é FALSO como está escrito.
def c00 : Square 6 := (⟨0, by omega⟩, ⟨0, by omega⟩)
def c05 : Square 6 := (⟨0, by omega⟩, ⟨5, by omega⟩)
def mid : Square 6 := (⟨2, by omega⟩, ⟨3, by omega⟩)
#eval (computeQHybrid 6 [c00, c00], [c00, c00].length - 1)        -- repetido
#eval (computeQHybrid 6 [mid, mid, mid], [mid, mid, mid].length - 1) -- não-canto
#eval (computeQHybrid 6 [c00, c05], [c00, c05].length - 1)        -- caso legítimo

-- (2) corner_degree_eq_two_general: tentativa de fechar para n simbólico.
theorem corner_degree_eq_two_general' (n : ℕ) (hn : 4 ≤ n) :
    knightDegree n (⟨0, by omega⟩, ⟨0, by omega⟩) = 2 := by
  have h1 : (1 : ℤ) < n := by omega
  have h2 : (2 : ℤ) < n := by omega
  simp [knightDegree, knightNeighbors, knightNeighborsList, knightOffsets, h1, h2,
    List.filterMap]
#print axioms corner_degree_eq_two_general'
