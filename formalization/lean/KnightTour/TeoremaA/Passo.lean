/-
  TeoremaA/Passo.lean — uma coluna a mais.

  O mapa (s, F, E) ↦ F ∪ (E transladado m colunas) é injetivo e cai nas configurações de
  largura m + 3 com estado t. A contração sai por indução nas arestas de E: inserir uma aresta
  entre casas terminais (grau ≤ 1 em F) muda a alcançabilidade e a aciclicidade do mesmo jeito
  em F e no grafo contraído.
-/
import KnightTour.TeoremaA.Defs

namespace KnightTour.TeoremaA

open KnightTour.Gluing SimpleGraph

section Abstrato

variable {V W : Type*} [DecidableEq V] [DecidableEq W]

/-- Alcançabilidade depois de inserir a aresta `ab`. -/
theorem rch_insert_iff {A : Finset (Sym2 V)} {a b x y : V} :
    Rch (insert s(a, b) A) x y ↔
      Rch A x y ∨ (Rch A x a ∧ Rch A b y) ∨ (Rch A x b ∧ Rch A a y) := by
  constructor
  · intro h
    refine Rch.closed
      (S := fun z => Rch A x z ∨ (Rch A x a ∧ Rch A b z) ∨ (Rch A x b ∧ Rch A a z))
      ?_ h (Or.inl (Rch.refl _ _))
    intro u w huw hu
    rcases Finset.mem_insert.mp huw with he | he
    · rcases Sym2.eq_iff.mp he with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
      · rcases hu with h1 | ⟨h1, _⟩ | ⟨h1, _⟩
        · exact Or.inr (Or.inl ⟨h1, Rch.refl _ _⟩)
        · exact Or.inr (Or.inl ⟨h1, Rch.refl _ _⟩)
        · exact Or.inl h1
      · rcases hu with h1 | ⟨h1, _⟩ | ⟨h1, _⟩
        · exact Or.inr (Or.inr ⟨h1, Rch.refl _ _⟩)
        · exact Or.inl h1
        · exact Or.inr (Or.inr ⟨h1, Rch.refl _ _⟩)
    · have e := Rch.of_mem he
      rcases hu with h1 | ⟨h1, h2⟩ | ⟨h1, h2⟩
      · exact Or.inl (h1.trans e)
      · exact Or.inr (Or.inl ⟨h1, h2.trans e⟩)
      · exact Or.inr (Or.inr ⟨h1, h2.trans e⟩)
  · have hs : A ⊆ insert s(a, b) A := Finset.subset_insert _ _
    have e : Rch (insert s(a, b) A) a b := Rch.of_mem (Finset.mem_insert_self _ _)
    rintro (h | ⟨h1, h2⟩ | ⟨h1, h2⟩)
    · exact h.mono hs
    · exact ((h1.mono hs).trans e).trans (h2.mono hs)
    · exact ((h1.mono hs).trans e.symm).trans (h2.mono hs)

/-- Aciclicidade em termos de `Rch`: toda aresta é ponte. -/
theorem acic_iff {A : Finset (Sym2 V)} :
    (fromEdgeSet (A : Set (Sym2 V))).IsAcyclic ↔
      ∀ u w, s(u, w) ∈ A → u ≠ w → ¬ Rch (A.erase s(u, w)) u w := by
  rw [isAcyclic_iff_forall_adj_isBridge]
  have key : ∀ u w, fromEdgeSet (A : Set (Sym2 V)) \ fromEdgeSet {s(u, w)} =
      fromEdgeSet ((A.erase s(u, w) : Finset (Sym2 V)) : Set (Sym2 V)) := by
    intro u w; rw [Finset.coe_erase, fromEdgeSet_sdiff]
  constructor
  · intro h u w he hne
    have := (isBridge_iff.mp (h ((fromEdgeSet_adj _).mpr ⟨by simpa using he, hne⟩))).2
    rwa [key] at this
  · intro h u w hadj
    refine isBridge_iff.mpr ⟨hadj, ?_⟩
    rw [key]
    rw [fromEdgeSet_adj] at hadj
    exact h u w (by simpa using hadj.1) hadj.2

