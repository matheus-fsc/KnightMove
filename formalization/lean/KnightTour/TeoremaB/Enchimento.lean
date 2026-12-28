/-
  TeoremaB/Enchimento.lean — existência de passeios fechados nos enchimentos.

  `filler_exists`: todo tabuleiro a × b com a ≥ 6 e b ≥ 6 par tem passeio
  fechado (parte do teorema de Schwenk de que a moldura precisa).

  Prova. `Good a b`: existe ciclo hamiltoniano com as arestas
    direita (1,b−2)–(3,b−1)   e   baixo (a−2,1)–(a−1,3).
  Base: 18 testemunhas (a ∈ {6,…,11}, b ∈ {6,8,10}), checadas no kernel.
  Passo: colagem lado a lado e colagem vertical, por uma fusão entre a aresta
  prescrita da primeira peça e uma aresta de canto da segunda.
-/
import KnightTour.TeoremaB.Defs

namespace KnightTour.TeoremaB

open KnightTour.Gluing Finset

/-! ### Ciclo dado por uma sequência de vértices -/

/-- Sequência injetiva e sobrejetiva de `N ≥ 3` vértices, consecutivos adjacentes
    (ciclicamente): suas arestas formam um ciclo hamiltoniano. -/
theorem isHamOn_of_seq {V : Type*} [DecidableEq V] {G : SimpleGraph V} {N : ℕ} (hN : 3 ≤ N)
    (v : ℕ → V) (inj : ∀ i < N, ∀ j < N, v i = v j → i = j) (surj : ∀ x, ∃ i < N, v i = x)
    (adj : ∀ i < N, G.Adj (v i) (v ((i + 1) % N))) :
    IsHamOn G Set.univ ((range N).image fun i => s(v i, v ((i + 1) % N))) := by
  have hmod : ∀ i < N, (i + 1 < N ∧ (i + 1) % N = i + 1) ∨ (i + 1 = N ∧ (i + 1) % N = 0) := by
    intro i hi
    rcases Nat.lt_or_ge (i + 1) N with h | h
    · exact Or.inl ⟨h, Nat.mod_eq_of_lt h⟩
    · have : i + 1 = N := by omega
      exact Or.inr ⟨this, by rw [this, Nat.mod_self]⟩
  have hlt : ∀ i, (i + 1) % N < N := fun i => Nat.mod_lt _ (by omega)
  refine ⟨?_, fun _ _ _ _ => Set.mem_univ _, ?_, ?_⟩
  · intro e he
    obtain ⟨i, hi, rfl⟩ := mem_image.mp he
    exact adj i (mem_range.mp hi)
  · intro x _
    obtain ⟨j, hj, rfl⟩ := surj x
    -- `k` é o antecessor cíclico de `j`
    obtain ⟨k, hk, hkj⟩ : ∃ k < N, (k + 1) % N = j := by
      rcases Nat.eq_zero_or_pos j with h | h
      · exact ⟨N - 1, by omega, by rw [Nat.sub_add_cancel (by omega), Nat.mod_self, h]⟩
      · exact ⟨j - 1, by omega, by rw [Nat.sub_add_cancel h, Nat.mod_eq_of_lt hj]⟩
    have hset : ((range N).image fun i => s(v i, v ((i + 1) % N))).filter (v j ∈ ·) =
        {s(v j, v ((j + 1) % N)), s(v k, v j)} := by
      ext e
      simp only [mem_filter, mem_image, mem_range, mem_insert, mem_singleton]
      constructor
      · rintro ⟨⟨i, hi, rfl⟩, hm⟩
        rcases Sym2.mem_iff.mp hm with h | h
        · left; rw [inj _ hj _ hi h]
        · right
          have h1 := inj _ hj _ (hlt i) h
          have : i = k := by
            rcases hmod i hi with h2 | h2 <;> rcases hmod k hk with h3 | h3 <;> omega
          rw [this, hkj]
      · rintro (rfl | rfl)
        · exact ⟨⟨j, hj, rfl⟩, Sym2.mem_mk_left _ _⟩
        · exact ⟨⟨k, hk, by rw [hkj]⟩, Sym2.mem_mk_right _ _⟩
    unfold deg
    rw [hset, card_pair]
    intro he
    rcases Sym2.eq_iff.mp he with ⟨h1, _⟩ | ⟨_, h2⟩
    · have := inj _ hj _ hk h1
      rcases hmod k hk with h3 | h3 <;> omega
    · have := inj _ (hlt j) _ hk h2
      rcases hmod k hk with h3 | h3 <;> rcases hmod j hj with h4 | h4 <;> omega
  · have h0 : ∀ j < N, Rch ((range N).image fun i => s(v i, v ((i + 1) % N))) (v 0) (v j) := by
      intro j
      induction j with
      | zero => exact fun _ => Rch.refl _ _
      | succ j ih =>
        intro hj
        refine (ih (by omega)).trans (Rch.of_mem (mem_image.mpr ⟨j, mem_range.mpr (by omega), ?_⟩))
        simp only [Nat.mod_eq_of_lt hj]
    intro x _ y _
    obtain ⟨i, hi, rfl⟩ := surj x
    obtain ⟨j, hj, rfl⟩ := surj y
    exact (h0 i hi).symm.trans (h0 j hj)

/-! ### Arestas por coordenadas -/

