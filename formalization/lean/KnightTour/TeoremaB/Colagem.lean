/-
  TeoremaB/Colagem.lean — lema "gluing a partition" da nota.

  Se o tabuleiro `n × n` é partido em retângulos de lados ≥ 5 e o grafo das fusões
  (regra dos cortes) é conexo, então `∏ N(peça) ≤ N(n)`.
  Roteiro: arestas de canto forçadas, regra dos cortes, unicidade, enumeração das
  peças em ordem de árvore e, por fim, a colagem abstrata em forma de produto.
  A geometria é feita em coordenadas naturais; `Fin` só aparece na montagem.
-/
import KnightTour.TeoremaB.Defs
import KnightTour.TeoremaB.Produto

namespace KnightTour.TeoremaB

open KnightTour.Gluing

/-! ### Arestas de canto -/

/-- `(ir,ic)–(cr,cc)` é aresta de canto de `P`: `(cr,cc)` é a casa do canto e `(ir,ic)`
    a sua vizinha, na forma íngreme (2,1) ou deitada (1,2). -/
def CE (P : Rect) (ir ic cr cc : ℕ) : Prop :=
  (((cr = P.r0 ∧ ir = P.r0 + 2) ∨ (cr + 1 = P.r1 ∧ ir + 3 = P.r1)) ∧
    ((cc = P.c0 ∧ ic = P.c0 + 1) ∨ (cc + 1 = P.c1 ∧ ic + 2 = P.c1))) ∨
  (((cr = P.r0 ∧ ir = P.r0 + 1) ∨ (cr + 1 = P.r1 ∧ ir + 2 = P.r1)) ∧
    ((cc = P.c0 ∧ ic = P.c0 + 2) ∨ (cc + 1 = P.c1 ∧ ic + 3 = P.c1)))

/-- Lados ≥ 5. -/
def Big (P : Rect) : Prop := P.r0 + 5 ≤ P.r1 ∧ P.c0 + 5 ≤ P.c1

theorem CE.mem {P : Rect} (hP : Big P) {ir ic cr cc : ℕ} (h : CE P ir ic cr cc) :
    P.Mem ir ic ∧ P.Mem cr cc := by
  unfold CE at h; unfold Big at hP; unfold Rect.Mem; omega

/-- A casa do canto e a sua vizinha não trocam de papel. -/
theorem CE.not_swap {P : Rect} (hP : Big P) {ir ic cr cc : ℕ} (h : CE P ir ic cr cc) :
    ¬ CE P cr cc ir ic := by
  unfold CE at *; unfold Big at hP; omega

/-- Vizinho do canto diferente de `i`: é a outra vizinha, determinada por `i` e `c`. -/
theorem CE.other {P : Rect} (hP : Big P) {ir ic cr cc y1 y2 : ℕ}
    (h : CE P ir ic cr cc) (hy : P.Mem y1 y2) (ky : KMove cr cc y1 y2)
    (hyi : ¬ (y1 = ir ∧ y2 = ic)) :
    (nd ir cr = 2 ∧ 2 * y1 = ir + cr ∧ y2 + cc = 2 * ic) ∨
      (nd ir cr = 1 ∧ y1 + cr = 2 * ir ∧ 2 * y2 = ic + cc) := by
  obtain ⟨r0, r1, c0, c1⟩ := P
  unfold CE at h; unfold Rect.Mem at *; unfold Big at hP; unfold KMove nd at *
  simp only at *
  rcases h with ⟨⟨rfl, rfl⟩ | ⟨h1, h1'⟩, ⟨rfl, rfl⟩ | ⟨h2, h2'⟩⟩ |
    ⟨⟨rfl, rfl⟩ | ⟨h1, h1'⟩, ⟨rfl, rfl⟩ | ⟨h2, h2'⟩⟩ <;>
    rcases ky with ⟨k1, k2⟩ | ⟨k1, k2⟩ <;> omega

