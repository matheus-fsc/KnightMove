/-
  Gluing/KnightH.lean — the knight's-graph instance for blocks of any height H ≥ 6.

  Same construction as `Gluing/Knight.lean` (which is the case H = 6 and is kept
  unchanged), with blocks H × L, L = 2l, l ≥ 3. Doors of every block (row, col), κ = l:
    left  (1,0)–(3,1)        right (2,L−2)–(4,L−1)
    up    (0,κ−1)–(1,κ+1)    down  (H−2,κ)–(H−1,κ+2)
  Same spanning tree and fusions as for H = 6. H ≥ 6 is what keeps the row sets of
  the up doors ({2,4} or {H−1,H−2}) and down doors ({1,3} or {1,0}) apart.

  Main results:
    `knight_gluing_bound_H`         D_H(H×L) ^ (q·p) ≤ N((Hq) × (pL))
    `knight_gluing_bound_square_H`  H ∣ n, L ∣ n  ⇒  D_H(H×L) ^ (n²/(HL)) ≤ N(n×n)
    `knight_gluing_bound_h7_L60`    420 ∣ n  ⇒  D_7(7×60) ^ (n²/420) ≤ N(n×n)
-/
import KnightTour.Gluing.Knight

set_option linter.unusedSectionVars false

namespace KnightTour.Gluing

open SimpleGraph Finset

/-! ### The H×L block and its doors -/

section BlockH

variable (H l : ℕ) (hH : 6 ≤ H) (hl : 3 ≤ l)

/-- The four doors of an H×2l block. -/
def fourDoorsH : Finset (Sym2 (Fin H × Fin (2 * l))) :=
  {s((⟨1, by omega⟩, ⟨0, by omega⟩), (⟨3, by omega⟩, ⟨1, by omega⟩)),
   s((⟨2, by omega⟩, ⟨2 * l - 2, by omega⟩), (⟨4, by omega⟩, ⟨2 * l - 1, by omega⟩)),
   s((⟨0, by omega⟩, ⟨l - 1, by omega⟩), (⟨1, by omega⟩, ⟨l + 1, by omega⟩)),
   s((⟨H - 2, by omega⟩, ⟨l, by omega⟩), (⟨H - 1, by omega⟩, ⟨l + 2, by omega⟩))}

/-- **D(H×L)**: Hamiltonian cycles of the knight graph on H×L containing the 4 doors. -/
noncomputable def DblockH : ℕ :=
  Nat.card {F : Finset (Sym2 (Fin H × Fin (2 * l))) //
    IsHamOn (board H (2 * l)) Set.univ F ∧ ∀ e ∈ fourDoorsH H l hH hl, e ∈ F}

/-- The doors are knight edges. -/
theorem fourDoorsH_edges : ∀ e ∈ fourDoorsH H l hH hl, e ∈ (board H (2 * l)).edgeSet := by
  intro e he
  simp only [fourDoorsH, Finset.mem_insert, Finset.mem_singleton] at he
  rcases he with rfl | rfl | rfl | rfl <;>
    simp [board, KMove, nd] <;> omega

end BlockH

/-! ### Block layout of the big board -/

section LayoutH

variable (q p H l : ℕ)

/-- Vertex = (block row R, block column C, local row r, local column c). -/
abbrev LayH := Fin q × Fin p × Fin H × Fin (2 * l)

def grH (v : LayH q p H l) : ℕ := v.2.2.1.val + H * v.1.val
def gcH (v : LayH q p H l) : ℕ := v.2.2.2.val + 2 * l * v.2.1.val

/-- The layout is the board `(qH) × (pL)`. -/
def layEquivH : LayH q p H l ≃ Fin (q * H) × Fin (p * (2 * l)) where
  toFun v := (finProdFinEquiv (v.1, v.2.2.1), finProdFinEquiv (v.2.1, v.2.2.2))
  invFun w := ((finProdFinEquiv.symm w.1).1, (finProdFinEquiv.symm w.2).1,
    (finProdFinEquiv.symm w.1).2, (finProdFinEquiv.symm w.2).2)
  left_inv v := by simp
  right_inv w := Prod.ext (Equiv.apply_symm_apply _ _) (Equiv.apply_symm_apply _ _)

def layGraphH : SimpleGraph (LayH q p H l) :=
  (board (q * H) (p * (2 * l))).comap (layEquivH q p H l)

theorem layGraphH_adj {u v : LayH q p H l} :
    (layGraphH q p H l).Adj u v ↔
      KMove (grH q p H l u) (gcH q p H l u) (grH q p H l v) (gcH q p H l v) := by
  simp [layGraphH, board, layEquivH, grH, gcH, finProdFinEquiv_apply_val]