/-- `F` contém a aresta entre as casas `(r,c)` e `(r',c')` (coordenadas naturais). -/
def HasE {a b : ℕ} (F : Finset (Sym2 (Fin a × Fin b))) (r c r' c' : ℕ) : Prop :=
  ∃ u v : Fin a × Fin b, u.1.val = r ∧ u.2.val = c ∧ v.1.val = r' ∧ v.2.val = c' ∧ s(u, v) ∈ F

/-- Existe ciclo hamiltoniano com as arestas "direita" e "baixo". -/
def Good (a b : ℕ) : Prop :=
  ∃ F, IsHamOn (board a b) Set.univ F ∧ HasE F 1 (b - 2) 3 (b - 1) ∧ HasE F (a - 2) 1 (a - 1) 3

/-! ### Checador das testemunhas (casa `(r,c)` codificada por `r*w + c`) -/

/-- Máscara de bits das casas visitadas. -/
def bits (l : List ℕ) (m : ℕ) : ℕ := l.foldl (fun m a => m ||| (1 <<< a)) m

/-- Pares ciclicamente consecutivos. -/
def cyc (l : List ℕ) : List (ℕ × ℕ) := l.zip (l.rotate 1)

/-- O par `A, B` ocorre, em alguma ordem, em `cyc l`. -/
def hasP (l : List ℕ) (A B : ℕ) : Bool :=
  (cyc l).any fun p => (Nat.beq p.1 A && Nat.beq p.2 B) || (Nat.beq p.1 B && Nat.beq p.2 A)

/-- Comprimento `h*w`, todos os bits ligados, passos de cavalo e as duas arestas prescritas. -/
def chk (h w : ℕ) (l : List ℕ) : Bool :=
  Nat.beq l.length (h * w) && Nat.beq (bits l 0) (2 ^ (h * w) - 1) &&
  ((cyc l).all fun p => decide (KMove (p.1 / w) (p.1 % w) (p.2 / w) (p.2 % w))) &&
  hasP l (1 * w + (w - 2)) (3 * w + (w - 1)) && hasP l ((h - 2) * w + 1) ((h - 1) * w + 3)

theorem testBit_bits (l : List ℕ) (m i : ℕ) :
    (bits l m).testBit i = (m.testBit i || decide (i ∈ l)) := by
  induction l generalizing m with
  | nil => simp [bits]
  | cons a l ih =>
    have : bits (a :: l) m = bits l (m ||| (1 <<< a)) := rfl
    rw [this, ih, Nat.testBit_or, Nat.one_shiftLeft, Nat.testBit_two_pow, Bool.or_assoc]
    congr 1
    by_cases h1 : a = i <;> by_cases h2 : i ∈ l <;> simp [h1, h2, eq_comm]
    exact fun h => absurd h.symm h1

theorem mem_cyc {l : List ℕ} {p : ℕ × ℕ} :
    p ∈ cyc l ↔ ∃ i < l.length, p = (l.getD i 0, l.getD ((i + 1) % l.length) 0) := by
  unfold cyc
  rw [List.mem_iff_getElem]
  constructor
  · rintro ⟨i, hi, rfl⟩
    have hi' : i < l.length := by simpa using hi
    have h2 : (i + 1) % l.length < l.length := Nat.mod_lt _ (by omega)
    refine ⟨i, hi', ?_⟩
    rw [List.getElem_zip, List.getElem_rotate, List.getD_eq_getElem _ _ hi',
      List.getD_eq_getElem _ _ h2]
  · rintro ⟨i, hi, rfl⟩
    have h2 : (i + 1) % l.length < l.length := Nat.mod_lt _ (by omega)
    refine ⟨i, by simpa using hi, ?_⟩
    rw [List.getElem_zip, List.getElem_rotate, List.getD_eq_getElem _ _ hi,
      List.getD_eq_getElem _ _ h2]

theorem hasP_iff {l : List ℕ} {A B : ℕ} (h : hasP l A B = true) : (A, B) ∈ cyc l ∨ (B, A) ∈ cyc l := by
  unfold hasP at h
  rw [List.any_eq_true] at h
  obtain ⟨⟨x, y⟩, hp, h⟩ := h
  simp only [Bool.or_eq_true, Bool.and_eq_true, Nat.beq_eq] at h
  rcases h with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
  · exact Or.inl hp
  · exact Or.inr hp