theorem acic_mono {A B : Finset (Sym2 V)} (h : A ⊆ B)
    (hB : (fromEdgeSet (B : Set (Sym2 V))).IsAcyclic) :
    (fromEdgeSet (A : Set (Sym2 V))).IsAcyclic := by
  rw [acic_iff] at hB ⊢
  exact fun u w he hne hr => hB u w (h he) hne (hr.mono (Finset.erase_subset_erase _ h))

/-- Inserir uma aresta nova mantém a aciclicidade se as pontas não se alcançam. -/
theorem acic_insert {A : Finset (Sym2 V)} {a b : V}
    (hA : (fromEdgeSet (A : Set (Sym2 V))).IsAcyclic) (hab : ¬ Rch A a b) :
    (fromEdgeSet ((insert s(a, b) A : Finset (Sym2 V)) : Set (Sym2 V))).IsAcyclic := by
  rw [acic_iff] at hA ⊢
  intro u w he hne hr
  by_cases h0 : s(u, w) = s(a, b)
  · have hs : (insert s(a, b) A).erase s(u, w) ⊆ A := by
      intro e he'
      rw [Finset.mem_erase, Finset.mem_insert] at he'
      rcases he' with ⟨h1, h2 | h2⟩
      · exact absurd (h2.trans h0.symm) h1
      · exact h2
    have hr' := hr.mono hs
    rcases Sym2.eq_iff.mp h0 with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact hab hr'
    · exact hab hr'.symm
  · have heA : s(u, w) ∈ A := (Finset.mem_insert.mp he).resolve_left h0
    rw [Finset.erase_insert_of_ne (Ne.symm h0), rch_insert_iff] at hr
    have hs : A.erase s(u, w) ⊆ A := Finset.erase_subset _ _
    have e := Rch.of_mem heA
    rcases hr with h | ⟨h1, h2⟩ | ⟨h1, h2⟩
    · exact hA u w heA hne h
    · exact hab (((h1.mono hs).symm.trans e).trans (h2.mono hs).symm)
    · exact hab (((h2.mono hs).trans e.symm).trans (h1.mono hs))

/-- **Contração.** Se `F` (via `φ`) e `P` têm a mesma alcançabilidade entre casas de `S`, e as
    arestas de `E` só tocam `S`, então `F ∪ φ(E)` e `P ∪ E` também têm, e a aciclicidade de
    `P ∪ E` passa para `F ∪ φ(E)`. -/
theorem contracao (φ : V ↪ W) (S : V → Prop) (F : Finset (Sym2 W)) (P : Finset (Sym2 V))
    (H : ∀ x y, S x → S y → (Rch F (φ x) (φ y) ↔ Rch P x y))
    (hF : (fromEdgeSet (F : Set (Sym2 W))).IsAcyclic) (E : Finset (Sym2 V)) :
    (∀ u w, s(u, w) ∈ E → S u ∧ u ≠ w ∧ s(u, w) ∉ P) →
    (∀ x y, S x → S y → (Rch (F ∪ E.map (sym2Emb φ)) (φ x) (φ y) ↔ Rch (P ∪ E) x y)) ∧
    ((fromEdgeSet ((P ∪ E : Finset (Sym2 V)) : Set (Sym2 V))).IsAcyclic →
      (fromEdgeSet ((F ∪ E.map (sym2Emb φ) : Finset (Sym2 W)) : Set (Sym2 W))).IsAcyclic) := by
  induction E using Finset.induction_on with
  | empty => intro _; simpa using ⟨H, fun _ => hF⟩
  | @insert e E heE ih =>
    intro hE
    obtain ⟨ih1, ih2⟩ := ih (fun u w h => hE u w (Finset.mem_insert_of_mem h))
    induction e using Sym2.ind with
    | h a b =>
      obtain ⟨ha, hne, hP⟩ := hE a b (Finset.mem_insert_self _ _)
      obtain ⟨hb, -, -⟩ := hE b a (by rw [Sym2.eq_swap]; exact Finset.mem_insert_self _ _)
      have e1 : F ∪ (insert s(a, b) E).map (sym2Emb φ) =
          insert s(φ a, φ b) (F ∪ E.map (sym2Emb φ)) := by
        rw [Finset.map_insert, Finset.union_insert]; rfl
      have e2 : P ∪ insert s(a, b) E = insert s(a, b) (P ∪ E) := Finset.union_insert _ _ _
      rw [e1, e2]
      refine ⟨fun x y hx hy => ?_, fun hac => ?_⟩
      · rw [rch_insert_iff, rch_insert_iff, ih1 x y hx hy, ih1 x a hx ha, ih1 b y hb hy,
          ih1 x b hx hb, ih1 a y ha hy]
      · refine acic_insert (ih2 (acic_mono (Finset.subset_insert _ _) hac)) ?_
        rw [ih1 a b ha hb]
        have hn : s(a, b) ∉ P ∪ E := by simp [hP, heE]
        have := acic_iff.mp hac a b (Finset.mem_insert_self _ _) hne
        rwa [Finset.erase_insert hn] at this

