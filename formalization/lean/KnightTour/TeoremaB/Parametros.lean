/-
  TeoremaB/Parametros.lean — a construção da moldura existe para todo n par grande.

  Para h ≥ 6 e L ≥ 6 par há `n₀` tal que todo n par ≥ n₀ admite um `Frame` com
  K·h ≥ n − 28 − 2h e J·L ≥ n − 46 − 2L. Escolhas da nota: h par, cortes de F₂ ≡ 2 (mod 6);
  h ímpar, K par e cortes de período 2h com lacunas 6 e 8, aqui por fórmula explícita (`Per`).
-/
import KnightTour.TeoremaB.Defs

namespace KnightTour.TeoremaB

/-- Escolha de `J` e `u`, comum aos dois casos. -/
theorem exists_J (n L : ℕ) (hL : 6 ≤ L) (hL2 : L % 2 = 0) (hn2 : n % 2 = 0) (hn : 46 + 2 * L ≤ n) :
    ∃ u J, 8 ≤ u ∧ u ≤ 12 ∧ (u + 4) % 6 = n % 6 ∧ 1 ≤ J ∧ u + J * L + 34 ≤ n ∧
      (J * L) % 6 ≠ 4 ∧ n ≤ J * L + 46 + 2 * L := by
  obtain ⟨u, h1, h2, h3⟩ : ∃ u, 8 ≤ u ∧ u ≤ 12 ∧ (u + 4) % 6 = n % 6 := by
    have : n % 6 = 0 ∨ n % 6 = 2 ∨ n % 6 = 4 := by omega
    rcases this with h | h | h
    · exact ⟨8, by omega, by omega, by omega⟩
    · exact ⟨10, by omega, by omega, by omega⟩
    · exact ⟨12, by omega, by omega, by omega⟩
  have hdm := Nat.div_add_mod (n - 34 - u) L
  have hlt := Nat.mod_lt (n - 34 - u) (show 0 < L by omega)
  rw [Nat.mul_comm] at hdm
  generalize (n - 34 - u) / L = q at hdm
  have hq : 1 ≤ q := by
    rcases Nat.eq_zero_or_pos q with h | h
    · rw [h] at hdm; omega
    · exact h
  obtain ⟨p, rfl⟩ : ∃ p, q = p + 1 := ⟨q - 1, by omega⟩
  rw [Nat.succ_mul] at hdm
  by_cases hr : ((p + 1) * L) % 6 = 4
  · rw [Nat.succ_mul] at hr
    have h6 : L % 6 = 0 → (p * L) % 6 = 0 := by
      intro h0; rw [Nat.mul_mod, h0]; simp
    refine ⟨u, p, h1, h2, h3, ?_, by omega, by omega, by omega⟩
    rcases Nat.eq_zero_or_pos p with h | h
    · subst h; omega
    · exact h
  · exact ⟨u, p + 1, h1, h2, h3, hq, by rw [Nat.succ_mul]; omega, hr, by rw [Nat.succ_mul]; omega⟩

