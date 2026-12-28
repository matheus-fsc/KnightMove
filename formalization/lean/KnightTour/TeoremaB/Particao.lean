/-
  TeoremaB/Particao.lean — as peças de um `Frame` particionam o tabuleiro `n × n`,
  têm lados ≥ 6 e largura par, e incluem os `K·J` blocos `h × L`.
-/
import KnightTour.TeoremaB.Segmentos

namespace KnightTour.TeoremaB

open KnightTour.Gluing

namespace Frame

variable (F : Frame)

/-! ### Tamanho das peças -/

/-- Cortes distintos de `C2` distam pelo menos 6. -/
theorem C2_gap {a b : ℕ} (ha : F.C2 a) (hb : F.C2 b) (hab : a < b) : a + 6 ≤ b := by
  have h1 := F.hs1
  have h2 := F.Y_add
  have h3 : 12 ≤ F.Y := by unfold Y; omega
  have h4 := F.hs2
  rcases F.c2_range a ha with h | ⟨h, h'⟩ | h
  · rcases F.c2_range b hb with g | g | g <;> omega
  · rcases Nat.lt_or_ge a (F.n - F.s1 - 2) with hl | hl
    · obtain ⟨g, hg, -, hn⟩ := F.c2_next a ha h hl
      have : ¬ b < a + g := fun hlt => hn b hab hlt hb
      omega
    · rcases F.c2_range b hb with g | g | g <;> omega
  · have := F.C2_le hb
    omega

theorem C1_gap {a b : ℕ} (ha : F.C1 a) (hb : F.C1 b) (hab : a < b) : a + 6 ≤ b := by
  have h1 := F.hs1
  have h2 := F.hn_ge
  have h3 := F.C1_le hb
  rcases ha with h | h | ⟨h, h', hc⟩
  · rcases hb with g | g | ⟨g, g', gc⟩ <;> omega
  · omega
  · rcases hb with g | g | ⟨g, g', gc⟩
    · omega
    · omega
    · have := F.C2_gap hc gc (by omega)
      omega

theorem u_even : F.u % 2 = 0 := by have := F.hu6; have := F.hn; omega

theorem W_even : F.W % 2 = 0 := by have := F.W_add; have := F.hn; omega

theorem D1_gap {a b : ℕ} (ha : F.D1 a) (hb : F.D1 b) (hab : a < b) :
    a + 6 ≤ b ∧ a % 2 = 0 ∧ b % 2 = 0 := by
  have h1 := F.u_even
  have h2 := F.W_even
  have h3 := F.W_add
  have h4 := F.hn_ge
  have h5 := F.hu8
  rcases ha with h | h | h <;> rcases hb with g | g | g <;> omega

theorem D2_gap {a b : ℕ} (ha : F.D2 a) (hb : F.D2 b) (hab : a < b) :
    a + 6 ≤ b ∧ a % 2 = 0 ∧ b % 2 = 0 := by
  have h1 := F.u_even
  have h2 := F.W_even
  have h3 := F.W_add
  have h4 := F.hn_ge
  have h5 := F.hu8
  rcases ha with h | h | h <;> rcases hb with g | g | g <;> omega

theorem mul_L_even (j : ℕ) : (j * F.L) % 2 = 0 := by
  rw [Nat.mul_mod, F.hL2, Nat.mul_zero, Nat.zero_mod]

theorem Bd_gap {k a b : ℕ} (ha : F.Bd k a) (hb : F.Bd k b) (hab : a < b) :
    a + 6 ≤ b ∧ a % 2 = 0 ∧ b % 2 = 0 := by
  have h1 := F.u_even
  have h2 := F.W_even
  have h3 := F.W_add
  have h4 := F.hn_ge
  have h5 := F.hu8
  have h6 := F.hL
  have hbW := F.Bd_le hb
  rcases ha with h | h | ⟨i, hi, h⟩
  · rcases hb with g | g | ⟨j, hj, g⟩
    · omega
    · omega
    · have := F.mul_L_even j
      omega
  · omega
  · have ei := F.mul_L_even i
    have := F.Bd_inner_le k hi
    rcases hb with g | g | ⟨j, hj, g⟩
    · omega
    · omega
    · have ej := F.mul_L_even j
      have hij : i < j := by
        by_contra hcon
        have := Nat.mul_le_mul_right F.L (not_lt.1 hcon)
        omega
      have := Nat.mul_le_mul_right F.L (Nat.succ_le_of_lt hij)
      rw [Nat.succ_mul] at this
      omega