def blockEmbH (R : Fin q) (C : Fin p) : Fin H × Fin (2 * l) ↪ LayH q p H l :=
  ⟨fun x => (R, C, x.1, x.2), by
    intro x y h; simp only [Prod.mk.injEq] at h; exact Prod.ext h.2.2.1 h.2.2.2⟩

theorem blockEmbH_adj (R : Fin q) (C : Fin p) (x y : Fin H × Fin (2 * l))
    (h : (board H (2 * l)).Adj x y) :
    (layGraphH q p H l).Adj (blockEmbH q p H l R C x) (blockEmbH q p H l R C y) := by
  rw [layGraphH_adj]
  simp only [board, KMove, nd] at h
  simp only [blockEmbH, Function.Embedding.coeFn_mk, grH, gcH, KMove, nd]
  omega

end LayoutH

/-! ### The gluing data -/

structure KParamsH where
  q : ℕ
  p : ℕ
  H : ℕ
  l : ℕ
  m : ℕ
  hp : 0 < p
  hH : 6 ≤ H
  hl : 3 ≤ l
  hm : q * p = m + 1

namespace KParamsH

variable (P : KParamsH)

abbrev V := LayH P.q P.p P.H P.l
abbrev G := layGraphH P.q P.p P.H P.l

def cR (t : Fin P.m) : Fin P.q :=
  ⟨(t.val + 1) / P.p, (Nat.div_lt_iff_lt_mul P.hp).mpr (by rw [P.hm]; omega)⟩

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
  have hH := P.hH
  if h : (P.cC t).val ≠ 0 then
    -- horizontal: right door of (R, C−1) with left door of (R, C)
    ((P.cR t, ⟨(P.cC t).val - 1, by omega⟩, ⟨2, by omega⟩, ⟨2 * P.l - 2, by omega⟩),
     (P.cR t, ⟨(P.cC t).val - 1, by omega⟩, ⟨4, by omega⟩, ⟨2 * P.l - 1, by omega⟩),
     (P.cR t, P.cC t, ⟨1, by omega⟩, ⟨0, by omega⟩),
     (P.cR t, P.cC t, ⟨3, by omega⟩, ⟨1, by omega⟩))
  else
    -- vertical: down door of (R−1, 0) with up door of (R, 0)
    ((⟨(P.cR t).val - 1, by omega⟩, ⟨0, hp⟩, ⟨P.H - 1, by omega⟩, ⟨P.l + 2, by omega⟩),
     (⟨(P.cR t).val - 1, by omega⟩, ⟨0, hp⟩, ⟨P.H - 2, by omega⟩, ⟨P.l, by omega⟩),
     (P.cR t, ⟨0, hp⟩, ⟨1, by omega⟩, ⟨P.l + 1, by omega⟩),
     (P.cR t, ⟨0, hp⟩, ⟨0, by omega⟩, ⟨P.l - 1, by omega⟩))

def blkIdx (v : P.V) : Fin (P.m + 1) := Fin.cast P.hm (finProdFinEquiv (v.1, v.2.1))

theorem blkIdx_val (v : P.V) : (P.blkIdx v).val = v.2.1.val + P.p * v.1.val := by
  simp [blkIdx, finProdFinEquiv_apply_val]

def parIdx (t : Fin P.m) : Fin (P.m + 1) :=
  have hp := P.hp
  if (P.cC t).val ≠ 0 then t.castSucc else ⟨t.val + 1 - P.p, by omega⟩

theorem quad_rows (t : Fin P.m) :
    ((P.quad t).1.2.2.1.val = 2 ∨ (P.quad t).1.2.2.1.val = P.H - 1) ∧
    ((P.quad t).2.1.2.2.1.val = 4 ∨ (P.quad t).2.1.2.2.1.val = P.H - 2) ∧
    (P.quad t).2.2.1.2.2.1.val = 1 ∧
    ((P.quad t).2.2.2.2.2.1.val = 3 ∨ (P.quad t).2.2.2.2.2.1.val = 0) := by
  unfold quad; split_ifs <;> simp

def a₁ (t : Fin P.m) : P.V := (P.quad t).1
def a₂ (t : Fin P.m) : P.V := (P.quad t).2.1
def b₁ (t : Fin P.m) : P.V := (P.quad t).2.2.1
def b₂ (t : Fin P.m) : P.V := (P.quad t).2.2.2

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

/-- `H·R = H·(R−1) + H` for `R ≥ 1` (the vertical fusion crosses a block row). -/
theorem mul_pred_add (H R : ℕ) (hR : 1 ≤ R) : H * R = H * (R - 1) + H := by
  obtain ⟨c, rfl⟩ : ∃ c, R = c + 1 := ⟨R - 1, by omega⟩
  simp [Nat.mul_succ]

