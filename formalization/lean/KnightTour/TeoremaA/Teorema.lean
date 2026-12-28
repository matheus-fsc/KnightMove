import KnightTour.TeoremaA.Passo
import KnightTour.TeoremaA.Fecho
namespace KnightTour.TeoremaA
open KnightTour.Gluing KnightTour.TeoremaB Filter Topology

/-- Crescimento: em `k` passos duplos, `P^k · x ≤ X · Q^k · v`, se `x ≤ X`. -/
theorem cresce_iter {h a b P Q X : ℕ} (K : Certificado h a b P Q) (hX : ∀ s, K.x s ≤ X) (k : ℕ) :
    ∀ s, P ^ k * K.x s ≤ X * Q ^ k * v h (a + 2 * k) s := by
  induction k with
  | zero =>
    intro s
    rcases Nat.eq_zero_or_pos (K.x s) with h0 | h0
    · simp [h0]
    · have h1 : 1 ≤ v h (a + 2 * 0) s := K.alcanca s h0.ne'
      calc P ^ 0 * K.x s = K.x s * 1 := by simp
        _ ≤ X * v h (a + 2 * 0) s := Nat.mul_le_mul (hX s) h1
        _ = _ := by simp
  | succ k ih =>
    intro t
    have hT : ∑ u, (∑ s, v h (a + 2 * k) s * T s u) * T u t ≤ v h (a + 2 * (k + 1)) t :=
      (Finset.sum_le_sum fun u _ => Nat.mul_le_mul_right _ (v_passo h (a + 2 * k) u)).trans
        (v_passo h (a + 2 * k + 1) t)
    calc P ^ (k + 1) * K.x t = P ^ k * (P * K.x t) := by ring
      _ ≤ P ^ k * (Q * ∑ u, (∑ s, K.x s * T s u) * T u t) := Nat.mul_le_mul_left _ (K.cresce t)
      _ = Q * ∑ u, (∑ s, (P ^ k * K.x s) * T s u) * T u t := by
          simp only [Finset.mul_sum, Finset.sum_mul]
          exact Finset.sum_congr rfl fun u _ => Finset.sum_congr rfl fun s _ => by ring
      _ ≤ Q * ∑ u, (∑ s, (X * Q ^ k * v h (a + 2 * k) s) * T s u) * T u t :=
          Nat.mul_le_mul_left _ (Finset.sum_le_sum fun u _ => Nat.mul_le_mul_right _
            (Finset.sum_le_sum fun s _ => Nat.mul_le_mul_right _ (ih s)))
      _ = X * Q ^ (k + 1) * ∑ u, (∑ s, v h (a + 2 * k) s * T s u) * T u t := by
          simp only [Finset.mul_sum, Finset.sum_mul]
          exact Finset.sum_congr rfl fun u _ => Finset.sum_congr rfl fun s _ => by ring
      _ ≤ _ := Nat.mul_le_mul_left _ hT

/-- `1/(h(d+2k)) → 0`. -/
theorem lim_inv {h d : ℝ} (hh : 0 < h) :
    Tendsto (fun k : ℕ => 1 / (h * (d + 2 * (k : ℝ)))) atTop (𝓝 0) := by
  refine Tendsto.div_atTop tendsto_const_nhds (Tendsto.const_mul_atTop hh ?_)
  exact tendsto_atTop_add_const_left _ _
    (Tendsto.const_mul_atTop two_pos tendsto_natCast_atTop_atTop)

/-- `k/(h(d+2k)) → 1/(2h)`. -/
theorem lim_frac {h d : ℝ} (hh : 0 < h) (hd : 0 < d) :
    Tendsto (fun k : ℕ => (k : ℝ) * (1 / (h * (d + 2 * (k : ℝ))))) atTop (𝓝 (1 / (2 * h))) := by
  have h1 := (tendsto_const_nhds (x := 1 / (2 * h))).sub ((lim_inv (d := d) hh).const_mul (d / 2))
  rw [mul_zero, sub_zero] at h1
  refine h1.congr fun k => ?_
  have : 0 < d + 2 * (k : ℝ) := by positivity
  field_simp
  ring