theorem piece_size (F : Frame) {P : Rect} (hP : F.IsPiece P) :
    6 ≤ P.r1 - P.r0 ∧ 6 ≤ P.c1 - P.c0 ∧ Even (P.c1 - P.c0) := by
  have hn := F.hn_ge
  rw [Nat.even_iff]
  cases hP with
  | f1 h => have := F.C1_gap h.left h.right h.lt; dsimp only; omega
  | f2 h => have := F.C2_gap h.left h.right h.lt; dsimp only; omega
  | g2 h => have := F.C2_gap h.left h.right h.lt; dsimp only; omega
  | g1 h => have := F.C1_gap h.left h.right h.lt; dsimp only; omega
  | t1 h => have := F.D1_gap h.left h.right h.lt; dsimp only; omega
  | t2 h => have := F.D2_gap h.left h.right h.lt; dsimp only; omega
  | band hk h =>
    have := F.Bd_gap h.left h.right h.lt; have := F.hh; dsimp only; omega
  | b2 h =>
    have := F.D2_gap h.left h.right h.lt; have := F.hs2; dsimp only; omega
  | b1 h =>
    have := F.D1_gap h.left h.right h.lt; have := F.hs1; have := F.Y_add; dsimp only; omega

/-! ### Regiões -/

/-- A peça que contém `(r,c)`, classificada pela região da casa. -/
theorem IsPiece.region {F : Frame} {P : Rect} (hP : F.IsPiece P) {r c : ℕ} (hm : P.Mem r c) :
    (c < 6 ∧ ∃ a b, Seg F.C1 a b ∧ a ≤ r ∧ r < b ∧ P = ⟨a, b, 0, 6⟩) ∨
    ((6 ≤ c ∧ c < 12) ∧ ∃ a b, Seg F.C2 a b ∧ a ≤ r ∧ r < b ∧ P = ⟨a, b, 6, 12⟩) ∨
    ((F.n ≤ c + 12 ∧ c + 6 < F.n) ∧
      ∃ a b, Seg F.C2 a b ∧ a ≤ r ∧ r < b ∧ P = ⟨a, b, F.n - 12, F.n - 6⟩) ∨
    ((F.n ≤ c + 6) ∧ ∃ a b, Seg F.C1 a b ∧ a ≤ r ∧ r < b ∧ P = ⟨a, b, F.n - 6, F.n⟩) ∨
    ((12 ≤ c ∧ c + 12 < F.n) ∧
      ((r < 6 ∧ ∃ a b, Seg F.D1 a b ∧ a ≤ c - 12 ∧ c - 12 < b ∧ P = ⟨0, 6, 12 + a, 12 + b⟩) ∨
       ((6 ≤ r ∧ r < 12) ∧
         ∃ a b, Seg F.D2 a b ∧ a ≤ c - 12 ∧ c - 12 < b ∧ P = ⟨6, 12, 12 + a, 12 + b⟩) ∨
       ((12 ≤ r ∧ r < F.Y) ∧ ∃ k a b, (12 + k * F.h ≤ r ∧ r < 12 + k * F.h + F.h) ∧
         Seg (F.Bd k) a b ∧ a ≤ c - 12 ∧ c - 12 < b ∧
         P = ⟨12 + k * F.h, 12 + k * F.h + F.h, 12 + a, 12 + b⟩) ∨
       ((F.Y ≤ r ∧ r < F.Y + F.s2) ∧ ∃ a b, Seg F.D2 a b ∧ a ≤ c - 12 ∧ c - 12 < b ∧
         P = ⟨F.Y, F.Y + F.s2, 12 + a, 12 + b⟩) ∨
       (F.Y + F.s2 ≤ r ∧ ∃ a b, Seg F.D1 a b ∧ a ≤ c - 12 ∧ c - 12 < b ∧
         P = ⟨F.Y + F.s2, F.n, 12 + a, 12 + b⟩))) := by
  have hn := F.hn_ge
  have hW := F.W_add
  unfold Rect.Mem at hm
  cases hP with
  | f1 h => dsimp only at hm; exact Or.inl ⟨by omega, _, _, h, by omega, by omega, rfl⟩
  | f2 h =>
    dsimp only at hm; exact Or.inr (Or.inl ⟨by omega, _, _, h, by omega, by omega, rfl⟩)
  | g2 h =>
    dsimp only at hm
    exact Or.inr (Or.inr (Or.inl ⟨by omega, _, _, h, by omega, by omega, rfl⟩))
  | g1 h =>
    dsimp only at hm
    exact Or.inr (Or.inr (Or.inr (Or.inl ⟨by omega, _, _, h, by omega, by omega, rfl⟩)))
  | t1 h =>
    dsimp only at hm
    have := F.D1_le h.right
    exact Or.inr (Or.inr (Or.inr (Or.inr ⟨by omega,
      Or.inl ⟨by omega, _, _, h, by omega, by omega, rfl⟩⟩)))
  | t2 h =>
    dsimp only at hm
    have := F.D2_le h.right
    exact Or.inr (Or.inr (Or.inr (Or.inr ⟨by omega,
      Or.inr (Or.inl ⟨by omega, _, _, h, by omega, by omega, rfl⟩)⟩)))
  | band hk h =>
    dsimp only at hm
    have := F.Bd_le h.right
    have := F.band_le hk
    exact Or.inr (Or.inr (Or.inr (Or.inr ⟨by omega,
      Or.inr (Or.inr (Or.inl ⟨by omega, _, _, _, by omega, h, by omega, by omega, rfl⟩))⟩)))
  | b2 h =>
    dsimp only at hm
    have := F.D2_le h.right
    exact Or.inr (Or.inr (Or.inr (Or.inr ⟨by omega,
      Or.inr (Or.inr (Or.inr (Or.inl ⟨by omega, _, _, h, by omega, by omega, rfl⟩)))⟩)))
  | b1 h =>
    dsimp only at hm
    have := F.D1_le h.right
    exact Or.inr (Or.inr (Or.inr (Or.inr ⟨by omega,
      Or.inr (Or.inr (Or.inr (Or.inr ⟨by omega, _, _, h, by omega, by omega, rfl⟩)))⟩)))

