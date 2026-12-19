import KnightTour.Gluing
open KnightTour.Gluing

/-! Doors of the 6×L block for L = 100 (l = κ = 50), coordinates (row ∈ Fin 6, column ∈ Fin 100). -/

-- Printed by evaluation (compiled code; for display only).
#eval (fourDoors 50 (by norm_num)).val

-- Kernel-checked: the Finset used in `Dblock 50` is exactly this set (crt.py's door list for L = 100).
theorem fourDoors_L100 :
    fourDoors 50 (by norm_num) =
      {s((1, 0), (3, 1)), s((2, 98), (4, 99)), s((0, 49), (1, 51)), s((4, 50), (5, 52))} := by
  decide

#print axioms fourDoors_L100