theorem deg_pos_of_mem {A : Finset (Sym2 V)} {u w : V} (h : s(u, w) ∈ A) : 1 ≤ deg A u :=
  Finset.card_pos.mpr ⟨_, Finset.mem_filter.mpr ⟨h, Sym2.mem_mk_left _ _⟩⟩

theorem exists_of_deg_pos {A : Finset (Sym2 V)} {u : V} (h : 1 ≤ deg A u) :
    ∃ w, s(u, w) ∈ A := by
  obtain ⟨e, he⟩ := Finset.card_pos.mp h
  obtain ⟨he, hu⟩ := Finset.mem_filter.mp he
  obtain ⟨w, rfl⟩ := Sym2.mem_iff_exists.mp hu
  exact ⟨w, he⟩

/-- Casa que alcança outra casa tem grau positivo. -/
theorem deg_pos_of_rch {A : Finset (Sym2 V)} {x y : V} (h : Rch A x y) (hne : x ≠ y) :
    1 ≤ deg A x := by
  by_contra h0
  refine hne (Rch.closed (S := fun z => x = z) ?_ h rfl)
  rintro u w huw rfl
  exact absurd (deg_pos_of_mem huw) h0

theorem deg_union {A B : Finset (Sym2 V)} (h : Disjoint A B) (x : V) :
    deg (A ∪ B) x = deg A x + deg B x := by
  rw [deg_eq_sum, deg_eq_sum, deg_eq_sum, Finset.sum_union h]

end Abstrato

/-- Translação de `m` colunas. -/
def desl (m : ℕ) : Casa ↪ Casa :=
  ⟨fun u => (u.1, m + u.2), fun u w h => by
    simp only [Prod.mk.injEq] at h; exact Prod.ext h.1 (by omega)⟩

@[simp] theorem desl_fst (m : ℕ) (u : Casa) : (desl m u).1 = u.1 := rfl
@[simp] theorem desl_snd (m : ℕ) (u : Casa) : (desl m u).2 = m + u.2 := rfl

theorem desl_pos0 {h : ℕ} (m : ℕ) (x : Fin h × Fin 2) : desl m (pos 0 x) = pos m x := by
  simp [desl, pos]

theorem desl_pos1 {h : ℕ} (m : ℕ) (x : Fin h × Fin 2) :
    desl m (pos 1 x) = pos (m + 1) x := by
  simp [desl, pos, Nat.add_assoc]

/-- Arestas transladadas. -/
def trans (m : ℕ) (E : Arestas) : Arestas := E.map (sym2Emb (desl m))

theorem mem_trans {m : ℕ} {E : Arestas} {u w : Casa} (h : s(u, w) ∈ trans m E) :
    ∃ a b, s(a, b) ∈ E ∧ u = desl m a ∧ w = desl m b := by
  obtain ⟨e, he, h⟩ := Finset.mem_map.mp h
  induction e using Sym2.ind with
  | h a b =>
    have h' : s(desl m a, desl m b) = s(u, w) := h
    rcases Sym2.eq_iff.mp h' with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact ⟨a, b, he, rfl, rfl⟩
    · exact ⟨b, a, by rwa [Sym2.eq_swap], rfl, rfl⟩

theorem dom_direita {h n : ℕ} {F : Arestas} (hF : Config h n F) {u w : Casa}
    (he : s(u, w) ∈ F) : w.2 < n :=
  (hF.dom w u (by rwa [Sym2.eq_swap])).2