/-- Uma linha está em no máximo uma faixa. -/
theorem band_unique {k k' r : ℕ} (h1 : 12 + k * F.h ≤ r) (h2 : r < 12 + k * F.h + F.h)
    (h1' : 12 + k' * F.h ≤ r) (h2' : r < 12 + k' * F.h + F.h) : k = k' := by
  rcases Nat.lt_trichotomy k k' with h | h | h
  · have := Nat.mul_le_mul_right F.h (Nat.succ_le_of_lt h)
    rw [Nat.succ_mul] at this
    omega
  · exact h
  · have := Nat.mul_le_mul_right F.h (Nat.succ_le_of_lt h)
    rw [Nat.succ_mul] at this
    omega

/-- Duas peças com uma casa em comum são iguais. -/
theorem IsPiece.eq_of_mem {F : Frame} {P Q : Rect} (hP : F.IsPiece P) (hQ : F.IsPiece Q)
    {r c : ℕ} (h : P.Mem r c) (h' : Q.Mem r c) : P = Q := by
  have hn := F.hn_ge
  have hY : 12 ≤ F.Y := by unfold Y; omega
  have key : ∀ {C : ℕ → Prop} {a b a' b' x : ℕ}, Seg C a b → a ≤ x → x < b →
      Seg C a' b' → a' ≤ x → x < b' → a = a' ∧ b = b' :=
    fun h h1 h2 h' h1' h2' => h.eq_of_mem h' h1 h2 h1' h2'
  rcases hP.region h with ⟨g, a, b, s, s1, s2, rfl⟩ | ⟨g, a, b, s, s1, s2, rfl⟩ |
      ⟨g, a, b, s, s1, s2, rfl⟩ | ⟨g, a, b, s, s1, s2, rfl⟩ |
      ⟨g, ⟨e, a, b, s, s1, s2, rfl⟩ | ⟨e, a, b, s, s1, s2, rfl⟩ |
        ⟨e, k, a, b, hk, s, s1, s2, rfl⟩ | ⟨e, a, b, s, s1, s2, rfl⟩ |
        ⟨e, a, b, s, s1, s2, rfl⟩⟩ <;>
  rcases hQ.region h' with ⟨g', a', b', t, t1, t2, rfl⟩ | ⟨g', a', b', t, t1, t2, rfl⟩ |
      ⟨g', a', b', t, t1, t2, rfl⟩ | ⟨g', a', b', t, t1, t2, rfl⟩ |
      ⟨g', ⟨e', a', b', t, t1, t2, rfl⟩ | ⟨e', a', b', t, t1, t2, rfl⟩ |
        ⟨e', k', a', b', hk', t, t1, t2, rfl⟩ | ⟨e', a', b', t, t1, t2, rfl⟩ |
        ⟨e', a', b', t, t1, t2, rfl⟩⟩ <;>
  first
  | (exfalso; clear h h' hP hQ s t; omega)
  | (obtain ⟨rfl, rfl⟩ := key s s1 s2 t t1 t2; rfl)
  | (obtain rfl := F.band_unique hk.1 hk.2 hk'.1 hk'.2
     obtain ⟨rfl, rfl⟩ := key s s1 s2 t t1 t2; rfl)

/-- Toda linha entre `T₂` e `B₂` está em alguma faixa. -/
theorem exists_band {r : ℕ} (h1 : 12 ≤ r) (h2 : r < F.Y) :
    ∃ k < F.K, 12 + k * F.h ≤ r ∧ r < 12 + k * F.h + F.h := by
  have hh := F.hh
  unfold Y at h2
  have e := Nat.div_add_mod' (r - 12) F.h
  have m := Nat.mod_lt (r - 12) (show 0 < F.h by omega)
  refine ⟨(r - 12) / F.h, (Nat.div_lt_iff_lt_mul (by omega)).2 (by omega), by omega, by omega⟩

/-- Toda casa está em alguma peça. -/
theorem exists_piece {r c : ℕ} (hr : r < F.n) (hc : c < F.n) :
    ∃ P, F.IsPiece P ∧ P.Mem r c := by
  have hn := F.hn_ge
  have hW := F.W_add
  unfold Rect.Mem
  rcases Nat.lt_or_ge c 6 with h1 | h1
  · obtain ⟨a, b, s, sa, sb, -⟩ := Seg.exists_mem F.C1_zero F.C1_n hr
    exact ⟨_, .f1 s, by dsimp only; omega⟩
  rcases Nat.lt_or_ge c 12 with h2 | h2
  · obtain ⟨a, b, s, sa, sb, -⟩ := Seg.exists_mem F.c2_zero F.c2_n hr
    exact ⟨_, .f2 s, by dsimp only; omega⟩
  rcases Nat.lt_or_ge c (F.n - 6) with h3 | h3
  swap
  · obtain ⟨a, b, s, sa, sb, -⟩ := Seg.exists_mem F.C1_zero F.C1_n hr
    exact ⟨_, .g1 s, by dsimp only; omega⟩
  rcases Nat.lt_or_ge c (F.n - 12) with h4 | h4
  swap
  · obtain ⟨a, b, s, sa, sb, -⟩ := Seg.exists_mem F.c2_zero F.c2_n hr
    exact ⟨_, .g2 s, by dsimp only; omega⟩
  have hx : c - 12 < F.W := by omega
  obtain ⟨a, b, s, sa, sb, -⟩ := Seg.exists_mem F.D1_zero F.D1_W hx
  obtain ⟨a', b', s', sa', sb', -⟩ := Seg.exists_mem F.D2_zero F.D2_W hx
  rcases Nat.lt_or_ge r 6 with g1 | g1
  · exact ⟨_, .t1 s, by dsimp only; omega⟩
  rcases Nat.lt_or_ge r 12 with g2 | g2
  · exact ⟨_, .t2 s', by dsimp only; omega⟩
  rcases Nat.lt_or_ge r F.Y with g3 | g3
  · obtain ⟨k, hk, k1, k2⟩ := F.exists_band g2 g3
    obtain ⟨x, y, t, ta, tb, -⟩ := Seg.exists_mem (F.Bd_zero k) (F.Bd_W k) hx
    exact ⟨_, .band hk t, by dsimp only; omega⟩
  rcases Nat.lt_or_ge r (F.Y + F.s2) with g4 | g4
  · exact ⟨_, .b2 s', by dsimp only; omega⟩
  · exact ⟨_, .b1 s, by dsimp only; omega⟩

theorem isTiling (F : Frame) : IsTiling F.n F.tiles where
  size P hP := by
    have := F.piece_size ((F.mem_tiles P).1 hP)
    omega
  sub P hP := by
    have := ((F.mem_tiles P).1 hP).bounds
    omega
  cover r c hr hc := by
    obtain ⟨P, hP, hm⟩ := F.exists_piece hr hc
    exact ⟨P, ⟨(F.mem_tiles P).2 hP, hm⟩, fun Q hQ =>
      ((F.mem_tiles Q).1 hQ.1).eq_of_mem hP hQ.2 hm⟩

/-! ### Os blocos `h × L` -/

/-- O bloco `j` da faixa `k`. -/
def block (p : ℕ × ℕ) : Rect :=
  ⟨12 + p.1 * F.h, 12 + p.1 * F.h + F.h,
    12 + (F.u + p.2 * F.L + 2 * (p.1 % 2)), 12 + (F.u + (p.2 + 1) * F.L + 2 * (p.1 % 2))⟩

theorem block_isPiece {k j : ℕ} (hk : k < F.K) (hj : j < F.J) : F.IsPiece (F.block (k, j)) := by
  have hL := F.hL
  have e : (j + 1) * F.L = j * F.L + F.L := Nat.succ_mul j F.L
  have hu := F.hu8
  have hle := F.Bd_inner_le k (show j + 1 ≤ F.J from hj)
  refine .band hk ⟨?_, Or.inr (Or.inr ⟨j, hj.le, rfl⟩), Or.inr (Or.inr ⟨j + 1, hj, rfl⟩), ?_⟩
  · dsimp only; omega
  · rintro x h1 h2 (h | h | ⟨i, -, h⟩)
    · omega
    · dsimp only at h2; omega
    · dsimp only at h1 h2
      rcases Nat.lt_or_ge j i with hi | hi
      · have := Nat.mul_le_mul_right F.L (show j + 1 ≤ i from hi)
        omega
      · have := Nat.mul_le_mul_right F.L hi
        omega

theorem block_injective : Function.Injective F.block := by
  rintro ⟨k, j⟩ ⟨k', j'⟩ h
  simp only [block, Rect.mk.injEq] at h
  obtain ⟨h1, -, h3, -⟩ := h
  have hh := F.hh
  have hL := F.hL
  obtain rfl : k = k' := Nat.eq_of_mul_eq_mul_right (show 0 < F.h by omega) (by omega)
  obtain rfl : j = j' := Nat.eq_of_mul_eq_mul_right (show 0 < F.L by omega) (by omega)
  rfl

theorem block_dims (p : ℕ × ℕ) :
    (F.block p).r1 - (F.block p).r0 = F.h ∧ (F.block p).c1 - (F.block p).c0 = F.L := by
  have e := Nat.succ_mul p.2 F.L
  dsimp only [block, Nat.succ_eq_add_one] at *
  omega

/-- Os `K·J` blocos `h × L` contam com todos os passeios; as demais peças contam ≥ 1. -/
theorem prod_ge (F : Frame)
    (hfill : ∀ a b, 6 ≤ a → 6 ≤ b → Even b → 1 ≤ Nham a b) :
    Nham F.h F.L ^ (F.K * F.J) ≤ ∏ P ∈ F.tiles, Nham (P.r1 - P.r0) (P.c1 - P.c0) := by
  classical
  set B : Finset Rect := (Finset.range F.K ×ˢ Finset.range F.J).image F.block with hB
  have hsub : B ⊆ F.tiles := by
    intro P hP
    obtain ⟨⟨k, j⟩, hkj, rfl⟩ := Finset.mem_image.1 hP
    simp only [Finset.mem_product, Finset.mem_range] at hkj
    exact (F.mem_tiles _).2 (F.block_isPiece hkj.1 hkj.2)
  have hprod : ∏ P ∈ B, Nham (P.r1 - P.r0) (P.c1 - P.c0) = Nham F.h F.L ^ (F.K * F.J) := by
    rw [hB, Finset.prod_image fun p _ q _ h => F.block_injective h,
      Finset.prod_congr rfl fun p _ => by rw [(F.block_dims p).1, (F.block_dims p).2],
      Finset.prod_const, Finset.card_product, Finset.card_range, Finset.card_range]
  rw [← hprod]
  refine Finset.prod_le_prod_of_subset_of_one_le' hsub fun P hP _ => ?_
  obtain ⟨h1, h2, h3⟩ := F.piece_size ((F.mem_tiles P).1 hP)
  exact hfill _ _ h1 h2 h3

end Frame

end KnightTour.TeoremaB