/-- Correção do checador. -/
theorem good_of_chk {h w : ℕ} (hh : 6 ≤ h) (hw : 6 ≤ w) (l : List ℕ) (hc : chk h w l = true) :
    Good h w := by
  simp only [chk, Bool.and_eq_true, Nat.beq_eq, List.all_eq_true, decide_eq_true_eq] at hc
  obtain ⟨⟨⟨⟨hlen, hb⟩, hadj⟩, hR⟩, hD⟩ := hc
  have hw0 : 0 < w := by omega
  have hN : 3 ≤ h * w := le_trans (by omega : 3 ≤ 6 * 6) (Nat.mul_le_mul hh hw)
  have hmem : ∀ i, i ∈ l ↔ i < h * w := by
    intro i
    have := testBit_bits l 0 i
    rw [hb, Nat.testBit_two_pow_sub_one] at this
    simpa using this.symm
  have hnd : l.Nodup := by
    have hs : l.toFinset = range (h * w) := by ext i; simp [hmem]
    have hcard : l.toFinset.card = l.length := by rw [hs, card_range, hlen]
    exact Multiset.toFinset_card_eq_card_iff_nodup.mp (by simpa using hcard)
  have hlt : ∀ i, l.getD i 0 < h * w := by
    intro i
    rcases Nat.lt_or_ge i l.length with hi | hi
    · rw [List.getD_eq_getElem _ _ hi]; exact (hmem _).mp (List.getElem_mem hi)
    · rw [List.getD_eq_default _ _ hi]; omega
  let v : ℕ → Fin h × Fin w := fun i =>
    (⟨l.getD i 0 / w, (Nat.div_lt_iff_lt_mul hw0).mpr (hlt i)⟩, ⟨l.getD i 0 % w, Nat.mod_lt _ hw0⟩)
  have hinj : ∀ i < h * w, ∀ j < h * w, v i = v j → i = j := by
    intro i hi j hj hij
    have h1 : l.getD i 0 / w = l.getD j 0 / w := congrArg (fun u => u.1.val) hij
    have h2 : l.getD i 0 % w = l.getD j 0 % w := congrArg (fun u => u.2.val) hij
    have h3 : l.getD i 0 = l.getD j 0 := by
      rw [← Nat.div_add_mod (l.getD i 0) w, h1, h2, Nat.div_add_mod]
    rw [← hlen] at hi hj
    rw [List.getD_eq_getElem _ _ hi, List.getD_eq_getElem _ _ hj] at h3
    exact hnd.getElem_inj_iff.mp h3
  have hsurj : ∀ x, ∃ i < h * w, v i = x := by
    rintro ⟨r, c⟩
    have hx : r.val * w + c.val < h * w :=
      calc r.val * w + c.val < r.val * w + w := by omega
        _ = (r.val + 1) * w := by rw [Nat.succ_mul]
        _ ≤ h * w := Nat.mul_le_mul_right _ r.isLt
    obtain ⟨i, hi, he⟩ := List.mem_iff_getElem.mp ((hmem _).mpr hx)
    refine ⟨i, hlen ▸ hi, ?_⟩
    have hd : l.getD i 0 = r.val * w + c.val := by rw [List.getD_eq_getElem _ _ hi, he]
    refine Prod.ext (Fin.ext ?_) (Fin.ext ?_)
    · show l.getD i 0 / w = r.val
      rw [hd, Nat.add_comm, Nat.add_mul_div_right _ _ hw0, Nat.div_eq_of_lt c.isLt, Nat.zero_add]
    · show l.getD i 0 % w = c.val
      rw [hd, Nat.add_comm, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt c.isLt]
  have hham := isHamOn_of_seq (G := board h w) hN v hinj hsurj (by
    intro i hi
    exact hadj _ (mem_cyc.mpr ⟨i, hlen ▸ hi, by rw [hlen]⟩))
  -- um par consecutivo de códigos dá uma aresta
  have edge : ∀ r c r' c', c < w → c' < w → hasP l (r * w + c) (r' * w + c') = true →
      HasE ((range (h * w)).image fun i => s(v i, v ((i + 1) % (h * w)))) r c r' c' := by
    intro r c r' c' hcw hcw' hP
    have dv : ∀ i r c, c < w → r * w + c = l.getD i 0 → (v i).1.val = r ∧ (v i).2.val = c := by
      intro i r c hcw he
      constructor
      · show l.getD i 0 / w = r
        rw [← he, Nat.add_comm, Nat.add_mul_div_right _ _ hw0, Nat.div_eq_of_lt hcw, Nat.zero_add]
      · show l.getD i 0 % w = c
        rw [← he, Nat.add_comm, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt hcw]
    rcases hasP_iff hP with hm | hm <;> obtain ⟨i, hi, he⟩ := mem_cyc.mp hm <;>
      rw [hlen] at hi he <;> obtain ⟨h1, h2⟩ := Prod.mk.inj he
    · obtain ⟨a1, a2⟩ := dv _ _ _ hcw h1
      obtain ⟨b1, b2⟩ := dv _ _ _ hcw' h2
      exact ⟨_, _, a1, a2, b1, b2, mem_image.mpr ⟨i, mem_range.mpr hi, rfl⟩⟩
    · obtain ⟨a1, a2⟩ := dv _ _ _ hcw' h1
      obtain ⟨b1, b2⟩ := dv _ _ _ hcw h2
      exact ⟨_, _, b1, b2, a1, a2, mem_image.mpr ⟨i, mem_range.mpr hi, Sym2.eq_swap⟩⟩
  exact ⟨_, hham, edge _ _ _ _ (by omega) (by omega) hR, edge _ _ _ _ (by omega) (by omega) hD⟩

/-! ### Arestas de canto -/

