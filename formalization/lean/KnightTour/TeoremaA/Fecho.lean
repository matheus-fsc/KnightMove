/-
  TeoremaA/Fecho.lean — fechar uma configuração parcial em um passeio fechado.

  F ↦ F ∪ (C transladado m colunas) é injetivo e dá um ciclo hamiltoniano do tabuleiro
  h × (m+2+b). A conexidade usa que toda componente da floresta F tem casa de grau ≠ 2.
-/
import KnightTour.TeoremaA.Defs

namespace KnightTour.TeoremaA

open KnightTour.Gluing

namespace Fecho

/-! ### Floresta finita: toda componente tem casa de grau ≠ 2 -/

section Folha

variable {V : Type*} [DecidableEq V]

/-- Versão de `reach_erase_of_even` sem `Fintype V`: basta as arestas ficarem em `S` finito. -/
theorem reach_erase_finito (S : Finset V) (E : Finset (Sym2 V)) (hE : ∀ e ∈ E, ¬ e.IsDiag)
    (hS : ∀ x y, s(x, y) ∈ E → x ∈ S) {u v : V} (he : s(u, v) ∈ E)
    (hev : ∀ x, Rch E u x → Even (deg E x)) : Rch (E.erase s(u, v)) u v := by
  classical
  by_contra hn
  set E' := E.erase s(u, v) with hE'def
  have hsub : E' ⊆ E := Finset.erase_subset _ _
  set K : Finset V := S.filter (fun x => Rch E' u x) with hKdef
  have huK : u ∈ K := Finset.mem_filter.mpr ⟨hS _ _ he, Rch.refl _ _⟩
  have hK : ∀ x y, s(x, y) ∈ E' → x ∈ K → y ∈ K := by
    intro x y hxy hx
    refine Finset.mem_filter.mpr ⟨hS y x ?_, (Finset.mem_filter.mp hx).2.trans (Rch.of_mem hxy)⟩
    rw [Sym2.eq_swap]; exact hsub hxy
  have h1 := even_sum_deg E' (fun e h => hE e (hsub h)) K hK
  have h2 : Even (∑ x ∈ K, deg E x) :=
    Finset.even_sum _ fun x hx => hev x (Rch.mono hsub (Finset.mem_filter.mp hx).2)
  have hsplit : ∑ x ∈ K, deg E x = ∑ x ∈ K, deg E' x + 1 := by
    have : ∀ x ∈ K, deg E x = deg E' x + if x = u then 1 else 0 := by
      intro x hx
      rw [deg_erase he x]
      congr 1
      have hxv : x ≠ v := by
        rintro rfl; exact hn (Finset.mem_filter.mp hx).2
      simp [Sym2.mem_iff, hxv]
    rw [Finset.sum_congr rfl this, Finset.sum_add_distrib, Finset.sum_ite_eq' K u, if_pos huK]
  rw [hsplit] at h2
  exact (Nat.not_even_iff_odd.mpr (Even.add_one h1)) h2

/-- Numa floresta finita, toda casa está ligada a uma casa de grau ≠ 2. -/
theorem existe_ponta (S : Finset V) (E : Finset (Sym2 V)) (hE : ∀ e ∈ E, ¬ e.IsDiag)
    (hS : ∀ x y, s(x, y) ∈ E → x ∈ S)
    (hac : (SimpleGraph.fromEdgeSet (E : Set (Sym2 V))).IsAcyclic) (u : V) :
    ∃ x, Rch E u x ∧ deg E x ≠ 2 := by
  by_contra hn
  push_neg at hn
  have hu := hn u (Rch.refl _ _)
  have hne : (E.filter (u ∈ ·)).Nonempty := by
    rw [← Finset.card_pos]; unfold deg at hu; omega
  obtain ⟨e, he⟩ := hne
  obtain ⟨he, hue⟩ := Finset.mem_filter.mp he
  obtain ⟨v, rfl⟩ := Sym2.mem_iff_exists.mp hue
  have hr := reach_erase_finito S E hE hS he (fun x hx => by rw [hn x hx]; exact even_two)
  have huv : u ≠ v := by simpa using hE _ he
  have hb := SimpleGraph.isAcyclic_iff_forall_edge_isBridge.mp hac
    (e := s(u, v)) (by simp [huv, he])
  rw [SimpleGraph.isBridge_iff] at hb
  refine hb.2 (SimpleGraph.Reachable.mono ?_ hr)
  intro x y hxy
  simp only [SimpleGraph.fromEdgeSet_adj, Finset.coe_erase, Set.mem_diff, Finset.mem_coe,
    Set.mem_singleton_iff] at hxy
  simp only [SimpleGraph.sdiff_adj, SimpleGraph.fromEdgeSet_adj, Finset.mem_coe,
    Set.mem_singleton_iff]
  exact ⟨⟨hxy.1.1, hxy.2⟩, fun h => hxy.1.2 h.1⟩

end Folha

/-! ### A união transladada, em ℕ × ℕ -/

/-- Translação de `m` colunas. -/
def desl (m : ℕ) : Casa ↪ Casa :=
  ⟨fun u => (u.1, m + u.2), by
    rintro ⟨a, b⟩ ⟨c, d⟩ h
    simp only [Prod.mk.injEq] at h ⊢
    omega⟩

theorem desl_apply (m : ℕ) (u : Casa) : desl m u = (u.1, m + u.2) := rfl

/-- `F` com `C` colado `m` colunas adiante. -/
def cola (m : ℕ) (F C : Arestas) : Arestas := F ∪ C.map (sym2Emb (desl m))

theorem kmove_ne {u v : Casa} (h : KMove u.1 u.2 v.1 v.2) : u ≠ v := by
  rintro rfl; unfold KMove nd at h; omega

theorem mem_desl {m : ℕ} {C : Arestas} {x y : Casa}
    (h : s(x, y) ∈ C.map (sym2Emb (desl m))) :
    ∃ u v, s(u, v) ∈ C ∧ x = desl m u ∧ y = desl m v := by
  obtain ⟨e, he, hxy⟩ := Finset.mem_map.mp h
  induction e using Sym2.ind with
  | h u v =>
    have hxy' : s(desl m u, desl m v) = s(x, y) := hxy
    rcases Sym2.eq_iff.mp hxy' with ⟨h1, h2⟩ | ⟨h1, h2⟩
    · exact ⟨u, v, he, h1.symm, h2.symm⟩
    · exact ⟨v, u, by rw [Sym2.eq_swap]; exact he, h2.symm, h1.symm⟩

section Cola

variable {h m b : ℕ} {s : Estado h} {F C : Arestas}

theorem cola_disj (hF : Config h (m + 2) F) (hC : Novas h b C) :
    Disjoint F (C.map (sym2Emb (desl m))) := by
  rw [Finset.disjoint_left]
  intro e he he'
  induction e using Sym2.ind with
  | h x y =>
    obtain ⟨u, v, huv, rfl, rfl⟩ := mem_desl he'
    have h1 := (hF.dom _ _ he).2
    have h2 := (hF.dom _ _ (by rw [Sym2.eq_swap]; exact he)).2
    have h3 := (hC _ _ huv).2.2.2
    simp only [desl_apply] at h1 h2
    omega

theorem cola_edge (hF : Config h (m + 2) F) (hC : Novas h b C) {x y : Casa}
    (hxy : s(x, y) ∈ cola m F C) :
    KMove x.1 x.2 y.1 y.2 ∧ x.1 < h ∧ x.2 < m + 2 + b := by
  rcases Finset.mem_union.mp hxy with he | he
  · have := hF.dom _ _ he
    exact ⟨hF.adj _ _ he, this.1, by omega⟩
  · obtain ⟨u, v, huv, rfl, rfl⟩ := mem_desl he
    obtain ⟨h1, h2, h3, -⟩ := hC _ _ huv
    simp only [desl_apply]
    refine ⟨?_, h2, by omega⟩
    unfold KMove nd at *; omega

/-- Grau em `F` nas colunas ≥ m = grau velho em coordenadas locais. -/
theorem deg_desl (hF : Config h (m + 2) F) (hs : TemEstado m F s) (u : Casa) :
    deg F (desl m u) = grauVelho s u := by
  unfold grauVelho
  split_ifs with hu
  · exact hs.1 (⟨u.1, hu.1⟩, ⟨u.2, hu.2⟩)
  · refine deg_eq_zero_of_not_mem (S := {x | x.1 < h ∧ x.2 < m + 2}) ?_ ?_
    · intro e he x hx
      obtain ⟨y, rfl⟩ := Sym2.mem_iff_exists.mp hx
      exact hF.dom _ _ he
    · simp only [Set.mem_setOf_eq, desl_apply]; omega

theorem cola_deg (hF : Config h (m + 2) F) (hs : TemEstado m F s) (hC : Fecha s b C)
    {x : Casa} (h1 : x.1 < h) (h2 : x.2 < m + 2 + b) : deg (cola m F C) x = 2 := by
  unfold cola
  rw [deg_union (cola_disj hF hC.1)]
  by_cases hx : x.2 < m
  · have h0 : deg (C.map (sym2Emb (desl m))) x = 0 := by
      refine deg_eq_zero_of_not_mem (S := {x | m ≤ x.2}) ?_ (by simpa using hx)
      intro e he y hy
      obtain ⟨z, rfl⟩ := Sym2.mem_iff_exists.mp hy
      obtain ⟨u, v, -, rfl, -⟩ := mem_desl he
      simp [desl_apply]
    rw [h0, hF.eq2 x.1 x.2 h1 (by omega)]
  · obtain ⟨u, rfl⟩ : ∃ u, x = desl m u :=
      ⟨(x.1, x.2 - m), Prod.ext rfl (by simp only [desl_apply]; omega)⟩
    rw [deg_map, deg_desl hF hs]
    simp only [desl_apply] at h1 h2
    exact hC.2.1 u.1 u.2 h1 (by omega)

/-- Caminhos do grafo contraído viram caminhos na união. -/
theorem rch_contrai (hs : TemEstado m F s) {u v : Casa} (huv : Rch (contrai s C) u v) :
    Rch (cola m F C) (desl m u) (desl m v) := by
  refine Rch.of_edges ?_ (Rch.map (desl m) huv)
  intro x y hxy
  obtain ⟨u, v, he, rfl, rfl⟩ := mem_desl hxy
  rcases Finset.mem_union.mp he with he | he
  · obtain ⟨p, hp, hpe⟩ := Finset.mem_image.mp he
    induction p using Sym2.ind with
    | h x y =>
      have hr : Rch (cola m F C) (pos m x) (pos m y) :=
        Rch.mono Finset.subset_union_left ((hs.2 x y).mp hp).2.2.2
      have e : ∀ z : Fin h × Fin 2, desl m (pos 0 z) = pos m z := fun z => by
        simp [desl_apply, pos]
      have hpe' : s(pos 0 x, pos 0 y) = s(u, v) := hpe
      rcases Sym2.eq_iff.mp hpe' with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
      · rw [e, e]; exact hr
      · rw [e, e]; exact hr.symm
  · exact Rch.of_mem (Finset.mem_union_right _
      (Finset.mem_map.mpr ⟨s(u, v), he, rfl⟩))

/-- Toda casa está ligada a uma casa local de grau velho ≠ 2. -/
theorem liga_ponta (hF : Config h (m + 2) F) (hs : TemEstado m F s)
    {x : Casa} (h1 : x.1 < h) (h2 : x.2 < m + 2 + b) :
    ∃ u : Casa, u.1 < h ∧ u.2 < 2 + b ∧ grauVelho s u ≠ 2 ∧
      Rch (cola m F C) x (desl m u) := by
  by_cases hx : x.2 < m + 2
  · obtain ⟨y, hr, hy⟩ := existe_ponta (Finset.range h ×ˢ Finset.range (m + 2)) F
      (fun e he => by
        induction e using Sym2.ind with
        | h u v => simpa using kmove_ne (hF.adj _ _ he))
      (fun u v he => by simpa using hF.dom _ _ he) hF.acic x
    have hyd : y.1 < h ∧ y.2 < m + 2 :=
      Rch.closed (fun z => z.1 < h ∧ z.2 < m + 2)
        (fun u v he _ => hF.dom _ _ (by rw [Sym2.eq_swap]; exact he)) hr ⟨h1, hx⟩
    have hym : m ≤ y.2 := by
      by_contra hlt
      exact hy (hF.eq2 y.1 y.2 hyd.1 (by omega))
    obtain ⟨u, rfl⟩ : ∃ u, y = desl m u :=
      ⟨(y.1, y.2 - m), Prod.ext rfl (by simp only [desl_apply]; omega)⟩
    rw [deg_desl hF hs] at hy
    simp only [desl_apply] at hyd
    exact ⟨u, hyd.1, by omega, hy, Rch.mono Finset.subset_union_left hr⟩
  · refine ⟨(x.1, x.2 - m), h1, by simp only; omega, ?_, ?_⟩
    · unfold grauVelho
      rw [dif_neg (by simp only; omega)]; decide
    · have : desl m (x.1, x.2 - m) = x := Prod.ext rfl (by simp only [desl_apply]; omega)
      rw [this]; exact Rch.refl _ _

theorem cola_conexa (hF : Config h (m + 2) F) (hs : TemEstado m F s) (hC : Fecha s b C)
    {x y : Casa} (hx : x.1 < h ∧ x.2 < m + 2 + b) (hy : y.1 < h ∧ y.2 < m + 2 + b) :
    Rch (cola m F C) x y := by
  obtain ⟨u, u1, u2, u3, hu⟩ := liga_ponta (b := b) (C := C) hF hs hx.1 hx.2
  obtain ⟨v, v1, v2, v3, hv⟩ := liga_ponta (b := b) (C := C) hF hs hy.1 hy.2
  exact (hu.trans (rch_contrai hs (hC.2.2 u v u1 u2 v1 v2 u3 v3))).trans hv.symm

end Cola

/-! ### Descida para Fin h × Fin w -/

/-- Casa do tabuleiro finito como par de naturais. -/
def val2 (h w : ℕ) : Fin h × Fin w ↪ Casa :=
  ⟨fun x => (x.1.val, x.2.val), by
    intro x y hxy
    simp only [Prod.mk.injEq] at hxy
    exact Prod.ext (Fin.ext hxy.1) (Fin.ext hxy.2)⟩

/-- Arestas de `G` vistas no tabuleiro finito. -/
def desce (h w : ℕ) (G : Arestas) : Finset (Sym2 (Fin h × Fin w)) :=
  Finset.univ.filter (fun e => sym2Emb (val2 h w) e ∈ G)

theorem mem_desce {h w : ℕ} {G : Arestas} {x y : Fin h × Fin w} :
    s(x, y) ∈ desce h w G ↔ s(val2 h w x, val2 h w y) ∈ G := by
  simp [desce, sym2Emb]

theorem map_desce {h w : ℕ} {G : Arestas}
    (hG : ∀ x y : Casa, s(x, y) ∈ G → x.1 < h ∧ x.2 < w) :
    (desce h w G).map (sym2Emb (val2 h w)) = G := by
  ext e
  constructor
  · intro he
    obtain ⟨e₀, h₀, rfl⟩ := Finset.mem_map.mp he
    exact (Finset.mem_filter.mp h₀).2
  · intro he
    induction e using Sym2.ind with
    | h x y =>
      have h1 := hG _ _ he
      have h2 := hG y x (by rw [Sym2.eq_swap]; exact he)
      exact Finset.mem_map.mpr
        ⟨s((⟨x.1, h1.1⟩, ⟨x.2, h1.2⟩), (⟨y.1, h2.1⟩, ⟨y.2, h2.2⟩)), mem_desce.mpr he, rfl⟩

theorem desce_ham {h w : ℕ} {G : Arestas}
    (hG : ∀ x y : Casa, s(x, y) ∈ G → KMove x.1 x.2 y.1 y.2 ∧ x.1 < h ∧ x.2 < w)
    (hd : ∀ x : Casa, x.1 < h → x.2 < w → deg G x = 2)
    (hr : ∀ x y : Casa, x.1 < h ∧ x.2 < w → y.1 < h ∧ y.2 < w → Rch G x y) :
    IsHamOn (board h w) Set.univ (desce h w G) := by
  refine ⟨?_, fun _ _ _ _ => trivial, ?_, ?_⟩
  · intro e he
    induction e using Sym2.ind with
    | h x y => exact (hG _ _ (mem_desce.mp he)).1
  · intro x _
    rw [← deg_map (val2 h w), map_desce (fun x y hxy => (hG x y hxy).2)]
    exact hd _ x.1.isLt x.2.isLt
  · intro x _ y _
    refine Rch.closed (fun z => ∀ w', val2 h w w' = z → Rch (desce h w G) x w') ?_
      (hr (val2 h w x) (val2 h w y) ⟨x.1.isLt, x.2.isLt⟩ ⟨y.1.isLt, y.2.isLt⟩) ?_ y rfl
    · rintro z z' hzz hz w' rfl
      have hz1 := (hG _ _ hzz).2
      exact (hz (⟨z.1, hz1.1⟩, ⟨z.2, hz1.2⟩) rfl).trans (Rch.of_mem (mem_desce.mpr hzz))
    · intro w' hw'
      rw [(val2 h w).injective hw']; exact Rch.refl _ _

end Fecho

open Fecho in
/-- Fechar com `C` é injetivo e dá passeios fechados do tabuleiro h × (m+2+b). -/
theorem v_fecha {h : ℕ} (hh : 0 < h) (m b : ℕ) (s : Estado h) (C : Arestas) (hC : Fecha s b C) :
    v h m s ≤ Nham h (m + 2 + b) := by
  unfold v Nham
  refine Nat.card_le_card_of_injective
    (fun F => ⟨desce h (m + 2 + b) (cola m F.1 C),
      desce_ham (fun x y hxy => cola_edge F.2.1 hC.1 hxy)
        (fun x h1 h2 => cola_deg F.2.1 F.2.2 hC h1 h2)
        (fun x y hx hy => cola_conexa F.2.1 F.2.2 hC hx hy)⟩) ?_
  rintro ⟨F, hF, hs⟩ ⟨F', hF', hs'⟩ heq
  have h1 : desce h (m + 2 + b) (cola m F C) = desce h (m + 2 + b) (cola m F' C) :=
    congrArg Subtype.val heq
  have h2 : cola m F C = cola m F' C := by
    rw [← map_desce (fun x y hxy => (cola_edge hF hC.1 hxy).2), h1,
      map_desce (fun x y hxy => (cola_edge hF' hC.1 hxy).2)]
  have key : ∀ {A B : Arestas}, Config h (m + 2) A → cola m A C = cola m B C → A ⊆ B := by
    intro A B hA hAB e he
    have : e ∈ cola m B C := hAB ▸ Finset.mem_union_left _ he
    rcases Finset.mem_union.mp this with h | h
    · exact h
    · exact absurd h (Finset.disjoint_left.mp (cola_disj hA hC.1) he)
  exact Subtype.ext (Finset.Subset.antisymm (key hF h2) (key hF' h2.symm))

end KnightTour.TeoremaA