theorem grauVelho_eq {h m : ℕ} {F : Arestas} {s : Estado h} (hF : Config h (m + 2) F)
    (hs : TemEstado m F s) (u : Casa) : grauVelho s u = deg F (desl m u) := by
  unfold grauVelho
  split_ifs with hu
  · exact (hs.1 (⟨u.1, hu.1⟩, ⟨u.2, hu.2⟩)).symm
  · by_contra h0
    obtain ⟨w, hw⟩ := exists_of_deg_pos (Nat.one_le_iff_ne_zero.mpr (Ne.symm h0))
    have := hF.dom _ _ hw
    simp only [desl_fst, desl_snd] at this
    exact hu ⟨this.1, by omega⟩

/-- Toda aresta de `trans m E` toca uma coluna ≥ m + 2; as de `F` não. -/
theorem disj {h m : ℕ} {F E : Arestas} (hF : Config h (m + 2) F) (hE : Novas h 1 E) :
    ∀ e ∈ F, e ∉ trans m E := by
  intro e
  induction e using Sym2.ind with
  | h u w =>
    intro he he'
    obtain ⟨a, b, hab, rfl, rfl⟩ := mem_trans he'
    have h1 := (hF.dom _ _ he).2
    have h2 := dom_direita hF he
    have h3 := (hE a b hab).2.2.2
    simp only [desl_snd] at h1 h2
    omega

/-- Pontas terminais: mesma alcançabilidade em `F` e nos pares do estado. -/
theorem rch_pares {h m : ℕ} {F : Arestas} {s : Estado h} (hF : Config h (m + 2) F)
    (hs : TemEstado m F s) (x y : Casa) (hx : deg F (desl m x) ≤ 1) (hy : deg F (desl m y) ≤ 1) :
    Rch F (desl m x) (desl m y) ↔ Rch (s.2.image (Sym2.map (pos 0))) x y := by
  constructor
  · intro hr
    by_cases hxy : x = y
    · subst hxy; exact Rch.refl _ _
    have hne : desl m x ≠ desl m y := fun h => hxy ((desl m).injective h)
    have d1 := deg_pos_of_rch hr hne
    have d2 := deg_pos_of_rch hr.symm hne.symm
    obtain ⟨_, w1⟩ := exists_of_deg_pos d1
    obtain ⟨_, w2⟩ := exists_of_deg_pos d2
    have b1 := hF.dom _ _ w1
    have b2 := hF.dom _ _ w2
    simp only [desl_fst, desl_snd] at b1 b2
    let x' : Fin h × Fin 2 := (⟨x.1, b1.1⟩, ⟨x.2, by omega⟩)
    let y' : Fin h × Fin 2 := (⟨y.1, b2.1⟩, ⟨y.2, by omega⟩)
    have ex : pos 0 x' = x := by simp [pos, x']
    have ey : pos 0 y' = y := by simp [pos, y']
    have hm : s(x', y') ∈ s.2 := by
      refine (hs.2 x' y').mpr ⟨fun h => hxy (by rw [← ex, ← ey, h]), ?_, ?_, ?_⟩
      · rw [← hs.1, ← desl_pos0, ex]; omega
      · rw [← hs.1, ← desl_pos0, ey]; omega
      · rwa [← desl_pos0 m, ← desl_pos0 m, ex, ey]
    refine Rch.of_mem (Finset.mem_image.mpr ⟨_, hm, ?_⟩)
    rw [Sym2.map_pair_eq, ex, ey]
  · intro hr
    refine Rch.closed (S := fun z => Rch F (desl m x) (desl m z)) ?_ hr (Rch.refl _ _)
    intro u w huw hu
    obtain ⟨e, he, h'⟩ := Finset.mem_image.mp huw
    induction e using Sym2.ind with
    | h a b =>
      have hab := ((hs.2 a b).mp he).2.2.2
      rw [← desl_pos0 m, ← desl_pos0 m] at hab
      rw [Sym2.map_pair_eq] at h'
      rcases Sym2.eq_iff.mp h' with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
      · exact hu.trans hab
      · exact hu.trans hab.symm

