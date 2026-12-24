/-
  Gluing/Knight.lean — the knight's-graph instance.

  Board: (6q) × (pL), L = 2l, l ≥ 3, split into q·p blocks 6×L.
  Block coordinates (row, col), κ = l = L/2. Doors of every block:
    left  (1,0)–(3,1)        right (2,L−2)–(4,L−1)
    up    (0,κ−1)–(1,κ+1)    down  (4,κ)–(5,κ+2)
  Spanning tree: blocks numbered row-major, j = C + p·R; block (R,C), C > 0,
  hangs from (R,C−1) (horizontal fusion: right door of the left block with the
  left door of the right block); block (R,0), R > 0, hangs from (R−1,0)
  (vertical fusion: down door of the upper block with the up door of the lower
  one, the rhombus of the statement).

  Main result: `knight_gluing_bound`
      D(6×L) ^ (q·p) ≤ N((6q) × (pL)),
  with D(6×L) and N(·) DEFINED here as numbers of Hamiltonian cycles (edge-set
  form, `IsHamOn`). The numerical value of D(6×L) is not computed in Lean.
-/
import KnightTour.Gluing.Tree
import KnightTour.Gluing.Map

set_option linter.unusedSectionVars false

namespace KnightTour.Gluing

open SimpleGraph Finset

/-! ### Knight moves and the board graph -/

/-- Distance on ℕ. -/
def nd (a b : ℕ) : ℕ := (a - b) + (b - a)

/-- Knight move between (r,c) and (r',c'). -/
def KMove (r c r' c' : ℕ) : Prop :=
  (nd r r' = 1 ∧ nd c c' = 2) ∨ (nd r r' = 2 ∧ nd c c' = 1)

instance (r c r' c' : ℕ) : Decidable (KMove r c r' c') := by
  unfold KMove; infer_instance

/-- Knight graph on an `h × w` board. -/
def board (h w : ℕ) : SimpleGraph (Fin h × Fin w) where
  Adj u v := KMove u.1 u.2 v.1 v.2
  symm := by intro u v huv; unfold KMove nd at *; omega
  loopless := by intro u hu; unfold KMove nd at hu; omega