/-- O canto tem no máximo dois vizinhos no retângulo: não há três distintos. -/
theorem CE.two_nbrs {P : Rect} (hP : Big P) {ir ic cr cc y1 y2 z1 z2 : ℕ}
    (h : CE P ir ic cr cc) (hy : P.Mem y1 y2) (hz : P.Mem z1 z2)
    (ky : KMove cr cc y1 y2) (kz : KMove cr cc z1 z2)
    (hyi : ¬ (y1 = ir ∧ y2 = ic)) (hzi : ¬ (z1 = ir ∧ z2 = ic)) : y1 = z1 ∧ y2 = z2 := by
  have hy := h.other hP hy ky hyi
  have hz := h.other hP hz kz hzi
  omega

/-- Toda aresta de canto está em todo ciclo hamiltoniano do retângulo. -/
theorem corner_mem {a b : ℕ} (ha : 5 ≤ a) (hb : 5 ≤ b)
    {F : Finset (Sym2 (Fin a × Fin b))} (hF : IsHamOn (board a b) Set.univ F)
    {u v : Fin a × Fin b} (h : CE ⟨0, a, 0, b⟩ u.1 u.2 v.1 v.2) : s(u, v) ∈ F := by
  by_contra hn
  have hd := hF.2.2.1 v (Set.mem_univ v)
  unfold deg at hd
  obtain ⟨e, f, hef, hs⟩ := Finset.card_eq_two.mp hd
  have he : e ∈ F.filter (v ∈ ·) := by rw [hs]; simp
  have hf : f ∈ F.filter (v ∈ ·) := by rw [hs]; simp
  rw [Finset.mem_filter] at he hf
  obtain ⟨y, rfl⟩ := Sym2.mem_iff_exists.mp he.2
  obtain ⟨z, rfl⟩ := Sym2.mem_iff_exists.mp hf.2
  have ne : ∀ y : Fin a × Fin b, s(v, y) ∈ F → ¬ (y.1.val = u.1.val ∧ y.2.val = u.2.val) := by
    rintro y hy ⟨h1, h2⟩
    have : y = u := Prod.ext (Fin.ext h1) (Fin.ext h2)
    subst this; rw [Sym2.eq_swap] at hy; exact hn hy
  have mem : ∀ y : Fin a × Fin b, Rect.Mem ⟨0, a, 0, b⟩ y.1 y.2 :=
    fun y => ⟨Nat.zero_le _, y.1.isLt, Nat.zero_le _, y.2.isLt⟩
  have key := CE.two_nbrs (P := ⟨0, a, 0, b⟩) (by unfold Big; simp; omega) h (mem y) (mem z)
    (hF.1 _ he.1) (hF.1 _ hf.1) (ne y he.1) (ne z hf.1)
  exact hef (by rw [show y = z from Prod.ext (Fin.ext key.1) (Fin.ext key.2)])

/-! ### Regra dos cortes e unicidade -/

/-- Linha da casa-testemunha do outro lado da reta: ponto médio se a aresta é íngreme,
    reflexão se é deitada. Depende só da aresta. -/
def wr (ir cr : ℕ) : ℕ := if nd ir cr = 2 then (ir + cr) / 2 else 2 * cr - ir
/-- Coluna da casa-testemunha. -/
def wc (ic cc : ℕ) : ℕ := if nd ic cc = 2 then (ic + cc) / 2 else 2 * cc - ic

/-- Losango entre a aresta de canto `i–c` de `P` e a aresta de canto `i'–c'` de `Q`
    (lados novos `i–c'` e `c–i'`), com a testemunha de cada aresta na outra peça. -/
def Quad (P Q : Rect) (i c c' i' : ℕ × ℕ) : Prop :=
  CE P i.1 i.2 c.1 c.2 ∧ CE Q i'.1 i'.2 c'.1 c'.2 ∧
  KMove i.1 i.2 c'.1 c'.2 ∧ KMove c.1 c.2 i'.1 i'.2 ∧
  Q.Mem (wr i.1 c.1) (wc i.2 c.2) ∧ P.Mem (wr i'.1 c'.1) (wc i'.2 c'.2)

theorem quad_symm {P Q : Rect} {i c c' i' : ℕ × ℕ} (h : Quad P Q i c c' i') :
    Quad Q P i' c' c i := by
  obtain ⟨h1, h2, h3, h4, h5, h6⟩ := h
  refine ⟨h2, h1, ?_, ?_, h6, h5⟩
  · unfold KMove nd at *; omega
  · unfold KMove nd at *; omega