/-- O núcleo: acrescentar `E` dá uma configuração com uma coluna a mais e estado `t`. -/
theorem passo_config {h m : ℕ} {F E : Arestas} {s t : Estado h} (hF : Config h (m + 2) F)
    (hs : TemEstado m F s) (hE : Passo s E t) :
    Config h (m + 1 + 2) (F ∪ trans m E) ∧ TemEstado (m + 1) (F ∪ trans m E) t := by
  obtain ⟨hN, h2, h0, hac, ht1, ht2⟩ := hE
  have hdis : Disjoint F (trans m E) := Finset.disjoint_left.mpr (disj hF hN)
  have hdeg : ∀ u, deg (F ∪ trans m E) (desl m u) = grauVelho s u + deg E u := by
    intro u
    rw [deg_union hdis, grauVelho_eq hF hs, trans, deg_map]
  have hlow : ∀ u : Casa, u.2 < m → deg (F ∪ trans m E) u = deg F u := by
    intro u hu
    rw [deg_union hdis]
    by_contra hne
    obtain ⟨w, hw⟩ := exists_of_deg_pos (A := trans m E) (u := u) (by omega)
    obtain ⟨a, b, -, rfl, -⟩ := mem_trans hw
    simp only [desl_snd] at hu; omega
  have hup : ∀ u : Casa, m ≤ u.2 → u = desl m (u.1, u.2 - m) := fun u hu =>
    Prod.ext rfl (by simp only [desl_snd]; omega)
  obtain ⟨hR, hA⟩ := contracao (desl m) (fun u => deg F (desl m u) ≤ 1) F
    (s.2.image (Sym2.map (pos 0))) (rch_pares hF hs) hF.acic E (by
      intro u w huw
      have n1 := hN u w huw
      refine ⟨?_, ?_, ?_⟩
      · have := h2 u
        have := deg_pos_of_mem huw
        rw [grauVelho_eq hF hs] at *
        omega
      · rintro rfl
        have := n1.1
        unfold KMove nd at this; omega
      · intro hP
        obtain ⟨e, -, h'⟩ := Finset.mem_image.mp hP
        induction e using Sym2.ind with
        | h a b =>
          have ha := a.2.isLt
          have hb := b.2.isLt
          have := n1.2.2.2
          rw [Sym2.map_pair_eq] at h'
          rcases Sym2.eq_iff.mp h' with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;>
            simp only [pos] at this <;> omega)
  refine ⟨⟨?_, ?_, ?_, ?_, hA hac⟩, ?_, ?_⟩
  · intro u w he
    rcases Finset.mem_union.mp he with he | he
    · exact hF.adj u w he
    · obtain ⟨a, b, hab, rfl, rfl⟩ := mem_trans he
      have := (hN a b hab).1
      simp only [desl_fst, desl_snd]
      unfold KMove nd at *; omega
  · intro u w he
    rcases Finset.mem_union.mp he with he | he
    · have := hF.dom u w he
      exact ⟨this.1, by omega⟩
    · obtain ⟨a, b, hab, rfl, rfl⟩ := mem_trans he
      have := (hN a b hab).2
      simp only [desl_fst, desl_snd]
      exact ⟨this.1, by omega⟩
  · intro u
    rcases lt_or_ge u.2 m with hu | hu
    · rw [hlow u hu]; exact hF.le2 u
    · rw [hup u hu, hdeg]; exact h2 _
  · intro r c hr hc
    rcases lt_or_ge c m with hu | hu
    · rw [hlow _ hu]; exact hF.eq2 r c hr (by omega)
    · obtain rfl : c = m := by omega
      have := hdeg (r, 0)
      rw [h0 r hr] at this
      simpa [desl] using this
  · intro x
    rw [← desl_pos1, hdeg, ht1]
  · intro x y
    rw [ht2 x y]
    refine and_congr_right fun _ => and_congr_right fun hx => and_congr_right fun hy => ?_
    rw [ht1, grauVelho_eq hF hs] at hx hy
    rw [← desl_pos1 m, ← desl_pos1 m]
    exact (hR (pos 1 x) (pos 1 y) (by show deg F _ ≤ 1; omega) (by show deg F _ ≤ 1; omega)).symm

