import KnightTour.Gluing.KnightH
open KnightTour.Gluing

/-! Doors of the 7×60 block (H = 7, l = κ = 30), coordinates (row ∈ Fin 7, column ∈ Fin 60).
    crt.py 7 60 runs `./tmE 7 60 1 0 3 1 2 58 4 59 0 29 1 31 5 30 6 32`. -/

#eval (fourDoorsH 7 30 (by norm_num) (by norm_num)).val

-- Kernel-checked: the Finset used in `DblockH 7 30` is exactly crt.py's door list.
theorem fourDoors_H7_L60 :
    fourDoorsH 7 30 (by norm_num) (by norm_num) =
      {s((1, 0), (3, 1)), s((2, 58), (4, 59)), s((0, 29), (1, 31)), s((5, 30), (6, 32))} := by
  decide

#print axioms fourDoors_H7_L60
#print axioms knight_gluing_bound_h7_L60
#print axioms knight_gluing_bound_square_H