theorem exists_frame_even (n h L : ℕ) (hh : 6 ≤ h) (hh2 : h % 2 = 0) (hL : 6 ≤ L)
    (hL2 : L % 2 = 0) (hn2 : n % 2 = 0) (hnh : 40 + 2 * h ≤ n) (hnL : 46 + 2 * L ≤ n) :
    ∃ F : Frame, F.n = n ∧ F.h = h ∧ F.L = L ∧ n ≤ F.K * h + 28 + 2 * h ∧
      n ≤ F.J * L + 46 + 2 * L := by
  obtain ⟨u, J, u1, u2, u3, hJ, hJW, hJr, hJb⟩ := exists_J n L hL hL2 hn2 hnL
  obtain ⟨s1, s1a, s1b, s1c⟩ : ∃ s1, 6 ≤ s1 ∧ s1 ≤ 10 ∧ n % 6 = (s1 + 4) % 6 := by
    have : n % 6 = 0 ∨ n % 6 = 2 ∨ n % 6 = 4 := by omega
    rcases this with h | h | h
    · exact ⟨8, by omega, by omega, by omega⟩
    · exact ⟨10, by omega, by omega, by omega⟩
    · exact ⟨6, by omega, by omega, by omega⟩
  obtain ⟨K, s2, hK, hs2, hrows, hres, hKb⟩ : ∃ K s2, 1 ≤ K ∧ 6 ≤ s2 ∧ n = 12 + K * h + s2 + s1 ∧
      s2 % 6 ≠ 2 ∧ n ≤ K * h + 28 + 2 * h := by
    have hdm := Nat.div_add_mod (n - 18 - s1) h
    have hlt := Nat.mod_lt (n - 18 - s1) (show 0 < h by omega)
    rw [Nat.mul_comm] at hdm
    generalize (n - 18 - s1) / h = q at hdm
    have hq : 1 ≤ q := by
      rcases Nat.eq_zero_or_pos q with h | h
      · rw [h] at hdm; omega
      · exact h
    obtain ⟨p, rfl⟩ : ∃ p, q = p + 1 := ⟨q - 1, by omega⟩
    rw [Nat.succ_mul] at hdm
    by_cases hr : (n - 12 - (p * h + h) - s1) % 6 = 2
    · -- tira uma faixa; se 6 ∣ h o resto 2 não ocorre
      have h6 : h % 6 ≠ 0 := by
        intro h0
        have : (p * h) % 6 = 0 := by rw [Nat.mul_mod, h0]; simp
        omega
      refine ⟨p, n - 12 - p * h - s1, ?_, by omega, by omega, by omega, by omega⟩
      rcases Nat.eq_zero_or_pos p with h | h
      · subst h; omega
      · exact h
    · exact ⟨p + 1, n - 12 - (p * h + h) - s1, hq, by omega, by rw [Nat.succ_mul]; omega, hr,
        by rw [Nat.succ_mul]; omega⟩
  have hKh : h ≤ K * h := Nat.le_mul_of_pos_left _ hK
  have hKe : (K * h) % 2 = 0 := by rw [Nat.mul_mod, hh2]; simp
  refine ⟨{ n := n, h := h, L := L, K := K, J := J, s1 := s1, s2 := s2, u := u
            C2 := fun x => x = 0 ∨ x = n ∨ (8 ≤ x ∧ x ≤ n - s1 - 2 ∧ x % 6 = 2)
            hn := hn2, hh := hh, hL := hL, hL2 := hL2, hK := hK, hJ := hJ, hs1 := s1a, hs2 := hs2
            hrows := hrows, hu8 := u1, hu12 := u2, hu6 := u3, hJW := hJW, hJres := hJr
            c2_zero := by omega, c2_8 := by omega, c2_14 := by omega, c2_last := by omega
            c2_n := by omega
            c2_range := by intro x hx; omega
            c2_next := by
              intro a ha h8 hlt
              exact ⟨6, Or.inl rfl, by omega, fun x h1 h2 => by omega⟩
            c2_dead := ?_, c2_bottom := by omega }, rfl, rfl, rfl, hKb, hJb⟩
  intro k hk
  have hle : k * h + h ≤ K * h := by
    rw [← Nat.succ_mul]; exact Nat.mul_le_mul_right _ hk
  have h6 : h % 6 = 0 → (k * h) % 6 = 0 := by
    intro h0; rw [Nat.mul_mod, h0]; simp
  have he : (k * h) % 2 = 0 := by rw [Nat.mul_mod, hh2]; simp
  omega

/-- Deslocamentos dos cortes de F₂ dentro de um período 2h (h ímpar): múltiplos de 6 e depois
    `a ∈ {0,1,2}` lacunas 8, até 2h − 6; a última lacuna do período é 6. -/
def Per (h r : ℕ) : Prop :=
  (r % 6 = 0 ∧ r + 8 * (h % 3) + 6 ≤ 2 * h) ∨ (h % 3 = 2 ∧ r + 14 = 2 * h) ∨ r + 6 = 2 * h

theorem Per.lt {h r : ℕ} (hr : Per h r) : r + 6 ≤ 2 * h := by unfold Per at hr; omega

theorem per_zero {h : ℕ} (hh : 7 ≤ h) (hh2 : h % 2 = 1) : Per h 0 := by unfold Per; omega

theorem per_next {h r : ℕ} (hr : Per h r) :
    ∃ g, (g = 6 ∨ g = 8) ∧ (Per h (r + g) ∨ r + g = 2 * h) ∧
      ∀ x, r < x → x < r + g → ¬ Per h x ∧ x < 2 * h := by
  have hlt : r + 6 ≤ 2 * h := by unfold Per at hr; omega
  by_cases h6 : Per h (r + 6) ∨ r + 6 = 2 * h
  · refine ⟨6, Or.inl rfl, h6, fun x h1 h2 => ⟨?_, by omega⟩⟩
    unfold Per at *; omega
  · refine ⟨8, Or.inr rfl, ?_, fun x h1 h2 => ⟨?_, ?_⟩⟩ <;> unfold Per at * <;> omega