/-- Reta vertical, `P` à esquerda. -/
theorem quad_left {P Q : Rect} (hP : Big P) (hQ : Big Q) (hx : P.c1 = Q.c0)
    (h : CutPair P.r0 P.r1 Q.r0 Q.r1) : ∃ i c c' i', Quad P Q i c c' i' := by
  unfold Big at hP hQ
  rcases h with h | h
  · refine ⟨(P.r1 - 3, P.c1 - 2), (P.r1 - 1, P.c1 - 1), (Q.r0, Q.c0), (Q.r0 + 2, Q.c0 + 1), ?_⟩
    simp only [Quad, CE, KMove, nd, wr, wc, Rect.Mem, true_and, and_true, true_or, or_true]
    refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> (try split_ifs) <;> omega
  · refine ⟨(P.r0 + 2, P.c1 - 2), (P.r0, P.c1 - 1), (Q.r1 - 1, Q.c0), (Q.r1 - 3, Q.c0 + 1), ?_⟩
    simp only [Quad, CE, KMove, nd, wr, wc, Rect.Mem, true_and, and_true, true_or, or_true]
    refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> (try split_ifs) <;> omega

/-- Reta horizontal, `P` acima. -/
theorem quad_up {P Q : Rect} (hP : Big P) (hQ : Big Q) (hx : P.r1 = Q.r0)
    (h : CutPair P.c0 P.c1 Q.c0 Q.c1) : ∃ i c c' i', Quad P Q i c c' i' := by
  unfold Big at hP hQ
  rcases h with h | h
  · refine ⟨(P.r1 - 2, P.c1 - 3), (P.r1 - 1, P.c1 - 1), (Q.r0, Q.c0), (Q.r0 + 1, Q.c0 + 2), ?_⟩
    simp only [Quad, CE, KMove, nd, wr, wc, Rect.Mem, true_and, and_true, true_or, or_true]
    refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> (try split_ifs) <;> omega
  · refine ⟨(P.r1 - 2, P.c0 + 2), (P.r1 - 1, P.c0), (Q.r0, Q.c1 - 1), (Q.r0 + 1, Q.c1 - 3), ?_⟩
    simp only [Quad, CE, KMove, nd, wr, wc, Rect.Mem, true_and, and_true, true_or, or_true]
    refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> (try split_ifs) <;> omega

/-- **Regra dos cortes.** -/
theorem exists_quad {P Q : Rect} (hP : Big P) (hQ : Big Q) (h : Fus P Q) :
    ∃ i c c' i', Quad P Q i c c' i' := by
  have sw : ∀ {a b a' b' : ℕ}, CutPair a b a' b' → CutPair a' b' a b := fun h => Or.symm h
  rcases h with ⟨hx, h⟩ | ⟨hx, h⟩ | ⟨hx, h⟩ | ⟨hx, h⟩
  · exact quad_left hP hQ hx h
  · obtain ⟨i, c, c', i', q⟩ := quad_left hQ hP hx (sw h)
    exact ⟨_, _, _, _, quad_symm q⟩
  · exact quad_up hP hQ hx h
  · obtain ⟨i, c, c', i', q⟩ := quad_up hQ hP hx (sw h)
    exact ⟨_, _, _, _, quad_symm q⟩

section Tiling

variable {n : ℕ} {T : Finset Rect}

theorem IsTiling.eq_of_mem (hT : IsTiling n T) {P Q : Rect} (hP : P ∈ T) (hQ : Q ∈ T)
    {r c : ℕ} (h1 : P.Mem r c) (h2 : Q.Mem r c) : P = Q :=
  (hT.cover r c (lt_of_lt_of_le h1.2.1 (hT.sub P hP).1)
    (lt_of_lt_of_le h1.2.2.2 (hT.sub P hP).2)).unique ⟨hP, h1⟩ ⟨hQ, h2⟩