/-- No canto `(0,0)` só há dois vizinhos, então todo ciclo usa as duas arestas. -/
theorem corner_edges {a b : ℕ} (ha : 3 ≤ a) (hb : 3 ≤ b) {F : Finset (Sym2 (Fin a × Fin b))}
    (hF : IsHamOn (board a b) Set.univ F) : HasE F 0 0 2 1 ∧ HasE F 0 0 1 2 := by
  obtain ⟨hg, -, hd, -⟩ := hF
  let x : Fin a × Fin b := (⟨0, by omega⟩, ⟨0, by omega⟩)
  let p : Fin a × Fin b := (⟨2, by omega⟩, ⟨1, by omega⟩)
  let q : Fin a × Fin b := (⟨1, by omega⟩, ⟨2, by omega⟩)
  have hsub : F.filter (x ∈ ·) ⊆ {s(x, p), s(x, q)} := by
    intro e he
    obtain ⟨heF, hx⟩ := mem_filter.mp he
    obtain ⟨y, rfl⟩ := Sym2.mem_iff_exists.mp hx
    have hadj : (board a b).Adj x y := hg _ heF
    have hy : y = p ∨ y = q := by
      simp only [board, KMove, nd, x] at hadj
      have : (y.1.val = 2 ∧ y.2.val = 1) ∨ (y.1.val = 1 ∧ y.2.val = 2) := by omega
      rcases this with ⟨h1, h2⟩ | ⟨h1, h2⟩
      · exact Or.inl (Prod.ext (Fin.ext h1) (Fin.ext h2))
      · exact Or.inr (Prod.ext (Fin.ext h1) (Fin.ext h2))
    rcases hy with rfl | rfl <;> simp
  have hcard : ({s(x, p), s(x, q)} : Finset (Sym2 (Fin a × Fin b))).card ≤
      (F.filter (x ∈ ·)).card := by
    have := hd x (Set.mem_univ _)
    unfold deg at this
    rw [this]; exact card_le_two
  have heq := eq_of_subset_of_card_le hsub hcard
  have h1 : s(x, p) ∈ F.filter (x ∈ ·) := by rw [heq]; simp
  have h2 : s(x, q) ∈ F.filter (x ∈ ·) := by rw [heq]; simp
  exact ⟨⟨x, p, rfl, rfl, rfl, rfl, (mem_filter.mp h1).1⟩,
    ⟨x, q, rfl, rfl, rfl, rfl, (mem_filter.mp h2).1⟩⟩

/-! ### Colagem de dois retângulos -/

/-- Translação de `a × b` por `(dr, dc)` dentro de `A × B`. -/
def shift {a b A B : ℕ} (dr dc : ℕ) (hr : a + dr ≤ A) (hc : b + dc ≤ B) :
    Fin a × Fin b ↪ Fin A × Fin B :=
  ⟨fun u => (⟨u.1.val + dr, by omega⟩, ⟨u.2.val + dc, by omega⟩), by
    intro u v h
    have h1 := congrArg (fun u => u.1.val) h
    have h2 := congrArg (fun u => u.2.val) h
    simp only at h1 h2
    exact Prod.ext (Fin.ext (by omega)) (Fin.ext (by omega))⟩

theorem shift_adj {a b A B dr dc : ℕ} (hr : a + dr ≤ A) (hc : b + dc ≤ B) (u v : Fin a × Fin b)
    (h : (board a b).Adj u v) : (board A B).Adj (shift dr dc hr hc u) (shift dr dc hr hc v) := by
  simp only [board, KMove, nd, shift, Function.Embedding.coeFn_mk] at *
  omega

theorem HasE.shift {a b A B dr dc : ℕ} (hr : a + dr ≤ A) (hc : b + dc ≤ B)
    {F : Finset (Sym2 (Fin a × Fin b))} {r c r' c' : ℕ} (h : HasE F r c r' c') :
    HasE (F.map (sym2Emb (shift dr dc hr hc))) (r + dr) (c + dc) (r' + dr) (c' + dc) := by
  obtain ⟨u, v, rfl, rfl, rfl, rfl, h⟩ := h
  exact ⟨TeoremaB.shift dr dc hr hc u, TeoremaB.shift dr dc hr hc v, rfl, rfl, rfl, rfl,
    mem_map.mpr ⟨_, h, rfl⟩⟩

/-- As duas arestas (por coordenadas) são distintas. -/
def NeE (r c r' c' p q p' q' : ℕ) : Prop :=
  ¬ (r = p ∧ c = q ∧ r' = p' ∧ c' = q') ∧ ¬ (r = p' ∧ c = q' ∧ r' = p ∧ c' = q)

/-- Colagem de `F₁` (na origem) com `F₂` (transladado por `(dr,dc)`), que juntos cobrem `A × B`.
    Toda aresta que não é uma das duas trocadas sobrevive. -/