/-- Há um número finito de conjuntos de arestas em um retângulo. -/
theorem finito_ret (h n : ℕ) :
    {F : Arestas | ∀ u w : Casa, s(u, w) ∈ F → u.1 < h ∧ u.2 < n}.Finite := by
  refine (Finset.finite_toSet ((Finset.range h ×ˢ Finset.range n).sym2.powerset)).subset ?_
  intro F hF
  rw [Finset.mem_coe, Finset.mem_powerset]
  intro e
  induction e using Sym2.ind with
  | h u w =>
    intro he
    have h1 := hF u w he
    have h2 := hF w u (by rwa [Sym2.eq_swap])
    simp [Finset.mk_mem_sym2_iff, h1, h2]

instance finito_config (h m : ℕ) (s : Estado h) :
    Finite {F : Arestas // Config h (m + 2) F ∧ TemEstado m F s} :=
  ((finito_ret h (m + 2)).subset fun _ hF => hF.1.dom).to_subtype

instance finito_passo {h : ℕ} (s t : Estado h) : Finite {E : Arestas // Passo s E t} :=
  ((finito_ret h 3).subset fun _ hE u w he =>
    ⟨(hE.1 u w he).2.1, (hE.1 u w he).2.2.1⟩).to_subtype

/-- O estado é determinado pela configuração. -/
theorem estado_unico {h m : ℕ} {F : Arestas} {s s' : Estado h} (hs : TemEstado m F s)
    (hs' : TemEstado m F s') : s = s' := by
  have h1 : s.1 = s'.1 := funext fun x => Fin.ext ((hs.1 x).symm.trans (hs'.1 x))
  refine Prod.ext h1 (Finset.ext fun e => ?_)
  induction e using Sym2.ind with
  | h x y => rw [hs.2, hs'.2, h1]

/-- As partes velha e nova se recuperam da união. -/
theorem uniao_inj {h m : ℕ} {F F' E E' : Arestas} (hF : Config h (m + 2) F)
    (hF' : Config h (m + 2) F') (hE : Novas h 1 E) (hE' : Novas h 1 E')
    (heq : F ∪ trans m E = F' ∪ trans m E') : F = F' ∧ E = E' := by
  have sub : ∀ {A A' B B' : Arestas}, (∀ e ∈ A, e ∉ B') → A ∪ B = A' ∪ B' → A ⊆ A' :=
    fun hd h e he => (Finset.mem_union.mp (h ▸ Finset.mem_union_left _ he)).resolve_right (hd e he)
  refine ⟨(sub (disj hF hE') heq).antisymm (sub (disj hF' hE) heq.symm), ?_⟩
  have heq' : trans m E ∪ F = trans m E' ∪ F' := by
    rw [Finset.union_comm, heq, Finset.union_comm]
  refine Finset.map_injective (sym2Emb (desl m)) (Finset.Subset.antisymm
    (sub (fun e h1 h2 => disj hF' hE e h2 h1) heq')
    (sub (fun e h1 h2 => disj hF hE' e h2 h1) heq'.symm))

/-- Uma coluna a mais: as contagens crescem pelo menos como a matriz `T`. -/
theorem v_passo (h m : ℕ) (t : Estado h) : ∑ s, v h m s * T s t ≤ v h (m + 1) t := by
  have hc : ∑ s, v h m s * T s t = Nat.card (Σ s : Estado h,
      {F : Arestas // Config h (m + 2) F ∧ TemEstado m F s} × {E : Arestas // Passo s E t}) := by
    classical
    have := fun s : Estado h => Fintype.ofFinite
      ({F : Arestas // Config h (m + 2) F ∧ TemEstado m F s} × {E : Arestas // Passo s E t})
    rw [Nat.card_eq_fintype_card, Fintype.card_sigma]
    refine Finset.sum_congr rfl fun s _ => ?_
    rw [← Nat.card_eq_fintype_card, Nat.card_prod]; rfl
  rw [hc]
  refine Nat.card_le_card_of_injective
    (fun p => ⟨p.2.1.1 ∪ trans m p.2.2.1, passo_config p.2.1.2.1 p.2.1.2.2 p.2.2.2⟩) ?_
  rintro ⟨s, ⟨F, hF, hs⟩, ⟨E, hE⟩⟩ ⟨s', ⟨F', hF', hs'⟩, ⟨E', hE'⟩⟩ heq
  obtain ⟨rfl, rfl⟩ := uniao_inj hF hF' hE.1 hE'.1 (Subtype.ext_iff.mp heq)
  obtain rfl := estado_unico hs hs'
  rfl

end KnightTour.TeoremaA