/-- Divisão com resto: a posição num período é única. -/
theorem per_unique {p i j r s : ℕ} (hr : r < p) (hs : s < p) (h : i * p + r = j * p + s) :
    i = j ∧ r = s := by
  have hp : 0 < p := by omega
  have e : i = j := by
    have := congrArg (· / p) h
    simpa [Nat.add_comm (_ * p), Nat.add_mul_div_right _ _ hp, Nat.div_eq_of_lt hr,
      Nat.div_eq_of_lt hs] using this
  subst e; exact ⟨rfl, by omega⟩

/-- Cortes de F₂ para h ímpar, com `K = 2M`. -/
def OddCut (n h M x : ℕ) : Prop :=
  x = 0 ∨ x = 8 ∨ x = n ∨ x = 14 + M * (2 * h) ∨ x = 20 + M * (2 * h) ∨
    ∃ i < M, ∃ r, Per h r ∧ x = 14 + (i * (2 * h) + r)

theorem per_block {h M i : ℕ} (hi : i < M) : i * (2 * h) + 2 * h ≤ M * (2 * h) := by
  rw [← Nat.succ_mul]; exact Nat.mul_le_mul_right _ hi

theorem oddCut_next {n h M : ℕ} (hh : 7 ≤ h) (hh2 : h % 2 = 1) (hnM : 20 + M * (2 * h) < n)
    (hM : 1 ≤ M) (a : ℕ) (ha : OddCut n h M a) (h8 : 8 ≤ a) (hlt : a < 20 + M * (2 * h)) :
    ∃ g, (g = 6 ∨ g = 8) ∧ OddCut n h M (a + g) ∧ ∀ x, a < x → x < a + g → ¬ OddCut n h M x := by
  rcases ha with h0 | h0 | h0 | h0 | h0 | ⟨i, hi, r, hr, rfl⟩
  · omega
  · subst h0
    refine ⟨6, Or.inl rfl, Or.inr (Or.inr (Or.inr (Or.inr (Or.inr
      ⟨0, hM, 0, per_zero hh hh2, by simp⟩)))), ?_⟩
    rintro x h1 h2 (h | h | h | h | h | ⟨i, _, r, _, e⟩) <;> omega
  · omega
  · subst h0
    refine ⟨6, Or.inl rfl, by unfold OddCut; omega, ?_⟩
    rintro x h1 h2 (h | h | h | h | h | ⟨i, hi, r, hr, e⟩)
    any_goals omega
    have := per_block (h := h) hi
    have := hr.lt
    omega
  · omega
  · have hb := per_block (h := h) hi
    have hrl := hr.lt
    obtain ⟨g, hg, hnext, hno⟩ := per_next hr
    have hgl : r + g ≤ 2 * h := by
      rcases hnext with h1 | h1
      · have := h1.lt; omega
      · omega
    refine ⟨g, hg, ?_, ?_⟩
    · rcases hnext with h1 | h1
      · exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr ⟨i, hi, r + g, h1, by omega⟩))))
      · by_cases hiM : i + 1 < M
        · refine Or.inr (Or.inr (Or.inr (Or.inr (Or.inr ⟨i + 1, hiM, 0, per_zero hh hh2, ?_⟩))))
          rw [Nat.succ_mul i (2 * h)]; omega
        · have : M = i + 1 := by omega
          subst this
          refine Or.inr (Or.inr (Or.inr (Or.inl ?_)))
          rw [Nat.succ_mul i (2 * h)]; omega
    · rintro x h1 h2 (h | h | h | h | h | ⟨j, hj, s, hs, e⟩)
      any_goals omega
      obtain ⟨h3, h4⟩ := hno (x - 14 - i * (2 * h)) (by omega) (by omega)
      have := hs.lt
      obtain ⟨-, e'⟩ := per_unique (p := 2 * h) (i := i) (j := j) (r := x - 14 - i * (2 * h))
        (s := s) h4 (by omega) (by omega)
      rw [e'] at h3; exact h3 hs

theorem exists_frame_odd (n h L : ℕ) (hh : 6 ≤ h) (hh2 : h % 2 = 1) (hL : 6 ≤ L)
    (hL2 : L % 2 = 0) (hn2 : n % 2 = 0) (hnh : 40 + 2 * h ≤ n) (hnL : 46 + 2 * L ≤ n) :
    ∃ F : Frame, F.n = n ∧ F.h = h ∧ F.L = L ∧ n ≤ F.K * h + 28 + 2 * h ∧
      n ≤ F.J * L + 46 + 2 * L := by
  obtain ⟨u, J, u1, u2, u3, hJ, hJW, hJr, hJb⟩ := exists_J n L hL hL2 hn2 hnL
  have hdm := Nat.div_add_mod (n - 28) (2 * h)
  have hlt := Nat.mod_lt (n - 28) (show 0 < 2 * h by omega)
  rw [Nat.mul_comm] at hdm
  obtain ⟨M, hMdef⟩ : ∃ M, M = (n - 28) / (2 * h) := ⟨_, rfl⟩
  rw [← hMdef] at hdm
  have hM : 1 ≤ M := by
    rcases Nat.eq_zero_or_pos M with h | h
    · rw [h] at hdm; omega
    · exact h
  have e2 : 2 * M * h = M * (2 * h) := by ring
  have hMh : 2 * h ≤ M * (2 * h) := Nat.le_mul_of_pos_left _ hM
  have hlast : n - (n - 22 - M * (2 * h)) - 2 = 20 + M * (2 * h) := by omega
  refine ⟨{ n := n, h := h, L := L, K := 2 * M, J := J, s1 := n - 22 - M * (2 * h), s2 := 10, u := u
            C2 := OddCut n h M
            hn := hn2, hh := hh, hL := hL, hL2 := hL2, hK := by omega, hJ := hJ
            hs1 := by omega, hs2 := by omega
            hrows := by rw [e2]; omega
            hu8 := u1, hu12 := u2, hu6 := u3, hJW := hJW, hJres := hJr
            c2_zero := Or.inl rfl, c2_8 := Or.inr (Or.inl rfl)
            c2_14 := Or.inr (Or.inr (Or.inr (Or.inr (Or.inr
              ⟨0, hM, 0, per_zero (by omega) hh2, by simp⟩))))
            c2_last := by rw [hlast]; unfold OddCut; omega
            c2_n := by unfold OddCut; omega
            c2_range := ?_
            c2_next := by
              rw [hlast]; exact oddCut_next (by omega) hh2 (by omega) hM
            c2_dead := ?_
            c2_bottom := by rw [e2]; unfold OddCut; omega }, rfl, rfl, rfl,
          by show n ≤ 2 * M * h + 28 + 2 * h; rw [e2]; omega, hJb⟩
  · rw [hlast]
    rintro x (h | h | h | h | h | ⟨i, hi, r, hr, e⟩)
    any_goals omega
    have := per_block (h := h) hi
    have := hr.lt
    omega
  · intro k hk
    obtain ⟨i, hi⟩ : ∃ i, k = 2 * i ∨ k = 2 * i + 1 := ⟨k / 2, by omega⟩
    rcases hi with rfl | rfl
    · left
      refine Or.inr (Or.inr (Or.inr (Or.inr (Or.inr
        ⟨i, by omega, 0, per_zero (by omega) hh2, ?_⟩))))
      rw [show 2 * i * h = i * (2 * h) by ring]; omega
    · right; right; right
      refine Or.inr (Or.inr (Or.inr (Or.inr (Or.inr
        ⟨i, by omega, 2 * h - 6, Or.inr (Or.inr (by omega)), ?_⟩))))
      rw [show (2 * i + 1) * h = i * (2 * h) + h by ring]; omega

/-- A moldura existe para todo n par ≥ 46 + 2h + 2L. -/
theorem exists_frame (n h L : ℕ) (hh : 6 ≤ h) (hL : 6 ≤ L) (hL2 : L % 2 = 0) (hn2 : n % 2 = 0)
    (hn : 46 + 2 * h + 2 * L ≤ n) :
    ∃ F : Frame, F.n = n ∧ F.h = h ∧ F.L = L ∧ n ≤ F.K * h + 28 + 2 * h ∧
      n ≤ F.J * L + 46 + 2 * L := by
  rcases Nat.mod_two_eq_zero_or_one h with h2 | h2
  · exact exists_frame_even n h L hh h2 hL hL2 hn2 (by omega) (by omega)
  · exact exists_frame_odd n h L hh h2 hL hL2 hn2 (by omega) (by omega)

end KnightTour.TeoremaB