/-- **Unicidade.** A aresta de canto determina a peça e a vizinha usada no losango. -/
theorem quad_unique (hT : IsTiling n T) {P Q P' Q' : Rect} (hP : P ∈ T) (hQ : Q ∈ T)
    (hP' : P' ∈ T) (hQ' : Q' ∈ T) {i c c' i' j d d' j' : ℕ × ℕ}
    (h : Quad P Q i c c' i') (h' : Quad P' Q' j d d' j')
    (he : (i = j ∧ c = d) ∨ (i = d ∧ c = j)) : P = P' ∧ Q = Q' := by
  rcases he with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
  · exact ⟨hT.eq_of_mem hP hP' (h.1.mem (hT.size P hP)).1 (h'.1.mem (hT.size P' hP')).1,
      hT.eq_of_mem hQ hQ' h.2.2.2.2.1 h'.2.2.2.2.1⟩
  · have : P = P' :=
      hT.eq_of_mem hP hP' (h.1.mem (hT.size P hP)).1 (h'.1.mem (hT.size P' hP')).2
    subst this
    exact absurd h'.1 (h.1.not_swap (hT.size P hP))

end Tiling

/-! ### Enumeração em ordem de árvore -/

/-- Um caminho que sai de `S` tem um passo que sai de `S`. -/
theorem exists_exit {α : Type*} {R : α → α → Prop} (S : α → Prop) {x y : α}
    (h : Relation.ReflTransGen R x y) (hx : S x) (hy : ¬ S y) : ∃ u v, S u ∧ ¬ S v ∧ R u v := by
  induction h with
  | refl => exact absurd hx hy
  | @tail b c _ hbc ih =>
    by_cases hb : S b
    · exact ⟨b, c, hb, hy, hbc⟩
    · exact ih hb

/-- Conjunto conexo crescido uma peça de cada vez. -/
theorem exists_growth {α : Type*} [DecidableEq α] {R : α → α → Prop} {T : Finset α}
    (hR : ∀ x y, R x y → y ∈ T)
    (hconn : ∀ x ∈ T, ∀ y ∈ T, Relation.ReflTransGen R x y) (k : ℕ) (hk : k < T.card) :
    ∃ f : ℕ → α, (∀ i ≤ k, f i ∈ T) ∧ (∀ i ≤ k, ∀ j ≤ k, f i = f j → i = j) ∧
      ∀ t < k, ∃ s ≤ t, R (f s) (f (t + 1)) := by
  induction k with
  | zero =>
    obtain ⟨x, hx⟩ := Finset.card_pos.mp hk
    exact ⟨fun _ => x, fun _ _ => hx, fun i hi j hj _ => by omega, fun t ht => by omega⟩
  | succ k ih =>
    obtain ⟨f, hfT, hinj, hpar⟩ := ih (by omega)
    set S := (Finset.range (k + 1)).image f
    have hS : S.card < T.card :=
      lt_of_le_of_lt (Finset.card_image_le.trans (by simp)) hk
    obtain ⟨y, hyT, hyS⟩ : ∃ y ∈ T, y ∉ S := by
      by_contra hn; push_neg at hn
      exact absurd (Finset.card_le_card hn) (by omega)
    obtain ⟨u, v, hu, hv, huv⟩ := exists_exit (· ∈ S)
      (hconn (f 0) (hfT 0 (by omega)) y hyT)
      (Finset.mem_image.mpr ⟨0, by simp, rfl⟩) hyS
    obtain ⟨s, hs, rfl⟩ := Finset.mem_image.mp hu
    rw [Finset.mem_range] at hs
    have hne : ∀ i ≤ k, f i ≠ v := fun i hi h =>
      hv (Finset.mem_image.mpr ⟨i, by simp; omega, h⟩)
    refine ⟨fun i => if i ≤ k then f i else v, ?_, ?_, ?_⟩
    · intro i _
      by_cases h : i ≤ k
      · simpa [h] using hfT i h
      · simpa [h] using hR _ _ huv
    · intro i hi j hj h
      by_cases h1 : i ≤ k <;> by_cases h2 : j ≤ k <;> simp only [h1, h2, if_true, if_false] at h
      · exact hinj i h1 j h2 h
      · exact absurd h (hne i h1)
      · exact absurd h.symm (hne j h2)
      · omega
    · intro t ht
      by_cases h : t + 1 ≤ k
      · obtain ⟨r, hr, hrt⟩ := hpar t (by omega)
        exact ⟨r, hr, by simpa [h, show r ≤ k by omega] using hrt⟩
      · obtain rfl : t = k := by omega
        exact ⟨s, by omega, by simpa [show s ≤ t by omega] using huv⟩