/-- Same adjacency as the project's `KAdjR` (|Δi|·|Δj| = 2). -/
theorem kmove_iff_natAbs (r c r' c' : ℕ) :
    KMove r c r' c' ↔ ((r : ℤ) - r').natAbs * ((c : ℤ) - c').natAbs = 2 := by
  have hr : ((r : ℤ) - r').natAbs = nd r r' := by unfold nd; omega
  have hc : ((c : ℤ) - c').natAbs = nd c c' := by unfold nd; omega
  rw [hr, hc]; unfold KMove
  constructor
  · rintro (⟨h1, h2⟩ | ⟨h1, h2⟩) <;> simp [h1, h2]
  · intro h
    have h1 : nd r r' ∣ 2 := ⟨_, h.symm⟩
    have h2 : nd r r' ≤ 2 := Nat.le_of_dvd (by norm_num) h1
    interval_cases hx : nd r r' <;> omega

/-- Number of Hamiltonian cycles of the knight graph on `h × w`. -/
noncomputable def Nham (h w : ℕ) : ℕ :=
  Nat.card {F : Finset (Sym2 (Fin h × Fin w)) // IsHamOn (board h w) Set.univ F}

/-! ### The 6×L block and its doors -/

section Block

variable (l : ℕ) (hl : 3 ≤ l)

/-- The four doors of a 6×2l block. -/
def fourDoors : Finset (Sym2 (Fin 6 × Fin (2 * l))) :=
  {s((1, ⟨0, by omega⟩), (3, ⟨1, by omega⟩)),
   s((2, ⟨2 * l - 2, by omega⟩), (4, ⟨2 * l - 1, by omega⟩)),
   s((0, ⟨l - 1, by omega⟩), (1, ⟨l + 1, by omega⟩)),
   s((4, ⟨l, by omega⟩), (5, ⟨l + 2, by omega⟩))}

/-- **D(6×L)**: Hamiltonian cycles of the knight graph on 6×L containing the
    4 doors. This is the number computed by the transfer-matrix program. -/
noncomputable def Dblock : ℕ :=
  Nat.card {F : Finset (Sym2 (Fin 6 × Fin (2 * l))) //
    IsHamOn (board 6 (2 * l)) Set.univ F ∧ ∀ e ∈ fourDoors l hl, e ∈ F}

/-- The doors are knight edges (any l ≥ 3). -/
theorem fourDoors_edges : ∀ e ∈ fourDoors l hl, e ∈ (board 6 (2 * l)).edgeSet := by
  intro e he
  simp only [fourDoors, Finset.mem_insert, Finset.mem_singleton] at he
  rcases he with rfl | rfl | rfl | rfl <;>
    simp [board, KMove, nd] <;> omega

end Block

/-! ### Block layout of the big board -/

section Layout

variable (q p l : ℕ)

/-- Vertex = (block row R, block column C, local row r, local column c). -/
abbrev Lay := Fin q × Fin p × Fin 6 × Fin (2 * l)

/-- Global coordinates. -/
def gr (v : Lay q p l) : ℕ := v.2.2.1.val + 6 * v.1.val
def gc (v : Lay q p l) : ℕ := v.2.2.2.val + 2 * l * v.2.1.val

/-- The layout is the board `(6q) × (pL)`. -/
def layEquiv : Lay q p l ≃ Fin (q * 6) × Fin (p * (2 * l)) where
  toFun v := (finProdFinEquiv (v.1, v.2.2.1), finProdFinEquiv (v.2.1, v.2.2.2))
  invFun w := ((finProdFinEquiv.symm w.1).1, (finProdFinEquiv.symm w.2).1,
    (finProdFinEquiv.symm w.1).2, (finProdFinEquiv.symm w.2).2)
  left_inv v := by simp
  right_inv w := Prod.ext (Equiv.apply_symm_apply _ _) (Equiv.apply_symm_apply _ _)

/-- Knight graph on the layout (pulled back from the board). -/
def layGraph : SimpleGraph (Lay q p l) := (board (q * 6) (p * (2 * l))).comap (layEquiv q p l)

theorem layGraph_adj {u v : Lay q p l} :
    (layGraph q p l).Adj u v ↔ KMove (gr q p l u) (gc q p l u) (gr q p l v) (gc q p l v) := by
  simp [layGraph, board, layEquiv, gr, gc, finProdFinEquiv_apply_val]

/-- Block `(R,C)` as an embedding of the 6×L board. -/
def blockEmb (R : Fin q) (C : Fin p) : Fin 6 × Fin (2 * l) ↪ Lay q p l :=
  ⟨fun x => (R, C, x.1, x.2), by
    intro x y h; simp only [Prod.mk.injEq] at h; exact Prod.ext h.2.2.1 h.2.2.2⟩

theorem blockEmb_adj (R : Fin q) (C : Fin p) (x y : Fin 6 × Fin (2 * l))
    (h : (board 6 (2 * l)).Adj x y) :
    (layGraph q p l).Adj (blockEmb q p l R C x) (blockEmb q p l R C y) := by
  rw [layGraph_adj]
  simp only [board, KMove, nd] at h
  simp only [blockEmb, Function.Embedding.coeFn_mk, gr, gc, KMove, nd]
  omega

end Layout

/-! ### The gluing data -/

/-- Parameters: `q` block rows, `p` block columns, `L = 2l`, `m + 1 = q·p` blocks. -/
structure KParams where
  q : ℕ
  p : ℕ
  l : ℕ
  m : ℕ
  hp : 0 < p
  hl : 3 ≤ l
  hm : q * p = m + 1

namespace KParams

variable (P : KParams)

abbrev V := Lay P.q P.p P.l
abbrev G := layGraph P.q P.p P.l

/-- Block row of the child block of fusion `t` (block index `t+1`). -/
def cR (t : Fin P.m) : Fin P.q :=
  ⟨(t.val + 1) / P.p, (Nat.div_lt_iff_lt_mul P.hp).mpr (by rw [P.hm]; omega)⟩

/-- Block column of the child block of fusion `t`. -/
def cC (t : Fin P.m) : Fin P.p := ⟨(t.val + 1) % P.p, Nat.mod_lt _ P.hp⟩

theorem cC_add_cR (t : Fin P.m) : (P.cC t).val + P.p * (P.cR t).val = t.val + 1 :=
  Nat.mod_add_div _ _

theorem cR_pos (t : Fin P.m) (h : (P.cC t).val = 0) : 1 ≤ (P.cR t).val := by
  have := P.cC_add_cR t
  rw [h] at this
  rcases Nat.eq_zero_or_pos (P.cR t).val with h0 | h0
  · rw [h0] at this; omega
  · exact h0

/-- The fusion quadruple `(a₁, a₂, b₁, b₂)`. -/
def quad (t : Fin P.m) : P.V × P.V × P.V × P.V :=
  have hl := P.hl
  have hp := P.hp
  if h : (P.cC t).val ≠ 0 then
    -- horizontal: right door of (R, C−1) with left door of (R, C)
    ((P.cR t, ⟨(P.cC t).val - 1, by omega⟩, 2, ⟨2 * P.l - 2, by omega⟩),
     (P.cR t, ⟨(P.cC t).val - 1, by omega⟩, 4, ⟨2 * P.l - 1, by omega⟩),
     (P.cR t, P.cC t, 1, ⟨0, by omega⟩),
     (P.cR t, P.cC t, 3, ⟨1, by omega⟩))
  else
    -- vertical: down door of (R−1, 0) with up door of (R, 0)
    ((⟨(P.cR t).val - 1, by omega⟩, ⟨0, hp⟩, 5, ⟨P.l + 2, by omega⟩),
     (⟨(P.cR t).val - 1, by omega⟩, ⟨0, hp⟩, 4, ⟨P.l, by omega⟩),
     (P.cR t, ⟨0, hp⟩, 1, ⟨P.l + 1, by omega⟩),
     (P.cR t, ⟨0, hp⟩, 0, ⟨P.l - 1, by omega⟩))

/-- Block index (row-major): `C + p·R`. -/
def blkIdx (v : P.V) : Fin (P.m + 1) := Fin.cast P.hm (finProdFinEquiv (v.1, v.2.1))

theorem blkIdx_val (v : P.V) : (P.blkIdx v).val = v.2.1.val + P.p * v.1.val := by
  simp [blkIdx, finProdFinEquiv_apply_val]

/-- Parent of the child of fusion `t`. -/
def parIdx (t : Fin P.m) : Fin (P.m + 1) :=
  have hp := P.hp
  if (P.cC t).val ≠ 0 then t.castSucc else ⟨t.val + 1 - P.p, by omega⟩

theorem quad_rows (t : Fin P.m) :
    ((P.quad t).1.2.2.1.val = 2 ∨ (P.quad t).1.2.2.1.val = 5) ∧
    (P.quad t).2.1.2.2.1.val = 4 ∧
    (P.quad t).2.2.1.2.2.1.val = 1 ∧
    ((P.quad t).2.2.2.2.2.1.val = 3 ∨ (P.quad t).2.2.2.2.2.1.val = 0) := by
  unfold quad; split_ifs <;> simp <;> decide

def a₁ (t : Fin P.m) : P.V := (P.quad t).1
def a₂ (t : Fin P.m) : P.V := (P.quad t).2.1
def b₁ (t : Fin P.m) : P.V := (P.quad t).2.2.1
def b₂ (t : Fin P.m) : P.V := (P.quad t).2.2.2

/-- In the vertical case `p ≤ t + 1`. -/
theorem p_le_of_vert (t : Fin P.m) (h : (P.cC t).val = 0) : P.p ≤ t.val + 1 := by
  have hc := P.cC_add_cR t
  have hR := P.cR_pos t h
  have : P.p ≤ P.p * (P.cR t).val := Nat.le_mul_of_pos_right _ hR
  omega

theorem parIdx_val (t : Fin P.m) :
    (P.parIdx t).val = if (P.cC t).val ≠ 0 then t.val else t.val + 1 - P.p := by
  unfold parIdx; split_ifs <;> simp

theorem par_le (t : Fin P.m) : (P.parIdx t).val ≤ t.val := by
  rw [parIdx_val]; split_ifs <;> omega

theorem blk_a (t : Fin P.m) :
    P.blkIdx (P.a₁ t) = P.parIdx t ∧ P.blkIdx (P.a₂ t) = P.parIdx t := by
  have hc := P.cC_add_cR t
  constructor <;> apply Fin.ext <;> rw [blkIdx_val, parIdx_val] <;>
    by_cases h : (P.cC t).val = 0 <;> simp [a₁, a₂, quad, h] <;>
    first
    | omega
    | (have hR := P.cR_pos t h; rw [h] at hc; rw [Nat.mul_sub_one]; omega)

theorem blk_b (t : Fin P.m) :
    P.blkIdx (P.b₁ t) = t.succ ∧ P.blkIdx (P.b₂ t) = t.succ := by
  have hc := P.cC_add_cR t
  constructor <;> apply Fin.ext <;> rw [blkIdx_val] <;>
    by_cases h : (P.cC t).val = 0 <;> simp [b₁, b₂, quad, h] <;> omega

theorem adj (t : Fin P.m) : P.G.Adj (P.a₁ t) (P.b₁ t) ∧ P.G.Adj (P.a₂ t) (P.b₂ t) := by
  have hl := P.hl
  constructor <;> rw [layGraph_adj] <;>
    by_cases h : (P.cC t).val = 0
  all_goals simp [a₁, a₂, b₁, b₂, quad, h, gr, gc, KMove, nd]
  all_goals first
    | (have hR := P.cR_pos t h; omega)
    | (have e : 2 * P.l * (P.cC t).val = 2 * P.l * ((P.cC t).val - 1) + 2 * P.l := by
         obtain ⟨c, hc⟩ : ∃ c, (P.cC t).val = c + 1 := ⟨_, (Nat.succ_pred_eq_of_ne_zero h).symm⟩
         rw [hc]; simp [Nat.mul_succ]
       omega)

theorem row_a₁ (t : Fin P.m) :
    (P.a₁ t).2.2.1.val = if (P.cC t).val ≠ 0 then 2 else 5 := by
  unfold a₁ quad; split_ifs <;> simp <;> decide

theorem up_inj (s t : Fin P.m) :
    s(P.a₁ s, P.a₂ s) = s(P.a₁ t, P.a₂ t) → s = t := by
  intro he
  have rs := P.quad_rows s
  have rt := P.quad_rows t
  rcases Sym2.eq_iff.mp he with ⟨h1, -⟩ | ⟨h1, -⟩
  · have hb : P.parIdx s = P.parIdx t := by
      rw [← (P.blk_a s).1, ← (P.blk_a t).1, h1]
    have hr : (P.a₁ s).2.2.1.val = (P.a₁ t).2.2.1.val := by rw [h1]
    rw [row_a₁, row_a₁] at hr
    have hv := congrArg Fin.val hb
    rw [parIdx_val, parIdx_val] at hv
    apply Fin.ext
    by_cases hs : (P.cC s).val = 0 <;> by_cases ht : (P.cC t).val = 0 <;>
      simp [hs, ht] at hr hv
    · have := P.p_le_of_vert s hs; have := P.p_le_of_vert t ht; omega
    · exact hv
  · have : (P.a₁ s).2.2.1.val = (P.a₂ t).2.2.1.val := by rw [h1]
    simp only [a₁, a₂] at this; omega

theorem up_ne_down (s t : Fin P.m) : s(P.a₁ s, P.a₂ s) ≠ s(P.b₁ t, P.b₂ t) := by
  intro he
  have rs := P.quad_rows s
  have rt := P.quad_rows t
  rcases Sym2.eq_iff.mp he with ⟨h1, -⟩ | ⟨h1, -⟩
  · have : (P.a₁ s).2.2.1.val = (P.b₁ t).2.2.1.val := by rw [h1]
    simp only [a₁, b₁] at this; omega
  · have : (P.a₁ s).2.2.1.val = (P.b₂ t).2.2.1.val := by rw [h1]
    simp only [a₁, b₂] at this; omega

/-- The gluing data of the knight instance. -/
def gd : GluingData P.G P.m where
  blk := P.blkIdx
  par := P.parIdx
  par_le := P.par_le
  a₁ := P.a₁
  a₂ := P.a₂
  b₁ := P.b₁
  b₂ := P.b₂
  blk_a₁ t := (P.blk_a t).1
  blk_a₂ t := (P.blk_a t).2
  blk_b₁ t := (P.blk_b t).1
  blk_b₂ t := (P.blk_b t).2
  adj₁ t := (P.adj t).1
  adj₂ t := (P.adj t).2
  up_inj := P.up_inj
  up_ne_down := P.up_ne_down

/-! #### Each block contains a copy of the standalone 6×L block -/

/-- Local coordinates. -/
def loc (v : P.V) : Fin 6 × Fin (2 * P.l) := (v.2.2.1, v.2.2.2)

theorem up_local (t : Fin P.m) :
    (P.a₂ t).1 = (P.a₁ t).1 ∧ (P.a₂ t).2.1 = (P.a₁ t).2.1 ∧
      s(P.loc (P.a₁ t), P.loc (P.a₂ t)) ∈ fourDoors P.l P.hl := by
  unfold a₁ a₂ loc quad; split_ifs <;> simp [fourDoors, Sym2.eq_swap]

theorem down_local (t : Fin P.m) :
    (P.b₂ t).1 = (P.b₁ t).1 ∧ (P.b₂ t).2.1 = (P.b₁ t).2.1 ∧
      s(P.loc (P.b₁ t), P.loc (P.b₂ t)) ∈ fourDoors P.l P.hl := by
  unfold b₁ b₂ loc quad; split_ifs <;> simp [fourDoors, Sym2.eq_swap]

/-- Block coordinates of block index `i`. -/
def dec (i : Fin (P.m + 1)) : Fin P.q × Fin P.p := finProdFinEquiv.symm (Fin.cast P.hm.symm i)

theorem blkIdx_eq_iff (v : P.V) (i : Fin (P.m + 1)) :
    P.blkIdx v = i ↔ v.1 = (P.dec i).1 ∧ v.2.1 = (P.dec i).2 := by
  unfold dec
  constructor
  · intro h
    have : (v.1, v.2.1) = finProdFinEquiv.symm (Fin.cast P.hm.symm i) := by
      rw [← h]; simp [blkIdx]
    exact Prod.ext_iff.mp this
  · rintro ⟨h1, h2⟩
    unfold blkIdx
    rw [show (v.1, v.2.1) = finProdFinEquiv.symm (Fin.cast P.hm.symm i) from Prod.ext h1 h2,
      Equiv.apply_symm_apply]
    ext; simp

theorem image_blockEmb (i : Fin (P.m + 1)) :
    (blockEmb P.q P.p P.l (P.dec i).1 (P.dec i).2) '' Set.univ = P.gd.Blk i := by
  ext v
  simp only [Set.image_univ, Set.mem_range, GluingData.Blk, Set.mem_setOf_eq]
  show (∃ y, _ = v) ↔ P.blkIdx v = i
  rw [blkIdx_eq_iff]
  constructor
  · rintro ⟨y, rfl⟩; exact ⟨rfl, rfl⟩
  · rintro ⟨h1, h2⟩; exact ⟨P.loc v, by rw [← h1, ← h2]; rfl⟩

theorem emb_loc {v : P.V} {i : Fin (P.m + 1)} (hv : P.blkIdx v = i) :
    blockEmb P.q P.p P.l (P.dec i).1 (P.dec i).2 (P.loc v) = v := by
  obtain ⟨h1, h2⟩ := (P.blkIdx_eq_iff v i).mp hv
  rw [← h1, ← h2]; rfl

theorem D_le_cyc (i : Fin (P.m + 1)) : Dblock P.l P.hl ≤ Nat.card (P.gd.Cyc i) := by
  unfold Dblock GluingData.Cyc
  refine card_le_of_embedding _ (blockEmb_adj P.q P.p P.l _ _) _ _ (P.image_blockEmb i)
    _ _ ?_
  intro F hF e he
  set φ := blockEmb P.q P.p P.l (P.dec i).1 (P.dec i).2
  rcases he with ⟨t, ht, rfl⟩ | ⟨t, ht, rfl⟩
  · obtain ⟨e1, e2, hd⟩ := P.up_local t
    have h1 : P.blkIdx (P.a₁ t) = i := (P.blk_a t).1.trans ht
    have h2 : P.blkIdx (P.a₂ t) = i := (P.blk_a t).2.trans ht
    refine Finset.mem_map.mpr ⟨_, hF _ hd, ?_⟩
    show Sym2.map φ s(P.loc (P.a₁ t), P.loc (P.a₂ t)) = _
    rw [Sym2.map_pair_eq, P.emb_loc h1, P.emb_loc h2]; rfl
  · obtain ⟨e1, e2, hd⟩ := P.down_local t
    have h1 : P.blkIdx (P.b₁ t) = i := (P.blk_b t).1.trans ht
    have h2 : P.blkIdx (P.b₂ t) = i := (P.blk_b t).2.trans ht
    refine Finset.mem_map.mpr ⟨_, hF _ hd, ?_⟩
    show Sym2.map φ s(P.loc (P.b₁ t), P.loc (P.b₂ t)) = _
    rw [Sym2.map_pair_eq, P.emb_loc h1, P.emb_loc h2]; rfl

/-- Bound on the layout graph. -/
theorem layout_bound :
    Dblock P.l P.hl ^ (P.m + 1) ≤ Nat.card {F : Finset (Sym2 P.V) // IsHamOn P.G Set.univ F} :=
  P.gd.card_ham_ge _ P.D_le_cyc

end KParams

/-- **Main theorem (knight instance).** For `q, p ≥ 1`, `L = 2l` with `l ≥ 3`:
    `D(6×L) ^ (q·p) ≤ N((6q) × (pL))`, where both sides count Hamiltonian
    cycles of knight graphs (edge-set form) and `D` counts those of the 6×L
    block that contain the four doors. -/
theorem knight_gluing_bound (q p l : ℕ) (hq : 0 < q) (hp : 0 < p) (hl : 3 ≤ l) :
    Dblock l hl ^ (q * p) ≤ Nham (q * 6) (p * (2 * l)) := by
  have hqp : 0 < q * p := Nat.mul_pos hq hp
  let P : KParams := ⟨q, p, l, q * p - 1, hp, hl, by omega⟩
  have hm : q * p = P.m + 1 := P.hm
  rw [hm]
  refine le_trans P.layout_bound ?_
  unfold Nham
  have key := card_le_of_embedding (G' := layGraph q p l) (G := board (q * 6) (p * (2 * l)))
    (layEquiv q p l).toEmbedding (fun u v h => h) Set.univ Set.univ
    (Set.image_univ_of_surjective (layEquiv q p l).surjective) (fun _ => True) (fun _ => True)
    (fun _ _ => trivial)
  have e1 : ∀ {X : Type} (A : X → Prop), Nat.card {x // A x ∧ True} = Nat.card {x // A x} :=
    fun A => Nat.card_congr (Equiv.subtypeEquivRight (fun x => Iff.of_eq (and_true (A x))))
  rw [e1, e1] at key
  exact key

/-- **Corollary (square boards).** If `6 ∣ n` and `L = 2l ∣ n` (l ≥ 3), then
    `N(n×n) ≥ D(6×L) ^ (n²/(6L))`. -/
theorem knight_gluing_bound_square (n l : ℕ) (hl : 3 ≤ l) (hn : 0 < n)
    (h6 : 6 ∣ n) (hL : 2 * l ∣ n) :
    Dblock l hl ^ (n * n / (6 * (2 * l))) ≤ Nham n n := by
  obtain ⟨q, rfl⟩ := h6
  obtain ⟨p, hp⟩ := hL
  have hq : 0 < q := by omega
  have hp0 : 0 < p := by
    rcases Nat.eq_zero_or_pos p with h | h
    · rw [h] at hp; omega
    · exact h
  have hexp : 6 * q * (6 * q) / (6 * (2 * l)) = q * p := by
    rw [show 6 * q * (6 * q) = (q * p) * (6 * (2 * l)) by
      rw [show 6 * q * (6 * q) = 6 * q * (2 * l * p) by rw [← hp]]; ring]
    exact Nat.mul_div_cancel _ (by omega)
  rw [hexp]
  have := knight_gluing_bound q p l hq hp0 hl
  rw [show q * 6 = 6 * q by ring, show p * (2 * l) = 6 * q by rw [hp]; ring] at this
  exact this

end KnightTour.Gluing
