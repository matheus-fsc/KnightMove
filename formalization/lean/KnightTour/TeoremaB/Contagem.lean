/-
  TeoremaB/Contagem.lean — fatos gerais sobre `Nham`.

  `nham_transpose`: N(h × w) = N(w × h).
  `nham_odd`: com h e w ímpares não há ciclo (o grafo é bipartido por r + c).
  `nham_le`: N(h × w) ≤ C^(h·w), com C = 2^25 (cota grosseira, suficiente para
  que o supremo da nota seja finito).
-/
import KnightTour.TeoremaB.Defs

namespace KnightTour.TeoremaB

open KnightTour.Gluing Finset

/-! ### Transposição -/

theorem nham_le_transpose (h w : ℕ) : Nham h w ≤ Nham w h := by
  have key := card_le_of_embedding (G' := board h w) (G := board w h)
    (Equiv.prodComm (Fin h) (Fin w)).toEmbedding
    (fun u v huv => by
      simp only [board, KMove, Equiv.coe_toEmbedding, Equiv.prodComm_apply, Prod.fst_swap,
        Prod.snd_swap] at *
      omega)
    Set.univ Set.univ (Set.image_univ_of_surjective (Equiv.prodComm _ _).surjective)
    (fun _ => True) (fun _ => True) (fun _ _ => trivial)
  simpa only [and_true] using key

theorem nham_transpose (h w : ℕ) : Nham h w = Nham w h :=
  le_antisymm (nham_le_transpose h w) (nham_le_transpose w h)

/-! ### Lados ímpares -/

/-- Se cada aresta tem exatamente uma ponta em `K`, a soma dos graus em `K` é `#F`. -/
theorem sum_deg_eq_card {V : Type*} [DecidableEq V] (F : Finset (Sym2 V)) (K : Finset V)
    (hK : ∀ x y, s(x, y) ∈ F → (x ∈ K ↔ y ∉ K)) : ∑ x ∈ K, deg F x = F.card := by
  simp_rw [deg_eq_sum]
  rw [sum_comm, card_eq_sum_ones]
  refine sum_congr rfl fun e he => ?_
  induction e using Sym2.ind with
  | h u v =>
    have huv := hK u v he
    rw [← card_filter, card_eq_one]
    by_cases hu : u ∈ K
    · refine ⟨u, ?_⟩
      ext z
      simp only [mem_filter, Sym2.mem_iff, mem_singleton]
      constructor
      · rintro ⟨hz, rfl | rfl⟩
        · rfl
        · exact absurd hz (huv.mp hu)
      · rintro rfl; exact ⟨hu, Or.inl rfl⟩
    · refine ⟨v, ?_⟩
      have hv : v ∈ K := by by_contra h; exact hu (huv.mpr h)
      ext z
      simp only [mem_filter, Sym2.mem_iff, mem_singleton]
      constructor
      · rintro ⟨hz, rfl | rfl⟩
        · exact absurd hz hu
        · rfl
      · rintro rfl; exact ⟨hv, Or.inr rfl⟩

theorem nham_odd (h w : ℕ) (hh : Odd h) (hw : Odd w) : Nham h w = 0 := by
  unfold Nham
  rw [Nat.card_eq_zero]
  refine Or.inl ⟨?_⟩
  rintro ⟨F, hg, -, hd, -⟩
  let K : Finset (Fin h × Fin w) := univ.filter fun x => (x.1.val + x.2.val) % 2 = 0
  have hadj : ∀ x y, s(x, y) ∈ F → (x ∈ K ↔ y ∉ K) := by
    intro x y hxy
    have : (board h w).Adj x y := hg _ hxy
    simp only [board, KMove, nd] at this
    simp only [K, mem_filter, mem_univ, true_and]
    omega
  have h1 := sum_deg_eq_card F K hadj
  have h2 := sum_deg_eq_card F Kᶜ (fun x y hxy => by
    have := hadj x y hxy
    simp only [mem_compl]; tauto)
  rw [sum_congr rfl fun x _ => hd x (Set.mem_univ x), sum_const, smul_eq_mul] at h1 h2
  have h3 : K.card + Kᶜ.card = h * w := by
    rw [card_add_card_compl]; simp
  have h4 := Nat.odd_iff.mp (hh.mul hw)
  omega

/-! ### Cota superior exponencial -/

/-- Um ciclo é determinado pelo conjunto de deslocamentos usados em cada casa. -/
theorem nham_le_pow (h w : ℕ) : Nham h w ≤ (2 ^ 25) ^ (h * w) := by
  classical
  let code : {F : Finset (Sym2 (Fin h × Fin w)) // IsHamOn (board h w) Set.univ F} →
      (Fin h × Fin w → Finset (Fin 5 × Fin 5)) := fun F x =>
    univ.filter fun d => ∃ y : Fin h × Fin w, s(x, y) ∈ F.1 ∧
      y.1.val + 2 = x.1.val + d.1.val ∧ y.2.val + 2 = x.2.val + d.2.val
  have hsub : ∀ F F', code F = code F' → F.1 ⊆ F'.1 := by
    intro F F' hc e he
    induction e using Sym2.ind with
    | h x y =>
      have hadj : (board h w).Adj x y := F.2.1 _ he
      simp only [board, KMove, nd] at hadj
      have hm : ((⟨y.1.val + 2 - x.1.val, by omega⟩, ⟨y.2.val + 2 - x.2.val, by omega⟩) :
          Fin 5 × Fin 5) ∈ code F x := by
        simp only [code, mem_filter, mem_univ, true_and]
        exact ⟨y, he, by omega, by omega⟩
      rw [hc] at hm
      simp only [code, mem_filter, mem_univ, true_and] at hm
      obtain ⟨z, hz, h1, h2⟩ := hm
      have : z = y := Prod.ext (Fin.ext (by omega)) (Fin.ext (by omega))
      rwa [this] at hz
  have hinj : Function.Injective code := fun F F' hc =>
    Subtype.ext (Subset.antisymm (hsub F F' hc) (hsub F' F hc.symm))
  refine (Nat.card_le_card_of_injective code hinj).trans (le_of_eq ?_)
  rw [Nat.card_fun, Nat.card_eq_fintype_card, Nat.card_eq_fintype_card, Fintype.card_finset]
  simp only [Fintype.card_prod, Fintype.card_fin]

theorem nham_le : ∃ C : ℕ, 1 ≤ C ∧ ∀ h w : ℕ, Nham h w ≤ C ^ (h * w) :=
  ⟨2 ^ 25, Nat.one_le_two_pow, nham_le_pow⟩

end KnightTour.TeoremaB