/-- Enumeração injetiva de `T` em que cada elemento, salvo o primeiro, está ligado a um
    anterior. -/
theorem exists_tree_enum {α : Type*} [DecidableEq α] {R : α → α → Prop} {T : Finset α}
    (hne : T.Nonempty) (hR : ∀ x y, R x y → y ∈ T)
    (hconn : ∀ x ∈ T, ∀ y ∈ T, Relation.ReflTransGen R x y) :
    ∃ (m : ℕ) (f : Fin (m + 1) → α), Function.Injective f ∧ Finset.univ.image f = T ∧
      ∀ t : Fin m, ∃ s : Fin (m + 1), s.val ≤ t.val ∧ R (f s) (f t.succ) := by
  have hc := Finset.card_pos.mpr hne
  obtain ⟨f, hfT, hinj, hpar⟩ := exists_growth hR hconn (T.card - 1) (by omega)
  have hi : Function.Injective (fun i : Fin (T.card - 1 + 1) => f i) := fun i j h =>
    Fin.ext (hinj i (by omega) j (by omega) h)
  refine ⟨T.card - 1, fun i => f i, hi, ?_, ?_⟩
  · apply Finset.eq_of_subset_of_card_le
    · intro x hx
      obtain ⟨i, -, rfl⟩ := Finset.mem_image.mp hx
      exact hfT i (by omega)
    · rw [Finset.card_image_of_injective _ hi, Finset.card_univ, Fintype.card_fin]; omega
  · intro t
    obtain ⟨s, hs, h⟩ := hpar t t.isLt
    exact ⟨⟨s, by omega⟩, hs, by simpa using h⟩

/-! ### Montagem -/

/-- Coordenadas naturais de uma casa. -/
def co {n : ℕ} (v : Fin n × Fin n) : ℕ × ℕ := (v.1.val, v.2.val)

theorem co_inj {n : ℕ} {u v : Fin n × Fin n} (h : co u = co v) : u = v :=
  Prod.ext (Fin.ext (congrArg Prod.fst h)) (Fin.ext (congrArg Prod.snd h))

/-- Uma peça dentro do tabuleiro, por translação. -/
def rectEmb {n : ℕ} (P : Rect) (h1 : P.r1 ≤ n) (h2 : P.c1 ≤ n) :
    Fin (P.r1 - P.r0) × Fin (P.c1 - P.c0) ↪ Fin n × Fin n :=
  ⟨fun x => (⟨P.r0 + x.1.val, by omega⟩, ⟨P.c0 + x.2.val, by omega⟩), by
    intro x y h
    simp only [Prod.mk.injEq, Fin.mk.injEq] at h
    exact Prod.ext (Fin.ext (by omega)) (Fin.ext (by omega))⟩

/-- Aresta de canto da peça está na cópia de todo ciclo hamiltoniano da peça. -/
theorem corner_mem_map {n : ℕ} {P : Rect} (hP : Big P) (h1 : P.r1 ≤ n) (h2 : P.c1 ≤ n)
    {F : Finset (Sym2 (Fin (P.r1 - P.r0) × Fin (P.c1 - P.c0)))}
    (hF : IsHamOn (board (P.r1 - P.r0) (P.c1 - P.c0)) Set.univ F)
    {u v : Fin n × Fin n} (h : CE P (co u).1 (co u).2 (co v).1 (co v).2) :
    s(u, v) ∈ F.map (sym2Emb (rectEmb P h1 h2)) := by
  obtain ⟨⟨a1, a2, a3, a4⟩, b1, b2, b3, b4⟩ := h.mem hP
  simp only [co] at *
  let u' : Fin (P.r1 - P.r0) × Fin (P.c1 - P.c0) :=
    (⟨u.1 - P.r0, by omega⟩, ⟨u.2 - P.c0, by omega⟩)
  let v' : Fin (P.r1 - P.r0) × Fin (P.c1 - P.c0) :=
    (⟨v.1 - P.r0, by omega⟩, ⟨v.2 - P.c0, by omega⟩)
  have hu : rectEmb P h1 h2 u' = u := co_inj (by simp [rectEmb, co, u']; omega)
  have hv : rectEmb P h1 h2 v' = v := co_inj (by simp [rectEmb, co, v']; omega)
  unfold Big at hP
  refine Finset.mem_map.mpr ⟨s(u', v'), corner_mem (by omega) (by omega) hF ?_, ?_⟩
  · simp only [CE, u', v'] at *; omega
  · show Sym2.map (rectEmb P h1 h2) s(u', v') = _
    rw [Sym2.map_pair_eq, hu, hv]