theorem glue_rect {a₁ b₁ a₂ b₂ A B dr dc : ℕ} (hr1 : a₁ ≤ A) (hc1 : b₁ ≤ B)
    (hr : a₂ + dr ≤ A) (hc : b₂ + dc ≤ B)
    (hcov : ∀ r c, r < A → c < B → (r < a₁ ∧ c < b₁) ∨ (dr ≤ r ∧ r < a₂ + dr ∧ dc ≤ c ∧ c < b₂ + dc))
    (hdis : ∀ r c, r < a₁ → c < b₁ → dr ≤ r → dc ≤ c → False)
    {F₁ : Finset (Sym2 (Fin a₁ × Fin b₁))} {F₂ : Finset (Sym2 (Fin a₂ × Fin b₂))}
    (h1 : IsHamOn (board a₁ b₁) Set.univ F₁) (h2 : IsHamOn (board a₂ b₂) Set.univ F₂)
    {p q p' q' s t s' t' : ℕ} (e1 : HasE F₁ p q p' q') (e2 : HasE F₂ s t s' t')
    (k1 : KMove p q (s + dr) (t + dc)) (k2 : KMove p' q' (s' + dr) (t' + dc)) :
    ∃ F, IsHamOn (board A B) Set.univ F ∧
      (∀ r c r' c', HasE F₁ r c r' c' → NeE r c r' c' p q p' q' → HasE F r c r' c') ∧
      (∀ r c r' c', HasE F₂ r c r' c' → NeE r c r' c' s t s' t' →
        HasE F (r + dr) (c + dc) (r' + dr) (c' + dc)) := by
  set φ := shift (a := a₁) (b := b₁) 0 0 hr1 hc1
  set ψ := shift (a := a₂) (b := b₂) dr dc hr hc
  have m1 := h1.map φ (shift_adj hr1 hc1)
  have m2 := h2.map ψ (shift_adj hr hc)
  have hST : Disjoint (φ '' Set.univ) (ψ '' Set.univ) := by
    rw [Set.disjoint_left]
    rintro _ ⟨u, -, rfl⟩ ⟨v, -, h⟩
    have h1 : v.1.val + dr = u.1.val + 0 := congrArg (fun u => u.1.val) h
    have h2 : v.2.val + dc = u.2.val + 0 := congrArg (fun u => u.2.val) h
    exact hdis u.1 u.2 u.1.isLt u.2.isLt (by omega) (by omega)
  have hU : φ '' Set.univ ∪ ψ '' Set.univ = Set.univ := by
    refine Set.eq_univ_of_forall fun x => ?_
    rcases hcov x.1 x.2 x.1.isLt x.2.isLt with ⟨h1, h2⟩ | ⟨h1, h2, h3, h4⟩
    · exact Or.inl ⟨(⟨x.1, h1⟩, ⟨x.2, h2⟩), trivial, rfl⟩
    · refine Or.inr ⟨(⟨x.1 - dr, by omega⟩, ⟨x.2 - dc, by omega⟩), trivial, ?_⟩
      exact Prod.ext (Fin.ext (Nat.sub_add_cancel h1)) (Fin.ext (Nat.sub_add_cancel h3))
  obtain ⟨x, x', rfl, rfl, rfl, rfl, e1⟩ := e1
  obtain ⟨y, y', rfl, rfl, rfl, rfl, e2⟩ := e2
  have n1 : s(φ x, φ x') ∈ F₁.map (sym2Emb φ) := mem_map.mpr ⟨_, e1, rfl⟩
  have n2 : s(ψ y, ψ y') ∈ F₂.map (sym2Emb ψ) := mem_map.mpr ⟨_, e2, rfl⟩
  have hf := fuse_isHamOn m1 m2 hST n1 n2 (show (board A B).Adj _ _ from k1)
    (show (board A B).Adj _ _ from k2)
  rw [hU] at hf
  have hne : ∀ u v, φ u ≠ ψ v := fun u v h =>
    Set.disjoint_left.mp hST ⟨u, trivial, rfl⟩ ⟨v, trivial, h.symm⟩
  have hns : ∀ u v w z, s(φ u, φ v) ≠ s(ψ w, ψ z) := by
    intro u v w z hE
    rcases Sym2.eq_iff.mp hE with ⟨h, -⟩ | ⟨h, -⟩ <;> exact hne _ _ h
  refine ⟨_, hf, ?_, ?_⟩
  · rintro _ _ _ _ ⟨u, v, rfl, rfl, rfl, rfl, he⟩ ⟨w1, w2⟩
    refine ⟨φ u, φ v, rfl, rfl, rfl, rfl, mem_switch.mpr (Or.inr (Or.inr ⟨hns _ _ _ _, ?_,
      mem_union_left _ (mem_map.mpr ⟨_, he, rfl⟩)⟩))⟩
    intro hE
    rcases Sym2.eq_iff.mp ((sym2Emb φ).injective hE) with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact w1 ⟨rfl, rfl, rfl, rfl⟩
    · exact w2 ⟨rfl, rfl, rfl, rfl⟩
  · rintro _ _ _ _ ⟨u, v, rfl, rfl, rfl, rfl, he⟩ ⟨w1, w2⟩
    refine ⟨ψ u, ψ v, rfl, rfl, rfl, rfl, mem_switch.mpr (Or.inr (Or.inr ⟨?_, (hns _ _ _ _).symm,
      mem_union_right _ (mem_map.mpr ⟨_, he, rfl⟩)⟩))⟩
    intro hE
    rcases Sym2.eq_iff.mp ((sym2Emb ψ).injective hE) with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact w1 ⟨rfl, rfl, rfl, rfl⟩
    · exact w2 ⟨rfl, rfl, rfl, rfl⟩

/-- `X` à esquerda de `Y`: "direita" de `X` com o canto `(0,0)–(2,1)` de `Y`. -/
theorem Good.beside {a b₁ b₂ : ℕ} (ha : 6 ≤ a) (hb₁ : 6 ≤ b₁) (hb₂ : 6 ≤ b₂)
    (hX : Good a b₁) (hY : Good a b₂) : Good a (b₁ + b₂) := by
  obtain ⟨F₁, h1, r1, d1⟩ := hX
  obtain ⟨F₂, h2, r2, -⟩ := hY
  obtain ⟨F, hF, k1, k2⟩ := glue_rect (A := a) (B := b₁ + b₂) (dr := 0) (dc := b₁)
    (by omega) (by omega) (by omega) (by omega) (by intros; omega) (by intros; omega)
    h1 h2 r1 (corner_edges (by omega) (by omega) h2).1
    (by unfold KMove nd; omega) (by unfold KMove nd; omega)
  refine ⟨F, hF, ?_, k1 _ _ _ _ d1 (by unfold NeE; omega)⟩
  have := k2 _ _ _ _ r2 (by unfold NeE; omega)
  rwa [show b₂ - 2 + b₁ = b₁ + b₂ - 2 by omega, show b₂ - 1 + b₁ = b₁ + b₂ - 1 by omega] at this

/-- `X` acima de `Y`: "baixo" de `X` com o canto `(0,0)–(1,2)` de `Y`. -/
theorem Good.above {a₁ a₂ b : ℕ} (ha₁ : 6 ≤ a₁) (ha₂ : 6 ≤ a₂) (hb : 6 ≤ b)
    (hX : Good a₁ b) (hY : Good a₂ b) : Good (a₁ + a₂) b := by
  obtain ⟨F₁, h1, r1, d1⟩ := hX
  obtain ⟨F₂, h2, -, d2⟩ := hY
  obtain ⟨F, hF, k1, k2⟩ := glue_rect (A := a₁ + a₂) (B := b) (dr := a₁) (dc := 0)
    (by omega) (by omega) (by omega) (by omega) (by intros; omega) (by intros; omega)
    h1 h2 d1 (corner_edges (by omega) (by omega) h2).2
    (by unfold KMove nd; omega) (by unfold KMove nd; omega)
  refine ⟨F, hF, k1 _ _ _ _ r1 (by unfold NeE; omega), ?_⟩
  have := k2 _ _ _ _ d2 (by unfold NeE; omega)
  rwa [show a₂ - 2 + a₁ = a₁ + a₂ - 2 by omega, show a₂ - 1 + a₁ = a₁ + a₂ - 1 by omega] at this

/-! ### Testemunhas (checagem finita no kernel) -/

theorem good_6x6 : Good 6 6 := good_of_chk (by norm_num) (by norm_num)
   [1, 12, 25, 33, 29, 16, 5, 9, 17, 4, 8, 0, 13, 24, 32, 21, 34, 23, 10, 2, 6, 19, 30, 26,
    18, 31, 20, 28, 15, 7, 3, 11, 22, 35, 27, 14]
  (by decide +kernel)

theorem good_6x8 : Good 6 8 := good_of_chk (by norm_num) (by norm_num)
   [25, 40, 34, 44, 38, 23, 6, 12, 2, 8, 18, 24, 41, 35, 45, 39, 29, 46, 31, 14, 4, 19, 9,
    3, 13, 7, 22, 28, 43, 33, 16, 1, 11, 5, 15, 21, 36, 30, 47, 37, 20, 26, 32, 42, 27, 17,
    0, 10]
  (by decide +kernel)

theorem good_6x10 : Good 6 10 := good_of_chk (by norm_num) (by norm_num)
   [48, 56, 44, 52, 40, 21, 0, 12, 20, 1, 13, 5, 17, 9, 28, 49, 57, 36, 55, 47, 59, 38, 19,
    7, 15, 3, 11, 32, 51, 30, 42, 50, 31, 10, 2, 23, 4, 25, 6, 18, 39, 58, 37, 29, 8, 16,
    24, 43, 35, 54, 33, 45, 53, 41, 22, 14, 26, 34, 46, 27]
  (by decide +kernel)

theorem good_7x6 : Good 7 6 := good_of_chk (by norm_num) (by norm_num)
   [37, 24, 32, 36, 25, 38, 30, 19, 6, 2, 10, 23, 34, 21, 13, 0, 8, 12, 1, 14, 3, 11, 22,
    35, 27, 40, 29, 33, 41, 28, 39, 31, 18, 7, 20, 16, 5, 9, 17, 4, 15, 26]
  (by decide +kernel)

theorem good_7x8 : Good 7 8 := good_of_chk (by norm_num) (by norm_num)
   [52, 46, 31, 14, 4, 10, 0, 17, 32, 49, 43, 53, 47, 37, 54, 39, 22, 7, 13, 3, 9, 24, 41,
    51, 34, 40, 50, 44, 29, 23, 6, 12, 2, 19, 25, 8, 18, 35, 45, 55, 38, 28, 11, 1, 16, 26,
    20, 5, 15, 30, 36, 21, 27, 33, 48, 42]
  (by decide +kernel)

theorem good_7x10 : Good 7 10 := good_of_chk (by norm_num) (by norm_num)
   [49, 68, 56, 64, 52, 60, 41, 62, 50, 31, 10, 2, 14, 6, 18, 39, 58, 66, 54, 33, 12, 0, 21,
    40, 61, 42, 30, 11, 3, 22, 1, 20, 32, 51, 63, 44, 65, 53, 45, 37, 29, 8, 16, 4, 23, 35,
    43, 24, 5, 13, 25, 17, 9, 28, 47, 59, 67, 55, 36, 15, 34, 46, 38, 26, 7, 19, 27, 48, 69,
    57]
  (by decide +kernel)

theorem good_8x6 : Good 8 6 := good_of_chk (by norm_num) (by norm_num)
   [25, 36, 44, 40, 29, 33, 41, 45, 37, 24, 32, 43, 30, 19, 6, 2, 10, 23, 34, 47, 39, 28,
    17, 21, 13, 0, 8, 4, 15, 11, 3, 7, 18, 26, 22, 35, 46, 38, 42, 31, 27, 14, 1, 9, 5, 16,
    20, 12]
  (by decide +kernel)

theorem good_8x8 : Good 8 8 := good_of_chk (by norm_num) (by norm_num)
   [17, 0, 10, 16, 1, 11, 5, 15, 30, 47, 62, 52, 58, 48, 33, 50, 56, 41, 24, 9, 3, 13, 7,
    22, 39, 54, 60, 45, 55, 61, 51, 57, 40, 34, 28, 18, 8, 2, 12, 6, 23, 38, 44, 27, 37, 20,
    35, 25, 42, 59, 49, 43, 53, 63, 46, 31, 14, 29, 19, 4, 21, 36, 26, 32]
  (by decide +kernel)

theorem good_8x10 : Good 8 10 := good_of_chk (by norm_num) (by norm_num)
   [73, 61, 40, 21, 0, 12, 4, 16, 8, 29, 17, 9, 28, 49, 68, 76, 64, 72, 60, 52, 71, 50, 31,
    10, 2, 14, 6, 18, 39, 58, 79, 67, 75, 63, 42, 30, 11, 23, 35, 54, 33, 41, 20, 1, 22, 3,
    15, 7, 19, 27, 48, 69, 77, 56, 37, 25, 44, 36, 55, 43, 62, 70, 51, 32, 24, 5, 13, 34,
    46, 38, 26, 47, 59, 78, 57, 45, 66, 74, 53, 65]
  (by decide +kernel)

theorem good_9x6 : Good 9 6 := good_of_chk (by norm_num) (by norm_num)
   [1, 12, 8, 0, 13, 24, 37, 48, 44, 52, 41, 45, 53, 40, 29, 16, 5, 9, 17, 4, 15, 2, 6, 19,
    30, 43, 51, 47, 34, 23, 10, 21, 32, 28, 20, 7, 3, 11, 22, 33, 46, 35, 27, 31, 18, 26,
    39, 50, 42, 38, 49, 36, 25, 14]
  (by decide +kernel)

theorem good_9x8 : Good 9 8 := good_of_chk (by norm_num) (by norm_num)
   [1, 16, 10, 0, 17, 32, 49, 64, 58, 48, 65, 59, 69, 63, 46, 31, 14, 4, 21, 6, 23, 38, 55,
    70, 53, 68, 62, 47, 30, 15, 5, 11, 26, 36, 42, 52, 67, 57, 40, 25, 8, 2, 19, 9, 24, 34,
    51, 66, 56, 41, 35, 20, 3, 13, 7, 22, 39, 29, 12, 27, 37, 43, 33, 50, 44, 61, 71, 54,
    60, 45, 28, 18]
  (by decide +kernel)

theorem good_9x10 : Good 9 10 := good_of_chk (by norm_num) (by norm_num)
   [19, 7, 15, 3, 11, 30, 51, 70, 82, 74, 86, 78, 59, 38, 17, 9, 28, 49, 57, 69, 88, 76, 84,
    72, 80, 61, 40, 21, 0, 12, 4, 16, 8, 29, 48, 36, 24, 5, 13, 1, 20, 32, 53, 41, 60, 81,
    62, 50, 71, 83, 64, 85, 73, 65, 77, 89, 68, 87, 79, 67, 75, 63, 42, 34, 55, 43, 22, 10,
    2, 23, 31, 52, 44, 56, 35, 47, 26, 14, 33, 54, 66, 45, 37, 25, 6, 18, 39, 58, 46, 27]
  (by decide +kernel)

theorem good_10x6 : Good 10 6 := good_of_chk (by norm_num) (by norm_num)
   [2, 6, 19, 30, 43, 54, 50, 58, 47, 51, 59, 46, 35, 39, 52, 56, 48, 37, 24, 13, 0, 8, 4,
    17, 28, 41, 45, 53, 57, 49, 36, 32, 40, 29, 21, 10, 23, 34, 38, 42, 55, 44, 31, 27, 16,
    5, 9, 1, 12, 25, 33, 20, 7, 18, 14, 3, 11, 22, 26, 15]
  (by decide +kernel)

theorem good_10x8 : Good 10 8 := good_of_chk (by norm_num) (by norm_num)
   [44, 38, 23, 6, 12, 2, 8, 25, 40, 57, 72, 66, 56, 73, 67, 77, 71, 54, 39, 29, 14, 31, 46,
    63, 78, 61, 76, 70, 55, 45, 60, 50, 65, 75, 69, 79, 62, 47, 30, 15, 5, 22, 7, 13, 3, 9,
    19, 4, 21, 11, 1, 16, 10, 0, 17, 32, 49, 64, 74, 59, 53, 68, 51, 36, 42, 27, 37, 20, 26,
    43, 28, 18, 33, 48, 58, 52, 35, 41, 24, 34]
  (by decide +kernel)

theorem good_10x10 : Good 10 10 := good_of_chk (by norm_num) (by norm_num)
   [29, 8, 16, 4, 12, 0, 21, 40, 61, 80, 92, 84, 96, 88, 69, 48, 27, 19, 7, 28, 9, 17, 5,
    13, 1, 20, 41, 60, 81, 93, 72, 91, 70, 82, 90, 71, 50, 62, 83, 95, 74, 53, 32, 11, 30,
    51, 63, 42, 23, 2, 10, 31, 52, 33, 25, 6, 14, 22, 3, 15, 34, 26, 18, 39, 47, 59, 38, 46,
    58, 79, 98, 77, 89, 97, 85, 73, 94, 86, 67, 75, 54, 35, 43, 55, 36, 24, 45, 66, 87, 99,
    78, 57, 65, 44, 56, 64, 76, 68, 49, 37]
  (by decide +kernel)

theorem good_11x6 : Good 11 6 := good_of_chk (by norm_num) (by norm_num)
   [8, 0, 13, 2, 6, 19, 30, 43, 54, 62, 58, 47, 34, 23, 10, 21, 17, 4, 15, 11, 3, 7, 18, 26,
    22, 35, 39, 28, 41, 52, 65, 57, 61, 48, 56, 60, 49, 45, 53, 64, 51, 59, 63, 55, 42, 50,
    46, 38, 25, 12, 1, 14, 27, 31, 44, 36, 32, 40, 29, 33, 37, 24, 20, 9, 5, 16]
  (by decide +kernel)

theorem good_11x8 : Good 11 8 := good_of_chk (by norm_num) (by norm_num)
   [9, 3, 13, 7, 22, 39, 54, 71, 86, 76, 82, 72, 57, 40, 25, 8, 2, 19, 4, 14, 31, 37, 47,
    30, 15, 5, 20, 10, 0, 17, 32, 42, 48, 65, 80, 74, 64, 81, 75, 85, 79, 69, 84, 78, 63,
    46, 52, 62, 77, 87, 70, 55, 61, 67, 73, 83, 68, 58, 41, 24, 34, 49, 59, 53, 36, 51, 66,
    56, 50, 60, 45, 35, 29, 44, 27, 12, 6, 23, 38, 21, 11, 28, 43, 33, 18, 1, 16, 26]
  (by decide +kernel)

theorem good_11x10 : Good 11 10 := good_of_chk (by norm_num) (by norm_num)
   [24, 5, 17, 9, 28, 49, 68, 89, 108, 96, 104, 92, 100, 81, 60, 41, 20, 1, 13, 32, 11, 3,
    22, 30, 51, 70, 91, 103, 84, 105, 97, 109, 88, 69, 77, 98, 79, 58, 39, 18, 6, 14, 2, 10,
    31, 12, 0, 21, 40, 61, 80, 101, 93, 72, 53, 34, 42, 50, 71, 90, 102, 83, 62, 43, 64, 76,
    95, 107, 99, 87, 106, 85, 73, 52, 33, 45, 26, 7, 19, 38, 59, 78, 57, 65, 86, 94, 82, 74,
    66, 47, 55, 63, 75, 67, 46, 54, 35, 16, 4, 23, 15, 27, 8, 29, 37, 25, 44, 56, 48, 36]
  (by decide +kernel)

/-! ### Indução -/

/-- Larguras pares, para as seis alturas da base. -/
theorem good_strip (a : ℕ) (h1 : 6 ≤ a) (h2 : a ≤ 11) (b : ℕ) (hb : 6 ≤ b) (hb2 : b % 2 = 0) :
    Good a b := by
  induction b using Nat.strong_induction_on with
  | _ b ih =>
    have base : Good a 6 ∧ Good a 8 ∧ Good a 10 := by
      interval_cases a
      · exact ⟨good_6x6, good_6x8, good_6x10⟩
      · exact ⟨good_7x6, good_7x8, good_7x10⟩
      · exact ⟨good_8x6, good_8x8, good_8x10⟩
      · exact ⟨good_9x6, good_9x8, good_9x10⟩
      · exact ⟨good_10x6, good_10x8, good_10x10⟩
      · exact ⟨good_11x6, good_11x8, good_11x10⟩
    rcases Nat.lt_or_ge b 12 with h | h
    · obtain rfl | rfl | rfl : b = 6 ∨ b = 8 ∨ b = 10 := by omega
      exacts [base.1, base.2.1, base.2.2]
    · have := base.1.beside h1 (le_refl 6) (by omega) (ih (b - 6) (by omega) (by omega) (by omega))
      rwa [show 6 + (b - 6) = b by omega] at this

theorem good_all (a b : ℕ) (ha : 6 ≤ a) (hb : 6 ≤ b) (hb2 : b % 2 = 0) : Good a b := by
  induction a using Nat.strong_induction_on with
  | _ a ih =>
    rcases Nat.lt_or_ge a 12 with h | h
    · exact good_strip a ha (by omega) b hb hb2
    · have := (good_strip 6 (le_refl 6) (by omega) b hb hb2).above (le_refl 6) (by omega) hb
        (ih (a - 6) (by omega) (by omega))
      rwa [show 6 + (a - 6) = a by omega] at this

/-- Todo enchimento `a × b`, com `a ≥ 6` e `b ≥ 6` par, tem passeio fechado. -/
theorem filler_exists (a b : ℕ) (ha : 6 ≤ a) (hb : 6 ≤ b) (hb2 : Even b) : 1 ≤ Nham a b := by
  obtain ⟨F, hF, -⟩ := good_all a b ha hb (Nat.even_iff.mp hb2)
  haveI : Nonempty {F : Finset (Sym2 (Fin a × Fin b)) // IsHamOn (board a b) Set.univ F} :=
    ⟨⟨F, hF⟩⟩
  exact Nat.card_pos

end KnightTour.TeoremaB
