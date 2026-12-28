/-
  TeoremaB/Teorema.lean — Teorema B: o limite de N(n)^{1/n²} sobre n par existe e é igual a
  sup_{h,L ≥ 6} N(h×L)^{1/(hL)} e a sup_{m ≥ 6 par} N(m)^{1/m²}.
-/
import KnightTour.TeoremaB.Colagem
import KnightTour.TeoremaB.Conexidade
import KnightTour.TeoremaB.Particao
import KnightTour.TeoremaB.Enchimento
import KnightTour.TeoremaB.Contagem
import KnightTour.TeoremaB.Parametros
import KnightTour.TeoremaB.Limite

namespace KnightTour.TeoremaB

open KnightTour.Gluing Filter Topology

/-- A conexidade em termos do conjunto finito `tiles`. -/
theorem Frame.linked (F : Frame) :
    ∀ P ∈ F.tiles, ∀ Q ∈ F.tiles, Relation.ReflTransGen (Linked F.tiles) P Q := by
  intro P hP Q hQ
  refine Relation.ReflTransGen.mono ?_
    (F.connected P Q ((F.mem_tiles P).1 hP) ((F.mem_tiles Q).1 hQ))
  rintro A B ⟨hA, hB, hAB⟩
  exact ⟨(F.mem_tiles A).2 hA, (F.mem_tiles B).2 hB, hAB⟩

/-- **Cota da moldura** para um `Frame`: `N(h×L)^{KJ} ≤ N(n×n)`. -/
theorem Frame.bound (F : Frame) : Nham F.h F.L ^ (F.K * F.J) ≤ Nham F.n F.n :=
  (F.prod_ge filler_exists).trans
    (tiling_bound (by have := F.hJW; omega) F.isTiling F.linked)

/-- **Teorema da moldura**: para h ≥ 6, L ≥ 6 par e todo n par ≥ 46 + 2h + 2L,
    `N(n) ≥ N(h×L)^e` com `e·hL ≥ (n − 28 − 2h)(n − 46 − 2L)`. -/
theorem frame_bound (h L n : ℕ) (hh : 6 ≤ h) (hL : 6 ≤ L) (hL2 : Even L) (hn2 : Even n)
    (hn : 46 + 2 * h + 2 * L ≤ n) :
    ∃ e : ℕ, Nham h L ^ e ≤ Nham n n ∧
      (n - (28 + 2 * h)) * (n - (46 + 2 * L)) ≤ e * (h * L) := by
  obtain ⟨F, rfl, rfl, rfl, hK, hJ⟩ :=
    exists_frame n h L hh hL (Nat.even_iff.1 hL2) (Nat.even_iff.1 hn2) hn
  refine ⟨F.K * F.J, F.bound, ?_⟩
  calc _ ≤ (F.K * F.h) * (F.J * F.L) := Nat.mul_le_mul (by omega) (by omega)
    _ = _ := by ring

theorem frame_eventually (h L : ℕ) (hh : 6 ≤ h) (hL : 6 ≤ L) (hL2 : Even L) {c : ℝ}
    (hc : c < rateOf Nham h L) : ∀ᶠ k : ℕ in atTop, c < rateOf Nham (2 * k) (2 * k) := by
  refine eventually_gt (a := 28 + 2 * h) (b := 46 + 2 * L) (by omega) (by omega) ?_ hc
  filter_upwards [eventually_ge_atTop (46 + 2 * h + 2 * L)] with k hk
  exact frame_bound h L (2 * k) hh hL hL2 (even_two_mul k) (by omega)

theorem rate_transpose (h w : ℕ) : rateOf Nham h w = rateOf Nham w h := by
  unfold rateOf; rw [nham_transpose h w, mul_comm]

/-- `N(h×w)^{1/(hw)}`, com `N(h×w) = Nham h w` o número de passeios fechados não orientados. -/
noncomputable def rate (h w : ℕ) : ℝ := (Nham h w : ℝ) ^ (1 / ((h : ℝ) * (w : ℝ)))

/-- **Teorema B.** As taxas `N(h×L)^{1/(hL)}`, h, L ≥ 6, são limitadas; `N(n)^{1/n²}` converge ao
    seu supremo quando n → ∞ par (`n = 2k`); e o supremo é o mesmo sobre quadrados pares. -/
theorem teoremaB :
    BddAbove (Set.range fun p : Rect6 => rate p.1.1 p.1.2) ∧
    Tendsto (fun k : ℕ => rate (2 * k) (2 * k)) atTop (𝓝 (⨆ p : Rect6, rate p.1.1 p.1.2)) ∧
    (⨆ p : Rect6, rate p.1.1 p.1.2) = ⨆ m : Even6, rate m.1 m.1 := by
  refine limit_of_bounds Nham ?_ ?_
  · obtain ⟨C, -, hC⟩ := nham_le
    exact ⟨C, hC⟩
  · intro h L hh hL c hc
    rcases Nat.even_or_odd L with hL2 | hL2
    · exact frame_eventually h L hh hL hL2 hc
    rcases Nat.even_or_odd h with hh2 | hh2
    · rw [rate_transpose] at hc
      exact frame_eventually L h hL hh hh2 hc
    · -- h e L ímpares: N(h×L) = 0
      refine Eventually.of_forall fun k => lt_of_lt_of_le hc ?_
      have : rateOf Nham h L = 0 := by
        unfold rateOf
        rw [nham_odd h L hh2 hL2, Nat.cast_zero, Real.zero_rpow]
        have : (0 : ℝ) < (h : ℝ) * L := by
          have h1 : 0 < h := by omega
          have h2 : 0 < L := by omega
          positivity
        positivity
      rw [this]; exact rateOf_nonneg _ _ _

end KnightTour.TeoremaB