/-- **Colagem de uma partição.** -/
theorem tiling_bound {n : ℕ} (hn : 0 < n) {T : Finset Rect} (hT : IsTiling n T)
    (hconn : ∀ P ∈ T, ∀ Q ∈ T, Relation.ReflTransGen (Linked T) P Q) :
    ∏ P ∈ T, Nham (P.r1 - P.r0) (P.c1 - P.c0) ≤ Nham n n := by
  have hne : T.Nonempty := by
    obtain ⟨P, ⟨hP, -⟩, -⟩ := hT.cover 0 0 hn hn
    exact ⟨P, hP⟩
  obtain ⟨m, f, finj, him, htree⟩ := exists_tree_enum hne (fun _ _ h => h.2.1) hconn
  have hf : ∀ i, f i ∈ T := fun i => him ▸ Finset.mem_image_of_mem f (Finset.mem_univ i)
  have hbig : ∀ i, Big (f i) := fun i => hT.size _ (hf i)
  -- a peça de cada casa
  have hblk : ∀ v : Fin n × Fin n, ∃ i, (f i).Mem v.1 v.2 := by
    intro v
    obtain ⟨P, ⟨hP, hm⟩, -⟩ := hT.cover v.1 v.2 v.1.isLt v.2.isLt
    rw [← him] at hP
    obtain ⟨i, -, rfl⟩ := Finset.mem_image.mp hP
    exact ⟨i, hm⟩
  choose blk hblk using hblk
  have blk_eq : ∀ v i, (f i).Mem (co v).1 (co v).2 → blk v = i := fun v i h =>
    finj (hT.eq_of_mem (hf _) (hf _) (hblk v) h)
  -- os losangos da árvore, já no tabuleiro
  have hq : ∀ t : Fin m, ∃ (s : Fin (m + 1)) (i c c' i' : Fin n × Fin n), s.val ≤ t.val ∧
      Quad (f s) (f t.succ) (co i) (co c) (co c') (co i') := by
    intro t
    obtain ⟨s, hs, hl⟩ := htree t
    obtain ⟨i, c, c', i', q⟩ := exists_quad (hbig _) (hbig _) hl.2.2
    have h1 := q.1.mem (hbig _)
    have h2 := q.2.1.mem (hbig _)
    have b1 := hT.sub _ (hf s)
    have b2 := hT.sub _ (hf t.succ)
    exact ⟨s, (⟨i.1, h1.1.2.1.trans_le b1.1⟩, ⟨i.2, h1.1.2.2.2.trans_le b1.2⟩),
      (⟨c.1, h1.2.2.1.trans_le b1.1⟩, ⟨c.2, h1.2.2.2.2.trans_le b1.2⟩),
      (⟨c'.1, h2.2.2.1.trans_le b2.1⟩, ⟨c'.2, h2.2.2.2.2.trans_le b2.2⟩),
      (⟨i'.1, h2.1.2.1.trans_le b2.1⟩, ⟨i'.2, h2.1.2.2.2.trans_le b2.2⟩), hs, q⟩
  choose par a₁ a₂ b₁ b₂ hpar q using hq
  let gd : GluingData (board n n) m :=
    { blk := blk, par := par, par_le := hpar, a₁ := a₁, a₂ := a₂, b₁ := b₁, b₂ := b₂
      blk_a₁ := fun t => blk_eq _ _ ((q t).1.mem (hbig _)).1
      blk_a₂ := fun t => blk_eq _ _ ((q t).1.mem (hbig _)).2
      blk_b₁ := fun t => blk_eq _ _ ((q t).2.1.mem (hbig _)).2
      blk_b₂ := fun t => blk_eq _ _ ((q t).2.1.mem (hbig _)).1
      adj₁ := fun t => (q t).2.2.1
      adj₂ := fun t => (q t).2.2.2.1
      up_inj := by
        intro s t he
        have := (quad_unique hT (hf _) (hf _) (hf _) (hf _) (q s) (q t) (by
          rcases Sym2.eq_iff.mp he with ⟨h1, h2⟩ | ⟨h1, h2⟩
          · exact Or.inl ⟨by rw [h1], by rw [h2]⟩
          · exact Or.inr ⟨by rw [h1], by rw [h2]⟩)).2
        exact Fin.succ_injective _ (finj this)
      up_ne_down := by
        intro s t he
        have := quad_unique hT (hf _) (hf _) (hf _) (hf _) (q s) (quad_symm (q t)) (by
          rcases Sym2.eq_iff.mp he with ⟨h1, h2⟩ | ⟨h1, h2⟩
          · exact Or.inr ⟨by rw [h1], by rw [h2]⟩
          · exact Or.inl ⟨by rw [h1], by rw [h2]⟩)
        have e1 := congrArg Fin.val (finj this.1)
        have e2 := congrArg Fin.val (finj this.2)
        have p1 := hpar s
        have p2 := hpar t
        simp only [Fin.val_succ] at e1 e2
        omega }
  have hcyc : ∀ i, Nham ((f i).r1 - (f i).r0) ((f i).c1 - (f i).c0) ≤ Nat.card (gd.Cyc i) := by
    intro i
    have b := hT.sub _ (hf i)
    have himg : (rectEmb (f i) b.1 b.2) '' Set.univ = gd.Blk i := by
      ext v
      simp only [Set.image_univ, Set.mem_range, GluingData.Blk, Set.mem_setOf_eq]
      constructor
      · rintro ⟨x, rfl⟩
        apply blk_eq
        have := x.1.isLt; have := x.2.isLt
        simp only [Rect.Mem, co, rectEmb, Function.Embedding.coeFn_mk]; omega
      · intro h
        have hm := hblk v
        rw [show blk v = i from h] at hm
        obtain ⟨h1, h2, h3, h4⟩ := hm
        exact ⟨(⟨v.1 - (f i).r0, by omega⟩, ⟨v.2 - (f i).c0, by omega⟩),
          co_inj (by simp [rectEmb, co]; omega)⟩
    have key := card_le_of_embedding (G' := board ((f i).r1 - (f i).r0) ((f i).c1 - (f i).c0))
      (G := board n n) (rectEmb (f i) b.1 b.2)
      (by
        intro u v h
        simp only [board, KMove, nd, rectEmb, Function.Embedding.coeFn_mk] at h ⊢
        omega)
      Set.univ (gd.Blk i) himg
      (fun F => IsHamOn (board ((f i).r1 - (f i).r0) ((f i).c1 - (f i).c0)) Set.univ F)
      (fun F => ∀ e ∈ gd.doors i, e ∈ F)
      (by
        rintro F hF e (⟨t, ht, rfl⟩ | ⟨t, ht, rfl⟩)
        · have := (q t).1
          rw [show par t = i from ht] at this
          exact corner_mem_map (hbig i) b.1 b.2 hF this
        · have := (q t).2.1
          rw [ht] at this
          show s(b₁ t, b₂ t) ∈ _
          rw [Sym2.eq_swap]
          exact corner_mem_map (hbig i) b.1 b.2 hF this)
    simp only [and_self] at key
    exact key
  calc ∏ P ∈ T, Nham (P.r1 - P.r0) (P.c1 - P.c0)
      = ∏ i, Nham ((f i).r1 - (f i).r0) ((f i).c1 - (f i).c0) := by
        rw [← him, Finset.prod_image (fun i _ j _ h => finj h)]
    _ ≤ ∏ i, Nat.card (gd.Cyc i) := Finset.prod_le_prod' (fun i _ => hcyc i)
    _ ≤ Nham n n := gd.card_ham_ge_prod

end KnightTour.TeoremaB
