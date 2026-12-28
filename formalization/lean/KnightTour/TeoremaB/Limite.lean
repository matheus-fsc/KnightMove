/-
  TeoremaB/Limite.lean — a parte analítica (passo tipo Fekete), para uma contagem abstrata
  `N : ℕ → ℕ → ℕ`. Nada aqui fala do cavalo.
-/
import Mathlib.Analysis.SpecialFunctions.Pow.Continuity
import Mathlib.Topology.Order.Basic
import Mathlib.Tactic

namespace KnightTour.TeoremaB

open Filter Topology

/-- `N(h×w)^{1/(hw)}`. -/
noncomputable def rateOf (N : ℕ → ℕ → ℕ) (h w : ℕ) : ℝ :=
  (N h w : ℝ) ^ (1 / ((h : ℝ) * (w : ℝ)))

theorem rateOf_nonneg (N : ℕ → ℕ → ℕ) (h w : ℕ) : 0 ≤ rateOf N h w :=
  Real.rpow_nonneg (Nat.cast_nonneg _) _

/-- Cota superior uniforme das taxas. -/
theorem rateOf_le {N : ℕ → ℕ → ℕ} {C : ℕ} {h w : ℕ} (hh : 0 < h) (hw : 0 < w)
    (hN : N h w ≤ C ^ (h * w)) : rateOf N h w ≤ C := by
  have hp : (0 : ℝ) < (h : ℝ) * w := by positivity
  have h1 : (N h w : ℝ) ≤ (C : ℝ) ^ ((h : ℝ) * w) := by
    rw [← Nat.cast_mul, Real.rpow_natCast]; exact_mod_cast hN
  calc rateOf N h w ≤ ((C : ℝ) ^ ((h : ℝ) * w)) ^ (1 / ((h : ℝ) * w)) :=
        Real.rpow_le_rpow (Nat.cast_nonneg _) h1 (by positivity)
    _ = C := by
        rw [← Real.rpow_mul (Nat.cast_nonneg _), mul_one_div_cancel hp.ne', Real.rpow_one]

/-- A fração de casas dentro dos blocos tende a 1. -/
theorem tendsto_frac (a b : ℝ) :
    Tendsto (fun k : ℕ => (1 - a / ((2 * k : ℕ) : ℝ)) * (1 - b / ((2 * k : ℕ) : ℝ))) atTop (𝓝 1) := by
  have h2 : Tendsto (fun k : ℕ => ((2 * k : ℕ) : ℝ)) atTop atTop :=
    tendsto_natCast_atTop_atTop.comp (tendsto_atTop_mono (fun k => (by omega : k ≤ 2 * k)) tendsto_id)
  have ha : ∀ c : ℝ, Tendsto (fun k : ℕ => 1 - c / ((2 * k : ℕ) : ℝ)) atTop (𝓝 1) := by
    intro c
    simpa using (tendsto_const_nhds (x := (1 : ℝ))).sub (h2.const_div_atTop c)
  simpa using (ha a).mul (ha b)

/-- Se N(n) ≥ N(h×L)^e com e·hL ≥ (n−a)(n−b), as taxas dos quadrados pares ficam, a partir de
    certo ponto, acima de qualquer valor menor que a taxa de h×L. -/
theorem eventually_gt {N : ℕ → ℕ → ℕ} {h L a b : ℕ} (hh : 0 < h) (hL : 0 < L)
    (hb : ∀ᶠ k : ℕ in atTop, ∃ e : ℕ, N h L ^ e ≤ N (2 * k) (2 * k) ∧
      (2 * k - a) * (2 * k - b) ≤ e * (h * L)) {c : ℝ} (hc : c < rateOf N h L) :
    ∀ᶠ k : ℕ in atTop, c < rateOf N (2 * k) (2 * k) := by
  have hp : (0 : ℝ) < (h : ℝ) * L := by positivity
  rcases Nat.eq_zero_or_pos (N h L) with h0 | h0
  · refine Eventually.of_forall fun k => lt_of_lt_of_le hc ?_
    have : rateOf N h L = 0 := by
      unfold rateOf; rw [h0, Nat.cast_zero, Real.zero_rpow (by positivity)]
    rw [this]; exact rateOf_nonneg _ _ _
  have hD : (1 : ℝ) ≤ N h L := by exact_mod_cast h0
  have hD0 : (0 : ℝ) < N h L := by linarith
  have hlim : Tendsto (fun k : ℕ => (N h L : ℝ) ^
      ((1 - (a : ℝ) / ((2 * k : ℕ) : ℝ)) * (1 - (b : ℝ) / ((2 * k : ℕ) : ℝ)) * (1 / ((h : ℝ) * L))))
      atTop (𝓝 (rateOf N h L)) := by
    have := ((tendsto_frac a b).mul_const (1 / ((h : ℝ) * L)))
    rw [one_mul] at this
    exact ((Real.continuousAt_const_rpow hD0.ne').tendsto).comp this
  filter_upwards [hlim.eventually (lt_mem_nhds hc), hb, eventually_ge_atTop (a + b + 1)]
    with k hk ⟨e, he, hcount⟩ hkab
  refine lt_of_lt_of_le hk ?_
  have hn : (0 : ℝ) < ((2 * k : ℕ) : ℝ) := by exact_mod_cast (by omega : 0 < 2 * k)
  have hcount' : (((2 * k : ℕ) : ℝ) - a) * (((2 * k : ℕ) : ℝ) - b) ≤ e * ((h : ℝ) * L) := by
    have := (Nat.cast_le (α := ℝ)).mpr hcount
    rw [Nat.cast_mul, Nat.cast_sub (by omega), Nat.cast_sub (by omega)] at this
    push_cast at this ⊢; exact this
  set x : ℝ := ((2 * k : ℕ) : ℝ)
  have hexp : (1 - (a : ℝ) / x) * (1 - (b : ℝ) / x) * (1 / ((h : ℝ) * L)) ≤ e * (1 / (x * x)) := by
    have e1 : (1 - (a : ℝ) / x) * (1 - (b : ℝ) / x) * (1 / ((h : ℝ) * L))
        = ((x - a) * (x - b)) / ((x * x) * ((h : ℝ) * L)) := by field_simp
    have e2 : (e : ℝ) * (1 / (x * x)) = (e * ((h : ℝ) * L)) / ((x * x) * ((h : ℝ) * L)) := by
      field_simp; ring
    rw [e1, e2]
    exact div_le_div_of_nonneg_right hcount' (by positivity)
  calc _ ≤ (N h L : ℝ) ^ ((e : ℝ) * (1 / (x * x))) := Real.rpow_le_rpow_of_exponent_le hD hexp
    _ = ((N h L : ℝ) ^ e) ^ (1 / (x * x)) := by
        rw [Real.rpow_mul hD0.le, Real.rpow_natCast]
    _ ≤ rateOf N (2 * k) (2 * k) := by
        unfold rateOf
        exact Real.rpow_le_rpow (by positivity) (by exact_mod_cast he) (by positivity)

/-- Retângulos com lados ≥ 6. -/
abbrev Rect6 := {p : ℕ × ℕ // 6 ≤ p.1 ∧ 6 ≤ p.2}
/-- Lados pares ≥ 6. -/
abbrev Even6 := {m : ℕ // 6 ≤ m ∧ Even m}

/-- O passo "supremo ⇒ limite". -/
theorem limit_of_bounds (N : ℕ → ℕ → ℕ) (hup : ∃ C : ℕ, ∀ h w, N h w ≤ C ^ (h * w))
    (hlow : ∀ h L, 6 ≤ h → 6 ≤ L → ∀ c < rateOf N h L,
      ∀ᶠ k : ℕ in atTop, c < rateOf N (2 * k) (2 * k)) :
    BddAbove (Set.range fun p : Rect6 => rateOf N p.1.1 p.1.2) ∧
    Tendsto (fun k : ℕ => rateOf N (2 * k) (2 * k)) atTop
      (𝓝 (⨆ p : Rect6, rateOf N p.1.1 p.1.2)) ∧
    (⨆ p : Rect6, rateOf N p.1.1 p.1.2) = ⨆ m : Even6, rateOf N m.1 m.1 := by
  obtain ⟨C, hC⟩ := hup
  haveI : Nonempty Rect6 := ⟨⟨(6, 6), by simp⟩⟩
  haveI : Nonempty Even6 := ⟨⟨6, le_rfl, by decide⟩⟩
  have hbdd : BddAbove (Set.range fun p : Rect6 => rateOf N p.1.1 p.1.2) := by
    refine ⟨C, ?_⟩
    rintro _ ⟨p, rfl⟩
    exact rateOf_le (by have := p.2.1; omega) (by have := p.2.2; omega) (hC _ _)
  have hbdd2 : BddAbove (Set.range fun m : Even6 => rateOf N m.1 m.1) := by
    refine ⟨C, ?_⟩
    rintro _ ⟨m, rfl⟩
    exact rateOf_le (by have := m.2.1; omega) (by have := m.2.1; omega) (hC _ _)
  have hlim : Tendsto (fun k : ℕ => rateOf N (2 * k) (2 * k)) atTop
      (𝓝 (⨆ p : Rect6, rateOf N p.1.1 p.1.2)) := by
    refine tendsto_order.2 ⟨fun c hc => ?_, fun c hc => ?_⟩
    · obtain ⟨p, hp⟩ := exists_lt_of_lt_ciSup hc
      exact hlow _ _ p.2.1 p.2.2 c hp
    · filter_upwards [eventually_ge_atTop 3] with k hk
      exact lt_of_le_of_lt
        (le_ciSup hbdd (⟨(2 * k, 2 * k), by simp; omega⟩ : Rect6)) hc
  refine ⟨hbdd, hlim, le_antisymm ?_ ?_⟩
  · refine le_of_tendsto hlim ?_
    filter_upwards [eventually_ge_atTop 3] with k hk
    exact le_ciSup hbdd2 (⟨2 * k, by omega, even_two_mul k⟩ : Even6)
  · exact ciSup_le fun m => le_ciSup hbdd (⟨(m.1, m.1), m.2.1, m.2.1⟩ : Rect6)

end KnightTour.TeoremaB