theorem adj (t : Fin P.m) : P.G.Adj (P.a₁ t) (P.b₁ t) ∧ P.G.Adj (P.a₂ t) (P.b₂ t) := by
  have hl := P.hl
  have hH := P.hH
  constructor <;> rw [layGraphH_adj] <;>
    by_cases h : (P.cC t).val = 0
  all_goals simp [a₁, a₂, b₁, b₂, quad, h, grH, gcH, KMove, nd]
  all_goals first
    | omega
    | (have hR := P.cR_pos t h
       have e := mul_pred_add P.H (P.cR t).val hR
       omega)
    | (have e : 2 * P.l * (P.cC t).val = 2 * P.l * ((P.cC t).val - 1) + 2 * P.l := by
         obtain ⟨c, hc⟩ : ∃ c, (P.cC t).val = c + 1 := ⟨_, (Nat.succ_pred_eq_of_ne_zero h).symm⟩
         rw [hc]; simp [Nat.mul_succ]
       omega)

theorem row_a₁ (t : Fin P.m) :
    (P.a₁ t).2.2.1.val = if (P.cC t).val ≠ 0 then 2 else P.H - 1 := by
  unfold a₁ quad; split_ifs <;> simp

theorem up_inj (s t : Fin P.m) :
    s(P.a₁ s, P.a₂ s) = s(P.a₁ t, P.a₂ t) → s = t := by
  intro he
  have hH := P.hH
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
    all_goals first
      | omega
      | (have := P.p_le_of_vert s hs; have := P.p_le_of_vert t ht; omega)
  · have : (P.a₁ s).2.2.1.val = (P.a₂ t).2.2.1.val := by rw [h1]
    simp only [a₁, a₂] at this; omega

theorem up_ne_down (s t : Fin P.m) : s(P.a₁ s, P.a₂ s) ≠ s(P.b₁ t, P.b₂ t) := by
  intro he
  have hH := P.hH
  have rs := P.quad_rows s
  have rt := P.quad_rows t
  rcases Sym2.eq_iff.mp he with ⟨h1, -⟩ | ⟨h1, -⟩
  · have : (P.a₁ s).2.2.1.val = (P.b₁ t).2.2.1.val := by rw [h1]
    simp only [a₁, b₁] at this; omega
  · have : (P.a₁ s).2.2.1.val = (P.b₂ t).2.2.1.val := by rw [h1]
    simp only [a₁, b₂] at this; omega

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

/-! #### Each block contains a copy of the standalone H×L block -/

def loc (v : P.V) : Fin P.H × Fin (2 * P.l) := (v.2.2.1, v.2.2.2)

theorem up_local (t : Fin P.m) :
    (P.a₂ t).1 = (P.a₁ t).1 ∧ (P.a₂ t).2.1 = (P.a₁ t).2.1 ∧
      s(P.loc (P.a₁ t), P.loc (P.a₂ t)) ∈ fourDoorsH P.H P.l P.hH P.hl := by
  unfold a₁ a₂ loc quad; split_ifs <;> simp [fourDoorsH, Sym2.eq_swap]

theorem down_local (t : Fin P.m) :
    (P.b₂ t).1 = (P.b₁ t).1 ∧ (P.b₂ t).2.1 = (P.b₁ t).2.1 ∧
      s(P.loc (P.b₁ t), P.loc (P.b₂ t)) ∈ fourDoorsH P.H P.l P.hH P.hl := by
  unfold b₁ b₂ loc quad; split_ifs <;> simp [fourDoorsH, Sym2.eq_swap]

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
    (blockEmbH P.q P.p P.H P.l (P.dec i).1 (P.dec i).2) '' Set.univ = P.gd.Blk i := by
  ext v
  simp only [Set.image_univ, Set.mem_range, GluingData.Blk, Set.mem_setOf_eq]
  show (∃ y, _ = v) ↔ P.blkIdx v = i
  rw [blkIdx_eq_iff]
  constructor
  · rintro ⟨y, rfl⟩; exact ⟨rfl, rfl⟩
  · rintro ⟨h1, h2⟩; exact ⟨P.loc v, by rw [← h1, ← h2]; rfl⟩

theorem emb_loc {v : P.V} {i : Fin (P.m + 1)} (hv : P.blkIdx v = i) :
    blockEmbH P.q P.p P.H P.l (P.dec i).1 (P.dec i).2 (P.loc v) = v := by
  obtain ⟨h1, h2⟩ := (P.blkIdx_eq_iff v i).mp hv
  rw [← h1, ← h2]; rfl