/-- Um certificado para a faixa de altura h ≥ 6 dá μ^{1/(2h)} ≤ sup, com μ = P/Q. -/
theorem cota_faixa {h a b P Q : ℕ} (hh : 6 ≤ h) (hQ : 0 < Q) (hab : 4 ≤ a + b)
    (K : Certificado h a b P Q) :
    ((P : ℝ) / Q) ^ (1 / (2 * (h : ℝ))) ≤ ⨆ p : Rect6, rate p.1.1 p.1.2 := by
  haveI : Nonempty Rect6 := ⟨⟨(6, 6), by simp⟩⟩
  have hh0 : (0 : ℝ) < h := by exact_mod_cast (by omega : 0 < h)
  have hQ0 : (0 : ℝ) < Q := by exact_mod_cast hQ
  rcases Nat.eq_zero_or_pos P with rfl | hP
  · rw [Nat.cast_zero, zero_div, Real.zero_rpow (by positivity)]
    exact Real.iSup_nonneg fun p => rateOf_nonneg _ _ _
  have hP0 : (0 : ℝ) < P := by exact_mod_cast hP
  obtain ⟨X, hX1, hX⟩ : ∃ X : ℕ, 0 < X ∧ ∀ s, K.x s ≤ X :=
    ⟨∑ s, K.x s + 1, by omega, fun s =>
      (Finset.single_le_sum (fun _ _ => Nat.zero_le _) (Finset.mem_univ s)).trans (Nat.le_succ _)⟩
  have hX0 : (0 : ℝ) < X := by exact_mod_cast hX1
  have hr : (0 : ℝ) < (P : ℝ) / Q := by positivity
  have hd : (0 : ℝ) < (a : ℝ) + b + 2 := by positivity
  -- o lado esquerdo tende a μ^{1/(2h)}
  have hlim := (((Real.continuousAt_const_rpow hr.ne').tendsto).comp (lim_frac hh0 hd)).mul
    (((Real.continuousAt_const_rpow (inv_pos.2 hX0).ne').tendsto).comp
      (lim_inv (d := (a : ℝ) + b + 2) hh0))
  rw [Real.rpow_zero, mul_one] at hlim
  refine le_of_tendsto' hlim fun k => ?_
  -- cota para cada k
  have hN : P ^ k ≤ X * Q ^ k * Nham h (a + 2 * k + 2 + b) :=
    calc P ^ k ≤ P ^ k * K.x K.s₀ := Nat.le_mul_of_pos_right _ (Nat.pos_of_ne_zero K.s₀_pos)
      _ ≤ _ := cresce_iter K hX k K.s₀
      _ ≤ _ := Nat.mul_le_mul_left _ (v_fecha (by omega) _ b K.s₀ K.C K.fecha)
  have hN' : ((P : ℝ) / Q) ^ k * (X : ℝ)⁻¹ ≤ Nham h (a + 2 * k + 2 + b) := by
    have h1 : (P : ℝ) ^ k ≤ X * Q ^ k * Nham h (a + 2 * k + 2 + b) := by exact_mod_cast hN
    rw [div_pow, ← div_eq_mul_inv, div_div, div_le_iff₀ (by positivity)]
    linarith
  refine le_trans ?_ (le_ciSup teoremaB.1 ⟨(h, a + 2 * k + 2 + b), hh, by omega⟩)
  have hw : ((a + 2 * k + 2 + b : ℕ) : ℝ) = (a : ℝ) + b + 2 + 2 * k := by push_cast; ring
  simp only [Function.comp_apply, rate, hw]
  rw [Real.rpow_mul hr.le, Real.rpow_natCast, ← Real.mul_rpow (by positivity) (by positivity)]
  exact Real.rpow_le_rpow (by positivity) hN' (by positivity)

/-- A mesma cota para o limite: todo limite de N(n)^{1/n²} (n par) é ≥ μ^{1/(2h)}. -/
theorem cota_faixa_limite {h a b P Q : ℕ} (hh : 6 ≤ h) (hQ : 0 < Q) (hab : 4 ≤ a + b)
    (K : Certificado h a b P Q) {c : ℝ}
    (hc : Tendsto (fun k : ℕ => rate (2 * k) (2 * k)) atTop (𝓝 c)) :
    ((P : ℝ) / Q) ^ (1 / (2 * (h : ℝ))) ≤ c := by
  rw [tendsto_nhds_unique hc teoremaB.2.1]
  exact cota_faixa hh hQ hab K

/-- Teorema A: um certificado de altura 7 com μ = 32158956904/10⁶ dá c ≥ 2,098698. -/
theorem teoremaA {a b : ℕ} (hab : 4 ≤ a + b) (K : Certificado 7 a b 32158956904 1000000) :
    (2.098698 : ℝ) ≤ ⨆ p : Rect6, rate p.1.1 p.1.2 := by
  refine le_trans ?_ (cota_faixa (by norm_num) (by norm_num) hab K)
  have h1 : (2.098698 : ℝ) = ((2.098698 : ℝ) ^ (14 : ℕ)) ^ (1 / (2 * ((7 : ℕ) : ℝ))) := by
    rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]
    norm_num
  rw [h1]
  exact Real.rpow_le_rpow (by positivity) (by norm_num) (by positivity)
end KnightTour.TeoremaA
