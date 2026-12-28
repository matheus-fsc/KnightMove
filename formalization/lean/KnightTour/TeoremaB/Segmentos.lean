/-
  TeoremaB/Segmentos.lean — lemas genéricos sobre os segmentos `Seg C a b`,
  limites dos predicados de corte de um `Frame` e `Frame.mem_tiles`.
-/
import KnightTour.TeoremaB.Defs

namespace KnightTour.TeoremaB

open KnightTour.Gluing

namespace Seg

variable {C : ℕ → Prop} {a b a' b' N x : ℕ}

theorem lt (h : Seg C a b) : a < b := h.1
theorem left (h : Seg C a b) : C a := h.2.1
theorem right (h : Seg C a b) : C b := h.2.2.1
theorem not_mem (h : Seg C a b) : ∀ x, a < x → x < b → ¬ C x := h.2.2.2

/-- O próximo corte depois de `a` fica no fim do segmento ou além. -/
theorem le_of_cut (h : Seg C a b) (hx : C x) (hax : a < x) : b ≤ x :=
  not_lt.1 fun hlt => h.not_mem x hax hlt hx

/-- O corte anterior a `b` fica no início do segmento ou aquém. -/
theorem cut_le (h : Seg C a b) (hx : C x) (hxb : x < b) : x ≤ a :=
  not_lt.1 fun hlt => h.not_mem x hlt hxb hx

/-- Existe o segmento que começa em um corte `a < N`. -/
theorem exists_right (ha : C a) (hN : C N) (haN : a < N) : ∃ b, Seg C a b ∧ b ≤ N := by
  classical
  have hex : ∃ b, a < b ∧ C b := ⟨N, haN, hN⟩
  refine ⟨Nat.find hex, ⟨(Nat.find_spec hex).1, ha, (Nat.find_spec hex).2, ?_⟩,
    Nat.find_min' hex ⟨haN, hN⟩⟩
  intro x hax hxb hx
  exact Nat.find_min hex hxb ⟨hax, hx⟩

/-- O maior corte `≤ x`. -/
theorem exists_last_cut (h0 : C 0) (x : ℕ) : ∃ a, C a ∧ a ≤ x ∧ ∀ y, a < y → y ≤ x → ¬ C y := by
  induction x with
  | zero => exact ⟨0, h0, le_rfl, fun y h1 h2 => by omega⟩
  | succ x ih =>
    by_cases hx : C (x + 1)
    · exact ⟨x + 1, hx, le_rfl, fun y h1 h2 => by omega⟩
    · obtain ⟨a, ha, hax, hn⟩ := ih
      refine ⟨a, ha, by omega, fun y h1 h2 hy => ?_⟩
      rcases Nat.lt_or_ge x y with h | h
      · obtain rfl : y = x + 1 := by omega
        exact hx hy
      · exact hn y h1 h hy

/-- Existe o segmento que termina em um corte `b > 0`. -/
theorem exists_left (h0 : C 0) (hb : C b) (hb0 : 0 < b) : ∃ a, Seg C a b := by
  obtain ⟨a, ha, hab, hn⟩ := exists_last_cut h0 (b - 1)
  exact ⟨a, by omega, ha, hb, fun x h1 h2 => hn x h1 (by omega)⟩

/-- Todo `x < N` está em algum segmento. -/
theorem exists_mem (h0 : C 0) (hN : C N) (hx : x < N) :
    ∃ a b, Seg C a b ∧ a ≤ x ∧ x < b ∧ b ≤ N := by
  obtain ⟨a, ha, hax, hn⟩ := exists_last_cut h0 x
  obtain ⟨b, hab, hbN⟩ := exists_right ha hN (by omega)
  exact ⟨a, b, hab, hax, not_le.1 fun h => hn b hab.lt h hab.right, hbN⟩