theorem D_le_cyc (i : Fin (P.m + 1)) : DblockH P.H P.l P.hH P.hl ≤ Nat.card (P.gd.Cyc i) := by
  unfold DblockH GluingData.Cyc
  refine card_le_of_embedding _ (blockEmbH_adj P.q P.p P.H P.l _ _) _ _ (P.image_blockEmb i)
    _ _ ?_
  intro F hF e he
  set φ := blockEmbH P.q P.p P.H P.l (P.dec i).1 (P.dec i).2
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

theorem layout_bound :
    DblockH P.H P.l P.hH P.hl ^ (P.m + 1) ≤
      Nat.card {F : Finset (Sym2 P.V) // IsHamOn P.G Set.univ F} :=
  P.gd.card_ham_ge _ P.D_le_cyc

end KParamsH

/-- **Main theorem (height H ≥ 6).** `D(H×L) ^ (q·p) ≤ N((Hq) × (pL))`. -/
theorem knight_gluing_bound_H (q p H l : ℕ) (hq : 0 < q) (hp : 0 < p) (hH : 6 ≤ H)
    (hl : 3 ≤ l) :
    DblockH H l hH hl ^ (q * p) ≤ Nham (q * H) (p * (2 * l)) := by
  have hqp : 0 < q * p := Nat.mul_pos hq hp
  let P : KParamsH := ⟨q, p, H, l, q * p - 1, hp, hH, hl, by omega⟩
  have hm : q * p = P.m + 1 := P.hm
  rw [hm]
  refine le_trans P.layout_bound ?_
  unfold Nham
  have key := card_le_of_embedding (G' := layGraphH q p H l) (G := board (q * H) (p * (2 * l)))
    (layEquivH q p H l).toEmbedding (fun u v h => h) Set.univ Set.univ
    (Set.image_univ_of_surjective (layEquivH q p H l).surjective) (fun _ => True) (fun _ => True)
    (fun _ _ => trivial)
  have e1 : ∀ {X : Type} (A : X → Prop), Nat.card {x // A x ∧ True} = Nat.card {x // A x} :=
    fun A => Nat.card_congr (Equiv.subtypeEquivRight (fun x => Iff.of_eq (and_true (A x))))
  rw [e1, e1] at key
  exact key

/-- **Corollary (square boards, height H ≥ 6).** If `H ∣ n` and `L = 2l ∣ n` (l ≥ 3),
    then `N(n×n) ≥ D(H×L) ^ (n²/(HL))`. -/
theorem knight_gluing_bound_square_H (n H l : ℕ) (hH : 6 ≤ H) (hl : 3 ≤ l) (hn : 0 < n)
    (hHn : H ∣ n) (hL : 2 * l ∣ n) :
    DblockH H l hH hl ^ (n * n / (H * (2 * l))) ≤ Nham n n := by
  obtain ⟨q, rfl⟩ := hHn
  obtain ⟨p, hp⟩ := hL
  have hq : 0 < q := by
    rcases Nat.eq_zero_or_pos q with h | h
    · subst h; simp at hn
    · exact h
  have hp0 : 0 < p := by
    rcases Nat.eq_zero_or_pos p with h | h
    · rw [h, Nat.mul_zero] at hp; rw [hp] at hn; exact absurd hn (lt_irrefl 0)
    · exact h
  have hexp : H * q * (H * q) / (H * (2 * l)) = q * p := by
    rw [show H * q * (H * q) = (q * p) * (H * (2 * l)) by
      rw [show H * q * (H * q) = H * q * (2 * l * p) by rw [← hp]]; ring]
    exact Nat.mul_div_cancel _ (Nat.mul_pos (by omega) (by omega))
  rw [hexp]
  have := knight_gluing_bound_H q p H l hq hp0 hH hl
  rw [show q * H = H * q by ring, show p * (2 * l) = H * q by rw [hp]; ring] at this
  exact this

/-- **Instance H = 7, L = 60** (Theorem 1′ of the note): if `420 ∣ n`, then
    `N(n×n) ≥ D(7×60) ^ (n²/420)`. -/
theorem knight_gluing_bound_h7_L60 (n : ℕ) (hn : 0 < n) (h420 : 420 ∣ n) :
    DblockH 7 30 (by norm_num) (by norm_num) ^ (n * n / 420) ≤ Nham n n := by
  have h7 : 7 ∣ n := Nat.dvd_trans (by norm_num) h420
  have h60 : 2 * 30 ∣ n := Nat.dvd_trans (by norm_num) h420
  have := knight_gluing_bound_square_H n 7 30 (by norm_num) (by norm_num) hn h7 h60
  simpa using this

end KnightTour.Gluing
