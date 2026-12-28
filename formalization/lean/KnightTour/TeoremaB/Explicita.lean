/-
  TeoremaB/Explicita.lean — cotas explícitas para todo n par, a partir de `frame_bound` e `teoremaB`.
  Os valores numéricos (D(7×60) e a cota superior de c) entram como hipóteses.
-/
import KnightTour.TeoremaB.Teorema

namespace KnightTour.TeoremaB

open KnightTour.Gluing Filter Topology

/-- `D(h×2l) ≤ N(h×2l)`: exigir as portas só diminui a contagem. -/
theorem dblockH_le_nham (H l : ℕ) (hH : 6 ≤ H) (hl : 3 ≤ l) :
    DblockH H l hH hl ≤ Nham H (2 * l) := by
  unfold DblockH Nham
  exact Nat.card_le_card_of_injective (fun F => ⟨F.1, F.2.1⟩)
    fun _ _ h => Subtype.ext (Subtype.mk.inj h)

/-- Se `N(h×L) ≥ x^{hL}`, então `N(n) ≥ x^{(n−28−2h)(n−46−2L)}` para todo n par ≥ 46+2h+2L. -/
theorem cota_explicita {h L n : ℕ} {x : ℝ} (hh : 6 ≤ h) (hL : 6 ≤ L) (hL2 : Even L)
    (hn2 : Even n) (hn : 46 + 2 * h + 2 * L ≤ n) (hx : 1 ≤ x)
    (hD : x ^ (h * L) ≤ (Nham h L : ℝ)) :
    x ^ ((n - (28 + 2 * h)) * (n - (46 + 2 * L))) ≤ (Nham n n : ℝ) := by
  obtain ⟨e, he, hc⟩ := frame_bound h L n hh hL hL2 hn2 hn
  calc x ^ ((n - (28 + 2 * h)) * (n - (46 + 2 * L)))
      ≤ x ^ (h * L * e) := pow_le_pow_right₀ hx (by rw [mul_comm (h * L)]; exact hc)
    _ = (x ^ (h * L)) ^ e := pow_mul _ _ _
    _ ≤ (Nham h L : ℝ) ^ e := pow_le_pow_left₀ (by positivity) hD e
    _ ≤ (Nham n n : ℝ) := by exact_mod_cast he

/-- Dado `D(7×60) ≥ 2,001846^420`: `N(n) ≥ 2,001846^{(n−42)(n−166)}` para todo n par ≥ 180. -/
theorem cota_explicita_7_60
    (hD : (2.001846 : ℝ) ^ 420 ≤ (DblockH 7 30 (by norm_num) (by norm_num) : ℝ))
    {n : ℕ} (hn2 : Even n) (hn : 180 ≤ n) :
    (2.001846 : ℝ) ^ ((n - 42) * (n - 166)) ≤ (Nham n n : ℝ) :=
  cota_explicita (h := 7) (L := 60) (by norm_num) (by norm_num) (by decide) hn2 (by omega)
    (by norm_num)
    (hD.trans (by exact_mod_cast dblockH_le_nham 7 30 (by norm_num) (by norm_num)))

/-- `N(n) ≤ c^{n²}` para todo n ≥ 6 (n ímpar: N(n) = 0), com `c` o supremo sobre os quadrados pares do
    `teoremaB` (parte 3). Sem outra hipótese: cada `N(n)^{1/n²}` é um termo do supremo sobre `Rect6`,
    que é igual a `c`. -/
theorem cota_superior_sup {n : ℕ} (hn : 6 ≤ n) :
    (Nham n n : ℝ) ≤ (⨆ m : Even6, rate m.1 m.1) ^ (n ^ 2) := by
  have h1 : rate n n ≤ ⨆ m : Even6, rate m.1 m.1 :=
    (le_ciSup teoremaB.1 ⟨(n, n), hn, hn⟩).trans_eq teoremaB.2.2
  have h0 : (0 : ℝ) ≤ rate n n := Real.rpow_nonneg (Nat.cast_nonneg _) _
  have h2 : (Nham n n : ℝ) = rate n n ^ (n ^ 2) := by
    have hn0 : (n : ℝ) ≠ 0 := by positivity
    unfold rate
    rw [← Real.rpow_natCast, ← Real.rpow_mul (Nat.cast_nonneg _)]
    have : 1 / ((n : ℝ) * n) * ((n ^ 2 : ℕ) : ℝ) = 1 := by push_cast; field_simp; ring
    rw [this, Real.rpow_one]
  rw [h2]; exact pow_le_pow_left₀ h0 h1 _

/-- Se o supremo `c` do `teoremaB` é ≤ C, então `N(n) ≤ C^{n²}` para todo n ≥ 6. -/
theorem cota_superior_explicita {C : ℝ} (hC : (⨆ m : Even6, rate m.1 m.1) ≤ C)
    {n : ℕ} (hn : 6 ≤ n) : (Nham n n : ℝ) ≤ C ^ (n ^ 2) :=
  (cota_superior_sup hn).trans
    (pow_le_pow_left₀ (Real.iSup_nonneg fun _ => Real.rpow_nonneg (Nat.cast_nonneg _) _) hC _)

/-- O limite de `N(n)^{1/n²}` (n par) é o supremo sobre os quadrados pares: é assim que uma cota
    do limite (Teorema C) dá a hipótese de `cota_superior_explicita`. -/
theorem limite_eq_sup {c : ℝ}
    (hc : Tendsto (fun k : ℕ => rate (2 * k) (2 * k)) atTop (𝓝 c)) :
    c = ⨆ m : Even6, rate m.1 m.1 :=
  (tendsto_nhds_unique hc teoremaB.2.1).trans teoremaB.2.2

end KnightTour.TeoremaB