/-- Dois segmentos com um ponto em comum são iguais. -/
theorem eq_of_mem (h : Seg C a b) (h' : Seg C a' b') (h1 : a ≤ x) (h2 : x < b)
    (h1' : a' ≤ x) (h2' : x < b') : a = a' ∧ b = b' := by
  have e1 := h.cut_le h'.left (by omega)
  have e2 := h'.cut_le h.left (by omega)
  have e3 := h.le_of_cut h'.right (by omega)
  have e4 := h'.le_of_cut h.right (by omega)
  omega

/-- Todo `x < N` está em exatamente um segmento. -/
theorem existsUnique_mem (h0 : C 0) (hN : C N) (hx : x < N) :
    ∃! p : ℕ × ℕ, Seg C p.1 p.2 ∧ p.1 ≤ x ∧ x < p.2 := by
  obtain ⟨a, b, h, h1, h2, -⟩ := exists_mem h0 hN hx
  refine ⟨(a, b), ⟨h, h1, h2⟩, ?_⟩
  rintro ⟨a', b'⟩ ⟨h', h1', h2'⟩
  obtain ⟨e1, e2⟩ := h'.eq_of_mem h h1' h2' h1 h2
  exact Prod.ext e1 e2

theorem right_unique (h : Seg C a b) (h' : Seg C a b') : b = b' :=
  (h.eq_of_mem h' le_rfl h.lt le_rfl h'.lt).2

theorem left_unique (h : Seg C a b) (h' : Seg C a' b) : a = a' := by
  have := h.lt
  have := h'.lt
  exact (h.eq_of_mem h' (x := b - 1) (by omega) (by omega) (by omega) (by omega)).1

theorem le_of_range (h : Seg C a b) (hC : ∀ x, C x → x ≤ N) : b ≤ N := hC b h.right

end Seg

namespace Frame

variable (F : Frame)

/-! ### Primeiro corte, último corte e limite de cada fileira -/

theorem hn_ge : 24 + F.u + F.J * F.L + 10 ≤ F.n := by have := F.hJW; omega

theorem W_add : F.W + 24 = F.n := by have := F.hn_ge; unfold W; omega

theorem Y_add : F.Y + F.s2 + F.s1 = F.n := by have := F.hrows; unfold Y; omega

theorem C1_zero : F.C1 0 := Or.inl rfl
theorem C1_n : F.C1 F.n := Or.inr (Or.inl rfl)
theorem D1_zero : F.D1 0 := Or.inl rfl
theorem D1_W : F.D1 F.W := Or.inr (Or.inl rfl)
theorem D2_zero : F.D2 0 := Or.inl rfl
theorem D2_W : F.D2 F.W := Or.inr (Or.inl rfl)
theorem Bd_zero (k : ℕ) : F.Bd k 0 := Or.inl rfl
theorem Bd_W (k : ℕ) : F.Bd k F.W := Or.inr (Or.inl rfl)

theorem C1_le {x : ℕ} (h : F.C1 x) : x ≤ F.n := by
  rcases h with h | h | ⟨-, h, -⟩ <;> omega

theorem C2_le {x : ℕ} (h : F.C2 x) : x ≤ F.n := by
  rcases F.c2_range x h with h | h | h <;> omega

theorem D1_le {x : ℕ} (h : F.D1 x) : x ≤ F.W := by
  rcases h with h | h | h <;> omega

theorem D2_le {x : ℕ} (h : F.D2 x) : x ≤ F.W := by
  rcases h with h | h | h <;> omega

/-- Os cortes internos de uma faixa ficam a pelo menos 8 da borda direita. -/
theorem Bd_inner_le {j : ℕ} (k : ℕ) (hj : j ≤ F.J) :
    F.u + j * F.L + 2 * (k % 2) + 8 ≤ F.W := by
  have h1 := Nat.mul_le_mul_right F.L hj
  have h2 := F.hn_ge
  have h3 := F.W_add
  omega

theorem Bd_le {k x : ℕ} (h : F.Bd k x) : x ≤ F.W := by
  rcases h with h | h | ⟨j, hj, h⟩
  · omega
  · omega
  · have := F.Bd_inner_le k hj
    omega

/-- A faixa `k < K` termina antes de `B₂`. -/
theorem band_le {k : ℕ} (hk : k < F.K) : 12 + k * F.h + F.h ≤ F.Y := by
  have := Nat.mul_le_mul_right F.h (Nat.succ_le_of_lt hk)
  rw [Nat.succ_mul] at this
  unfold Y
  omega

/-- Toda peça está dentro do tabuleiro. -/
theorem IsPiece.bounds {F : Frame} {P : Rect} (hP : F.IsPiece P) :
    P.r0 ≤ P.r1 ∧ P.r1 ≤ F.n ∧ P.c0 ≤ P.c1 ∧ P.c1 ≤ F.n := by
  have hW := F.W_add
  have hY := F.Y_add
  cases hP with
  | f1 h => have := h.lt; have := F.C1_le h.right; dsimp only; omega
  | f2 h => have := h.lt; have := F.C2_le h.right; dsimp only; omega
  | g2 h => have := h.lt; have := F.C2_le h.right; dsimp only; omega
  | g1 h => have := h.lt; have := F.C1_le h.right; dsimp only; omega
  | t1 h => have := h.lt; have := F.D1_le h.right; dsimp only; omega
  | t2 h => have := h.lt; have := F.D2_le h.right; dsimp only; omega
  | band hk h =>
    have := h.lt; have := F.Bd_le h.right; have := F.band_le hk; dsimp only; omega
  | b2 h => have := h.lt; have := F.D2_le h.right; dsimp only; omega
  | b1 h => have := h.lt; have := F.D1_le h.right; dsimp only; omega

theorem mem_tiles (F : Frame) (P : Rect) : P ∈ F.tiles ↔ F.IsPiece P := by
  classical
  unfold tiles
  rw [Finset.mem_filter]
  refine ⟨fun h => h.2, fun h => ⟨?_, h⟩⟩
  obtain ⟨h1, h2, h3, h4⟩ := h.bounds
  refine Finset.mem_image.2 ⟨((P.r0, P.r1), (P.c0, P.c1)), ?_, rfl⟩
  simp only [Finset.mem_product, Finset.mem_range]
  omega

end Frame

end KnightTour.TeoremaB
